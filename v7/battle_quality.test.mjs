import test from 'node:test'
import assert from 'node:assert/strict'
import { closeupEnabled, reaction, impactStyle, trajectory, provenFrames } from './battle_quality.mjs'
test('Cận cảnh chất lượng cao bật mặc định ở mọi định dạng; có đối chứng', () => {
  assert.equal(closeupEnabled(undefined), true)
  assert.equal(closeupEnabled('1'), true)
  assert.equal(closeupEnabled('0'), false)
  assert.throws(() => closeupEnabled('yes'))
})
test('Giữ đúng mốc ăn, không mờ quân trước va chạm', () => {
  assert.deepEqual(reaction(-1), { hit: 0, fall: 0, recoil: 0, opacity: 1, visible: true })
  assert.equal(reaction(0).opacity, 1)
  assert.equal(reaction(10).hit, 1)
  assert.equal(reaction(19).opacity, 1)
  assert.equal(reaction(30).visible, false)
  assert.equal(reaction(30).opacity, 0)
})
test('Đủ bảy quân với bốn loại hiệu ứng, không có hiệu ứng trước/sau đòn', () => {
  const styles = [...'kabnrcp'].map(type => impactStyle(type, 0))
  assert.equal(new Set(styles.map(s => s.kind)).size, 4)
  assert.equal(new Set(styles.map(s => s.reach)).size, 7)
  for(const type of 'kabnrcp') {
    assert.equal(impactStyle(type,-1).energy,0)
    assert.equal(impactStyle(type,20).energy,0)
    assert.ok(impactStyle(type,5).energy > impactStyle(type,10).energy)
  }
})
test('Đường đá có đúng đầu cuối, đỉnh cao hơn điểm phóng', () => {
  assert.deepEqual(trajectory(-1,1,0), [-1,0.91,0])
  assert.deepEqual(trajectory(-1,1,1), [1,0.52,0])
  assert.ok(trajectory(-1,1,0.5)[1]>0.91)
})
test('Probe không bỏ sót khung chạm chính/phát lại và giới hạn cảnh ngắn', () => {
  const e={hit_frame:216,from_frame:200,frames:180,victim:'bp'}
  const p=provenFrames(e)
  assert.ok(p.includes(16)&&p.includes(87)&&p.includes(179))
  assert.ok(provenFrames({...e,frames:30}).every(i=>i<30))
})
