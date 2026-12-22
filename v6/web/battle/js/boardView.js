// Góc nhìn "bàn cờ vua" cho ô 3D bên trái: máy đặt cao, đứng yên, thấy trọn bàn 9x10 trong mọi nước.
// Quân, biên đạo và nhịp va chạm giữ nguyên của V6; mô-đun này chỉ đặt máy quay, vệt đường đi và biển tên.
// Hàm thuần của t, không đọc đồng hồ, không Math.random.
import * as THREE from 'three';
import { sqToVec, smooth, seg, clamp } from './util.js';
import { UNIT_NAMES, SIDES } from './units.js';

const VANG = 0xffd83a;
const phang = (color, opacity = 1) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false, toneMapped: false, fog: false });

export class BoardView {
  constructor(ep, units, scene, fx, opts = {}) {
    this.ep = ep; this.units = units;
    this.elev = opts.elev ?? 55; this.fov = opts.fov ?? 28; this.scale = opts.scale ?? 1.24; this.push = opts.push ?? 1;
    const moves = ep.events.filter(e => e.kind === 'move');
    if (moves.length > 1 || moves.some(e => e.variation)) throw new Error('BoardView chỉ nhận một nước của ván thật mỗi đoạn');
    this.event = moves[0] || null;
    // phe Đen vốn rất tối: nâng nhẹ để vẫn thấy giáp và áo khi nhìn từ trên cao
    for (const u of ep.units) if (u.side === 'b') for (const k of ['primary', 'cloth', 'cape', 'lacquer', 'hide', 'wood', 'dark']) { const m = units[u.id].materials[k]; if (m) m.color.lerp(new THREE.Color(k === 'hide' ? 0x8a7c74 : k === 'wood' ? 0x9a7a58 : 0x5f86e8), k === 'cloth' || k === 'cape' ? 0.32 : 0.2); }
    // đế quân: đĩa màu phe nằm sát sân, để phe nào đứng đâu nhìn một cái là biết
    for (const u of ep.units) {
      const ch = units[u.id];
      ch.holder.scale.multiplyScalar(this.scale);
      const de = new THREE.Mesh(new THREE.CircleGeometry(0.43, 40), phang(u.side === 'r' ? 0xd8281a : 0x1f49d8, 0.95));
      const vien = new THREE.Mesh(new THREE.RingGeometry(0.4, 0.455, 48), phang(u.side === 'r' ? 0xffd27a : 0xd6ecff, 1));
      for (const [m, y, o] of [[de, 0.02, 2], [vien, 0.024, 3]]) { m.rotation.x = -Math.PI / 2; m.position.y = y; m.renderOrder = o; ch.object.add(m); }
      ch.deBan = [de, vien];
    }
    fx.events = fx.events.filter(f => f.kind !== 'flash');
    if (this.event) {
      const e = this.event; this.pts = e.path.map(q => sqToVec(q));
      this.vet = new THREE.Group(); this.manh = [];
      for (let i = 1; i < this.pts.length; i++) {
        const a = this.pts[i - 1], b = this.pts[i], L = a.distanceTo(b);
        const hop = new THREE.Group(); hop.position.copy(a).setY(0.03); hop.rotation.y = Math.atan2(b.x - a.x, b.z - a.z);
        const nen = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 1).rotateX(-Math.PI / 2).translate(0, 0, 0.5), phang(0x3a2400, 0.55));
        const lop = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 1).rotateX(-Math.PI / 2).translate(0, 0.004, 0.5), phang(VANG, 0.95));
        nen.renderOrder = 4; lop.renderOrder = 5; hop.add(nen, lop); this.vet.add(hop); this.manh.push({ hop, L });
      }
      const o = (r0, r1, op) => { const m = new THREE.Mesh(new THREE.RingGeometry(r0, r1, 56), phang(VANG, op)); m.rotation.x = -Math.PI / 2; m.renderOrder = 6; return m; };
      this.goc = o(0.0, 0.17, 0.95); this.goc.position.copy(this.pts[0]).setY(0.036);
      this.dich = o(0.46, 0.57, 1); this.dich.position.copy(this.pts.at(-1)).setY(0.04);
      scene.add(this.vet, this.goc, this.dich);
      if (e.check) {
        const vua = ep.units.find(u => u.type === 'k' && u.side !== e.side);
        this.chieu = new THREE.Mesh(new THREE.RingGeometry(0.5, 0.63, 56), phang(0xff2a1a, 1));
        this.chieu.rotation.x = -Math.PI / 2; this.chieu.position.y = 0.045; this.chieu.renderOrder = 7;
        units[vua.id].object.add(this.chieu); this.oVua = sqToVec(vua.square);
      }
    }
    this.canvas = document.createElement('canvas'); this.canvas.width = ep.width; this.canvas.height = ep.height;
  }

  // Tự lùi máy tới khi trọn bàn cùng quân ở hàng xa nằm trong khung.
  frame(camera, t) {
    const el = this.elev * Math.PI / 180, dir = new THREE.Vector3(0, Math.sin(el), Math.cos(el));
    if (!this.pose) {
      camera.fov = this.fov; camera.updateProjectionMatrix();
      const goc = [[-4.5, 0, 4.98], [4.5, 0, 4.98], [-4.5, 0, -4.9], [4.5, 0, -4.9]].map(q => new THREE.Vector3(...q));
      let d = 14, cz = 0;
      for (let it = 0; it < 80; it++) {
        const tg = new THREE.Vector3(0, 0, cz);
        camera.position.copy(tg).addScaledVector(dir, d); camera.lookAt(tg); camera.updateMatrixWorld(true);
        let x = 0, lo = 9, hi = -9;
        for (const q of goc) { const n = q.clone().project(camera); x = Math.max(x, Math.abs(n.x)); lo = Math.min(lo, n.y); hi = Math.max(hi, n.y); }
        cz -= (lo + 0.965) * 1.6;                                 // mép bàn phía Đỏ sát đáy khung, phần trên dành cho doanh trại
        d *= 1 + (Math.max(x / 0.992, (hi + 0.965) / 1.8) - 1) * 0.5;
      }
      this.pose = { d, tg: new THREE.Vector3(0, 0, cz) };
    }
    const e = this.event;
    if (e && e.victim && this.muc === undefined) {               // tiến gần bao nhiêu tùy nước: ô đi, ô đến và Tướng bị chiếu luôn nằm trong khung
      this.muc = 0; const can = this.oVua ? [...this.pts, this.oVua] : this.pts;
      for (let k = this.push; k > 0.05; k -= 0.05) {
        this.dat(camera, dir, k);
        if (can.every(q => [0, 1].every(y => { const n = q.clone().setY(y).project(camera); return Math.abs(n.x) < 0.88 && Math.abs(n.y) < 0.88; }))) { this.muc = k; break; }
      }
    }
    let k = 0;
    if (e && e.victim) {                                         // ăn quân: tiến nhẹ vào chỗ giao chiến rồi lùi về, không cắt cảnh
      const ve = Math.min(e.tHit + 2.4, this.ep.duration - 0.1), lui = ve - 0.9;   // về toàn bàn trước khung cuối: khung đó được giữ tới nước sau
      if (lui >= e.tHit + 0.4) k = this.muc * smooth(seg(t, e.tHit - 0.45, e.tHit + 0.15)) * (1 - smooth(seg(t, lui, ve)));
    }
    const tg = this.dat(camera, dir, k);
    if (e) {
      const u = seg(t, e.t0, e.tHit), tong = this.manh.reduce((s, m) => s + m.L, 0); let con = tong * smooth(u);
      for (const m of this.manh) { const l = clamp(con, 0, m.L); m.hop.visible = l > 0.01; m.hop.scale.z = Math.max(l, 0.01); con -= m.L; }
      this.goc.visible = t >= e.t0; this.dich.visible = t >= e.tHit;
      const nhip = 1 + 0.16 * Math.exp(-3 * Math.max(0, t - e.tHit)); this.dich.scale.setScalar(nhip);
      if (this.chieu) { this.chieu.visible = t >= e.tHit; this.chieu.scale.setScalar(1 + 0.07 * Math.sin((t - e.tHit) * Math.PI * 3)); }
    }
    for (const u of this.ep.units) { const ch = this.units[u.id], op = ch.getOpacity(); ch.deBan[0].material.opacity = 0.95 * op; ch.deBan[1].material.opacity = op; }
    return { target: tg };
  }

  // Đặt máy ở góc toàn bàn (k = 0) hoặc tiến về ô đến (k tới 1).
  dat(camera, dir, k) {
    let { d, tg } = this.pose;
    if (k > 0) {
      const m = this.pts.at(-1).clone().setY(0.35); m.x = clamp(m.x, -2.6, 2.6); m.z = clamp(m.z, -3.4, 3.0);
      tg = tg.clone().lerp(m, 0.62 * k); d *= 1 - 0.36 * k;
    }
    camera.position.copy(tg).addScaledVector(dir, d); camera.lookAt(tg); camera.updateMatrixWorld(true);
    return tg;
  }

  // Biển tên nhỏ trên quân vừa đi và quân bị ăn.
  label(source, camera, t) {
    const g = this.canvas.getContext('2d'), { width: w, height: h } = this.canvas; g.drawImage(source, 0, 0);
    const e = this.event; if (!e) return this.canvas;
    const k = w / 504, muc = [];
    const them = (unit, mat) => {
      const op = unit.getOpacity() * (mat ? 1 - smooth(seg(t, e.tHit + 0.7, e.tHit + 1.1)) : 1);
      if (!unit.object.visible || op < 0.02) return;
      const p = unit.object.position.clone().setY(unit.height * this.scale).project(camera);
      const text = `${UNIT_NAMES[unit.type].vi} ${unit.side === 'r' ? 'Đỏ' : 'Đen'}`;
      g.font = `bold ${26 * k}px "Noto Sans", sans-serif`; const half = g.measureText(text).width / 2 + 10 * k, x = (1 + p.x) * w / 2;
      muc.push({ unit, mat, op, text, half, x, cx: clamp(x, half + 4, w - half - 4), y: Math.max(24 * k, (1 - p.y) * h / 2 - 30 * k) });
    };
    if (e.victim) them(this.units[e.victim], true);
    them(this.units[e.id], false);
    if (muc.length === 2) {
      const [a, b] = muc, can = a.half + b.half + 8 * k;
      if (Math.abs(a.cx - b.cx) < can && Math.abs(a.y - b.y) < 42 * k) {
        const trai = a.x < b.x - 1 || (Math.abs(a.x - b.x) <= 1 && a.x > w / 2) ? a : b, phai = trai === a ? b : a;
        const giua = clamp((a.x + b.x) / 2, 2 * trai.half + 8 * k, w - 2 * phai.half - 8 * k);
        trai.cx = giua - trai.half - 4 * k; phai.cx = giua + phai.half + 4 * k; a.y = b.y = Math.min(a.y, b.y);
      }
    }
    for (const q of muc) {
      const vien = q.mat ? '#d6ecff' : '#ffd83a';
      g.save(); g.globalAlpha = q.op; g.translate(q.cx, q.y); g.fillStyle = SIDES[q.unit.side].glyph.bg; g.strokeStyle = vien; g.lineWidth = 3 * k;
      g.beginPath(); g.roundRect(-q.half, -18 * k, q.half * 2, 36 * k, 7 * k); g.fill(); g.stroke();
      const mx = clamp(q.x - q.cx, -q.half + 10 * k, q.half - 10 * k);
      g.beginPath(); g.fillStyle = vien; g.moveTo(mx - 8 * k, 18 * k); g.lineTo(mx + 8 * k, 18 * k); g.lineTo(q.x - q.cx, 29 * k); g.fill();
      g.font = `bold ${26 * k}px "Noto Sans", sans-serif`; g.fillStyle = '#fff6dc'; g.textAlign = 'center'; g.fillText(q.text, 0, 9.5 * k);
      if (q.mat && t >= e.tHit) { g.strokeStyle = vien; g.lineWidth = 4 * k; g.beginPath(); g.moveTo(-q.half + 3, 15 * k); g.lineTo(q.half - 3, -15 * k); g.stroke(); }
      g.restore();
    }
    return this.canvas;
  }
}
