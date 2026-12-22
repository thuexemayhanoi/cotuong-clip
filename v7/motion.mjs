// Tất cả thời điểm tính bằng khung. Chỉ tua phần minh họa, sau khi nước đã đi.
export const clamp = (x) => Math.max(0, Math.min(1, x))
export const ease = (x) => clamp(x) ** 2 * (3 - 2 * clamp(x))
export const ramp = (x, a, b) => ease((x - a) / (b - a))
export function cue(e, i) {
  const hit = e.hit_frame - e.from_frame
  if (!(hit > 0 && hit < e.frames)) throw Error('hit_frame')
  const cannon = !!e.screenId
  const replay = !!e.victim && e.frames >= 150 && i >= hit + 31 && i < hit + 115
  const frame = replay ? (i - hit - 31) * 0.4 : i
  const age = frame - hit
  const approach = ramp(frame, 0, hit)
  const travel = cannon ? 0 : approach
  const flight = clamp((frame - hit * 0.375) / (hit * 0.625))
  // Không đổi cỡ cảnh đột ngột khi đối thủ vừa khuất. Đợi hết phát lại rồi mới tiến máy.
  const end = e.victim
    ? e.frames >= 150
      ? ramp(i, hit + 115, Math.max(e.frames - 10, Math.min(e.frames - 1, hit + 137)))
      : ramp(age, 26, 52)
    : ramp(age, 0, 46)
  const zoom = replay ? 1.1 : 1
  const variant = (e.ply + e.from.charCodeAt(0)) % 3
  return { frame, age, replay, cannon, hit, travel, flight, end, zoom, variant }
}
