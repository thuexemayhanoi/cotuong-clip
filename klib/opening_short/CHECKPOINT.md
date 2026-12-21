# Checkpoint lô 1 — 21/12/2026

Nguồn: nhánh 2D tại fb3603b. Ba bài khai cuộc minh họa tự soạn.

| Mã | Matrix | Thời lượng | Nước hợp lệ | Cue SRT | Namegate OCR/ASR | Phát hành |
|---|---|---:|---:|---:|---|---|
| KC01 | CT002 | 172s | 8 | 48 | PASS | REVIEW / XQW1 pending |
| KC02 | CT007 | 173s | 9 | 52 | PASS | REVIEW / XQW1 pending |
| KC03 | CT011 | 174s | 10 | 47 | PASS | REVIEW / XQW1 pending |

Không đăng YouTube. Bản REVIEW chưa có watermark XQW1 vì máy không có private config và registry gốc. Chỉ phát hành ở máy có registry gốc sau kiểm thử lại. Phụ đề KC01 chia mốc theo WAV và khoảng ngắt, chưa căn chỉnh từng từ bằng ASR. Bước tiếp theo sau duyệt: bảo toàn ba mã, cấp dấu bản quyền và QA bản phát hành theo COPYRIGHT-GUARD.md, hoặc chọn mã Matrix mới cho lô 2.

## Matrix 57 · Lô 01/19 · 21/12/2026

Nguồn: `matrix/Matrix-Co-Tuong-60-Shorts(2).xlsx`, bản cập nhật riêng của nhánh. Giữ nguyên từ khóa, tiêu đề nguồn, dữ liệu vidIQ, sheet đối thủ và giờ nghiên cứu cũ. Các ô tiến độ dưới đây dùng `REVIEW XQW1`. Không ghi URL YouTube khi chưa có video trên Studio.

| Mã | Chủ đề | Giây | Khung | Nước hợp lệ | Cue SRT | OCR khung / ASR đoạn | LUFS / dBTP | QA preview / Phát hành |
|---|---|---:|---:|---:|---:|---:|---|---|
| CT001 | Cờ thế: Ăn Xe hay rút ngòi Pháo | 53 | 1590 | 5 | 14 | 41 / 7 | −15,55 / −1,35 | PASS / REVIEW XQW1 |
| CT003 | Cờ tàn: Tốt qua sông tiến hay ngang | 53 | 1590 | 2 | 12 | 40 / 7 | −15,63 / −1,26 | PASS / REVIEW XQW1 |
| CT004 | Đường phố mô phỏng: Bỏ Mã bình Xe | 54 | 1620 | 4 | 13 | 40 / 6 | −15,74 / −1,32 | PASS / REVIEW XQW1 |

Đã dựng tuần tự 1080×1920, 30 FPS CFR, dùng bàn 2D/quân ngọc dập khối của V5, TTS preset nội bộ và nhạc/hiệu ứng từ engine. Fairy-Stockfish kiểm từng nước và nhãn chiếu trong hai nhánh. Cổng tên MC chạy trước TTS và sau render trên tệp hoàn chỉnh (đủ OCR, ASR, SRT, JPG, JSON, timeline); `verify_preview` giải mã toàn bộ, kiểm thời lượng, SRT và đo độ lớn âm. Đã mở thumbnail và ba khung đầu/giữa/cuối từng clip. Soát âm thanh bằng ASR và đo tín hiệu, không thay cho lượt nghe thủ công để phát hành. Đã chỉnh nhãn chung trên CT001 và CT003 rồi QA lại.

Bốn tệp mỗi clip lưu riêng tư ngoài Git và giao qua Drive/ChatGPT. Không có cấu hình và registry XQW1 gốc trên máy dựng, không tạo thay thế. Sau chỉ đạo bổ sung, 3/3 đã tải lên YouTube Studio đúng kênh, với tiêu đề, mô tả, tags và SRT tiếng Việt; xác minh trạng thái **Riêng tư**, chưa hẹn công khai. Không ghi ID video riêng tư lên Git. Giờ phát hành theo chỉ đạo cuối: **21:00 Asia/Ho_Chi_Minh**, tối đa một Short mới/ngày sau video dài 20:00, chỉ sau QA phát hành, đối chiếu lịch có sẵn. Gắn Video liên quan đúng chủ đề, chỉ khi video dài đủ điều kiện hiển thị, không công khai trước giờ. Không đăng Facebook, không merge main.

Loại CT002, CT007, CT011 khỏi hàng 57; giữ nguyên KC01–KC03. Trong 57 mã: **3 preview đã dựng, 54 chưa dựng, 0 đã hẹn YouTube**. Lô kế: **CT005, CT006, CT008**.

## Matrix 57 · Lô 02/19 · 21/12/2026

| Mã | Chủ đề | Giây | Khung | Nước | Cue SRT | OCR khung / ASR đoạn | LUFS / dBTP | Phát hành |
|---|---|---:|---:|---:|---:|---:|---|---|
| CT005 | Chân Mã | 53 | 1590 | 4 | 12 | 40 / 6 | −15,77 / −1,30 | REVIEW XQW1 |
| CT006 | Song Pháo | 54 | 1620 | 2 | 11 | 40 / 7 | −15,75 / −1,12 | REVIEW XQW1 |
| CT008 | Xe đấu Tốt | 54 | 1620 | 7 | 14 | 43 / 9 | −15,84 / −1,21 | REVIEW XQW1 |

Đã dùng `prepare --episode`, `klib.speech`, `render`, `namegate post` và `verify_preview` trên từng video. Ba tệp MP4 đều qua giải mã toàn bộ, Namegate đủ lớp và kiểm biên SRT; mở bìa và ba khung thật. Kiểm engine xác nhận CT005 nhảy phải không hợp lệ khi còn Xe chắn, CT006 chỉ dời Pháo trước tạo chiếu, CT008 nhịp chiếu chỉ xảy ra khi Tốt vào lộ giữa và tiến sát Tướng trong nhánh minh họa. Không coi kiểm ASR/tín hiệu là đã nghe thủ công.

**Tổng: 6/57 preview, 51 chưa dựng; 6/6 đã xác minh trong YouTube Studio ở trạng thái Riêng tư; 0 đã lên lịch công khai.** Lô 02 đã giao bốn tệp riêng tư mỗi mã, rồi tải ba video lên đúng kênh. Tiêu đề, mô tả, tags và bản SRT Tiếng Việt do kênh cung cấp đã lưu; không công khai trước khi đủ XQW1. Lô 03 tiếp **CT009, CT010, CT012**. Chỉ hẹn 21:00 Việt Nam khi có bản phát hành được xác minh XQW1 bằng sổ gốc. Không làm lại KC01–KC03, không merge main.
