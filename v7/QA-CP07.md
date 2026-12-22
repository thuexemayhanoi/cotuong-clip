# CP07 — nâng toàn bộ mục thị giác dưới 6 của khung giao chiến trái

Ngày 21/12/2026. Nền `184b92215c9d646f6ca40afd76460929e98363ee` (V7 CP06). Chỉ sửa đường dựng V7, không thay luật cờ, kỳ phổ, bàn ngọc V5, phụ đề, giọng hoặc nhánh sản xuất Shorts. Không merge main.

## Nâng cấp

- Bật mặc định cận cảnh CP06 (14 mẫu giáp, vật cưỡi, bộ xương, góc máy) cho cả reel, LD01 và `v7.layer` phim dài. Có thể tắt cận cảnh bằng `XQ_CLOSEUP=0`; muốn đối chứng đúng CP06 dùng SHA nền.
- Va chạm: chia hiệu ứng thép, kỵ binh/xe, giậm đất, đá Pháo. Giảm chói ở thân quân; vệt đá lấy từ đường bay chiếu qua camera hiện tại. Bên bị bắt phản ứng mạnh hơn, giữ tư thế 19 khung trước mờ dần, không mờ trước chạm. Không đổi hit_frame.
- Máy quay: kiểm thêm neo đầu vũ khí, chân, bánh xe, đuôi, vòi và tai. Cùng ảnh được thu vào lớp trái 504×526 mà không cắt neo; tránh nhãn lặp khi chạm vùng đầu, bổ sung dải kết quả khi thiếu, nền đệm hai bên mờ/tối thay cho kéo giãn cột pixel. Không kéo giãn quân.
- Cache fingerprint tính cả motion, quality và capture để không tái dùng ảnh của thuật toán khác. Probe kiểm cả khung va chạm chính, phát lại, phản ứng. Cổng `visual_qa` xác minh SHA JPEG, khung, FEN, kết quả, neo rig và thời điểm; không thay cổng QA phát hành.

## Đánh giá trực tiếp ảnh render CP07 (thang 10, định tính nội bộ)

| Hạng mục dưới 6 trong V6 | V6 QA | CP07 ước lượng qua mẫu | Cơ sở / giới hạn |
|---|---:|---:|---|
| Thiết kế quân | 5 | 7 | 14 mẫu hai phe, giáp rõ, vẫn tạo hình cách điệu |
| Động tác | 5 | 6,5 | Trình tự thật trước/chạm/phản ứng/phát lại; thú còn hơi cứng |
| Giao chiến | 4 | 7 | 7 loại quân bắt quân thật, rõ điểm chạm và phản ứng; chưa kiểm va chạm toàn mesh |
| Máy quay | 5 | 7 | Cận cảnh, theo ngòi, kiểm neo đầu/vũ khí/chân; khung compact nhỏ hơn |
| Điện ảnh | 5 | 6,5 | Có nhịp đòn/phản ứng, nền và bố cục gọn hơn; nền vẫn là matte nhiều lớp |

Điểm trên chỉ chấm lớp hình và chuỗi khung xuất thật, không phải nghiệm thu phim hoàn chỉnh. Không đổi các điểm QA lịch sử trong `QA.md` hoặc `matrix.json`. Không tuyên bố điểm âm thanh mới; không đánh giá mới trên điện thoại thật. Điểm 6 là ngưỡng đánh giá nội bộ, không phải đảm bảo độc lập.

## QA thực tế

Chromium headless CPU SwiftShader, Three.js lockfile gốc, không API trả phí. Dựng trước 42 khung CP06 và sau 91 khung probe CP07, thêm gallery 14 mẫu; mở xem bản so sánh, các chuỗi trước/chạm/sau/phát lại. Dựng đủ **1.260 JPEG 560×912 / 30 fps / 42 giây / 7 cảnh**. `visual_qa --mode full` PASS: 7/7 mốc chính lệch 0, 7/7 mốc phát lại tại khung 87 mỗi cảnh; min khoảng đầu trong vùng an toàn 45,54 px, min neo dáng trong ảnh 15,74 px, khoảng hai đầu nhỏ nhất 156,01 px; sai số neo vũ khí 0,000000 (làm tròn 6 chữ số, chỉ 4 loại có kiểm neo). Kiểm SHA ảnh và thế cờ thật 7 cảnh. Không suy diễn các neo thành va chạm tam giác.

Ghép thử riêng từng lớp trái cuối cùng: 7/7 video 504×526, 30 fps, 180 khung/cảnh, không lệch hit. Mở xem khung compact sau lần sửa nền đệm và nhãn. Không ghép phim hoàn chỉnh/audio/xuất bản trong CP07.

- [Đối chứng ảnh thật CP06 / CP07](evidence/cp07-compare.jpg)
- [Probe 91 khung](evidence/cp07-probe.json)
- [Full 1260 khung](evidence/cp07-full.json)
- [Lớp compact cuối](evidence/cp07-compact-final.json)

Đợt test: 8/8 JS; Python 112 passed, 2 skipped, 1 warning, 2 subtests passed. Thiếu gói đo sâu c01b và Fairy-Stockfish ngoài nên bỏ qua 2 ca như CP06. Không sửa cổng tên MC hay XQW1.

## Bước tiếp theo

Sử dụng `python -m v7.layer LD01` trên máy có Master Timeline V5, hoặc `python -m v7.plan` rồi `node v7/capture.mjs reel full` và `python -m v7.visual_qa --mode full`. Ghép bản mới, kiểm đầy đủ âm thanh, mốc cờ, namegate OCR/ASR, XQW1 dùng đúng registry gốc, và xem bản hoàn chỉnh trước phát hành. CP07 chỉ QA lớp hình trái; không có cấu hình bản quyền gốc ở máy thử, không phát hành/đăng tự động. Không cần sản xuất lại Shorts hiện có.
