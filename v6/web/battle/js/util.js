// V6 shared deterministic helpers (from covua-clip V3.1 util.js, owner's code, adapted to xiangqi).
// Nothing here may read the wall clock or Math.random: every frame is a pure function of (episode, t).
import * as THREE from 'three';

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function hashStr(s) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
  return h >>> 0;
}
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const smoother = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const easeOut = (t) => { t = clamp(t); return 1 - (1 - t) * (1 - t); };
export const easeIn = (t) => { t = clamp(t); return t * t; };
export const seg = (t, a, b) => clamp((t - a) / Math.max(1e-6, b - a));
export const pulse = (t, a, b) => (t >= a && t <= b) ? Math.sin(Math.PI * seg(t, a, b)) : 0;

// Xiangqi battlefield: 9 files (a..i, ICCS) x 10 ranks (0..9), one intersection = 1 unit.
// Red (Hán) home rank 0 sits at +z, Black (Sở) home rank 9 at -z; the river runs along z = 0.
export const FILES = 'abcdefghi';
export const SP = 1.0;
export function sqToXZ(sq) {
  const f = FILES.indexOf(sq[0]);
  const r = parseInt(sq.slice(1), 10);
  return [(f - 4) * SP, (4.5 - r) * SP];
}
export function sqToVec(sq, y = 0) { const [x, z] = sqToXZ(sq); return new THREE.Vector3(x, y, z); }
export const FORWARD = { r: Math.PI, b: 0 };   // yaw that makes a unit face the enemy

export function lerpAngle(a, b, t) {
  const d = ((b - a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
  return a + d * t;
}

// Seeded tileable value-noise texture painter (stone, earth, lacquer, cloth).
export function noiseCanvas(size, seed, paint) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  const img = g.createImageData(size, size);
  const rnd = mulberry32(seed);
  const grid = 64;
  const lattice = new Float32Array((grid + 1) * (grid + 1));
  for (let i = 0; i < lattice.length; i++) lattice[i] = rnd();
  const vnoise = (x, y) => {
    x = ((x % grid) + grid) % grid; y = ((y % grid) + grid) % grid;
    const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
    const x1 = (xi + 1) % grid, y1 = (yi + 1) % grid;
    const a = lattice[yi * (grid + 1) + xi], b = lattice[yi * (grid + 1) + x1];
    const c2 = lattice[y1 * (grid + 1) + xi], d = lattice[y1 * (grid + 1) + x1];
    const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
    return a + (b - a) * u + (c2 - a) * v + (a - b - c2 + d) * u * v;
  };
  const fbm = (x, y, oct = 5) => { let s = 0, amp = 0.5, f = 1; for (let o = 0; o < oct; o++) { s += amp * vnoise(x * f, y * f); f *= 2; amp *= 0.5; } return s; };
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const [r, gg, b] = paint(x / size * 8, y / size * 8, fbm, rnd);
    const k = (y * size + x) * 4;
    img.data[k] = r; img.data[k + 1] = gg; img.data[k + 2] = b; img.data[k + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}
export function hexToRgb(hex) { return [(hex >> 16) & 255, (hex >> 8) & 255, hex & 255]; }

// Canvas texture with a CJK glyph (banners, shields). Uses the system Noto Serif CJK font.
export function glyphTexture(ch, { size = 256, fg = '#f3d27a', bg = '#8e1b14', border = '#d9a441', font = '"Noto Serif CJK TC","Noto Sans CJK TC",serif' } = {}) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, size, size);
  g.strokeStyle = border; g.lineWidth = size * 0.06; g.strokeRect(size * 0.06, size * 0.06, size * 0.88, size * 0.88);
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `900 ${Math.round(size * 0.62)}px ${font}`;
  g.fillText(ch, size / 2, size * 0.53);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
