// Kiểm góc quay "bàn cờ vua" của cột trái (boardView.js), không dựng phim. Chạy từ gốc repo:
// node v6/web/check-board.mjs out/v6/LD01_L*_ban2.ep.json
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from 'three';
import { Choreographer } from './battle/js/choreo6.js';
import { BoardView } from './battle/js/boardView.js';
import { BAN, XOAY, TU_THE } from './battle/js/boardUnits.js';
import { DE_CAO } from './battle/js/boardView.js';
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
    ...u, object: new THREE.Object3D(), holder: new THREE.Object3D(), height: BAN.height[u.type], materials: {}, op: 1, getOpacity() { return this.op; },
  }]));
  const fx = { events: [], add(kind) { this.events.push({ kind }); } };
  const choreo = new Choreographer(ep, units, fx);
  const view = new BoardView(ep, units, new THREE.Scene(), fx);
  // Trọn 90 giao điểm và đầu mọi quân ở hàng xa nằm trong khung ở góc toàn bàn; mọi tập, mọi nước dùng đúng một góc.
  const tron = (nhan) => {
    for (const f of FILES) for (let r = 0; r < 10; r++) assert(trong(camera, sqToVec(f + r)), `${file} ${nhan}: ${f}${r} ngoài khung`);
    for (const f of FILES) assert(trong(camera, sqToVec(f + '9', DE_CAO + Math.max(...Object.values(BAN.height)))), `${file} ${nhan}: đầu quân ở ${f}9 bị cắt`);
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
      const w = view.dungYen(e.id, t); assert(w >= 0 && w <= 1, file);
      if (t > e.t0 + 0.2 && t < e.tHit) assert.equal(w, 0, `${file} khung ${f}: quân đang đi phải nhìn theo hướng đi`);
      if (t < e.tHit) assert.equal(view.dich.visible, false, file);   // không lộ ô đích trước khi quân tới
      frames++;
    }
    if (e.victim && camera.position.distanceTo(new THREE.Vector3(...toanBan.split(',').map(Number))) > 1e-3) tight++;
    assert(units[e.id].object.position.distanceTo(sqToVec(e.to)) < 1e-6, file);
  }
  if (e) assert(view.dungYen(e.id, end) > 0.999, `${file}: khung cuối quân phải về thế đứng để nối nước sau`);
  view.frame(camera, end); tron('khung cuối');                       // khung cuối được giữ tới nước sau, nên phải là toàn bàn
}
assert.equal(tight, 0);
// Bộ quân của góc bàn cờ: đủ bảy loại hai phe, dựng được, đứng gọn trên một ô và chỉ dùng tên xương có thật.
{
  const g2 = new Proxy({}, { get: () => () => ({ addColorStop() {} }), set: () => true });
  globalThis.document = { createElement: () => ({ getContext: () => new Proxy({}, { get: (_, k) => k === 'createImageData' || k === 'getImageData' ? (w, h) => ({ data: new Uint8ClampedArray((h ?? w) * w * 4) }) : g2[k], set: () => true }) }) };
  const { buildUnit, UNIT_TYPES } = await import('./battle/js/units.js');
  for (const side of ['r', 'b']) for (const type of UNIT_TYPES) {
    const u = buildUnit(type, side, { style: BAN }), nhan = side + type; u.object.updateMatrixWorld(true); u.skeleton.update();
    const b = new THREE.Box3().setFromObject(u.object, true); if (process.env.IN) console.error(nhan, b.min.toArray().map(v => +v.toFixed(2)), b.max.toArray().map(v => +v.toFixed(2)));
    assert(u.stats[0].triangles > 1000, nhan);
    for (const n of [...Object.keys(TU_THE[type]?.rot || {}), ...Object.keys(TU_THE[type]?.off || {}), ...Object.keys(BAN.bones[type] || {})]) assert(u.bones[n], `${nhan}: thiếu xương ${n}`);
    assert(Number.isFinite(b.max.y) && b.max.y > 0.6 && b.max.y < 2.1, `${nhan}: cao ${b.max.y}`);
    assert(XOAY[side][type] >= 0 && XOAY[side][type] <= 80, nhan);
  }
}
console.log(JSON.stringify({ files: files.length, moves, captures, frames }));
