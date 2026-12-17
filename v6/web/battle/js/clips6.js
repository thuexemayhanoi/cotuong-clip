// V6 animation library for the Hán Sở (漢 / 楚) xiangqi battlefield.
// Same clip format, sampling and pose application as the covua-clip reference clips.js:
//   clip = { name, duration, loop, impact?, keys: [[t, {bone:[rx,ry,rz]}, {bone:[dx,dy,dz]}?], ...] }
// Rotations are Euler XYZ (radians) added on top of the per-type STANCE; offsets are added to the bone's rest
// position (metres, model space). Every frame is a pure function of (clip, t): no clocks, no randomness.
// Conventions (unit faces +z, its left is +x): arm forward = -x on upperarm, elbow flex = -x on forearm,
// spine lean forward = +x, left arm outward = +z, right arm outward = -z, legs swing forward = -x on the upper
// leg, knee flex = +x on the shin / lower leg. Pole arms and swords are modelled pointing up (+y) from the fist,
// so the absolute shaft tilt = upperarm.x + forearm.x + hand.x (0 = upright, +PI/2 = levelled forward).
// Trebuchet beam: x rotation of 'arm' (rest -0.62); negative lowers the long sling end at -z.
// Wheel bones (wheel.*) are spun by the caller from the distance travelled and are never animated here.
// Procedurally generated loops use Catmull-Rom sampling (interp: 'cubic'); authored keys use smoothstep.
import * as THREE from 'three';
import { RIGS, RIG_OF } from './rigs6.js';

const PI = Math.PI, TAU = Math.PI * 2;
const ZERO = [0, 0, 0];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sn = (ph, k = 1, o = 0) => Math.sin(TAU * (ph * k + o));
const cs = (ph, k = 1, o = 0) => Math.cos(TAU * (ph * k + o));
const pos = (x) => Math.max(0, x);
const sm = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const seg = (t, a, b) => clamp((t - a) / Math.max(1e-6, b - a));

// ---------------------------------------------------------------- pose algebra
function sum(...objs) {
  const out = {};
  for (const o of objs) {
    if (!o) continue;
    for (const k in o) {
      const v = o[k], a = out[k];
      out[k] = a ? [a[0] + v[0], a[1] + v[1], a[2] + v[2]] : [v[0], v[1], v[2]];
    }
  }
  return out;
}
// A "piece" is either a plain rotation dict or { r: rotations, o: offsets }.
const isPiece = (p) => !!p && (p.r !== undefined || p.o !== undefined);
function scaleObj(o, k) {
  if (!o) return o;
  const r = {};
  for (const b in o) r[b] = [o[b][0] * k, o[b][1] * k, o[b][2] * k];
  return r;
}
function scale(p, k) {
  if (Array.isArray(p)) return p.map((x) => scale(x, k));
  return isPiece(p) ? { r: scaleObj(p.r, k), o: scaleObj(p.o, k) } : scaleObj(p, k);
}
const O = (o) => ({ o });
function K(t, ...pieces) {
  const rs = [], os = [];
  for (const p of pieces.flat(3)) {
    if (!p) continue;
    if (isPiece(p)) { rs.push(p.r); os.push(p.o); } else rs.push(p);
  }
  const key = [t, sum(...rs)];
  const o = sum(...os);
  if (Object.keys(o).length) key.push(o);
  return key;
}
const clip = (name, duration, keys, extra = {}) => ({ name, duration, loop: false, keys, ...extra });
function atk(label, duration, impactT, keys) {
  return { name: 'attack', label, duration, loop: false, impact: +(impactT / duration).toFixed(3), keys };
}
// Loop sampled from a periodic function of phase (0..1); the last key is an exact copy of the first.
function loopClip(name, duration, fn, n = 16) {
  const keys = [];
  for (let i = 0; i < n; i++) keys.push(K(duration * i / n, fn(i / n)));
  keys.push([duration, keys[0][1], keys[0][2] || {}]);
  return { name, duration, loop: true, interp: 'cubic', keys };
}
// One-shot sampled from fn(u), u in 0..1; fn(0) and fn(1) must be the rest pose.
function shotClip(name, duration, fn, n = 24, extra = {}) {
  const keys = [];
  for (let i = 0; i <= n; i++) keys.push(K(duration * i / n, fn(i / n)));
  return { name, duration, loop: false, interp: 'cubic', keys, ...extra };
}

// ---------------------------------------------------------------- stances
// Absolute right-arm grip for an upright-modelled weapon: tilt = shaft angle (+ = tip forward).
const gripAbs = (side, ua, fa, tilt, uz = 0, uy = 0) => ({
  ['upperarm.' + side]: [ua, uy, uz], ['forearm.' + side]: [fa, 0, 0], ['hand.' + side]: [tilt - ua - fa, 0, 0],
});

export const STANCE = {
  // Tướng / general: jian held in a forward guard, left fist resting at the belt
  k: { ...gripAbs('R', -0.3, -0.7, 0.45, -0.06), 'upperarm.L': [-0.12, 0, 0.22], 'forearm.L': [-1.0, 0, 0], spine: [0.02, 0, 0] },
  // Sĩ / guard: ji held upright, small round shield on the left forearm
  a: { ...gripAbs('R', -0.12, -0.55, 0.04, -0.06), 'upperarm.L': [-0.3, 0, 0.12], 'forearm.L': [-0.8, 0, 0] },
  // Binh / foot soldier: qiang spear upright, lacquered rectangular shield
  p: { ...gripAbs('R', -0.15, -0.5, 0.08, -0.05), 'upperarm.L': [-0.35, 0, 0.12], 'forearm.L': [-0.85, 0, 0] },
  // Mã / rider: lance tilted forward, reins in the left hand
  n: { ...gripAbs('R', -0.3, -0.45, 0.35, -0.05), 'upperarm.L': [-0.45, 0, 0.08], 'forearm.L': [-0.75, 0, 0], 'horse.head': [0.05, 0, 0], 'horse.tail': [0.2, 0, 0] },
  // Tượng / war elephant: trunk curled slightly forward, mahout holding a goad
  b: {
    'trunk.1': [-0.12, 0, 0], 'trunk.2': [-0.22, 0, 0], 'trunk.3': [-0.32, 0, 0], 'ele.tail': [0.12, 0, 0],
    ...gripAbs('R', -0.35, -0.6, 0.6, -0.05), 'upperarm.L': [-0.4, 0, 0.1], 'forearm.L': [-0.7, 0, 0],
  },
  // Xe / chariot: halberdier holding his ji upright, driver leaning on the reins
  r: {
    ...gripAbs('R', -0.15, -0.5, 0.0, -0.05), 'upperarm.L': [-0.35, 0, 0.15], 'forearm.L': [-0.7, 0, 0],
    'h1.head': [0.05, 0, 0], 'h2.head': [0.05, 0, 0], 'h1.tail': [0.2, 0, 0], 'h2.tail': [0.2, 0, 0],
    'drv.body': [0.12, 0, 0], 'drv.arms': [0.15, 0, 0],
  },
  // Pháo / traction trebuchet: beam at rest, crew hands near the ropes, gunner holding a signal baton
  c: {
    arm: [-0.62, 0, 0], ...gripAbs('R', -0.2, -0.6, 0.3, -0.05), 'upperarm.L': [-0.1, 0, 0.12], 'forearm.L': [-0.3, 0, 0],
    'c1.body': [0.08, 0, 0], 'c2.body': [0.08, 0, 0], 'c1.arms': [-0.35, 0, 0], 'c2.arms': [-0.35, 0, 0],
  },
};

// Author absolute arm poses, store deltas relative to the stance.
function rel(type, abs) {
  const st = STANCE[type] || {};
  const o = {};
  for (const b in abs) { const s = st[b] || ZERO, v = abs[b]; o[b] = [v[0] - s[0], v[1] - s[1], v[2] - s[2]]; }
  return o;
}
const G = (type, ua, fa, tilt, uz = 0, uy = 0) => rel(type, gripAbs('R', ua, fa, tilt, uz, uy));
const LA = (type, ua, fa, uy = 0, uz = 0) => rel(type, { 'upperarm.L': [ua, uy, uz], 'forearm.L': [fa, 0, 0] });
// delta that moves the right arm from grip A to grip B (scaled by an envelope later)
const Gdiff = (type, a, b) => sum(G(type, ...b), scale(G(type, ...a), -1));

// ---------------------------------------------------------------- humanoid pieces
const LT = 0.43, LS = 0.44;
const legDrop = (th, sh) => LT + LS - (LT * Math.cos(th) + LS * Math.cos(th + sh));
// Leg pose with automatic hips drop: the straightest leg stays planted, the more bent one may lift.
function legs(thL, shL, thR, shR, dz = 0, extra = 0) {
  const d = Math.max(0, Math.min(legDrop(thL, shL), legDrop(thR, shR))) + extra;
  return {
    r: {
      'thigh.L': [thL, 0, 0], 'shin.L': [shL, 0, 0], 'foot.L': [-(thL + shL) * 0.85, 0, 0],
      'thigh.R': [thR, 0, 0], 'shin.R': [shR, 0, 0], 'foot.R': [-(thR + shR) * 0.85, 0, 0],
    },
    o: { hips: [0, -d, dz] },
  };
}
// Symmetric squat that lowers the hips by exactly d with both feet flat on the ground.
function crouch(d, dz = 0) {
  const a = Math.acos(clamp(1 - d / (LT + LS), -1, 1));
  return legs(-a, 2 * a, -a, 2 * a, dz);
}

function humanIdle(ph, k = 1) {
  const s = sn(ph), c = cs(ph);
  return {
    chest: [-0.03 * s * k, 0.02 * c * k, 0], neck: [0.012 * s, 0, 0], head: [-0.02 * s, 0.1 * c * k, 0],
    'cape.1': [0.06 + 0.03 * s, 0, 0.02 * c], 'cape.2': [0.06 + 0.04 * sn(ph, 1, -0.12), 0, 0.03 * c],
    'upperarm.L': [0.02 * s, 0, 0.015 * s], 'upperarm.R': [0.02 * s, 0, -0.015 * s],
  };
}
function humanGait(ph, amp, lean, arm = 1) {
  const s = sn(ph), a = amp * s;
  const L = legs(-a, 0.15 + 1.3 * pos(a), a, 0.15 + 1.3 * pos(-a));
  return {
    r: sum(L.r, {
      'upperarm.L': [a * 0.5 * arm, 0, 0], 'upperarm.R': [-a * 0.3 * arm, 0, 0],
      spine: [lean, 0.12 * s * amp, 0], head: [-lean * 0.5, -0.08 * s * amp, 0],
      'cape.1': [0.25 * amp + 0.1, 0, 0.05 * s], 'cape.2': [0.3 * amp + 0.1 + 0.05 * cs(ph, 2), 0, 0.06 * s],
    }),
    o: L.o,
  };
}
function humanReady(ph, arms) {
  const s = sn(ph), c = cs(ph);
  return [crouch(0.07 + 0.012 * s), arms, {
    spine: [0.15 + 0.02 * s, 0.04 * c, 0], chest: [-0.02 * s, 0, 0], head: [-0.12, -0.04 * c, 0],
    'cape.1': [0.12, 0, 0.02 * c], 'cape.2': [0.1, 0, 0],
  }];
}
function humanAlert(ph, arms) {
  const s = sn(ph);
  return [crouch(0.08 + 0.01 * sn(ph, 2)), arms, {
    spine: [0.08, 0.14 * s, 0], chest: [-0.04, 0.1 * sn(ph, 1, 0.08), 0], head: [0.02, 0.42 * sn(ph, 1, 0.12), 0],
    'cape.1': [0.1, 0, 0.03 * s], 'cape.2': [0.08, 0, 0],
  }];
}
const humanTurn = () => clip('turn', 0.6, [
  K(0),
  K(0.2, legs(-0.35, 0.6, 0, 0.1), { spine: [0, 0.25, 0], chest: [0, 0.12, 0], head: [0, 0.35, 0], 'cape.1': [0.1, 0, 0.15] }),
  K(0.4, legs(0, 0.1, -0.35, 0.6), { spine: [0, 0.12, 0], head: [0, 0.12, 0], 'cape.1': [0.1, 0, 0.08] }),
  K(0.6),
]);
const humanBlock = (arms) => clip('block', 0.7, [
  K(0),
  K(0.15, crouch(0.1, -0.03), arms, { spine: [0.1, -0.15, 0], head: [-0.05, 0.05, 0], 'cape.1': [0.15, 0, 0] }),
  K(0.5, crouch(0.09, -0.02), arms, { spine: [0.08, -0.12, 0], head: [-0.04, 0.03, 0], 'cape.1': [0.12, 0, 0] }),
  K(0.7),
]);
const humanHit = () => clip('hit', 0.6, [
  K(0),
  K(0.12, legs(0, 0, 0.35, 0.3, -0.1), { spine: [-0.4, 0.15, 0.1], head: [-0.35, 0.1, 0], 'upperarm.L': [-0.2, 0, 0.5], 'upperarm.R': [-0.2, 0, -0.5], 'cape.1': [0.3, 0, 0], 'cape.2': [0.2, 0, 0] }),
  K(0.35, legs(0, 0, 0.15, 0.2, -0.06), { spine: [-0.12, 0.05, 0.04], head: [-0.08, 0, 0], 'cape.1': [0.12, 0, 0] }),
  K(0.6),
]);
const humanDefeat = () => clip('defeat', 1.4, [
  K(0),
  K(0.25, legs(0, 0, 0.3, 0.3, -0.08), { spine: [-0.3, 0.1, 0.05], head: [-0.3, 0, 0], 'upperarm.L': [0, 0, 0.4], 'upperarm.R': [0, 0, -0.4], 'cape.1': [0.25, 0, 0] }),
  K(0.7, legs(-1.2, 1.7, -0.5, 1.9), { spine: [0.3, 0, 0.08], head: [0.3, 0, 0], 'upperarm.L': [0.1, 0, 0.25], 'upperarm.R': [0.1, 0, -0.25], 'cape.1': [0.05, 0, 0] }),
  K(1.4, legs(-0.35, 1.85, -0.35, 1.85, 0, 0.04), {
    spine: [0.7, 0, 0.1], chest: [0.2, 0, 0], head: [0.45, 0.2, 0],
    'upperarm.L': [-0.35, 0, 0.15], 'upperarm.R': [-0.35, 0, -0.15], 'forearm.L': [0.3, 0, 0], 'forearm.R': [0.3, 0, 0],
    'cape.1': [-0.2, 0, 0], 'cape.2': [-0.1, 0, 0],
  }),
]);
const humanVictory = (arms) => clip('victory', 1.4, [
  K(0),
  K(0.45, arms, legs(-0.15, 0.2, 0.1, 0.05), { spine: [-0.15, 0, 0], head: [-0.25, 0, 0], 'cape.1': [0.2, 0, 0], 'cape.2': [0.15, 0, 0] }),
  K(0.9, arms, legs(-0.12, 0.15, 0.08, 0.05), { spine: [-0.08, 0.1, 0], head: [-0.2, 0.15, 0], 'cape.1': [0.12, 0, 0.04] }),
  K(1.4, arms, legs(-0.15, 0.2, 0.1, 0.05), { spine: [-0.1, 0, 0], head: [-0.22, 0, 0], 'cape.1': [0.12, 0, 0] }),
]);
const humanCheer = (arms) => clip('cheer', 1.0, [
  K(0),
  K(0.22, crouch(0.1), scale(arms, 0.6), { spine: [0.1, 0, 0], head: [-0.05, 0, 0] }),
  K(0.45, arms, { spine: [-0.15, 0, 0], head: [-0.3, 0, 0], 'cape.1': [0.25, 0, 0] }, O({ hips: [0, 0.05, 0] })),
  K(0.7, crouch(0.06), arms, { spine: [-0.05, 0, 0], head: [-0.2, 0, 0], 'cape.1': [0.15, 0, 0] }),
  K(1.0, arms, { spine: [-0.1, 0, 0], head: [-0.25, 0, 0], 'cape.1': [0.1, 0, 0] }),
]);

// ---------------------------------------------------------------- weapon poses per humanoid type
const W = {
  p: {
    ready: [G('p', -0.45, -0.95, 1.25), LA('p', -0.7, -1.0, -0.3, 0.15)],
    run: [G('p', -0.35, -0.8, 0.9)],
    block: [G('p', -0.3, -0.9, 0.6), LA('p', -1.25, -1.05, -0.35, 0.2)],
    victory: [G('p', -2.8, -0.25, 0.1), LA('p', -0.6, -0.9, 0, 0.4)],
    cheer: [G('p', -2.9, -0.1, 0.0, -0.25), LA('p', -2.7, -0.3, 0, 0.3)],
    alert: [G('p', -0.4, -0.9, 1.0), LA('p', -1.1, -1.0, -0.3, 0.2)],
  },
  k: {
    ready: [G('k', -0.7, -0.9, 1.0, -0.15), LA('k', -0.5, -1.2, 0, 0.15)],
    run: [G('k', -0.4, -0.9, 0.8)],
    block: [G('k', -2.0, -1.0, 0.9, -0.3), LA('k', -0.9, -1.2, -0.2, 0.25)],
    victory: [G('k', -2.9, -0.2, 0.0), LA('k', -0.3, -1.0, 0, 0.4)],
    cheer: [G('k', -2.9, -0.1, 0.0, -0.25), LA('k', -2.8, -0.2, 0, 0.3)],
    alert: [G('k', -0.8, -0.9, 1.1, -0.15), LA('k', -0.6, -1.1, 0, 0.2)],
  },
  a: {
    ready: [G('a', -0.55, -0.9, 1.25), LA('a', -0.75, -0.9, -0.2, 0.15)],
    run: [G('a', -0.3, -0.8, 0.8)],
    block: [G('a', -0.4, -0.8, 0.2), LA('a', -1.25, -1.05, -0.35, 0.2)],
    victory: [G('a', -2.8, -0.2, 0.05), LA('a', -0.5, -0.8, 0, 0.3)],
    cheer: [G('a', -2.9, -0.1, 0.0, -0.25), LA('a', -2.7, -0.3, 0, 0.3)],
    alert: [G('a', -0.5, -0.9, 1.0), LA('a', -1.1, -1.0, -0.3, 0.2)],
  },
};

// ---------------------------------------------------------------- humanoid attacks
const ATK = {
  p: [
    atk('thrust', 1.0, 0.48, [
      K(0),
      K(0.3, G('p', 0.45, -1.4, 1.45), LA('p', -0.6, -0.9, -0.2, 0.1), { spine: [0.05, -0.35, 0] }, legs(-0.3, 0.35, 0.15, 0.1, -0.05)),
      K(0.48, G('p', -1.35, -0.05, 1.55), LA('p', -0.4, -0.8, 0, 0.3), { spine: [0.22, 0.3, 0], head: [-0.15, -0.2, 0], 'cape.1': [0.3, 0, 0] }, legs(-0.75, 0.85, 0.45, 0.2, 0.22)),
      K(0.68, G('p', -1.1, -0.2, 1.5), { spine: [0.15, 0.2, 0], 'cape.1': [0.2, 0, 0] }, legs(-0.55, 0.65, 0.3, 0.15, 0.16)),
      K(1.0),
    ]),
    atk('overhead thrust', 1.1, 0.6, [
      K(0),
      K(0.38, G('p', -2.7, -0.7, 2.2), LA('p', -0.9, -0.9, -0.2, 0.2), { spine: [-0.18, -0.2, 0], head: [-0.15, 0, 0] }, legs(-0.2, 0.25, 0.1, 0.1, -0.05)),
      K(0.6, G('p', -1.7, 0.0, 2.15), LA('p', -0.6, -0.8, 0, 0.3), { spine: [0.4, 0.15, 0], head: [-0.25, 0, 0], 'cape.1': [0.35, 0, 0] }, legs(-0.7, 0.9, 0.4, 0.25, 0.18)),
      K(0.8, G('p', -1.5, -0.1, 2.0), { spine: [0.3, 0.1, 0], 'cape.1': [0.2, 0, 0] }, legs(-0.5, 0.7, 0.3, 0.2, 0.12)),
      K(1.1),
    ]),
    atk('sweep', 1.0, 0.52, [
      K(0),
      K(0.3, G('p', -1.0, -0.4, 1.55, -0.6), { spine: [0.05, 0.75, 0], chest: [0, 0.25, 0], head: [0, -0.5, 0], 'cape.1': [0.1, 0, -0.2] }, legs(-0.25, 0.35, 0.25, 0.3)),
      K(0.52, G('p', -1.25, -0.15, 1.6, -0.3), { spine: [0.15, -0.55, 0], chest: [0, -0.25, 0], head: [0, 0.3, 0], 'cape.1': [0.25, 0, 0.25] }, legs(-0.5, 0.6, 0.35, 0.2, 0.1)),
      K(0.72, G('p', -1.0, -0.3, 1.5, -0.5), { spine: [0.1, -0.7, 0], chest: [0, -0.2, 0], 'cape.1': [0.15, 0, 0.15] }, legs(-0.4, 0.5, 0.3, 0.2, 0.07)),
      K(1.0),
    ]),
    atk('shield bash + stab', 1.2, 0.72, [
      K(0),
      K(0.28, LA('p', -1.35, -0.45, -0.45, 0.1), G('p', 0.2, -1.2, 1.4), { spine: [0.2, -0.4, 0], head: [0, 0.3, 0] }, legs(-0.55, 0.6, 0.3, 0.15, 0.18)),
      K(0.45, LA('p', -1.1, -0.7, -0.3, 0.1), G('p', 0.4, -1.5, 1.45), { spine: [0.1, -0.3, 0] }, legs(-0.5, 0.55, 0.3, 0.15, 0.15)),
      K(0.72, LA('p', -0.7, -0.9, -0.1, 0.3), G('p', -1.3, -0.05, 1.6), { spine: [0.25, 0.3, 0], head: [-0.1, -0.2, 0], 'cape.1': [0.3, 0, 0] }, legs(-0.75, 0.85, 0.45, 0.2, 0.28)),
      K(0.92, G('p', -1.1, -0.2, 1.5), { spine: [0.15, 0.15, 0] }, legs(-0.55, 0.65, 0.3, 0.15, 0.2)),
      K(1.2),
    ]),
    atk('charge lunge', 1.4, 0.868, [
      K(0),
      K(0.2, G('p', -0.6, -0.9, 1.4), { spine: [0.25, 0, 0], 'cape.1': [0.3, 0, 0] }, legs(-0.6, 0.9, 0.4, 0.2, 0.08)),
      K(0.4, G('p', -0.6, -0.9, 1.4), { spine: [0.3, 0, 0], 'cape.1': [0.45, 0, 0], 'cape.2': [0.3, 0, 0] }, legs(0.4, 0.2, -0.6, 0.9, 0.2)),
      K(0.6, G('p', -0.3, -1.2, 1.45), LA('p', -0.8, -0.9, -0.2, 0.15), { spine: [0.3, -0.2, 0], 'cape.1': [0.5, 0, 0] }, legs(-0.5, 0.8, 0.35, 0.2, 0.32)),
      K(0.868, G('p', -1.5, 0.05, 1.57), LA('p', -0.3, -0.7, 0, 0.35), { spine: [0.35, 0.35, 0], head: [-0.2, -0.2, 0], 'cape.1': [0.55, 0, 0], 'cape.2': [0.4, 0, 0] }, legs(-0.9, 0.95, 0.55, 0.2, 0.48)),
      K(1.08, G('p', -1.2, -0.15, 1.5), { spine: [0.2, 0.15, 0], 'cape.1': [0.3, 0, 0] }, legs(-0.6, 0.7, 0.35, 0.2, 0.36)),
      K(1.4),
    ]),
  ],
  k: [
    atk('diagonal cut', 1.0, 0.5, [
      K(0),
      K(0.34, G('k', -2.6, -0.7, -0.6, -0.5), LA('k', -0.5, -1.0, 0, 0.35), { spine: [-0.12, -0.45, 0], chest: [0, -0.15, 0], head: [0, 0.3, 0] }, legs(-0.25, 0.3, 0.15, 0.1, -0.04)),
      K(0.5, G('k', -0.55, -0.1, 1.9, 0.35), LA('k', -0.2, -0.6, 0, 0.6), { spine: [0.35, 0.45, 0], chest: [0.1, 0.15, 0], head: [-0.2, -0.3, 0], 'cape.1': [0.35, 0, 0.2] }, legs(-0.7, 0.8, 0.4, 0.2, 0.2)),
      K(0.7, G('k', -0.4, -0.1, 1.8, 0.45), { spine: [0.25, 0.5, 0], 'cape.1': [0.25, 0, 0.15] }, legs(-0.55, 0.65, 0.3, 0.15, 0.15)),
      K(1.0),
    ]),
    atk('thrust', 0.9, 0.405, [
      K(0),
      K(0.22, G('k', 0.35, -1.7, 1.5), LA('k', -0.6, -0.6, 0, 0.5), { spine: [0, -0.45, 0], head: [0, 0.35, 0] }, legs(-0.3, 0.4, 0.2, 0.15, -0.06)),
      K(0.405, G('k', -1.55, 0.05, 1.57), LA('k', 0.4, -0.2, 0, 0.5), { spine: [0.25, 0.35, 0], head: [-0.15, -0.3, 0], 'cape.1': [0.35, 0, 0] }, legs(-0.9, 0.95, 0.55, 0.2, 0.3)),
      K(0.6, G('k', -1.35, -0.1, 1.5), { spine: [0.15, 0.25, 0], 'cape.1': [0.2, 0, 0] }, legs(-0.65, 0.75, 0.4, 0.2, 0.22)),
      K(0.9),
    ]),
    atk('spinning cut', 1.3, 0.754, [
      K(0),
      K(0.35, G('k', -1.2, -0.9, 0.9, -0.2), LA('k', -0.4, -1.1, 0, 0.3), { hips: [0, -1.0, 0], spine: [0.1, -0.6, 0], chest: [0, -0.35, 0], head: [0, 0.7, 0], 'cape.1': [0.2, 0, 0.2] }, legs(-0.4, 0.6, 0.25, 0.3, -0.02)),
      K(0.6, G('k', -1.5, 0.0, 1.4, -1.1), { hips: [0, 0.2, 0], spine: [0.1, 0.3, 0], chest: [0, 0.2, 0], head: [0, -0.1, 0], 'cape.1': [0.5, 0, -0.4], 'cape.2': [0.5, 0, -0.3] }, legs(-0.3, 0.4, 0.3, 0.4)),
      K(0.754, G('k', -1.4, -0.05, 1.6, -0.4), { hips: [0, 0.55, 0], spine: [0.2, 0.45, 0], chest: [0, 0.15, 0], head: [-0.1, -0.4, 0], 'cape.1': [0.6, 0, -0.3], 'cape.2': [0.4, 0, -0.2] }, legs(-0.6, 0.7, 0.35, 0.2, 0.12)),
      K(0.98, G('k', -0.9, -0.3, 1.7, 0.2), { hips: [0, 0.45, 0], spine: [0.15, 0.35, 0], 'cape.1': [0.3, 0, 0] }, legs(-0.45, 0.55, 0.3, 0.2, 0.08)),
      K(1.3),
    ]),
    atk('two-handed overhead', 1.2, 0.66, [
      K(0),
      K(0.4, G('k', -2.9, -0.55, -0.7, 0.15), LA('k', -2.8, -0.6, 0, -0.3), { spine: [-0.25, 0, 0], head: [-0.15, 0, 0], 'cape.1': [0.1, 0, 0] }, legs(-0.2, 0.2, 0.15, 0.1)),
      K(0.66, G('k', -0.9, -0.05, 1.85, 0.15), LA('k', -0.95, -0.15, 0, -0.35), { spine: [0.5, 0, 0], head: [-0.3, 0, 0], 'cape.1': [0.45, 0, 0], 'cape.2': [0.3, 0, 0] }, legs(-0.8, 1.0, 0.45, 0.35, 0.12)),
      K(0.86, G('k', -0.8, -0.1, 1.8, 0.15), LA('k', -0.85, -0.2, 0, -0.35), { spine: [0.42, 0, 0], 'cape.1': [0.3, 0, 0] }, legs(-0.7, 0.9, 0.4, 0.3, 0.1)),
      K(1.2),
    ]),
  ],
  a: [
    atk('ji hook pull', 1.1, 0.638, [
      K(0),
      K(0.35, G('a', -1.3, -0.05, 1.45), LA('a', -0.8, -0.6, 0, 0.2), { spine: [0.3, 0.2, 0], head: [-0.15, 0, 0] }, legs(-0.7, 0.8, 0.4, 0.2, 0.2)),
      K(0.638, G('a', 0.25, -1.5, 1.25), LA('a', -0.3, -0.9, 0, 0.3), { spine: [-0.25, -0.3, 0], head: [0.05, 0.2, 0], 'cape.1': [0.25, 0, 0] }, legs(-0.15, 0.3, 0.4, 0.6, -0.12)),
      K(0.85, G('a', 0.1, -1.2, 1.0), { spine: [-0.12, -0.15, 0] }, legs(-0.1, 0.2, 0.25, 0.4, -0.08)),
      K(1.1),
    ]),
    atk('ji thrust', 1.0, 0.46, [
      K(0),
      K(0.26, G('a', 0.3, -1.5, 1.5), LA('a', -0.4, -1.3, 0, -0.1), { spine: [0, -0.3, 0] }, legs(-0.3, 0.4, 0.2, 0.15, -0.06)),
      K(0.46, G('a', -1.45, 0.0, 1.55), LA('a', -1.3, -0.3, 0, -0.25), { spine: [0.3, 0.2, 0], head: [-0.2, -0.1, 0], 'cape.1': [0.3, 0, 0] }, legs(-0.85, 0.95, 0.5, 0.2, 0.3)),
      K(0.66, G('a', -1.2, -0.1, 1.5), LA('a', -1.0, -0.5, 0, -0.2), { spine: [0.2, 0.1, 0] }, legs(-0.6, 0.7, 0.35, 0.2, 0.2)),
      K(1.0),
    ]),
    atk('shield bash', 0.9, 0.396, [
      K(0),
      K(0.22, LA('a', -0.6, -1.4, -0.4, 0.3), G('a', -0.2, -0.6, 0.3), { spine: [-0.05, 0.4, 0], head: [0, -0.2, 0] }, legs(-0.3, 0.4, 0.2, 0.2, -0.05)),
      K(0.396, LA('a', -1.45, -0.35, -0.5, 0.05), G('a', -0.1, -0.5, 0.4), { spine: [0.3, -0.35, 0.05], head: [-0.1, 0.25, 0], 'cape.1': [0.3, 0, 0] }, legs(-0.75, 0.85, 0.45, 0.2, 0.3)),
      K(0.6, LA('a', -1.2, -0.5, -0.4, 0.1), { spine: [0.18, -0.2, 0] }, legs(-0.5, 0.6, 0.3, 0.15, 0.18)),
      K(0.9),
    ]),
    atk('sweep', 1.1, 0.572, [
      K(0),
      K(0.36, G('a', -0.9, -0.6, 1.75, -0.5), LA('a', -0.9, -0.9, 0, -0.2), { spine: [0.15, 0.8, 0], chest: [0, 0.2, 0], head: [0, -0.6, 0], 'cape.1': [0.1, 0, -0.2] }, crouch(0.12)),
      K(0.572, G('a', -1.1, -0.3, 1.85, -0.3), LA('a', -1.0, -0.6, 0, -0.3), { spine: [0.3, -0.6, 0], chest: [0, -0.25, 0], head: [0, 0.35, 0], 'cape.1': [0.3, 0, 0.25] }, crouch(0.18, 0.08)),
      K(0.8, G('a', -0.9, -0.4, 1.7, -0.5), { spine: [0.2, -0.75, 0], chest: [0, -0.2, 0], 'cape.1': [0.2, 0, 0.15] }, crouch(0.14, 0.04)),
      K(1.1),
    ]),
  ],
};

function humanSuite(type) {
  const w = W[type];
  const set = {
    spawn: clip('spawn', 0.8, [
      K(0, crouch(0.3), { spine: [0.35, 0, 0], head: [0.2, 0, 0], 'cape.1': [0.4, 0, 0], 'cape.2': [0.3, 0, 0] }),
      K(0.36, { spine: [-0.08, 0, 0], head: [-0.1, 0, 0], 'cape.1': [-0.05, 0, 0] }, O({ hips: [0, 0.035, 0] })),
      K(0.56, crouch(0.06), { spine: [0.08, 0, 0], 'cape.1': [0.25, 0, 0], 'cape.2': [0.2, 0, 0] }),
      K(0.8),
    ]),
    idle: loopClip('idle', 2.4, (ph) => humanIdle(ph)),
    ready: loopClip('ready', 1.2, (ph) => humanReady(ph, w.ready)),
    walk: loopClip('walk', 0.9, (ph) => humanGait(ph, 0.42, 0.04, 0.8)),
    run: loopClip('run', 0.56, (ph) => [humanGait(ph, 0.72, 0.2, 1.0), w.run]),
    turn: humanTurn(),
    block: humanBlock(w.block),
    hit: humanHit(),
    defeat: humanDefeat(),
    victory: humanVictory(w.victory),
    alert: loopClip('alert', 2.4, (ph) => humanAlert(ph, w.alert)),
    cheer: humanCheer(w.cheer),
  };
  return addAttacks(set, ATK[type]);
}
function addAttacks(set, list) {
  list.forEach((a, i) => { a.name = 'attack_' + (i + 1); set[a.name] = a; });
  return set;
}

// ---------------------------------------------------------------- quadruped pieces
const HN = (pre) => pre === 'horse'
  ? { body: 'horse.body', neck: 'horse.neck', head: 'horse.head', tail: 'horse.tail', leg: (k) => 'leg.' + k }
  : { body: pre + '.body', neck: pre + '.neck', head: pre + '.head', tail: pre + '.tail', leg: (k) => pre + '.' + k };

// Four legs swinging with per-leg phase; returns rotations and the mean hoof rise (for body drop).
function quadLegs(name, phases, ph, A, kneeF, kneeB) {
  const r = {};
  let drop = 0;
  for (const k of ['FL', 'FR', 'BL', 'BR']) {
    const p = phases[k], s = sn(ph, 1, -p), c = cs(ph, 1, -p);
    r[name(k + '.u')] = [-A * s, 0, 0];
    r[name(k + '.l')] = [(k[0] === 'F' ? kneeF : kneeB) * pos(c), 0, 0];
    drop += 1 - Math.cos(A * s);
  }
  return { r, drop: drop / 4 };
}
function gallopPiece(pre, ph, amp, lift = 0.06) {
  const N = HN(pre);
  const a = cs(ph), b = cs(ph, 1, 0.14);
  return {
    r: {
      [N.leg('FL.u')]: [-a * amp, 0, 0], [N.leg('FR.u')]: [-b * amp, 0, 0],
      [N.leg('BL.u')]: [b * amp, 0, 0], [N.leg('BR.u')]: [a * amp, 0, 0],
      [N.leg('FL.l')]: [pos(a) * amp * 1.4, 0, 0], [N.leg('FR.l')]: [pos(b) * amp * 1.4, 0, 0],
      [N.leg('BL.l')]: [-pos(-b) * amp, 0, 0], [N.leg('BR.l')]: [-pos(-a) * amp, 0, 0],
      [N.body]: [0.06 * a * amp, 0, 0], [N.neck]: [0.15 * b * amp, 0, 0], [N.head]: [-0.08 * b * amp, 0, 0],
      [N.tail]: [0.35 * amp + 0.08 * sn(ph, 2), 0.06 * sn(ph), 0],
    },
    o: { [N.body]: [0, lift * amp * (0.5 - 0.5 * cs(ph, 2)), 0] },
  };
}
function horseWalkPiece(pre, ph, A = 0.3) {
  const N = HN(pre);
  const L = quadLegs(N.leg, { BL: 0, FL: 0.25, BR: 0.5, FR: 0.75 }, ph, A, 1.6 * A, -1.0 * A);
  return {
    r: { ...L.r, [N.body]: [0.015 * sn(ph, 2), 0.02 * sn(ph), 0], [N.neck]: [0.07 * sn(ph, 2, 0.1), 0, 0], [N.head]: [-0.05 * sn(ph, 2, 0.1), 0, 0], [N.tail]: [0.1, 0.15 * sn(ph), 0] },
    o: { [N.body]: [0, -L.drop, 0] },
  };
}
const horseIdlePiece = (pre, ph) => {
  const N = HN(pre);
  return {
    [N.neck]: [0.04 * sn(ph), 0.05 * sn(ph, 1, 0.25), 0], [N.head]: [0.06 * sn(ph, 1, 0.1), 0.04 * sn(ph, 1, 0.3), 0],
    [N.tail]: [0.05 * sn(ph, 2), 0.2 * sn(ph), 0], [N.body]: [0.006 * sn(ph, 2), 0, 0],
  };
};
// Rear: body pitched nose-up by ang, lifted so that the hind hooves stay planted.
function rear(pre, ang, { paw = 0, z = -0.06, front = 1 } = {}) {
  const N = HN(pre);
  const hz = pre === 'horse' ? 0.6 : 0.48, hy = 0.08;
  const lift = hz * Math.sin(ang) - hy * (1 - Math.cos(ang));
  return {
    r: {
      [N.body]: [-ang, 0, 0], [N.leg('BL.u')]: [ang, 0, 0], [N.leg('BR.u')]: [ang, 0, 0],
      [N.leg('BL.l')]: [-0.15 * ang, 0, 0], [N.leg('BR.l')]: [-0.15 * ang, 0, 0],
      [N.leg('FL.u')]: [(-1.2 - 0.3 * paw) * front, 0, 0], [N.leg('FL.l')]: [1.6 * front, 0, 0],
      [N.leg('FR.u')]: [(-0.95 + 0.3 * paw) * front, 0, 0], [N.leg('FR.l')]: [1.4 * front, 0, 0],
      [N.neck]: [-0.3 * front, 0, 0], [N.head]: [-0.15 * front, 0, 0], [N.tail]: [0.5 * front, 0, 0],
    },
    o: { [N.body]: [0, lift, z] },
  };
}
// Horse kneeling / lying down (no gore): forelegs folded under, hind legs tucked, head low.
function horseDown(pre, { drop, pitch = 0.2, roll = 0, fu = -1.05, fl = 2.3, bu = -1.15, bl = 1.8 } = {}) {
  const N = HN(pre);
  return {
    r: {
      [N.body]: [pitch, 0, roll], [N.leg('FL.u')]: [fu, 0, 0], [N.leg('FL.l')]: [fl, 0, 0], [N.leg('FR.u')]: [fu + 0.05, 0, 0], [N.leg('FR.l')]: [fl - 0.05, 0, 0],
      [N.leg('BL.u')]: [bu, 0, 0], [N.leg('BL.l')]: [bl, 0, 0], [N.leg('BR.u')]: [bu + 0.05, 0, 0], [N.leg('BR.l')]: [bl - 0.05, 0, 0],
      [N.neck]: [0.45, 0, 0], [N.head]: [0.3, 0, 0], [N.tail]: [-0.2, 0, 0],
    },
    o: { [N.body]: [0, -drop, 0] },
  };
}
function horseBent(pre, k, dy) {   // all four legs flexed (landing / crouch) with matching body drop
  const N = HN(pre);
  return {
    r: { [N.leg('FL.u')]: [-k, 0, 0], [N.leg('FL.l')]: [2 * k, 0, 0], [N.leg('FR.u')]: [-k, 0, 0], [N.leg('FR.l')]: [2 * k, 0, 0],
      [N.leg('BL.u')]: [k, 0, 0], [N.leg('BL.l')]: [-2 * k, 0, 0], [N.leg('BR.u')]: [k, 0, 0], [N.leg('BR.l')]: [-2 * k, 0, 0] },
    o: { [N.body]: [0, dy, 0] },
  };
}

// ---------------------------------------------------------------- Mã: horse + rider
const HB = 'horse.body';
const riderLean = (x, y = 0, z = 0) => ({ spine: [x, y, z], 'cape.1': [0.2 + x, 0, 0], 'cape.2': [0.15, 0, 0] });

function horseSuite() {
  const set = {
    spawn: clip('spawn', 0.8, [
      K(0, { 'leg.FL.u': [-0.6, 0, 0], 'leg.FL.l': [1.1, 0, 0], 'leg.FR.u': [-0.5, 0, 0], 'leg.FR.l': [1.0, 0, 0], 'leg.BL.u': [0.5, 0, 0], 'leg.BL.l': [-0.6, 0, 0], 'leg.BR.u': [0.45, 0, 0], 'leg.BR.l': [-0.55, 0, 0], [HB]: [-0.1, 0, 0], 'horse.tail': [0.5, 0, 0], spine: [-0.1, 0, 0], 'cape.1': [0.6, 0, 0] }, O({ [HB]: [0, 0.18, 0] })),
      K(0.35, horseBent('horse', 0.3, -0.04), { 'horse.neck': [0.15, 0, 0], spine: [0.2, 0, 0], head: [0.1, 0, 0], 'cape.1': [0.35, 0, 0] }),
      K(0.55, { 'horse.neck': [-0.12, 0, 0], 'horse.head': [-0.1, 0, 0], spine: [-0.05, 0, 0], 'cape.1': [0.15, 0, 0] }),
      K(0.8),
    ]),
    idle: loopClip('idle', 2.4, (ph) => [horseIdlePiece('horse', ph), humanIdle(ph), { 'cape.1': [0.12, 0, 0] }]),
    ready: loopClip('ready', 1.2, (ph) => [{
      'horse.neck': [-0.1 + 0.08 * sn(ph, 1, 0.1), 0.06 * sn(ph), 0], 'horse.head': [0.05 * sn(ph, 2), 0, 0],
      'leg.FL.u': [-0.45 * pos(sn(ph)), 0, 0], 'leg.FL.l': [0.9 * pos(sn(ph)), 0, 0], 'horse.tail': [0.15, 0.25 * sn(ph), 0],
      spine: [0.15, 0, 0], head: [-0.12, 0.05 * sn(ph), 0], 'cape.1': [0.25, 0, 0.04 * sn(ph)], 'cape.2': [0.15, 0, 0],
    }, G('n', -0.8, -0.5, 1.35), LA('n', -0.6, -0.9, -0.1, 0.1)]),
    walk: loopClip('walk', 1.0, (ph) => [horseWalkPiece('horse', ph, 0.3), { spine: [0.04, 0, 0.03 * sn(ph)], head: [0, -0.04 * sn(ph), 0], 'cape.1': [0.2, 0, 0.03 * sn(ph)], 'cape.2': [0.15, 0, 0] }]),
    run: loopClip('run', 0.5, (ph) => [gallopPiece('horse', ph, 0.85), G('n', -0.6, -0.4, 1.2), { spine: [0.15 + 0.05 * sn(ph, 1, 0.2), 0, 0], head: [-0.15, 0, 0], 'cape.1': [0.6, 0, 0.05 * sn(ph)], 'cape.2': [0.4, 0, 0] }]),
    turn: clip('turn', 0.6, [
      K(0),
      K(0.2, { [HB]: [0, 0.1, 0], 'horse.neck': [0, 0.3, 0], 'horse.head': [0, 0.15, 0], 'leg.FL.u': [-0.4, 0, 0.1], 'leg.FL.l': [0.7, 0, 0], 'leg.BR.u': [0.3, 0, 0], spine: [0, 0.2, 0], head: [0, 0.3, 0], 'cape.1': [0.2, 0, 0.15] }),
      K(0.4, { [HB]: [0, 0.05, 0], 'horse.neck': [0, 0.15, 0], 'leg.FR.u': [-0.4, 0, 0], 'leg.FR.l': [0.7, 0, 0], 'leg.BL.u': [0.3, 0, 0], spine: [0, 0.1, 0], head: [0, 0.12, 0] }),
      K(0.6),
    ]),
    block: clip('block', 0.7, [
      K(0),
      K(0.18, rear('horse', 0.15, { front: 0.4, z: -0.1 }), LA('n', -1.3, -1.05, -0.35, 0.2), G('n', -0.3, -0.8, 0.6), { spine: [-0.1, -0.2, 0], head: [0.05, 0.1, 0] }),
      K(0.5, rear('horse', 0.1, { front: 0.3, z: -0.08 }), LA('n', -1.25, -1.05, -0.35, 0.2), G('n', -0.3, -0.8, 0.6), { spine: [-0.06, -0.15, 0] }),
      K(0.7),
    ]),
    hit: clip('hit', 0.6, [
      K(0),
      K(0.15, rear('horse', 0.35, { front: 0.6, z: -0.12 }), { 'horse.neck': [-0.4, 0.3, 0], spine: [-0.4, 0.1, 0], head: [-0.3, 0, 0], 'upperarm.L': [-0.2, 0, 0.4], 'upperarm.R': [-0.2, 0, -0.4], 'cape.1': [0.5, 0, 0] }),
      K(0.38, rear('horse', 0.1, { front: 0.2, z: -0.05 }), { spine: [-0.12, 0, 0], head: [-0.08, 0, 0] }),
      K(0.6),
    ]),
    defeat: clip('defeat', 1.4, [
      K(0),
      K(0.3, { [HB]: [0.12, 0, 0.04], 'horse.neck': [0.3, 0, 0], 'leg.FL.u': [-0.35, 0, 0], 'leg.FL.l': [0.8, 0, 0], spine: [-0.3, 0, 0], head: [-0.2, 0, 0], 'cape.1': [0.4, 0, 0] }),
      K(0.8, horseDown('horse', { drop: 0.36, pitch: 0.28, fu: -1.2, fl: 2.4, bu: -0.3, bl: 0.6 }), { spine: [0.35, 0, 0], head: [0.3, 0, 0], 'upperarm.L': [0.1, 0, 0.2], 'upperarm.R': [0.1, 0, -0.2] }),
      K(1.4, horseDown('horse', { drop: 0.72, pitch: 0.18, roll: 0.2, fu: -1.53, fl: 2.9, bu: -1.36, bl: 2.36 }), { spine: [0.65, 0, 0.1], head: [0.5, 0, 0], 'upperarm.L': [0.3, 0, 0.1], 'upperarm.R': [0.3, 0, -0.1], 'forearm.L': [0.3, 0, 0], 'forearm.R': [0.3, 0, 0], 'cape.1': [-0.1, 0, 0] }),
    ]),
    victory: clip('victory', 1.4, [
      K(0),
      K(0.5, rear('horse', 0.6, { paw: 1 }), G('n', -2.8, -0.2, 0.1), { spine: [0.3, 0, 0], head: [-0.3, 0, 0], 'cape.1': [0.6, 0, 0] }),
      K(1.0, { [HB]: [0.05, 0, 0], 'horse.neck': [-0.15, 0, 0] }, G('n', -2.7, -0.2, 0.1), { spine: [-0.05, 0, 0], head: [-0.2, 0, 0], 'cape.1': [0.3, 0, 0] }),
      K(1.4, { 'horse.neck': [-0.1, 0, 0], 'horse.head': [-0.05, 0, 0] }, G('n', -2.8, -0.2, 0.1), { spine: [-0.08, 0, 0], head: [-0.22, 0, 0], 'cape.1': [0.2, 0, 0] }),
    ]),
    alert: loopClip('alert', 2.0, (ph) => [{
      'horse.neck': [-0.15, 0.2 * sn(ph), 0], 'horse.head': [-0.05, 0.15 * sn(ph, 1, 0.1), 0],
      'leg.FR.u': [-0.3 * pos(sn(ph, 2)), 0, 0], 'leg.FR.l': [0.6 * pos(sn(ph, 2)), 0, 0], 'horse.tail': [0.2, 0.3 * sn(ph, 2), 0],
      spine: [0.06, 0.15 * sn(ph, 1, 0.05), 0], head: [0, 0.4 * sn(ph, 1, 0.12), 0], 'cape.1': [0.2, 0, 0.03 * sn(ph)],
    }, LA('n', -0.9, -1.0, -0.2, 0.15), G('n', -0.6, -0.6, 1.0)]),
    cheer: clip('cheer', 1.0, [
      K(0),
      K(0.45, rear('horse', 0.22, { front: 0.5 }), G('n', -2.9, -0.1, 0, -0.25), LA('n', -2.8, -0.2, 0, 0.3), { spine: [0.05, 0, 0], head: [-0.3, 0, 0] }),
      K(0.75, { 'horse.neck': [-0.2, 0, 0], 'horse.head': [-0.1, 0, 0] }, G('n', -2.9, -0.1, 0, -0.25), LA('n', -2.8, -0.2, 0, 0.3), { head: [-0.25, 0, 0] }),
      K(1.0, G('n', -2.9, -0.1, 0, -0.25), LA('n', -2.8, -0.2, 0, 0.3), { spine: [-0.08, 0, 0], head: [-0.25, 0, 0] }),
    ]),
  };
  return addAttacks(set, [
    atk('lance charge', 1.0, 0.55, [
      K(0),
      K(0.3, rear('horse', 0.55), G('n', 0.2, -1.0, 0.9), { spine: [-0.05, 0, 0], 'cape.1': [0.4, 0, 0] }),
      K(0.55, { [HB]: [0.12, 0, 0], 'leg.FL.u': [-0.5, 0, 0], 'leg.FR.u': [-0.3, 0, 0], 'leg.FL.l': [0.3, 0, 0], 'leg.BL.u': [0.25, 0, 0], 'leg.BR.u': [0.35, 0, 0], 'horse.neck': [0.2, 0, 0], spine: [0.35, 0, 0], 'cape.1': [0.8, 0, 0], 'cape.2': [0.5, 0, 0] },
        G('n', -1.0, -0.1, 1.5), LA('n', -0.2, -0.6, 0, 0.3), O({ [HB]: [0, -0.02, 0.35] })),
      K(0.75, { [HB]: [0.05, 0, 0], spine: [0.2, 0, 0], 'cape.1': [0.5, 0, 0] }, G('n', -0.8, -0.2, 1.45), O({ [HB]: [0, 0, 0.25] })),
      K(1.0),
    ]),
    atk('side cut', 1.0, 0.5, [
      K(0),
      K(0.3, { [HB]: [0, -0.1, 0], 'horse.neck': [0, 0.25, 0], 'leg.FL.u': [0.2, 0, 0], 'leg.FR.u': [-0.3, 0, 0], 'leg.FR.l': [0.5, 0, 0] }, G('n', -2.6, -0.6, -0.5, -0.5), { spine: [-0.1, -0.3, -0.1], head: [0, -0.3, 0] }),
      K(0.5, { [HB]: [0, 0.12, 0], 'horse.neck': [0, 0.3, 0], 'leg.FL.u': [-0.3, 0, 0], 'leg.FL.l': [0.5, 0, 0], 'leg.BR.u': [0.25, 0, 0] }, G('n', -0.6, -0.1, 2.2, -0.6), { spine: [0.2, -0.3, 0.35], head: [0.1, -0.2, 0], 'cape.1': [0.4, 0, -0.2] }),
      K(0.72, { [HB]: [0, 0.06, 0], 'horse.neck': [0, 0.15, 0] }, G('n', -0.7, -0.2, 2.0, -0.5), { spine: [0.12, -0.2, 0.2] }),
      K(1.0),
    ]),
    atk('rear and strike', 1.2, 0.72, [
      K(0),
      K(0.35, rear('horse', 0.6, { z: -0.1 }), G('n', -2.5, -0.5, 1.9), { spine: [0.35, 0, 0], head: [-0.2, 0, 0], 'cape.1': [0.6, 0, 0] }),
      K(0.55, rear('horse', 0.7, { paw: 1, z: -0.1 }), G('n', -2.7, -0.5, 2.0), { spine: [0.4, 0, 0], head: [-0.25, 0, 0], 'cape.1': [0.7, 0, 0] }),
      K(0.72, { [HB]: [0.15, 0, 0], 'leg.FL.u': [-0.35, 0, 0], 'leg.FR.u': [-0.3, 0, 0], 'horse.neck': [0.25, 0, 0] }, G('n', -1.6, 0.1, 2.3), { spine: [0.45, 0, 0], head: [-0.25, 0, 0], 'cape.1': [0.5, 0, 0] }, O({ [HB]: [0, 0.03, 0.25] })),
      K(0.95, { [HB]: [0.05, 0, 0] }, G('n', -1.2, -0.1, 1.9), { spine: [0.2, 0, 0] }, O({ [HB]: [0, 0, 0.15] })),
      K(1.2),
    ]),
    shotClip('attack', 1.1, (u) => {
      const env = Math.sin(PI * u);
      const w = sm(seg(u, 0.05, 0.35)), v = sm(seg(u, 0.47, 0.77)), back = sm(seg(u, 0.8, 1));
      const e = w * (1 - back);
      const sweep = (0.7 * w - 1.5 * v) * (1 - back);
      return [
        scale(gallopPiece('horse', u * 2, 0.6, 0.05), env),
        scale(G('n', -1.25, -0.2, 1.5, -0.7), e),
        { spine: [0.15 * e, sweep, 0.1 * e], chest: [0, sweep * 0.35, 0], head: [0, -sweep * 0.5, 0], 'cape.1': [0.5 * env, 0, 0], 'cape.2': [0.35 * env, 0, 0] },
        O({ [HB]: [0, 0, 0.3 * env] }),
      ];
    }, 28, { label: 'ride-by sweep', impact: 0.62 }),
  ]);
}

// ---------------------------------------------------------------- Tượng: war elephant + mahout
const ears = (a, y = 0) => ({ 'ear.L': [0, -y, a], 'ear.R': [0, y, -a] });
const trunk = (a, b, c, side = 0) => ({ 'trunk.1': [a, 0, side], 'trunk.2': [b, 0, side * 0.7], 'trunk.3': [c, 0, side * 0.5] });
const eLegs = (fu, fl, bu, bl) => ({
  'eleg.FL.u': [fu, 0, 0], 'eleg.FL.l': [fl, 0, 0], 'eleg.FR.u': [fu, 0, 0], 'eleg.FR.l': [fl, 0, 0],
  'eleg.BL.u': [bu, 0, 0], 'eleg.BL.l': [bl, 0, 0], 'eleg.BR.u': [bu, 0, 0], 'eleg.BR.l': [bl, 0, 0],
});
const EB = 'ele.body';
const TRUMPET = trunk(-1.4, -0.8, -0.6);

function eleGait(ph, A, kf, kb, earA) {
  const L = quadLegs((k) => 'eleg.' + k, { BL: 0, FL: 0.08, BR: 0.5, FR: 0.58 }, ph, A, kf, kb);
  return {
    r: {
      ...L.r,
      [EB]: [0.01 * sn(ph, 2), 0.03 * sn(ph, 1, 0.25), 0.025 * sn(ph)],
      'ele.head': [0.04 * sn(ph, 2, 0.1), -0.04 * sn(ph, 1, 0.3), 0],
      ...trunk(-0.06 + 0.05 * sn(ph, 2), -0.06, -0.1, 0.16 * sn(ph, 1, 0.15)),
      ...ears(earA * (0.6 + 0.4 * sn(ph, 2))),
      'ele.tail': [0.1, 0, 0.25 * sn(ph)],
      spine: [0.02, 0, -0.04 * sn(ph)], head: [0, 0.04 * sn(ph), 0], 'cape.1': [0.1, 0, 0.03 * sn(ph)],
    },
    o: { [EB]: [0, -1.2 * L.drop - 0.01, 0] },
  };
}
const REAR_E = (k = 1) => ({
  r: {
    [EB]: [-0.36 * k, 0, 0], 'ele.head': [-0.25 * k, 0, 0], ...scale(TRUMPET, k), ...ears(0.7 * k),
    'eleg.FL.u': [-0.55 * k, 0, 0], 'eleg.FL.l': [0.9 * k, 0, 0], 'eleg.FR.u': [-0.75 * k, 0, 0], 'eleg.FR.l': [1.0 * k, 0, 0],
    'eleg.BL.u': [0.36 * k, 0, 0], 'eleg.BR.u': [0.36 * k, 0, 0], 'ele.tail': [0.4 * k, 0, 0],
    spine: [0.4 * k, 0, 0], 'cape.1': [0.4 * k, 0, 0],
  },
  o: { [EB]: [0, 0.21 * k, -0.12 * k] },
});

function elephantSuite() {
  const a0 = Math.acos(1 - 0.2 / 1.2);
  const set = {
    spawn: clip('spawn', 0.8, [
      K(0, eLegs(-a0, 2 * a0, -a0, 2 * a0), { 'ele.head': [0.15, 0, 0], ...trunk(0.1, 0.1, 0.1), spine: [0.3, 0, 0] }, O({ [EB]: [0, -0.2, 0] })),
      K(0.45, { 'ele.head': [-0.08, 0, 0], ...trunk(-0.3, -0.2, -0.2, 0.15), ...ears(0.4), spine: [-0.05, 0, 0] }),
      K(0.6, eLegs(-0.18, 0.36, -0.18, 0.36), { ...trunk(-0.1, 0, 0, -0.08), ...ears(0.2) }, O({ [EB]: [0, -0.02, 0] })),
      K(0.8),
    ]),
    idle: loopClip('idle', 3.0, (ph) => [{
      [EB]: [0.008 * sn(ph), 0, 0], 'ele.head': [0.03 * sn(ph, 1, 0.2), 0.05 * sn(ph, 1, 0.4), 0],
      ...ears(0.08 + 0.08 * sn(ph, 3)), ...trunk(-0.06 * sn(ph, 1, 0.1), -0.08 * sn(ph, 1, 0.2), -0.1 * sn(ph, 1, 0.3), 0.1 * sn(ph)),
      'ele.tail': [0.05 * sn(ph, 2), 0, 0.25 * sn(ph)],
    }, humanIdle(ph)]),
    ready: loopClip('ready', 1.4, (ph) => [{
      'ele.head': [0.12, 0.05 * sn(ph), 0], ...trunk(-0.35, -0.45, -0.6 + 0.1 * sn(ph, 1, 0.2), 0.08 * sn(ph)),
      ...ears(0.5 + 0.08 * sn(ph, 2)), 'eleg.FL.u': [-0.15 * pos(sn(ph)), 0, 0], 'eleg.FL.l': [0.3 * pos(sn(ph)), 0, 0],
      'ele.tail': [0.3, 0, 0.2 * sn(ph)], spine: [0.15, 0, 0], head: [-0.1, 0.05 * sn(ph), 0], 'cape.1': [0.15, 0, 0],
    }, G('b', -2.0, -0.6, 1.2), O({ [EB]: [0, 0, 0.04 * sn(ph)] })]),
    walk: loopClip('walk', 1.6, (ph) => eleGait(ph, 0.24, 0.3, 0.15, 0.2)),
    run: loopClip('run', 0.9, (ph) => [eleGait(ph, 0.4, 0.5, 0.3, 0.45), { [EB]: [0.04, 0, 0], ...trunk(-0.2, -0.1, -0.1), spine: [0.15, 0, 0], 'cape.1': [0.35, 0, 0] }]),
    turn: clip('turn', 0.6, [
      K(0),
      K(0.25, { [EB]: [0, 0.15, 0], 'ele.head': [0, 0.3, 0], ...trunk(-0.1, -0.1, -0.1, 0.3), ...ears(0.2), 'eleg.FL.u': [-0.25, 0, 0.06], 'eleg.FL.l': [0.4, 0, 0], 'eleg.BR.u': [0.15, 0, 0], spine: [0, 0.15, 0], head: [0, 0.25, 0] }),
      K(0.45, { [EB]: [0, 0.06, 0], 'ele.head': [0, 0.12, 0], ...trunk(0, 0, 0, 0.12), 'eleg.FR.u': [-0.25, 0, 0], 'eleg.FR.l': [0.4, 0, 0], 'eleg.BL.u': [0.15, 0, 0], spine: [0, 0.06, 0] }),
      K(0.6),
    ]),
    block: clip('block', 0.7, [
      K(0),
      K(0.2, { 'ele.head': [0.2, 0, 0], ...ears(0.6), ...trunk(0.2, 0.4, 0.5), 'eleg.FL.u': [-0.08, 0, 0.1], 'eleg.FR.u': [-0.08, 0, -0.1], 'eleg.BL.u': [-0.08, 0, 0], 'eleg.BR.u': [-0.08, 0, 0], spine: [0.4, 0, 0], head: [0.2, 0, 0] }, LA('b', -1.3, -1.1, -0.3, 0.2), O({ [EB]: [0, -0.01, -0.1] })),
      K(0.5, { 'ele.head': [0.18, 0, 0], ...ears(0.55), ...trunk(0.15, 0.35, 0.45), 'eleg.FL.u': [-0.08, 0, 0.1], 'eleg.FR.u': [-0.08, 0, -0.1], 'eleg.BL.u': [-0.08, 0, 0], 'eleg.BR.u': [-0.08, 0, 0], spine: [0.35, 0, 0] }, LA('b', -1.25, -1.1, -0.3, 0.2), O({ [EB]: [0, -0.01, -0.09] })),
      K(0.7),
    ]),
    hit: clip('hit', 0.6, [
      K(0),
      K(0.15, { [EB]: [-0.08, 0.1, 0], 'ele.head': [-0.25, -0.15, 0], ...ears(0.8), ...trunk(-0.6, -0.3, -0.2, -0.2), 'eleg.FL.u': [-0.1, 0, 0], 'eleg.FR.u': [-0.1, 0, 0], 'eleg.BL.u': [-0.02, 0, 0], 'eleg.BR.u': [-0.02, 0, 0], spine: [-0.4, 0.1, 0], head: [-0.3, 0, 0], 'upperarm.L': [-0.2, 0, 0.4] }, O({ [EB]: [0, 0.05, -0.12] })),
      K(0.38, { [EB]: [-0.02, 0.03, 0], 'ele.head': [-0.06, 0, 0], ...ears(0.3), ...trunk(-0.2, -0.1, 0), spine: [-0.1, 0, 0] }, O({ [EB]: [0, 0.01, -0.04] })),
      K(0.6),
    ]),
    defeat: clip('defeat', 1.4, [
      K(0),
      K(0.4, { [EB]: [0.03, 0, 0.06], 'ele.head': [-0.1, 0, 0], ...trunk(-0.6, -0.4, -0.3, 0.1), ...ears(0.5), spine: [-0.25, 0, 0], head: [-0.2, 0, 0] }),
      K(0.9, { [EB]: [0.12, 0, 0.03], 'ele.head': [0.05, 0, 0], ...trunk(-0.5, -0.3, -0.2), ...ears(0.25), 'eleg.FL.u': [-0.9, 0, 0], 'eleg.FL.l': [1.8, 0, 0], 'eleg.FR.u': [-0.85, 0, 0], 'eleg.FR.l': [1.75, 0, 0], 'eleg.BL.u': [-0.6, 0, 0], 'eleg.BL.l': [1.2, 0, 0], 'eleg.BR.u': [-0.6, 0, 0], 'eleg.BR.l': [1.2, 0, 0], spine: [0.3, 0, 0], head: [0.3, 0, 0] }, O({ [EB]: [0, -0.3, 0] })),
      K(1.4, { [EB]: [0.18, 0, 0], 'ele.head': [-0.1, 0, 0], ...trunk(-0.9, -0.5, -0.3), ...ears(0.1), 'ele.tail': [-0.1, 0, 0], ...eLegs(-1.05, 2.3, -1.16, 1.96), spine: [0.5, 0, 0.08], head: [0.4, 0, 0], 'upperarm.L': [0.25, 0, 0.1], 'upperarm.R': [0.25, 0, -0.1], 'cape.1': [-0.1, 0, 0] }, O({ [EB]: [0, -0.55, 0] })),
    ]),
    victory: clip('victory', 1.4, [
      K(0),
      K(0.55, REAR_E(1), G('b', -2.8, -0.2, 0.1)),
      K(1.05, { [EB]: [0.02, 0, 0], 'ele.head': [-0.2, 0, 0], ...TRUMPET, ...ears(0.5) }, G('b', -2.8, -0.2, 0.1), { head: [-0.2, 0, 0] }),
      K(1.4, { 'ele.head': [-0.18, 0, 0], ...TRUMPET, ...ears(0.4) }, G('b', -2.8, -0.2, 0.1), { head: [-0.2, 0, 0] }),
    ]),
    alert: loopClip('alert', 2.2, (ph) => [{
      'ele.head': [-0.05, 0.25 * sn(ph), 0], ...ears(0.45 + 0.15 * sn(ph, 3)),
      ...trunk(-0.5, -0.3 + 0.2 * sn(ph, 2), -0.5, 0.1 * sn(ph, 1, 0.2)), 'ele.tail': [0.3, 0, 0.3 * sn(ph, 2)],
      spine: [0.05, 0.15 * sn(ph, 1, 0.05), 0], head: [0, 0.4 * sn(ph, 1, 0.1), 0], 'cape.1': [0.12, 0, 0],
    }, G('b', -1.2, -0.6, 1.0)]),
    cheer: clip('cheer', 1.0, [
      K(0),
      K(0.4, { 'ele.head': [-0.2, 0, 0], ...TRUMPET, ...ears(0.7), 'eleg.FL.u': [-0.4, 0, 0], 'eleg.FL.l': [0.7, 0, 0] }, G('b', -2.9, -0.1, 0, -0.25), LA('b', -2.8, -0.2, 0, 0.3), { head: [-0.3, 0, 0] }),
      K(0.7, { 'ele.head': [-0.15, 0, 0], ...TRUMPET, ...ears(0.3) }, G('b', -2.9, -0.1, 0, -0.25), LA('b', -2.8, -0.2, 0, 0.3), { head: [-0.25, 0, 0] }),
      K(1.0, { 'ele.head': [-0.18, 0, 0], ...TRUMPET, ...ears(0.5) }, G('b', -2.9, -0.1, 0, -0.25), LA('b', -2.8, -0.2, 0, 0.3), { head: [-0.25, 0, 0] }),
    ]),
  };
  return addAttacks(set, [
    atk('trunk swipe', 1.2, 0.6, [
      K(0),
      K(0.35, { 'ele.head': [-0.12, 0.35, 0.05], ...trunk(-0.6, -0.4, -0.4, 0.75), ...ears(0.5, 0.1), [EB]: [0, 0.08, 0], spine: [0, -0.2, 0] }),
      K(0.6, { 'ele.head': [0.05, -0.4, -0.05], ...trunk(-0.75, -0.3, -0.2, -0.85), ...ears(0.6, 0.1), [EB]: [0, -0.1, 0], spine: [0.15, 0.2, 0] }, O({ [EB]: [0, 0, 0.12] })),
      K(0.85, { 'ele.head': [0, -0.25, 0], ...trunk(-0.45, -0.2, -0.1, -0.5), ...ears(0.3), spine: [0.08, 0.1, 0] }, O({ [EB]: [0, 0, 0.06] })),
      K(1.2),
    ]),
    atk('rear and stomp', 1.4, 0.84, [
      K(0),
      K(0.25, { [EB]: [0.03, 0, 0], 'ele.head': [0.1, 0, 0], ...trunk(-0.2, 0, 0), ...eLegs(-0.2, 0.4, -0.2, 0.4), spine: [0.1, 0, 0] }, O({ [EB]: [0, -0.03, 0] })),
      K(0.55, REAR_E(1), G('b', -2.2, -0.5, 1.6)),
      K(0.84, { [EB]: [0.03, 0, 0], 'ele.head': [0.15, 0, 0], ...trunk(-0.3, -0.3, -0.2), ...ears(0.4), 'eleg.FL.u': [-0.12, 0, 0], 'eleg.FR.u': [-0.08, 0, 0], 'eleg.BL.u': [-0.04, 0, 0], 'eleg.BR.u': [-0.04, 0, 0], spine: [-0.2, 0, 0] }, G('b', -1.2, -0.2, 2.0), O({ [EB]: [0, 0.015, 0.1] })),
      K(1.05, { [EB]: [0.02, 0, 0], 'ele.head': [0.08, 0, 0], spine: [-0.05, 0, 0] }, O({ [EB]: [0, 0, 0.05] })),
      K(1.4),
    ]),
    atk('tusk charge', 1.2, 0.66, [
      K(0),
      K(0.35, { [EB]: [-0.05, 0, 0], 'ele.head': [-0.15, 0, 0], ...trunk(0.1, 0.25, 0.4), ...ears(0.6), ...eLegs(-0.12, 0.1, 0.12, 0), spine: [-0.1, 0, 0] }, O({ [EB]: [0, 0.02, -0.15] })),
      K(0.66, { [EB]: [0.04, 0, 0], 'ele.head': [0.3, 0, 0], ...trunk(0.15, 0.35, 0.5), ...ears(0.3), 'eleg.FL.u': [-0.3, 0, 0], 'eleg.FL.l': [0.3, 0, 0], 'eleg.BR.u': [0.25, 0, 0], spine: [0.3, 0, 0], 'cape.1': [0.4, 0, 0] }, G('b', -1.3, -0.2, 1.9), O({ [EB]: [0, -0.03, 0.38] })),
      K(0.9, { [EB]: [0.02, 0, 0], 'ele.head': [0.15, 0, 0], ...trunk(0.05, 0.1, 0.2), spine: [0.15, 0, 0] }, O({ [EB]: [0, -0.01, 0.2] })),
      K(1.2),
    ]),
  ]);
}

// ---------------------------------------------------------------- Xe: war chariot (two horses, halberdier, driver)
// The car is a rigid body: the halberdier's feet stay on its floor, so his legs only flex (crouch), never step.
// h2 runs 0.15 of a cycle behind h1 so the pair never moves in lockstep.
const pairOf = (fn, ph, d = 0.15) => [fn('h1', ph), fn('h2', ph + d)];
const drv = (body, head = 0, arms = 0, y = 0) => ({ 'drv.body': [body, y, 0], 'drv.head': [head, 0, 0], 'drv.arms': [arms, 0, 0] });
const Wr = {
  ready: [G('r', -0.55, -0.9, 1.3), LA('r', -0.75, -0.9, -0.2, 0.15)],
  run: [G('r', -0.4, -0.85, 1.0)],
  block: [G('r', -0.4, -0.8, 0.25), LA('r', -1.25, -1.05, -0.35, 0.2)],
  victory: [G('r', -2.8, -0.2, 0.05), LA('r', -0.5, -0.8, 0, 0.3)],
  cheer: [G('r', -2.9, -0.1, 0.0, -0.25), LA('r', -2.7, -0.3, 0, 0.3)],
  alert: [G('r', -0.5, -0.9, 1.05), LA('r', -1.1, -1.0, -0.3, 0.2)],
};
const carBob = (ph, a) => ({ r: { car: [0.02 * a * sn(ph, 2), 0, 0.015 * a * sn(ph)] }, o: { car: [0, 0.012 * a * (0.5 - 0.5 * cs(ph, 2)), 0] } });

function chariotSuite() {
  const set = {
    spawn: clip('spawn', 0.8, [
      K(0, crouch(0.22), drv(0.35, 0.2, 0.3), { spine: [0.3, 0, 0], head: [0.15, 0, 0], 'h1.neck': [0.3, 0, 0], 'h2.neck': [0.3, 0, 0], 'h1.head': [0.2, 0, 0], 'h2.head': [0.2, 0, 0] }, O({ car: [0, 0.14, 0], 'h1.body': [0, 0.12, 0], 'h2.body': [0, 0.12, 0] })),
      K(0.35, horseBent('h1', 0.22, -0.03), horseBent('h2', 0.22, -0.03), crouch(0.08), { spine: [0.1, 0, 0], 'h1.neck': [-0.1, 0, 0], 'h2.neck': [-0.05, 0, 0] }, O({ car: [0, -0.03, 0] })),
      K(0.6, { spine: [-0.05, 0, 0], 'h1.head': [-0.1, 0, 0], 'h2.head': [-0.12, 0, 0], 'cape.1': [0.15, 0, 0] }),
      K(0.8),
    ]),
    idle: loopClip('idle', 2.4, (ph) => [pairOf(horseIdlePiece, ph, 0.37), humanIdle(ph), drv(0.02 * sn(ph), 0.03 * sn(ph, 1, 0.2))]),
    ready: loopClip('ready', 1.2, (ph) => [humanReady(ph, Wr.ready), drv(0.2, -0.1, 0.25 + 0.05 * sn(ph)), {
      'h1.neck': [-0.12 + 0.06 * sn(ph, 1, 0.1), 0.05 * sn(ph), 0], 'h2.neck': [-0.1 + 0.06 * sn(ph, 1, 0.3), -0.05 * sn(ph), 0],
      'h1.FL.u': [-0.4 * pos(sn(ph)), 0, 0], 'h1.FL.l': [0.8 * pos(sn(ph)), 0, 0],
      'h2.FR.u': [-0.4 * pos(sn(ph, 1, 0.5)), 0, 0], 'h2.FR.l': [0.8 * pos(sn(ph, 1, 0.5)), 0, 0],
      'h1.tail': [0.2, 0.25 * sn(ph), 0], 'h2.tail': [0.2, -0.25 * sn(ph), 0],
    }]),
    walk: loopClip('walk', 1.0, (ph) => [pairOf((p, q) => horseWalkPiece(p, q, 0.3), ph), carBob(ph, 1), crouch(0.03), drv(0.15, 0, 0.2),
      { spine: [0.04, 0.05 * sn(ph), 0.03 * sn(ph)], head: [0, -0.05 * sn(ph), 0], 'cape.1': [0.2, 0, 0.03 * sn(ph)], 'cape.2': [0.15, 0, 0] }]),
    run: loopClip('run', 0.5, (ph) => [pairOf((p, q) => gallopPiece(p, q, 0.85), ph), carBob(ph, 2.5), crouch(0.07), Wr.run, drv(0.35, -0.1, 0.45),
      { spine: [0.14 + 0.04 * sn(ph, 2), 0, 0.03 * sn(ph)], head: [-0.12, 0, 0], 'cape.1': [0.6, 0, 0.05 * sn(ph)], 'cape.2': [0.4, 0, 0] }]),
    turn: clip('turn', 0.6, [
      K(0),
      K(0.25, { 'h1.body': [0, 0.12, 0], 'h2.body': [0, 0.12, 0], 'h1.neck': [0, 0.3, 0], 'h2.neck': [0, 0.3, 0], 'h1.FL.u': [-0.4, 0, 0], 'h1.FL.l': [0.7, 0, 0], 'h2.BR.u': [0.3, 0, 0], car: [0, 0.06, 0], spine: [0, 0.2, 0], head: [0, 0.3, 0], 'cape.1': [0.2, 0, 0.15] }, drv(0.1, 0, 0.3, 0.2)),
      K(0.45, { 'h1.body': [0, 0.05, 0], 'h2.body': [0, 0.05, 0], 'h1.neck': [0, 0.12, 0], 'h2.neck': [0, 0.12, 0], 'h2.FR.u': [-0.4, 0, 0], 'h2.FR.l': [0.7, 0, 0], 'h1.BL.u': [0.3, 0, 0], spine: [0, 0.08, 0], head: [0, 0.1, 0] }),
      K(0.6),
    ]),
    block: clip('block', 0.7, [
      K(0),
      K(0.18, rear('h1', 0.15, { front: 0.4, z: -0.08 }), rear('h2', 0.12, { front: 0.35, z: -0.07 }), crouch(0.1), Wr.block, drv(0.3, 0.1, 0.5), { spine: [0.1, -0.15, 0], head: [-0.05, 0.05, 0], 'cape.1': [0.15, 0, 0] }),
      K(0.5, rear('h1', 0.08, { front: 0.25, z: -0.05 }), rear('h2', 0.06, { front: 0.2, z: -0.04 }), crouch(0.09), Wr.block, drv(0.25, 0.05, 0.45), { spine: [0.08, -0.12, 0], 'cape.1': [0.12, 0, 0] }),
      K(0.7),
    ]),
    hit: clip('hit', 0.6, [
      K(0),
      K(0.15, rear('h1', 0.3, { front: 0.6, z: -0.1 }), rear('h2', 0.22, { front: 0.5, z: -0.08 }), crouch(0.06), drv(-0.25, -0.2, -0.3),
        { car: [-0.05, 0.08, 0.04], spine: [-0.35, 0.15, 0.08], head: [-0.3, 0.1, 0], 'upperarm.L': [-0.2, 0, 0.45], 'upperarm.R': [-0.2, 0, -0.45], 'cape.1': [0.3, 0, 0] }, O({ car: [0, 0.03, -0.1] })),
      K(0.38, rear('h1', 0.08, { front: 0.2, z: -0.04 }), crouch(0.03), drv(-0.05), { car: [-0.01, 0.02, 0], spine: [-0.1, 0.04, 0], head: [-0.08, 0, 0] }, O({ car: [0, 0, -0.03] })),
      K(0.6),
    ]),
    defeat: clip('defeat', 1.4, [
      K(0),
      K(0.3, rear('h1', 0.18, { front: 0.5 }), { 'h2.neck': [0.3, 0, 0], 'h2.FL.u': [-0.35, 0, 0], 'h2.FL.l': [0.7, 0, 0], spine: [-0.3, 0.1, 0], head: [-0.2, 0, 0], 'cape.1': [0.35, 0, 0] }, drv(-0.2, -0.1)),
      K(0.85, horseDown('h1', { drop: 0.3, pitch: 0.18, fu: -0.7, fl: 1.6, bu: -0.4, bl: 0.9 }), horseDown('h2', { drop: 0.42, pitch: 0.22, fu: -0.85, fl: 2.1, bu: -0.7, bl: 1.5 }), crouch(0.2), drv(0.45, 0.3, 0.4),
        { car: [0.06, 0, 0.03], spine: [0.35, 0, 0.05], head: [0.3, 0, 0], 'upperarm.L': [0.1, 0, 0.25], 'upperarm.R': [0.1, 0, -0.25] }),
      K(1.4, horseDown('h1', { drop: 0.58, pitch: 0.12, roll: 0.1, fu: -0.9, fl: 2.4, bu: -1.3, bl: 2.6 }), horseDown('h2', { drop: 0.58, pitch: 0.1, roll: -0.12, fu: -0.92, fl: 2.42, bu: -1.32, bl: 2.62 }), crouch(0.34), drv(0.7, 0.45, 0.7),
        { car: [0.1, 0, 0.04], spine: [0.65, 0, 0.1], chest: [0.15, 0, 0], head: [0.45, 0.15, 0], 'upperarm.L': [0.3, 0, 0.12], 'upperarm.R': [0.3, 0, -0.12], 'forearm.L': [0.3, 0, 0], 'forearm.R': [0.3, 0, 0], 'cape.1': [-0.15, 0, 0] }, O({ car: [0, -0.05, 0] })),
    ]),
    victory: clip('victory', 1.4, [
      K(0),
      K(0.5, rear('h1', 0.5, { paw: 1 }), rear('h2', 0.42, { paw: 0.5 }), Wr.victory, drv(-0.1, -0.2, -1.2), { spine: [-0.15, 0, 0], head: [-0.25, 0, 0], 'cape.1': [0.45, 0, 0] }),
      K(1.0, { 'h1.neck': [-0.2, 0, 0], 'h2.neck': [-0.15, 0, 0], 'h1.head': [-0.1, 0, 0] }, Wr.victory, drv(0, -0.15, -1.0), { spine: [-0.08, 0.1, 0], head: [-0.2, 0.15, 0], 'cape.1': [0.2, 0, 0] }),
      K(1.4, { 'h1.neck': [-0.12, 0, 0], 'h2.neck': [-0.12, 0, 0] }, Wr.victory, drv(0, -0.1, -0.9), { spine: [-0.1, 0, 0], head: [-0.22, 0, 0], 'cape.1': [0.15, 0, 0] }),
    ]),
    alert: loopClip('alert', 2.2, (ph) => [humanAlert(ph, Wr.alert), drv(0.25, 0.2 * sn(ph, 1, 0.3), 0.4), {
      'h1.neck': [-0.15, 0.2 * sn(ph), 0], 'h2.neck': [-0.15, 0.2 * sn(ph, 1, 0.2), 0], 'h1.head': [-0.05, 0.12 * sn(ph, 1, 0.1), 0],
      'h1.FR.u': [-0.3 * pos(sn(ph, 2)), 0, 0], 'h1.FR.l': [0.6 * pos(sn(ph, 2)), 0, 0], 'h1.tail': [0.2, 0.3 * sn(ph, 2), 0], 'h2.tail': [0.2, -0.3 * sn(ph, 2), 0],
    }]),
    cheer: clip('cheer', 1.0, [
      K(0),
      K(0.3, crouch(0.1), scale(Wr.cheer, 0.6), drv(0.1, 0, -0.5), { spine: [0.1, 0, 0] }),
      K(0.5, rear('h1', 0.22, { front: 0.5 }), Wr.cheer, drv(-0.1, -0.2, -1.3), { spine: [-0.15, 0, 0], head: [-0.3, 0, 0], 'cape.1': [0.25, 0, 0] }),
      K(0.75, crouch(0.05), Wr.cheer, drv(0, -0.1, -1.0), { 'h1.neck': [-0.2, 0, 0], spine: [-0.05, 0, 0], head: [-0.2, 0, 0] }),
      K(1.0, Wr.cheer, drv(0, -0.1, -0.9), { spine: [-0.1, 0, 0], head: [-0.25, 0, 0], 'cape.1': [0.1, 0, 0] }),
    ]),
  };
  return addAttacks(set, [
    atk('horses rear + halberd sweep', 1.3, 0.72, [
      K(0),
      K(0.4, rear('h1', 0.55, { paw: 1 }), rear('h2', 0.5, { paw: 0.6 }), G('r', -0.9, -0.6, 1.75, -0.5), LA('r', -0.9, -0.9, 0, -0.2),
        crouch(0.12), drv(-0.15, -0.2, -0.2), { spine: [0.15, 0.8, 0], chest: [0, 0.2, 0], head: [0, -0.6, 0], 'cape.1': [0.2, 0, -0.2] }),
      K(0.72, { 'h1.body': [0.1, 0, 0], 'h2.body': [0.1, 0, 0], 'h1.FL.u': [-0.4, 0, 0], 'h2.FR.u': [-0.4, 0, 0], 'h1.neck': [0.2, 0, 0], 'h2.neck': [0.2, 0, 0] },
        G('r', -1.15, -0.3, 1.85, -0.3), LA('r', -1.0, -0.6, 0, -0.3), crouch(0.18, 0.06), drv(0.3, 0, 0.4),
        { spine: [0.3, -0.65, 0], chest: [0, -0.25, 0], head: [0, 0.35, 0], 'cape.1': [0.35, 0, 0.25] }, O({ car: [0, 0, 0.12] })),
      K(0.95, G('r', -0.9, -0.4, 1.7, -0.5), crouch(0.12), { spine: [0.2, -0.7, 0], chest: [0, -0.2, 0], 'cape.1': [0.2, 0, 0.15] }, O({ car: [0, 0, 0.06] })),
      K(1.3),
    ]),
    atk('halberd thrust over the horses', 1.0, 0.48, [
      K(0),
      K(0.28, G('r', 0.3, -1.5, 1.5), LA('r', -0.4, -1.3, 0, -0.1), crouch(0.1, -0.04), drv(0.3, 0, 0.4), { spine: [-0.05, -0.3, 0], 'h1.head': [-0.15, 0, 0], 'h2.head': [-0.12, 0, 0] }),
      K(0.48, G('r', -1.5, 0.0, 1.58), LA('r', -1.3, -0.3, 0, -0.25), crouch(0.06, 0.05), drv(0.4, -0.1, 0.5),
        { spine: [0.4, 0.2, 0], head: [-0.25, -0.1, 0], 'cape.1': [0.35, 0, 0], 'h1.neck': [-0.25, 0, 0], 'h2.neck': [-0.2, 0, 0], 'h1.tail': [0.4, 0, 0], 'h2.tail': [0.4, 0, 0] }, O({ car: [0, 0, 0.14] })),
      K(0.68, G('r', -1.25, -0.1, 1.5), LA('r', -1.0, -0.5, 0, -0.2), crouch(0.06), { spine: [0.25, 0.1, 0] }, O({ car: [0, 0, 0.08] })),
      K(1.0),
    ]),
    shotClip('attack', 1.2, (u) => {
      const env = Math.sin(PI * u);
      const w = sm(seg(u, 0.05, 0.4)), back = sm(seg(u, 0.75, 1));
      const e = w * (1 - back);
      return [
        pairOf((p, q) => scale(gallopPiece(p, q, 0.9), env), u * 2.4),
        scale(carBob(u * 2.4, 2.5), env),
        scale(G('r', -0.95, -0.4, 1.65, -0.2), e), scale(crouch(0.1), e), scale(drv(0.45, -0.1, 0.5), env),
        { spine: [0.3 * e, 0, 0], head: [-0.15 * e, 0, 0], 'cape.1': [0.6 * env, 0, 0], 'cape.2': [0.4 * env, 0, 0] },
        O({ car: [0, 0, 0.42 * env], 'h1.body': [0, 0, 0.42 * env], 'h2.body': [0, 0, 0.42 * env] }),
      ];
    }, 28, { label: 'charge', impact: 0.55 }),
    atk('double sweep', 1.4, 0.84, [
      K(0),
      K(0.3, G('r', -1.0, -0.4, 1.6, -0.6), crouch(0.1), { spine: [0.05, 0.7, 0], chest: [0, 0.25, 0], head: [0, -0.5, 0], 'cape.1': [0.1, 0, -0.2] }),
      K(0.52, G('r', -1.2, -0.2, 1.7, -0.3), crouch(0.14, 0.04), drv(0.2, 0, 0.3), { spine: [0.15, -0.6, 0], chest: [0, -0.25, 0], head: [0, 0.3, 0], 'cape.1': [0.25, 0, 0.25] }),
      K(0.66, G('r', -1.1, -0.3, 1.65, -0.5), crouch(0.12), { spine: [0.1, -0.75, 0], chest: [0, -0.2, 0], 'cape.1': [0.2, 0, 0.2] }),
      K(0.84, G('r', -1.25, -0.15, 1.75, -0.35), crouch(0.17, 0.06), drv(0.3, 0, 0.4), { spine: [0.25, 0.65, 0], chest: [0, 0.25, 0], head: [0, -0.35, 0], 'cape.1': [0.35, 0, -0.25] }, O({ car: [0, 0, 0.1] })),
      K(1.08, G('r', -1.0, -0.3, 1.6, -0.4), crouch(0.1), { spine: [0.15, 0.5, 0], 'cape.1': [0.2, 0, -0.1] }, O({ car: [0, 0, 0.05] })),
      K(1.4),
    ]),
  ]);
}

// ---------------------------------------------------------------- Pháo: traction trebuchet, gunner-officer, two rope crew
// Beam: delta on 'arm' over the -0.62 stance. Loaded = long end down (delta -0.25); release = beam thrown up and over
// to about +1.9 rad absolute (delta +2.5) while the crew pull the short-end ropes down hard. The sling trails the beam.
const crew = (body, arms, head = 0, y = 0) => ({
  r: { 'c1.body': [body, 0, 0], 'c2.body': [body, 0, 0], 'c1.arms': [arms, 0, 0], 'c2.arms': [arms, 0, 0], 'c1.head': [head, 0, 0], 'c2.head': [head, 0, 0] },
  o: y ? { 'c1.body': [0, y, 0], 'c2.body': [0, y, 0] } : {},
});
const beam = (d, sling = 0) => ({ arm: [d, 0, 0], sling: [sling, 0, 0] });
const Wc = {
  ready: [G('c', -1.2, -0.9, 0.5), LA('c', -0.3, -0.5, 0, 0.15)],
  signal: [G('c', -2.9, -0.2, 0.0, -0.2)],
  drop: [G('c', -0.6, -0.3, 1.2)],
  block: [G('c', -1.6, -1.1, 0.6, -0.2), LA('c', -1.2, -1.0, -0.3, 0.2)],
  victory: [G('c', -2.9, -0.2, 0.0, -0.2), LA('c', -0.4, -0.8, 0, 0.3)],
  cheer: [G('c', -2.9, -0.1, 0.0, -0.25), LA('c', -2.7, -0.3, 0, 0.3)],
};
function throwClip(label, dur, tLoad, tRel, depth) {
  // load (beam cocked, crew arms high on the ropes, officer signal up) -> release (pull down, beam over) -> recover
  const pull = (k) => crew(0.55 * k, -0.4 - 0.25 * k, 0.25 * k, -0.12 * k);
  return atk(label, dur, tRel, [
    K(0),
    K(tLoad, beam(-0.22 * depth, 0.4), crew(-0.12, -2.4, -0.25), Wc.signal, crouch(0.04), { spine: [-0.1, 0, 0], head: [-0.15, 0.2, 0] }),
    K(tRel - 0.06, beam(0.6, -0.4), pull(0.6), Wc.drop, { spine: [0.1, 0, 0] }),
    K(tRel, beam(2.5, -1.2), pull(1), Wc.drop, crouch(0.05), { spine: [0.2, 0, 0], head: [-0.1, -0.1, 0] }, O({ frame: [0, 0.03, -0.04] })),
    K(tRel + 0.25 * (dur - tRel), beam(2.2, 0.9), pull(0.8), Wc.ready, { spine: [0.05, 0, 0] }, O({ frame: [0, 0, -0.02] })),
    K(tRel + 0.65 * (dur - tRel), beam(0.5, 0.3), crew(0.2, -0.7)),
    K(dur),
  ]);
}

function trebuchetSuite() {
  const set = {
    spawn: clip('spawn', 0.8, [
      K(0, beam(-0.35), crew(0.4, -0.1, 0.2, -0.3), crouch(0.25), { spine: [0.3, 0, 0], head: [0.15, 0, 0] }, O({ frame: [0, 0.12, 0] })),
      K(0.35, beam(0.12, 0.2), crew(0.1, -0.5), { spine: [-0.05, 0, 0] }, O({ frame: [0, -0.02, 0] })),
      K(0.55, beam(-0.05, -0.1), crew(0.12, -0.3), crouch(0.05)),
      K(0.8),
    ]),
    idle: loopClip('idle', 3.0, (ph) => [humanIdle(ph), beam(0.015 * sn(ph), 0.08 * sn(ph, 1, 0.2)),
      crew(0.03 * sn(ph, 1, 0.1), 0.05 * sn(ph, 1, 0.3), 0.08 * sn(ph, 1, 0.5)), { 'c2.head': [0, 0.25 * sn(ph, 1, 0.6), 0] }]),
    ready: loopClip('ready', 1.2, (ph) => [humanReady(ph, Wc.ready), beam(-0.08 + 0.02 * sn(ph), 0.1 * sn(ph, 1, 0.25)), crew(0.25 + 0.03 * sn(ph), -1.6, -0.15, -0.05)]),
    walk: loopClip('walk', 1.0, (ph) => [humanGait(ph, 0.4, 0.06, 0.8), beam(0.03 * sn(ph, 2), 0.12 * sn(ph, 2, 0.15)),
      crew(0.45 + 0.04 * sn(ph, 2), -1.45, -0.2, -0.04 + 0.02 * sn(ph, 2)), O({ frame: [0, 0.008 * (0.5 - 0.5 * cs(ph, 2)), 0] })]),
    run: loopClip('run', 0.6, (ph) => [humanGait(ph, 0.65, 0.18, 1.0), beam(0.06 * sn(ph, 2), 0.2 * sn(ph, 2, 0.15)),
      crew(0.6 + 0.05 * sn(ph, 2), -1.5, -0.25, -0.08 + 0.03 * sn(ph, 2)), O({ frame: [0, 0.015 * (0.5 - 0.5 * cs(ph, 2)), 0] })]),
    turn: clip('turn', 0.6, [
      K(0),
      K(0.25, legs(-0.35, 0.6, 0, 0.1), beam(0.05, 0.25), crew(0.3, -1.4), { spine: [0, 0.25, 0], head: [0, 0.35, 0], 'c1.body': [0, 0.2, 0], 'c2.body': [0, 0.2, 0] }),
      K(0.45, legs(0, 0.1, -0.35, 0.6), beam(-0.02, -0.1), crew(0.15, -0.8), { spine: [0, 0.1, 0], head: [0, 0.12, 0] }),
      K(0.6),
    ]),
    block: clip('block', 0.7, [
      K(0),
      K(0.18, crouch(0.12, -0.03), Wc.block, crew(0.6, -1.7, 0.3, -0.15), beam(-0.06), { spine: [0.15, -0.1, 0], head: [0.05, 0, 0] }),
      K(0.5, crouch(0.1, -0.02), Wc.block, crew(0.55, -1.6, 0.25, -0.13), beam(-0.05), { spine: [0.12, -0.08, 0] }),
      K(0.7),
    ]),
    hit: clip('hit', 0.6, [
      K(0),
      K(0.12, legs(0, 0, 0.35, 0.3, -0.1), beam(-0.25, 0.6), crew(-0.35, -0.2, -0.3), { frame: [-0.04, 0, 0.03], spine: [-0.4, 0.15, 0.1], head: [-0.35, 0.1, 0], 'upperarm.L': [-0.2, 0, 0.5], 'upperarm.R': [-0.2, 0, -0.5] }, O({ frame: [0, 0.02, -0.08] })),
      K(0.35, legs(0, 0, 0.15, 0.2, -0.06), beam(0.08, -0.2), crew(-0.1, -0.3), { spine: [-0.12, 0.05, 0.04], head: [-0.08, 0, 0] }, O({ frame: [0, 0, -0.03] })),
      K(0.6),
    ]),
    defeat: clip('defeat', 1.4, [
      K(0),
      K(0.25, legs(0, 0, 0.3, 0.3, -0.08), beam(-0.3, 0.5), crew(-0.3, 0, -0.2), { frame: [0, 0, 0.03], spine: [-0.3, 0.1, 0.05], head: [-0.3, 0, 0] }),
      K(0.75, legs(-1.2, 1.7, -0.5, 1.9), beam(-0.75, 1.2), crew(0.6, 0.2, 0.3, -0.3), { frame: [0, 0, 0.06], spine: [0.3, 0, 0.08], head: [0.3, 0, 0] }),
      // beam down to the ground (absolute about -1.5: long end resting on the earth), crew kneeling with heads bowed
      K(1.4, legs(-0.35, 1.85, -0.35, 1.85, 0, 0.04), beam(-0.88, 1.5), crew(0.85, 0.4, 0.45, -0.42),
        { frame: [0, 0, 0.07], spine: [0.7, 0, 0.1], chest: [0.2, 0, 0], head: [0.45, 0.2, 0], 'upperarm.L': [-0.35, 0, 0.15], 'upperarm.R': [-0.35, 0, -0.15], 'forearm.L': [0.3, 0, 0], 'forearm.R': [0.3, 0, 0], 'cape.1': [-0.2, 0, 0] },
        O({ frame: [0, -0.04, 0] })),
    ]),
    victory: clip('victory', 1.4, [
      K(0),
      K(0.45, Wc.victory, legs(-0.15, 0.2, 0.1, 0.05), beam(0.35, -0.4), crew(-0.2, -2.6, -0.3), { spine: [-0.15, 0, 0], head: [-0.25, 0, 0], 'cape.1': [0.2, 0, 0] }),
      K(0.9, Wc.victory, legs(-0.12, 0.15, 0.08, 0.05), beam(0.2, 0.3), crew(-0.15, -2.4, -0.25), { spine: [-0.08, 0.1, 0], head: [-0.2, 0.15, 0] }),
      K(1.4, Wc.victory, legs(-0.15, 0.2, 0.1, 0.05), beam(0.25, 0), crew(-0.18, -2.5, -0.3), { spine: [-0.1, 0, 0], head: [-0.22, 0, 0] }),
    ]),
    alert: loopClip('alert', 2.4, (ph) => [humanAlert(ph, Wc.ready), beam(-0.05, 0.1 * sn(ph)), crew(0.3, -1.5, -0.1),
      { 'c1.head': [0, 0.4 * sn(ph, 1, 0.1), 0], 'c2.head': [0, -0.4 * sn(ph, 1, 0.3), 0] }]),
    cheer: clip('cheer', 1.0, [
      K(0),
      K(0.22, crouch(0.1), scale(Wc.cheer, 0.6), crew(0.2, -1.2), { spine: [0.1, 0, 0] }),
      K(0.45, Wc.cheer, crew(-0.2, -2.8, -0.3), { spine: [-0.15, 0, 0], head: [-0.3, 0, 0], 'cape.1': [0.25, 0, 0] }, O({ hips: [0, 0.05, 0], 'c1.body': [0, 0.06, 0], 'c2.body': [0, 0.06, 0] })),
      K(0.7, crouch(0.06), Wc.cheer, crew(0, -2.5, -0.2), { head: [-0.2, 0, 0] }),
      K(1.0, Wc.cheer, crew(-0.1, -2.6, -0.25), { spine: [-0.1, 0, 0], head: [-0.25, 0, 0] }),
    ]),
  };
  return addAttacks(set, [
    throwClip('full throw', 1.8, 0.55, 0.95, 1.0),
    throwClip('quick shot', 1.2, 0.25, 0.55, 0.6),
    throwClip('heavy throw', 2.2, 0.95, 1.38, 1.4),
  ]);
}

// ---------------------------------------------------------------- library
export const CLIPS = {
  k: humanSuite('k'), a: humanSuite('a'), p: humanSuite('p'),
  n: horseSuite(), b: elephantSuite(), r: chariotSuite(), c: trebuchetSuite(),
};

export function clipFor(type, name) {
  const set = CLIPS[type] || CLIPS.p;
  if (name === 'attack') name = 'attack_1';
  return set[name] || set.idle;
}
export function attackNames(type) {
  const set = CLIPS[type] || CLIPS.p;
  return Object.keys(set).filter((k) => /^attack_\d+$/.test(k)).sort((a, b) => +a.slice(7) - +b.slice(7));
}

// ---------------------------------------------------------------- sampling
// Authored keys: smoothstep between neighbours. Sampled loops (interp 'cubic'): Catmull-Rom through the samples,
// wrapping for loops, so velocity is continuous across keys and across the loop seam.
function keyAt(clip, i) {
  const n = clip.keys.length;
  if (clip.loop) { const m = n - 1; return clip.keys[((i % m) + m) % m]; }   // last key duplicates the first
  return clip.keys[Math.min(n - 1, Math.max(0, i))];
}
function locate(clip, t) {
  const keys = clip.keys;
  const tt = clip.loop ? ((t % clip.duration) + clip.duration) % clip.duration : clamp(t, 0, clip.duration);
  let i = 0;
  while (i < keys.length - 2 && tt > keys[i + 1][0]) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const u = clamp((tt - a[0]) / Math.max(1e-6, b[0] - a[0]));
  return [i, u];
}
function mixInto(out, slot, ks, w, cubic) {
  const names = new Set();
  for (const k of ks) { const d = k[slot]; if (d) for (const bn in d) names.add(bn); }
  for (const bn of names) {
    const v = ks.map((k) => (k[slot] && k[slot][bn]) || ZERO);
    if (cubic) {
      const [p0, p1, p2, p3] = v, u = w, u2 = u * u, u3 = u2 * u;
      out[bn] = [0, 1, 2].map((j) => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3));
    } else {
      const [x, y] = v;
      out[bn] = [x[0] + (y[0] - x[0]) * w, x[1] + (y[1] - x[1]) * w, x[2] + (y[2] - x[2]) * w];
    }
  }
}
// Returns { rot: {bone:[x,y,z]}, off: {bone:[x,y,z]} }
export function samplePose(clip, t) {
  const [i, u] = locate(clip, t);
  const rot = {}, off = {};
  if (clip.interp === 'cubic') {
    const ks = [keyAt(clip, i - 1), keyAt(clip, i), keyAt(clip, i + 1), keyAt(clip, i + 2)];
    mixInto(rot, 1, ks, u, true); mixInto(off, 2, ks, u, true);
  } else {
    const ks = [keyAt(clip, i), keyAt(clip, i + 1)];
    const s = u * u * (3 - 2 * u);
    mixInto(rot, 1, ks, s, false); mixInto(off, 2, ks, s, false);
  }
  return { rot, off };
}
export function blendPose(p, q, w) {
  if (w <= 0) return p; if (w >= 1) return q;
  const rot = {}, off = {};
  for (const bn of new Set([...Object.keys(p.rot), ...Object.keys(q.rot)])) {
    const x = p.rot[bn] || ZERO, y = q.rot[bn] || ZERO;
    rot[bn] = [x[0] + (y[0] - x[0]) * w, x[1] + (y[1] - x[1]) * w, x[2] + (y[2] - x[2]) * w];
  }
  for (const bn of new Set([...Object.keys(p.off), ...Object.keys(q.off)])) {
    const x = p.off[bn] || ZERO, y = q.off[bn] || ZERO;
    off[bn] = [x[0] + (y[0] - x[0]) * w, x[1] + (y[1] - x[1]) * w, x[2] + (y[2] - x[2]) * w];
  }
  return { rot, off };
}

const _eu = new THREE.Euler();
export function applyPose(unit, pose) {
  const stance = STANCE[unit.type] || {};
  for (const [name, bone] of Object.entries(unit.bones)) {
    if (name.startsWith('wheel.')) continue;                 // spun by the caller from the distance travelled
    const s = stance[name] || ZERO, r = pose.rot[name] || ZERO;
    _eu.set(s[0] + r[0], s[1] + r[1], s[2] + r[2]);
    bone.quaternion.setFromEuler(_eu);
    const o = pose.off[name], rest = unit.rest[name];
    if (!rest) continue;
    if (o) bone.position.set(rest.x + o[0], rest.y + o[1], rest.z + o[2]);
    else bone.position.copy(rest);
  }
}

// THREE.AnimationClip export (library manifest / GLB), sampled at 30 fps.
export function toAnimationClip(clip, type) {
  const stance = STANCE[type] || {};
  const bones = new Set(Object.keys(stance));
  clip.keys.forEach((k) => { Object.keys(k[1]).forEach((b) => bones.add(b)); });
  const steps = Math.max(2, Math.round(clip.duration * 30) + 1);
  const poses = [];
  for (let i = 0; i < steps; i++) poses.push(samplePose(clip, clip.duration * i / (steps - 1)));
  const times = poses.map((_, i) => clip.duration * i / (steps - 1));
  const tracks = [];
  for (const bn of bones) {
    if (bn.startsWith('wheel.')) continue;
    const vals = [];
    for (const p of poses) {
      const s = stance[bn] || ZERO, r = p.rot[bn] || ZERO;
      const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(s[0] + r[0], s[1] + r[1], s[2] + r[2]));
      vals.push(q.x, q.y, q.z, q.w);
    }
    tracks.push(new THREE.QuaternionKeyframeTrack(`${bn}.quaternion`, times, vals));
  }
  return new THREE.AnimationClip(`${type}_${clip.name}`, clip.duration, tracks);
}
