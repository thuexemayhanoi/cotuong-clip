// TEMPORARY stub
import * as THREE from 'three';
export const STANCE = {};
const still = (name, d = 1, loop = true) => ({ name, duration: d, loop, keys: [[0, {}], [d, {}]] });
const walk = { name: 'walk', duration: 0.8, loop: true, keys: [[0, {}, { hips: [0, 0, 0] }], [0.4, {}, { hips: [0, 0.03, 0] }], [0.8, {}, { hips: [0, 0, 0] }]] };
const atk = (i) => ({ name: 'attack_' + i, duration: 1.0, impact: 0.5, keys: [[0, {}], [0.5, { spine: [0.6, 0, 0] }], [1, {}]] });
const set = () => ({ idle: still('idle', 2), ready: still('ready'), walk, run: { ...walk, name: 'run', duration: 0.5 }, spawn: still('spawn', 0.8, false), turn: still('turn', 0.6, false),
  attack_1: atk(1), attack_2: atk(2), attack_3: atk(3), block: still('block', 0.7, false), hit: still('hit', 0.6, false),
  defeat: { name: 'defeat', duration: 1.4, keys: [[0, {}], [1.4, { spine: [1.2, 0, 0] }]] }, victory: still('victory', 1.4, false), alert: still('alert'), cheer: still('cheer', 1, false) });
export const CLIPS = Object.fromEntries(['k','a','b','n','r','c','p'].map(t => [t, set()]));
export function clipFor(type, name) { const c = CLIPS[type]; if (name === 'attack') return c.attack_1; return c[name] || c.idle; }
export function attackNames(type) { return ['attack_1', 'attack_2', 'attack_3']; }
function sampleKeys(clip, t) { const keys = clip.keys; let tt = clip.loop ? ((t % clip.duration) + clip.duration) % clip.duration : Math.min(Math.max(t, 0), clip.duration);
  let i = 0; while (i < keys.length - 2 && tt > keys[i + 1][0]) i++; const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)]; let u = Math.min(1, Math.max(0, (tt - a[0]) / Math.max(1e-6, b[0] - a[0]))); return [a, b, u * u * (3 - 2 * u)]; }
const Z = [0, 0, 0];
export function samplePose(clip, t) { const [a, b, u] = sampleKeys(clip, t); const rot = {}, off = {};
  for (const n of new Set([...Object.keys(a[1]), ...Object.keys(b[1])])) { const x = a[1][n] || Z, y = b[1][n] || Z; rot[n] = x.map((v, i) => v + (y[i] - v) * u); }
  const oa = a[2] || {}, ob = b[2] || {}; for (const n of new Set([...Object.keys(oa), ...Object.keys(ob)])) { const x = oa[n] || Z, y = ob[n] || Z; off[n] = x.map((v, i) => v + (y[i] - v) * u); } return { rot, off }; }
export function blendPose(p, q, w) { if (w <= 0) return p; if (w >= 1) return q; const rot = {}, off = {};
  for (const n of new Set([...Object.keys(p.rot), ...Object.keys(q.rot)])) { const x = p.rot[n] || Z, y = q.rot[n] || Z; rot[n] = x.map((v, i) => v + (y[i] - v) * w); }
  for (const n of new Set([...Object.keys(p.off), ...Object.keys(q.off)])) { const x = p.off[n] || Z, y = q.off[n] || Z; off[n] = x.map((v, i) => v + (y[i] - v) * w); } return { rot, off }; }
const _e = new THREE.Euler();
export function applyPose(u, pose) { for (const [n, b] of Object.entries(u.bones)) { const r = pose.rot[n] || Z; _e.set(r[0], r[1], r[2]); b.quaternion.setFromEuler(_e); const o = pose.off[n]; const rest = u.rest[n]; if (o) b.position.set(rest.x + o[0], rest.y + o[1], rest.z + o[2]); else b.position.copy(rest); } }
