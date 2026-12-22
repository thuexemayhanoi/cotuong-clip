// Tệp tạm và manifest hoàn chỉnh dùng tên riêng. Bộ ghép chỉ đọc frames.json.
import fs from 'node:fs'
import { createHash } from 'node:crypto'

export function journal(file, key) {
  const cached = new Map()
  const partial = file + '.pending'
  for (const source of [file, partial]) {
    if (!fs.existsSync(source)) continue
    let old
    try {
      old = JSON.parse(fs.readFileSync(source))
    } catch (error) {
      if (error instanceof SyntaxError) continue
      throw error
    }
    if (old?.key === key && Array.isArray(old.frames)) {
      for (const f of old.frames) if (Number.isInteger(f?.i)) cached.set(f.i, f)
    }
  }
  function verified(i, state, img) {
    const prev = cached.get(i)
    if (prev?.state !== state || !fs.existsSync(img)) return null
    return createHash('sha256').update(fs.readFileSync(img)).digest('hex') === prev.sha ? prev : null
  }
  function write(frames, done = false) {
    fs.writeFileSync(partial + '.part', JSON.stringify({ key, frames }))
    fs.renameSync(partial + '.part', partial)
    if (done) fs.renameSync(partial, file)
  }
  return { verified, write }
}
