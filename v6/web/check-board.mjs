// Kiểm góc quay "bàn cờ vua" của cột trái (boardView.js), không dựng phim. Chạy từ gốc repo:
// node v6/web/check-board.mjs out/v6/LD01_L*_ban1.ep.json
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from 'three';
import { Choreographer } from './battle/js/choreo6.js';
import { BoardView } from './battle/js/boardView.js';
import { UNIT_HEIGHT } from './battle/js/units.js';
import { FILES, sqToVec } from './battle/js/util.js';

const files = process.argv.slice(2);
assert(files.length, 'Cần ít nhất một tệp episode của cột trái');
globalThis.document = { createElement: () => ({}) }; // Không vẽ biển tên ở bước này.
const trong = (camera, v, lim = 1) => { const p = v.clone().project(camera); return Math.abs(p.x) < lim && Math.abs(p.y) < lim && p.z < 1; };
let frames = 0, moves = 0, captures = 0, tight = 0, toanBan = null;
for (const file of files) {
  const ep = JSON.parse(fs.readFileSync(file, 'utf8'));
  assert.equal(ep.boardView, true, file);
  const [e] = ep.events;
  const camera = new THREE.PerspectiveCamera(28, ep.width / ep.height, 0.05, 400);
  const units = Object.fromEntries(ep.units.map(u => [u.id, {
    ...u, object: new THREE.Object3D(), holder: new THREE.Object3D(), height: UNIT_HEIGHT[u.type], materials: {}, op: 1, getOpacity() { return this.op; },
  }]));
  const fx = { events: [], add(kind) { this.events.push({ kind }); } };
  const choreo = new Choreographer(ep, units, fx);
  const view = new BoardView(ep, units, new THREE.Scene(), fx);
  // Trọn 90 giao điểm và đầu mọi quân ở hàng xa nằm trong khung ở góc toàn bàn; mọi tập, mọi nước dùng đúng một góc.
  const tron = (nhan) => {
    for (const f of FILES) for (let r = 0; r < 10; r++) assert(trong(camera, sqToVec(f + r)), `${file} ${nhan}: ${f}${r} ngoài khung`);
    for (const f of FILES) assert(trong(camera, sqToVec(f + '9', 1.18 * view.scale)), `${file} ${nhan}: đầu quân ở ${f}9 bị cắt`);
    const p = camera.position.toArray().map(v => +v.toFixed(4)).join();
    toanBan ??= p; assert.equal(p, toanBan, `${file} ${nhan}: lệch góc toàn bàn`);
  };
  const end = (ep.f1 - ep.f0 - 1) / ep.fps;
  view.frame(camera, 0); tron('khung đầu');
  if (e) {
    moves++; if (e.victim) captures++;
    assert.equal(choreo.probe.length, e.victim ? 2 : 1);
    for (const hit of choreo.probe) assert.equal(ep.f0 + Math.round((hit.tImpact ?? hit.tArrive) * ep.fps), e.hit_frame, file);
    for (let f = ep.f0; f < ep.f1; f++) {
      const t = (f - ep.f0) / ep.fps;
      for (const id of [e.id, e.victim].filter(Boolean)) { const st = choreo.stateAt(id, t); units[id].object.position.copy(st.p); units[id].object.visible = st.op > 0.01; units[id].op = st.op; }
      view.frame(camera, t);
      for (const id of [e.id, e.victim].filter(Boolean)) {
        const u = units[id]; if (u.op <= 0.01) continue;
        assert(trong(camera, u.object.position), `${file} khung ${f}: ${id} ngoài khung`);
      }
      if (e.check) assert(trong(camera, view.oVua), `${file} khung ${f}: Tướng bị chiếu ngoài khung`);
      if (t < e.tHit) assert.equal(view.dich.visible, false, file);   // không lộ ô đích trước khi quân tới
      frames++;
    }
    if (e.victim && camera.position.distanceTo(new THREE.Vector3(...toanBan.split(',').map(Number))) > 1e-3) tight++;
    assert(units[e.id].object.position.distanceTo(sqToVec(e.to)) < 1e-6, file);
  }
  view.frame(camera, end); tron('khung cuối');                       // khung cuối được giữ tới nước sau, nên phải là toàn bàn
}
assert.equal(tight, 0);
console.log(JSON.stringify({ files: files.length, moves, captures, frames }));
