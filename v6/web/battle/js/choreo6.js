// V6 choreographer: turns the master-timeline events into per-unit tracks and poses.
// Sync contract (checked by QA through window.syncProbe):
//   * a unit never starts moving before the event's t0 (= the scene's from_frame: the commentary starts the move);
//   * the moving unit reaches its destination, or for a capture lands its blow / its projectile, exactly at tHit
//     (= the 2D board's hit_frame);
//   * melee attackers strike from the edge of the victim's intersection and step onto it once the victim is down;
//     the trebuchet redeploys onto the captured intersection after the impact (it cannot roll through its screen).
// Everything is a pure function of t.
import * as THREE from 'three';
import { sqToVec, FORWARD, clamp, smooth, seg, lerpAngle, hashStr, easeOut } from './util.js';
import { clipFor, samplePose, blendPose, applyPose, attackNames } from './clips6.js';

const REACH = { k: 0.5, a: 0.55, p: 0.5, n: 0.6, b: 0.62, r: 0.66, c: 0 };
const WHEEL_R = { r: 0.6, c: 0.18 };          // model-space wheel radius
const SLOW = 0.42;                            // selective slow motion factor (victim fall, attacker follow-through)
const SLOW_LEN = 0.9;                         // seconds of real time slowed after the impact
const FADE = 0.45;

// projectile arc: leaves the sling at tRel, rises well above the screen piece, lands on the victim at tHit
export function arcPos(pj, u, out = new THREE.Vector3()) {
  const span = pj.from.distanceTo(pj.to);
  out.lerpVectors(pj.from, pj.to, u);
  out.y = 1.15 * (1 - u) + 0.5 * u + 4 * (1.2 + 0.22 * span) * u * (1 - u);
  return out;
}
function yawTo(a, b) { return Math.atan2(b.x - a.x, b.z - a.z); }
function pathLen(pts) { let s = 0; for (let i = 1; i < pts.length; i++) s += pts[i].distanceTo(pts[i - 1]); return s; }
function alongPath(pts, u) {
  const L = pathLen(pts); let d = u * L;
  for (let i = 1; i < pts.length; i++) {
    const l = pts[i].distanceTo(pts[i - 1]);
    if (d <= l || i === pts.length - 1) return { p: pts[i - 1].clone().lerp(pts[i], l > 0 ? clamp(d / l) : 1), dir: yawTo(pts[i - 1], pts[i]) };
    d -= l;
  }
  return { p: pts[pts.length - 1].clone(), dir: 0 };
}
// time warp for animation clocks after an impact (slow motion that never touches positions)
function warp(t, tHit) {
  if (t <= tHit) return t;
  if (t <= tHit + SLOW_LEN) return tHit + (t - tHit) * SLOW;
  return tHit + SLOW_LEN * SLOW + (t - tHit - SLOW_LEN);
}
// movement easing: accelerate, cruise, decelerate (arrives exactly at u = 1)
const travel = (u) => { u = clamp(u); return u < 0.25 ? 2 * u * u : u > 0.75 ? 1 - 2 * (1 - u) * (1 - u) : u; };

export class Choreographer {
  constructor(ep, units, fx, field, extras = {}) {
    this.ep = ep; this.units = units; this.fx = fx; this.field = field;
    this.projectiles = extras.projectiles || {};
    this.tracks = {}; this.layers = {}; this.flags = {}; this.markers = []; this.probe = [];
    for (const u of ep.units) {
      const ch = units[u.id];
      const home = u.square ? sqToVec(u.square) : null;
      this.tracks[u.id] = { segs: [], start: home, visible0: !!u.square, yaw0: FORWARD[u.side], phase: (hashStr(u.id) % 1000) / 1000 * 2.4 };
      this.layers[u.id] = [];
      ch.phase = this.tracks[u.id].phase;
    }
    this.build();
  }

  where(id, t) { return this.stateAt(id, t); }

  build() {
    const ep = this.ep;
    const pos = {};                     // current logical square of each unit while building
    for (const u of ep.units) pos[u.id] = u.square;
    const kingOf = (side) => ep.units.find(u => u.type === 'k' && u.side === side).id;
    let alert = null;                   // { id, t0, side }
    const moves = ep.events.filter(e => e.kind === 'move');
    for (const e of ep.events) {
      if (e.kind === 'restore') { this.buildRestore(e, pos); continue; }
      const id = e.id, ch = this.units[id], tr = this.tracks[id];
      const pts = e.path.map(s => sqToVec(s));
      // close a running check alert when the checked side moves
      if (alert && e.side === alert.side) { this.layers[alert.id].push({ clip: 'alert', t0: alert.t0, t1: e.t0 + 0.2, w: 0.25 }); alert = null; }
      const victim = e.victim;
      const tA = e.t0, tH = e.tHit;
      const dist = pathLen(pts);
      if (e.type === 'c' && victim) {
        // trebuchet: aim, throw (release early in the scene), projectile arcs over the screen, lands at tHit
        const rel = tA + Math.min(0.22, (tH - tA) * 0.4);
        const atk = clipFor('c', attackNames('c')[1] || 'attack_1');
        const rate = (atk.impact * atk.duration) / Math.max(0.05, rel - tA);
        this.layers[id].push({ clip: atk.name, t0: tA, t1: tA + atk.duration / rate, rate, w: 1, fadeIn: 0.04, fadeOut: 0.3 });
        this.projectiles[id + '@' + e.scene] = { side: e.side, from: pts[0].clone(), to: pts[pts.length - 1].clone(), screen: sqToVec(e.screen), tRel: rel, tHit: tH };
        this.fx.add('puff', rel, pts[0].clone().setY(0.9), e.side === 'r' ? 0xffd9a0 : 0xb8c6e0, hashStr(id) + 3);
        const pj = this.projectiles[id + '@' + e.scene];
        for (let k = 1; k < 20; k++) this.fx.add('trail', rel + (tH - rel) * k / 20, arcPos(pj, k / 20), 0xffe2b0, hashStr(id) + 30 + k);
        const end = pts[pts.length - 1];
        this.fx.add('flash', tH, end.clone().setY(0.5), 0xfff1c8, hashStr(id) + 5);
        this.fx.add('blast', tH, end.clone().setY(0.45), 0xffc070, hashStr(id) + 6);
        this.fx.add('shock', tH, end.clone().setY(0.05), 0xd8c39a, hashStr(id) + 8);
        tr.segs.push({ kind: 'aim', ta: tA, tb: tA + 0.15, yaw: yawTo(pts[0], pts[pts.length - 1]) });
        // redeploy after the victim is down: fade out here, fade in on the captured intersection
        tr.segs.push({ kind: 'redeploy', ta: tH + 1.75, tb: tH + 2.35, to: pts[pts.length - 1].clone(), yaw: yawTo(pts[0], pts[pts.length - 1]) });
        this.markers.push({ sq: e.screen, kind: 'threat', t0: tA, t1: tH + 0.8 });
        this.probe.push({ id, ply: e.ply, kind: 'cannon_capture', t0: tA, tHit: tH, tImpact: tH, tArrive: tH + 2.35, hit_frame: e.hit_frame });
      } else if (victim) {
        // melee capture: run to the edge of the victim's intersection, strike lands at tHit, step in after the fall
        const end = pts[pts.length - 1], before = pts[pts.length - 2];
        const dir = end.clone().sub(before).normalize();
        const stop = end.clone().addScaledVector(dir, -REACH[e.type]);
        const runPts = pts.slice(0, -1).concat([stop]);
        const names = attackNames(e.type);
        const atk = clipFor(e.type, names[(hashStr(id + e.ply) % names.length)]);
        const lead = atk.impact * atk.duration;
        const room = (tH - tA) - 0.02;
        const rate = lead > room ? lead / room : 1;
        const sA = tH - lead / rate;
        tr.segs.push({ kind: 'move', ta: tA, tb: tH, pts: runPts, run: dist > 1.6, len: pathLen(runPts) });
        this.layers[id].push({ clip: atk.name, t0: sA, t1: sA + atk.duration / rate + (SLOW_LEN * (1 - SLOW)), rate, w: 1, fadeIn: 0.1, fadeOut: 0.25, warpAt: tH });
        tr.segs.push({ kind: 'move', ta: tH + 1.3, tb: tH + 1.9, pts: [stop, end.clone()], run: false, len: stop.distanceTo(end) });
        this.fx.add('flash', tH, end.clone().setY(0.55), 0xfff1c8, hashStr(id) + 5);
        this.fx.add('sparks', tH, end.clone().setY(0.6), e.side === 'r' ? 0xffb347 : 0xbfe0ff, hashStr(id) + 7);
        this.fx.add('ring', tH, end.clone().setY(0.5), 0xffe6a8, hashStr(id) + 9);
        this.probe.push({ id, ply: e.ply, kind: 'melee_capture', t0: tA, tHit: tH, tImpact: tH, tArrive: tH + 1.9, hit_frame: e.hit_frame });
      } else {
        tr.segs.push({ kind: 'move', ta: tA, tb: tH, pts, run: dist > 1.6 || e.type === 'n', len: dist });
        this.fx.add('shock', tH, pts[pts.length - 1].clone().setY(0.05), 0xd8c39a, hashStr(id) + 11);
        this.probe.push({ id, ply: e.ply, kind: 'move', t0: tA, tHit: tH, tImpact: null, tArrive: tH, hit_frame: e.hit_frame });
      }
      if (e.river) {
        const zc = 0, p0 = pts[0], p1 = pts[pts.length - 1];
        const u = clamp((zc - p0.z) / ((p1.z - p0.z) || 1));
        const tX = tA + (tH - tA) * u;
        this.fx.add('splash', tX, new THREE.Vector3(p0.x, 0.05, 0), 0xcfe8ff, hashStr(id) + 13);
        this.fx.add('splash', tX + 0.12, new THREE.Vector3(p0.x, 0.05, 0), 0xa8d4ff, hashStr(id) + 14);
        this.flags[id] = { crossed: tX };
        this.markers.push({ sq: e.to, kind: 'river', t0: tX, t1: tX + 2.2 });
      }
      // settle: ready stance for a while after the move, turning back to face the enemy
      this.layers[id].push({ clip: 'ready', t0: tH + (victim ? 1.9 : 0.25), t1: tH + (victim ? 4.0 : 2.6), w: 0.9, fadeIn: 0.3, fadeOut: 0.6 });
      tr.segs.push({ kind: 'face', ta: tH + (victim ? 2.0 : 0.35), tb: tH + (victim ? 2.7 : 1.05), yaw: FORWARD[e.side] });
      if (victim) this.buildVictim(victim, e, tH);
      // markers (from/to/path), ghost tint in variations
      this.markers.push({ sq: e.from, kind: e.variation ? 'ghost' : 'from', t0: tA, t1: e.t1 });
      this.markers.push({ sq: e.to, kind: e.variation ? 'ghost' : 'to', t0: tA, t1: e.t1 });
      for (const s of e.path.slice(1, -1)) this.markers.push({ sq: s, kind: 'path', t0: tA, t1: tH + 0.6 });
      pos[id] = e.to; if (victim) pos[victim] = null;
      // check / mate reactions on the other side
      const enemy = e.side === 'r' ? 'b' : 'r';
      if (e.check) {
        const kid = kingOf(enemy);
        alert = { id: kid, t0: tH + 0.15, side: enemy };
        this.layers[kid].push({ clip: 'block', t0: tH + 0.1, t1: tH + 0.8, w: 1, fadeIn: 0.08, fadeOut: 0.2 });
        this.markers.push({ sq: pos[kid], kind: e.mate ? 'mate' : 'check', t0: tH, t1: e.t1, follow: kid });
        for (const u of this.ep.units) if (u.side === enemy && u.type === 'a' && pos[u.id]) this.layers[u.id].push({ clip: 'block', t0: tH + 0.25, t1: tH + 1.0, w: 0.9, fadeIn: 0.1, fadeOut: 0.25 });
      }
      if (e.mate) {
        const kid = kingOf(enemy);
        this.layers[kid].push({ clip: 'defeat', t0: tH + 1.2, t1: 1e9, w: 1, fadeIn: 0.2, hold: true });
        for (const u of this.ep.units) if (u.side === e.side && pos[u.id]) {
          const d = 1.0 + ((hashStr(u.id) % 100) / 100) * 0.5;
          this.layers[u.id].push({ clip: 'cheer', t0: tH + d, t1: tH + d + 1.0, w: 1, fadeIn: 0.15, fadeOut: 0.3 });
          this.layers[u.id].push({ clip: 'victory', t0: tH + d + 0.9, t1: 1e9, w: 0.8, fadeIn: 0.3, hold: true });
        }
      }
    }
    if (alert) this.layers[alert.id].push({ clip: 'alert', t0: alert.t0, t1: 1e9, w: 0.25 });
    for (const id of Object.keys(this.tracks)) this.tracks[id].segs.sort((a, b) => a.ta - b.ta);
    if (this.ep.spawn) this.ep.units.forEach((u, i) => {
      if (!u.square) return;
      const t0 = 0.4 + (i % 16) * 0.12;
      this.layers[u.id].push({ clip: 'spawn', t0, t1: t0 + 0.8, w: 1, fadeIn: 0.01, fadeOut: 0.2 });
      this.tracks[u.id].segs.unshift({ kind: 'appear', ta: t0, tb: t0 + 0.5 });
    });
  }

  buildVictim(id, e, tH) {
    const tr = this.tracks[id];
    const vp = this.stateAtBuild(id);
    const from = sqToVec(e.path[e.path.length - 2] || e.from);
    if (vp && e.type !== 'c') tr.segs.push({ kind: 'face', ta: tH - 0.25, tb: tH, yaw: yawTo(vp, from) });
    this.layers[id].push({ clip: 'hit', t0: tH, t1: tH + 0.3, w: 1, fadeIn: 0.02, fadeOut: 0.08 });
    this.layers[id].push({ clip: 'defeat', t0: tH + 0.18, t1: 1e9, w: 1, fadeIn: 0.1, hold: true, warpAt: tH });
    tr.segs.push({ kind: 'vanish', ta: tH + 1.45, tb: tH + 1.45 + FADE });
    this.fx.add('dust', tH + 1.45, (this.stateAtBuild(id) || new THREE.Vector3()).clone().setY(0.25), this.units[id].side === 'r' ? 0xf0b080 : 0x9fb4d8, hashStr(id) + 21);
    this.probe.push({ id, ply: e.ply, kind: 'victim', t0: tH, tHit: tH, tImpact: tH, hit_frame: e.hit_frame });
  }

  stateAtBuild(id) {
    // logical square at build time = the victim's last known position (start square or after its last move)
    const tr = this.tracks[id];
    let p = tr.start ? tr.start.clone() : null;
    for (const s of tr.segs) { if (s.kind === 'move') p = s.pts[s.pts.length - 1].clone(); if (s.kind === 'restore' || s.kind === 'redeploy') p = s.to.clone(); }
    return p;
  }

  buildRestore(e, pos) {
    // back to the main line: units that moved in the variation run back, units captured in it rise again
    const tA = e.t0 + 0.15, tB = e.t0 + 1.35;
    for (const u of this.ep.units) {
      const target = e.positions[u.id];
      const tr = this.tracks[u.id];
      const cur = this.stateAtBuild(u.id);
      const alive = pos[u.id] != null;
      if (target && (!alive || !cur)) {
        tr.segs.push({ kind: 'revive', ta: tA, tb: tB, to: sqToVec(target), yaw: FORWARD[u.side] });
        this.layers[u.id] = this.layers[u.id].map(l => (l.hold && l.t1 > tA) ? { ...l, hold: false, t1: tA + 0.1, fadeOut: 0.1 } : l);
        this.layers[u.id].push({ clip: 'spawn', t0: tA, t1: tA + 0.8, w: 1, fadeIn: 0.05, fadeOut: 0.2 });
      } else if (target && cur && cur.distanceTo(sqToVec(target)) > 0.01) {
        const pts = [cur, sqToVec(target)];
        tr.segs.push({ kind: 'move', ta: tA, tb: tB, pts, run: true, len: pathLen(pts), restore: true });
        tr.segs.push({ kind: 'face', ta: tB, tb: tB + 0.5, yaw: FORWARD[u.side] });
        this.markers.push({ sq: target, kind: 'ghost', t0: e.t0, t1: tB + 0.8 });
      } else if (!target && alive && cur) {
        tr.segs.push({ kind: 'vanish', ta: tA, tb: tA + FADE });
      }
      pos[u.id] = target || null;
    }
  }

  // position, yaw, opacity, visibility, odometer and motion state at time t
  stateAt(id, t) {
    const tr = this.tracks[id];
    let p = tr.start ? tr.start.clone() : new THREE.Vector3(0, -50, 0);
    let yaw = tr.yaw0, op = tr.visible0 ? 1 : 0, odo = 0, moving = null, sink = 0;
    for (const s of tr.segs) {
      if (t < s.ta) break;
      const u = seg(t, s.ta, s.tb);
      if (s.kind === 'move') {
        const k = travel(u);
        const a = alongPath(s.pts, k);
        p = a.p;
        if (u < 1) { yaw = lerpAngle(yaw, a.dir, clamp(u * 6)); moving = { run: s.run, speed: s.len / Math.max(0.05, s.tb - s.ta) }; }
        else yaw = a.dir;
        odo += s.len * k;
        if (s.restore) op = 1;
      } else if (s.kind === 'face' || s.kind === 'aim') {
        yaw = lerpAngle(yaw, s.yaw, smooth(u));
      } else if (s.kind === 'vanish') {
        op = Math.min(op, 1 - smooth(u)); sink = 0.12 * smooth(u);
      } else if (s.kind === 'appear') {
        op = smooth(u);
      } else if (s.kind === 'redeploy') {
        if (u < 0.5) op = 1 - smooth(u * 2);
        else { p = s.to.clone(); yaw = s.yaw; op = smooth(u * 2 - 1); }
      } else if (s.kind === 'revive') {
        p = s.to.clone(); yaw = s.yaw; op = smooth(u); sink = 0;
      }
    }
    if (sink) p.y -= sink;
    return { p, yaw, op, odo, moving };
  }

  layerWeight(l, t) {
    if (t < l.t0) return 0;
    const fi = l.fadeIn ?? 0.15, fo = l.fadeOut ?? 0.15;
    const a = fi > 0 ? clamp((t - l.t0) / fi) : 1;
    const b = l.hold ? 1 : (fo > 0 ? clamp((l.t1 - t) / fo) : (t <= l.t1 ? 1 : 0));
    return smooth(a) * smooth(b) * (l.w ?? 1);
  }

  apply(t) {
    for (const u of this.ep.units) {
      const ch = this.units[u.id];
      const st = this.stateAt(u.id, t);
      ch.object.position.copy(st.p);
      ch.object.rotation.y = st.yaw;
      ch.object.visible = st.op > 0.01;
      ch.setOpacity?.(st.op);
      if (!ch.object.visible) continue;
      const tr = this.tracks[u.id];
      // base: idle (breathing), locomotion while moving
      let pose = samplePose(clipFor(ch.type, 'idle'), t + tr.phase);
      if (st.moving) {
        const loco = clipFor(ch.type, st.moving.run ? 'run' : 'walk');
        // stride-matched clock: one cycle per ~1.1 units travelled
        const cyc = st.odo / 1.1 * loco.duration;
        pose = blendPose(pose, samplePose(loco, cyc), 1);
      }
      for (const l of this.layers[u.id]) {
        const w = this.layerWeight(l, t);
        if (w <= 0) continue;
        const clip = clipFor(ch.type, l.clip);
        let lt = (t - l.t0) * (l.rate || 1);
        if (l.warpAt != null) lt = (warp(t, l.warpAt) - l.t0) * (l.rate || 1);
        if (!clip.loop) lt = Math.min(lt, clip.duration);
        pose = blendPose(pose, samplePose(clip, lt), w);
      }
      applyPose(ch, pose);
      // wheels roll with the distance travelled (chariot, trebuchet)
      const wr = ch.style?.wheel[ch.type] ?? WHEEL_R[ch.type];
      if (wr) for (const [n, b] of Object.entries(ch.bones)) if (n.startsWith('wheel')) b.rotation.x = st.odo / (wr * ch.scale);
      // a pawn that has crossed the river glows brighter (it may now move sideways)
      const f = this.flags[u.id];
      if (f && ch.materials?.glow) ch.materials.glow.emissiveIntensity = t >= f.crossed ? 3.2 : 1.6;
    }
    // projectiles: launched at tRel, arc over the screen, land at tHit exactly
    for (const [key, pj] of Object.entries(this.projectiles)) {
      const m = pj.mesh; if (!m) continue;
      if (t < pj.tRel || t > pj.tHit + 0.05) { m.visible = false; continue; }
      const u = clamp((t - pj.tRel) / (pj.tHit - pj.tRel));
      m.visible = true;
      arcPos(pj, u, m.position);
      m.rotation.set(u * 9, u * 5, 0);
    }
  }

  // markers active at t (from/to/path/check/ghost/threat/river), positions follow units where needed
  markersAt(t) {
    const out = [];
    for (const m of this.markers) {
      if (t < m.t0 || t > m.t1) continue;
      const f = clamp((t - m.t0) / 0.2) * clamp((m.t1 - t) / 0.4);
      let sq = m.sq;
      out.push({ sq, kind: m.kind, opacity: f, follow: m.follow });
    }
    return out;
  }
}
