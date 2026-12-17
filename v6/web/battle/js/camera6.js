// V6 camera director for the narrow vertical battle panel (about 576x928). Shots are planned in Python
// (v6/episode.py:plan_shots) from the master timeline; this module turns a shot + live unit positions into a
// camera pose. Pure function of t. Nothing here may cut early: a shot starts at its planned t0.
import * as THREE from 'three';
import { clamp, smooth, smoother, sqToVec } from './util.js';

export const SHOT_TYPES = ['establish', 'track', 'ots', 'impact', 'low', 'close', 'orbit', 'dolly', 'cannon', 'victory', 'river'];
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const UP = V(0, 1, 0);

export class CameraDirector6 {
  constructor(camera, aspect) { this.camera = camera; this.aspect = aspect; }

  apply(shot, t, ctx) {
    const u = clamp((t - shot.t0) / Math.max(1e-3, shot.t1 - shot.t0));
    const P = shot.params || {};
    const pose = this[shot.shot] ? this[shot.shot](u, P, ctx, t) : this.establish(u, P, ctx, t);
    const cam = this.camera;
    if (pose.pos.y < 0.28) pose.pos.y = 0.28;               // never under the ground
    if (!['establish', 'victory'].includes(shot.shot)) {     // stay over the field: props stand just outside it
      pose.pos.x = clamp(pose.pos.x, -4.7, 4.7);
      pose.pos.z = clamp(pose.pos.z, -5.2, 6.4);
    }
    if (pose.shake) pose.target.add(pose.shake);
    cam.position.copy(pose.pos);
    cam.fov = pose.fov || 40;
    cam.aspect = this.aspect;
    cam.up.copy(UP);
    cam.lookAt(pose.target);
    if (pose.roll) cam.rotateZ(pose.roll);
    cam.updateProjectionMatrix();
    this.fit(shot, pose, ctx);
    return pose;
  }

  // keep the heads (and, for two-shots, both bodies) of the shot's subjects inside the vertical frame:
  // pull the camera back along its own line of sight until they fit, so no shot crops a head
  fit(shot, pose, ctx) {
    const P = shot.params || {};
    if (!ctx || !ctx.pos || ['establish', 'victory', 'cannon'].includes(shot.shot)) return;
    const ids = [P.id, ['impact', 'ots'].includes(shot.shot) ? (P.victim || P.look) : null].filter(Boolean);
    if (!ids.length) return;
    const cam = this.camera, pts = [];
    const right = V(1, 0, 0).applyQuaternion(cam.quaternion); right.y = 0; right.normalize();
    for (const id of ids) {
      const p = id === P.victim && ctx.lastPos ? ctx.lastPos(id) : ctx.pos(id);
      const h = this.unitH(ctx, id);
      pts.push(p.clone().add(V(0, 1.08 * h, 0)));                                   // top of head / banner pole
      if (ids.length > 1) for (const sx of [-1, 1]) pts.push(p.clone().addScaledVector(right, 0.42 * sx).add(V(0, 0.55 * h, 0)));
    }
    const away = cam.position.clone().sub(pose.target);
    for (let it = 0; it < 10; it++) {
      cam.updateMatrixWorld(true);
      let worst = 0;
      for (const q of pts) {
        const n = q.clone().project(cam);
        if (n.z > 1) { worst = 2; break; }
        worst = Math.max(worst, Math.abs(n.x) / 0.9, n.y / 0.88);
      }
      if (worst <= 1) break;
      away.multiplyScalar(1.1);
      cam.position.copy(pose.target).add(away);
      if (cam.position.y < 0.28) cam.position.y = 0.28;
      if (!['establish', 'victory'].includes(shot.shot)) {
        cam.position.x = clamp(cam.position.x, -4.7, 4.7);
        cam.position.z = clamp(cam.position.z, -5.2, 6.4);
      }
      cam.lookAt(pose.target);
      if (pose.roll) cam.rotateZ(pose.roll);
    }
    pose.pos = cam.position.clone();
  }

  dirOf(a, b) { const d = b.clone().sub(a); d.y = 0; return d.lengthSq() > 1e-6 ? d.normalize() : V(0, 0, -1); }
  unitH(ctx, id) { return ctx.height(id) || 1; }

  // whole field from behind one side, slow lateral drift; reads the full 9x10 board in a vertical frame
  establish(u, P) {
    const s = P.side === 'b' ? -1 : 1;
    const a = (P.a0 ?? -0.18) + ((P.a1 ?? 0.18) - (P.a0 ?? -0.18)) * smooth(u);
    const R = 10.4 - 0.6 * smooth(u), H = 8.6 - 0.5 * smooth(u);   // half-board framing: units read as soldiers, not pins
    return { pos: V(Math.sin(a) * R, H, s * Math.cos(a) * R), target: V(0, 0, -s * 0.9), fov: 46 };
  }

  // behind and above the mover, travelling with it towards its destination
  track(u, P, ctx) {
    const p = ctx.pos(P.id); const from = sqToVec(P.from), to = sqToVec(P.to);
    const d = this.dirOf(from, to); const side = V(-d.z, 0, d.x).multiplyScalar(P.flip ? -1 : 1);
    const h = this.unitH(ctx, P.id);
    const back = 2.4 + 0.25 * h, up = 1.35 + 0.35 * h;
    const pos = p.clone().addScaledVector(d, -back * 0.85).addScaledVector(side, 0.6).add(V(0, up, 0));
    const target = p.clone().addScaledVector(d, 1.3).add(V(0, 0.45 * h, 0));
    return { pos, target, fov: 44 };
  }

  // over the shoulder of P.id towards P.look (unit id) or P.at (square)
  ots(u, P, ctx) {
    const p = ctx.pos(P.id); const tgt = P.look ? ctx.pos(P.look) : sqToVec(P.at);
    const d = this.dirOf(p, tgt); const side = V(-d.z, 0, d.x).multiplyScalar(P.flip ? -1 : 1);
    const h = this.unitH(ctx, P.id);
    const pos = p.clone().addScaledVector(d, -1.35 - 0.15 * smooth(u)).addScaledVector(side, 0.48).add(V(0, 0.95 * h + 0.1, 0));
    const target = tgt.clone().add(V(0, 0.5, 0)).lerp(p.clone().add(V(0, 0.6 * h, 0)), 0.25);
    return { pos, target, fov: 40 };
  }

  // low two-shot from the side at the moment of contact; slight push-in (dolly) over the shot
  impact(u, P, ctx) {
    const a = ctx.pos(P.id), b = P.victim ? ctx.lastPos(P.victim) : sqToVec(P.to);
    const m = a.clone().lerp(b, 0.5);
    const d = this.dirOf(a, b);
    // side of the line of attack that faces the middle of the board: the camp stays behind the camera
    let n = V(-d.z, 0, d.x);
    if (n.dot(V(-m.x, 0, -m.z)) < 0) n.negate();
    n.negate();
    const dist = 1.95 - 0.3 * smoother(u);
    const pos = m.clone().addScaledVector(n, -dist).addScaledVector(d, -0.3).add(V(0, 1.15, 0));
    const target = m.clone().add(V(0, 0.5, 0));
    const k = Math.max(0, 1 - u * 6);                              // ~0.3 s shake right after contact
    const shake = V(Math.sin(u * 90) * 0.05 * k, Math.cos(u * 70) * 0.04 * k, 0);
    return { pos, target, fov: 42, roll: (P.flip ? -1 : 1) * 0.03 * (1 - u), shake };
  }

  // hero low angle in front of a unit
  low(u, P, ctx) {
    const p = ctx.pos(P.id); const yaw = ctx.yaw(P.id) + (P.yaw ?? 0.45) + 0.12 * (u - 0.5);
    const h = this.unitH(ctx, P.id);
    const f = V(Math.sin(yaw), 0, Math.cos(yaw));
    const pos = p.clone().addScaledVector(f, 1.55 + 0.4 * h - 0.25 * smooth(u)).add(V(0, 0.22, 0));
    return { pos, target: p.clone().add(V(0, 0.72 * h, 0)), fov: 42 };
  }

  // portrait close-up (head and shoulders / beast head)
  close(u, P, ctx) {
    const p = ctx.pos(P.id); const yaw = ctx.yaw(P.id) + (P.yaw ?? 0.55);
    const h = this.unitH(ctx, P.id);
    const f = V(Math.sin(yaw), 0, Math.cos(yaw));
    const pos = p.clone().addScaledVector(f, 1.05 + 0.35 * h - 0.12 * smooth(u)).add(V(0, 0.78 * h, 0));
    return { pos, target: p.clone().add(V(0, 0.7 * h, 0)), fov: 32 };
  }

  orbit(u, P, ctx) {
    const c = P.id ? ctx.pos(P.id) : sqToVec(P.sq);
    const h = P.id ? this.unitH(ctx, P.id) : 1;
    const a = (P.a0 ?? 0) + ((P.a1 ?? 0.9) - (P.a0 ?? 0)) * smooth(u);
    const r = P.r ?? 2.6, y = P.h ?? 1.5;
    return { pos: V(c.x + Math.sin(a) * r, y, c.z + Math.cos(a) * r), target: c.clone().add(V(0, 0.55 * h, 0)), fov: 42 };
  }

  // push in on a unit (check: on the threatened commander)
  dolly(u, P, ctx) {
    const p = ctx.pos(P.id); const yaw = ctx.yaw(P.id) + (P.yaw ?? 0.3);
    const h = this.unitH(ctx, P.id);
    const f = V(Math.sin(yaw), 0, Math.cos(yaw));
    const d = (P.d0 ?? 3.4) + ((P.d1 ?? 1.7) - (P.d0 ?? 3.4)) * smoother(u);
    const pos = p.clone().addScaledVector(f, d).add(V(0, 0.45 + 0.35 * h, 0));
    return { pos, target: p.clone().add(V(0, 0.62 * h, 0)), fov: 40 };
  }

  // trebuchet shot: from behind and above the engine, down the line of fire so the arc rises over the screen
  cannon(u, P, ctx) {
    // behind the engine and off to one side, low enough that the engine sits in the lower third and the
    // screen and the target line up above it: the whole arc reads inside the vertical frame
    const from = sqToVec(P.from), to = sqToVec(P.to);
    const d = this.dirOf(from, to); const side = V(-d.z, 0, d.x);
    const span = from.distanceTo(to);
    const pos = from.clone().addScaledVector(d, -3.5 + 0.4 * smooth(u)).addScaledVector(side, 0.85).add(V(0, 1.75 + 0.05 * span, 0));
    const target = from.clone().lerp(to, 0.55).add(V(0, 0.55, 0));
    return { pos, target, fov: 50 };
  }

  victory(u, P, ctx) {
    const s = P.side === 'b' ? -1 : 1;
    const a = 0.5 - 0.6 * smooth(u);
    return { pos: V(Math.sin(a) * 6.5, 1.4, s * (4.5 + Math.cos(a) * 3.5)), target: V(0, 0.8, s * 3.2), fov: 44 };
  }

  // river crossing seen from the bank, low over the water
  river(u, P, ctx) {
    const p = ctx.pos(P.id);
    const x = p.x + (P.flip ? -1 : 1) * (2.1 - 0.3 * smooth(u));
    return { pos: V(x, 0.55, 0.15), target: V(p.x, 0.45, p.z * 0.6), fov: 42 };
  }
}
