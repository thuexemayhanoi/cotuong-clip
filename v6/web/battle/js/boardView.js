// Góc nhìn "bàn cờ vua" cho ô 3D bên trái: máy đặt cao, đứng yên, thấy trọn bàn 9x10 trong mọi nước.
// Quân, biên đạo và nhịp va chạm giữ nguyên của V6; mô-đun này chỉ đặt máy quay, vệt đường đi và biển tên.
// Hàm thuần của t, không đọc đồng hồ, không Math.random.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { sqToVec, smooth, seg, clamp, FILES } from './util.js';
import { UNIT_NAMES, SIDES } from './units.js';
import { XOAY, TU_THE, anhChu } from './boardUnits.js';

const VANG = 0xffd83a;
const phang = (color, opacity = 1) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false, toneMapped: false, fog: false });

const _q = new THREE.Quaternion();

// Đế tượng tròn hai bậc, khối thật có bóng: màu phe, viền vàng (Đỏ) hoặc bạc (Đen); đế Tướng cao hơn một bậc.
export const DE_CAO = 0.14;
const DE = {};
function deQuan(side, type) {
  const vua = type === 'k', key = vua ? 'k' : '';
  const g = (DE[key] ||= {
    than: new THREE.LatheGeometry([[0, 0], [0.42, 0], [0.42, 0.05], [0.4, 0.065], [0.365, 0.068], [0.35, 0.125], [0.33, DE_CAO], [0, DE_CAO]].map(([r, y]) => new THREE.Vector2(r, y)), 40),
    vien: mergeGeometries([[0.408, 0.057, vua ? 0.03 : 0.022], [0.34, 0.134, vua ? 0.03 : 0.02]].map(([r, y, k]) => new THREE.TorusGeometry(r, k, 6, 40).rotateX(Math.PI / 2).translate(0, y, 0))),
  });
  const mat = (color, metalness = 0) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness, envMapIntensity: 0.3 });
  const than = new THREE.Mesh(g.than, vua ? mat(side === 'r' ? 0xa06d1c : 0x7c8aa3, 0.1) : mat(side === 'r' ? 0x7f130b : 0x142c7a));
  const vien = new THREE.Mesh(g.vien, mat(side === 'r' ? 0xb5832c : 0x8390a6, 0.1));
  than.castShadow = true; than.receiveShadow = vien.receiveShadow = true;
  return [than, vien];
}

// Bảng chữ trước đế, luôn ngửa mặt về máy quay kể cả lúc quân đi.
function bangChu(side, type) {
  const c = document.createElement('canvas'); if (!c.getContext) return null;
  const nhom = new THREE.Group(), dat = new THREE.Group(); nhom.add(dat); dat.position.set(0, 0.2, 0.44); dat.rotation.x = -0.78;
  const vien = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.5, 0.05), new THREE.MeshStandardMaterial({ color: side === 'r' ? 0xc4933a : 0x94a1b8, roughness: 0.85, metalness: 0 }));
  const chu = new THREE.Mesh(new THREE.PlaneGeometry(0.49, 0.43).translate(0, 0, 0.034), new THREE.MeshBasicMaterial({ map: anhChu(type, side), toneMapped: false, fog: false }));
  vien.castShadow = true; dat.add(vien, chu);
  for (const m of [vien, chu]) { m.material.depthTest = false; m.material.transparent = true; m.renderOrder = 8; }   // vẽ sau cùng, xa trước gần sau: quân đứng sát phía trước không che mất chữ
  nhom.userData.mat = [vien, chu];
  return nhom;
}

// 楚河 漢界 nằm trên mặt sông, đọc từ phía người xem
function chuSong(scene) {
  const c = document.createElement('canvas'); if (!c.getContext) return; c.width = 1024; c.height = 96;
  const g = c.getContext('2d'); g.font = '900 80px "Noto Serif CJK TC",serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.lineWidth = 12; g.strokeStyle = '#0d2f3a'; g.fillStyle = '#fff3cf';
  [['楚', 176], ['河', 336], ['漢', 688], ['界', 848]].forEach(([s, x]) => { g.strokeText(s, x, 47); g.fillText(s, x, 47); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(8, 0.75).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false }));
  m.position.y = -0.03; m.renderOrder = 2; scene.add(m);
}

export class BoardView {
  constructor(ep, units, scene, fx, opts = {}) {
    this.ep = ep; this.units = units;
    this.elev = opts.elev ?? 55; this.fov = opts.fov ?? 14; this.push = opts.push ?? 1;
    const moves = ep.events.filter(e => e.kind === 'move');
    if (moves.length > 1 || moves.some(e => e.variation)) throw new Error('BoardView chỉ nhận một nước của ván thật mỗi đoạn');
    this.event = moves[0] || null;
    for (const u of ep.units) {
      const ch = units[u.id], do_ = u.side === 'r', x = FILES.indexOf(u.id[3] ?? u.square?.[0]);
      ch.holder.position.y = DE_CAO;
      ch.deBan = deQuan(u.side, u.type); ch.object.add(...ch.deBan);
      ch.bang = bangChu(u.side, u.type); if (ch.bang) { ch.object.add(ch.bang); ch.deBan.push(...ch.bang.userData.mat); }
      // quay nghiêng về phía giữa bàn để lộ dáng ngựa, voi, xe, pháo; tính theo cột xuất phát nên cả ván không đổi bên
      // lính cầm khiên (Sĩ, Tốt) luôn quay cho mặt khiên hướng về người xem
      ch.xoay = (do_ ? -1 : 1) * (x > 4 || 'ap'.includes(u.type) ? -1 : 1) * XOAY[u.side][u.type] * Math.PI / 180;
      ch.tam = (ch.style?.tam[u.type] || 0) * (ch.scale || 0);
      const T = TU_THE[u.type] || {};
      ch.the = Object.entries(T.rot || {}).map(([n, r]) => [n, new THREE.Quaternion().setFromEuler(new THREE.Euler(...r))]); ch.nhich = Object.entries(T.off || {});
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
    chuSong(scene);
    this.canvas = document.createElement('canvas'); this.canvas.width = ep.width; this.canvas.height = ep.height;
  }

  // Tự lùi máy tới khi trọn bàn cùng quân ở hàng xa nằm trong khung.
  frame(camera, t) {
    const el = this.elev * Math.PI / 180, dir = new THREE.Vector3(0, Math.sin(el), Math.cos(el));
    if (!this.pose) {
      camera.fov = this.fov; camera.near = 4; camera.updateProjectionMatrix();   // máy đứng xa: near lớn để mặt chữ sát bảng không bị sọc
      const goc = [[-4.68, 0, 4.98], [4.68, 0, 4.98], [-4.5, 0, -4.9], [4.5, 0, -4.9]].map(q => new THREE.Vector3(...q));
      let d = 14, cz = 0;
      for (let it = 0; it < 80; it++) {
        const tg = new THREE.Vector3(0, 0, cz);
        camera.position.copy(tg).addScaledVector(dir, d); camera.lookAt(tg); camera.updateMatrixWorld(true);
        let x = 0, lo = 9, hi = -9;
        for (const q of goc) { const n = q.clone().project(camera); x = Math.max(x, Math.abs(n.x)); lo = Math.min(lo, n.y); hi = Math.max(hi, n.y); }
        cz -= (lo + 0.95) * 1.6;                                 // mép bàn phía Đỏ sát đáy khung, phần trên dành cho doanh trại
        d *= 1 + (Math.max(x / 0.992, (hi + 0.95) / 1.8) - 1) * 0.5;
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
    for (const u of this.ep.units) {
      const ch = this.units[u.id], op = ch.getOpacity(), w = this.dungYen(u.id, t);
      for (const m of ch.deBan) { m.material.opacity = op; m.material.transparent = op < 1 || !m.material.depthTest; }
      const y = ch.xoay * w, c = ch.tam || 0;
      if (ch.bang) ch.bang.rotation.y = -ch.object.rotation.y;
      ch.holder.rotation.y = y; ch.holder.position.set(-Math.sin(y) * c, DE_CAO, -Math.cos(y) * c);
      if (!ch.bones || w <= 0) continue;
      for (const [n, q] of ch.the) ch.bones[n]?.quaternion.multiply(_q.identity().slerp(q, w));
      for (const [n, o] of ch.nhich) { const b = ch.bones[n]; b.position.x += o[0] * w; b.position.y += o[1] * w; b.position.z += o[2] * w; }
    }
    return { target: tg };
  }

  // 1 = đứng thế tượng (quay nghiêng), 0 = đang đi, đánh hoặc bị đánh. Khung cuối đoạn luôn về 1 để nối liền nước sau.
  dungYen(id, t) {
    const e = this.event; if (!e) return 1;
    if (id === e.victim) return 1 - smooth(seg(t, e.tHit - 0.3, e.tHit - 0.05));
    if (id !== e.id) return 1;
    const ve = Math.min(e.tHit + (e.victim ? 2.0 : 0.35), this.ep.duration - 0.6);
    return Math.max(1 - smooth(seg(t, e.t0 - 0.05, e.t0 + 0.2)), smooth(seg(t, ve, ve + 0.5)));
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
      const p = unit.object.position.clone().setY(unit.height + DE_CAO).project(camera);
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
