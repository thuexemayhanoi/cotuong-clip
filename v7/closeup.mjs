// Chi tiết bổ sung gắn cùng bộ xương và hợp nhất trước lúc tạo SkinnedMesh.
const half = Math.PI / 2
const signs = [-1, 1]
const at = (v, x, y, z) => [v.x + x, v.y + y, v.z + z]
export function closeup(R, type, side, o) {
  const w = R.world
  const P = (x, y, z) => [o[0] + x, o[1] + y, o[2] + z]
  // Cổ áo hai nếp, đai da, tấm che ngực và dải giáp vai.
  const tone = side === 'r' ? 'cape' : 'cloth'
  const broad = type === 'k' || type === 'a' ? 1.09 : type === 'p' ? 0.96 : 1
  for (const sign of signs) {
    const b = 'upperarm.' + (sign > 0 ? 'L' : 'R'),
      joint = w[b]
    R.ball(tone, b, at(joint, sign * 0.008, -0.128, 0), 0.095, { scale: [1.05, 1.55, 1.06] })
    R.ball('primary', b, at(joint, sign * 0.016, -0.035, 0), 0.117, { scale: [1, 0.77, 1.06] })
    for (let j = 0; j < 3; j++) {
      const x = sign * (0.114 - j * 0.006)
      R.box(
        j === 1 ? 'lacquer' : 'primary',
        b,
        at(joint, x, -0.066 - j * 0.051, 0),
        [0.023, 0.06, 0.154],
        [0, 0, -sign * 0.18],
      )
      R.box('secondary', b, at(joint, x * 1.09, -0.09 - j * 0.051, 0), [0.011, 0.009, 0.157])
      for (const z of [-0.05, 0.05])
        R.ball('secondary', b, at(joint, x * 1.13, -0.066 - j * 0.051, z), 0.011, { seg: 6 })
    }
    R.limb(tone, 'chest', P(0, 1.416, 0.144 * broad), P(sign * 0.153, 1.553, 0.013), 0.043, 0.06)
    R.limb(
      'dark',
      'chest',
      P(sign * 0.145, 1.493, 0.133 * broad),
      P(sign * 0.073, 1.14, 0.164 * broad),
      0.025,
      0.019,
    )
    R.ball('secondary', 'chest', P(sign * 0.127, 1.416, 0.165 * broad), 0.024, { scale: [1, 1, 0.51] })
    for (let i = 0; i < 4; i++) {
      const y = 0.99 + i * 0.077
      R.ball('secondary', 'spine', P(sign * 0.154 * broad, y, 0.117 * broad), 0.011, { seg: 6 })
    }
    if ('kap'.includes(type)) {
      const thigh = 'thigh.' + (sign > 0 ? 'L' : 'R')
      R.ball('dark', thigh, P(sign * 0.108, 0.538, 0.107), 0.074, { scale: [1.04, 1.3, 0.65] })
      R.ball('primary', thigh, P(sign * 0.108, 0.534, 0.127), 0.07, { scale: [0.93, 1.1, 0.55] })
    }
  }
  R.torus(tone, 'neck', P(0, 1.562, 0), 0.108, 0.04, { rot: [half, 0.1, 0.21], scale: [1.04, 0.87, 1] })
  R.cyl('dark', 'hips', P(0, 0.992, 0), 0.218 * broad, 0.213 * broad, 0.087, {
    seg: 22,
    scale: [1, 1, 0.796],
  })
  R.box('secondary', 'hips', P(0, 0.996, 0.176 * broad), [0.119, 0.073, 0.023])
  R.box('lacquer', 'hips', P(0, 0.996, 0.191 * broad), [0.048, 0.048, 0.012], [0, 0, Math.PI / 4])
  if (type === 'k') {
    for (const sign of signs)
      R.limb('hair', 'head', P(0.038 * sign, 1.685, 0.086), P(0.018 * sign, 1.523, 0.145), 0.036, 0.008, 10)
    const a = side === 'r' ? 1 : -1
    for (let i = 0; i < 6; i++)
      R.ball(
        tone,
        'head',
        P(0.009 * a * i, 1.973 + 0.092 * Math.sin(0.62 * i), -0.056 * i),
        0.048 - i * 0.004,
        { scale: [0.77, 1.44, 1.2] },
      )
  }
  if (type === 'n') horse(R, 'horse', 'leg', 1)
  if (type === 'r') for (const h of ['h1', 'h2']) horse(R, h, h, 0.86)
  if (type === 'b') {
    const B = w['ele.body'],
      H = w['ele.head']
    for (const s of signs) {
      R.limb('dark', 'ele.head', at(H, 0.173 * s, 0.03, 0.368), at(H, 0.317 * s, 0.22, 0.027), 0.022, 0.025)
      R.torus('secondary', 'ele.head', at(H, 0.29 * s, 0.004, 0.234), 0.058, 0.012, { rot: [0, s * 0.93, 0] })
      for (let i = 0; i < 7; i++) {
        const a = (i - 3) * 0.34
        const x = 0.565 * Math.cos(a) * s,
          z = 0.701 * Math.sin(a) - 0.1
        R.limb('secondary', 'ele.body', at(B, x, -0.018, z), at(B, x, -0.112, z), 0.006, 0.015, 6)
        R.ball(tone, 'ele.body', at(B, x, -0.147, z), 0.029, { scale: [0.84, 1.8, 0.84], seg: 8 })
      }
    }
    for (const k of ['FL', 'FR', 'BL', 'BR']) {
      const q = 'eleg.' + k + '.u',
        v = w[q]
      R.ball('ele', q, at(v, 0, 0.112, 0), 0.223, { scale: [1, 1.64, 1.08] })
    }
  }
  if (type === 'c' || type === 'r') {
    for (const b of type === 'c' ? ['c1.head', 'c2.head'] : ['drv.head']) {
      const h = w[b]
      R.ball('skin', b, at(h, 0, -0.016, 0.097), 0.014)
      for (const s of signs) {
        R.ball('hair', b, at(h, 0.034 * s, 0.002, 0.099), 0.008, { seg: 6 })
        R.box('hair', b, at(h, 0.038 * s, 0.018, 0.095), [0.04, 0.011, 0.013], [0, 0, s * 0.22])
      }
      R.box('dark', b, at(h, 0, -0.045, 0.094), [0.044, 0.009, 0.011])
    }
  }
}
function horse(R, h, leg, k) {
  const w = R.world,
    neck = h + '.neck',
    head = h + '.head'
  const n = w[neck],
    v = w[head]
  R.limb(
    'hide',
    neck,
    at(n, 0, -0.025 * k, -0.075 * k),
    at(v, 0, 0.035 * k, -0.06 * k),
    0.166 * k,
    0.106 * k,
    14,
  )
  for (let j = 0; j < 9; j++) {
    const t = j / 8
    const base = [n.x, n.y + 0.055 * k + (v.y - n.y) * t, n.z - 0.121 * k + (v.z - n.z) * t]
    R.limb(
      'hair',
      neck,
      base,
      [base[0], base[1] - 0.078 * k, base[2] - (0.18 - 0.07 * t) * k],
      0.07 * k,
      0.012 * k,
      8,
    )
  }
  for (const s of signs) {
    R.limb(
      'dark',
      head,
      at(v, s * 0.116 * k, 0.032 * k, -0.01 * k),
      at(v, s * 0.09 * k, -0.181 * k, 0.246 * k),
      0.016 * k,
      0.016 * k,
    )
    R.torus('secondary', head, at(v, s * 0.097 * k, -0.164 * k, 0.237 * k), 0.038 * k, 0.009 * k, {
      rot: [0, half, 0],
    })
  }
  for (const j of ['FL', 'FR', 'BL', 'BR']) {
    const q = leg + '.' + j + '.u',
      back = j[0] === 'B',
      v = w[q]
    R.ball('hide', q, at(v, 0, -0.018 * k, 0), k * (back ? 0.157 : 0.134), { scale: [0.86, 1.92, 1.16] })
    const b = leg + '.' + j + '.l',
      l = w[b]
    R.limb('hide', b, at(l, 0, 0, 0), [v.x, 0.138 * k, v.z], 0.066 * k, 0.046 * k)
    R.ball('dark', b, [v.x, 0.052 * k, v.z + 0.038 * k], 0.071 * k, { scale: [0.96, 0.74, 1.34] })
  }
}
