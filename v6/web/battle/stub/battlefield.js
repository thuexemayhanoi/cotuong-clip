// TEMPORARY stub
import * as THREE from 'three';
import { sqToVec } from '../js/util.js';
export const BATTLEFIELDS = { hanso: { name: 'stub', exposure: 1.0 } };
export function buildBattlefield(scene, renderer, name = 'hanso') {
  const group = new THREE.Group(); scene.add(group);
  scene.background = new THREE.Color(0x8fa8b8);
  const g = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0x8a7350 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; group.add(g);
  const lm = new THREE.LineBasicMaterial({ color: 0x222222 });
  for (let f = 0; f < 9; f++) group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(f - 4, 0.01, -4.5), new THREE.Vector3(f - 4, 0.01, 4.5)]), lm));
  for (let r = 0; r < 10; r++) group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-4, 0.01, 4.5 - r), new THREE.Vector3(4, 0.01, 4.5 - r)]), lm));
  const river = new THREE.Mesh(new THREE.PlaneGeometry(9, 0.8), new THREE.MeshStandardMaterial({ color: 0x3a6a8a })); river.rotation.x = -Math.PI / 2; river.position.y = 0.012; group.add(river);
  group.add(new THREE.HemisphereLight(0xffffff, 0x554433, 1.2));
  const sun = new THREE.DirectionalLight(0xffeedd, 2.0); sun.position.set(5, 10, 6); sun.castShadow = true; group.add(sun);
  const markers = [];
  for (let i = 0; i < 24; i++) { const m = new THREE.Mesh(new THREE.RingGeometry(0.3, 0.38, 24), new THREE.MeshBasicMaterial({ color: 0xffd060, transparent: true })); m.rotation.x = -Math.PI / 2; m.visible = false; group.add(m); markers.push(m); }
  const COL = { from: 0xe8d8a0, to: 0xffd040, path: 0xffd040, check: 0xff2020, threat: 0xff8020, ghost: 0x40e0ff, mate: 0xa00000 };
  return { group, def: BATTLEFIELDS[name], sun, riverZ: 0, bounds: [-4, 4, -4.5, 4.5], update() {},
    setMarkers(list) { markers.forEach((m, i) => { const it = list[i]; if (!it || it.opacity <= 0) { m.visible = false; return; } m.visible = true; m.position.copy(sqToVec(it.sq, 0.02)); m.material.color.setHex(COL[it.kind] || 0xffffff); m.material.opacity = it.opacity; }); } };
}
