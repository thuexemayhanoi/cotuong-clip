# ANIMATION LIBRARY · V6 Hán Sở Tranh Hùng

Mã nguồn: `v6/web/battle/js/clips6.js`.
- Opus 5.5 viết toàn bộ tư thế cho bộ binh, kỵ binh và voi.
- Chiến xa, máy bắn đá và lớp lấy mẫu do Claude Code viết nốt, vì bản trả về bị cắt ở giới hạn token.

Mỗi clip là hàm thuần của thời gian `(clip, t)`: không dùng đồng hồ máy, không ngẫu nhiên, nên dựng chia khúc vẫn ra từng khung giống hệt.

## Định dạng

```
clip = { name, duration, loop, impact?, label?, interp?, keys: [[t, {xương:[rx,ry,rz]}, {xương:[dx,dy,dz]}?], ...] }
```

- Góc quay Euler XYZ (radian) được **cộng thêm** vào tư thế gốc `STANCE[loại]`.
- Độ lệch vị trí (mét) được cộng vào vị trí nghỉ của xương.
- Khóa viết tay nội suy smoothstep.
- Vòng lặp sinh tự động (`interp: 'cubic'`) nội suy Catmull-Rom, liền mạch ở điểm nối vòng.
- `impact` là thời điểm chạm, chuẩn hóa 0,4–0,65. Bộ điều phối co giãn clip để thời điểm chạm trùng đúng `tHit` của Master Timeline.

## Danh sách clip theo loại quân

Mọi loại đều có 12 clip chung:
- `spawn` (0,8 s)
- `idle` (vòng, thở)
- `ready` (vòng, dồn trọng tâm, giơ vũ khí)
- `walk`, `run` (vòng)
- `turn` (0,6 s)
- `block` (0,7 s)
- `hit` (0,6 s)
- `defeat` (1,4 s, quỳ hoặc gục, **không máu me**)
- `victory` (1,4 s)
- `alert` (vòng, dùng khi Tướng bị chiếu)
- `cheer` (1,0 s, khi chiếu bí)

| Quân | Đòn đánh (thời điểm chạm) |
|---|---|
| Tướng (k) | chém chéo 0,50 · đâm thẳng 0,45 · xoay người chém 0,58 · hai tay bổ từ trên 0,55 |
| Sĩ (a) | móc kích kéo 0,58 · đâm kích 0,46 · đập khiên 0,44 · quét ngang 0,52 |
| Tốt (p) | đâm thương 0,48 · đâm từ trên 0,545 · quét 0,52 · đập khiên rồi đâm 0,60 · lao tới đâm 0,62 |
| Mã (n) | xung phong giương thương 0,55 · chém ngang 0,50 · chồm lên rồi bổ 0,60 · phi ngang quét 0,62 |
| Tượng (b) | vung vòi 0,50 · chồm lên giẫm 0,60 · húc ngà 0,55 |
| Xe (r) | ngựa chồm + kích quét 0,554 · kích đâm qua đầu ngựa 0,48 · xung phong tại chỗ 0,55 · quét hai lượt 0,60 |
| Pháo (c) | ném đủ lực 0,528 · bắn nhanh 0,458 · ném nặng có lấy đà 0,627 |

### Đặc điểm từng loại

- **Voi**: đi theo nhịp hai chân cùng bên gần như cùng lúc. Thân lắc, vòi đung đưa, tai quạt.
- **Chiến xa**: ngựa h2 chậm hơn h1 0,15 chu kỳ nên đôi ngựa không bước đều như máy. Thùng xe nảy theo nhịp phi.
  - Kích binh đứng trên sàn xe chỉ khuỵu gối, không bước chân.
- **Máy bắn đá**: cần ném lên đạn (đầu dài hạ thấp), rồi hai lính kéo dây giật mạnh đúng lúc nhả.
  - Cần ném vọt từ −0,62 lên khoảng +1,9 rad, túi đá trễ theo cần. Sĩ quan hạ cờ hiệu.
  - Bánh xe không có trong clip: bộ điều phối quay bánh theo quãng đường đã đi (`odo / bán kính`).

## Lớp trộn trong bộ điều phối (`choreo6.js`)

1. Nền `idle`, lệch pha theo từng quân để 32 quân không thở cùng nhịp.
2. Đi hoặc chạy theo đồng hồ bước `odo / 1.1`, nên chân không trượt.
3. Các lớp `ready`, `attack_*`, `block`, `hit`, `defeat`, `victory`, `alert`, `cheer`, `face` có trọng số mượt.
4. Chậm chọn lọc: sau mỗi va chạm, đồng hồ hoạt hình chậm còn 0,42 trong 0,9 s. Vị trí và Timeline không bị ảnh hưởng.

## Kiểm tra tự động

`node /tmp/.../cliptest.mjs` (bước CP06):
- Đủ 12 clip chung cho cả 7 loại.
- Đúng số đòn: k, a, n, r có 4; b, c có 3; p có 5.
- Lấy 21 mẫu trên mọi clip, không có giá trị NaN.

Kết quả lần chạy gần nhất: **đạt**.
