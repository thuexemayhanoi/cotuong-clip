// Kiểm hình học và đồng bộ, không dựng phim. Chạy từ gốc repo sau khi có JSON cảnh:
// node v6/web/check-focus.mjs out/v6/LD01_L*_focus1.ep.json
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from 'three';
import { Choreographer } from './battle/js/choreo6.js';
import { MoveFocus } from './battle/js/moveFocus.js';
import { UNIT_HEIGHT } from './battle/js/units.js';
import { sqToVec } from './battle/js/util.js';

const files = process.argv.slice(2);
assert(files.length, 'Cần ít nhất một tệp episode của cột trái');
globalThis.document = { createElement: () => ({}) }; // Không vẽ biển quân ở bước này.
let frames = 0, captures = 0;
for (const file of files) {
  const ep = JSON.parse(fs.readFileSync(file, 'utf8'));
  assert.equal(ep.focusMove, true);
  const [e] = ep.events;
  const camera = new THREE.PerspectiveCamera(33, ep.width / ep.height, 0.05, 400);
  const units = Object.fromEntries(ep.units.map(u => [u.id, {
    ...u, object: new THREE.Object3D(), height: UNIT_HEIGHT[u.type],
    materials: { glow: new THREE.MeshStandardMaterial() }, getOpacity() { return this.op; },
  }]));
  const fx = { events: [], add(kind) { this.events.push({ kind }); } };
  const choreo = new Choreographer(ep, units, fx);
  const focus = new MoveFocus(ep, units, new THREE.Scene(), fx);
  assert.equal(choreo.probe.length, e.victim ? 2 : 1);
  for (const hit of choreo.probe) {
    assert.equal(ep.f0 + Math.round((hit.tImpact ?? hit.tArrive) * ep.fps), e.hit_frame, file);
  }
  assert(!fx.events.some(f => ['flash', 'ring'].includes(f.kind)));
  if (e.victim) captures++;
  if (e.screenId) assert(!focus.blockers.includes(units[e.screenId].object));
  for (let f = ep.f0; f < ep.f1; f++) {
    const t = (f - ep.f0) / ep.fps;
    for (const id of [e.id, e.victim].filter(Boolean)) {
      const u = units[id], st = choreo.stateAt(id, t);
      u.object.position.copy(st.p);
      u.object.visible = st.op > 0.01;
      u.op = st.op;
    }
    focus.frame(camera, t);
    for (const u of [focus.mover, focus.victim]) {
      if (!u || u.op <= 0.01) continue;
      assert(u.object.visible, file);
      for (const y of [0, u.height]) {
        const p = u.object.position.clone().setY(y).project(camera);
        assert(Math.abs(p.x) < 1 && Math.abs(p.y) < 1 && Math.abs(p.z) < 1, file + ' frame ' + f);
      }
    }
    frames++;
  }
  assert(focus.mover.object.position.distanceTo(sqToVec(e.to)) < 1e-6, file);
  assert(!focus.victim?.object.visible, file);
}
console.log({ moves: files.length, captures, frames });
