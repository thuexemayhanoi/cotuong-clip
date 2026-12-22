// V6 battle panel entry point (deterministic). The capture script calls:
//   await window.setup(episode)   -> builds the Hán Sở battlefield, 32 units, choreography and camera plan
//   window.renderAt(t, quality)   -> renders the frame at episode time t (seconds), returns a JPEG data URL
// No requestAnimationFrame, no wall clock, no Math.random.
import * as THREE from 'three';
import { buildBattlefield } from './battlefield.js';
import { buildUnit, buildProjectile, UNIT_TYPES, UNIT_NAMES } from './units.js';
import { Choreographer } from './choreo6.js';
import { CameraDirector6 } from './camera6.js';
import { MoveFocus } from './moveFocus.js';
import { BoardView } from './boardView.js';
import { BAN_LI } from './boardUnits.js';
import { FX } from './fx.js';
import { clipFor, samplePose, applyPose } from './clips6.js';
import { sqToVec, FILES, clamp } from './util.js';

let S = null;

function makeOpacity(ch) {
  const mats = [];
  ch.object.traverse(o => { if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => { if (!mats.includes(m)) mats.push(m); }); });
  let last = -1;
  ch.getOpacity = () => (last < 0 ? 1 : last);
  ch.setOpacity = (op) => {
    if (Math.abs(op - last) < 1e-4) return;
    last = op;
    for (const m of mats) { m.alphaHash = true; m.opacity = op; }
  };
}

function nearestSq(p) {
  const f = Math.round(p.x + 4), r = Math.round(4.5 - p.z);
  return FILES[clamp(f, 0, 8)] + String(clamp(r, 0, 9));
}

window.setup = async function (ep) {
  const W = ep.width || 576, H = ep.height || 928;
  const canvas = document.createElement('canvas');
  canvas.width = W; canvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: ep.antialias !== false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = ep.shadows !== false;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene();
  const field = buildBattlefield(scene, renderer, ep.theme || 'hanso', ep.fieldOpts || {});
  renderer.toneMappingExposure = ep.exposure || field.def.exposure || 1.0;
  const camera = new THREE.PerspectiveCamera(42, W / H, 0.05, 400);
  const director = new CameraDirector6(camera, W / H);
  const fx = new FX(scene);
  fx.setScale(H, 42);
  const units = {};
  for (const u of ep.units) {
    const ch = buildUnit(u.type, u.side, { lods: ep.lods !== false, style: ep.boardView ? BAN_LI : null });
    ch.id = u.id;
    makeOpacity(ch);
    units[u.id] = ch;
    scene.add(ch.object);
    if (u.square) ch.object.position.copy(sqToVec(u.square)); else ch.object.visible = false;
  }
  const projectiles = {};
  const choreo = new Choreographer(ep, units, fx, field, { projectiles });
  for (const pj of Object.values(projectiles)) { pj.mesh = buildProjectile(pj.side); pj.mesh.visible = false; scene.add(pj.mesh); }
  const focus = ep.boardView ? new BoardView(ep, units, scene, fx, ep.boardView === true ? {} : ep.boardView) : ep.focusMove ? new MoveFocus(ep, units, scene, fx) : null;
  S = { ep, focus, W, H, renderer, scene, field, camera, director, fx, units, choreo, canvas, lastPos: {} };
  renderer.compile(scene, camera);
  const gl = renderer.getContext();
  const debug = gl.getExtension('WEBGL_debug_renderer_info');
  return { units: Object.keys(units).length, shots: (ep.shots || []).length,
    backend: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : 'unknown',
    antialias: gl.getContextAttributes().antialias, samples: gl.getParameter(gl.SAMPLES) };
};

function shotAt(t) {
  const shots = S.ep.shots || [];
  for (const s of shots) if (t >= s.t0 && t < s.t1) return s;
  return shots.length ? shots[shots.length - 1] : { t0: 0, t1: 1, shot: 'establish', params: {} };
}

const _v = new THREE.Vector3(), _a = new THREE.Vector3(), _b = new THREE.Vector3();
// units between the lens and the subjects of the shot (or filling a frame corner) are left out of this frame only
function hideOccluders(params, target) {
  const cam = S.camera.position;
  const dbg = window.occDebug ? (window.occLog = []) : null;
  S.camera.updateMatrixWorld(true);   // lookAt() alone leaves matrixWorldInverse stale until render
  const subj = [params.id, params.victim, params.look].map(id => id && S.units[id]).filter(c => c && c.object.visible);
  // the camera's own look-at point also counts as a subject, so a shot with no named unit
  // (orbit on a square, establishing push-in) still clears whatever stands in front of it
  const pts = subj.map(sc => sc.object.position.clone().setY(0.5 * (sc.height ?? 1)));
  if (target) pts.push(target.clone());
  const out = [];
  const near = (ch) => ch.object.position.distanceTo(cam);
  for (const [id, ch] of Object.entries(S.units)) {
    if (!ch.object.visible || subj.includes(ch)) continue;
    const h = ch.height ?? 1;
    _v.copy(ch.object.position).setY(0.5 * h);
    const dOcc = _v.distanceTo(cam);
    let hide = dOcc < 0.95;
    for (const pt of pts) {
      if (hide) break;
      _a.copy(pt);
      const dS = _a.distanceTo(cam);
      if (dOcc >= dS - 0.2) continue;
      _b.copy(_a).sub(cam).normalize();
      const along = _v.clone().sub(cam).dot(_b);
      const perp = _v.clone().sub(cam).addScaledVector(_b, -along).length();
      if (perp < 0.45 + 0.05 * (dS - dOcc)) hide = true;
    }
    if (dbg) { _a.copy(_v).project(S.camera); dbg.push([id, +dOcc.toFixed(2), +_a.x.toFixed(2), +_a.y.toFixed(2), +_a.z.toFixed(3), ch.object.position.toArray().map(v => +v.toFixed(2))]); }
    if (hide) { ch.object.visible = false; out.push(ch.object); continue; }
    // foreground units inside (or reaching into) the frame well in front of the subject are
    // taken out of the shot rather than cut by the lens; the 2D board still shows them
    if (dOcc < 2.4) {
      const dT = Math.min(...pts.map(pt => pt.distanceTo(cam)), 99);
      if (dOcc < dT - 0.5) {
        // any corner of the unit's box (half-width 0.5, full height) landing in the frame
        const p0 = ch.object.position;
        let inFrame = false;
        for (let k = 0; k < 8 && !inFrame; k++) {
          _a.set(p0.x + (k & 1 ? 0.5 : -0.5), (k & 2 ? 1.15 * h : 0.02), p0.z + (k & 4 ? 0.5 : -0.5)).project(S.camera);
          if (_a.z < 1 && Math.abs(_a.x) < 1 && Math.abs(_a.y) < 1) inFrame = true;
        }
        if (inFrame) { ch.object.visible = false; out.push(ch.object); }
      }
    }
  }
  return out;
}

// slow-motion replay windows (episode.py:plan_replays): inside [t0, t1] the 3D world (units, fx, camera)
// is shown at source time s0..s1; the 2D board and the hit frames are untouched
function worldTime(t) {
  for (const r of S.ep.replays || []) if (t >= r.t0 && t < r.t1) return r.s0 + (t - r.t0) * (r.s1 - r.s0) / (r.t1 - r.t0);
  return t;
}

// Reusing a Chromium process must not leak a victim position from another segment.
window.beginSegment = () => { S.lastPos = {}; };
window.renderAt = function (tReal, quality = 0.92) {
  const { renderer, scene, camera, director, field, fx, choreo, units } = S;
  const t = worldTime(tReal);
  field.update(t);
  choreo.apply(t);
  for (const [id, ch] of Object.entries(units)) if (ch.object.visible) S.lastPos[id] = ch.object.position.clone();
  const marks = choreo.markersAt(t).map(m => {
    const sq = m.follow && units[m.follow] ? nearestSq(units[m.follow].object.position) : m.sq;
    return { sq, kind: m.kind === 'river' ? 'ghost' : m.kind, opacity: S.focus ? 0.26 * m.opacity : m.opacity };
  });
  field.setMarkers(marks);
  fx.update(t);
  const s = shotAt(t);
  const ctx = {
    pos: (id) => units[id] ? units[id].object.position.clone() : new THREE.Vector3(),
    lastPos: (id) => (S.lastPos[id] || (units[id] ? units[id].object.position : new THREE.Vector3())).clone(),
    yaw: (id) => units[id] ? units[id].object.rotation.y : 0,
    height: (id) => units[id]?.height,
  };
  const pose = S.focus ? S.focus.frame(camera, t) : director.apply(s, t, ctx);
  const hidden = S.ep.noOccluders || S.ep.boardView ? [] : hideOccluders(S.focus?.event || s.params || {}, pose.target);
  renderer.render(scene, camera);
  for (const o of hidden) { if (o.restore) o.restore(); else o.visible = true; }
  window.lastStats = { t: tReal, tWorld: +t.toFixed(3), shot: S.focus ? 'focus' : s.shot, triangles: renderer.info.render.triangles, calls: renderer.info.render.calls,
    cam: camera.position.toArray().map(v => +v.toFixed(2)), hidden: hidden.length };
  const output = S.focus ? S.focus.label(renderer.domElement, camera, t) : renderer.domElement;
  return output.toDataURL('image/jpeg', quality);
};

window.syncProbe = () => S.choreo.probe;
window.unitState = (id, t) => { const st = S.choreo.stateAt(id, t); return { p: st.p.toArray(), yaw: st.yaw, op: st.op }; };

// ---------- look-development: the 14 prototypes in a lineup ----------
window.setupGallery = async function ({ width = 1600, height = 900, theme = 'hanso' } = {}) {
  const units = [];
  UNIT_TYPES.forEach((t, i) => {
    units.push({ id: 'r' + t, type: t, side: 'r', square: FILES[1 + i] + '3' });
    units.push({ id: 'b' + t, type: t, side: 'b', square: FILES[1 + i] + '6' });
  });
  const ep = { width, height, theme, units, events: [], segments: [], shots: [{ t0: 0, t1: 100, shot: 'establish', params: {} }], duration: 10 };
  return window.setup(ep);
};
window.posePieces = function (clip, t) { for (const ch of Object.values(S.units)) applyPose(ch, samplePose(clipFor(ch.type, clip), t)); };
window.renderCustom = function (pos, tgt, fov, quality = 0.92) {
  const { renderer, scene, camera, field } = S;
  field.update(0);
  camera.position.set(...pos); camera.fov = fov; camera.aspect = S.W / S.H; camera.lookAt(new THREE.Vector3(...tgt)); camera.updateProjectionMatrix();
  renderer.render(scene, camera);
  return renderer.domElement.toDataURL('image/jpeg', quality);
};
window.renderPortrait = function (id, { yaw = 0.5, dist = 2.0, camH = 0.7, look = 0.6, fov = 34, clip = 'idle', ct = 0.3, solo = true, quality = 0.92 } = {}) {
  const { renderer, scene, camera, field } = S;
  field.update(0);
  const ch = S.units[id];
  applyPose(ch, samplePose(clipFor(ch.type, clip), ct));
  const p = ch.object.position, h = ch.height ?? 1;
  const a = ch.object.rotation.y + yaw;
  camera.fov = fov; camera.aspect = S.W / S.H;
  camera.position.set(p.x + Math.sin(a) * dist, camH * h + 0.05, p.z + Math.cos(a) * dist);
  camera.lookAt(p.x, look * h, p.z);
  camera.updateProjectionMatrix();
  const hid = solo ? Object.values(S.units).filter(c => c !== ch && c.object.visible) : [];
  for (const c of hid) c.object.visible = false;
  renderer.render(scene, camera);
  for (const c of hid) c.object.visible = true;
  return renderer.domElement.toDataURL('image/jpeg', quality);
};
window.unitInfo = () => Object.fromEntries(Object.entries(S.units).map(([id, c]) => [id, { stats: c.stats, height: c.height, scale: c.scale,
  box: (() => { const b = new THREE.Box3().setFromObject(c.object); return [b.min.toArray().map(v => +v.toFixed(3)), b.max.toArray().map(v => +v.toFixed(3))]; })() }]));
window.UNIT_NAMES = UNIT_NAMES;
window.pageReady = true;
