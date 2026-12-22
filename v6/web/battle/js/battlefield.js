// battlefield.js: Hán Sở Tranh Hùng battlefield (xiangqi board as a parade ground) for the V6 xiangqi clip.
// All geometry and textures are procedural and original. Every frame is a pure function of t:
// update(t) only writes into preallocated buffers (no Math.random, no Date, no per-frame allocation).
import * as THREE from 'three';
import { noiseCanvas, glyphTexture, mulberry32, hashStr, clamp, smooth, sqToXZ, FILES, SP } from './util.js';

const FONT = '"Noto Serif CJK TC","Noto Sans CJK TC",serif';
const G = -0.04;              // outer ground level (the playing field top is y = 0)
const TAU = Math.PI * 2;
const FIELD = { minX: -4.6, maxX: 4.6, minZ: -5.0, maxZ: 5.0 };

// ------------------------------------------------------------------ themes (data-driven)
export const BATTLEFIELDS = {
  hanso: {
    name: 'Hán Sở Tranh Hùng',
    exposure: 0.92,
    sun: { elev: 21, azim: 250, color: 0xffd09a, intensity: 2.7 },
    hemi: { sky: 0xbfcbe2, ground: 0x6e4e30, intensity: 0.62 },
    fill: { color: 0x9db6e6, intensity: 0.42, pos: [7, 5, 9] },
    rim: { color: 0xe4ecff, intensity: 0.75, pos: [6, 7, -10] },
    envIntensity: 0.32,
    fog: { color: 0xd8b48e, density: 0.0085 },
    sky: { zenith: '#56739f', upper: '#93a8c4', low: '#e2c29e', horizon: '#f2b67c', haze: '#d8b48e', ground: '#b49270' },
    earth: { a: [202, 170, 124], b: [178, 142, 100], path: [220, 194, 152], pave: [170, 160, 144] },
    outer: { grass: [112, 112, 64], dirt: [152, 124, 86] },
    lineColor: 0x24170f, studColor: 0x7a5528, haloAlpha: 0.3,
    water: { color: 0x3c6461, bed: 0x3b3125, opacity: 0.84 },
    stone: 0x8e8476, stoneDark: 0x6e655a, wood: 0x5b3d24, woodDark: 0x3a2716, woodLight: 0x7c5c3a,
    bronze: 0x9a6c32, steel: 0xb4b8c0, hide: 0xd8c49c, skin: 0xc49a74, lacquer: 0x8e1b14, whitewash: 0xd6cbb2,
    tablets: { top: ['楚', '河'], bottom: ['漢', '界'], topInk: '#1b1b25', bottomInk: '#7d1710', stone: [150, 142, 128] },
    red: {
      glyph: '漢', general: '帥', tent: 0xa3241b, tentDark: 0x4e100b, trim: 0xd2a140, drum: 0x8e1b14,
      bannerBg: '#a3191c', bannerFg: '#f3d27a', bannerBorder: '#d9a441', plaqueBg: '#6e1410', plaqueFg: '#f3d27a', plaqueBorder: '#d9a441',
      tunic: 0x9a2318, armor: 0x6b4a2a, helm: 0x7a5a2e, shield: 0x7a1812, roof: 0x4a2620, camp: 'drums',
    },
    black: {
      glyph: '楚', general: '將', tent: 0x272c4c, tentDark: 0x0f1122, trim: 0x9aa3b5, drum: 0x1c1c22,
      bannerBg: '#121218', bannerFg: '#dfe3ec', bannerBorder: '#8d96a8', plaqueBg: '#14141c', plaqueFg: '#dfe3ec', plaqueBorder: '#8d96a8',
      tunic: 0x262a40, armor: 0x2c2e36, helm: 0x1c1c24, shield: 0x1a1c2a, roof: 0x24252c, camp: 'gongs',
    },
    mountains: [
      { R: 46, lean: 0.9, hMin: 2, hMax: 7, f: 5, n: 110, base: 0x55583a, peak: 0x7c7650, haze: 0.12 },
      { R: 72, lean: 0.8, hMin: 6, hMax: 16, f: 4, n: 110, base: 0x4c5646, peak: 0x7a7866, haze: 0.32 },
      { R: 108, lean: 0.7, hMin: 14, hMax: 30, f: 3, n: 120, base: 0x56607a, peak: 0x8a8ea0, haze: 0.5 },
      { R: 150, lean: 0.6, hMin: 24, hMax: 46, f: 2.5, n: 120, base: 0x6a7290, peak: 0xa4a8ba, haze: 0.66 },
    ],
    trees: { count: 150, leaf: 0x3e4a2c, leaf2: 0x56603a, trunk: 0x4a3420 },
  },
};

// Sân "nhìn như bàn cờ vua": giữ nguyên doanh trại, quân và cờ xí của Hán Sở; ô đậm nhạt xen kẽ, nắng cao để bóng ngắn.
BATTLEFIELDS.hanso_ban = {
  ...BATTLEFIELDS.hanso,
  exposure: 0.74,   // studio.Left3D còn nâng sáng ×1,28 khi ghép
  sun: { elev: 50, azim: 236, color: 0xffeed2, intensity: 2.7 },
  hemi: { sky: 0xe6eefc, ground: 0x9a8262, intensity: 0.85 },
  fill: { color: 0xdfe8ff, intensity: 0.7, pos: [3, 7, 9] },
  rim: { color: 0xffffff, intensity: 0.9, pos: [5, 7, -10] },
  envIntensity: 0.42,
  checker: { light: [198, 176, 140], dark: [128, 84, 52], palaceLight: [214, 176, 112], palaceDark: [172, 106, 62], rim: [74, 44, 28] },
  outer: { grass: [74, 80, 46], dirt: [112, 90, 62] },
  fog: { color: 0xd8b48e, density: 0.003 },        // ống kính dài đứng xa: sương mỏng để quân không bạc màu
  lineColor: 0x3a2213, studColor: 0x5a3a20, haloAlpha: 0,
  water: { color: 0x2b7784, bed: 0x2a4a4c, opacity: 0.9 },
  stoneDark: 0x5b3a24,
};

// Sân cờ tướng cho góc toàn bàn: nền đất đá như INTRO KÊNH, kẻ đường đậm, không tô ô xen kẽ kiểu cờ vua.
BATTLEFIELDS.hanso_san = {
  ...BATTLEFIELDS.hanso_ban, checker: null, flatText: true, lineScale: 1.5,
  earth: { a: [158, 126, 86], b: [140, 108, 72], path: [168, 138, 98], pave: [150, 108, 66] }, pebble: 0.45,
  lineColor: 0x1c120b, studColor: 0x6b4a22, haloAlpha: 0.34,
  water: { color: 0x3c6461, bed: 0x3b3125, opacity: 0.88 },
  stoneDark: 0x5b4632,
};
// Cùng nền nhưng xanh ngọc theo bàn 2D ở giữa màn hình, đường kẻ vàng kem.
BATTLEFIELDS.hanso_ngoc = {
  ...BATTLEFIELDS.hanso_san,
  earth: { a: [60, 100, 88], b: [50, 88, 78], path: [68, 108, 94], pave: [74, 112, 92] }, pebble: 0.12,
  lineColor: 0xe2cf9a, studColor: 0xcaa75a, haloAlpha: 0.45,
  water: { color: 0x1f4a4a, bed: 0x1c3434, opacity: 0.92 },
  stoneDark: 0x6e4a26,
};

// ------------------------------------------------------------------ small helpers
const _e = new THREE.Euler(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3();
function M(x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) {
  _e.set(rx, ry, rz, 'YXZ'); _q.setFromEuler(_e);
  return new THREE.Matrix4().compose(_p.set(x, y, z), _q, _s.set(sx, sy, sz));
}
const mix3 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const fract = (x) => x - Math.floor(x);

const GEO = {};
const BOXG = new THREE.BoxGeometry(1, 1, 1);
const HIPG = new THREE.ConeGeometry(1, 1, 4).rotateY(Math.PI / 4);   // square hip roof, half-width 0.7071
function cylG(seg, top = 1) { const k = `c${seg}_${top}`; return GEO[k] || (GEO[k] = new THREE.CylinderGeometry(top, 1, 1, seg)); }
function coneG(seg) { const k = `k${seg}`; return GEO[k] || (GEO[k] = new THREE.ConeGeometry(1, 1, seg)); }
function icoG() { return GEO.ico || (GEO.ico = new THREE.IcosahedronGeometry(1, 0)); }

// collects transformed primitives with per-part vertex colours, merged into one geometry per key
class Batch {
  constructor() { this.map = new Map(); }
  add(key, geo, color, m) {
    const g = geo.clone();
    if (m) g.applyMatrix4(m);
    let l = this.map.get(key);
    if (!l) this.map.set(key, l = []);
    l.push(g, new THREE.Color(color));
  }
  geometry(key) {
    const l = this.map.get(key);
    if (!l || !l.length) return null;
    let nv = 0, ni = 0;
    for (let k = 0; k < l.length; k += 2) { const g = l[k]; const c = g.attributes.position.count; nv += c; ni += g.index ? g.index.count : c; }
    const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), col = new Float32Array(nv * 3);
    const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
    let vo = 0, io = 0;
    for (let k = 0; k < l.length; k += 2) {
      const g = l[k], c = l[k + 1];
      if (!g.attributes.normal) g.computeVertexNormals();
      const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv, cnt = p.count;
      for (let i = 0; i < cnt; i++) {
        const o = (vo + i) * 3;
        pos[o] = p.getX(i); pos[o + 1] = p.getY(i); pos[o + 2] = p.getZ(i);
        nor[o] = n.getX(i); nor[o + 1] = n.getY(i); nor[o + 2] = n.getZ(i);
        col[o] = c.r; col[o + 1] = c.g; col[o + 2] = c.b;
        if (u) { uv[(vo + i) * 2] = u.getX(i); uv[(vo + i) * 2 + 1] = u.getY(i); }
      }
      if (g.index) for (let i = 0; i < g.index.count; i++) idx[io++] = g.index.getX(i) + vo;
      else for (let i = 0; i < cnt; i++) idx[io++] = vo + i;
      vo += cnt;
      g.dispose();
    }
    const out = new THREE.BufferGeometry();
    out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    out.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    out.setAttribute('color', new THREE.BufferAttribute(col, 3));
    out.setIndex(new THREE.BufferAttribute(idx, 1));
    out.computeBoundingSphere();
    this.map.delete(key);
    return out;
  }
}

function builder(b, P = new THREE.Matrix4()) {
  const W = (m) => new THREE.Matrix4().multiplyMatrices(P, m);
  const self = {
    P,
    sub(x, y, z, rx = 0, ry = 0, rz = 0) { return builder(b, W(M(x, y, z, rx, ry, rz))); },
    box(key, col, x, y, z, sx, sy, sz, rx = 0, ry = 0, rz = 0) { b.add(key, BOXG, col, W(M(x, y, z, rx, ry, rz, sx, sy, sz))); return self; },
    cyl(key, col, x, y, z, r, h, seg = 8, rx = 0, ry = 0, rz = 0, top = 1) { b.add(key, cylG(seg, top), col, W(M(x, y, z, rx, ry, rz, r, h, r))); return self; },
    cone(key, col, x, y, z, r, h, seg = 8, rx = 0, ry = 0, rz = 0) { b.add(key, coneG(seg), col, W(M(x, y, z, rx, ry, rz, r, h, r))); return self; },
    ico(key, col, x, y, z, r) { b.add(key, icoG(), col, W(M(x, y, z, 0, 0, 0, r, r, r))); return self; },
    hip(key, col, x, yBase, z, w, h, d, ry = 0) { b.add(key, HIPG, col, W(M(x, yBase + h / 2, z, 0, ry, 0, w / 1.4142, h, d / 1.4142))); return self; },
    geo(key, col, g, m) { b.add(key, g, col, m ? W(m) : P.clone()); return self; },
  };
  return self;
}

function polyGeo(tris, cx = 0, cy = 0, cz = 0) {
  const p = [];
  for (const [a, b, c] of tris) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const mx = (a[0] + b[0] + c[0]) / 3 - cx, my = (a[1] + b[1] + c[1]) / 3 - cy, mz = (a[2] + b[2] + c[2]) / 3 - cz;
    if (nx * mx + ny * my + nz * mz >= 0) p.push(...a, ...b, ...c); else p.push(...a, ...c, ...b);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(p.length / 3 * 2), 2));
  g.computeVertexNormals();
  return g;
}
function prismGeo(L, W, H) {
  const A = [-L / 2, 0, W / 2], B = [L / 2, 0, W / 2], C = [L / 2, 0, -W / 2], D = [-L / 2, 0, -W / 2], R1 = [-L / 2, H, 0], R2 = [L / 2, H, 0];
  return polyGeo([[A, B, R2], [A, R2, R1], [D, C, R2], [D, R2, R1], [A, D, R1], [B, C, R2]], 0, H * 0.3, 0);
}

// tileable value-noise painter (lattice period divides the texture) for repeated textures
function tileTexture(size, seed, base, paint, colorSpace = THREE.SRGBColorSpace) {
  const rnd = mulberry32(seed), L = 128, lat = new Float32Array(L * L);
  for (let i = 0; i < lat.length; i++) lat[i] = rnd();
  const vn = (x, y, per) => {
    const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
    const x0 = ((xi % per) + per) % per, y0 = ((yi % per) + per) % per, x1 = (x0 + 1) % per, y1 = (y0 + 1) % per;
    const a = lat[y0 * L + x0], b = lat[y0 * L + x1], c = lat[y1 * L + x0], d = lat[y1 * L + x1];
    const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  };
  const fbm = (x, y, oct = 4) => { let s = 0, amp = 0.5, f = 1; for (let o = 0; o < oct; o++) { s += amp * vn(x * f, y * f, base * f); f *= 2; amp *= 0.5; } return s; };
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d'), img = g.createImageData(size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const [r, gg, b] = paint(x / size * base, y / size * base, fbm, rnd);
    const k = (y * size + x) * 4;
    img.data[k] = r; img.data[k + 1] = gg; img.data[k + 2] = b; img.data[k + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = colorSpace; t.anisotropy = 4;
  return t;
}

function radialTex(kind) {
  const S = 128, c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d'), img = g.createImageData(S, S);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const r = Math.hypot(x + 0.5 - S / 2, y + 0.5 - S / 2) / (S / 2);
    let v;
    if (kind === 'ring') {
      v = r < 1 ? Math.exp(-Math.pow((r - 0.84) / 0.06, 2)) + (r < 0.84 ? 0.1 * smooth(r / 0.84) : 0) : 0;
      v *= clamp((1 - r) * 12);
    } else v = Math.pow(clamp(1 - r), 1.7);
    const k = (y * S + x) * 4, q = Math.min(255, v * 255);
    img.data[k] = img.data[k + 1] = img.data[k + 2] = q; img.data[k + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace;
  return t;
}

// ------------------------------------------------------------------ textures
function boardSegments() {
  const s = [];
  for (let r = 0; r <= 9; r++) s.push([-4, 4.5 - r, 4, 4.5 - r, 0.035]);
  for (let f = 0; f <= 8; f++) {
    const x = f - 4;
    if (f === 0 || f === 8) s.push([x, -4.5, x, 4.5, 0.035]);
    else { s.push([x, 0.5, x, 4.5, 0.035]); s.push([x, -4.5, x, -0.5, 0.035]); }
  }
  s.push([-1, 4.5, 1, 2.5, 0.035], [1, 4.5, -1, 2.5, 0.035], [-1, -4.5, 1, -2.5, 0.035], [1, -4.5, -1, -2.5, 0.035]);
  s.push([-4.3, -4.8, 4.3, -4.8, 0.07], [-4.3, 4.8, 4.3, 4.8, 0.07], [-4.3, -4.8, -4.3, 4.8, 0.07], [4.3, -4.8, 4.3, 4.8, 0.07]);
  return s;
}

function checkerTexture(def) {
  const S = 1024, W = 9.2, D = 10, C = def.checker;
  const tex = noiseCanvas(S, hashStr('hanso-ban'), (u, v, fbm) => {
    const x = u / 8 * W - W / 2, z = v / 8 * D - D / 2;
    let c = C.rim;
    if (Math.abs(x) < 4 && Math.abs(z) < 4.5 && Math.abs(z) > 0.5) {
      const i = Math.floor(x + 4), j = Math.floor(z + 4.5), palace = Math.abs(x) < 1 && Math.abs(z) > 2.5;
      const light = (i + j) % 2 === 0;
      c = palace ? (light ? C.palaceLight : C.palaceDark) : (light ? C.light : C.dark);
    }
    const k = 0.93 + 0.14 * fbm(u * 2.2, v * 2.2);
    return [c[0] * k, c[1] * k, c[2] * k];
  });
  tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping; tex.anisotropy = 8; tex.needsUpdate = true;
  return tex;
}

function fieldTexture(def, segs) {
  if (def.checker) return checkerTexture(def);
  const S = 512, W = 9.2, D = 10, E = def.earth;
  const tex = noiseCanvas(S, hashStr('hanso-field'), (u, v, fbm) => {
    const x = u / 8 * W - W / 2, z = v / 8 * D - D / 2;
    const n = fbm(u * 1.6, v * 1.6);
    const m = smooth((fbm(u * 0.7 + 13.1, v * 0.7 + 5.3, 3) - 0.35) * 3.0);
    let c = mix3(E.a, E.b, m);
    const worn = Math.exp(-Math.pow(x - 0.3 * Math.sin(z * 0.8), 2) / 0.5) * 0.55
      + Math.exp(-Math.pow(Math.abs(z) - 2.0 - 0.3 * Math.sin(x * 0.9), 2) / 0.35) * 0.3;
    c = mix3(c, E.path, clamp(worn * (0.6 + 0.6 * n)));
    let k = 0.84 + n * 0.32;
    const az = Math.abs(z);
    if (Math.abs(x) < 1.2 && az > 2.3 && az < 4.7) {           // flagstone paving inside both palaces
      const tx = (x + 1.2) / 0.48, tz = (az - 2.3) / 0.48;
      const row = Math.floor(tz), fx = tx + (row % 2) * 0.5;
      const sx = Math.abs(fx - Math.round(fx)), sz = Math.abs(tz - Math.round(tz));
      c = mix3(c, E.pave, 0.6);
      if (Math.min(sx, sz) < 0.05) k *= 0.84;
    }
    return [c[0] * k, c[1] * k, c[2] * k];
  });
  const g = tex.image.getContext('2d');
  const rnd = mulberry32(hashStr('hanso-pebbles'));
  for (let i = 0; i < 2400; i++) {
    const x = rnd() * S, y = rnd() * S, rad = 0.5 + rnd() * 1.7, tone = 90 + rnd() * 100;
    g.fillStyle = `rgba(${tone | 0},${(tone * 0.92) | 0},${(tone * 0.8) | 0},${(0.3 + rnd() * 0.45) * (def.pebble ?? 1)})`;
    g.beginPath(); g.ellipse(x, y, rad, rad * (0.6 + rnd() * 0.4), rnd() * 3, 0, TAU); g.fill();
    if (rnd() < 0.3) { g.fillStyle = `rgba(255,240,215,${0.35 * (def.pebble ?? 1)})`; g.fillRect(x - rad * 0.4, y - rad * 0.5, 1, 1); }
  }
  // dark halo under every board line so the grid stays readable from low cameras
  const px = (x) => (x + W / 2) / W * S, pz = (z) => (z + D / 2) / D * S;
  g.lineCap = 'round';
  g.strokeStyle = `rgba(40,25,14,${def.haloAlpha})`;
  for (const s of segs) { g.lineWidth = s[4] * (def.lineScale || 1) * 2.8 * S / W; g.beginPath(); g.moveTo(px(s[0]), pz(s[1])); g.lineTo(px(s[2]), pz(s[3])); g.stroke(); }
  tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.anisotropy = 8;
  tex.needsUpdate = true;
  return tex;
}

function tabletAtlas(def) {
  const W = 1024, H = 512, T = def.tablets;
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d'), rnd = mulberry32(hashStr('tablets'));
  for (let half = 0; half < 2; half++) {
    const y0 = half * 256, chars = half ? T.bottom : T.top, ink = half ? T.bottomInk : T.topInk;
    g.fillStyle = `rgb(${T.stone.join(',')})`; g.fillRect(0, y0, W, 256);
    for (let i = 0; i < 2600; i++) {
      g.fillStyle = rnd() < 0.5 ? `rgba(0,0,0,${rnd() * 0.12})` : `rgba(255,255,255,${rnd() * 0.08})`;
      g.fillRect(rnd() * W, y0 + rnd() * 256, 1 + rnd() * 4, 1 + rnd() * 3);
    }
    g.strokeStyle = 'rgba(40,34,28,0.7)'; g.lineWidth = 8; g.strokeRect(22, y0 + 22, W - 44, 212);
    g.strokeStyle = 'rgba(255,250,235,0.35)'; g.lineWidth = 3; g.strokeRect(30, y0 + 30, W - 60, 196);
    g.font = `900 190px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let k = 0; k < 2; k++) {
      const cx = W * (0.3 + 0.4 * k), cy = y0 + 134;
      g.fillStyle = 'rgba(255,248,230,0.45)'; g.fillText(chars[k], cx + 4, cy + 4);
      g.fillStyle = 'rgba(20,16,12,0.65)'; g.fillText(chars[k], cx - 3, cy - 3);
      g.fillStyle = ink; g.fillText(chars[k], cx, cy);
    }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
function faceGeo(w, h, half) {
  const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setY(i, half === 'top' ? 0.5 + 0.5 * uv.getY(i) : 0.5 * uv.getY(i));
  return g;
}

function bannerTexture(P) {
  const W = 256, H = 448, BW = W - 26, BH = H - 30;
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d');
  g.clearRect(0, 0, W, H);
  g.fillStyle = P.bannerBorder;                       // flame-tooth fringe on the free edge and the hem
  for (let y = 0; y < BH; y += 28) { g.beginPath(); g.moveTo(BW - 2, y); g.lineTo(W, y + 14); g.lineTo(BW - 2, y + 28); g.fill(); }
  for (let x = 0; x < BW; x += 28) { g.beginPath(); g.moveTo(x, BH - 2); g.lineTo(x + 14, H); g.lineTo(x + 28, BH - 2); g.fill(); }
  g.fillStyle = P.bannerBg; g.fillRect(0, 0, BW, BH);
  const rnd = mulberry32(hashStr(P.glyph + 'cloth'));
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(0,0,0,${rnd() * 0.08})`; g.fillRect(0, rnd() * BH, BW, 1); }
  g.strokeStyle = P.bannerBorder; g.lineWidth = 10; g.strokeRect(14, 14, BW - 28, BH - 28);
  g.lineWidth = 3; g.strokeRect(26, 26, BW - 52, BH - 52);
  g.fillStyle = P.bannerFg; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `900 168px ${FONT}`;
  g.fillText(P.glyph, BW / 2, BH / 2 + 6);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

function skyTexture(def, sunDir) {
  const W = 1024, H = 512, S = def.sky;
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, H);
  gr.addColorStop(0, S.zenith); gr.addColorStop(0.28, S.upper); gr.addColorStop(0.43, S.low);
  gr.addColorStop(0.5, S.horizon); gr.addColorStop(0.56, S.haze); gr.addColorStop(1, S.ground);
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const u = fract(Math.atan2(sunDir.z, -sunDir.x) / TAU);
  const row = Math.acos(clamp(sunDir.y, -1, 1)) / Math.PI * H;
  const rnd = mulberry32(hashStr('sky-clouds'));
  for (let i = 0; i < 50; i++) {
    const x = rnd() * W, y = H * (0.18 + rnd() * 0.28), w = 50 + rnd() * 200, h = 3 + rnd() * 9;
    g.fillStyle = `rgba(255,${(200 + rnd() * 40) | 0},${(160 + rnd() * 50) | 0},${0.05 + rnd() * 0.12})`;
    for (const ox of [-W, 0, W]) { g.beginPath(); g.ellipse(x + ox, y, w, h, 0, 0, TAU); g.fill(); }
  }
  for (const ox of [-W, 0, W]) {
    const cx = u * W + ox;
    g.save(); g.translate(cx, H * 0.5); g.scale(1, 0.3);
    let r = g.createRadialGradient(0, 0, 0, 0, 0, W * 0.35);
    r.addColorStop(0, 'rgba(255,196,128,0.55)'); r.addColorStop(1, 'rgba(255,170,100,0)');
    g.fillStyle = r; g.fillRect(-W * 0.35, -W * 0.35, W * 0.7, W * 0.7); g.restore();
    r = g.createRadialGradient(cx, row, 0, cx, row, 90);
    r.addColorStop(0, 'rgba(255,250,230,1)'); r.addColorStop(0.07, 'rgba(255,238,195,0.95)');
    r.addColorStop(0.25, 'rgba(255,210,150,0.45)'); r.addColorStop(1, 'rgba(255,190,120,0)');
    g.fillStyle = r; g.fillRect(cx - 90, row - 90, 180, 180);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ------------------------------------------------------------------ props
function drum(B, x, z, yaw, def, lacquer) {
  const D = B.sub(x, G, z, 0, yaw, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) D.box('matte', def.wood, sx * 0.3, 0.42, sz * 0.24, 0.06, 0.84, 0.06, sz * 0.12, 0, -sx * 0.1);
  D.box('matte', def.wood, 0, 0.3, 0, 0.66, 0.05, 0.05).box('matte', def.wood, 0, 0.3, 0, 0.05, 0.05, 0.56);
  const T = D.sub(0, 0.98, 0, Math.PI / 2 - 0.45, 0, 0);
  T.cyl('matte', lacquer, 0, 0, 0, 0.42, 0.46, 16);
  T.cyl('matte', def.hide, 0, 0.235, 0, 0.4, 0.02, 16).cyl('matte', def.hide, 0, -0.235, 0, 0.4, 0.02, 16);
  T.cyl('metal', 0xc99a3a, 0, 0.19, 0, 0.432, 0.035, 16).cyl('metal', 0xc99a3a, 0, -0.19, 0, 0.432, 0.035, 16);
  D.box('matte', def.woodDark, 0.32, 1.32, 0.1, 0.03, 0.42, 0.03, 0.3, 0, 0.5);
}
function gong(B, x, z, yaw, def) {
  const D = B.sub(x, G, z, 0, yaw, 0);
  for (const sx of [-1, 1]) { D.box('matte', def.woodDark, sx * 0.55, 0.78, 0, 0.08, 1.56, 0.08); D.box('matte', def.woodDark, sx * 0.55, 0.04, 0, 0.12, 0.08, 0.5); }
  D.box('matte', def.woodDark, 0, 1.5, 0, 1.36, 0.09, 0.09);
  for (const sx of [-1, 1]) D.box('matte', def.woodDark, sx * 0.72, 1.56, 0, 0.16, 0.06, 0.09, 0, 0, sx * 0.4);
  D.cyl('metal', def.bronze, 0, 0.92, 0, 0.42, 0.04, 20, Math.PI / 2);
  D.cyl('metal', 0xc99a3a, 0, 0.92, 0.03, 0.1, 0.04, 12, Math.PI / 2);
  for (const sx of [-1, 1]) D.box('matte', 0x2a1a10, sx * 0.18, 1.39, 0, 0.012, 0.2, 0.012);
}
function weaponRack(B, x, z, yaw, def, shieldCol) {
  const R = B.sub(x, G, z, 0, yaw, 0);
  for (const sx of [-1, 1]) R.box('matte', def.wood, sx * 0.62, 0.6, 0, 0.07, 1.2, 0.07);
  R.box('matte', def.wood, 0, 0.32, 0, 1.36, 0.05, 0.06).box('matte', def.wood, 0, 1.08, 0, 1.36, 0.05, 0.06);
  for (let k = 0; k < 5; k++) {
    const lx = -0.46 + k * 0.23;
    R.box('matte', def.woodDark, lx, 0.86, -0.06, 0.025, 1.72, 0.025, -0.08);
    R.cone('metal', def.steel, lx, 1.78, -0.13, 0.035, 0.16, 6, -0.08);
    if (k % 2) R.box('metal', def.steel, lx + 0.05, 1.62, -0.12, 0.09, 0.03, 0.01, -0.08);
  }
  R.box('matte', shieldCol, -0.3, 0.32, 0.16, 0.42, 0.56, 0.04, -0.25);
  R.box('matte', shieldCol, 0.3, 0.32, 0.16, 0.42, 0.56, 0.04, -0.25);
  R.cyl('metal', 0xc99a3a, -0.3, 0.33, 0.2, 0.07, 0.02, 10, Math.PI / 2 - 0.25);
  R.cyl('metal', 0xc99a3a, 0.3, 0.33, 0.2, 0.07, 0.02, 10, Math.PI / 2 - 0.25);
}
function brazier(B, x, z, def, flames) {
  const R = B.sub(x, G, z);
  for (let k = 0; k < 3; k++) {
    const a = k / 3 * TAU;
    R.box('metal', def.bronze, Math.sin(a) * 0.17, 0.5, Math.cos(a) * 0.17, 0.05, 1.04, 0.05, Math.cos(a) * 0.18, 0, -Math.sin(a) * 0.18);
  }
  R.cyl('metal', def.bronze, 0, 1.02, 0, 0.32, 0.22, 12, 0, 0, 0, 1.6 / 1.0).cyl('matte', 0x2a1408, 0, 1.12, 0, 0.3, 0.04, 12);
  flames.push([x, G + 1.12, z, x * 13.1 + z * 7.7]);
}
function tent(B, x, z, yaw, P, doorSign, L = 2.2, W = 1.6, H = 1.25) {
  const T = B.sub(x, G, z, 0, yaw, 0);
  T.box('matte', P.tent, 0, 0.18, 0, L, 0.36, W);
  T.box('matte', P.trim, 0, 0.37, 0, L + 0.05, 0.07, W + 0.05);
  T.geo('matte', P.tent, prismGeo(L + 0.14, W + 0.2, H), M(0, 0.4, 0));
  T.box('metal', P.trim, 0, 0.4 + H + 0.02, 0, L + 0.22, 0.05, 0.05);
  T.box('matte', P.tentDark, doorSign * (L / 2 + 0.01), 0.3, 0, 0.02, 0.58, 0.52);
  T.cone('metal', P.trim, doorSign * (L / 2 + 0.11), 0.4 + H + 0.1, 0, 0.04, 0.16, 6);
}

// ------------------------------------------------------------------ main
export function buildBattlefield(scene, renderer, name = 'hanso', opts = {}) {
  const def = BATTLEFIELDS[name];
  if (!def) throw new Error(`unknown battlefield '${name}'; use one of ${Object.keys(BATTLEFIELDS).join(', ')}`);
  const group = new THREE.Group(); group.name = 'battlefield:' + name;
  const rnd = mulberry32(hashStr('battlefield:' + name));
  const B = new Batch();
  const W0 = builder(B);
  const red = def.red, black = def.black;

  // ---------------- renderer / atmosphere
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = opts.exposure ?? def.exposure;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  scene.fog = new THREE.FogExp2(def.fog.color, opts.fogDensity ?? def.fog.density);
  scene.background = new THREE.Color(def.fog.color);

  const sunDir = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - def.sun.elev), THREE.MathUtils.degToRad(def.sun.azim));
  const skyTex = skyTexture(def, sunDir);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(260, 48, 24),
    new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false, depthWrite: false }));
  sky.renderOrder = -10; sky.name = 'sky';
  group.add(sky);

  // ---------------- environment map (procedural, PMREM)
  {
    const pmrem = new THREE.PMREMGenerator(renderer);
    const env = new THREE.Scene();
    env.add(new THREE.Mesh(new THREE.SphereGeometry(80, 32, 16), new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide })));
    const sunBall = new THREE.Mesh(new THREE.SphereGeometry(4, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffe2b0).multiplyScalar(18) }));
    sunBall.position.copy(sunDir).multiplyScalar(60); env.add(sunBall);
    const floor = new THREE.Mesh(new THREE.CircleGeometry(78, 24), new THREE.MeshBasicMaterial({ color: 0x5a4430, side: THREE.DoubleSide }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = -3; env.add(floor);
    const rt = pmrem.fromScene(env, 0.04);
    scene.environment = rt.texture;
    scene.environmentIntensity = opts.envIntensity ?? def.envIntensity;
    pmrem.dispose();
  }

  // ---------------- lights
  const hemi = new THREE.HemisphereLight(def.hemi.sky, def.hemi.ground, def.hemi.intensity);
  const sun = new THREE.DirectionalLight(def.sun.color, def.sun.intensity);
  sun.position.copy(sunDir).multiplyScalar(40);
  sun.target.position.set(0, 0, 0);
  sun.castShadow = true;
  const sm = opts.shadowMapSize ?? 2048;
  sun.shadow.mapSize.set(sm, sm);
  sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.03; sun.shadow.radius = 1.5;
  {
    // fit the orthographic shadow frustum tightly around the 9x10 field and the pieces standing on it
    const cam = sun.shadow.camera;
    cam.position.copy(sun.position); cam.lookAt(sun.target.position); cam.updateMatrixWorld(true);
    const v = new THREE.Vector3();
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const x of [-5.0, 5.0]) for (const y of [-0.25, 2.6]) for (const z of [-5.4, 5.4]) {
      v.set(x, y, z).applyMatrix4(cam.matrixWorldInverse);
      x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y); z0 = Math.min(z0, v.z); z1 = Math.max(z1, v.z);
    }
    Object.assign(cam, { left: x0 - 0.2, right: x1 + 0.2, bottom: y0 - 0.2, top: y1 + 0.2, near: Math.max(0.5, -z1 - 1), far: -z0 + 1 });
    cam.updateProjectionMatrix();
  }
  const fill = new THREE.DirectionalLight(def.fill.color, def.fill.intensity);
  fill.position.set(...def.fill.pos);
  const rim = new THREE.DirectionalLight(def.rim.color, def.rim.intensity);
  rim.position.set(...def.rim.pos);
  group.add(hemi, sun, sun.target, fill, rim);

  // ---------------- outer ground
  {
    const O = def.outer;
    const gt = tileTexture(256, hashStr('outer-ground'), 8, (u, v, fbm) => {
      const n = fbm(u, v, 5), m = smooth((fbm(u * 0.5 + 3, v * 0.5 + 9, 3) - 0.4) * 3);
      const c = mix3(O.dirt, O.grass, m), k = 0.78 + n * 0.4;
      return [c[0] * k, c[1] * k, c[2] * k];
    });
    gt.repeat.set(85, 42);
    const mat = new THREE.MeshStandardMaterial({ map: gt, roughness: 1 });
    const g1 = new THREE.PlaneGeometry(340, 169.5).rotateX(-Math.PI / 2).translate(0, G, 0.5 + 169.5 / 2);
    const g2 = new THREE.PlaneGeometry(340, 169.5).rotateX(-Math.PI / 2).translate(0, G, -0.5 - 169.5 / 2);
    B.add('ground', g1, 0xffffff); B.add('ground', g2, 0xffffff);
    const ground = new THREE.Mesh(B.geometry('ground'), mat);
    ground.receiveShadow = true; ground.name = 'ground';
    group.add(ground);
  }

  // ---------------- playing field (two halves, rammed earth with inlaid stone grid)
  const segs = boardSegments();
  {
    const tex = fieldTexture(def, segs);
    for (const zc of [2.75, -2.75]) {
      const g = new THREE.PlaneGeometry(9.2, 4.5).rotateX(-Math.PI / 2).translate(0, 0, zc);
      const p = g.attributes.position, uv = g.attributes.uv;
      for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + 4.6) / 9.2, 1 - (p.getZ(i) + 5) / 10);
      B.add('field', g, 0xffffff);
    }
    const field = new THREE.Mesh(B.geometry('field'), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95 }));
    field.receiveShadow = true; field.name = 'field';
    group.add(field);

    // grid lines: thin raised dark stone; edge files and the border cross the river as stone ribs
    const line = (x1, z1, x2, z2, w0, y0, y1) => {
      const w = w0 * (def.lineScale || 1);
      const dx = x2 - x1, dz = z2 - z1, L = Math.hypot(dx, dz);
      W0.box('line', 0xffffff, (x1 + x2) / 2, (y0 + y1) / 2, (z1 + z2) / 2, L + w, y1 - y0, w, 0, Math.atan2(-dz, dx), 0);
    };
    for (const [x1, z1, x2, z2, w] of segs) {
      if (x1 === x2 && Math.min(z1, z2) < -0.5 && Math.max(z1, z2) > 0.5) {
        line(x1, Math.min(z1, z2), x1, -0.5, w, 0, 0.014);
        line(x1, 0.5, x1, Math.max(z1, z2), w, 0, 0.014);
        line(x1, -0.5, x1, 0.5, w, -0.21, 0.014);
      } else line(x1, z1, x2, z2, w, 0, 0.014);
    }
    // cannon / soldier start markers (corner brackets around the point)
    for (const sq of ['b2', 'h2', 'b7', 'h7', 'a3', 'c3', 'e3', 'g3', 'i3', 'a6', 'c6', 'e6', 'g6', 'i6']) {
      const [x, z] = sqToXZ(sq);
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
        if ((x <= -4 && sx < 0) || (x >= 4 && sx > 0)) continue;
        const cx = x + sx * 0.09, cz = z + sz * 0.09;
        line(cx, cz, cx + sx * 0.15, cz, 0.026, 0, 0.014);
        line(cx, cz, cx, cz + sz * 0.15, 0.026, 0, 0.014);
      }
    }
    const lines = new THREE.Mesh(B.geometry('line'), new THREE.MeshStandardMaterial({ color: def.lineColor, roughness: 0.55 }));
    lines.receiveShadow = true; lines.name = 'grid';
    group.add(lines);

    for (let f = 0; f < 9; f++) for (let r = 0; r < 10; r++) {
      W0.cyl('stud', 0xffffff, (f - 4) * SP, 0.008, (4.5 - r) * SP, 0.055, 0.017, 10, 0, 0, 0, 0.8);
    }
    const studs = new THREE.Mesh(B.geometry('stud'), new THREE.MeshStandardMaterial({ color: def.studColor, roughness: 0.4, metalness: 0.75 }));
    studs.receiveShadow = true; studs.name = 'studs';
    group.add(studs);

    // perimeter curb (just outside the field edge, broken by the river)
    for (const sx of [-1, 1]) {
      W0.box('matte', def.stoneDark, sx * 4.66, -0.02, 2.75, 0.12, 0.08, 4.5);
      W0.box('matte', def.stoneDark, sx * 4.66, -0.02, -2.75, 0.12, 0.08, 4.5);
      W0.box('matte', def.stoneDark, 0, -0.02, sx * 5.06, 9.44, 0.08, 0.12);
    }
  }

  // ---------------- river
  let waterMat;
  {
    const nTex = tileTexture(256, hashStr('water-normal'), 8, (u, v, fbm) => {
      const e = 0.05, h0 = fbm(u, v, 4), hx = fbm(u + e, v, 4), hy = fbm(u, v + e, 4);
      const nx = (h0 - hx) * 10, ny = (h0 - hy) * 10, l = Math.hypot(nx, ny, 1);
      return [(nx / l * 0.5 + 0.5) * 255, (ny / l * 0.5 + 0.5) * 255, (1 / l * 0.5 + 0.5) * 255];
    }, THREE.NoColorSpace);
    nTex.repeat.set(180 / 2.2, 1.0);
    waterMat = new THREE.MeshStandardMaterial({
      color: def.water.color, roughness: 0.12, metalness: 0, normalMap: nTex, normalScale: new THREE.Vector2(0.55, 0.55),
      transparent: true, opacity: def.water.opacity, depthWrite: false,
    });
    const water = new THREE.Mesh(new THREE.PlaneGeometry(180, 0.74).rotateX(-Math.PI / 2).translate(0, -0.085, 0), waterMat);
    water.receiveShadow = true; water.renderOrder = 1; water.name = 'river';
    group.add(water);

    W0.box('matte', def.water.bed, 0, -0.215, 0, 180, 0.02, 0.86);
    for (const sz of [-1, 1]) W0.box('matte', def.stone, 0, -0.108, sz * 0.43, 180, 0.224, 0.14);
    for (const [x, z] of [[-0.25, -0.13], [0.25, 0.13], [-3.55, 0.05], [3.55, -0.05], [-7.6, 0.0], [12, 0.1], [-14, -0.08]]) {
      W0.cyl('matte', def.stoneDark, x, -0.12, z, 0.12, 0.16, 7, 0, x * 1.7, 0, 0.85);
    }
    // carved tablets lying in the channel, tilted towards their player
    const tab = (x, z, ry, half) => {
      const T = W0.sub(x, -0.17, z, -Math.PI / 4, ry, 0);
      T.box('matte', def.stone, 0, 0, 0, 1.7, 0.46, 0.06);
      T.geo('text', 0xffffff, faceGeo(1.6, 0.4, half), M(0, 0, 0.032));
    };
    if (!def.checker && !def.flatText) {   // góc bàn cờ vẽ chữ nằm trên mặt nước (boardView.js) thay cho bia chìm
      tab(-2, -0.19, Math.PI, 'top');      // 楚 河 on the black half, read from -z
      tab(2, 0.19, 0, 'bottom');           // 漢 界 on the red half, read from +z
    }
    // boundary steles standing in the river beyond the field edges, both faces carved
    for (const sx of [-1, 1]) {
      const S = W0.sub(sx * 5.9, 0, 0);
      S.box('matte', def.stoneDark, 0, 0.05, 0, 1.8, 0.5, 1.0);
      S.box('matte', def.stone, 0, 0.8, 0, 1.5, 1.0, 0.24);
      S.hip('matte', def.stoneDark, 0, 1.3, 0, 1.8, 0.32, 0.5);
      S.geo('text', 0xffffff, faceGeo(1.3, 0.325, 'bottom'), M(0, 0.8, 0.121));
      S.geo('text', 0xffffff, faceGeo(1.3, 0.325, 'top'), M(0, 0.8, -0.121, 0, Math.PI, 0));
      // plank bridges where the side armies cross the stream
      const Br = W0.sub(sx * 7.6, 0, 0);
      Br.box('matte', def.wood, 0, 0.02, 0, 1.5, 0.08, 1.3);
      for (const bx of [-0.72, 0.72]) Br.box('matte', def.woodDark, bx, 0.2, 0, 0.06, 0.32, 1.3);
    }
    const text = new THREE.Mesh(B.geometry('text'), new THREE.MeshStandardMaterial({ map: tabletAtlas(def), roughness: 0.8 }));
    text.receiveShadow = true; text.name = 'tablets';
    group.add(text);
  }

  // ---------------- camps
  const bannerSpecs = { r: [], b: [] };
  const flames = [];
  const addBanner = (side, x, z, tx, tz, poleH, w, h) => {
    bannerSpecs[side].push({ x, z, yaw: Math.atan2(tx - x, tz - z), poleH, w, h, phase: rnd() * TAU });
  };
  const plaques = [];
  for (const s of [1, -1]) {
    const P = s > 0 ? red : black, side = s > 0 ? 'r' : 'b';
    const faceYaw = s > 0 ? Math.PI : 0;          // local +z towards the field
    // commander pavilion + signboard
    const Pv = W0.sub(0, G, s * 12.5, 0, faceYaw, 0);
    Pv.box('matte', P.tent, 0, 0.55, 0, 3, 1.1, 3).box('matte', P.trim, 0, 1.12, 0, 3.06, 0.1, 3.06);
    Pv.hip('matte', P.tent, 0, 1.15, 0, 3.9, 1.6, 3.9).cone('metal', P.trim, 0, 2.95, 0, 0.08, 0.4, 6);
    Pv.box('matte', P.tentDark, 0, 0.45, 1.51, 1.0, 0.9, 0.02);
    for (const sx of [-1, 1]) Pv.cyl('matte', def.lacquer, sx * 1.55, 0.58, 1.55, 0.06, 1.16, 8);
    for (const sx of [-1, 1]) Pv.box('matte', def.wood, sx * 0.45, 0.85, 1.95, 0.06, 1.7, 0.06);
    Pv.box('matte', def.woodDark, 0, 1.65, 1.95, 0.78, 0.78, 0.05);
    plaques.push({ P, m: new THREE.Matrix4().multiplyMatrices(Pv.P, M(0, 1.65, 1.98)) });
    addBanner(side, 2.3, s * 11.9, 0, 0, 3.8, 1.0, 1.8);
    addBanner(side, -2.3, s * 11.9, 0, 0, 3.8, 1.0, 1.8);
    // ridge tents
    for (const [x, z] of [[-4.2, 11.2], [4.2, 11.2], [-7.6, 12.0], [7.6, 12.0], [-2.7, 14.8], [2.7, 14.8], [-6.0, 15.2], [6.0, 15.2], [-9.0, 15.0], [9.0, 15.0]]) {
      tent(W0, x, s * z, Math.PI / 2, P, s);
    }
    // camp banner row and side banners
    for (const x of [-3.8, -1.6, 1.6, 3.8]) addBanner(side, x, s * 9.6, 0, 0, 2.6, 0.8, 1.45);
    for (const sx of [-1, 1]) for (const z of [3.2, 6.8]) addBanner(side, sx * 9.7, s * z, 0, s * z, 2.8, 0.8, 1.45);
    // instruments near the home rank (low, so they never block a camera behind the field)
    if (P.camp === 'drums') { for (const sx of [-1, 1]) { drum(W0, sx * 1.5, s * 7.3, faceYaw, def, P.drum); drum(W0, sx * 2.9, s * 7.6, faceYaw, def, P.drum); } }
    else { for (const sx of [-1, 1]) { gong(W0, sx * 1.6, s * 7.4, faceYaw, def); drum(W0, sx * 3.0, s * 7.7, faceYaw, def, P.drum); } }
    for (const sx of [-1, 1]) {
      weaponRack(W0, sx * 4.4, s * 7.9, faceYaw, def, P.shield);
      weaponRack(W0, sx * 9.7, s * 8.4, sx > 0 ? -Math.PI / 2 : Math.PI / 2, def, P.shield);
      brazier(W0, sx * 5.6, s * 6.6, def, flames);
      brazier(W0, sx * 2.6, s * 17.0, def, flames);
      // supply crates
      W0.box('matte', def.woodLight, sx * 8.4, G + 0.25, s * 13.6, 0.5, 0.5, 0.5, 0, 0.3);
      W0.box('matte', def.wood, sx * 8.9, G + 0.25, s * 13.9, 0.5, 0.5, 0.5, 0, -0.2);
      W0.box('matte', def.woodLight, sx * 8.6, G + 0.72, s * 13.75, 0.44, 0.44, 0.44, 0, 0.6);
    }
    // palisade gate
    const Gt = W0.sub(0, G, s * 17.5, 0, faceYaw, 0);
    for (const sx of [-1, 1]) Gt.box('matte', def.woodDark, sx * 1.75, 1.3, 0, 0.32, 2.6, 0.32);
    Gt.box('matte', def.woodDark, 0, 2.5, 0, 3.9, 0.28, 0.3).hip('matte', P.roof, 0, 2.62, 0, 4.4, 0.7, 1.0);
    // palisade rails
    W0.box('matte', def.woodDark, -6.2, G + 0.95, s * 17.42, 8.6, 0.08, 0.06).box('matte', def.woodDark, 6.2, G + 0.95, s * 17.42, 8.6, 0.08, 0.06);
    // distant fortified gate tower
    const T = W0.sub(0, G, s * 31, 0, faceYaw, 0);
    T.box('matte', def.stone, 0, 2.5, 0, 12, 5, 5);
    T.box('matte', 0x17110c, 0, 1.7, 2.52, 2.6, 3.4, 0.2).cyl('matte', 0x17110c, 0, 3.4, 2.52, 1.3, 0.2, 16, Math.PI / 2);
    for (const sx of [-1, 1]) {
      T.box('matte', def.stoneDark, sx * 17, 2, -0.5, 22, 4, 3.5);
      for (let k = 0; k < 18; k++) T.box('matte', def.stoneDark, sx * (6.6 + k * 1.2), 4.3, 1.0, 0.6, 0.6, 0.5);
    }
    for (let k = 0; k < 9; k++) T.box('matte', def.stone, -5.2 + k * 1.3, 5.3, 2.25, 0.6, 0.6, 0.5);
    T.box('matte', def.woodDark, 0, 5.15, 0, 10, 0.3, 4);
    for (let k = 0; k < 6; k++) for (const cz of [-1.6, 1.6]) T.cyl('matte', def.lacquer, -4 + k * 1.6, 6.4, cz, 0.14, 2.2, 8);
    T.box('matte', def.whitewash, 0, 6.3, 0, 9, 1.8, 2.8);
    T.hip('matte', P.roof, 0, 7.35, 0, 11.5, 1.7, 5.4);
    T.box('matte', def.whitewash, 0, 8.6, 0, 6, 1.2, 2.6).hip('matte', P.roof, 0, 9.1, 0, 7.8, 1.6, 4.0);
    T.box('matte', P.roof, 0, 10.65, 0, 3.2, 0.2, 0.2);
    for (const sx of [-1, 1]) T.cone('metal', 0xc99a3a, sx * 1.6, 10.9, 0, 0.12, 0.4, 6);
    addBanner(side, 5.6, s * 28.2, 0, 0, 3.4, 0.9, 1.6);
    addBanner(side, -5.6, s * 28.2, 0, 0, 3.4, 0.9, 1.6);
  }
  for (const sx of [-1, 1]) for (const z0 of [-9.5, 9.5]) {
    W0.box('matte', def.woodDark, sx * 10.42, G + 0.95, z0 < 0 ? -9.25 : 9.25, 0.06, 0.08, 16.5);
  }

  // ---------------- merged static props (2 draw calls)
  const matteMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.88, metalness: 0 });
  const metalMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.38, metalness: 0.9 });

  // banners (cloth animated through the position attribute)
  const banners = [];
  for (const side of ['r', 'b']) {
    const P = side === 'r' ? red : black, specs = bannerSpecs[side];
    const tmp = specs.map((s) => new THREE.PlaneGeometry(s.w, s.h, 8, 6).translate(s.w / 2, -s.h / 2, 0));
    let total = 0; for (const g of tmp) total += g.attributes.position.count;
    const pos = new Float32Array(total * 3), nor = new Float32Array(total * 3), uv = new Float32Array(total * 2);
    const rest = new Float32Array(total * 3), n0 = new Float32Array(total * 3), tg = new Float32Array(total * 3);
    const lx = new Float32Array(total), ly = new Float32Array(total), wv = new Float32Array(total), ph = new Float32Array(total);
    const idx = [];
    let vo = 0;
    specs.forEach((s, k) => {
      const g = tmp[k], p = g.attributes.position, u = g.attributes.uv;
      const cy = Math.cos(s.yaw), sy = Math.sin(s.yaw), oy = G + s.poleH - 0.1;
      for (let i = 0; i < p.count; i++) {
        const X = p.getX(i), Y = p.getY(i), o = (vo + i) * 3;
        rest[o] = s.x + cy * X; rest[o + 1] = oy + Y; rest[o + 2] = s.z - sy * X;
        n0[o] = sy; n0[o + 1] = 0; n0[o + 2] = cy;
        tg[o] = cy; tg[o + 1] = 0; tg[o + 2] = -sy;
        pos[o] = rest[o]; pos[o + 1] = rest[o + 1]; pos[o + 2] = rest[o + 2];
        nor[o] = sy; nor[o + 1] = 0; nor[o + 2] = cy;
        uv[(vo + i) * 2] = u.getX(i); uv[(vo + i) * 2 + 1] = u.getY(i);
        lx[vo + i] = X; ly[vo + i] = -Y; wv[vo + i] = s.w; ph[vo + i] = s.phase;
      }
      for (let i = 0; i < g.index.count; i++) idx.push(g.index.getX(i) + vo);
      vo += p.count;
      g.dispose();
      W0.cyl('matte', def.woodDark, s.x, G + s.poleH / 2, s.z, 0.04, s.poleH, 6);
      W0.box('matte', def.woodDark, s.x + cy * s.w / 2, oy + 0.03, s.z - sy * s.w / 2, s.w + 0.12, 0.045, 0.045, 0, s.yaw, 0);
      W0.cone('metal', side === 'r' ? 0xc99a3a : def.steel, s.x, G + s.poleH + 0.12, s.z, 0.05, 0.26, 6);
      W0.ico('matte', side === 'r' ? def.lacquer : 0x15151c, s.x + cy * (s.w + 0.06), oy - 0.06, s.z - sy * (s.w + 0.06), 0.05);
    });
    const geo = new THREE.BufferGeometry();
    const pa = new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage);
    const na = new THREE.BufferAttribute(nor, 3).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('position', pa); geo.setAttribute('normal', na); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    geo.setIndex(idx);
    geo.computeBoundingSphere(); geo.boundingSphere.radius += 0.5;
    const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: bannerTexture(P), side: THREE.DoubleSide, alphaTest: 0.5, roughness: 0.85 }));
    mesh.name = 'banners:' + side;
    group.add(mesh);
    banners.push({ pos, nor, rest, n0, tg, lx, ly, wv, ph, n: total, pa, na });
  }

  // commander plaques (xiangqi general glyphs)
  for (const { P, m } of plaques) {
    const tex = glyphTexture(P.general, { size: 256, fg: P.plaqueFg, bg: P.plaqueBg, border: P.plaqueBorder });
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 0.66), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6 }));
    pl.applyMatrix4(m); pl.name = 'plaque:' + P.general;
    group.add(pl);
  }

  const matte = new THREE.Mesh(B.geometry('matte'), matteMat);
  matte.receiveShadow = true; matte.name = 'props:matte';
  const metal = new THREE.Mesh(B.geometry('metal'), metalMat);
  metal.receiveShadow = true; metal.name = 'props:metal';
  group.add(matte, metal);

  // ---------------- palisade (instanced logs)
  {
    const lb = builder(B);
    lb.cyl('log', def.wood, 0, 0.5, 0, 0.11, 1, 6, 0, 0, 0, 0.95);
    lb.cone('log', def.woodLight, 0, 1.13, 0, 0.105, 0.26, 6);
    const pts = [];
    for (const s of [1, -1]) for (let x = -10.5; x <= 10.51; x += 0.3) if (Math.abs(x) > 1.95) pts.push([x, s * 17.5]);
    for (const sx of [-1, 1]) for (let z = -17.2; z <= 17.21; z += 0.3) if (Math.abs(z) > 1.0) pts.push([sx * 10.5, z]);
    const inst = new THREE.InstancedMesh(B.geometry('log'), new THREE.MeshLambertMaterial({ vertexColors: true }), pts.length);
    const d = new THREE.Object3D(), c = new THREE.Color();
    pts.forEach(([x, z], i) => {
      d.position.set(x + (rnd() - 0.5) * 0.05, G, z + (rnd() - 0.5) * 0.05);
      d.rotation.set((rnd() - 0.5) * 0.08, rnd() * TAU, (rnd() - 0.5) * 0.08);
      d.scale.set(1, 1.3 + rnd() * 0.35, 1);
      d.updateMatrix(); inst.setMatrixAt(i, d.matrix);
      inst.setColorAt(i, c.setScalar(0.8 + rnd() * 0.3));
    });
    inst.computeBoundingSphere(); inst.name = 'palisade';
    group.add(inst);
  }

  // ---------------- side armies (instanced silhouettes + swaying spears)
  const spear = { n: 0 };
  {
    const bodyGeo = (P) => {
      const b = builder(B);
      b.box('sold', 0x2e2620, 0, 0.13, 0, 0.17, 0.26, 0.1);
      b.cyl('sold', P.tunic, 0, 0.4, 0, 0.13, 0.3, 6, 0, 0, 0, 0.82);
      b.cyl('sold', P.armor, 0, 0.45, 0, 0.14, 0.18, 6, 0, 0, 0, 0.85);
      b.box('sold', P.armor, 0, 0.55, 0, 0.32, 0.06, 0.12);
      b.ico('sold', def.skin, 0, 0.64, 0, 0.075);
      b.cone('sold', P.helm, 0, 0.72, 0, 0.09, 0.12, 6);
      b.box('sold', P.shield, 0.1, 0.4, 0.13, 0.2, 0.26, 0.03);
      return B.geometry('sold');
    };
    const sb = builder(B);
    sb.box('spear', 0x4a3420, 0, 0.65, 0, 0.022, 1.3, 0.022);
    sb.box('spear', 0x9a1a14, 0, 1.27, 0, 0.04, 0.05, 0.04);
    sb.cone('spear', def.steel, 0, 1.36, 0, 0.03, 0.13, 5);
    const spearGeo = B.geometry('spear');
    const list = { r: [], b: [] };
    for (const sx of [-1, 1]) for (let row = 0; row < 5; row++) for (let k = 0; k <= 38; k++) {
      const z = -9.5 + k * 0.5;
      if (Math.abs(z) < 0.99) continue;
      list[z > 0 ? 'r' : 'b'].push([sx * (6.4 + row * 0.62) + (rnd() - 0.5) * 0.16, z + (rnd() - 0.5) * 0.12, (sx > 0 ? -Math.PI / 2 : Math.PI / 2) + (rnd() - 0.5) * 0.24, 1.08 + rnd() * 0.14]);
    }
    const total = list.r.length + list.b.length;
    spear.n = total;
    spear.px = new Float32Array(total); spear.py = new Float32Array(total); spear.pz = new Float32Array(total);
    spear.yaw = new Float32Array(total); spear.sc = new Float32Array(total); spear.ph = new Float32Array(total);
    const d = new THREE.Object3D(), c = new THREE.Color(), lam = new THREE.MeshLambertMaterial({ vertexColors: true });
    let si = 0;
    for (const side of ['r', 'b']) {
      const L = list[side];
      const inst = new THREE.InstancedMesh(bodyGeo(side === 'r' ? red : black), lam, L.length);
      L.forEach(([x, z, yaw, sc], i) => {
        d.position.set(x, G, z); d.rotation.set(0, yaw, 0); d.scale.setScalar(sc); d.updateMatrix();
        inst.setMatrixAt(i, d.matrix); inst.setColorAt(i, c.setScalar(0.82 + rnd() * 0.24));
        const lxo = -0.15 * sc, lzo = 0.06 * sc;
        spear.px[si] = x + Math.cos(yaw) * lxo + Math.sin(yaw) * lzo;
        spear.pz[si] = z - Math.sin(yaw) * lxo + Math.cos(yaw) * lzo;
        spear.py[si] = G + 0.08 * sc; spear.yaw[si] = yaw; spear.sc[si] = sc;
        spear.ph[si] = z * 0.55 + rnd() * 0.8;
        si++;
      });
      inst.computeBoundingSphere(); inst.name = 'army:' + side;
      group.add(inst);
    }
    spear.mesh = new THREE.InstancedMesh(spearGeo, lam, total);
    spear.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    spear.mesh.frustumCulled = false; spear.mesh.name = 'army:spears';
    group.add(spear.mesh);
  }

  // ---------------- trees between camps and hills
  {
    const tb = builder(B), T = def.trees;
    tb.cyl('tree', T.trunk, 0, 0.4, 0, 0.12, 0.8, 5);
    tb.cone('tree', T.leaf, 0, 1.3, 0, 0.75, 1.4, 7);
    tb.cone('tree', T.leaf2, 0, 2.1, 0, 0.5, 1.1, 7);
    const inst = new THREE.InstancedMesh(B.geometry('tree'), new THREE.MeshLambertMaterial({ vertexColors: true }), T.count);
    const d = new THREE.Object3D(), c = new THREE.Color();
    let n = 0, guard = 0;
    while (n < T.count && guard++ < 5000) {
      const a = rnd() * TAU, r = 20 + rnd() * 24, x = Math.sin(a) * r, z = Math.cos(a) * r;
      if (Math.abs(x) < 12.5 && Math.abs(z) < 19) continue;
      if (Math.abs(z) < 1.6) continue;
      if (Math.abs(x) < 29 && Math.abs(z) > 26 && Math.abs(z) < 35) continue;
      d.position.set(x, G, z); d.rotation.set(0, rnd() * TAU, 0); d.scale.setScalar(1.4 + rnd() * 1.2); d.updateMatrix();
      inst.setMatrixAt(n, d.matrix); inst.setColorAt(n, c.setScalar(0.75 + rnd() * 0.35)); n++;
    }
    inst.count = n; inst.computeBoundingSphere(); inst.name = 'trees';
    group.add(inst);
  }

  // ---------------- layered mountains (atmospheric perspective by vertex colour + fog)
  {
    const pos = [], col = [];
    const haze = new THREE.Color(def.fog.color), cb = new THREE.Color(), cp = new THREE.Color(), cc = new THREE.Color();
    for (const L of def.mountains) {
      const N = L.n, ph = [rnd() * TAU, rnd() * TAU, rnd() * TAU, rnd() * TAU];
      const H = [], Mf = [];
      for (let i = 0; i <= N; i++) {
        const a = (i % N) / N * TAU;
        let s = 0.5 + 0.28 * Math.sin(a * L.f + ph[0]) + 0.16 * Math.sin(a * L.f * 2.3 + ph[1]) + 0.1 * Math.sin(a * L.f * 5.1 + ph[2]) + 0.12 * Math.abs(Math.sin(a * L.f * 9.7 + ph[3])) - 0.06;
        H.push(L.hMin + (L.hMax - L.hMin) * clamp(s));
        Mf.push(0.45 + rnd() * 0.2);
      }
      H[N] = H[0]; Mf[N] = Mf[0];
      cb.set(L.base).lerp(haze, L.haze); cp.set(L.peak).lerp(haze, L.haze * 0.9);
      const vert = (a, y, t) => {
        const r = L.R + Math.max(0, y) * L.lean;
        pos.push(Math.cos(a) * r, y, Math.sin(a) * r);
        cc.copy(cb).lerp(cp, t); col.push(cc.r, cc.g, cc.b);
      };
      for (let i = 0; i < N; i++) {
        const a0 = i / N * TAU, a1 = (i + 1) / N * TAU, h0 = H[i], h1 = H[i + 1], m0 = h0 * Mf[i], m1 = h1 * Mf[i + 1];
        vert(a0, -1.5, 0); vert(a1, -1.5, 0); vert(a1, m1, 0.5);
        vert(a0, -1.5, 0); vert(a1, m1, 0.5); vert(a0, m0, 0.5);
        vert(a0, m0, 0.5); vert(a1, m1, 0.5); vert(a1, h1, 1);
        vert(a0, m0, 0.5); vert(a1, h1, 1); vert(a0, h0, 1);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.computeVertexNormals();
    const mtn = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide }));
    mtn.name = 'mountains';
    group.add(mtn);
  }

  // ---------------- brazier flames (instanced additive cones) and smoke (points with per-vertex alpha)
  const NF = flames.length;
  const flameG = new THREE.ConeGeometry(0.2, 0.62, 8, 1, true).translate(0, 0.31, 0);
  const coreG = new THREE.ConeGeometry(0.11, 0.4, 8, 1, true).translate(0, 0.2, 0);
  const addMat = (hex, op) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(1.6), transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });
  const flameMesh = new THREE.InstancedMesh(flameG, addMat(0xff8a2a, 0.8), Math.max(1, NF));
  const coreMesh = new THREE.InstancedMesh(coreG, addMat(0xffe08a, 0.9), Math.max(1, NF));
  for (const m of [flameMesh, coreMesh]) { m.count = NF; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; group.add(m); }
  flameMesh.name = 'braziers:flame'; coreMesh.name = 'braziers:core';
  const glows = [];
  for (let i = 0; i < Math.min(NF, 4); i++) {          // a few real lights for the nearest braziers only (CPU budget)
    const L = new THREE.PointLight(0xff9a40, 0.0, 4.5, 2);
    L.position.set(flames[i][0], flames[i][1] + 0.5, flames[i][2]);
    group.add(L); glows.push(L);
  }
  const softTex = radialTex('soft'), ringTex = radialTex('ring');
  const SMOKE_PER = 7, NS = NF * SMOKE_PER;
  const smokePos = new Float32Array(Math.max(1, NS) * 3), smokeCol = new Float32Array(Math.max(1, NS) * 4);
  const smokeGeo = new THREE.BufferGeometry();
  smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePos, 3).setUsage(THREE.DynamicDrawUsage));
  smokeGeo.setAttribute('color', new THREE.BufferAttribute(smokeCol, 4).setUsage(THREE.DynamicDrawUsage));
  smokeGeo.setDrawRange(0, NS);
  const smoke = new THREE.Points(smokeGeo, new THREE.PointsMaterial({ size: 0.55, map: softTex, vertexColors: true, transparent: true, depthWrite: false, sizeAttenuation: true }));
  smoke.frustumCulled = false; smoke.name = 'braziers:smoke';
  group.add(smoke);

  // ---------------- dust motes drifting over the field (warm, sparse, additive)
  const ND = opts.dust ?? 220;
  const dRnd = mulberry32(hashStr('dust:' + name));
  const dBase = new Float32Array(ND * 4);
  for (let i = 0; i < ND; i++) { dBase[i * 4] = (dRnd() - 0.5) * 13; dBase[i * 4 + 1] = 0.15 + dRnd() * 2.6; dBase[i * 4 + 2] = (dRnd() - 0.5) * 15; dBase[i * 4 + 3] = dRnd() * TAU; }
  const dustPos = new Float32Array(ND * 3);
  const dustGeo = new THREE.BufferGeometry();
  dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPos, 3).setUsage(THREE.DynamicDrawUsage));
  const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ size: 0.018, map: softTex, color: new THREE.Color(def.dustColor ?? 0xffd9a0), transparent: true, opacity: 0.3, depthWrite: false, blending: THREE.AdditiveBlending }));
  dust.frustumCulled = false; dust.name = 'dust';
  group.add(dust);

  // ---------------- intersection markers: pooled ground decals (rings and discs), reused every frame
  const MK = {
    from: [{ tex: 'ring', col: 0xf2deaa, s: 0.62, op: 0.75 }],
    to: [{ tex: 'ring', col: 0xffc640, s: 0.74, op: 1 }, { tex: 'soft', col: 0xffb02a, s: 0.5, op: 0.55 }],
    path: [{ tex: 'soft', col: 0xffcc55, s: 0.2, op: 0.85 }],
    check: [{ tex: 'ring', col: 0xff2a1a, s: 0.86, op: 1, pulse: 1 }, { tex: 'soft', col: 0xff3010, s: 0.62, op: 0.35, pulse: 1 }],
    threat: [{ tex: 'ring', col: 0xff8a1e, s: 0.72, op: 0.95 }],
    ghost: [{ tex: 'ring', col: 0x5fe0ff, s: 0.66, op: 0.85 }],
    mate: [{ tex: 'ring', col: 0xc8100a, s: 0.94, op: 1, pulse: 0.5 }, { tex: 'ring', col: 0xff2a1a, s: 0.64, op: 1, pulse: 0.5 }],
  };
  const POOL = 24 * 2;
  const decalGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
  const pool = [];
  for (let i = 0; i < POOL; i++) {
    const mat = new THREE.MeshBasicMaterial({ map: ringTex, color: 0xffffff, transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, polygonOffset: true, polygonOffsetFactor: -2 });
    const m = new THREE.Mesh(decalGeo, mat);
    m.visible = false; m.renderOrder = 2; m.name = 'marker';
    group.add(m); pool.push(m);
  }
  const markerList = [];
  let lastT = 0;
  const _c = new THREE.Color();
  function drawMarkers() {
    let k = 0;
    for (const it of markerList) {
      if (!it || !(it.opacity > 0) || !MK[it.kind]) continue;
      const [x, z] = sqToXZ(it.sq);
      for (const L of MK[it.kind]) {
        if (k >= POOL) break;
        const m = pool[k++];
        const p = L.pulse ? 0.5 + 0.5 * Math.sin(lastT * TAU * 1.6) : 0;
        const s = L.s * SP * (1 + 0.08 * (L.pulse || 0) * p);
        m.material.map = L.tex === 'ring' ? ringTex : softTex;
        m.material.color.copy(_c.setHex(L.col)).multiplyScalar(1.5);
        m.material.opacity = clamp(it.opacity * L.op * (L.pulse ? 0.7 + 0.3 * p : 1));
        m.position.set(x, 0.014 + k * 0.0004, z);
        m.scale.set(s, 1, s);
        m.visible = true;
      }
    }
    for (; k < POOL; k++) pool[k].visible = false;
  }
  function setMarkers(list) {
    markerList.length = 0;
    if (list) for (let i = 0; i < list.length && i < 24; i++) markerList.push(list[i]);
    drawMarkers();
  }

  // ---------------- per-frame animation: pure function of t, writes only into preallocated buffers
  const dummy = new THREE.Object3D();
  const nTex = waterMat && waterMat.normalMap;
  function update(t) {
    lastT = t;
    if (nTex) nTex.offset.set((t * 0.011) % 1, (t * 0.034) % 1);

    // banners: travelling wave growing away from the pole, normals from the wave slope
    for (const bn of banners) {
      const { pos, nor, rest, n0, tg, lx, ly, wv, ph, n } = bn;
      for (let i = 0; i < n; i++) {
        const o = i * 3, u = lx[i] / wv[i], a = TAU * (0.85 * t - 1.4 * lx[i]) + ph[i];
        const amp = 0.11 * u + 0.02 * u * Math.sin(TAU * (1.7 * t + 0.9 * ly[i]) + ph[i]);
        const d = amp * Math.sin(a);
        const slope = 0.11 / wv[i] * Math.sin(a) - amp * TAU * 1.4 * Math.cos(a);
        pos[o] = rest[o] + n0[o] * d; pos[o + 1] = rest[o + 1] - 0.025 * u * u; pos[o + 2] = rest[o + 2] + n0[o + 2] * d;
        let nx = n0[o] - tg[o] * slope, nz = n0[o + 2] - tg[o + 2] * slope;
        const l = Math.hypot(nx, nz) || 1; nor[o] = nx / l; nor[o + 1] = 0; nor[o + 2] = nz / l;
      }
      bn.pa.needsUpdate = true; bn.na.needsUpdate = true;
    }

    // distant army: spears sway in slow waves rolling down the ranks
    if (spear.n) {
      for (let i = 0; i < spear.n; i++) {
        const ph = spear.ph[i];
        dummy.position.set(spear.px[i], spear.py[i], spear.pz[i]);
        dummy.rotation.set(0.05 * Math.sin(t * 1.25 + ph), spear.yaw[i], 0.035 * Math.sin(t * 0.9 + ph * 1.7));
        dummy.scale.setScalar(spear.sc[i]);
        dummy.updateMatrix();
        spear.mesh.setMatrixAt(i, dummy.matrix);
      }
      spear.mesh.instanceMatrix.needsUpdate = true;
    }

    // braziers: flicker from summed sines of t (deterministic), smoke puffs on a looping life
    for (let i = 0; i < NF; i++) {
      const [x, y, z, sd] = flames[i];
      const f = 0.82 + 0.14 * Math.sin(t * 11.3 + sd) + 0.08 * Math.sin(t * 23.7 + sd * 1.9);
      dummy.position.set(x, y, z);
      dummy.rotation.set(0.06 * Math.sin(t * 5.1 + sd), t * 1.3 + sd, 0.06 * Math.sin(t * 4.3 + sd * 0.7));
      dummy.scale.set(1, f, 1); dummy.updateMatrix(); flameMesh.setMatrixAt(i, dummy.matrix);
      dummy.scale.set(1, 0.9 + 0.2 * Math.sin(t * 17.9 + sd * 2.3), 1); dummy.updateMatrix(); coreMesh.setMatrixAt(i, dummy.matrix);
      if (i < glows.length) glows[i].intensity = 2.2 * f;
      for (let k = 0; k < SMOKE_PER; k++) {
        const life = fract(t * 0.22 + k / SMOKE_PER + sd * 0.137);
        const j = i * SMOKE_PER + k, o = j * 3, c = j * 4;
        smokePos[o] = x + 0.25 * life * Math.sin(sd + k * 2.1) + 0.5 * life * life;
        smokePos[o + 1] = y + 0.45 + life * 2.1;
        smokePos[o + 2] = z + 0.25 * life * Math.cos(sd + k * 1.7);
        const g = 0.34 + 0.2 * life;
        smokeCol[c] = g; smokeCol[c + 1] = g * 0.96; smokeCol[c + 2] = g * 0.92;
        smokeCol[c + 3] = 0.42 * Math.sin(Math.PI * life) * (1 - 0.5 * life);
      }
    }
    flameMesh.instanceMatrix.needsUpdate = true; coreMesh.instanceMatrix.needsUpdate = true;
    smokeGeo.attributes.position.needsUpdate = true; smokeGeo.attributes.color.needsUpdate = true;

    // dust: slow drift with the wind (wraps across the volume), gentle bobbing
    for (let i = 0; i < ND; i++) {
      const b = i * 4, o = i * 3, ph = dBase[b + 3];
      dustPos[o] = fract((dBase[b] + 6.5 + t * 0.07) / 13) * 13 - 6.5 + 0.08 * Math.sin(t * 0.7 + ph);
      dustPos[o + 1] = dBase[b + 1] + 0.12 * Math.sin(t * 0.45 + ph * 2.0);
      dustPos[o + 2] = dBase[b + 2] + 0.1 * Math.cos(t * 0.5 + ph);
    }
    dustGeo.attributes.position.needsUpdate = true;

    drawMarkers();
  }
  update(0);

  scene.add(group);
  return { group, def, update, sun, setMarkers, riverZ: 0, bounds: { ...FIELD } };
}
