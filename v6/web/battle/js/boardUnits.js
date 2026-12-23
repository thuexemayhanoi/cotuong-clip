// Bộ quân "tượng lính" cho góc bàn cờ của ô 3D bên trái: khối nổi, đậm nét, mỗi loại một dáng riêng để nhìn nhỏ vẫn nhận ra.
// Dùng lại xương, nhịp đánh và biên đạo của units.js/clips6.js; chỉ thay hình dáng, tỉ lệ và màu. Hình học tự viết, không lưới ngoài.
// Dáng: Tướng bốn cờ lưng, soái kỳ + mũ lông trĩ; Sĩ khiên cao + đao trăng; Tượng voi cõng tháp; Mã ngựa chồm + giáo dài;
// Xe bánh lớn, hai ngựa kéo; Pháo máy bắn đá giơ cần, đá to; Tốt nón tròn, khiên tròn, giáo ngắn.
import * as THREE from 'three';
import { KIT } from './units.js';
import { HUMANOID, HORSE_RIDER, ELEPHANT_RIDER, CHARIOT, TREBUCHET } from './rigs6.js';
import { muscleLimb, skirtGeometry } from './sculpt.js';

const PI = Math.PI;
const { frame, P, legs, seatedLegs, arms, torso, coat, capeMesh, head, helmetRound, horse, handPos } = KIT;

// ---------------------------------------------------------------- màu: sáng, ít kim loại để nhìn từ xa không bị tối
const MAU = {
  r: { primary: 0xe39a2e, secondary: 0xffd873, lacquer: 0xd42518, cloth: 0xe23c26, cape: 0xc0180f, dark: 0x5b2418, hide: 0xf1e3cd, hair: 0x2a1712, wood: 0xa3672f, ele: 0xa59b94 },
  b: { primary: 0x9fb2d2, secondary: 0xf4f8ff, lacquer: 0x1c49cf, cloth: 0x2d66ea, cape: 0x1638b4, dark: 0x1c2136, hide: 0x3b4152, hair: 0x11131c, wood: 0x7f6a58, ele: 0x8d93a3 },
};
// Chữ Hán trên quân: mực đậm trên nền ngà dịu (studio nâng sáng ×1,28 nên nền phải tối hơn mắt nhìn), cùng kiểu với quân của bàn 2D.
const CHU = { r: { k: '帥', a: '仕', b: '相', n: '馬', r: '車', c: '炮', p: '兵' }, b: { k: '將', a: '士', b: '象', n: '馬', r: '車', c: '砲', p: '卒' } };
const ANH = {};
export function anhChu(type, side) {
  if (ANH[side + type]) return ANH[side + type];
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), muc = side === 'r' ? '#7d0d05' : '#0a1c48';
  g.fillStyle = muc; g.beginPath(); g.arc(128, 128, 127, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#dcc596'; g.beginPath(); g.arc(128, 128, 117, 0, Math.PI * 2); g.fill();
  g.fillStyle = muc; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  g.font = '700 188px "Noto Sans CJK TC",sans-serif'; const chu = CHU[side][type], m = g.measureText(chu);
  g.fillText(chu, 128, 128 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return (ANH[side + type] = t);
}

function paint(m, side) {
  for (const [k, c] of Object.entries(MAU[side])) m[k].color.set(c);
  for (const k of ['primary', 'secondary']) { m[k].metalness = 0.38; m[k].roughness = 0.42; m[k].bumpScale = 0.3; }
  for (const k of ['cloth', 'cape', 'lacquer', 'hide', 'ele', 'wood']) m[k].bumpScale = 0.2;
  m.ivory.color.set(0xfff6df); m.stone.color.set(0xb9b2a6);
}

// ---------------------------------------------------------------- mảnh dùng chung
const day = (shape, d = 0.05, bevel = 0) => { const g = new THREE.ExtrudeGeometry(shape, { depth: d, bevelEnabled: bevel > 0, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 1, curveSegments: 8 }); g.translate(0, 0, -d / 2); return g; };
const da = (pts) => new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
function can(R, o, y0, y1, r = 0.045) { const [x, , z] = handPos(o); R.limb('wood', 'hand.R', [x, o[1] + y0, z], [x, o[1] + y1, z], r, r, 8); return [x, z]; }
function muiGiao(R, o, y, k = 1) {        // mũi giáo to bản, chùm tua đỏ/xanh
  const [x, , z] = handPos(o);
  if (R.detail >= 1) {                    // quay cận (mở màn): lưỡi lá thật, tua vải rủ thay chùm tròn
    const la = new THREE.LatheGeometry([[0.03, 0], [0.05, 0.04], [0.035, 0.09], [0.1, 0.2], [0.085, 0.36], [0.001, 0.62]].map(([a, b]) => new THREE.Vector2(a * k, b * k)), 6); la.scale(1, 1, 0.35);
    R.add('secondary', la, 'hand.R', { pos: [x, o[1] + y - 0.02, z] });
    R.add('cape', new THREE.ConeGeometry(0.1 * k, 0.3 * k, 12, 1, true), 'hand.R', { pos: [x, o[1] + y - 0.14 * k, z] });
    return;
  }
  const g = new THREE.ConeGeometry(0.13 * k, 0.5 * k, 4); g.scale(1, 1, 0.45);
  R.add('secondary', g, 'hand.R', { pos: [x, o[1] + y + 0.22 * k, z] });
  R.ball('cape', 'hand.R', [x, o[1] + y - 0.08 * k, z], 0.13 * k, { seg: 10, scale: [1, 1.15, 1] });
}
// Khiên gắn cẳng tay trái, mặt quay ra sườn. Tay cầm khiên gập khoảng 1,1 rad nên khiên cao dựng sẵn góc bù để đứng thẳng.
const quanhX = (c, g, dx, dy, dz = 0) => [c[0] + dx, c[1] + dy * Math.cos(g) - dz * Math.sin(g), c[2] + dy * Math.sin(g) + dz * Math.cos(g)];
function khienTron(R, o, r = 0.4) {
  const c = P(o, 0.42, 1.08, 0.06), b = 'forearm.L';
  R.add('lacquer', new THREE.SphereGeometry(r, R.seg(22), 8, 0, PI * 2, 0, PI / 2).scale(1, 0.42, 1), b, { pos: c, rot: [0, 0, -PI / 2] });
  R.torus('secondary', b, c, r, 0.055, { seg: 24, rot: [0, PI / 2, 0] });
  R.ball('secondary', b, [c[0] + r * 0.38, c[1], c[2]], r * 0.32, { seg: 14, scale: [0.7, 1, 1] });
  R.torus('secondary', b, [c[0] + r * 0.3, c[1], c[2]], r * 0.62, 0.028, { seg: 20, rot: [0, PI / 2, 0] });
}
// khiên cao kiểu cổng thành cho Sĩ
function khienCao(R, o, bu = 1.06) {
  const c = P(o, 0.44, 1.02, 0.26), b = 'forearm.L', w = 0.34, h = 0.54;
  const s = (k) => da([[-w * k, -h * k], [w * k, -h * k], [w * k, h * 0.62 * k], [0, h * k], [-w * k, h * 0.62 * k]]);
  R.add('secondary', day(s(1.12), 0.07), b, { pos: c, rot: [bu, PI / 2, 0] });
  R.add('lacquer', day(s(0.92), 0.12), b, { pos: c, rot: [bu, PI / 2, 0] });
  R.add('secondary', day(da([[0, 0.25], [0.17, 0], [0, -0.25], [-0.17, 0]]), 0.17), b, { pos: quanhX(c, bu, 0, -0.06), rot: [bu, PI / 2, 0] });
}
function giapVai(R, o, r = 0.2) { for (const s of [1, -1]) { const b = 'upperarm.' + (s > 0 ? 'L' : 'R'); R.ball('primary', b, P(o, 0.27 * s, 1.52, 0), r, { seg: 14, scale: [1.1, 0.78, 1.15] }); R.torus('secondary', b, P(o, 0.28 * s, 1.47, 0), r * 1.06, 0.032, { seg: 16, rot: [PI / 2, 0, 0] }); } }
// thân lính lùn chắc: chân dày, áo giáp xòe, tay to
function linh(R, o, { hem = 0.5, w = 1.25, r1 = 0.36, rows = 3, vest = 'primary', skirt = 'primary' } = {}) {
  legs(R, o, { r: 0.105, trousers: 'cloth', greaves: 'dark' });
  coat(R, o, { top: 1.0, hem, r0: 0.25, r1, rows, slot: skirt, robeHem: hem - 0.12 });
  torso(R, o, { w, vest, rows: 3 });
  arms(R, o, { r: 0.085, gr: 0.16, layers: 1, bracer: 'primary', hands: 'skin' });
}
function mu(R, H, { plume = 0 } = {}) {   // mũ trận chung: chóp tròn, vành vàng, ngù
  helmetRound(R, H, { tassel: null, curtain: true, knob: true, tall: 1.05 });
  R.torus('secondary', 'head', [H.x, H.y + H.r * 0.22, H.z - H.r * 0.05], H.r * 1.16, H.r * 0.17, { rot: [PI / 2, 0, 0], seg: 18 });
  if (plume) R.add('cape', muscleLimb([H.x, H.y + H.r * 1.25, H.z - H.r * 0.1], [H.x, H.y + H.r * (1.25 + plume), H.z - H.r * (0.5 + plume * 0.35)], H.r * 0.3, H.r * 0.18, { belly: 0.7, seg: R.seg(10) }), 'head');
}

// ---------------------------------------------------------------- bảy loại quân
function tot(R) {
  const o = frame(R);
  linh(R, o, { hem: 0.66, r1: 0.34, rows: 2, skirt: 'cloth' });
  R.torus('secondary', 'hips', P(o, 0, 1.0, 0), 0.25, 0.045, { rot: [PI / 2, 0, 0], scale: [1, 0.78, 1], seg: 18 });
  const H = head(R, o, { expr: 'fierce', r: 0.12, hair: 'short' });
  // nón trận tròn rộng: dấu nhận ra Tốt khi nhìn từ trên xuống
  R.add('lacquer', new THREE.ConeGeometry(H.r * 1.75, H.r * 1.1, R.seg(26)), 'head', { pos: [H.x, H.y + H.r * 0.98, H.z - H.r * 0.22], rot: [-0.3, 0, 0] });
  R.torus('secondary', 'head', [H.x, H.y + H.r * 0.46, H.z - H.r * 0.06], H.r * 1.73, H.r * 0.17, { rot: [PI / 2 - 0.3, 0, 0], seg: 26 });
  R.ball('secondary', 'head', [H.x, H.y + H.r * 1.52, H.z - H.r * 0.4], H.r * 0.28, { seg: 10 });
  khienTron(R, o, 0.4);
  can(R, o, 0.12, 2.2); muiGiao(R, o, 2.2, 1);
  return { weapon: ['hand.R', [handPos(o)[0], o[1] + 2.6, 0]] };
}
function si(R) {
  const o = frame(R);
  linh(R, o, { hem: 0.36, r1: 0.4, rows: 4 }); giapVai(R, o, 0.2);
  const H = head(R, o, { expr: 'fierce', moustache: true, r: 0.12 });
  mu(R, H, { plume: 1.9 });
  khienCao(R, o);
  // đao trăng: lưỡi cong to trên cán dài
  const [x, z] = can(R, o, 0.05, 2.35, 0.048);
  const s = new THREE.Shape(); s.absarc(0, 0, 0.42, -1.25, 1.25, false); s.absarc(-0.2, 0, 0.46, 0.98, -0.98, true);
  R.add('secondary', day(s, 0.06), 'hand.R', { pos: [x, o[1] + 2.35, z], rot: [0, -PI / 2, 0.15] });
  R.add('secondary', new THREE.ConeGeometry(0.09, 0.36, 4), 'hand.R', { pos: [x, o[1] + 2.66, z] });
  R.ball('cape', 'hand.R', [x, o[1] + 1.95, z], 0.12, { seg: 10 });
  return { weapon: ['hand.R', [x, o[1] + 2.8, z]] };
}
function tuong(R, side) {
  const o = frame(R);
  linh(R, o, { hem: 0.3, r1: 0.44, rows: 5, w: 1.35 }); giapVai(R, o, 0.23);
  const H = head(R, o, { expr: 'stern', beard: 'long', moustache: true, r: 0.124 });
  mu(R, H);
  // mũ miện: vòng gai vàng và đôi lông trĩ dài
  for (let i = 0; i < 7; i++) { const a = (i / 7) * PI * 2; R.add('secondary', new THREE.ConeGeometry(H.r * 0.26, H.r * 0.95, 4), 'head', { pos: [H.x + Math.sin(a) * H.r * 1.05, H.y + H.r * 0.75, H.z + Math.cos(a) * H.r * 1.05] }); }
  for (const s of [1, -1]) {
    const c = new THREE.CatmullRomCurve3([[0.3, 1.1, 0], [0.9, 2.9, -0.5], [2.1, 4.0, -1.6], [3.3, 3.7, -2.7]].map(([a, b, d]) => new THREE.Vector3(H.x + s * a * H.r, H.y + b * H.r, H.z + d * H.r)));
    R.add('secondary', new THREE.TubeGeometry(c, R.seg(16), H.r * 0.15, 5, false), 'head');
  }
  capeMesh(R, o, { width: 0.95, len: 1.25 });
  // bốn cờ lưng xòe quạt: dấu nhận ra Tướng
  const nga = R.detail >= 1 ? -0.42 : side === 'r' ? 0.62 : -0.62, goc = new THREE.Vector3(...P(o, 0, 1.3, side === 'r' ? -0.3 : -0.27));
  const q = (x, y, z = 0) => { const v = new THREE.Vector3(x, y, z).applyEuler(new THREE.Euler(nga, 0, 0)).add(goc); return [v.x, v.y, v.z]; };
  for (const a of [-1.12, -0.6, 0.6, 1.12]) {
    const L = 1.5, dx = Math.sin(a), dy = Math.cos(a), s = a > 0 ? 1 : -1;
    R.limb('wood', 'chest', q(0, 0), q(dx * L, dy * L), 0.032, 0.03, 6); R.ball('secondary', 'chest', q(dx * L, dy * L), 0.065, { seg: 8 });
    for (const [slot, k, d] of [['secondary', 1, 0.03], ['lacquer', 0.76, 0.055]]) R.add(slot, day(da([[0, 0.36 * k], [0.62 * k * s, 0.02], [0, -0.36 * k]]), d), 'chest', { pos: q(dx * (L - 0.42) + 0.04 * s * dy, dy * (L - 0.42)), rot: [nga, 0, -a * 0.9] });
  }
  R.limb('wood', 'chest', q(0, 0), q(0, 0.94), 0.036, 0.034, 6); R.ball('secondary', 'chest', q(0, 1.84), 0.085, { seg: 8 });
  // soái kỳ không ghi chữ: chữ 帥/將 chỉ có ở bảng trước đế, để không trông như có hai Tướng
  const vuong = (k) => da([[-0.34 * k, -0.36 * k], [0.34 * k, -0.36 * k], [0.34 * k, 0.36 * k], [-0.34 * k, 0.36 * k]]);
  for (const [slot, sh, d] of [['secondary', vuong(1), 0.05], ['lacquer', vuong(0.8), 0.075], ['secondary', da([[0, 0.2], [0.18, 0], [0, -0.2], [-0.18, 0]]), 0.1]]) R.add(slot, day(sh, d), 'chest', { pos: q(0, 1.36), rot: [nga, 0, 0] });
  // gươm lệnh to bản
  const [x, , z] = handPos(o), y = o[1] + 0.9;
  R.limb('dark', 'hand.R', [x, y - 0.12, z], [x, y + 0.12, z], 0.04, 0.04, 8);
  R.box('secondary', 'hand.R', [x, y + 0.15, z], [0.08, 0.07, 0.3]);
  const g = new THREE.CylinderGeometry(0.03, 0.1, 1.0, 4); g.scale(0.45, 1, 1); R.add('secondary', g, 'hand.R', { pos: [x, y + 0.67, z] });
  return { weapon: ['hand.R', [x, y + 1.17, z]] };
}
// yên phủ màu phe lớn, viền vàng, cho ngựa
function aoNgua(R, body, c, k = 1) {
  R.add('cape', skirtGeometry(0.33, 0.4, 0.46, R.detail, 10), body, { pos: [c.x, c.y - 0.05 * k, c.z - 0.06], scale: [k * 0.98, k, k * 1.75] });
  R.torus('secondary', body, [c.x, c.y - 0.28 * k, c.z - 0.06], 0.4 * k, 0.03, { rot: [PI / 2, 0, 0], scale: [0.98, 1.75, 1], seg: 26 });
}
function ma(R, side) {
  horse(R, 'horse', side, { k: 1, plate: false }); aoNgua(R, 'horse.body', R.world['horse.body']);
  // bờm dựng dày
  const N = R.world['horse.neck'], Hd = R.world['horse.head'];
  R.add('hair', muscleLimb([N.x, N.y - 0.02, N.z - 0.16], [Hd.x, Hd.y + 0.13, Hd.z - 0.12], 0.07, 0.085, { belly: 0.6, seg: R.seg(8) }), 'horse.neck');
  const o = frame(R);
  seatedLegs(R, o, { slot: 'cloth', greaves: 'primary', spread: 0.16 });
  torso(R, o, { w: 1.2, vest: 'primary', rows: 3 }); arms(R, o, { r: 0.085, gr: 0.16, layers: 1, bracer: 'primary', hands: 'skin' }); giapVai(R, o, 0.18);
  const H = head(R, o, { expr: 'fierce', r: 0.12 });
  mu(R, H, { plume: 1.5 });
  can(R, o, 0.0, 2.35, 0.045); muiGiao(R, o, 2.35, 1.05);
  return { weapon: ['hand.R', [handPos(o)[0], o[1] + 2.85, 0]] };
}
function tuongVoi(R, side) {
  const W = R.world, B = W['ele.body'], Hd = W['ele.head'];
  R.ball('ele', 'ele.body', [B.x, B.y, B.z], 0.6, { seg: 26, scale: [0.86, 0.95, 1.55] });
  R.ball('ele', 'ele.head', [Hd.x, Hd.y + 0.05, Hd.z + 0.08], 0.42, { seg: 20, scale: [0.95, 1.02, 0.95] });
  for (const s of [1, -1]) {
    R.ball('hair', 'ele.head', [Hd.x + s * 0.3, Hd.y + 0.12, Hd.z + 0.33], 0.055, { seg: 8 });
    const E = W[s > 0 ? 'ear.L' : 'ear.R'], b = s > 0 ? 'ear.L' : 'ear.R';
    R.ball('ele', b, [E.x + s * 0.24, E.y - 0.06, E.z - 0.06], 0.46, { seg: 16, scale: [0.2, 1.05, 0.95], rot: [0, -s * 0.5, 0] });
    R.ball('cape', b, [E.x + s * 0.275, E.y - 0.08, E.z - 0.03], 0.34, { seg: 14, scale: [0.2, 1.02, 0.92], rot: [0, -s * 0.5, 0] });
    const c = new THREE.CatmullRomCurve3([[0.2, -0.22, 0.32], [0.26, -0.42, 0.58], [0.28, -0.36, 0.92], [0.24, -0.1, 1.16]].map(([a, y, z]) => new THREE.Vector3(Hd.x + s * a, Hd.y + y, Hd.z + z)));
    const g = new THREE.TubeGeometry(c, 12, 0.075, 8, false), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const t = Math.floor(i / 9) / 12, q = c.getPointAt(Math.min(1, t)), k = 1 - 0.8 * t; p.setXYZ(i, q.x + (p.getX(i) - q.x) * k, q.y + (p.getY(i) - q.y) * k, q.z + (p.getZ(i) - q.z) * k); }
    g.computeVertexNormals(); R.add('ivory', g, 'ele.head');
  }
  // vòi ba đốt, to dần về gốc: tư thế giơ vòi đặt ở TU_THE
  const T = ['trunk.1', 'trunk.2', 'trunk.3'].map(n => W[n]);
  R.add('ele', muscleLimb([Hd.x, Hd.y - 0.08, Hd.z + 0.3], [T[0].x, T[0].y, T[0].z], 0.22, 0.18, { belly: 0.05, seg: R.seg(14) }), 'ele.head');
  R.ball('ele', 'trunk.1', [T[0].x, T[0].y, T[0].z], 0.18, { seg: 12 });
  R.add('ele', muscleLimb([T[0].x, T[0].y, T[0].z], [T[1].x, T[1].y, T[1].z], 0.18, 0.14, { belly: 0, seg: R.seg(14) }), 'trunk.1');
  R.ball('ele', 'trunk.2', [T[1].x, T[1].y, T[1].z], 0.142, { seg: 12 });
  R.add('ele', muscleLimb([T[1].x, T[1].y, T[1].z], [T[2].x, T[2].y, T[2].z], 0.14, 0.11, { belly: 0, seg: R.seg(14) }), 'trunk.2');
  R.ball('ele', 'trunk.3', [T[2].x, T[2].y, T[2].z], 0.112, { seg: 12 });
  R.add('ele', muscleLimb([T[2].x, T[2].y, T[2].z], [T[2].x, T[2].y - 0.3, T[2].z + 0.03], 0.11, 0.09, { belly: 0, seg: R.seg(12) }), 'trunk.3');
  for (const s of ['FL', 'FR', 'BL', 'BR']) {
    const U = W[`eleg.${s}.u`], L = W[`eleg.${s}.l`];
    R.add('ele', muscleLimb([U.x, U.y + 0.2, U.z], [L.x, L.y, L.z], 0.27, 0.21, { belly: 0.1, seg: R.seg(14) }), `eleg.${s}.u`);
    R.add('ele', muscleLimb([L.x, L.y + 0.04, L.z], [L.x, 0.05, L.z], 0.21, 0.22, { belly: 0.02, seg: R.seg(14) }), `eleg.${s}.l`);
    R.ball('ele', `eleg.${s}.l`, [L.x, L.y, L.z], 0.215, { seg: 12 }); R.ball('ele', `eleg.${s}.l`, [L.x, 0.1, L.z], 0.225, { seg: 14, scale: [1, 0.6, 1] });
    R.torus('secondary', `eleg.${s}.l`, [L.x, 0.2, L.z], 0.215, 0.035, { rot: [PI / 2, 0, 0], seg: 16 });
  }
  R.add('ele', muscleLimb([B.x, B.y + 0.05, B.z - 0.9], [B.x, B.y - 0.55, B.z - 1.05], 0.05, 0.03, { seg: 6 }), 'ele.tail');
  // áo voi màu phe, viền vàng; mặt nạ trán
  R.add('cape', skirtGeometry(0.57, 0.65, 0.5, R.detail, 8), 'ele.body', { pos: [B.x, B.y + 0.24, B.z - 0.12], scale: [0.98, 1, 1.28] });
  R.ball('cape', 'ele.body', [B.x, B.y + 0.42, B.z - 0.12], 0.57, { seg: 20, scale: [1, 0.45, 1.3], thetaLen: PI / 2 });
  R.torus('secondary', 'ele.body', [B.x, B.y - 0.01, B.z - 0.12], 0.65, 0.045, { rot: [PI / 2, 0, 0], scale: [0.98, 1.28, 1], seg: 28 });
  R.add('lacquer', day(da([[-0.2, 0.26], [0.2, 0.26], [0, -0.26]]), 0.07), 'ele.head', { pos: [Hd.x, Hd.y + 0.27, Hd.z + 0.45], rot: [-0.5, 0, 0] });
  R.ball('secondary', 'ele.head', [Hd.x, Hd.y + 0.35, Hd.z + 0.44], 0.07, { seg: 10 });
  // tháp chiến trên lưng: thùng có lỗ châu mai và cờ hiệu
  const h = W.howdah, S = 0.4;
  R.box('lacquer', 'howdah', [h.x, h.y + 0.22, h.z], [S * 2, 0.36, S * 2]);
  for (const y of [0.05, 0.4]) R.box('secondary', 'howdah', [h.x, h.y + y, h.z], [S * 2 + 0.08, 0.075, S * 2 + 0.08]);
  for (const x of [-1, 0, 1]) for (const z of [-1, 0, 1]) if (x || z) R.box('lacquer', 'howdah', [h.x + x * (S - 0.08), h.y + 0.5, h.z + z * (S - 0.08)], [0.18, 0.18, 0.18]);
  coHieu(R, 'howdah', [h.x, h.y + 0.4, h.z - 0.2], 1.05, 0.62);
  const o = frame(R);
  seatedLegs(R, o, { spread: 0.24, slot: 'cloth', greaves: 'cloth', fold: 1 });
  torso(R, o, { w: 1.1, vest: 'primary', rows: 3 }); arms(R, o, { r: 0.08, guard: 'primary', gr: 0.15, layers: 1, bracer: 'dark', hands: 'skin' });
  mu(R, head(R, o, { expr: 'calm', r: 0.12, hair: 'short' }));
  can(R, o, 0.5, 1.6, 0.035); muiGiao(R, o, 1.6, 0.6);
  return { weapon: ['hand.R', [handPos(o)[0], o[1] + 1.9, 0]] };
}
// cờ hiệu đuôi nheo cắm đứng
function coHieu(R, bone, c, H, L) {
  R.limb('wood', bone, c, [c[0], c[1] + H, c[2]], 0.032, 0.028, 6);
  R.ball('secondary', bone, [c[0], c[1] + H + 0.04, c[2]], 0.06, { seg: 8 });
  for (const [slot, k, d] of [['secondary', 1, 0.03], ['lacquer', 0.8, 0.055]]) R.add(slot, day(da([[0, 0.3 * k], [-L * k, 0.2 * k], [-L * 0.72 * k, 0], [-L * k, -0.2 * k], [0, -0.3 * k]]), d), bone, { pos: [c[0], c[1] + H - 0.33, c[2] - 0.02], rot: [0, -PI / 2, 0] });
}
function banhXe(R, b, c, r, day_ = 0.07) {
  R.torus('lacquer', b, [c.x, c.y, c.z], r * 0.86, r * 0.13, { rot: [0, PI / 2, 0], seg: 30 });
  R.torus('secondary', b, [c.x, c.y, c.z], r * 0.985, r * 0.055, { rot: [0, PI / 2, 0], seg: 30 });
  for (let i = 0; i < 4; i++) R.box('secondary', b, [c.x, c.y, c.z], [day_ * 0.8, r * 1.72, r * 0.1], [i * PI / 4, 0, 0]);
  R.cyl('secondary', b, [c.x, c.y, c.z], r * 0.2, r * 0.2, day_ * 2.6, { seg: 14, rot: [0, 0, PI / 2] });
}
function xe(R, side) {
  const W = R.world, C = W.car;
  // thùng xe cao, thành sau hở, viền vàng dày
  R.box('wood', 'car', [C.x, C.y + 0.02, C.z], [1.0, 0.09, 1.0]);
  for (const s of [1, -1]) { R.add('lacquer', day(da([[-0.5, 0], [0.5, 0], [0.5, 0.72], [0.1, 0.6], [-0.5, 0.36]]), 0.07), 'car', { pos: [C.x + s * 0.5, C.y + 0.05, C.z], rot: [0, -PI / 2, 0] }); R.limb('secondary', 'car', [C.x + s * 0.5, C.y + 0.42, C.z - 0.5], [C.x + s * 0.5, C.y + 0.78, C.z + 0.52], 0.045, 0.045, 6); }
  R.box('lacquer', 'car', [C.x, C.y + 0.4, C.z + 0.5], [1.05, 0.72, 0.07]); R.box('secondary', 'car', [C.x, C.y + 0.78, C.z + 0.5], [1.12, 0.09, 0.12]);
  banhXe(R, 'wheel.L', W['wheel.L'], 0.72); banhXe(R, 'wheel.R', W['wheel.R'], 0.72);
  const q = W.pole; R.limb('wood', 'pole', [q.x, q.y - 0.1, q.z - 0.3], [q.x, q.y + 0.15, q.z + 0.95], 0.05, 0.045, 8);
  R.limb('secondary', 'pole', [q.x - 0.46, q.y + 0.3, q.z + 0.72], [q.x + 0.46, q.y + 0.3, q.z + 0.72], 0.045, 0.045, 8);
  for (const p of ['h1', 'h2']) { horse(R, p, side, { k: 0.86, narrow: 0.9, saddle: false, plate: false }); aoNgua(R, p + '.body', W[p + '.body'], 0.86); }
  coHieu(R, 'car', [C.x, C.y + 0.1, C.z - 0.46], 2.75, 0.8);
  const o = frame(R);
  legs(R, o, { r: 0.1, trousers: 'cloth' }); coat(R, o, { top: 1.0, hem: 0.5, r0: 0.25, r1: 0.34, rows: 3, robeHem: 0.4 });
  torso(R, o, { w: 1.25, vest: 'primary', rows: 3 }); arms(R, o, { r: 0.085, gr: 0.16, layers: 1, bracer: 'primary', hands: 'skin' }); giapVai(R, o, 0.19);
  mu(R, head(R, o, { expr: 'fierce', moustache: true, r: 0.12 }), { plume: 1.2 });
  can(R, o, 0.1, 2.0, 0.045); muiGiao(R, o, 2.0, 1);
  return { weapon: ['hand.R', [handPos(o)[0], o[1] + 2.5, o[2]]] };
}
function phao(R) {
  const W = R.world, F = W.frame, A = W.axle;
  for (const s of [1, -1]) {
    R.box('lacquer', 'frame', [F.x + s * 0.44, F.y + 0.12, F.z], [0.16, 0.24, 1.7]); R.box('secondary', 'frame', [F.x + s * 0.44, F.y + 0.26, F.z], [0.18, 0.05, 1.72]);
    for (const dz of [-0.62, 0.62]) R.limb('wood', 'frame', [F.x + s * 0.44, F.y + 0.2, F.z + dz], [A.x + s * 0.4, A.y + 0.06, A.z], 0.085, 0.075, 8);
    R.cyl('secondary', 'frame', [A.x + s * 0.44, A.y, A.z], 0.16, 0.16, 0.14, { seg: 14, rot: [0, 0, PI / 2] });
  }
  for (const dz of [-0.7, 0.7]) R.box('wood', 'frame', [F.x, F.y + 0.12, F.z + dz], [0.9, 0.16, 0.16]);
  R.cyl('primary', 'axle', [A.x, A.y, A.z], 0.09, 0.09, 0.98, { seg: 12, rot: [0, 0, PI / 2] });
  for (const s of ['FL', 'FR', 'BL', 'BR']) banhXe(R, 'wheel.' + s, W['wheel.' + s], 0.36, 0.09);
  // cần bắn to, đối trọng phía trước, gàu và tảng đá lớn ở đầu
  const S = W.sling, L = A.z - S.z;
  R.limb('wood', 'arm', [A.x, A.y, A.z + 0.6], [A.x, A.y, S.z], 0.12, 0.085, 10);
  for (const k of [0.25, 0.6, 0.85]) R.cyl('secondary', 'arm', [A.x, A.y, A.z - L * k], 0.125, 0.125, 0.07, { seg: 12, rot: [PI / 2, 0, 0] });
  R.box('lacquer', 'arm', [A.x, A.y - 0.05, A.z + 0.62], [0.44, 0.44, 0.36]); R.box('secondary', 'arm', [A.x, A.y - 0.05, A.z + 0.62], [0.48, 0.1, 0.4]);
  R.ball('primary', 'arm', [S.x, S.y + 0.1, S.z - 0.14], 0.34, { seg: 16, thetaLen: PI / 2, rot: [PI, 0, 0], scale: [1, 0.75, 1] });
  R.torus('secondary', 'arm', [S.x, S.y + 0.1, S.z - 0.14], 0.34, 0.05, { rot: [PI / 2, 0, 0], seg: 20 });
  R.add('stone', new THREE.IcosahedronGeometry(0.31, 1), 'arm', { pos: [S.x, S.y + 0.2, S.z - 0.14] });
  const o = frame(R);
  linh(R, o, { hem: 0.45, r1: 0.35 }); giapVai(R, o, 0.18);
  mu(R, head(R, o, { expr: 'stern', beard: 'short', moustache: true, r: 0.12 }));
  const [x, z] = can(R, o, 0.6, 1.85, 0.035); R.add('cape', day(da([[0, 0.24], [-0.5, 0.12], [0, -0.06]]), 0.05), 'hand.R', { pos: [x, o[1] + 1.62, z], rot: [0, -PI / 2, 0] });
  return { weapon: ['hand.R', [x, o[1] + 1.9, z]], projectile: ['arm', [0, 0.2, -L]] };
}

// ---------------------------------------------------------------- khung xương nới lại cho hợp dáng mới (tên xương giữ nguyên nên mọi nhịp đánh vẫn chạy)
const doi = (defs, m) => defs.map(([n, p, o]) => [n, p, m[n] || o]);
const RIG_XE = doi(CHARIOT, { car: [0, 0.74, -0.62], 'wheel.L': [0.68, 0, 0], 'wheel.R': [-0.68, 0, 0], pole: [0, 0.12, 0.7], 'h1.body': [0.3, 1.02, 0.86], 'h2.body': [-0.3, 1.02, 0.86], hips: [-0.06, 0.98, -0.05] });
const RIG_PHAO = doi(TREBUCHET, { frame: [0, 0.4, 0], 'wheel.FL': [0.6, -0.04, 0.56], 'wheel.FR': [-0.6, -0.04, 0.56], 'wheel.BL': [0.6, -0.04, -0.56], 'wheel.BR': [-0.6, -0.04, -0.56], axle: [0, 1.0, 0], sling: [0, 0, -1.35], hips: [0, 0.6, 1.08] });

// Thế đứng yên: cộng thêm lên nhịp thở; tắt dần khi quân bắt đầu đi hoặc bị đánh. off tính theo mét của mô hình.
export const TU_THE = {
  k: { rot: { 'upperarm.R': [-0.5, 0, -0.35], 'thigh.L': [0, 0, 0.12], 'thigh.R': [0, 0, -0.12] } },
  a: { rot: { 'thigh.L': [-0.38, 0, 0.1], 'shin.L': [0.42, 0, 0], 'thigh.R': [0.3, 0, -0.1], spine: [0.06, 0, 0] }, off: { hips: [0, -0.05, 0] } },
  p: { rot: { 'thigh.L': [-0.5, 0, 0.1], 'shin.L': [0.55, 0, 0], 'thigh.R': [0.42, 0, -0.1], spine: [0.1, 0, 0], 'hand.R': [0.22, 0, 0] }, off: { hips: [0, -0.08, 0] } },
  n: { rot: { 'horse.body': [-0.42, 0, 0], 'leg.BL.u': [0.42, 0, 0], 'leg.BR.u': [0.3, 0, 0], 'leg.FL.u': [-0.55, 0, 0], 'leg.FL.l': [1.35, 0, 0], 'leg.FR.u': [-0.95, 0, 0], 'leg.FR.l': [1.5, 0, 0], 'horse.neck': [0.16, 0, 0], spine: [0.3, 0, 0], 'horse.tail': [-0.5, 0, 0] }, off: { 'horse.body': [0, 0.2, 0] } },
  b: { rot: { 'trunk.1': [-1.15, 0, 0], 'trunk.2': [-0.75, 0, 0], 'trunk.3': [-0.55, 0, 0], 'ele.head': [-0.12, 0, 0] } },
  c: { rot: { arm: [1.35, 0, 0] } },
};
// Góc xoay ngang so với hướng địch để lộ dáng nghiêng (độ): thú và xe quay nhiều, lính quay vừa.
export const XOAY = { r: { k: 0, a: 78, p: 78, n: 76, b: 74, r: 74, c: 74 }, b: { k: 0, a: 52, p: 62, n: 68, b: 62, r: 64, c: 68 } };

// Màu quân theo INTRO KÊNH cho ô 3D bên trái: vải trầm, giáp đồng và thép tối, da ngựa tự nhiên. Mặt lì, không phủ bóng.
const MAU_LI = {
  r: { primary: 0x8a5722, secondary: 0xb5832c, lacquer: 0x8f150e, cloth: 0x971f14, cape: 0x780d08, dark: 0x3e1d13, hide: 0xb9a588, hair: 0x2a1712, wood: 0x704623, ele: 0x7f766f },
  b: { primary: 0x47546c, secondary: 0x8390a6, lacquer: 0x142c7a, cloth: 0x1b397f, cape: 0x112468, dark: 0x161924, hide: 0x2a2d37, hair: 0x11131c, wood: 0x5b4938, ele: 0x686c77 },
};
function paintLi(m, side) {
  for (const [k, c] of Object.entries(MAU_LI[side])) m[k].color.set(c);
  for (const k of ['primary', 'secondary', 'lacquer', 'cloth', 'cape', 'dark', 'skin', 'hide', 'ele', 'ivory', 'wood', 'stone', 'hair']) {
    const x = m[k]; x.metalness = 0; x.roughness = 0.92; x.roughnessMap = null; x.envMapIntensity = 0.15; x.bumpScale = 0.25;
    if ('clearcoat' in x) { x.clearcoat = 0; x.sheen = 0; }
  }
  for (const k of ['primary', 'secondary']) { m[k].metalness = 0.15; m[k].roughness = 0.75; m[k].envMapIntensity = 0.3; }
  m.ivory.color.set(0xe9dcc0); m.stone.color.set(0xa59d90);
}
export const BAN = {
  key: 'ban2', detail: 0.42, paint,
  build: { k: tuong, a: si, p: tot, n: ma, b: tuongVoi, r: xe, c: phao },
  rigs: { k: HUMANOID, a: HUMANOID, p: HUMANOID, n: HORSE_RIDER, b: ELEPHANT_RIDER, r: RIG_XE, c: RIG_PHAO },
  height: { k: 1.32, a: 1.12, p: 1.0, n: 1.2, b: 1.3, r: 1.08, c: 1.0 },
  model: { k: 2.3, a: 2.15, p: 2.05, n: 2.75, b: 3.0, r: 2.9, c: 2.35 },
  bones: {
    k: { head: 1.45 }, a: { head: 1.42 }, p: { head: 1.5 }, c: { head: 1.45 },
    n: { head: 1.45, 'horse.neck': [1.35, 1, 1.15], 'horse.head': 1.22, 'leg.FL.u': [1.4, 1, 1.3], 'leg.FR.u': [1.4, 1, 1.3], 'leg.BL.u': [1.4, 1, 1.3], 'leg.BR.u': [1.4, 1, 1.3] },
    b: { head: 1.4 },
    r: { head: 1.45, 'h1.neck': [1.3, 1, 1.15], 'h2.neck': [1.3, 1, 1.15], 'h1.head': 1.2, 'h2.head': 1.2 },
  },
  wheel: { r: 0.72, c: 0.36 },
  tam: { n: 0.06, b: 0.2, r: 0.04 },      // tâm khối lệch về trước (m của mô hình): kéo về giữa đế
  beo: { k: 1.12, a: 1.16, p: 1.24 },     // bề ngang lính so với chiều cao: lùn, chắc, dễ thấy
};
// Bộ của ô 3D bên trái: dáng như BAN, sơn lì theo intro. BAN giữ nguyên vì mã dựng intro dùng.
export const BAN_LI = { ...BAN, key: 'ban-li', paint: paintLi };
