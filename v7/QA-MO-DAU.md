# QA mở đầu video dài

Chủ kênh duyệt ngày 22/12/2026. Áp cho mọi video dài dựng mới có hai đối thủ. Shorts và video đã giao trước đó không đổi.

| Thời điểm | Nội dung | Cổng kiểm |
|---|---|---|
| 0:00–0:10 | Intro thương hiệu: nhạc hiệu tự soạn, trận 3D, bàn 2D và tên kênh | Đúng tệp đã duyệt (SHA-256), đủ 300 khung, hình và nhạc khớp tệp gốc |
| 0:10–0:12 | Giông sấm trên bàn cờ, báo vào trận | Bắt đầu đúng khung 300, tiếng sấm ở khung 315, sạch mây từ khung 360 |
| 0:10–0:40 | Giới thiệu ván (chạy cùng lúc với giông) | Tối đa 30 giây = 900 khung, đo trên timeline thật sau khi có giọng |
| Chậm nhất 0:40 | Nước đi đầu tiên của ván | Khung bắt đầu của lượt 1 không quá 1.200 |

## Cổng nằm ở đâu
1. `python -m klib.longform opening <MÃ>`: ước từ kịch bản, chưa tốn giọng đọc. `klib.ldt tune` và `klib.ldt voice` tự gọi.
2. `klib.score.mix` và `klib.studio`: đo thật khi phối tiếng, dừng ngay nếu quá 30 giây, trước khi dựng 3D.
3. `klib.videoqa`: so 8 khung intro và nhạc hiệu trong MP4 với tệp gốc, ghi mục `opening` vào `.qa.json`.
4. `klib.ldqa`: thiếu mục này thì không chấm điểm.

## Khi bị chặn vì giới thiệu dài
Rút lượt 0 còn 5–6 câu, không quá 100 từ: câu móc, ván có thật (hoặc AI đấu AI), hai kỳ thủ, vai trò của máy, mời vào nước đầu. Nguồn kỳ phổ, tiểu sử và bối cảnh dời sang lượt trung cuộc ít biến, mỗi lượt một ý. Không tăng tốc giọng, không nới cổng.

Kịch bản viết trước ngày này đều có phần giới thiệu dài 48–145 giây (B01, B02, C01, C02, TH01–TH20, LD01–LD04). Video đã giao giữ nguyên; muốn dựng lại thì phải rút lượt 0 trước. LD04 đang chờ chủ kênh cũng vậy (ước 136 giây).

## Kỹ thuật
- Intro là phần đầu của Master Timeline: cảnh đầu của ván có `from_frame = 300`. Phụ đề, mốc chạm quân, ô 3D trái, chương YouTube, SEO và OCR tự dời theo. Khóa `brand_intro` trong timeline ghi số khung và SHA-256. Timeline cũ không có khóa này nên giữ nguyên.
- Nhạc hiệu được đưa về cùng mức to với phần ván trước khi master, để cả phim cùng −14 LUFS.
- Thủy vân XQW1 phủ cả 10 giây intro.
- `v6.make` chỉ dựng đoạn từ khung 300 trở đi; trọn ván dựng bằng `klib.ldt final` hoặc `klib.studio`.
- Đổi intro: thay `assets/brand/mo-man-10s.mp4`, cập nhật SHA-256 trong `klib/brand_intro.py`, chủ kênh duyệt lại. Mã dựng intro ở `v7/brand/` và `v6/web/battle/js/intro.js`:
  `node v7/brand/capture.mjs <thư mục> 1920 1080 0 269 1` rồi `python -m v7.brand.film <thư mục> <ra.mp4>` (cần gói `musescore-general-soundfont` và FluidSynth; bộ tiếng không đưa vào Git).

## Đã kiểm ngày 22/12/2026
Chạy bộ mã hóa thật với intro và 9 giây ván mẫu, có thủy vân thử: 570 khung đủ PTS, sai số hình intro 3,3 (ngưỡng 9), tương quan tiếng 0,994, trễ 0 ms, giông vào đúng khung 300, chạy lại dùng được đệm. Chưa dựng trọn tập dài nào với phần mở đầu này; chủ kênh chưa yêu cầu làm video.
