# Loạt Shorts khai cuộc 170–175 giây

Ba bài đầu lấy chủ đề CT002, CT007 và CT011 trong Matrix SEO ngày 21/12/2026. Kỳ phổ do dự án tự soạn, từng nước được kiểm bằng engine pyffish. Các thế so sánh trở về đúng FEN gốc. Dùng bàn ngọc và quân V5 trong khung dọc 1080×1920, tiếng tổng hợp VieNeu mặc định của dự án, không hiện tên người dẫn.

Chuẩn bị môi trường theo README và klib/setup-voice.sh. Cài thêm opencv-python-headless và faster-whisper vào môi trường render nếu chưa có. Cài tiếng Việt cho tesseract và tải mô hình ASR base/small theo quy trình namegate. XQ_WHISPER_DIR là đường dẫn chứa các model ASR cục bộ.

Từ gốc repo:

```bash
python -m klib.opening_short.prepare
cache/v5/tts/bin/python -m klib.speech out/opening/KC01.plan.json
python -m klib.opening_short.render KC01
python -m klib.namegate post out/opening/KC01/KC01.mp4 --threads 4
```

Chạy tương tự KC02 rồi KC03. Mỗi bài 1 lần, giữ bản cũ khi cần dựng lại. Đầu ra riêng trong out/opening/<mã> gồm MP4, SRT, JPG, JSON SEO, timeline và QA. SRT lấy mốc bắt đầu/kết thúc tiếng thật theo WAV, chia câu theo từ có timestamp ASR khi mô hình sẵn sàng. Đối chiếu từng cue nếu chuẩn bị phát hành.

## Phát hành

Dựng tại máy chưa có private config và registry XQW1 chỉ tạo bài xem trước REVIEW, chưa phát hành. Không tạo registry mới hoặc dùng giá trị mẫu. Tại máy có registry gốc, chủ dự án cấp watermark bằng công cụ copyright_guard rồi QA lại bản mới theo COPYRIGHT-GUARD.md. Không tải clip, model, WAV, registry lên Git. Không tự đăng YouTube.
