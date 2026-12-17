// TEMPORARY stub for pipeline tests (replaced by the generated units.js)
import * as THREE from 'three';
import { RigBuilder } from '../js/rig.js';
import { RIGS, RIG_OF } from '../js/rigs6.js';
import { glyphTexture } from '../js/util.js';
export const UNIT_TYPES = ['k','a','b','n','r','c','p'];
export const UNIT_NAMES = { k:{vi:'Tướng'}, a:{vi:'Sĩ'}, b:{vi:'Tượng'}, n:{vi:'Mã'}, r:{vi:'Xe'}, c:{vi:'Pháo'}, p:{vi:'Tốt'} };
export const UNIT_HEIGHT = { k: 1.0, a: 0.9, b: 1.18, n: 1.06, r: 1.0, c: 1.0, p: 0.82 };
export function buildUnit(type, side) {
  const rig = RIG_OF[type];
  const R = new RigBuilder(RIGS[rig], 0.5);
  const mats = { primary: new THREE.MeshStandardMaterial({ color: side === 'r' ? 0xb8321f : 0x2a3550, roughness: 0.5 }), glow: new THREE.MeshStandardMaterial({ color: 0xffcc66, emissive: 0xffcc66, emissiveIntensity: 1.6 }) };
  for (const [n] of RIGS[rig]) if (n !== 'root') R.ball('primary', n, R.at(n).toArray(), 0.09);
  R.cyl('glow', 'root', [0, 0.03, 0], 0.8, 0.8, 0.06, { seg: 16 });
  const sk = R.buildSkeleton();
  const mesh = R.buildMesh(sk, mats, ['primary', 'glow']);
  const box = new THREE.Box3(); let maxY = 0; for (const [n] of RIGS[rig]) maxY = Math.max(maxY, R.at(n).y);
  const scale = UNIT_HEIGHT[type] / (maxY + 0.2);
  const object = new THREE.Group(); const holder = new THREE.Group(); holder.scale.setScalar(scale); object.add(holder); holder.add(sk.bones[0]); holder.add(mesh);
  const bones = Object.fromEntries(sk.bones.map(b => [b.name, b])); const rest = Object.fromEntries(sk.bones.map(b => [b.name, b.position.clone()]));
  return { object, holder, skeleton: sk, bones, rest, meshes: [mesh], materials: mats, stats: [{ triangles: R.tris }], scale, type, side, height: UNIT_HEIGHT[type], rig, anchors: {} };
}
export function buildProjectile() { return new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), new THREE.MeshStandardMaterial({ color: 0x777066 })); }
