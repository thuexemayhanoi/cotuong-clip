# Nhất tốt định càn khôn • Ván máy số 02
Bản duyệt V2. Kịch bản thủ công trong data/storm.txt gắn với data/pilot.pgn. Không gán cho ván khác. Mỗi dòng gồm số lượt, tùy chọn dấu hai chấm và đường diễn thử ICCS phân cách bằng dấu phẩy, sau đó từng cụm lời dẫn cách nhau bằng dấu đứng. Các lượt không có câu vẫn phát đủ chuyển động và tiếng quân. Khi hết biến, bàn trở lại thế cũ trước khi chạy tiếp. Điểm chỉ hiển thị ở tuyến chính.

## Dựng lại
Trên Linux x86-64 có libseccomp.so.2, Python 3.12, FFmpeg, Noto Core và Noto CJK, chạy bash storm.sh từ thư mục dự án. Cần CPU hỗ trợ int8 phù hợp. Chạy riêng trong bản sao sạch để tránh thay đổi out/AI.json của dự án khác. Bản gốc đã chạy các công đoạn riêng trên CPU. Chưa chạy lại script cài đặt từ máy trống. Giọng có biến thiên giữa các lần tổng hợp. Bộ nhớ đệm theo câu giữ bản thu cũ khi văn bản không đổi. Cần kiểm tra đoạn phát âm, nhịp ngắt, âm lượng và quyền sử dụng trước phát hành.
 
## Ghi công và giới hạn
Hai nhân vật hư cấu, máy Fairy-Stockfish và Pikafish, không phải danh thủ thật. Trọng số Pikafish có hạn chế thương mại như RESEARCH.md. Nhạc đệm, tiếng sấm, tiếng quân tạo bằng xử lý tín hiệu. Dùng preset Hải Đăng, không nhân bản MC. VieNeu 3.8.7, https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo và https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX. Bản này không dùng giọng Piper. Sau khi tải tài nguyên, tiến trình TTS tắt telemetry và khóa kết nối mạng bằng seccomp. Không có chức năng đăng hoặc chạy hàng loạt.

## Đầu ra
out/Van02.mp4, out/NhatTot.srt, out/NhatTot.json. Mốc thời gian dùng khung 30 Hz. test_storm.py kiểm đường chính 152 lượt, 8 nhánh, timeline, thời lượng, giải mã. Đây là kiểm tra kỹ thuật. Những nhận xét về ý đồ là lời giải thích thế cờ. Nhánh thử chỉ minh họa một khả năng.
