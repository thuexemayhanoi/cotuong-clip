# Quy tắc dự án
Dùng tiếng Việt. Không tự đăng, mua dịch vụ, chạy định kỳ hoặc sản xuất hàng loạt. Luôn ghi AI đấu AI cho giải máy. Bảo vệ kỳ phổ gốc, kiểm từng nước và tách biến khỏi thực chiến. Không đưa nhạc, giọng, trọng số hoặc video ngoài vào Git. Duyệt nguồn, quyền và chất lượng sáng tạo riêng trước phát hành.

## Luật tên MC (vĩnh viễn, áp dụng cả Autopilot)
Cấm tuyệt đối hiển thị hoặc đọc tên MC trong mọi video dài và Shorts: lời đọc, phụ đề, chữ trên hình, mở đầu, kết thúc, nhánh phân tích, bìa, SEO. Preset giọng mang tên MC chỉ dùng nội bộ (khóa `preset`, `voice`). QA Gate `klib/namegate.py` là bắt buộc: `pre` trước TTS và render (speech, studio, autopilot tự gọi), `post` sau render trên bản giao (OCR mọi cảnh, ASR lời thật, phụ đề, timeline, SEO, bìa) ghi `<tên>.namegate.json`. Gặp tên MC là QA FAIL (nghi ngờ chưa xác nhận là REVIEW, cũng chặn giao): sửa kịch bản, dựng lại, chạy lại cổng. Đóng gói và giao chỉ nhận video có `namegate.json` PASS, đủ lớp, khớp sha256. Không nới cổng để qua QA.

## Bản quyền video
Đọc COPYRIGHT-GUARD.md. Với video sở hữu hợp lệ, mọi đầu ra mới phải có watermark XQW1 và hồ sơ SHA-256 + dHash, kiểm giải mã trước QA/phát hành. V5 và skill Shorts đố thế cờ tự nhúng; các luồng dựng cũ khác phải chạy lệnh mark vào tệp MP4 mới rồi QA lại. Không công khai cấu hình riêng, registry, sidecar chứa điện thoại. Không nhúng watermark lên footage chưa rõ quyền, không tự đăng, không xóa/ghi đè clip đã đăng. Không coi kết quả giải mã là bằng chứng duy nhất hoặc tự động tố cáo.

## V6 · Hán Sở Tranh Hùng
Đọc V6_CHECKPOINT.md trước khi làm. Bàn 2D V5 đã duyệt giữ nguyên (màu, quân, chữ Hán, 楚河漢界, luật, giọng); chỉ thêm khung 3D trái và bảng phải. Master Timeline V5 là nguồn thời gian duy nhất: va chạm 3D phải trùng hit_frame (≤1 khung), không chiếu nước tương lai trước lời bình, nhánh biến luôn có nhãn và trở về thế gốc. Phần 3D là minh họa nghệ thuật, luôn có nhãn trên khung; dữ kiện lịch sử ghi tách ở CHARACTER_BIBLE.md. Bảng phải chỉ dùng dữ liệu máy thật. API Claude có trần riêng, ghi sổ `v6/evidence/api_cost_ledger.jsonl`, đọc khóa từ biến môi trường, không in hay commit khóa. Không sửa repo cờ vua.
