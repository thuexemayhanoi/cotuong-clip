// V6 Hán Sở unit library: 7 unit types x 2 sides = 14 prototypes, 32 board units.
// All geometry is procedural and original (no third-party meshes). Each prototype is one skinned geometry per LOD
// bound to a rig from rigs6.js; units of the same type, side and LOD share geometry, each unit has its own skeleton
// and its own materials (so a single unit can fade). Model space: metres, the unit faces +z, its left is +x.
// Built on the owner's covua-clip V3 character kit (RigBuilder, sculpt.js); Chinese Warring States / Chu–Han
// silhouettes: lamellar armour, ji halberds, jian swords, chariots, war elephants and traction trebuchets.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RigBuilder } from './rig.js';
import { RIGS, RIG_OF } from './rigs6.js';
import { noiseCanvas, glyphTexture, clamp, smooth } from './util.js';
import { faceGeometry, muscleLimb, capeGeometry, horseBodyGeometry, horseHeadGeometry, skirtGeometry } from './sculpt.js';

export const UNIT_TYPES = ['k', 'a', 'b', 'n', 'r', 'c', 'p'];

// Red = Hán 漢 (warm: vermilion lacquer, bronze, gold, cream), Black = Sở 楚 (cold: blued steel, bright silver, indigo).
// The sides differ in value as well as hue: red plates are light and warm, black plates dark with bright silver edges.
export const SIDES = {
  r: {
    name: 'Hán 漢',
    primary: { color: 0xb47c3c, metalness: 0.92, roughness: 0.34 },   // bronze lamellae
    secondary: { color: 0xe0b04c, metalness: 1.0, roughness: 0.24 },  // gold trim
    lacquer: { color: 0xb8321f, roughness: 0.32 },                    // vermilion lacquer
    cloth: { color: 0xc4402a, roughness: 0.86 },                      // vermilion robe (đỏ son)
    cape: { color: 0x7e1a12, roughness: 0.8 },                        // red cloth
    dark: { color: 0x4e2618, roughness: 0.6 },                        // red-brown leather
    hide: { color: 0x83522f, roughness: 0.55 },                       // chestnut horses
    wood: { color: 0x7a5232, roughness: 0.78 },
    hair: { color: 0x17110d, roughness: 0.7 },
    glow: 0xff5a26, sheen: 0xfff0d0,   // vermilion ember ring
    glyph: { fg: '#f6d47c', bg: '#a3231a', border: '#e3b04c' },
  },
  b: {
    name: 'Sở 楚',
    primary: { color: 0x3a4250, metalness: 0.95, roughness: 0.3 },    // blued dark steel
    secondary: { color: 0xd3d9e2, metalness: 1.0, roughness: 0.18 },  // bright silver edges
    lacquer: { color: 0x15161f, roughness: 0.28 },                    // near-black lacquer
    cloth: { color: 0x34489a, roughness: 0.84 },                      // indigo (lifted for 480p)
    cape: { color: 0x1b2150, roughness: 0.8 },                        // deep indigo cloth
    dark: { color: 0x17130f, roughness: 0.55 },                       // black leather
    hide: { color: 0x2e2a2c, roughness: 0.5 },                        // black horses
    wood: { color: 0x47362a, roughness: 0.78 },
    hair: { color: 0x0f0c0a, roughness: 0.7 },
    glow: 0x7fd8ff, sheen: 0xb8c4ff,   // ice-silver ring
    glyph: { fg: '#e6ebf2', bg: '#232a5c', border: '#c9d0da' },
  },
};

export const UNIT_NAMES = {
  k: { vi: 'Tướng', en: 'Commander', zh: { r: '帥', b: '將' } },
  a: { vi: 'Sĩ', en: 'Guard', zh: { r: '仕', b: '士' } },
  b: { vi: 'Tượng', en: 'War elephant', zh: { r: '相', b: '象' } },
  n: { vi: 'Mã', en: 'Cavalry', zh: { r: '傌', b: '馬' } },
  r: { vi: 'Xe', en: 'War chariot', zh: { r: '俥', b: '車' } },
  c: { vi: 'Pháo', en: 'Traction trebuchet', zh: { r: '炮', b: '砲' } },
  p: { vi: 'Tốt', en: 'Spear infantry', zh: { r: '兵', b: '卒' } },
};

// On-board heights (one intersection spacing = 1.0) and the model-space height each maps to (uniform scale).
export const UNIT_HEIGHT = { k: 1.0, a: 0.9, b: 1.18, n: 1.06, r: 1.0, c: 1.0, p: 0.82 };
export const MODEL_HEIGHT = { k: 2.2, a: 2.02, b: 3.0, n: 2.5, r: 2.5, c: 2.3, p: 1.95 };

export const SLOTS = ['primary', 'secondary', 'lacquer', 'cloth', 'cape', 'dark', 'skin', 'hair', 'hide', 'ele', 'ivory',
  'wood', 'rope', 'stone', 'banner', 'glow'];

// ------------------------------------------------------------------ shared surface textures (seeded, made once)
let TEX = null;
function textures() {
  if (TEX) return TEX;
  const lin = (t) => { t.colorSpace = THREE.NoColorSpace; return t; };
  // lamellar plates: staggered rows of small rounded plates with lacing holes (bump + roughness)
  const lam = lin(noiseCanvas(256, 611, (u, v, fbm) => {
    const rows = 8, cols = 16, ry = v * rows, row = Math.floor(ry), fy = ry - row;
    const cx = u * cols + (row % 2) * 0.5, fx = cx - Math.floor(cx);
    const edge = Math.min(fx, 1 - fx) * 2, bottom = 1 - fy;
    let k = 150 + 70 * smooth(edge * 4) * smooth(bottom * 5) + 25 * fbm(u * 8, v * 8);
    if (fy > 0.82) k -= 70;                                            // overlap shadow under each row
    if (Math.abs(fx - 0.5) < 0.05 && Math.abs(fy - 0.2) < 0.06) k -= 80; // lacing hole
    return [k, k, k];
  }));
  lam.repeat.set(3, 3);
  const metal = lin(noiseCanvas(256, 401, (u, v, fbm) => { const k = 150 + 90 * fbm(u * 3, v * 3); return [k, k, k]; }));
  metal.repeat.set(2, 2);
  const weave = lin(noiseCanvas(256, 402, (u, v, fbm) => {
    const a = Math.sin(u * 64 * Math.PI) * 0.5 + 0.5, b = Math.sin(v * 64 * Math.PI) * 0.5 + 0.5;
    const k = 120 + 70 * (((Math.floor(u * 32) + Math.floor(v * 32)) % 2) ? a : b) + 50 * fbm(u * 6, v * 6);
    return [k, k, k];
  }));
  weave.repeat.set(3, 3);
  const grain = lin(noiseCanvas(256, 403, (u, v, fbm) => { const n = fbm(u * 10, v * 10); const k = 110 + 120 * n * n; return [k, k, k]; }));
  grain.repeat.set(2, 2);
  // elephant hide: folded wrinkles (stretched ridged noise) plus pores
  const wrinkle = lin(noiseCanvas(256, 404, (u, v, fbm) => {
    const r = Math.abs(Math.sin((v * 22 + fbm(u * 4, v * 2) * 3.0) * Math.PI));
    const k = 90 + 120 * Math.pow(r, 0.35) + 30 * fbm(u * 24, v * 24);
    return [k, k, k];
  }));
  wrinkle.repeat.set(4, 4);
  const woodT = lin(noiseCanvas(256, 405, (u, v, fbm) => { const k = 120 + 80 * Math.abs(Math.sin((u * 40 + fbm(u * 2, v * 8) * 6) * Math.PI)); return [k, k, k]; }));
  woodT.repeat.set(2, 2);
  TEX = { lam, metal, weave, grain, wrinkle, wood: woodT };
  return TEX;
}

const BANNERS = {};
export function buildBannerTexture(type, side) {
  const key = type + side;
  if (BANNERS[key]) return BANNERS[key];
  const P = SIDES[side].glyph;
  return (BANNERS[key] = glyphTexture(UNIT_NAMES[type].zh[side], { size: 256, fg: P.fg, bg: P.bg, border: P.border }));
}

export function makeMaterials(side, type = 'k') {
  const P = SIDES[side], T = textures();
  const std = (o) => new THREE.MeshStandardMaterial({ alphaHash: true, ...o });
  const phys = (o) => new THREE.MeshPhysicalMaterial({ alphaHash: true, ...o });
  const m = {
    primary: std({ ...P.primary, envMapIntensity: 1.3, bumpMap: T.lam, bumpScale: 1.6, roughnessMap: T.lam }),
    secondary: std({ ...P.secondary, envMapIntensity: 1.4, bumpMap: T.metal, bumpScale: 0.4 }),
    lacquer: phys({ ...P.lacquer, metalness: 0, clearcoat: 0.9, clearcoatRoughness: 0.18, envMapIntensity: 0.9, bumpMap: T.grain, bumpScale: 0.15 }),
    cloth: phys({ ...P.cloth, metalness: 0, sheen: 1, sheenRoughness: 0.45, sheenColor: new THREE.Color(P.sheen), bumpMap: T.weave, bumpScale: 1.1, envMapIntensity: 0.55 }),
    cape: phys({ ...P.cape, metalness: 0, side: THREE.DoubleSide, sheen: 1, sheenRoughness: 0.35, sheenColor: new THREE.Color(P.sheen).multiplyScalar(0.6), bumpMap: T.weave, bumpScale: 0.8, envMapIntensity: 0.55 }),
    dark: std({ ...P.dark, metalness: 0, bumpMap: T.grain, bumpScale: 1.0, roughnessMap: T.grain, envMapIntensity: 0.8 }),
    skin: phys({ color: 0xc89068, roughness: 0.5, metalness: 0, sheen: 0.35, sheenRoughness: 0.6, sheenColor: new THREE.Color(0xffc8a8), bumpMap: T.grain, bumpScale: 0.12, envMapIntensity: 0.5 }),
    hair: std({ ...P.hair, metalness: 0, bumpMap: T.weave, bumpScale: 1.5 }),
    hide: phys({ ...P.hide, metalness: 0, sheen: 0.6, sheenRoughness: 0.4, sheenColor: new THREE.Color(0xfff0e0), envMapIntensity: 0.7, bumpMap: T.grain, bumpScale: 0.2 }),
    ele: std({ color: side === 'r' ? 0x958c84 : 0x7f7a78, roughness: 0.9, metalness: 0, bumpMap: T.wrinkle, bumpScale: 2.2, envMapIntensity: 0.45 }),
    ivory: std({ color: 0xeee3c8, roughness: 0.32, metalness: 0, envMapIntensity: 0.7 }),
    wood: std({ ...P.wood, metalness: 0, bumpMap: T.wood, bumpScale: 0.9, envMapIntensity: 0.5 }),
    rope: std({ color: 0xb8a27a, roughness: 0.95, metalness: 0, bumpMap: T.weave, bumpScale: 1.4 }),
    stone: std({ color: 0x8a8378, roughness: 0.95, metalness: 0, bumpMap: T.grain, bumpScale: 1.4 }),
    banner: std({ map: buildBannerTexture(type, side), side: THREE.DoubleSide, roughness: 0.8, metalness: 0 }),
    glow: std({ color: P.glow, emissive: P.glow, emissiveIntensity: 1.6, roughness: 0.4, metalness: 0 }),
  };
  for (const x of Object.values(m)) x.userData.baseEmissive = x.emissive.clone();
  return m;
}

// ------------------------------------------------------------------ small helpers
const PI = Math.PI;
// humanoid frame: standard humanoid coordinates (hips at y = 1.0) shifted so the hips land on the rig's hips bone
const frame = (R) => { const h = R.world.hips; return [h.x, h.y - 1.0, h.z]; };
const P = (o, x, y, z) => [x + o[0], y + o[1], z + o[2]];
const torsoW = (o, yS, yC) => (x, y) => { const t = clamp((y - o[1] - yS) / (yC - yS)); return [['spine', 1 - t], ['chest', t]]; };
// skirt weights: hips at the top, blending to the thigh on the same side towards the hem
const skirtW = (o, yTop, len) => (x, y) => {
  const t = smooth(clamp((o[1] + yTop - y) / len)), w = 0.6 * t;
  const l = w * clamp(0.5 + (x - o[0]) / 0.16);
  return [['hips', 1 - w], ['thigh.L', l], ['thigh.R', w - l]];
};

// Lamellar tube: rows of overlapping plates as a stepped lathe (each row flares slightly at its lower edge).
function lamellarGeometry(y0, y1, r0, r1, rows, detail, { seg = 24, flare = 0.014, z = 0.74, thetaStart = 0, thetaLen = PI * 2 } = {}) {
  const pts = [];
  const h = (y1 - y0) / rows;
  for (let i = 0; i < rows; i++) {
    const yt = y1 - i * h, yb = yt - h;
    const rt = r1 + (r0 - r1) * (i / rows), rb = r1 + (r0 - r1) * ((i + 1) / rows);
    pts.push(new THREE.Vector2(rt, yt), new THREE.Vector2(rb + flare, yb + h * 0.12), new THREE.Vector2(rb + flare * 0.6, yb));
  }
  pts.reverse();
  const g = new THREE.LatheGeometry(pts, Math.max(8, Math.round(seg * detail)), thetaStart, thetaLen);
  g.scale(1, 1, z);
  g.computeVertexNormals();
  return g;
}

// ------------------------------------------------------------------ humanoid parts (o = frame offset)
function legs(R, o, { r = 0.074, trousers = 'cloth', greaves = 'primary', boots = 'dark', puttees = null } = {}) {
  for (const s of ['L', 'R']) {
    const x = s === 'L' ? 0.1 : -0.1;
    R.add(trousers, muscleLimb(P(o, x, 0.99, 0), P(o, x, 0.55, 0.012), r * 1.5, r * 1.05, { belly: 0.14, at: 0.3, seg: R.seg(12) }), 'thigh.' + s);
    R.ball(trousers, 'shin.' + s, P(o, x, 0.535, 0.02), r * 1.0, { seg: 8, scale: [1, 0.9, 0.9] });
    R.add(trousers, muscleLimb(P(o, x, 0.53, 0.012), P(o, x, 0.12, -0.005), r * 1.1, r * 0.72, { belly: 0.24, at: 0.28, seg: R.seg(10) }), 'shin.' + s);
    if (puttees) for (let k = 0; k < 5; k++) R.cyl(puttees, 'shin.' + s, P(o, x, 0.17 + k * 0.065, 0.004), r * (0.8 + k * 0.05), r * (0.78 + k * 0.05), 0.05, { seg: 10, rot: [0.08 * (k % 2 ? 1 : -1), 0, 0] });
    if (greaves) R.add(greaves, muscleLimb(P(o, x, 0.5, 0.03), P(o, x, 0.2, 0.015), r * 1.14, r * 0.9, { belly: 0.16, seg: R.seg(10), flat: 0.95 }), 'shin.' + s);
    // boots with a slightly upturned toe
    R.ball(boots, 'foot.' + s, P(o, x, 0.06, 0.055), 0.075, { seg: 10, scale: [0.85, 0.68, 1.85] });
    R.ball(boots, 'foot.' + s, P(o, x, 0.085, 0.175), 0.03, { seg: 6, scale: [1.1, 1, 1.3] });
    R.cyl(boots, 'foot.' + s, P(o, x, 0.13, 0), r * 0.8, r * 0.82, 0.12, { seg: 10 });
  }
}
function seatedLegs(R, o, { spread = 0.12, slot = 'cloth', greaves = 'primary', boots = 'dark', fold = 0 } = {}) {
  const y0 = 1.0 + o[1];
  for (const s of ['L', 'R']) {
    const sx = s === 'L' ? 1 : -1, x = 0.12 * sx + o[0], z = o[2];
    const knee = [x + sx * spread, y0 - 0.12, z + 0.3];
    const foot = [x + sx * (spread + 0.03), y0 - 0.5 + fold * 0.18, z + 0.22 - fold * 0.32];
    R.add(slot, muscleLimb([x, y0, z], knee, 0.085, 0.064, { belly: 0.12, seg: R.seg(10) }), 'thigh.' + s);
    R.add(greaves || slot, muscleLimb(knee, foot, 0.066, 0.05, { belly: 0.18, seg: R.seg(10) }), 'shin.' + s);
    R.ball(boots, 'shin.' + s, [foot[0], foot[1] - 0.04, foot[2] + 0.05], 0.07, { seg: 10, scale: [0.85, 0.7, 1.7] });
  }
}
function hand(R, s, c, r = 0.057, slot = 'skin') {
  const [x, y, z] = c;
  R.ball(slot, 'hand.' + s, [x, y, z], r * 0.95, { seg: 10, scale: [0.78, 1.0, 0.95] });
  R.ball(slot, 'hand.' + s, [x, y - r * 0.75, z + r * 0.12], r * 0.72, { seg: 8, scale: [0.85, 0.9, 1.0] });
  R.ball(slot, 'hand.' + s, [x + (s === 'L' ? -1 : 1) * r * 0.55, y - r * 0.2, z + r * 0.5], r * 0.34, { seg: 6, scale: [1, 1.5, 1] });
}
// sleeves + layered shoulder guards (lamellar) + bracers + hands
function arms(R, o, { r = 0.06, sleeve = 'cloth', guard = 'primary', gr = 0.12, layers = 3, bracer = 'dark', hands = 'skin', trim = 'secondary' } = {}) {
  for (const s of ['L', 'R']) {
    const x = s === 'L' ? 1 : -1;
    R.ball(sleeve, 'upperarm.' + s, P(o, 0.225 * x, 1.49, 0), r * 1.3, { seg: 10 });
    R.add(sleeve, muscleLimb(P(o, 0.228 * x, 1.48, 0), P(o, 0.245 * x, 1.21, 0), r * 1.35, r * 1.05, { belly: 0.2, at: 0.42, seg: R.seg(12) }), 'upperarm.' + s);
    R.ball(sleeve, 'forearm.' + s, P(o, 0.245 * x, 1.2, 0), r * 1.02, { seg: 8 });
    R.add(sleeve, muscleLimb(P(o, 0.245 * x, 1.2, 0), P(o, 0.245 * x, 0.97, 0), r * 1.15, r * 0.8, { belly: 0.18, at: 0.25, seg: R.seg(10) }), 'forearm.' + s);
    if (bracer) {
      R.add(bracer, muscleLimb(P(o, 0.245 * x, 1.14, 0), P(o, 0.245 * x, 0.98, 0), r * 1.18, r * 0.96, { belly: 0.05, seg: R.seg(10) }), 'forearm.' + s);
      R.cyl(trim, 'forearm.' + s, P(o, 0.245 * x, 0.985, 0), r * 0.98, r * 0.98, 0.018, { seg: 10 });
    }
    hand(R, s, P(o, 0.245 * x, 0.915, 0), r * 0.97, hands);
    if (guard) {
      for (let i = 0; i < layers; i++) {
        R.ball(guard, 'upperarm.' + s, P(o, (0.235 + i * 0.012) * x, 1.535 - i * 0.055, 0), gr * (1 + i * 0.1), { scale: [1.2, 0.62, 1.12], seg: 14, thetaLen: PI * 0.55 });
      }
      R.torus(trim, 'upperarm.' + s, P(o, (0.235 + (layers - 1) * 0.012) * x, 1.535 - (layers - 1) * 0.055 - gr * 0.05, 0), gr * (1 + (layers - 1) * 0.1) * 1.13, 0.008, { rot: [PI / 2, 0, 0], scale: [1.06, 1, 1], seg: 18 });
    }
  }
}
// torso: under-robe body + lamellar vest + belt + chest mirror
function torso(R, o, { w = 1, vest = 'primary', robe = 'cloth', belt = 'dark', trim = 'secondary', mirror = true, rows = 6 } = {}) {
  const body = new THREE.LatheGeometry([[0, 0.9], [0.16, 0.92], [0.18, 1.05], [0.21, 1.25], [0.225, 1.38], [0.205, 1.47], [0.13, 1.535], [0.06, 1.56], [0.001, 1.565]]
    .map(([r, y]) => new THREE.Vector2(r * w, y)), R.seg(20));
  body.scale(1, 1, 0.72); body.translate(o[0], o[1], o[2]); body.computeVertexNormals();
  R.addWeighted(robe, body, torsoW(o, 1.12, 1.36));
  R.addWeighted(vest, lamellarGeometry(0.96 + o[1], 1.44 + o[1], 0.19 * w, 0.232 * w, rows, R.detail, { z: 0.76 }), torsoW(o, 1.12, 1.36), { pos: [o[0], 0, o[2]] });
  R.addWeighted(trim, new THREE.TorusGeometry(0.205 * w, 0.011, 4, R.seg(24)), torsoW(o, 1.12, 1.36), { pos: P(o, 0, 1.44, 0), rot: [PI / 2, 0, 0], scale: [1, 0.76, 1] });
  R.torus(robe, 'chest', P(o, 0, 1.53, 0), 0.085 * w, 0.03, { rot: [PI / 2, 0, 0], seg: 16, scale: [1, 0.8, 1] });   // collar
  R.cyl(belt, 'hips', P(o, 0, 0.99, 0), 0.178 * w, 0.182 * w, 0.07, { seg: 16, scale: [1, 1, 0.76] });
  R.box(trim, 'hips', P(o, 0, 0.99, 0.14 * w), [0.085, 0.06, 0.02]);   // belt hook (daigou)
  if (mirror) {
    R.cyl(trim, 'chest', P(o, 0, 1.31, 0.176 * w), 0.068, 0.068, 0.018, { seg: 18, rot: [PI / 2, 0, 0] });
    R.torus('dark', 'chest', P(o, 0, 1.31, 0.183 * w), 0.068, 0.008, { seg: 18 });
    R.cyl(trim, 'chest', P(o, 0, 1.31, -0.17 * w), 0.06, 0.06, 0.016, { seg: 16, rot: [PI / 2, 0, 0] });
  }
}
// knee-length lamellar coat skirt over a robe
function coat(R, o, { top = 0.98, hem = 0.46, r0 = 0.19, r1 = 0.29, rows = 5, slot = 'primary', robe = 'cloth', robeHem = 0.34, trim = 'secondary' } = {}) {
  if (robe) {
    const g = skirtGeometry(0.18, 0.28, 0.95 - robeHem, R.detail, 18);
    g.translate(o[0], o[1] + (0.95 + robeHem) / 2, o[2]); g.scale(1, 1, 1);
    R.addWeighted(robe, g, skirtW(o, 0.95, 0.95 - robeHem), { scale: [1, 1, 1] });
  }
  R.addWeighted(slot, lamellarGeometry(hem + o[1], top + o[1], r1, r0, rows, R.detail, { z: 0.82, flare: 0.016 }), skirtW(o, top, top - hem), { pos: [o[0], 0, o[2]] });
  R.addWeighted(trim, new THREE.TorusGeometry(r1 + 0.012, 0.009, 4, R.seg(24)), skirtW(o, top, top - hem), { pos: P(o, 0, hem + 0.004, 0), rot: [PI / 2, 0, 0], scale: [1, 0.82, 1] });
}
function capeMesh(R, o, { width = 0.46, len = 1.05, top = 1.5, slot = 'cape' } = {}) {
  const g = capeGeometry(width, len, R.detail);
  R.addWeighted(slot, g, (x, y) => {
    const t = clamp((top + o[1] - y) / len);
    if (t < 0.35) return [['chest', 1 - t / 0.35], ['cape.1', t / 0.35]];
    return [['cape.1', 1 - (t - 0.35) / 0.65], ['cape.2', (t - 0.35) / 0.65]];
  }, { pos: P(o, 0, top - len / 2, -0.2) });
}
// sculpted head (face from sculpt.js); returns its centre and radius for helmets
function head(R, o, { r = 0.118, expr = 'stern', beard = null, moustache = false, hair = 'knot', neckR = 0.064, boneName = 'head', neck = 'neck' } = {}) {
  const y = 1.765 + o[1], z = 0.012 + o[2], x0 = o[0];
  R.add('skin', muscleLimb([x0, y - 0.25, z - 0.017], [x0, y - 0.09, z - 0.012], neckR * 1.15, neckR, { belly: 0.05, seg: R.seg(12) }), neck);
  const F = faceGeometry(r, R.detail, { expr });
  R.add('skin', F.geom, boneName, { pos: [x0, y, z] });
  const Q = (X, Y, dz = 0) => { const q = F.at(X, Y); return [x0 + q[0], y + q[1], z + q[2] + dz]; };
  const n0 = Q(0, -0.12);
  R.add('skin', new THREE.ConeGeometry(r * 0.13, r * 0.42, 4), boneName, { pos: [x0, n0[1], n0[2] - r * 0.02], rot: [0.32, PI / 4, 0], scale: [1, 1, 0.75] });
  R.ball('skin', boneName, [x0, n0[1] - r * 0.18, n0[2] + r * 0.04], r * 0.11, { seg: 8, scale: [1.3, 0.8, 0.9] });
  const m0 = Q(0, -0.5);
  R.box('dark', boneName, [x0, m0[1], m0[2] - r * 0.01], [r * 0.42, r * 0.055, r * 0.06]);
  for (const sx of [-1, 1]) {
    const e = Q(sx * 0.31, 0.05);
    R.ball('ivory', boneName, [e[0], e[1], e[2] - r * 0.06], r * 0.15, { seg: 10, scale: [1.2, 0.7, 0.75] });
    R.ball('hair', boneName, [x0 + (e[0] - x0) * 0.96, e[1] - r * 0.005, e[2] + r * 0.035], r * 0.1, { seg: 8, scale: [1, 1, 0.45] });
    R.box('skin', boneName, [e[0], e[1] + r * 0.1, e[2] - r * 0.02], [r * 0.36, r * 0.07, r * 0.1], [0, 0, sx * F.browTilt * 0.5]);
    const b = Q(sx * 0.31, 0.25);
    R.box('hair', boneName, [b[0], b[1], b[2] + r * 0.015], [r * 0.48, r * 0.14, r * 0.13], [0, 0, sx * F.browTilt]);
    R.ball('skin', boneName, [x0 + sx * r * 0.87, y - r * 0.05, z - r * 0.1], r * 0.2, { seg: 8, scale: [0.45, 1.25, 0.8] });
  }
  if (hair) R.ball('hair', boneName, [x0, y + r * 0.12, z - r * 0.12], r * 1.02, { seg: 14, thetaLen: PI * 0.5, scale: [0.9, 1.0, 1.0], rot: [-0.5, 0, 0] });
  if (hair === 'knot') R.ball('hair', boneName, [x0, y + r * 0.95, z - r * 0.25], r * 0.34, { seg: 10, scale: [1, 0.85, 1] });
  if (moustache || beard) {
    for (const sx of [-1, 1]) R.box('hair', boneName, [x0 + sx * r * 0.2, Q(0, -0.36)[1], Q(0, -0.36)[2] + r * 0.02], [r * 0.38, r * 0.07, r * 0.08], [0, 0, sx * -0.35]);
  }
  if (beard) {
    const bs = beard === 'long' ? 1.25 : 0.8;
    R.add('hair', new THREE.ConeGeometry(r * 0.32, r * 0.95 * bs, R.seg(8)), boneName, { pos: [x0, y - r * (0.95 + 0.25 * bs), z + r * 0.62], rot: [PI - 0.25, 0, 0], scale: [1.2, 1, 0.6] });
  }
  return { x: x0, y, z, r };
}

// ---------------- helmets
function helmetRound(R, H, { slot = 'primary', trim = 'secondary', tassel = 'cape', curtain = true, knob = true, tall = 1 } = {}) {
  const { x, y, z, r } = H;
  R.ball(slot, 'head', [x, y + r * 0.2, z - r * 0.05], r * 1.16, { seg: 16, thetaLen: PI * 0.52, scale: [0.97, 1.05 * tall, 1.04] });
  R.torus(trim, 'head', [x, y + r * 0.2, z - r * 0.05], r * 1.12, r * 0.08, { rot: [PI / 2, 0, 0], scale: [0.97, 1.04, 1], seg: 18 });
  R.box(slot, 'head', [x, y + r * 0.36, z + r * 1.02], [r * 1.3, r * 0.14, r * 0.3], [0.3, 0, 0]);   // brow peak
  if (curtain) R.add(slot, lamellarGeometry(y - r * 0.95, y + r * 0.22, r * 1.28, r * 1.12, 3, R.detail, { seg: 18, z: 1.0, thetaStart: PI * 0.32, thetaLen: PI * 1.36 }), 'head', { pos: [x, 0, z - r * 0.05] });
  if (knob) {
    R.cyl(trim, 'head', [x, y + r * 1.3, z - r * 0.05], r * 0.09, r * 0.16, r * 0.3, { seg: 8 });
    R.ball(trim, 'head', [x, y + r * 1.48, z - r * 0.05], r * 0.13, { seg: 8 });
  }
  if (tassel) R.add(tassel, new THREE.ConeGeometry(r * 0.42, r * 1.2, R.seg(10), 1, true), 'head', { pos: [x, y + r * 1.15, z - r * 0.05], rot: [0, 0, 0], scale: [1, 1, 1] });
}
function helmetFlared(R, H, { slot = 'primary', trim = 'secondary', feathers = 'hair', curtain = true } = {}) {
  const { x, y, z, r } = H;
  R.ball(slot, 'head', [x, y + r * 0.2, z - r * 0.05], r * 1.15, { seg: 16, thetaLen: PI * 0.5, scale: [0.96, 0.9, 1.04] });
  R.cyl(slot, 'head', [x, y + r * 0.9, z - r * 0.05], r * 1.05, r * 0.82, r * 0.7, { seg: 16, scale: [1, 1, 0.9] });   // flaring crown
  R.cyl(trim, 'head', [x, y + r * 1.27, z - r * 0.05], r * 1.08, r * 1.06, r * 0.08, { seg: 16, scale: [1, 1, 0.9] });
  R.torus(trim, 'head', [x, y + r * 0.2, z - r * 0.05], r * 1.11, r * 0.08, { rot: [PI / 2, 0, 0], scale: [0.96, 1.04, 1], seg: 18 });
  R.box(trim, 'head', [x, y + r * 0.55, z + r * 1.02], [r * 0.12, r * 0.9, r * 0.1]);   // nasal ridge
  if (curtain) R.add(slot, lamellarGeometry(y - r * 0.9, y + r * 0.2, r * 1.3, r * 1.12, 3, R.detail, { seg: 18, z: 1.0, thetaStart: PI * 0.3, thetaLen: PI * 1.4 }), 'head', { pos: [x, 0, z - r * 0.05] });
  if (feathers) {   // a pair of long pheasant tail feathers sweeping up and back (Chu motif)
    for (const sx of [-1, 1]) {
      for (let i = 0; i < 4; i++) {
        const t = i / 3;
        R.box(i % 2 ? trim : feathers, 'head', [x + sx * r * (0.35 + 0.1 * t), y + r * (1.5 + 1.2 * t), z - r * (0.2 + 0.9 * t * t)], [r * 0.12, r * 0.85, r * 0.05], [-0.35 - 0.5 * t, 0, sx * (0.12 + 0.1 * t)]);
      }
    }
  }
}
function helmetCone(R, H, { slot = 'primary', trim = 'secondary', curtain = false } = {}) {
  const { x, y, z, r } = H;
  R.cyl(slot, 'head', [x, y + r * 0.32, z - r * 0.05], r * 1.1, r * 1.15, r * 0.35, { seg: 16 });
  R.add(slot, new THREE.ConeGeometry(r * 1.12, r * 1.2, R.seg(16)), 'head', { pos: [x, y + r * 1.08, z - r * 0.05] });
  R.torus(trim, 'head', [x, y + r * 0.16, z - r * 0.05], r * 1.15, r * 0.07, { rot: [PI / 2, 0, 0], seg: 18 });
  R.ball(trim, 'head', [x, y + r * 1.72, z - r * 0.05], r * 0.1, { seg: 6 });
  if (curtain) R.add(slot, lamellarGeometry(y - r * 0.85, y + r * 0.18, r * 1.3, r * 1.14, 3, R.detail, { seg: 18, z: 1.0, thetaStart: PI * 0.35, thetaLen: PI * 1.3 }), 'head', { pos: [x, 0, z - r * 0.05] });
}
function headwrap(R, H, slot = 'cape', knot = true) {
  const { x, y, z, r } = H;
  R.ball(slot, 'head', [x, y + r * 0.12, z - r * 0.1], r * 1.1, { seg: 14, thetaLen: PI * 0.55, scale: [0.95, 1.0, 1.05], rot: [-0.35, 0, 0] });
  R.torus(slot, 'head', [x, y + r * 0.22, z - r * 0.05], r * 1.02, r * 0.12, { rot: [PI / 2 - 0.2, 0, 0], seg: 16 });
  if (knot) {
    R.ball('hair', 'head', [x, y + r * 1.15, z - r * 0.18], r * 0.32, { seg: 10 });
    R.box(slot, 'head', [x, y + r * 0.6, z - r * 1.15], [r * 0.3, r * 0.9, r * 0.06], [0.2, 0, 0]);   // trailing wrap end
  }
}
function capHat(R, x, y, z, r, slot, bone) {   // conical work hat of the rope crews
  R.add(slot, new THREE.ConeGeometry(r * 1.9, r * 0.9, R.seg(12)), bone, { pos: [x, y + r * 0.75, z] });
}

// ---------------- weapons (modelled upright through the fist; the stance tilts them)
function bladeGeometry(len, wd, thick = 0.2) {
  const pts = [[0.001, 0], [wd * 0.5, 0.02], [wd * 0.42, len * 0.35], [wd * 0.5, len * 0.72], [wd * 0.3, len * 0.92], [0.001, len * 1.05]].map(([r, y]) => new THREE.Vector2(r, y));
  const g = new THREE.LatheGeometry(pts, 6);
  g.scale(1, 1, thick);
  g.computeVertexNormals();
  return g;
}
const handPos = (o, s = 'R') => P(o, s === 'R' ? -0.245 : 0.245, 0.9, 0.0);
function jian(R, o, { len = 0.66, slot = 'secondary', guard = 'secondary' } = {}) {
  const [x, y, z] = handPos(o);
  R.cyl('dark', 'hand.R', [x, y, z], 0.017, 0.017, 0.15, { seg: 8 });
  R.ball(guard, 'hand.R', [x, y - 0.09, z], 0.026, { seg: 8 });
  R.box(guard, 'hand.R', [x, y + 0.085, z], [0.035, 0.03, 0.11]);
  R.add(slot, bladeGeometry(len, 0.05, 0.16), 'hand.R', { pos: [x, y + 0.1, z] });
  return [x, y + 0.1 + len * 1.05, z];
}
function ji(R, o, { len = 2.05, base = 0.3, slot = 'secondary', tassel = 'cape', side = 1 } = {}) {
  const [x, , z] = handPos(o);
  const y0 = o[1] + base, top = y0 + len;
  R.limb('wood', 'hand.R', [x, y0, z], [x, top, z], 0.02, 0.017, 8);
  R.add(slot, bladeGeometry(0.28, 0.065), 'hand.R', { pos: [x, top - 0.02, z] });
  // ge: horizontal dagger-axe blade sticking out to the side, and a small back spike
  const gy = top - 0.1;
  R.box(slot, 'hand.R', [x - side * 0.13, gy, z], [0.24, 0.05, 0.012], [0, 0, side * -0.12]);
  R.add(slot, new THREE.ConeGeometry(0.025, 0.08, 4), 'hand.R', { pos: [x - side * 0.27, gy - 0.03, z], rot: [0, 0, side * (PI / 2 + 0.6)] });
  R.box(slot, 'hand.R', [x + side * 0.06, gy, z], [0.1, 0.03, 0.01]);
  R.cyl('primary', 'hand.R', [x, gy, z], 0.026, 0.026, 0.09, { seg: 8 });
  if (tassel) R.add(tassel, new THREE.ConeGeometry(0.05, 0.14, R.seg(8), 1, true), 'hand.R', { pos: [x, gy - 0.12, z], rot: [PI, 0, 0] });
  R.add('secondary', new THREE.ConeGeometry(0.022, 0.08, 6), 'hand.R', { pos: [x, y0 - 0.03, z], rot: [PI, 0, 0] });   // butt spike
  return [x, top + 0.27, z];
}
function qiang(R, o, { len = 1.95, base = 0.3, tassel = 'cape', pennant = null } = {}) {
  const [x, , z] = handPos(o);
  const y0 = o[1] + base, top = y0 + len;
  R.limb('wood', 'hand.R', [x, y0, z], [x, top, z], 0.018, 0.016, 8);
  R.add('secondary', bladeGeometry(pennant ? 0.34 : 0.26, pennant ? 0.05 : 0.07), 'hand.R', { pos: [x, top - 0.02, z] });
  R.cyl('primary', 'hand.R', [x, top - 0.03, z], 0.022, 0.024, 0.06, { seg: 8 });
  if (tassel) R.add(tassel, new THREE.ConeGeometry(0.06, 0.15, R.seg(8), 1, true), 'hand.R', { pos: [x, top - 0.12, z], rot: [PI, 0, 0] });
  if (pennant) {
    const s = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(0.26, -0.07), new THREE.Vector2(0, -0.16)]);
    R.add(pennant, new THREE.ShapeGeometry(s), 'hand.R', { pos: [x, top - 0.06, z], rot: [0, PI / 2, 0] });
  }
  return [x, top + 0.3, z];
}
function goad(R, o) {
  const [x, , z] = handPos(o);
  R.limb('wood', 'hand.R', [x, o[1] + 0.65, z], [x, o[1] + 1.45, z], 0.016, 0.014, 6);
  R.add('secondary', new THREE.ConeGeometry(0.02, 0.1, 5), 'hand.R', { pos: [x, o[1] + 1.5, z] });
  R.box('secondary', 'hand.R', [x, o[1] + 1.4, z + 0.05], [0.012, 0.02, 0.1], [-0.6, 0, 0]);
  return [x, o[1] + 1.55, z];
}
function signalFlag(R, o, slot = 'banner') {
  const [x, , z] = handPos(o);
  R.limb('wood', 'hand.R', [x, o[1] + 0.6, z], [x, o[1] + 1.75, z], 0.015, 0.013, 6);
  R.add(slot, new THREE.PlaneGeometry(0.3, 0.3), 'hand.R', { pos: [x - 0.16, o[1] + 1.58, z], rot: [0, PI / 2, 0] });
  R.ball('secondary', 'hand.R', [x, o[1] + 1.77, z], 0.025, { seg: 6 });
  return [x, o[1] + 1.78, z];
}
// ---------------- shields
function roundShield(R, o, { slot = 'lacquer', trim = 'secondary', r = 0.25, bone = 'forearm.L', emblem = 'sun' } = {}) {
  const c = P(o, 0.34, 1.07, 0.04);
  R.cyl(slot, bone, c, r, r, 0.035, { seg: 24, rot: [0, 0, PI / 2] });
  R.torus(trim, bone, [c[0] + 0.02, c[1], c[2]], r, 0.018, { seg: 24, rot: [0, PI / 2, 0] });
  if (emblem === 'sun') {
    R.cyl(trim, bone, [c[0] + 0.022, c[1], c[2]], r * 0.36, r * 0.36, 0.012, { seg: 18, rot: [0, 0, PI / 2] });
    for (let i = 0; i < 8; i++) {
      const a = i / 8 * PI * 2;
      R.box(trim, bone, [c[0] + 0.022, c[1] + Math.sin(a) * r * 0.6, c[2] + Math.cos(a) * r * 0.6], [0.01, r * 0.2, 0.025], [a, 0, 0]);
    }
  }
}
function tallShield(R, o, { slot = 'lacquer', trim = 'secondary', bone = 'forearm.L', h = 0.66, w = 0.36 } = {}) {
  const c = P(o, 0.34, 1.05, 0.04);
  R.box(slot, bone, c, [0.035, h, w]);
  for (const dy of [-h / 2, h / 2]) R.box(trim, bone, [c[0] + 0.004, c[1] + dy, c[2]], [0.042, 0.025, w + 0.02]);
  for (const dz of [-w / 2, w / 2]) R.box(trim, bone, [c[0] + 0.004, c[1], c[2] + dz], [0.042, h, 0.02]);
  // silver chevrons (stylised phoenix wings, a Chu motif)
  for (const yy of [0.12, -0.06]) for (const sz of [-1, 1]) R.box(trim, bone, [c[0] + 0.022, c[1] + yy, c[2] + sz * w * 0.2], [0.008, 0.035, w * 0.44], [sz * 0.55, 0, 0]);
  R.ball(trim, bone, [c[0] + 0.025, c[1] - 0.2, c[2]], 0.035, { seg: 8, scale: [0.5, 1, 1] });
}
function backFlag(R, o, { bone = 'chest', h = 2.32, x = -0.08 } = {}) {
  R.limb('wood', bone, P(o, x, 1.15, -0.2), P(o, x, h, -0.24), 0.016, 0.014, 6);
  R.add('banner', new THREE.PlaneGeometry(0.34, 0.4), bone, { pos: P(o, x + 0.19, h - 0.24, -0.24), rot: [0, 0, 0] });
  R.add('banner', new THREE.PlaneGeometry(0.34, 0.4), bone, { pos: P(o, x + 0.19, h - 0.24, -0.241), rot: [0, PI, 0] });
  R.ball('secondary', bone, P(o, x, h + 0.02, -0.24), 0.028, { seg: 6 });
}

// ------------------------------------------------------------------ animals
// Horse built on a bone chain (HORSE_RIDER 'horse' or chariot 'h1'/'h2'), placed from the rig's bind positions.
function horse(R, pre, side, { k = 1, cloth = 'cape', cloth2 = 'secondary', saddle = true, narrow = 1, plate = true } = {}) {
  const N = pre === 'horse'
    ? { body: 'horse.body', neck: 'horse.neck', head: 'horse.head', tail: 'horse.tail', leg: (s) => 'leg.' + s }
    : { body: pre + '.body', neck: pre + '.neck', head: pre + '.head', tail: pre + '.tail', leg: (s) => pre + '.' + s };
  const W = R.world, B = W[N.body], Nk = W[N.neck], Hd = W[N.head], Tl = W[N.tail];
  const bx = B.x, by = B.y, bz = B.z;
  R.add('hide', horseBodyGeometry(R.detail), N.body, { pos: [bx, by, bz], scale: [k * narrow, k, k] });
  // quilted horse cloth with a gold/silver hem and hanging tassels (not barding plates)
  const sk = skirtGeometry(0.29, 0.31, 0.26, R.detail, 30);
  R.add(cloth, sk, N.body, { pos: [bx, by - 0.08 * k, bz + 0.02 * k], scale: [k * narrow, k, 2.25 * k] });
  R.torus(cloth2, N.body, [bx, by + 0.05 * k, bz + 0.02 * k], 0.3 * k, 0.011, { rot: [PI / 2, 0, 0], scale: [narrow, 2.25, 1], seg: 32 });
  for (let i = 0; i < 12; i++) {
    const a = (i + 0.5) / 12 * PI * 2;
    R.add(cloth2, new THREE.ConeGeometry(0.02 * k, 0.07 * k, 5), N.body, { pos: [bx + Math.sin(a) * 0.32 * k * narrow, by - 0.24 * k, bz + Math.cos(a) * 0.32 * 2.25 * k], rot: [PI, 0, 0] });
  }
  if (saddle) {
    R.box('dark', N.body, [bx, by + 0.29 * k, bz - 0.05 * k], [0.38 * k, 0.08 * k, 0.44 * k]);
    R.box('secondary', N.body, [bx, by + 0.35 * k, bz + 0.16 * k], [0.32 * k, 0.12 * k, 0.05 * k]);
    R.box('secondary', N.body, [bx, by + 0.34 * k, bz - 0.27 * k], [0.34 * k, 0.12 * k, 0.05 * k]);
  }
  // neck from the withers to the poll, mane along the crest
  const n0 = [Nk.x, Nk.y - 0.07 * k, Nk.z - 0.06 * k], n1 = [Hd.x, Hd.y + 0.01 * k, Hd.z - 0.04 * k];
  const neck = muscleLimb(n0, n1, 0.17 * k, 0.085 * k, { belly: 0.08, at: 0.35, seg: R.seg(14) });
  neck.translate(-Nk.x, 0, 0); neck.scale(0.66 * narrow, 1, 1); neck.translate(Nk.x, 0, 0);
  R.add('hide', neck, N.neck);
  for (let i = 0; i < 9; i++) {
    const t = i / 8;
    R.box('hair', N.neck, [Nk.x, n0[1] + 0.08 * k + t * (n1[1] - n0[1]), n0[2] - 0.08 * k + t * (n1[2] - n0[2])], [0.045 * k, 0.11 * k, 0.075 * k], [0.55 - t * 0.3, 0, 0]);
  }
  const hr = 0.75, hc = [Hd.x, Hd.y - 0.03 * k, Hd.z + 0.11 * k];
  R.add('hide', horseHeadGeometry(R.detail), N.head, { pos: hc, rot: [hr, 0, 0], scale: [k, k, k] });
  const hp = (d, up = 0) => [hc[0], hc[1] - Math.sin(hr) * d * k + Math.cos(hr) * up * k, hc[2] + Math.cos(hr) * d * k + Math.sin(hr) * up * k];
  R.ball('dark', N.head, hp(0.25, -0.01), 0.075 * k, { seg: 10, scale: [1.2, 1.05, 1.1] });
  if (plate) R.box('primary', N.head, hp(0.02, 0.095), [0.11 * k, 0.025 * k, 0.34 * k], [hr, 0, 0]);   // chamfron plate
  R.ball(cloth, N.head, hp(-0.14, 0.15), 0.05 * k, { seg: 8, scale: [1, 1.6, 1] });        // forehead plume
  for (const sx of [-1, 1]) {
    const e = hp(-0.1, 0.03), ear = hp(-0.24, 0.1);
    R.cone('hide', N.head, [hc[0] + sx * 0.06 * k, ear[1] + 0.05 * k, ear[2]], 0.03 * k, 0.12 * k, { seg: 6, rot: [-0.25, 0, sx * -0.3] });
    R.ball('dark', N.head, [hc[0] + sx * 0.105 * k, e[1], e[2]], 0.022 * k, { seg: 8, scale: [0.6, 1, 1.2] });
    R.box('dark', N.head, [hc[0] + sx * 0.1 * k, hp(0.08)[1], hp(0.08)[2]], [0.012, 0.03 * k, 0.3 * k], [hr, 0, 0]);
  }
  R.add('hair', muscleLimb([Tl.x, Tl.y + 0.06 * k, Tl.z + 0.04 * k], [Tl.x, Tl.y - 0.52 * k, Tl.z - 0.18 * k], 0.045 * k, 0.075 * k, { belly: 0.35, at: 0.6, seg: R.seg(10) }), N.tail);
  for (const s of ['FL', 'FR', 'BL', 'BR']) {
    const U = W[N.leg(s + '.u')], L = W[N.leg(s + '.l')];
    const back = s[0] === 'B', x = U.x, z = U.z;
    const ru = (back ? 0.14 : 0.12) * k;
    R.add('hide', muscleLimb([x, U.y + 0.12 * k, z], [x, L.y, L.z + (back ? -0.05 : 0.02) * k], ru, 0.058 * k, { belly: 0.26, at: 0.22, seg: R.seg(12), rings: 9 }), N.leg(s + '.u'));
    R.ball('hide', N.leg(s + '.l'), [x, L.y, L.z + (back ? -0.05 : 0.02) * k], 0.062 * k, { seg: 10, scale: [0.9, 1.1, 1] });
    R.add('hide', muscleLimb([x, L.y, L.z + (back ? -0.05 : 0.02) * k], [x, 0.14 * k, z], 0.056 * k, 0.044 * k, { belly: 0.08, seg: R.seg(10) }), N.leg(s + '.l'));
    R.ball('hide', N.leg(s + '.l'), [x, 0.13 * k, z + 0.012 * k], 0.044 * k, { seg: 8, scale: [0.95, 1, 1.15] });
    R.cyl('dark', N.leg(s + '.l'), [x, 0.055 * k, z + 0.025 * k], 0.046 * k, 0.062 * k, 0.1 * k, { seg: 10 });
    R.cyl(cloth2, N.leg(s + '.l'), [x, 0.2 * k, z], 0.05 * k, 0.05 * k, 0.03 * k, { seg: 10 });   // fetlock band
  }
}

// ------------------------------------------------------------------ builders (one per type)
function buildCommander(R, side) {
  const o = frame(R), red = side === 'r';
  legs(R, o, { r: 0.08, trousers: 'cloth', greaves: 'primary' });
  coat(R, o, { top: 1.0, hem: 0.42, r0: 0.2, r1: 0.3, rows: 6, robeHem: 0.26 });
  torso(R, o, { w: 1.1, vest: 'primary', robe: 'cloth' });
  // tasselled front apron (bixi) in the side colour
  R.box('cape', 'hips', P(o, 0, 0.75, 0.205), [0.18, 0.42, 0.012]);
  R.box('secondary', 'hips', P(o, 0, 0.55, 0.208), [0.19, 0.025, 0.014]);
  arms(R, o, { r: 0.064, gr: 0.135, layers: 3, bracer: 'primary', hands: 'dark' });
  const H = head(R, o, { expr: 'stern', beard: 'long', moustache: true, r: 0.12 });
  if (red) helmetRound(R, H, { tassel: 'cape', tall: 1.1 });
  else helmetFlared(R, H, { feathers: 'hair' });
  capeMesh(R, o, { width: 0.56, len: 1.2 });
  R.ball('cape', 'chest', P(o, 0, 1.52, -0.08), 0.21, { seg: 14, scale: [1.3, 0.45, 0.8], thetaLen: PI * 0.5 });
  backFlag(R, o, { h: 2.28 });
  return { weapon: ['hand.R', jian(R, o, { len: 0.7 })] };
}
function buildGuard(R, side) {
  const o = frame(R), red = side === 'r';
  legs(R, o, { r: 0.078, greaves: 'primary' });
  coat(R, o, { top: 1.0, hem: 0.5, r0: 0.2, r1: 0.28, rows: 5, robeHem: 0.4 });
  torso(R, o, { w: 1.08, vest: 'primary', rows: 7 });
  arms(R, o, { r: 0.064, gr: 0.13, layers: 3, bracer: 'primary', hands: 'dark' });
  const H = head(R, o, { expr: 'fierce', moustache: true, r: 0.118 });
  if (red) helmetRound(R, H, { tassel: 'cape', curtain: true });
  else helmetCone(R, H, { curtain: true });
  if (red) roundShield(R, o, { emblem: 'sun' });
  else tallShield(R, o);
  return { weapon: ['hand.R', ji(R, o, { len: 2.0, tassel: red ? 'cape' : null })] };
}
function buildInfantry(R, side) {
  const o = frame(R), red = side === 'r';
  legs(R, o, { r: 0.068, trousers: 'cloth', greaves: null, puttees: 'dark' });
  coat(R, o, { top: 0.98, hem: 0.72, r0: 0.18, r1: 0.23, rows: 2, robe: 'cloth', robeHem: 0.5 });
  torso(R, o, { w: 0.95, vest: 'primary', rows: 5, mirror: false });
  arms(R, o, { r: 0.056, gr: 0.1, layers: 1, bracer: 'dark', hands: 'skin' });
  const H = head(R, o, { expr: 'fierce', r: 0.114, hair: red ? 'knot' : 'short' });
  if (red) headwrap(R, H, 'cape', true);
  else helmetCone(R, H, { curtain: false });
  // small shield slung on the back
  if (red) R.cyl('lacquer', 'chest', P(o, 0, 1.28, -0.2), 0.17, 0.17, 0.03, { seg: 18, rot: [PI / 2, 0, 0] });
  else R.box('lacquer', 'chest', P(o, 0, 1.25, -0.2), [0.26, 0.38, 0.03]);
  R.torus('secondary', 'chest', P(o, 0, 1.28, -0.218), red ? 0.17 : 0.13, 0.01, { seg: 18, scale: red ? [1, 1, 1] : [1, 1.45, 1] });
  return { weapon: ['hand.R', qiang(R, o, { len: red ? 1.9 : 2.05, tassel: red ? 'cape' : null, pennant: red ? null : 'cape' })] };
}
function buildCavalry(R, side) {
  const red = side === 'r';
  horse(R, 'horse', side, { k: 1 });
  const o = frame(R);
  seatedLegs(R, o, { slot: 'cloth', greaves: 'primary' });
  torso(R, o, { w: 1.0, vest: 'primary' });
  R.addWeighted('primary', lamellarGeometry(0.82 + o[1], 1.0 + o[1], 0.29, 0.2, 2, R.detail, { z: 0.85 }), skirtW(o, 1.0, 0.18), { pos: [o[0], 0, o[2]] });
  arms(R, o, { r: 0.06, gr: 0.115, layers: 2, bracer: 'primary', hands: 'dark' });
  const H = head(R, o, { expr: 'fierce', moustache: red, r: 0.116 });
  helmetRound(R, H, { tassel: red ? 'cape' : null, curtain: true });
  for (const sx of [-1, 1]) R.box('cape', 'head', [H.x + sx * 0.05, H.y + 0.02, H.z - 0.2], [0.035, 0.34, 0.008], [0.45, 0, sx * 0.15]);   // streamers
  const g = capeGeometry(0.42, 0.75, R.detail, 3);
  R.addWeighted('cape', g, (x, y) => { const t = clamp((2.05 - y) / 0.75); return [['cape.1', 1 - t], ['cape.2', t]]; }, { pos: [0, 1.68, -0.29], rot: [0.5, 0, 0] });
  if (!red) {   // sheathed curved dao at the left hip
    R.box('dark', 'hips', P(o, 0.2, 0.92, -0.05), [0.04, 0.06, 0.55], [0.5, 0, 0]);
    R.box('secondary', 'hips', P(o, 0.2, 1.06, 0.18), [0.05, 0.07, 0.04], [0.5, 0, 0]);
  }
  const tip = red ? ji(R, o, { len: 2.35, base: 0.1, tassel: 'cape' }) : qiang(R, o, { len: 2.4, base: 0.1, tassel: null, pennant: 'cape' });
  return { weapon: ['hand.R', tip] };
}
function buildElephant(R, side) {
  const W = R.world, B = W['ele.body'], Hd = W['ele.head'];
  // barrel: displaced ellipsoid with a high back and a belly sag
  const body = new THREE.SphereGeometry(0.55, R.seg(30), R.seg(22));
  { const p = body.attributes.position;
    for (let i = 0; i < p.count; i++) {
      let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const Y = y / 0.55, Z = z / 0.55;
      const k = 1 + 0.06 * Math.max(0, Y) * Math.exp(-Z * Z * 2) - 0.05 * Math.max(0, -Y - 0.6);
      p.setXYZ(i, x * 0.95 * k, y * 1.0 * k, z * 1.72 * k);
    }
    body.computeVertexNormals(); }
  R.add('ele', body, 'ele.body', { pos: [B.x, B.y, B.z] });
  // head: domed skull with a brow bulge
  R.ball('ele', 'ele.head', [Hd.x, Hd.y - 0.02, Hd.z + 0.08], 0.36, { seg: 18, scale: [0.95, 1.02, 0.95] });
  R.ball('ele', 'ele.head', [Hd.x, Hd.y + 0.2, Hd.z + 0.12], 0.24, { seg: 12, scale: [1.2, 0.8, 0.9] });
  for (const sx of [-1, 1]) {
    R.ball('ivory', 'ele.head', [Hd.x + sx * 0.2, Hd.y + 0.04, Hd.z + 0.33], 0.035, { seg: 8 });
    R.ball('hair', 'ele.head', [Hd.x + sx * 0.205, Hd.y + 0.045, Hd.z + 0.355], 0.02, { seg: 6 });
    // ears: large flat lobes on their bones
    const E = W[sx > 0 ? 'ear.L' : 'ear.R'];
    R.ball('ele', sx > 0 ? 'ear.L' : 'ear.R', [E.x + sx * 0.12, E.y - 0.1, E.z - 0.05], 0.36, { seg: 14, scale: [0.18, 1.0, 0.82], rot: [0, -sx * 0.35, 0] });
    // tusks: curved ivory with metal caps
    const base = new THREE.Vector3(Hd.x + sx * 0.14, Hd.y - 0.2, Hd.z + 0.3);
    const curve = new THREE.CatmullRomCurve3([base, base.clone().add(new THREE.Vector3(sx * 0.03, -0.16, 0.16)), base.clone().add(new THREE.Vector3(sx * 0.06, -0.18, 0.38)), base.clone().add(new THREE.Vector3(sx * 0.07, -0.06, 0.55))]);
    const tusk = new THREE.TubeGeometry(curve, R.seg(10), 0.04, R.seg(8), false);
    { const p = tusk.attributes.position, n = p.count, segs = R.seg(10) + 1, rad = R.seg(8) + 1;
      for (let i = 0; i < n; i++) {
        const t = Math.floor(i / rad) / (segs - 1), c = curve.getPointAt(Math.min(1, t));
        const s = 1 - 0.75 * t;
        p.setXYZ(i, c.x + (p.getX(i) - c.x) * s, c.y + (p.getY(i) - c.y) * s, c.z + (p.getZ(i) - c.z) * s);
      }
      tusk.computeVertexNormals(); }
    R.add('ivory', tusk, 'ele.head');
    const tip = curve.getPointAt(1);
    R.add('secondary', new THREE.ConeGeometry(0.02, 0.07, 6), 'ele.head', { pos: [tip.x, tip.y + 0.01, tip.z], rot: [-0.8, 0, 0] });
  }
  // trunk: one tapering ringed tube skinned smoothly across head and trunk.1..3
  { const pts = [[0, -0.05, 0.3], [0, -0.32, 0.36], [0, -0.62, 0.38], [0, -0.9, 0.38], [0, -1.12, 0.42], [0, -1.22, 0.5]].map(([x, y, z]) => new THREE.Vector3(Hd.x + x, Hd.y + y, Hd.z + z));
    const curve = new THREE.CatmullRomCurve3(pts);
    const segs = R.seg(22), rad = R.seg(12);
    const g = new THREE.TubeGeometry(curve, segs, 0.15, rad, false);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const t = Math.floor(i / (rad + 1)) / segs, c = curve.getPointAt(Math.min(1, t));
      const s = (1 - 0.68 * t) * (1 + 0.06 * Math.sin(t * 60));
      p.setXYZ(i, c.x + (p.getX(i) - c.x) * s, c.y + (p.getY(i) - c.y) * s, c.z + (p.getZ(i) - c.z) * s);
    }
    g.computeVertexNormals();
    const T1 = W['trunk.1'].y, T2 = W['trunk.2'].y, T3 = W['trunk.3'].y;
    R.addWeighted('ele', g, (x, y) => {
      if (y > T1) { const u = clamp((y - T1) / 0.15); return [['ele.head', u], ['trunk.1', 1 - u]]; }
      if (y > T2) { const u = smooth(clamp((T1 - y) / (T1 - T2))); return [['trunk.1', 1 - u], ['trunk.2', u]]; }
      if (y > T3) { const u = smooth(clamp((T2 - y) / (T2 - T3))); return [['trunk.2', 1 - u], ['trunk.3', u]]; }
      return [['trunk.3', 1]];
    }); }
  // legs: thick columns with toenails and a metal anklet
  for (const s of ['FL', 'FR', 'BL', 'BR']) {
    const U = W['eleg.' + s + '.u'], L = W['eleg.' + s + '.l'];
    R.add('ele', muscleLimb([U.x, U.y + 0.2, U.z], [L.x, L.y, L.z], 0.22, 0.17, { belly: 0.12, seg: R.seg(14) }), 'eleg.' + s + '.u');
    R.add('ele', muscleLimb([L.x, L.y + 0.02, L.z], [L.x, 0.06, L.z], 0.17, 0.165, { belly: 0.03, seg: R.seg(14) }), 'eleg.' + s + '.l');
    R.cyl('ele', 'eleg.' + s + '.l', [L.x, 0.05, L.z], 0.18, 0.19, 0.1, { seg: 14 });
    R.cyl('secondary', 'eleg.' + s + '.l', [L.x, 0.2, L.z], 0.172, 0.172, 0.04, { seg: 14 });
    for (let i = -1; i <= 1; i++) R.ball('ivory', 'eleg.' + s + '.l', [L.x + i * 0.08, 0.04, L.z + 0.17], 0.035, { seg: 6, scale: [1, 0.7, 0.6] });
  }
  const Tl = W['ele.tail'];
  R.add('ele', muscleLimb([Tl.x, Tl.y, Tl.z], [Tl.x, Tl.y - 0.6, Tl.z - 0.12], 0.035, 0.022, { seg: R.seg(8) }), 'ele.tail');
  R.ball('hair', 'ele.tail', [Tl.x, Tl.y - 0.66, Tl.z - 0.13], 0.04, { seg: 6, scale: [1, 1.8, 1] });
  // side-colour head plate and back cloth
  R.box('lacquer', 'ele.head', [Hd.x, Hd.y + 0.12, Hd.z + 0.4], [0.3, 0.36, 0.04], [-0.35, 0, 0]);
  R.box('secondary', 'ele.head', [Hd.x, Hd.y + 0.12, Hd.z + 0.415], [0.12, 0.12, 0.03], [-0.35, PI / 4, 0]);
  const cl = skirtGeometry(0.5, 0.56, 0.5, R.detail, 16);
  R.add('cape', cl, 'ele.body', { pos: [B.x, B.y + 0.22, B.z - 0.1], scale: [1.02, 1, 1.25] });
  R.torus('secondary', 'ele.body', [B.x, B.y - 0.03, B.z - 0.1], 0.56, 0.014, { rot: [PI / 2, 0, 0], scale: [1.02, 1.25, 1], seg: 28 });
  R.cyl('cape', 'ele.body', [B.x, B.y + 0.5, B.z - 0.1], 0.36, 0.5, 0.06, { seg: 16, scale: [1, 1, 1.4] });
  // howdah: small timber frame with a banner
  const Hw = W.howdah;
  R.box('wood', 'howdah', [Hw.x, Hw.y + 0.02, Hw.z], [0.5, 0.06, 0.5]);
  for (const [dx, dz] of [[0.22, 0.22], [-0.22, 0.22], [0.22, -0.22], [-0.22, -0.22]]) R.box('lacquer', 'howdah', [Hw.x + dx, Hw.y + 0.2, Hw.z + dz], [0.04, 0.36, 0.04]);
  for (const dz of [0.22, -0.22]) R.box('secondary', 'howdah', [Hw.x, Hw.y + 0.36, Hw.z + dz], [0.48, 0.03, 0.03]);
  for (const dx of [0.22, -0.22]) R.box('secondary', 'howdah', [Hw.x + dx, Hw.y + 0.36, Hw.z], [0.03, 0.03, 0.48]);
  R.limb('wood', 'howdah', [Hw.x - 0.22, Hw.y + 0.36, Hw.z - 0.22], [Hw.x - 0.22, Hw.y + 0.95, Hw.z - 0.22], 0.015, 0.013, 6);
  R.add('banner', new THREE.PlaneGeometry(0.32, 0.36), 'howdah', { pos: [Hw.x - 0.22, Hw.y + 0.74, Hw.z - 0.06], rot: [0, -PI / 2, 0] });
  // mahout astride the neck
  const o = frame(R);
  seatedLegs(R, o, { spread: 0.2, slot: 'cloth', greaves: 'cloth', fold: 1 });
  torso(R, o, { w: 0.92, vest: side === 'r' ? 'lacquer' : 'primary', rows: 4, mirror: false });
  arms(R, o, { r: 0.055, guard: null, bracer: 'dark', hands: 'skin' });
  const H = head(R, o, { expr: 'calm', r: 0.112, hair: 'short' });
  headwrap(R, H, side === 'r' ? 'cape' : 'cloth', false);
  return { weapon: ['hand.R', goad(R, o)] };
}
function buildChariot(R, side) {
  const W = R.world, C = W.car, red = side === 'r';
  // car: floor, lacquered side screens, front breastwork with a gilded rail
  R.box('wood', 'car', [C.x, C.y + 0.03, C.z], [0.92, 0.05, 0.78]);
  for (const sx of [-1, 1]) {
    R.box('lacquer', 'car', [C.x + sx * 0.45, C.y + 0.2, C.z], [0.03, 0.34, 0.78]);
    R.box('secondary', 'car', [C.x + sx * 0.45, C.y + 0.38, C.z], [0.045, 0.03, 0.8]);
  }
  R.box('lacquer', 'car', [C.x, C.y + 0.26, C.z + 0.38], [0.92, 0.46, 0.03]);
  R.box('secondary', 'car', [C.x, C.y + 0.5, C.z + 0.38], [0.94, 0.035, 0.045]);
  R.box('secondary', 'car', [C.x, C.y + 0.26, C.z + 0.398], [0.14, 0.14, 0.01], [0, 0, PI / 4]);
  R.box('lacquer', 'car', [C.x, C.y + 0.1, C.z - 0.38], [0.92, 0.16, 0.03]);
  R.limb('wood', 'car', [C.x - 0.66, C.y, C.z], [C.x + 0.66, C.y, C.z], 0.035, 0.035, 8);   // axle
  // wheels: high, spoked, centred on their bones so they spin about the bone's x axis
  for (const s of ['L', 'R']) {
    const Wh = W['wheel.' + s], b = 'wheel.' + s;
    R.torus('lacquer', b, [Wh.x, Wh.y, Wh.z], 0.565, 0.035, { rot: [0, PI / 2, 0], seg: 32 });
    R.torus('secondary', b, [Wh.x, Wh.y, Wh.z], 0.6, 0.012, { rot: [0, PI / 2, 0], seg: 32 });
    const n = R.detail > 0.5 ? 18 : 10;
    for (let i = 0; i < n; i++) { const a = i / n * PI * 2; R.box('wood', b, [Wh.x, Wh.y + Math.cos(a) * 0.28, Wh.z + Math.sin(a) * 0.28], [0.02, 0.56, 0.022], [a, 0, 0]); }
    R.cyl('secondary', b, [Wh.x, Wh.y, Wh.z], 0.07, 0.07, 0.16, { seg: 12, rot: [0, 0, PI / 2] });
    R.cyl('dark', b, [Wh.x + (s === 'L' ? 0.1 : -0.1), Wh.y, Wh.z], 0.035, 0.045, 0.06, { seg: 8, rot: [0, 0, PI / 2] });
  }
  // pole and yoke (on 'pole')
  const Pl = W.pole;
  R.limb('wood', 'pole', [Pl.x, Pl.y - 0.15, Pl.z - 0.5], [Pl.x, Pl.y + 0.28, Pl.z + 0.85], 0.03, 0.026, 8);
  R.limb('wood', 'pole', [Pl.x - 0.42, Pl.y + 0.36, Pl.z + 0.72], [Pl.x + 0.42, Pl.y + 0.36, Pl.z + 0.72], 0.025, 0.025, 8);
  for (const sx of [-1, 1]) R.cone('secondary', 'pole', [Pl.x + sx * 0.44, Pl.y + 0.42, Pl.z + 0.72], 0.025, 0.1, { seg: 6 });
  horse(R, 'h1', side, { k: 0.86, narrow: 0.82, saddle: false });
  horse(R, 'h2', side, { k: 0.86, narrow: 0.82, saddle: false });
  // standard at the back corner of the car
  R.limb('wood', 'car', [C.x - 0.4, C.y + 0.05, C.z - 0.34], [C.x - 0.4, C.y + 1.85, C.z - 0.34], 0.016, 0.014, 6);
  R.add('banner', new THREE.PlaneGeometry(0.34, 0.38), 'car', { pos: [C.x - 0.4, C.y + 1.6, C.z - 0.52], rot: [0, PI / 2, 0] });
  // halberdier standing in the car
  const o = frame(R);
  legs(R, o, { r: 0.074, greaves: 'primary' });
  coat(R, o, { top: 1.0, hem: 0.55, r0: 0.2, r1: 0.27, rows: 4, robeHem: 0.45 });
  torso(R, o, { w: 1.04, vest: 'primary' });
  arms(R, o, { r: 0.062, gr: 0.125, layers: 3, bracer: 'primary', hands: 'dark' });
  const H = head(R, o, { expr: 'fierce', moustache: true, r: 0.116 });
  if (red) helmetRound(R, H, { tassel: 'cape' }); else helmetFlared(R, H, { feathers: null });
  const tip = ji(R, o, { len: 2.1, base: 0.2, tassel: red ? 'cape' : null });
  // kneeling driver on drv.*
  const D = W.drv, Db = W['drv.body'], Dh = W['drv.head'], Da = W['drv.arms'];
  R.box(red ? 'cloth' : 'cape', 'drv', [D.x, D.y + 0.12, D.z - 0.05], [0.3, 0.2, 0.42]);
  R.add('cloth', new THREE.LatheGeometry([[0.001, -0.42], [0.16, -0.4], [0.15, -0.1], [0.17, 0.12], [0.12, 0.26], [0.05, 0.3], [0.001, 0.31]].map(([r, y]) => new THREE.Vector2(r, y)), R.seg(14)), 'drv.body', { pos: [Db.x, Db.y, Db.z], scale: [1, 1, 0.75] });
  R.ball('skin', 'drv.head', [Dh.x, Dh.y, Dh.z + 0.02], 0.1, { seg: 12, scale: [0.9, 1.1, 0.95] });
  R.ball(red ? 'cape' : 'cloth', 'drv.head', [Dh.x, Dh.y + 0.04, Dh.z - 0.01], 0.108, { seg: 12, thetaLen: PI * 0.55 });
  for (const sx of [-1, 1]) {
    R.add('cloth', muscleLimb([Da.x + sx * 0.15, Da.y, Da.z], [Da.x + sx * 0.12, Da.y - 0.18, Da.z + 0.3], 0.05, 0.038, { seg: R.seg(8) }), 'drv.arms');
    R.ball('skin', 'drv.arms', [Da.x + sx * 0.12, Da.y - 0.2, Da.z + 0.32], 0.04, { seg: 8 });
  }
  return { weapon: ['hand.R', tip] };
}
function buildTrebuchet(R, side) {
  const W = R.world, F = W.frame, Ax = W.axle, red = side === 'r';
  // chassis: two side beams, cross beams, lacquered side panels in the side colour
  for (const sx of [-1, 1]) {
    R.box('wood', 'frame', [F.x + sx * 0.42, F.y + 0.05, F.z], [0.1, 0.12, 1.2]);
    R.box('lacquer', 'frame', [F.x + sx * 0.475, F.y + 0.06, F.z], [0.012, 0.09, 0.9]);
  }
  for (const dz of [-0.5, 0, 0.5]) R.box('wood', 'frame', [F.x, F.y + 0.1, F.z + dz], [0.94, 0.08, 0.1]);
  // A-frames up to the pivot, with iron straps
  for (const sx of [-1, 1]) {
    for (const dz of [-0.48, 0.48]) R.limb('wood', 'frame', [F.x + sx * 0.4, F.y + 0.1, F.z + dz], [Ax.x + sx * 0.3, Ax.y + 0.04, Ax.z], 0.04, 0.035, 8);
    R.box('wood', 'frame', [Ax.x + sx * 0.33, Ax.y - 0.55, Ax.z], [0.06, 0.06, 0.55]);
    R.box('primary', 'frame', [Ax.x + sx * 0.3, Ax.y + 0.02, Ax.z], [0.11, 0.14, 0.14]);
  }
  R.cyl('primary', 'axle', [Ax.x, Ax.y, Ax.z], 0.04, 0.04, 0.78, { seg: 10, rot: [0, 0, PI / 2] });
  // wheels on wheel.* bones
  for (const s of ['FL', 'FR', 'BL', 'BR']) {
    const Wh = W['wheel.' + s], b = 'wheel.' + s;
    R.cyl('wood', b, [Wh.x, Wh.y, Wh.z], 0.18, 0.18, 0.07, { seg: 14, rot: [0, 0, PI / 2] });
    R.torus('primary', b, [Wh.x, Wh.y, Wh.z], 0.18, 0.016, { rot: [0, PI / 2, 0], seg: 18 });
    R.cyl('primary', b, [Wh.x, Wh.y, Wh.z], 0.04, 0.04, 0.1, { seg: 8, rot: [0, 0, PI / 2] });
  }
  // throwing beam on 'arm': short end +0.55 (pull ropes), long end -1.25 (sling)
  R.add('wood', new THREE.CylinderGeometry(0.055, 0.035, 1.86, R.seg(10)), 'arm', { pos: [Ax.x, Ax.y, Ax.z - 0.35], rot: [PI / 2, 0, 0] });
  for (const dz of [0.3, -0.05, -0.5, -0.95]) R.cyl('primary', 'arm', [Ax.x, Ax.y, Ax.z + dz], 0.058, 0.058, 0.03, { seg: 10, rot: [PI / 2, 0, 0] });
  R.limb('wood', 'arm', [Ax.x - 0.28, Ax.y, Ax.z + 0.55], [Ax.x + 0.28, Ax.y, Ax.z + 0.55], 0.025, 0.025, 6);
  const nR = R.detail > 0.5 ? 6 : 4;
  for (let i = 0; i < nR; i++) {
    const x = Ax.x - 0.25 + i * 0.5 / (nR - 1);
    R.limb('rope', 'arm', [x, Ax.y, Ax.z + 0.55], [x * 0.85, Ax.y - 0.75, Ax.z + 0.58], 0.008, 0.008, 4);
  }
  // sling with a stone in its pouch
  const S = W.sling;
  for (const sx of [-1, 1]) R.limb('rope', 'sling', [S.x, S.y, S.z], [S.x + sx * 0.05, S.y - 0.32, S.z], 0.007, 0.007, 4);
  R.ball('dark', 'sling', [S.x, S.y - 0.36, S.z], 0.075, { seg: 10, scale: [1.1, 0.7, 1.1], thetaStart: PI * 0.3 });
  R.ball('stone', 'sling', [S.x, S.y - 0.34, S.z], 0.065, { seg: 10 });
  // side standard on the A-frame
  R.limb('wood', 'frame', [Ax.x + 0.36, Ax.y - 0.2, Ax.z], [Ax.x + 0.36, Ax.y + 0.45, Ax.z], 0.014, 0.012, 6);
  R.add('banner', new THREE.PlaneGeometry(0.3, 0.32), 'frame', { pos: [Ax.x + 0.36, Ax.y + 0.26, Ax.z + 0.16], rot: [0, PI / 2, 0] });
  // gunner-officer (standing humanoid at the back-left)
  const o = frame(R);
  legs(R, o, { r: 0.072, greaves: 'primary' });
  coat(R, o, { top: 1.0, hem: 0.52, r0: 0.19, r1: 0.26, rows: 4, robeHem: 0.4 });
  torso(R, o, { w: 1.0, vest: 'primary' });
  arms(R, o, { r: 0.06, gr: 0.115, layers: 2, bracer: 'primary', hands: 'dark' });
  const H = head(R, o, { expr: 'stern', beard: 'short', moustache: true, r: 0.116 });
  if (red) helmetRound(R, H, { tassel: 'cape', curtain: false }); else helmetCone(R, H, { curtain: false });
  const tip = signalFlag(R, o);
  // rope crews c1, c2: robed pullers with conical hats, arms up to the ropes
  for (const c of ['c1', 'c2']) {
    const Cb = W[c + '.body'], Ch = W[c + '.head'], Ca = W[c + '.arms'], C0 = W[c];
    for (const sx of [-1, 1]) R.add('cloth', muscleLimb([C0.x + sx * 0.08, Cb.y - 0.02, C0.z], [C0.x + sx * 0.1, 0.08, C0.z + 0.02], 0.07, 0.05, { seg: R.seg(8) }), c);
    for (const sx of [-1, 1]) R.ball('dark', c, [C0.x + sx * 0.1, 0.05, C0.z + 0.06], 0.06, { seg: 8, scale: [0.85, 0.7, 1.6] });
    R.add(red ? 'cape' : 'cloth', skirtGeometry(0.15, 0.22, 0.45, R.detail, 12), c + '.body', { pos: [Cb.x, Cb.y - 0.2, Cb.z] });
    R.add(red ? 'cape' : 'cloth', new THREE.LatheGeometry([[0.001, -0.02], [0.16, 0], [0.18, 0.2], [0.14, 0.33], [0.05, 0.4], [0.001, 0.41]].map(([r, y]) => new THREE.Vector2(r, y)), R.seg(14)), c + '.body', { pos: [Cb.x, Cb.y, Cb.z], scale: [1, 1, 0.75] });
    R.cyl('dark', c + '.body', [Cb.x, Cb.y + 0.02, Cb.z], 0.165, 0.165, 0.05, { seg: 12, scale: [1, 1, 0.78] });
    R.ball('skin', c + '.head', [Ch.x, Ch.y, Ch.z + 0.01], 0.1, { seg: 12, scale: [0.9, 1.1, 0.95] });
    capHat(R, Ch.x, Ch.y + 0.04, Ch.z, 0.1, 'wood', c + '.head');
    for (const sx of [-1, 1]) {
      const hx = Ca.x * 0.62 + sx * 0.07;   // hands reach in towards the ropes under the short end
      R.add(red ? 'cape' : 'cloth', muscleLimb([Ca.x + sx * 0.16, Ca.y, Ca.z], [hx, Ca.y + 0.45, Ca.z - 0.08], 0.05, 0.04, { seg: R.seg(8) }), c + '.arms');
      R.ball('skin', c + '.arms', [hx, Ca.y + 0.5, Ca.z - 0.08], 0.04, { seg: 8 });
    }
  }
  return { weapon: ['hand.R', tip], projectile: ['sling', [0, -0.34, 0]] };
}
const BUILDERS = { k: buildCommander, a: buildGuard, p: buildInfantry, n: buildCavalry, b: buildElephant, r: buildChariot, c: buildTrebuchet };

// Team pedestal: octagonal lacquer base with a glowing octagonal ring (oval for the big units).
const PED = { k: [0.52, 0.52], a: [0.5, 0.5], p: [0.48, 0.48], n: [0.6, 1.1], b: [0.78, 1.25], r: [0.92, 1.25], c: [0.9, 1.0] };
function pedestal(R, type) {
  const [sx, sz] = PED[type];
  const base = new THREE.CylinderGeometry(1, 1.04, 0.06, 8);
  R.add('lacquer', base, 'root', { pos: [0, 0.03, 0], scale: [sx, 1, sz] });
  R.add('secondary', new THREE.CylinderGeometry(1.0, 1.0, 0.012, 8, 1, true), 'root', { pos: [0, 0.062, 0], scale: [sx * 1.005, 1, sz * 1.005] });
  const ring = new THREE.TorusGeometry(0.94, 0.032, 4, 8);
  ring.rotateX(PI / 2);
  R.add('glow', ring, 'root', { pos: [0, 0.066, 0], scale: [sx, 1, sz] });
}

// ------------------------------------------------------------------ prototype geometry cache (per type, side, LOD)
export const LOD_LEVELS = [{ detail: 1.0, dist: 0 }, { detail: 0.55, dist: 9 }, { detail: 0.32, dist: 18 }];
const PROTO = new Map();
function proto(type, side, detail, cinema, style) {
  const key = `${type}${side}${detail}${typeof cinema === "function" ? cinema.name : cinema}${style ? style.key : ''}`;
  if (PROTO.has(key)) return PROTO.get(key);
  const R = new RigBuilder(style?.rigs[type] || RIGS[RIG_OF[type]], detail);
  const anchors = (style ? style.build[type] : BUILDERS[type])(R, side) || {};
  if (style) { /* đế quân do boardView.js đặt */ } else if (!cinema) pedestal(R, type);
  else {
    // Chỉ dùng khi quay cận. Hoa văn giáp, gờ sáng và khiên tay theo phe.
    const o = frame(R);
    if (typeof cinema === 'function') cinema(R, type, side, o);
    if (type === 'p') roundShield(R, o, { r: 0.215, emblem: side === 'r' ? 'sun' : 'star' });
    for (const sign of [-1, 1]) {
      const arm = 'upperarm.' + (sign > 0 ? 'L' : 'R');
      const a = R.world[arm];
      for (let i = 0; i < 3; i++) {
        const r = 0.099 - 0.008 * i;
        const xyz = [a.x + sign * 0.012, a.y - i * 0.037, a.z];
        R.cyl(i === 1 ? 'lacquer' : 'primary', arm, xyz, r * 0.83, r, 0.046, { seg: 16 });
        R.torus('secondary', arm, [xyz[0], xyz[1] - 0.022, xyz[2]], r, 0.005, { rot: [PI/2,0,0] });
      }
    }
  }
  const geoms = [], slots = [];
  for (const s of SLOTS) {
    const list = R.parts[s];
    if (!list || !list.length) continue;
    geoms.push(mergeGeometries(list, false));
    slots.push(s);
  }
  const geom = mergeGeometries(geoms, true);
  geom.computeBoundingSphere();
  geom.computeBoundingBox();
  const out = { geom, slots, tris: Math.round(R.tris), verts: geom.attributes.position.count, world: R.world, anchors };
  PROTO.set(key, out);
  return out;
}

function skeletonFor(defs) {
  const index = Object.fromEntries(defs.map((d, i) => [d[0], i]));
  const bones = defs.map(([n]) => { const b = new THREE.Bone(); b.name = n; return b; });
  defs.forEach(([n, p, o], i) => { bones[i].position.set(...o); if (p) bones[index[p]].add(bones[i]); });
  bones[0].updateMatrixWorld(true);
  return new THREE.Skeleton(bones);
}

// Build one board unit: { object, holder, skeleton, bones, rest, meshes, materials, stats, scale, type, side, height, rig, anchors }
export function buildUnit(type, side, { lods = true, cinema = false, style = null } = {}) {
  const rig = RIG_OF[type], defs = style?.rigs[type] || RIGS[rig];
  const materials = makeMaterials(side, type);
  if (style) { style.paint(materials, side, type); lods = false; }
  const skeleton = skeletonFor(defs);
  const levels = lods ? LOD_LEVELS : [style ? { detail: style.detail, dist: 0 } : LOD_LEVELS[0]];
  const meshes = [], stats = [];
  let anchorsRaw = null, world = null;
  for (const L of levels) {
    const pr = proto(type, side, L.detail, cinema, style);
    const mesh = new THREE.SkinnedMesh(pr.geom, pr.slots.map((s) => materials[s]));
    mesh.frustumCulled = false; mesh.castShadow = true; mesh.receiveShadow = true;
    mesh.bind(skeleton, new THREE.Matrix4());
    meshes.push(mesh);
    stats.push({ detail: L.detail, triangles: pr.tris, vertices: pr.verts, materials: pr.slots.length });
    if (!anchorsRaw) { anchorsRaw = pr.anchors; world = pr.world; }
  }
  const height = style ? style.height[type] : UNIT_HEIGHT[type], scale = height / (style ? style.model[type] : MODEL_HEIGHT[type]);
  const object = new THREE.Group();
  object.name = `${side}${type}`;
  const holder = new THREE.Group();
  holder.scale.setScalar(scale);
  if (style?.beo[type]) { holder.scale.x *= style.beo[type]; holder.scale.z *= style.beo[type]; }
  object.add(holder);
  holder.add(skeleton.bones[0]);
  if (lods) {
    const lod = new THREE.LOD();
    meshes.forEach((m, i) => lod.addLevel(m, levels[i].dist));
    holder.add(lod);
  } else holder.add(meshes[0]);
  const bones = Object.fromEntries(skeleton.bones.map((b) => [b.name, b]));
  if (style) for (const [n, k] of Object.entries(style.bones[type] || {})) bones[n].scale.set(...(Array.isArray(k) ? k : [k, k, k]));
  const rest = Object.fromEntries(skeleton.bones.map((b) => [b.name, b.position.clone()]));
  // anchors in bone-local bind space (weapon tip, head, chest, projectile)
  const local = (bone, p) => { const w = world[bone]; return [+(p[0] - w.x).toFixed(4), +(p[1] - w.y).toFixed(4), +(p[2] - w.z).toFixed(4)]; };
  const anchors = {};
  if (anchorsRaw.weapon) anchors.weapon = [anchorsRaw.weapon[0], local(anchorsRaw.weapon[0], anchorsRaw.weapon[1])];
  if (anchorsRaw.projectile) anchors.projectile = anchorsRaw.projectile;
  anchors.head = [bones.head ? 'head' : 'ele.head', [0, 0.12, 0]];
  anchors.chest = [bones.chest ? 'chest' : 'root', [0, 0.05, 0.1]];
  return { object, holder, skeleton, bones, rest, meshes, materials, stats, scale, type, side, height, rig, anchors, style };
}

// Bộ dựng dùng chung cho kiểu quân của góc bàn cờ (boardUnits.js).
export const KIT = { frame, P, legs, seatedLegs, arms, torso, coat, capeMesh, head, helmetRound, helmetFlared, horse, handPos, lamellarGeometry, skirtW };

// Trebuchet stone wrapped in rope, already at board scale (about 0.12 across).
export function buildProjectile(side) {
  const T = textures();
  const g = new THREE.Group();
  const stone = new THREE.Mesh(new THREE.IcosahedronGeometry(0.058, 2), new THREE.MeshStandardMaterial({ color: 0x8a8378, roughness: 0.95, bumpMap: T.grain, bumpScale: 1.5 }));
  stone.castShadow = true;
  g.add(stone);
  const ropeM = new THREE.MeshStandardMaterial({ color: side === 'r' ? 0xc0a070 : 0xa8a8b0, roughness: 0.9 });
  for (const [rx, ry] of [[PI / 2, 0], [0, PI / 2], [PI / 4, PI / 4]]) {
    const t = new THREE.Mesh(new THREE.TorusGeometry(0.059, 0.006, 4, 16), ropeM);
    t.rotation.set(rx, ry, 0); g.add(t);
  }
  g.name = 'projectile:' + side;
  return g;
}
