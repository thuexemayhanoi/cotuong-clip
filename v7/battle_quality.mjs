// Chế độ CP07 cho cả phim dài và reel, luôn có cách trở về CP06 đối chứng.
import { clamp, ramp } from './motion.mjs'
export function closeupEnabled(value) {
  if (value === undefined || value === '1') return true
  if (value === '0') return false
  throw new Error('XQ_CLOSEUP chỉ nhận 0 hoặc 1')
}
// Đối thủ phải phản ứng đúng khung ăn. Giữ tư thế ngã đủ lâu để rõ kết quả,
// rồi mới mờ. Ngòi pháo không phải quân bị ăn nên không dùng hoạt cảnh ngã.
export function reaction(age) {
  return {
    hit: ramp(age, 0, 3),
    fall: ramp(age, 4, 15),
    recoil: 0.16 * ramp(age, 0, 6),
    opacity: 1 - ramp(age, 19, 30),
    visible: age < 30,
  }
}
// Hiệu ứng khác biệt theo chất liệu/kiểu đòn. Không che đầu bằng quầng sáng lớn.
const STYLES = Object.freeze({
  k: { kind: 'steel', sparks: 14, radius: 31, reach: 88, color: '#ffd999' },
  a: { kind: 'steel', sparks: 12, radius: 28, reach: 95, color: '#e7ecf1' },
  p: { kind: 'steel', sparks: 10, radius: 25, reach: 82, color: '#ffe5b8' },
  n: { kind: 'charge', sparks: 11, radius: 31, reach: 104, color: '#ffd5a0' },
  b: { kind: 'dust', sparks: 4, radius: 35, reach: 110, color: '#d7b18a' },
  r: { kind: 'charge', sparks: 9, radius: 34, reach: 118, color: '#edc59a' },
  c: { kind: 'stone', sparks: 7, radius: 36, reach: 125, color: '#d9c3a1' },
})
export function impactStyle(type, age) {
  const style = STYLES[type]
  if (!style) throw new Error('Loại quân không hợp lệ')
  const life = 20
  return { ...style, energy: age < 0 || age >= life ? 0 : (1 - clamp(age / life)) ** 2, progress: clamp(age / life) }
}
// Điểm trên đường đạn thực, thuận tiện tính đuôi sáng theo phép chiếu máy quay.
export function trajectory(start, end, flight) {
  const f = clamp(flight)
  return [start + (end - start) * f, 0.91 + (0.52 - 0.91) * f + 3.6 * f * (1 - f), 0]
}
export function provenFrames(event) {
  // Kiểm cả mốc tiếp xúc chính và phát lại, thêm khung phản ứng trước/sau.
  const hit = event.hit_frame - event.from_frame
  const points = [0, hit - 6, hit - 1, hit, hit + 5, hit + 16, hit + 28, event.frames - 1]
  if (event.victim && event.frames >= 150) {
    const replayHit = hit + 31 + Math.round(hit / 0.4)
    points.push(hit + 31, replayHit - 5, replayHit, replayHit + 10, replayHit + 24)
  }
  return [...new Set(points.filter(i => i >= 0 && i < event.frames))].sort((a,b) => a-b)
}
