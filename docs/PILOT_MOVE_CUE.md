# Thanh nhãn nước cờ · pilot

Tách chữ khỏi bàn cờ và dành lề phải cho bản dọc. Bản dọc đợi `hit_frame` của Master Timeline rồi mới đổi nhãn, kể cả khi điểm đáp xuống nằm giữa hai lô khung. Bản ngang V6 bổ sung nhãn chiếu/chiếu bí cho biến minh họa khi quân đã đáp xuống. Không thêm mũi tên vì renderer đã có, không đổi nguồn thế cờ, luật, mặt bàn xanh ngọc, 3D, giọng đọc hay watermark.

- Nguồn ý tưởng: nguyên tắc nhãn theo nhịp và vùng an toàn hai tỷ lệ của Explainer Video; mã của nhánh là hiện thực riêng.
- Bản nền: `claude/v6-han-so-tranh-hung` tại `2104d7b`. Không sửa V7 hay main.
- Test cục bộ: `python -m unittest klib.test_move_cue -v`; `python -m py_compile klib/studio.py v6/ui.py`. Không tạo hoặc đăng MP4. Cần kiểm một đoạn xuất hoàn chỉnh theo quy trình QA hiện có trước khi dùng cho các tập thật.
