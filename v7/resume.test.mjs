import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { createHash } from 'node:crypto'
import { journal } from './resume.mjs'

test('Khôi phục giữa cảnh và từ chối khung sai phiên bản, sai trạng thái hoặc bị thay', (t) => {
  const dir = fs.mkdtempSync(join(tmpdir(), 'v7-resume-'))
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }))
  const file = join(dir, 'frames.json'),
    img = join(dir, '16.jpg')
  fs.writeFileSync(img, 'my-frame')
  const row = { i: 16, state: 'hit', sha: createHash('sha256').update('my-frame').digest('hex') }
  journal(file, 'a').write([row])
  assert.equal(fs.existsSync(file), false)
  assert.deepEqual(journal(file, 'a').verified(16, 'hit', img), row)
  assert.equal(journal(file, 'b').verified(16, 'hit', img), null)
  assert.equal(journal(file, 'a').verified(16, 'walk', img), null)
  journal(file, 'a').write([row], true)
  assert.equal(fs.existsSync(file + '.pending'), false)
  assert.deepEqual(journal(file, 'a').verified(16, 'hit', img), row)
  fs.writeFileSync(img, 'corrupt')
  assert.equal(journal(file, 'a').verified(16, 'hit', img), null)
})
