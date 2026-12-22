// Một cảnh thật của cột trái LD01. Chỉ đọc chuyển động do Choreographer tính.
import * as THREE from 'three';
import { sqToVec, smooth, seg, clamp } from './util.js';
import { UNIT_NAMES, SIDES } from './units.js';

function baseRing(scene, victim) {
  const geometry = new THREE.RingGeometry(0.31, 0.36, 64);
  const material = new THREE.MeshBasicMaterial({
    color: victim ? 0xa7edff : 0xffce46, transparent: true, depthWrite: false, toneMapped: false,
  });
  const ring = new THREE.Mesh(geometry, material);
  ring.rotation.x = -Math.PI / 2;
  scene.add(ring);
  return ring;
}

export class MoveFocus {
  constructor(ep, units, scene, fx) {
    const [e] = ep.events;
    if (ep.events.length !== 1 || e.kind !== 'move' || e.variation || e.t0 !== 0)
      throw new Error('MoveFocus requires one mainline move starting at frame zero');
    this.event = e;
    this.mover = units[e.id];
    this.victim = units[e.victim];
    this.from = sqToVec(e.from);
    this.to = sqToVec(e.to);
    // Nhìn ngang theo chặng cuối để thấy cả hai quân lúc Mã rẽ vào ô đích.
    const dir = this.to.clone().sub(sqToVec(e.path.at(-2))).normalize();
    this.dir = dir;
    this.eye = new THREE.Vector3(-dir.z, 0.64, dir.x).normalize();
    // Giữ cố định nhóm quân che ống kính trong cả cảnh, tránh chớp tắt
    // khi máy tiến vào. Không bao giờ lọc quân làm ngòi cho Pháo.
    this.blockers = [];
    const path = e.path.map(sq => sqToVec(sq));
    const away = new THREE.Vector3(dir.z, 0, -dir.x);
    for (const u of ep.units) {
      if (!u.square || [e.id, e.victim, e.screenId].includes(u.id)) continue;
      const pos = sqToVec(u.square);
      if (path.some(q => {
        const offset = pos.clone().sub(q);
        const depth = offset.dot(away);
        return Math.abs(offset.dot(dir)) < 0.87 && depth >= -2 && depth < 1.1;
      })) this.blockers.push(units[u.id].object);
    }
    this.rings = [baseRing(scene, false), ...(this.victim ? [baseRing(scene, true)] : [])];
    for (const u of Object.values(units)) {
      if (u === this.mover || u === this.victim) continue;
      for (const m of Object.values(u.materials)) m.color.multiplyScalar(0.42);
      u.materials.glow.emissiveIntensity *= 0.2;
    }
    // Giữ đường đạn và vòng chạm đất, bỏ quầng trắng ngay trên thân quân.
    fx.events = fx.events.filter(f => f.kind !== 'flash' && f.kind !== 'ring');
    fx.sizeScale = 0.55;
    this.canvas = document.createElement('canvas');
    this.canvas.width = ep.width;
    this.canvas.height = ep.height;
  }

  frame(camera, t) {
    const { event: e, mover, victim, from, to } = this;
    for (const obj of this.blockers) obj.visible = false;
    const cannon = victim && e.type === 'c';
    const dt = t - e.tHit;
    const arrive = smooth(seg(t, e.t0, e.tHit));
    const settle = smooth(seg(dt, 1.3, 1.95));
    // Pháo giữ cả ngòi lẫn hai đầu đường đạn. Chỉ chuyển cảnh khi Pháo
    // đã rời ô cũ và bắt đầu hiện lên ở đích (redeploy trong choreo6).
    const span = from.distanceTo(to);
    const target = from.clone().lerp(to, 0.5);
    let width;
    if (cannon && mover.object.position.distanceToSquared(to) > 0.01) {
      width = span + 1.78;
      target.y = 0.77;
    } else if (victim && !cannon) {
      // Giữ góc máy và khoảng cách ổn định trong suốt đòn đánh.
      const end = to.clone().addScaledVector(this.dir, -0.30 * (1 - settle));
      target.lerp(end, smooth(seg(dt, -0.35, 0.08)));
      width = Math.max(2.05, span + 1.55);
      target.y = 0.43;
    } else {
      // Bám theo đường đi, chừa khoảng trống trước mặt khi đi xa.
      const lead = Math.min(span / 2, 0.49) * (1 - arrive);
      target.copy(mover.object.position).addScaledVector(this.dir, lead);
      target.y = 0.41;
      width = e.type === 'p' ? 2.05 : 2.48;
    }
    const push = victim ? 1 - 0.085 * smooth(seg(dt, -0.36, 0.22)) * (1 - settle) : 1;
    camera.fov = 33;
    const distance = width * push / (2 * camera.aspect * Math.tan(camera.fov * Math.PI / 360));
    camera.position.copy(target).addScaledVector(this.eye, distance);
    camera.lookAt(target);
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld(true);
    this.rings.forEach((ring, i) => {
      const unit = i ? victim : mover;
      ring.position.copy(unit.object.position).setY(0.08);
      ring.material.opacity = unit.getOpacity() * (i ? 1 - settle : 1);
    });
    return { target };
  }

  label(source, camera, t) {
    const g = this.canvas.getContext('2d');
    const { width: w, height: h } = this.canvas;
    g.drawImage(source, 0, 0);
    // Biển quân dùng màu cờ của từng phe, không in trước kết quả.
    const tag = (unit, lost) => {
      const p = unit.object.position.clone().setY(unit.height).project(camera);
      const x = (1 + p.x) * w / 2;
      const y = clamp((1 - p.y) * h / 2 - 57, 44, 151);
      g.save();
      g.globalAlpha = unit.getOpacity() * (lost ? 1 - smooth(seg(t - this.event.tHit, 1.05, 1.37)) : 1);
      // Ghi cả phe ("Tốt Đỏ" / "Tốt Đen"): hai quân cùng loại không còn hai biển giống hệt nhau.
      const text = `${UNIT_NAMES[unit.type].vi} ${unit.side === 'r' ? 'Đỏ' : 'Đen'}`;
      // Hai biển không được chồng nhau ngay cả khi hai đế chạm nhau.
      const paired = this.victim ? 1 - smooth(seg(t - this.event.tHit, 1.35, 1.68)) : 0;
      const left = lost ? w / 2 + 8 : 9;
      const right = lost ? w - 9 : THREE.MathUtils.lerp(w - 9, w / 2 - 8, paired);
      // Cỡ chữ co lại cho vừa nửa khung khi có quân bị bắt (tối thiểu 34 px).
      let size = 49;
      g.font = `bold ${size}px "Noto Sans", sans-serif`;
      while (size > 34 && g.measureText(text).width + 30 > (lost ? w - 9 - (w / 2 + 8) : (this.victim ? w / 2 - 17 : w - 18))) {
        size -= 1;
        g.font = `bold ${size}px "Noto Sans", sans-serif`;
      }
      const half = g.measureText(text).width / 2 + 15;
      const cx = clamp(x, left + half, right - half);
      const edge = lost ? '#a7edff' : '#ffce46';
      g.translate(cx, y);
      g.fillStyle = SIDES[unit.side].glyph.bg;
      g.strokeStyle = edge;
      g.lineWidth = 5;
      g.beginPath();
      g.roundRect(-half, -34, half * 2, 68, 10);
      g.fill(); g.stroke();
      g.fillStyle = edge;
      g.beginPath();
      g.moveTo(-14, 34); g.lineTo(14, 34); g.lineTo(x - cx, 51); g.fill();
      g.fillStyle = '#fff6dc';
      g.textAlign = 'center';
      g.fillText(text, 0, Math.round(size * 0.37));
      if (lost && t >= this.event.tHit) {
        g.lineWidth = 7;
        g.beginPath();
        g.moveTo(-half + 4, 29); g.lineTo(half - 4, -29); g.stroke();
      }
      g.restore();
    };
    if (this.victim?.object.visible) tag(this.victim, true);
    if (this.mover.object.visible) tag(this.mover, false);
    return this.canvas;
  }
}
