# KLIB-CP15 • 17/12/2026 • Tập phối 60/30/10 • REVIEW, chưa render

Tiếp nối CP14 (43b6989) trên nhánh claude/charming-thompson-ggiotd. Chủ kênh duyệt phối ba chất: 60% A kiếm hiệp phân tích, 30% B phim chưởng đấu trí, 10% C Phong Thần sát cục. Hải Đăng làm MC xuyên suốt. Cùng ván rapid/first AI đấu AI (Xích Long gặp Huyền Cơ), 276 lượt, cùng mốc và nhánh biến PV01. Không đổi nước, cấu hình thi đấu, luật hay biên bản.

- [Kịch bản M](klib/scripts/vo/M.txt): 222 câu, 3363 từ, tỷ lệ từ A 59,1% / B 30,5% / C 10,4%. Câu C chỉ ở 6 cửa sổ sát cục (42–47, 68–91, 99, 176–179, 231–233, 274–276). 8 tên chiêu lấy từ [chieu.csv](klib/evidence/CP14/chieu.csv), mỗi tên đúng lượt trong bảng. Không có số liệu ngoài lời PV01 cùng lượt. Câu mở đầu ghi hai cao thủ máy.
- Giọng một MC, tốc độ theo vai trò câu 1,00 / 1,05 / 0,96, nhiệt độ như CP14. Nhạc: lượt dưới 20 và từ 176 nền A, trung cuộc nền B, cửa sổ có câu C chuyển nền C, đổi nền vào mềm 0,4 giây.
- Mã: `klib/mix.py` kiểm kịch bản, gắn mã và đo tỷ lệ thời lượng. `story.episode("M")`, stage, studio, score, videoqa nhận style M. score.mix dừng nếu thời lượng ngoài A 55–65%, B 25–35%, C 7–13% hoặc ngoài 900–1200 giây.
- Kiểm thử: 38 đạt, 2 bỏ qua vì cần out/v5. Chạy khô từ klib/evidence/first.pgn: 326 cảnh, 8 chiêu đúng lượt, validate đạt và bắt được giọng sai. Hiệu chỉnh tốc độ Hải Đăng từ PV01 đã render (324 cảnh, 1101,8 giây): 4,37 từ/giây. Mô phỏng phối tiếng M: 1036,4 giây (17:16), thời lượng A 62,8% / B 27,1% / C 10,1%, 12 lần đổi nền. Vượt 20 phút nếu giọng chậm hơn khoảng 17%.
- Kịch bản viết bằng Claude API từ lời PV01 đã kiểm, đọc soát các lượt 0, 12, 42, 68, 74, 78, 88, 90, 99, 178 và 276. Người duyệt cần đọc hết lời trước khi tổng hợp giọng.
- Sửa KLIB-V5.md: ván masters Đen thắng ở lượt 288 bằng xe chiếu bí sau khi pháo dạt biên, đối chiếu editorial.py và QA-V5.
- [Matrix 100 tập](MATRIX_100.md): chủ kênh duyệt ba điểm. Đã đổi tên kỳ thủ sang Xích Long và Huyền Cơ, đặt trần 20 phút cho P1, gắn PV01M vào A01, rapid/return vào A05. 43 ô đổi, 0 lỗi công thức, giữ nguyên định dạng.
- BLOCKED trong container cloud: thiếu out/v5/rapid/first và out/v5/first-deep (gói duyệt), model VieNeu, Fairy. Chưa có MP4, chưa nghe, chưa phát hành, không chạy hàng loạt.

# KLIB-CP14 • 17/12/2026 • Chờ duyệt A/B/C

Tiếp nối main 9bcb213 sau PR #1 trên nhánh codex/phong-van-commentary-cp14. Giữ V5 CP13 và Shorts đố thế. Không can thiệp lựa chọn nước, cấu hình thi đấu hoặc luật.

- Ba MP4 80 giây, 20 cảnh cùng ván AI đấu AI Xích Long gặp Huyền Cơ, hai biến xác minh từ log độc lập. [QA và mốc xem](QA-CP14.md) · [Đo thời gian](BENCHMARK.md) · [Hash và số liệu](klib/evidence/CP14/compare.json).
- 108 tên chiêu gắn điều kiện và ví dụ truy vết được, 3 giọng nam VieNeu, 3 bản nhạc tổng hợp. Matrix giữ 21 sheet, thêm cột chọn và duyệt MC. Autopilot tiếp nhận từng dòng. [Hướng dẫn](README.md).
- 34 kiểm thử qua với gói chứng cứ. Hồi quy V3 và bộ kiểm thử luật hiện có đều đạt. Giữ nguyên giới hạn WXF trước đây. Không nhập sách, huấn luyện hoặc thay đổi mạng.
- Chờ người xem chọn phong cách và đánh giá giọng, nội dung cùng độ rõ trên điện thoại. Chưa dựng tập 15–20 phút theo CP14, chưa chạy hàng loạt hoặc phát hành.

# V5 • CP13 • Bàn giao kỹ thuật ngày 17/12/2026

[QA-V5](QA-V5.md) ghi các mốc xem phim, ba biên bản và số liệu đối chiếu. [BENCHMARK](BENCHMARK.md) ghi cấu hình CPU, thời gian và phạm vi từng phép đo. Phim đã qua QA tự động, vẫn để REVIEW. Không xuất bản hoặc sản xuất hàng loạt. Bước còn mở là duyệt hình, nghe MC, thẩm định bình cờ, xác nhận quyền nhân vật và xử các ngoại lệ WXF. Ván control giữ dấu * và Pikafish chỉ dùng nghiên cứu. Chưa nhập sách hay huấn luyện NNUE.

# Nhật ký 16/12/2026
1. Chọn bản XQipu 33 nửa nước. Nguồn Paper Generals đảo hai lượt Đen ở hiệp 12 và 13. Không gán ngày hay đội khi chưa thống nhất. Đã tải thử Pikafish, Fairy và hai giọng Piper trên CPU.
2. Cả hai engine đã chạy trên CPU. Đã xác minh 33 lượt, ba đáp án sau 17 và 2 lượt bắt buộc trước đó.
3. Đã chạy 10 ván. Chọn ván số 2, sửa gốc tọa độ rồi dựng lại toàn bộ Arena.
4. Dựng hai phim dài, Shorts và mẫu A/B/C. Đã kiểm tra giải mã 3 MP4 và nhận dạng ảnh xuất phát. Kết quả 10–0 cho Pikafish ở cấu hình thử. Ván 2 đạt 71 điểm. Chưa chạy runner GitHub, chưa duyệt giọng hoặc thương mại. Không đăng.

## V3 • 16/12/2026
- Khôi phục từ V2 trên GitHub. Không còn MP4 cũ trong vùng làm việc mới.
- Tách vùng phát tham khảo, thiết kế nhân vật mới. Tái đấu trùng 153 trạng thái, kiểm 8 nhánh.
- Render thử 76,2 giây. Điều chỉnh chuyển động, chữ, đỉnh âm thanh. Render phân đoạn và kiểm lại bằng qa3.py. Xem V3.md.

## V5 từ CP07 • Kỳ Đài Phong Vân
Nhánh codex/xiangqi-knowledge-library-v5. Tái kiểm biên bản đã chạy và SHA của hai nhật ký UCI theo từng ván. Kết quả chỉ áp dụng cho cấu hình đã ghi.

- KLIB-CP10a • Lưu biên bản AI đấu AI và kiểm 719 lượt trên nền CP07 — xem KLIB-V5.md.

- KLIB-CP07b • Đối chứng NNUE và tách hai tiến trình Pikafish — xem KLIB-V5.md.

- KLIB-CP11a • Khôi phục đoạn bình cờ và đối chiếu tiếng hình với nhật ký — xem KLIB-V5.md.

- KLIB-CP03b • Xác minh chỉ mục và thử đọc XQF v10 với nhánh riêng — xem KLIB-V5.md.

- KLIB-CP11b • Kỳ Đài Phong Vân và ba Shorts kiểm hình tiếng — xem KLIB-V5.md.

- KLIB-CP09a • Tuyển ván theo chiến thuật và lưu chuỗi cần trọng tài — xem KLIB-V5.md.

- KLIB-CP08 • Định nghĩa 16 hồ sơ chưa kiểm chứng — xem KLIB-V5.md.

- KLIB-CP10b • Ghi nhận ván 288 lượt kết thúc bằng chiếu bí — xem KLIB-V5.md.

- KLIB-CP04 • Mở kho SQLite đã kiểm, phiên bản khai cuộc và tra cứu khi đấu — xem KLIB-V5.md.

- KLIB-CP05 • Chứng cứ tàn cuộc và hậu kiểm chiến thuật — xem KLIB-V5.md.

- KLIB-CP12 • Dựng phim 18 phút 22 giây và ba đoạn AI đấu AI — xem KLIB-V5.md.

- KLIB-CP06 • Giữ danh trận chờ duyệt và phục hồi kỳ phổ AI có chứng cứ — xem KLIB-V5.md.

- KLIB-CP10c • Cảnh báo đuổi cùng quân khi lặp thế lần thứ ba — xem KLIB-V5.md.

- KLIB-CP09b • Đối chứng bốn cấu hình và tối ưu tra khai cuộc — xem KLIB-V5.md.

- KLIB-CP13 • Bàn giao Autopilot từng dòng, Matrix, báo cáo và chứng cứ QA — xem KLIB-V5.md.
