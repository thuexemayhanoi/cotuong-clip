import * as T from 'three'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { buildUnit, buildProjectile } from '/battle/js/units.js'
import { clipFor, blendPose, applyPose, samplePose, attackNames } from '/battle/js/clips6.js'
import { cue, clamp, ramp } from './motion.mjs'
import { field, overlay } from './valley.mjs'
import { reaction, trajectory } from './battle_quality.mjs'

import { closeup } from './closeup.mjs'
const detailed = window.detailed
const W = 560,
  H = 912,
  V = (...p) => new T.Vector3(...p)
const renderer = new T.WebGLRenderer({ alpha: true, antialias: false, preserveDrawingBuffer: true })
renderer.setSize(W, H)
renderer.toneMapping = T.ACESFilmicToneMapping
renderer.toneMappingExposure = 0.87
const output = document.createElement('canvas')
output.width = W
output.height = H
const g = output.getContext('2d', { alpha: false, willReadFrequently: true })
const camera = new T.PerspectiveCamera(36, W / H, 0.04, 60)
const scene = new T.Scene()
const env = new T.PMREMGenerator(renderer)
scene.environment = env.fromScene(new RoomEnvironment(), 0.08).texture
scene.environmentIntensity = 0.195
const key = new T.DirectionalLight(0xffe2bb, 2.3),
  rim = new T.DirectionalLight(0xffce7a, 4.4)
key.position.set(-4, 6, 4)
rim.position.set(3, 3, -4)
scene.add(key, rim, new T.HemisphereLight(0xd3eeff, 0xe1b28a, 0.78))
const pool = new Map()
const rock = buildProjectile('r')
scene.add(rock)
function actor(id, role) {
  const k = id.slice(0, 2) + role
  if (!pool.has(k)) {
    const u = buildUnit(id[1], id[0], { lods: false, cinema: detailed ? closeup : true })
    const red = id[0] === 'r'
    u.materials.cloth.color.set(red ? 0xc82311 : 0x123d88)
    u.materials.cape.color.set(red ? 0xad1010 : 0x142a60)
    u.materials.lacquer.color.set(red ? 0xc21c0b : 0x194c92)
    u.materials.primary.metalness = 0.76
    u.materials.skin.color.set(0xd59972)
    u.bones.head.scale.setScalar(1.09)
    if (detailed) {
      u.bones.head.scale.setScalar(1.135)
      u.rest.head.y -= 0.046
      u.bones.chest.scale.set(1.12, 1, 1.08)
      u.materials.primary.roughness = 0.48
      u.materials.primary.metalness = 0.62
      u.materials.hide.color.set(red ? 0x844224 : 0x382c32)
      u.materials.ele.color.set(0x75675e)
      u.materials.cloth.color.set(red ? 0xa6210c : 0x143c76)
    }
    scene.add(u.object)
    pool.set(k, u)
  }
  const u = pool.get(k)
  u.object.visible = true
  return u
}
function pose(u, name, t) {
  const clip = clipFor(u.type, name)
  return samplePose(clip, clip.duration * (clip.loop ? t : clamp(t)))
}
// Động học ngược trong mặt phẳng dọc, neo chân chống và nâng chân bước.
function plant(u, dist, weight) {
  if (!'kap'.includes(u.type) || weight <= 0) return
  const b = u.bones
  b.hips.position.y -= 0.047 * weight
  for (const side of ['L', 'R']) {
    const cycle = (dist / 0.91 + (side === 'L' ? 0 : 0.5)) % 1
    const lift = Math.max(0, -Math.sin(cycle * Math.PI * 2))
    const z = cycle < 0.5 ? 0.2275 - 0.91 * cycle : -0.2275 + 0.455 * ramp(cycle, 0.5, 1)
    const y = b.hips.position.y - 0.13 - 0.135 * lift
    const knee = Math.acos(T.MathUtils.clamp((y * y + z * z - 0.43 ** 2 - 0.44 ** 2) / (0.86 * 0.44), -1, 1))
    const hip = -Math.atan2(z, y) - Math.atan2(0.44 * Math.sin(knee), 0.43 + 0.44 * Math.cos(knee))
    for (const [part, angle] of [
      ['thigh', hip],
      ['shin', knee],
      ['foot', -hip - knee],
    ]) {
      const joint = b[part + '.' + side]
      joint.rotation.x += (angle - joint.rotation.x) * weight
    }
  }
}
const width = { k: 0.2, a: 0.2, p: 0.19, n: 0.47, b: 0.58, c: 0.48, r: 0.65 }
const project = (v) => {
  const p = v.clone().project(camera)
  return [((1 + p.x) * W) / 2, ((1 - p.y) * H) / 2]
}
const head = (u) => u.bones.head.getWorldPosition(V())
const mix = T.MathUtils.lerp
const reaches = new Map()
export function render(e, i, measureOnly = false) {
  // Lấy tầm với ở tư thế chạm một lần. Nội suy theo pha bước để bàn chân
  // không trượt lùi khi cổ tay xoay nhanh trong ba khung cuối.
  const c = cue(e, i),
    { cannon, age, frame, hit, flight, end, variant, replay } = c
  const armed = detailed && e.victim && 'kapn'.includes(e.type)
  const key = armed && JSON.stringify([e, replay])
  if (armed && !measureOnly && !reaches.has(key)) {
    reaches.set(key, render(e, replay ? hit + 31 + hit / 0.4 : hit, true))
  }
  for (const u of pool.values()) u.object.visible = false
  const a = actor(e.id, 0),
    b = e.victim && actor(e.victim, 1),
    s = e.screenId && actor(e.screenId, 2)
  const time = i / 30
  const act = attackNames(e.type)[variant],
    contact = clipFor(e.type, act).impact
  const wind = cannon ? hit * 0.375 : hit
  const phase =
    frame < wind ? (contact * frame) / wind : contact + (1 - contact) * ramp(frame, wind, wind + 21)
  const step = ramp(frame, 0, hit),
    stride = cannon ? 0 : step * ('nr'.includes(e.type) ? 0.82 : 0.43)
  let p = pose(a, 'idle', time * 0.43)
  const gait = 'nr'.includes(e.type) ? 'run' : 'walk'
  const walking = cannon ? 0 : ramp(frame, 0, 4) * (1 - ramp(age, -3, 7))
  p = blendPose(p, pose(a, gait, stride / (a.scale * ('nr'.includes(e.type) ? 2 : 0.91))), walking)
  if (b) p = blendPose(p, pose(a, act, phase), ramp(frame, 0, wind * 0.72) * (1 - ramp(age, 10, 26)))
  if (e.mate || e.check || !b) {
    const name = e.mate ? 'victory' : e.check ? 'alert' : ['ready', 'alert', 'block'][variant]
    p = blendPose(p, pose(a, name, (age - 8) / 39), ramp(age, 8, 30) * (e.mate ? 1 : 1 - ramp(age, 49, 90)))
  }
  applyPose(a, p)
  if ('pan'.includes(a.type)) {
    // Nghiêng cán thương ra xa mặt khi máy tiến vào.
    a.bones['hand.R'].rotation.z += 0.25 * (b ? end : 1)
  }
  plant(a, stride / a.scale, walking * (b ? 1 - ramp(frame, hit * 0.4, hit) : 1))
  a.bones.head.rotation.y += 0.13 * Math.sin(time * 2 + variant) - 0.14 * end
  a.bones['cape.2'].rotation.z += 0.09 * Math.sin(time * 5)
  for (const [k, j] of Object.entries(a.bones))
    if (k.startsWith('wheel.')) j.rotation.x = stride / a.scale / (e.type === 'c' ? 0.18 : 0.58)
  const turn = e.type === 'n' ? ramp(frame, hit * 0.32, hit * 0.63) : 1
  const reach = { p: 0.78, a: 0.76, k: 0.5, b: 0.65, n: 0.78, r: 0.9 }
  // Nếu vũ khí dài hơn biên bước chân, đặt hai người xa hơn ngay từ
  // khung đầu. Không để người cầm kích phải trượt lùi lúc ra đòn.
  const extension = armed && !measureOnly ? reaches.get(key) : 0
  const spacing = Math.abs(extension) > 0.23 ? -extension : 0
  const gap = b ? (cannon ? 2.18 : reach[a.type] + width[b.type] + spacing) : 0
  const dx = stride - (cannon ? 0 : 'nr'.includes(e.type) ? 0.82 : 0.43)
  const ax = -gap / 2 + dx
  a.object.position.set(ax, e.type === 'n' ? 0.1 * Math.sin(step * Math.PI) : 0, (turn - 1) * 0.35)
  a.object.rotation.y = (b ? 1.43 : 1.04) - (1 - turn) * 0.785
  if (b) {
    const guard = pose(b, 'block', frame / (hit * 1.35))
    const response = reaction(age)
    const fall = blendPose(pose(b, 'hit', age / 12), pose(b, 'defeat', age / 24), detailed ? response.fall : ramp(age, 3, 12))
    applyPose(b, blendPose(guard, fall, response.hit))
    b.object.rotation.y = -1.28
    b.object.position.set(gap / 2 + (detailed ? response.recoil : 0.11 * ramp(age, 0, 11)), 0, -0.045)
    b.object.visible = detailed ? response.visible : age < 26
    for (const m of Object.values(b.materials)) m.opacity = detailed ? response.opacity : 1 - ramp(age, 14, 26)
  }
  // Hướng vũ khí tới mặt trước của đối thủ trong sáu khung cuối.
  if (!detailed && b && 'kapn'.includes(a.type)) {
    const hand = a.bones['hand.R']
    const target = V(gap / 2 - width[b.type] * 0.62, 0.5, 0)
    const grip = hand.getWorldPosition(V())
    const dir = target.sub(grip).normalize()
    const aim = new T.Quaternion().setFromUnitVectors(V(0, 1, 0), dir)
    aim.premultiply(hand.parent.getWorldQuaternion(new T.Quaternion()).invert())
    hand.quaternion.slerp(aim, ramp(age, -6, 0) * (1 - ramp(age, 1, 9)))
  }
  rock.visible = !!s && flight > 0 && flight <= 1 && age <= 0
  if (s) {
    applyPose(s, pose(s, 'idle', time * 0.35))
    s.object.position.set(0, 0, -0.18)
    s.object.rotation.y = s.side === a.side ? 1.23 : -1.23
    s.object.visible = age < 21
    for (const m of Object.values(s.materials)) m.opacity = 1 - ramp(age, 9, 21)
    a.materials.stone.visible = frame <= wind
    rock.position.set(...trajectory(ax, gap / 2, flight))
    rock.rotation.x = flight * 11
    rock.scale.setScalar(1.42)
  }
  scene.updateMatrixWorld(true)
  let contactError = null
  let strike = null
  if (detailed) {
    const tension = ramp(age, -10, 0) * (1 - ramp(age, 1, 12))
    a.bones.neck.rotation.x += 0.21 * tension - 0.08 * end
    a.bones.chest.rotation.x += 0.035 * Math.sin(time * 4) - 0.09 * ramp(age, 1, 5) * (1 - ramp(age, 5, 15))
    if (b) b.bones.head.rotation.x += 0.12 * (1 - ramp(age, -6, 0)) - 0.26 * ramp(age, 0, 4)
    if (e.type === 'b') {
      a.bones['trunk.3'].rotation.x += 0.35 * Math.sin(time * 3.6)
      for (const k of ['ear.L', 'ear.R'])
        a.bones[k].rotation.y += (k === 'ear.L' ? 1 : -1) * (0.19 * Math.sin(time * 4.3) + 0.21 * tension)
    }
    if (e.type === 'r' || e.type === 'n') {
      for (const h of e.type === 'r' ? ['h1', 'h2'] : ['horse']) {
        const z = h === 'h1' ? 1 : 0
        a.bones[h + '.neck'].rotation.x += 0.13 * Math.sin(3.5 * time + z) - 0.21 * tension
        a.bones[h + '.head'].rotation.y += 0.095 * Math.sin(3 * time + z)
        a.bones[h + '.tail'].rotation.z += 0.19 * Math.sin(5.5 * time + z)
      }
    }
    if (armed) {
      // Chỉnh tầm với ở cuối bước lao. Đưa chính đầu lưỡi đến mặt phẳng đỡ.
      const hand = a.bones['hand.R'],
        tip = V(...a.anchors.weapon[1])
      const target = V(gap / 2 - width[b.type] * 0.62, 0.5, 0)
      const weight = ramp(age, -7, 0) * (1 - ramp(age, 1, 9))
      const local = () => hand.parent.worldToLocal(target.clone()).sub(hand.position)
      if (measureOnly) {
        // Giao điểm đầu tiên của trục tiến với mặt cầu có bán kính bằng chiều dài vũ khí.
        const origin = local()
        const axis = hand.parent
          .worldToLocal(target.clone().add(V(1, 0, 0)))
          .sub(hand.position)
          .sub(origin)
        const projection = origin.dot(axis)
        const determinant = projection ** 2 - axis.lengthSq() * (origin.lengthSq() - tip.lengthSq())
        return T.MathUtils.clamp(
          (projection - Math.sqrt(Math.max(0, determinant))) / axis.lengthSq(),
          -0.65,
          0.36,
        )
      }
      a.object.position.x += (extension + spacing) * step * (1 - ramp(age, 1, 16))
      const aim = new T.Quaternion().setFromUnitVectors(tip.normalize(), local().normalize())
      hand.quaternion.slerp(aim, weight)
      strike = hand.localToWorld(V(...a.anchors.weapon[1]))
      contactError = age === 0 ? strike.distanceTo(target) : null
    }
    scene.updateMatrixWorld(true)
  }
  const orbit = (variant - 1) * 0.26 + Math.sin(time * 0.88) * 0.22
  let yaw = mix(replay ? (cannon ? -0.21 : -0.39) : orbit * 0.53, (b ? 0.87 : 0.46) + orbit, end)
  let elevation = mix(replay ? 0.35 : 0.19 + 0.09 * variant, 0.085 + 0.06 * variant, end)
  const shoulder = detailed && replay && 'kap'.includes(e.type)
  if (detailed && replay) {
    const glide = ramp(frame, 0, 31)
    yaw = shoulder ? mix(-1.08, -0.68, glide) : cannon ? mix(-0.57, 0.39, glide) : mix(0.58, 0.19, glide)
    elevation = shoulder ? 0.132 + 0.08 * glide : cannon ? 0.35 + 0.07 * glide : 0.086 + 0.068 * glide
  }
  const focus = b ? mix(dx * 0.42 + (s ? 0.36 * (flight - 0.5) : 0), ax, end) : ax
  const aim = V(focus, mix(s ? 0.7 : 0.51, a.height * 0.54, end), 0)
  const portrait = { k: 2.25, a: 2.36, p: 2.15, r: 3.45, n: 2.98, b: 3.12, c: 3.6 }[a.type]
  const span = b ? gap + width[a.type] + width[b.type] + 0.06 - dx : 0
  let distance = mix(b ? Math.max(2.62, span * 2.42) / c.zoom : portrait * 1.14, portrait, end)
  if (detailed && b) {
    distance *= mix(shoulder ? 0.71 : replay ? (s ? 0.84 : 0.94) : 'bnr'.includes(e.type) ? 1 : 0.937, 1, end)
  }
  const direction = V(
    Math.sin(yaw) * Math.cos(elevation),
    Math.sin(elevation),
    Math.cos(yaw) * Math.cos(elevation),
  )
  const shake = b && age >= 0 ? 0.014 * Math.exp(-age * 0.27) * Math.sin(2.1 * age) : 0
  aim.y += shake
  // Bảo toàn đầu cả hai bên khi máy hạ thấp, rẽ hoặc vào cận cảnh.
  const active = [a, b, s].filter((u) => u?.object.visible)
  const points = active.flatMap((u) => [head(u).add(V(0, 0.105, 0)), u.object.position])
  if (detailed && b?.object.visible) {
    // Xét thêm chiều ngang đầu khi đổi trục nhìn.
    for (const u of active) {
      const h = head(u)
      for (const sign of [-1, 1]) points.push(h.clone().add(V(0.045 * sign, 0, 0)))
    }
    if (shoulder) {
      for (let j = 0; j < 8; j++) {
        const axis = V(Math.cos(yaw), 0, -Math.sin(yaw))
        const gap = Math.abs(head(a).sub(head(b)).dot(axis))
        if (gap > 0.36) break
        yaw += 0.055
      }
      direction.set(
        Math.sin(yaw) * Math.cos(elevation),
        Math.sin(elevation),
        Math.cos(yaw) * Math.cos(elevation),
      )
    }
  }
  if (rock.visible) points.push(rock.position)
  // Khung cận không chỉ giữ đầu: bổ sung đầu vũ khí, vành bánh, đuôi và ngà.
  // Chỉ dùng neo của rig, không tuyên bố đây là kiểm va chạm mesh.
  const silhouettes = []
  if (detailed) for (const u of active) {
    const weapon = u.anchors.weapon
    if (weapon) silhouettes.push(u.bones[weapon[0]].localToWorld(V(...weapon[1])))
    for (const [name, bone] of Object.entries(u.bones)) {
      if (!/^(horse\.tail|ele\.tail|trunk\.3|ear\.[LR]|h[12]\.tail|wheel\.|foot\.)/.test(name)) continue
      // Bánh và chân cần giữ sát đất nhưng không tính các vật thể nền.
      silhouettes.push(bone.getWorldPosition(V()))
      if (name.includes('tail')) silhouettes.push(bone.localToWorld(V(0, -0.12, -0.36)))
      if (name.startsWith('wheel.')) silhouettes.push(bone.localToWorld(V(0, -0.32, 0)))
    }
  }
  for (let j = 0; j < 8; j++) {
    camera.position.copy(aim).addScaledVector(direction, distance)
    camera.lookAt(aim)
    camera.updateMatrixWorld()
    let ratio = 1
    for (const v of points) {
      const [x, y] = project(v)
      ratio = Math.max(ratio, Math.abs(x - 280) / 235, Math.abs(y - 456) / 338)
    }
    // Neo phụ được phép gần mép hơn chủ thể chính để tránh lùi máy quá xa.
    for (const v of silhouettes) {
      const [x, y] = project(v)
      ratio = Math.max(ratio, Math.abs(x - 280) / 264, Math.abs(y - 456) / 376)
    }
    if (ratio <= 1.001) break
    distance *= 1 + 0.8 * (ratio - 1)
  }
  const feet = active.map((u) => project(u.object.position))
  const heads = active.map((u) => project(head(u)))
  const contactXY = project(
    V(gap / 2 - (s ? 0 : b ? width[b.type] * (strike ? 0.62 : 1) : 0), s ? 0.52 : strike ? 0.5 : 0.48, 0),
  )
  renderer.render(scene, camera)
  const data = {
    ...c,
    time,
    feet,
    heads,
    distance,
    contactXY,
    yaw,
    elevation,
    ball: rock.visible ? project(rock.position) : null,
    trail: rock.visible ? Array.from({length: 7}, (_, j) => project(V(...trajectory(ax, gap / 2, Math.max(0, flight - (j + 1) * 0.045))))) : [],
  }
  field(g, e, data)
  if (detailed)
    for (const u of active) {
      for (const [name, j] of Object.entries(u.bones)) {
        if (!/^(foot\.|(leg|eleg|h[12])\.[FB][LR]\.l$|wheel\.)/.test(name)) continue
        const radius = name.startsWith('wheel')
          ? u.type === 'c'
            ? 0.18
            : 0.6
          : name.startsWith('foot')
            ? 0.085
            : u.type === 'b'
              ? 0.54
              : 0.45
        const v = j.localToWorld(V(0, -radius, 0.015))
        const alpha = clamp(1 - Math.max(0, v.y) * 7) * (u === a ? 1 : 1 - ramp(age, 11, 21))
        if (!alpha) continue
        v.y = 0.003
        const [x, y] = project(v),
          w = (u.type === 'b' ? 120 : 69) / distance
        g.save()
        g.translate(x, y)
        g.scale(w, w * 0.36)
        const shadow = g.createRadialGradient(0, 0, 0, 0, 0, 1)
        shadow.addColorStop(0, 'rgba(43,21,9,' + alpha * 0.74 + ')')
        shadow.addColorStop(1, 'rgba(52,23,14,0)')
        g.fillStyle = shadow
        g.fillRect(-1, -1, 2, 2)
        g.restore()
      }
    }
  g.drawImage(renderer.domElement, 0, 0, W, H)
  overlay(g, e, data)
  return {
    jpg: output.toDataURL('image/jpeg', 0.942).split(',')[1],
    meta: { heads, feet, distance, replay, age, ball: data.ball, contactError, detailed, yaw, silhouette: silhouettes.map(project), victimAlpha: b ? (detailed ? reaction(age).opacity : 1 - ramp(age, 14, 26)) : null },
  }
}
