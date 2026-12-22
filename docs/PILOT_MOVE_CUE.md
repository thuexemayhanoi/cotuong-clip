# Thanh nhãn nước cờ · pilot

Tách chữ khỏi bàn cờ và dành lề phải cho bản dọc. Bản dọc đợi `hit_frame` của Master Timeline rồi mới đổi nhãn, kể cả khi điểm đáp xuống nằm giữa hai lô khung. Bản ngang V6 bổ sung nhãn chiếu/chiếu bí cho biến minh họa khi quân đã đáp xuống. Không thêm mũi tên vì renderer đã có, không đổi nguồn thế cờ, luật, mặt bàn xanh ngọc, 3D, giọng đọc hay watermark.

- Nguồn ý tưởng: nguyên tắc nhãn theo nhịp và vùng an toàn hai tỷ lệ của Explainer Video; mã của nhánh là hiện thực riêng.
- Bản nền: `claude/v6-han-so-tranh-hung` tại `2104d7b`. Không sửa V7 hay main.
- Test cục bộ: `python -m unittest klib.test_move_cue -v`; `python -m py_compile klib/studio.py v6/ui.py`. Không tạo hoặc đăng MP4. Cần kiểm một đoạn xuất hoàn chỉnh theo quy trình QA hiện có trước khi dùng cho các tập thật.

## QA vòng hai · phụ đề không lộ kết quả sớm

- Phụ đề gắn vào một nước được giữ trống cho tới đúng `hit_frame`, rồi mới hiện nguyên câu. Áp dụng bản ngang/dọc V5, V6 và SRT do V5 xuất; cảnh không có nước đi vẫn hiện lời từ đầu. Nếu một lô khung lặp cắt qua `hit_frame` thì tách lô tại đúng mốc đó.
- Không đổi lời đọc/TTS, âm thanh va chạm, chữ của kịch bản, kỳ phổ, vẽ bàn hoặc watermark. Không xuất hay phát hành clip từ nhánh thử.
- SRT đoạn trích V6 giữ mốc đáp quân đã quy đổi theo khung bắt đầu đoạn; nếu đoạn kết thúc trước mốc đáp thì không có cue tiết lộ. Dấu phiên bản khung hình tính cả nội dung `klib/move_cue.py` để cache bản cũ không che lỗi.
- Đã chạy 5 unit test vùng an toàn/timing và kiểm riêng bằng Pillow trên đúng hàm vẽ phụ đề (bàn và diễn viên dùng ảnh thay thế): lời chiếu tướng/chiếu bí, ba khung trước/đúng/sau mốc 16 và 17, thêm mốc 42 nằm giữa lô khung lặp. Kiểm sáu đoạn cắt SRT V6, gồm đoạn kết thúc trước/trùng mốc đáp và đoạn bắt đầu sau mốc đáp. Chưa render lại toàn bộ S01/S04, chưa xác nhận lại bản phát hành.
