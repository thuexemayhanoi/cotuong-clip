// Dùng máy chủ cục bộ và Three.js của CP03, lấy mẫu trực tiếp theo khung thay vì atlas 160 px.
import fs from 'node:fs'
import { execFileSync } from 'node:child_process'
import { cue } from './motion.mjs'
import { closeupEnabled, provenFrames } from './battle_quality.mjs'
import { journal } from './resume.mjs'
import http from 'node:http'
import path from 'node:path'
import { createHash } from 'node:crypto'
import { createRequire } from 'node:module'
const { chromium } = createRequire(import.meta.url)('playwright')
const [name = 'reel', mode = 'probe', start = 0, stop = Infinity] = process.argv.slice(2)
if (
  (!['reel', 'ld01'].includes(name) && !/^ldt-[A-Za-z0-9_]+$/.test(name)) ||
  !['probe', 'full', 'gallery'].includes(mode)
)
  throw Error('reel|ld01 probe|full|gallery')
const detailed = closeupEnabled(process.env.XQ_CLOSEUP)
const out = 'cache/v7/' + name
execFileSync(process.env.PYTHON || 'python', ['-m', 'klib.namegate', 'pre', out + '/plan.json'], {
  stdio: 'inherit',
})
const { events } = JSON.parse(fs.readFileSync(out + '/plan.json'))
const base = path.resolve('v6/web')
const server = http.createServer((req, res) => {
  const root = req.url.startsWith('/v7/') ? path.resolve('v7') : base
  const file = path.resolve(root, '.' + (root === base ? req.url : req.url.slice(3)))
  if (!file.startsWith(root + '/') || !fs.existsSync(file) || !fs.statSync(file).isFile())
    return res.writeHead(404).end()
  res.setHeader('Content-Type', file.endsWith('js') ? 'application/javascript' : 'text/html')
  fs.createReadStream(file).pipe(res)
})
await new Promise((r) => server.listen(0, '127.0.0.1', r))
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
})
try {
  const page = await browser.newPage()
  page.on('pageerror', console.error)
  await page.goto('http://127.0.0.1:' + server.address().port + '/battle/index.html')
  await page.evaluate(async (detailed) => {
    window.detailed = detailed
    window.shot = (await import('/v7/stage.mjs')).render
  }, detailed)
  if (mode === 'gallery') {
    // Duyệt tạo hình tĩnh 14 mẫu, hoàn toàn tách khỏi các cảnh ván đấu.
    const folder = out + '/gallery'
    fs.mkdirSync(folder, { recursive: true })
    for (const side of 'rb')
      for (const type of 'kabnrcp') {
        const e = {
          id: side + type,
          side,
          type,
          ply: 1,
          frames: 180,
          from: 'a0',
          from_frame: 0,
          hit_frame: 16,
        }
        const { jpg } = await page.evaluate((e) => window.shot(e, 142), e)
        fs.writeFileSync(folder + '/' + e.id + '.jpg', Buffer.from(jpg, 'base64'))
      }
    events.length = 0
  }
  const fingerprint = createHash('sha256')
  for (const file of [
    'v7/stage.mjs',
    'v7/motion.mjs',
    'v7/battle_quality.mjs',
    'v7/capture.mjs',
    'v7/closeup.mjs',
    'v7/valley.mjs',
    'v6/web/package-lock.json',
    ...fs
      .readdirSync('v6/web/battle/js')
      .sort()
      .map((f) => 'v6/web/battle/js/' + f),
  ])
    fingerprint.update(fs.readFileSync(file))
  const version = fingerprint.update(String(detailed)).digest('hex')
  for (const e of events.slice(+start, +stop)) {
    const dir = out + '/' + mode + '-' + e.scene
    fs.mkdirSync(dir, { recursive: true })
    const key = createHash('sha256')
      .update(JSON.stringify([version, e]))
      .digest('hex')
    const file = dir + '/frames.json'
    const cache = journal(file, key)
    let reused = 0
    const frames = []
    const begin = Date.now()
    for (const i of mode === 'probe'
      ? provenFrames(e)
      : Array.from({ length: e.frames }, (_, i) => i)) {
      const state = JSON.stringify(cue(e, i))
      const img = dir + '/' + i + '.jpg'
      const prev = cache.verified(i, state, img)
      if (prev) {
        frames.push(prev)
        reused++
        continue
      }
      const { jpg, meta } = await page.evaluate(([e, i]) => window.shot(e, i), [e, i])
      const bytes = Buffer.from(jpg, 'base64')
      fs.writeFileSync(img + '.part', bytes)
      fs.renameSync(img + '.part', img)
      frames.push({ i, ...meta, state, sha: createHash('sha256').update(bytes).digest('hex') })
      if (frames.length % 24 === 0) cache.write(frames)
    }
    cache.write(frames, true)
    console.log(e.scene, e.type, frames.length, reused, (Date.now() - begin) / 1000)
  }
} finally {
  await browser.close()
  server.close()
}
