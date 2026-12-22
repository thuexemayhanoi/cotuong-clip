# V6 · Hán Sở Tranh Hùng · Kiến trúc

## Bố cục 1920×1080 @ 30 fps

| Vùng | Toạ độ | Tỷ lệ | Nội dung |
|---|---|---|---|
| Chiến trường 3D | x 8..568, y 10..922 (560×912) | 29,2% | three.js r187, render đúng cỡ ô (không render 1080p rồi cắt) |
| Bàn cờ 2D | x 588..1428, y 2..930 (840×928) | 43,8% (+ lề = 45%) | Bàn ngọc V5 **giữ nguyên**: `klib.studio.table()` |
| Bảng thông tin | x 1446..1910, y 8..926 | 25% | Xanh ngọc ánh đồng, dữ liệu máy thật |
| Phụ đề | y 936..1079, toàn chiều ngang | | `klib.studio.caption()` như V5 |

Ba cột nằm trong khoảng ±5% so với đề bài (30/45/25).

## Lớp và luồng dữ liệu

```
out/v5/<mã>.timeline.json  ──►  v6/episode.py  ──►  out/v6/<tên>.ep.json  (Master Timeline V6)
 (from/to/hit_frame, ICCS,        • mã 32 quân cố định từ thế xuất phát
  FEN trước/sau, kind)            • kiểm nước hợp lệ (pyffish) + so FEN từng cảnh
                                  • sự kiện: đi, ăn, chiếu, chiếu bí, qua sông, ngòi Pháo, trở về
                                  • kế hoạch máy quay theo cảnh (plan_shots)
        │
        ├─► v6/render/render.py ─► capture.mjs (Chromium + SwiftShader) ─► <tên>.battle.mp4 (560×912)
        │     đoạn 240 khung, 4 tiến trình, tiếp tục bằng .done
        ├─► v6/ui.py    lớp 2D: bàn V5 + bảng phải + phụ đề (bộ đệm theo cảnh)
        ├─► v6/sfx.py   hiệu ứng nguyên bản theo sự kiện, nén dưới giọng MC (khoảng lời thật)
        └─► v6/compose.py  ghép từng khung + thủy vân XQW1 ─► mux ─► master −14 LUFS/−1 dBTP
                            ─► giải mã thủy vân + SHA-256 + dHash + UTC + sổ đăng ký ─► <tên>.mp4, _720p.mp4
```

Lệnh tự động: `python -m v6.make <mã> [--from F --to F] [--jobs 4]`.

## Trang 3D (`v6/web/battle`)

| Mô-đun | Vai trò | Nguồn |
|---|---|---|
| `util.js` | Toạ độ 9×10 (a..i, 0..9), sông z=0, nhiễu có hạt giống, chữ Hán trên canvas | chuyển từ covua V3.1 |
| `rig.js`, `sculpt.js`, `fx.js` | Khung xương + skinning, hình điêu khắc thủ tục, hạt tất định | covua V3.1 (mã của chủ kênh) |
| `rigs6.js` | Khung xương mới: voi + quản tượng, chiến xa 2 ngựa + kích binh + người đánh xe, máy bắn đá kéo dây + 3 lính | mới |
| `units.js` | 7 loại × 2 phe = 14 nguyên mẫu, 3 LOD, bệ phe | sinh bằng Claude API (Opus 5.5) theo đặc tả `v6/prompts` |
| `clips6.js` | Thư viện động tác theo loại | sinh bằng Claude API theo đặc tả |
| `battlefield.js` | Chiến trường Hán Sở: lưới 9×10, cung, sông 楚河漢界, trại hai bên, quân xa, ánh sáng | sinh bằng Claude API theo đặc tả |
| `choreo6.js` | Biên đạo theo Master Timeline, hợp đồng đồng bộ | viết tay |
| `camera6.js` | 11 kiểu cảnh quay cho ô dọc hẹp | viết tay |
| `main.js` | `setup(ep)`, `renderAt(t)`, `syncProbe()`, gallery/portrait | viết tay |

Tất định: không `requestAnimationFrame`, không đồng hồ, không `Math.random`. Mỗi khung là hàm thuần của (tập, t), nên các đoạn dựng song song ghép lại không lệch.

## Hợp đồng đồng bộ (≤ 1 khung)

- Quân 3D **không bắt đầu đi trước** `from_frame` của cảnh. Đó là khung MC bắt đầu nói về nước ấy, nên không lộ nước tương lai.
- Đi thường: quân 3D tới giao điểm đúng `hit_frame`, cùng khung quân 2D chạm bàn (V5: `HIT = 16`).
- Ăn quân cận chiến: đòn đánh chạm đúng `hit_frame` từ mép giao điểm. Quân bị ăn ngã (không máu me, chỉ bụi màu phe). Người ăn bước vào giao điểm sau khi đối phương ngã (+1,3..1,9 s).
- Pháo ăn quân: viên đá rời ống phóng ở đầu cảnh, bay vòng cung **qua quân ngòi** và chạm mục tiêu đúng `hit_frame`. Máy bắn đá tái triển khai lên giao điểm mới sau đó, bằng mờ dần rồi hiện lại, vì không thể lăn xuyên quân ngòi.
- Chuyển động chậm chọn lọc chỉ làm chậm đồng hồ động tác (ngã, đà đánh) trong 0,9 s sau va chạm, không đổi vị trí. Bàn 3D và 2D vì thế không lệch thế cờ.
- Nhánh biến: vòng xanh lam dưới quân, khung ô 3D và bảng phải đổi màu "NHÁNH BIẾN · MINH HỌA". Cảnh "trở về" chạy quân về đúng thế ván chính, quân bị ăn trong nhánh đứng dậy lại.
- QA đo bằng `window.syncProbe()` (mốc va chạm và tới nơi theo từng sự kiện) đối chiếu `hit_frame` trong timeline.

## Hiệu năng CPU

Ngân sách và số đo thật ghi ở `V6_BENCHMARK.md`. Các biện pháp: render 3D đúng 560×912, LOD 3 mức trên `THREE.LOD`, hình tĩnh gộp theo vật liệu, `InstancedMesh` cho quân xa và đạo cụ, hạt tất định trong một `Points`, ẩn quân che khuất theo từng khung. UI 2D đệm theo cảnh (chỉ vẽ lại khi bàn cờ động hoặc đổi cảnh). Ghép cuối và thủy vân chạy theo khung.
