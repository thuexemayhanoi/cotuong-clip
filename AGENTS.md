# Quy tắc dự án
Dùng tiếng Việt. Không tự đăng, mua dịch vụ, chạy định kỳ hoặc sản xuất hàng loạt. Luôn ghi AI đấu AI cho giải máy. Bảo vệ kỳ phổ gốc, kiểm từng nước và tách biến khỏi thực chiến. Không đưa nhạc, giọng, trọng số hoặc video ngoài vào Git. Duyệt nguồn, quyền và chất lượng sáng tạo riêng trước phát hành.

## Quy tắc bắt buộc: giọng MC nội bộ, không công khai tên

- Giữ nguyên preset VieNeu `MC = "Hải Đăng"`, các cấu hình giọng, tốc độ, nhiệt độ, nhịp đọc và model đang được duyệt. Đây là tên định danh nội bộ của giọng TTS, không phải tên người dẫn trước khán giả. Không xóa hoặc đổi preset chỉ để tránh xuất hiện tên trên video.
- Cấm tuyệt đối đọc, viết hoặc hiển thị tên MC (Hải Đăng, Hải-Đăng, HảiĐăng, Hai Dang và các biến thể chữ hoa/thường, khoảng trắng, Unicode) trong mọi video dài, Shorts, intro/outro, lời bình, nhánh phân tích, phụ đề, chữ trên màn hình, tiêu đề, ảnh bìa và metadata công khai. Không dùng tên MC làm câu chào, câu kết hoặc cách giới thiệu người dẫn. Chỉ được giữ tên trong cấu hình giọng và tài liệu kỹ thuật nội bộ.
- Nội dung bình luận vẫn phải giữ phong cách kiếm hiệp/phim chưởng đã duyệt; không thay đổi giọng để né kiểm tra, không thay đổi kỳ phổ, sự kiện lịch sử, thông tin kỳ thủ hoặc phân tích engine.

### QA Gate bắt buộc cho mọi tập, mọi lô, mọi agent

1. Trước TTS/render: gọi và duy trì `klib.public_guard.require_public` cho kịch bản TXT, JSON, nhánh biến, tiêu đề, dữ liệu dựng và toàn bộ lời đọc. Chỉ miễn trường metadata kỹ thuật `preset` trong plan/timeline; không miễn nội dung công khai. Không bỏ qua gate khi dùng Autopilot, render lại, cache, preview hoặc chuyển agent.
2. Sau render: kiểm timeline và SRT bằng gate; kiểm thêm chữ thực tế trên hình (OCR) và lời thực tế trong MP4 (ASR/đối chiếu nghe) khi có công cụ hoặc bằng chứng phù hợp. Phải kiểm cả mở đầu, kết thúc, các nhánh và Shorts; không chỉ kiểm kịch bản. Nếu kiểm tra thực tế chưa thực hiện được thì ghi REVIEW, không báo QA PASS hoàn chỉnh. Không dùng API trả phí hoặc tải video ra dịch vụ bên ngoài khi chưa được phép.
3. Phát hiện tên MC ở bất kỳ đầu ra công khai nào: QA FAIL/HOLD, dừng xuất bản, truy nguồn lỗi (template, kịch bản, metadata, cache hoặc video cũ), sửa đúng nội dung và dựng lại tập bị ảnh hưởng. Giữ nguyên preset; không ghi đè thành phẩm gốc chưa có bản sao. Kiểm lại toàn bộ đầu ra của tập trước khi chuyển REVIEW để chủ kênh duyệt.
4. Với video cũ, rà soát theo lô được duyệt và lập danh sách PASS/FAIL/REVIEW từng tập; không tuyên bố đã sửa các MP4 chưa thực sự kiểm tra hoặc dựng lại. Không tự xuất bản, chạy hàng loạt, kích hoạt workflow hoặc dùng dịch vụ trả phí trái quy tắc dự án.
5. Khi sửa bộ dựng, giọng đọc, template hoặc QA: chạy `python -m unittest klib.test_public_guard -v` và các kiểm thử hồi quy liên quan. Báo cáo số test thực chạy, commit, các tập bị ảnh hưởng, kết quả QA thực tế và blocker trong CHECKPOINT.md. Không vô hiệu hóa gate để ép PASS.
