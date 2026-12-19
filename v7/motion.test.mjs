import test from 'node:test'
import assert from 'node:assert/strict'
import { cue } from './motion.mjs'
const e = {
  from: 'e2',
  ply: 35,
  hit_frame: 221,
  from_frame: 205,
  victim: 'bb',
  screenId: 'rc',
  frames: 180,
}
test('Mốc chính và phát lại không dùng chung đồng hồ', () => {
  const all = Array.from({ length: e.frames }, (_, i) => cue(e, i))
  assert.equal(all[16].age, 0)
  assert.equal(all[16].flight, 1)
  assert.equal(all[6].flight, 0)
  assert.equal(all.filter((c) => !c.replay && c.age === 0).length, 1)
  assert.equal(all[87].age, 0)
  assert.equal(all[87].replay, true)
  assert.equal(all[41].end, all[42].end)
  assert.equal(all[179].end, 1)
})
test('Không phát lại ở cảnh ngắn, không nhận mốc ngoài cảnh', () => {
  assert.equal(cue({ ...e, frames: 90 }, 50).replay, false)
  assert.throws(() => cue({ ...e, hit_frame: 111 }, 0))
})
