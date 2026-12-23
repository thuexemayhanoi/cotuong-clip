// Mở màn thương hiệu 10 giây (phần 3D, giây 0–9): hai đạo quân tượng lính xuất hiện, xông trận, đối đầu.
// Giây 9–10 là bàn cờ 2D do v7/brand/film.py ghép. Hàm thuần của t: không đọc đồng hồ, không Math.random.
import * as THREE from 'three';
import { buildBattlefield } from './battlefield.js';
import { buildUnit, buildProjectile } from './units.js';
import { BAN } from './boardUnits.js';
import { FX } from './fx.js';
import { clipFor, samplePose, blendPose, applyPose, attackNames } from './clips6.js';
import { FORWARD, clamp, smooth, seg, hashStr } from './util.js';

export const CUT = [0, 2, 3.5, 5, 6.5, 8, 8.4, 8.66, 9];          // mốc đổi cảnh, khớp nhạc v7/brand/theme.py
const TRONG = [0, .75, 1, 1.5, 1.75, 1.875, 5, 5.375, 5.75, 6, 6.375, 6.5, 6.75, 7, 7.375, 7.5, 7.75, 8, 8.25, 8.5, 8.625, 8.75, 8.875];
const lerp = (a, b, u) => a + (b - a) * u, V = (x, y, z) => new THREE.Vector3(x, y, z);
// quay cận: giáp kim loại hơn, vải trầm hơn, chân ngựa thon tự nhiên
const son = (m, side) => {
  BAN.paint(m, side);
  for (const k of ['primary', 'secondary']) { m[k].metalness = .82; m[k].roughness = k === 'primary' ? .36 : .28; m[k].envMapIntensity = 1.7; m[k].bumpScale = .8; }
  for (const k of ['cloth', 'cape', 'lacquer']) { m[k].color.multiplyScalar(side === 'r' ? .74 : .66); m[k].bumpScale = .9; }
  m.primary.color.set(side === 'r' ? 0xc98a35 : 0x8f9fbb); m.hide.color.set(side === 'r' ? 0xe6d3b6 : 0x2f333f); m.hide.roughness = .9; m.hide.sheen = .15;
};
const xuong = { ...BAN.bones, n: { head: 1.4, 'horse.neck': [1.2, 1, 1.1], 'horse.head': 1.12 }, r: { head: 1.4, 'h1.neck': [1.15, 1, 1.05], 'h2.neck': [1.15, 1, 1.05], 'h1.head': 1.1, 'h2.head': 1.1 } };
const QUAN = { ...BAN, key: 'mo-man', detail: 1.0, paint: son, bones: xuong };
// đội hình mỗi phe: [loại, x, khoảng cách tới sông]
const DOI = [...[-4, -3, -2, -1, 0, 1, 2, 3, 4].map(x => ['p', x, 1.7]), ['n', -3.3, 2.75], ['n', -1.7, 2.75], ['n', 1.7, 2.75], ['n', 3.3, 2.75],
  ['r', -4.6, 3.1], ['r', 4.6, 3.1], ['k', 0, 3.0], ['a', -.85, 3.35], ['a', .85, 3.35], ['b', -2.5, 4.1], ['b', 2.5, 4.1], ['c', -4.2, 4.6], ['c', 4.2, 4.6]];
let S = null;
// Khung dọc 9:16 cho Shorts: cùng cảnh, cùng quân, cùng chuyển động; chỉ chỉnh ống kính từng cảnh.
// fov: góc dọc; lui: lùi máy ra xa điểm nhìn (phần của khoảng cách); cao: nâng máy; nhin: dời điểm nhìn lên/xuống;
// ngang: dời máy và điểm nhìn sang ngang; nghieng: hệ số độ nghiêng máy; may/dich: đặt hẳn vị trí máy và điểm
// nhìn [đầu cảnh, cuối cảnh] khi bố cục ngang không đặt vừa khung dọc. Bản ngang không dùng bảng này.
export const DOC = [
  { fov: [50, 46] },                                              // sau lưng quân Đỏ: thấy thành, Tướng, quân Đen bên kia sông
  { fov: 48 }, { fov: 48 },                                       // lia dọc hàng quân Đỏ rồi Đen: từng lính to, rõ mặt
  { fov: 58, lui: .15 },                                          // xông trận qua sông: thấy cả hai đạo quân
  { fov: 52, may: [[-1.35, 2.7, -4.0], [-1.15, 2.35, -3.4]], dich: [[.25, .55, .9], [.25, .6, .6]], nghieng: .3 }, // hai Tướng đối mặt: máy sau vai Tướng Đen, Tướng Đỏ đối diện
  { fov: 52, lui: .25, nhin: -.12 }, { fov: 52, lui: .25, nhin: -.12 }, { fov: 52, lui: .3, nhin: -.12 }, // ba nhát chém
];
const doc = (d, pos, tgt, fov, roll, k) => {
  const e = smooth(k), at = (v) => V(lerp(v[0][0], v[1][0], e), lerp(v[0][1], v[1][1], e), lerp(v[0][2], v[1][2], e));
  if (d.may) pos = at(d.may);
  if (d.dich) tgt.copy(at(d.dich));
  const p = pos.clone().lerp(tgt, -(d.lui || 0)); p.y += d.cao || 0; tgt.y += d.nhin || 0;
  if (d.ngang) { const n = Array.isArray(d.ngang) ? lerp(d.ngang[0], d.ngang[1], k) : d.ngang; p.x += n; tgt.x += n; }
  return [p, d.fov ? (Array.isArray(d.fov) ? lerp(d.fov[0], d.fov[1], k) : d.fov) : fov, roll * (d.nghieng ?? 1)];
};

window.setup = async function ({ width: W = 1920, height: H = 1080, doc = null } = {}) {
  const canvas = document.createElement('canvas'); canvas.width = W; canvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(), field = buildBattlefield(scene, renderer, 'hanso', { fogDensity: .012 });
  scene.traverse(o => { if (['braziers:smoke', 'braziers:core'].includes(o.name)) o.visible = false; if (o.name === 'braziers:flame') o.material.color.setRGB(1.0, .26, .04); });
  const camera = new THREE.PerspectiveCamera(38, W / H, .05, 400), fx = new FX(scene, 2400), units = [];
  fx.setScale(H, 38);
  for (const side of ['r', 'b']) DOI.forEach(([type, x, d], i) => {
    const u = buildUnit(type, side, { style: QUAN }); u.i = i; u.x = x; u.d = d; u.s = side === 'r' ? 1 : -1; u.ph = (hashStr(side + i) % 1000) / 1000;
    u.id = side + type + i; units.push(u); scene.add(u.object);
  });
  const get = (side, type, k = 0) => units.filter(u => u.side === side && u.type === type)[k];
  const da = [[-3, 2, 5.05, .3], [2.6, 1.4, 5.25, -.4], [.4, 3, 5.5, .5], [-1.6, -2, 5.15, .2], [3.4, -3, 5.4, -.3], [-3.6, -1.2, 5.65, .4]].map(([x, z, t0, dx], i) => { const m = buildProjectile(i % 2 ? 'b' : 'r'); m.scale.setScalar(2.4); scene.add(m); return { m, x, z, t0, dx, s: z > 0 ? 1 : -1 }; });
  // tia lửa và bụi: mọi mốc trùng tiếng kiếm, tiếng trống trong nhạc
  const no = (t, p, big = 1) => { fx.add('flash', t, p, 0xfff1c8, 7 + t * 100 | 0); fx.add('sparks', t, p, 0xffc060, 11 + t * 90 | 0); fx.add('sparks', t + .02, p, 0xffe6b0, 5 + t * 70 | 0); if (big) { fx.add('ring', t, p, 0xffe6a8, 3); fx.add('shock', t, p.clone().setY(.05), 0xd8c39a, 9); } };
  no(8.12, V(0, .62, 0)); no(8.42, V(0, .85, 0)); no(8.68, V(.02, 1.0, 0), 0); no(8.86, V(-.05, 1.1, 0), 1);
  for (let k = 0; k < 26; k++) fx.add('shock', 5.02 + k * .055, V(((k * 37) % 90) / 10 - 4.5, .05, (k % 2 ? 1 : -1) * (2.4 - k * .06)), 0xc8a878, 40 + k);
  S = { W, H, renderer, scene, field, camera, fx, units, get, da, doc: doc || (H > W ? DOC : null) };
  renderer.compile(scene, camera);
  return units.length;
};

const pose = (u, clip, ct, mix = null, w = 0) => { let p = samplePose(clipFor(u.type, clip), ct); if (mix) p = blendPose(p, samplePose(...mix), w); applyPose(u, p); };
const put = (u, x, z, yaw = FORWARD[u.side]) => { u.object.visible = true; u.object.position.set(x, 0, z); u.object.rotation.y = yaw; };
const lan = (u, d) => { for (const [n, b] of Object.entries(u.bones)) if (n.startsWith('wheel')) b.rotation.x = d / ((BAN.wheel[u.type] || .4) * u.scale); };
// đứng nghiêm, thở, giơ vũ khí theo nhịp
const nghiem = (u, t, clip = 'ready') => { put(u, u.x, u.s * u.d); pose(u, clip, t + u.ph * 1.3); };
const danh = (u, t, tH, k = 0) => { const a = clipFor(u.type, attackNames(u.type)[k % attackNames(u.type).length]); applyPose(u, samplePose(a, clamp(a.impact * a.duration + (t - tH), 0, a.duration))); };

window.renderAt = function (t, quality = .93) {
  const { renderer, scene, field, camera, fx, units, get, da } = S;
  field.update(t); units.forEach(u => { u.object.visible = false; }); da.forEach(d => { d.m.visible = false; });
  const c = CUT.findLastIndex(x => t >= x - 1e-6), u0 = CUT[c], u1 = CUT[c + 1] ?? 10, k = clamp((t - u0) / (u1 - u0)), e = smooth(k);
  let pos, tgt, fov = 38, roll = 0, sun = 1;
  if (c === 0) {                                                   // sau lưng quân Đỏ, trống đại hai bên, quân Đen bên kia sông
    units.forEach(u => nghiem(u, t, u.type === 'k' ? 'alert' : 'idle'));
    pos = V(lerp(-.5, .15, e), lerp(1.55, 2.0, e), lerp(9.9, 7.9, e)); tgt = V(0, lerp(1.0, .8, e), -1.5); fov = lerp(44, 40, e);
  } else if (c === 1 || c === 2) {                                 // lia dọc hàng quân: Đỏ rồi Đen, hai chiều ngược nhau
    const s = c === 1 ? 1 : -1; units.filter(u => u.s === s).forEach(u => nghiem(u, t, 'idle'));
    const x = s * lerp(-4.4, -.2, k); pos = V(x, lerp(.62, .95, e), s * -.55); tgt = V(x + s * 1.5, lerp(.55, .8, e), s * 2.4); fov = 42; roll = s * .025;
  } else if (c === 3) {                                            // xông trận qua sông, đá bay trên đầu
    units.forEach(u => {
      const nhanh = { n: 2.05, r: 1.9, p: 1.35, k: 1.15, a: 1.2, b: 1.1, c: .15 }[u.type], q = Math.max(0, t - 5 - .12 * u.ph), di = nhanh * (q < .3 ? q * q / .6 : q - .15);
      put(u, u.x * .92, u.s * Math.max(.42, u.d - di)); const chay = clipFor(u.type, 'run'); pose(u, 'ready', t, [chay, di / 1.1 * chay.duration + u.ph], clamp(q * 5)); lan(u, di);
    });
    da.forEach(d => { const v = (t - d.t0) / .95; if (v < 0 || v > 1) return; d.m.visible = true; d.m.position.set(d.x + d.dx * v, .8 + 9.5 * v * (1 - v), d.s * lerp(4.2, -3.2, v)); d.m.rotation.set(v * 9, v * 5, 0); });
    pos = V(lerp(-5.0, -4.72, e), lerp(3.1, 1.75, e), lerp(.9, .1, e)); tgt = V(lerp(.2, .6, e), lerp(.1, .45, e), 0); fov = 50; roll = -.02;
  } else if (c === 4) {                                            // hai Tướng đối mặt giữa trận
    const r = get('r', 'k'), b = get('b', 'k'), q = t - 6.5;
    for (const u of [r, b]) { put(u, 0, u.s * lerp(1.75, .92, smooth(clamp(q / 1.4)))); const di = clipFor('k', 'walk'); pose(u, 'ready', t, [di, q * .95], 1 - smooth(seg(q, 1.0, 1.4))); }
    units.filter(u => u.type !== 'k' && u.type !== 'c').forEach(u => { put(u, 1.5 + Math.abs(u.x) * .75 + (u.x > 0 ? .5 : 0), u.s * (.55 + (u.d - 1.6) * .8)); danh(u, (t * 1.1 + u.ph * 1.5) % 1.2, .55, u.i); });
    pos = V(lerp(-3.7, -2.55, e), lerp(.75, .95, e), lerp(-.55, .35, e)); tgt = V(.1, .78, 0); fov = 36;
  } else {                                                         // ba nhát chém nhanh, khớp tiếng kiếm
    const loai = ['r', 'n', 'k'][c - 5], hit = [8.12, 8.42, 8.68][c - 5], r = get('r', loai), b = get('b', loai);
    for (const u of [r, b]) {
      const xa = { r: .82, n: .66, k: .74 }[loai], q = t - hit; put(u, 0, u.s * (xa + Math.max(0, -q) * 2.2 + .12 * smooth(clamp(q * 5))));
      if (loai === 'k' && t > 8.76) danh(u, t, 8.86, 1); else danh(u, t, hit, 0); lan(u, -Math.max(0, -q) * 2.2);
    }
    units.filter(u => u.type === 'p').forEach(u => { put(u, 2.0 + Math.abs(u.x) * .55 + (u.x > 0 ? .3 : 0), u.s * (.5 + .22 * (u.i % 3))); danh(u, (t * 1.2 + u.ph * 1.4) % 1.2, .5, u.i); });
    const g = [[-2.15, .5, .45, .55], [-1.95, .72, -.6, .78], [-2.15, .98, .3, .98]][c - 5]; pos = V(g[0] + .25 * k, g[1], g[2]); tgt = V(0, g[3], 0); fov = 38; roll = [.04, -.05, .03][c - 5];
  }
  if (S.doc) [pos, fov, roll] = doc(S.doc[c] || {}, pos, tgt, fov, roll, k);
  // rung máy theo trống và theo nhát chém
  let r = 0; for (const b of TRONG) if (t >= b) r = Math.max(r, Math.exp(-(t - b) * 11) * (t < 2 ? .5 : t >= 8 ? 1.25 : .8));
  const a = .022 * r * (c >= 4 ? .8 : 1.3); pos.x += a * Math.sin(t * 97); pos.y += a * Math.cos(t * 83);
  camera.position.copy(pos); camera.fov = fov; camera.lookAt(tgt); camera.rotateZ(roll + .15 * a * Math.sin(t * 71)); camera.updateProjectionMatrix();
  fx.setScale(S.H, fov); fx.update(t);
  renderer.toneMappingExposure = (c === 0 ? .92 : 1.12) * (1 + .10 * r) * sun;
  renderer.render(scene, camera);
  window.lastStats = { triangles: renderer.info.render.triangles, cam: pos.toArray() };
  return renderer.domElement.toDataURL('image/jpeg', quality);
};
window.pageReady = true;
