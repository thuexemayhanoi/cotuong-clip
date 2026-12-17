# Kỳ Đài Phong Vân • nghiệm thu nội bộ V5

Ngày 17/12/2026 theo giờ UTC của máy chạy. Tiếp nối CP07 ở bbea3a2. Trạng thái **REVIEW**. Đã kiểm kỹ thuật cho một tập và ba Shorts từ ba ván AI đấu AI. Chưa duyệt phát hành, chưa chạy hàng loạt. Không đăng YouTube, không dùng API trả phí.

## Xem thử

| Mã | Tệp | Mốc nên xem | Nội dung cần đối chiếu |
|---|---|---|---|
| PV01 | Bốn lần chiếu | 01:03 | Bàn thế gốc bên trái, biến khác nước thứ 13 trên bàn chính |
| PV01 | Bốn lần chiếu | 03:59 | Hai pháo khác phe mượn cùng một xe đen ở e6 |
| PV01 | Bốn lần chiếu | 07:15 | Lần thứ tư xe đen chiếu dọc g5–g0, sau đó đổi xe |
| PV01 | Bốn lần chiếu | 12:30 và 17:55 | Pháo bắt tốt ở lượt 176 và thời điểm đủ 100 lượt không bắt quân |
| S02 | Lần chiếu thứ tư | Lượt 84–91 | Xe đỏ phải về f0, xe đen ăn xe, tướng đỏ bắt lại |
| S03 | Đổi cả xe lẫn pháo | Lượt 31–37 | Pháo mượn xe h5. Hai xe và hai pháo rời bàn |
| S04 | Tướng làm ngòi | Lượt 282–288 | Pháo đen lấy tướng đỏ ở f1 làm ngòi rồi dạt ra biên mở đường xe chiếu bí |

Tệp MP4, SRT, ảnh JPG và SEO JSON cùng mã trong out/v5. Bản xem nhanh PV01-mobile.mp4 đã giải mã toàn bộ ở 960×540, 30 fps, 33.054 hình. Mọi số kiểm bàn bên dưới dùng bản gốc. Các tên nhân vật là vai diễn. Phong cách thi đấu riêng của 16 hồ sơ chưa được chứng minh.

## Ba biên bản chính

| Ván Fairy NNUE | Đỏ | Đen | Thể thức | Lượt | Chiếu | Ăn | Depth trung vị | Kết quả máy | Điểm tuyển |
|---|---|---|---|---:|---:|---:|---:|---|---:|
| rapid/first | Xích Long | Huyền Cơ | 10+5 | 276 | 11 | 18 | 28 | Hòa | 76 |
| rapid/return | Huyền Cơ | Xích Long | 10+5 | 256 | 6 | 19 | 26 | Hòa | 63 |
| masters | Xích Long | Huyền Cơ | 5 triệu nodes/lượt | 288 | 38 | 28 | 23 | 0–1 | 94 |

Hai ván Rapid được khôi phục từ checkpoint và phát lại với đầy đủ nhật ký. Ván masters chạy tiếp trên V5. Phim được chốt theo bảng tuyển đầu, ưu tiên câu chuyện bốn lần chiếu và so sánh biến. Ván masters kết thúc sau đó đứng đầu bảng cuối, được chọn cho S04. Điểm là thước đo phục vụ biên tập có thưởng sát cục và trừ lặp. Các dấu hiệu thí quân, bẫy và phối hợp quân cần xác nhận bằng phân tích. Chưa có cơ sở xếp hạng Elo hay tuyên bố danh hiệu cao thủ.

Đã kiểm **820/820** lượt, PGN và JSON cùng hai nhật ký UCI mỗi ván. Mỗi thế có lịch sử, bên đi, nước hợp lệ, FEN trước và sau, bestmove chính thức, PV, điểm theo bên đi, depth, nodes, thời gian, quyền mạng và cấu hình. Không thay nước đầu hoặc áp đặt sách. Cả hai ván hòa theo bộ đếm WXF 3.2D và 8, sau lần ăn cuối ở lượt 176 và 156. Lượt 72, 76, 80 của ván đi có cùng bố trí và bên đi. Đỏ đổi ở 81. Không xem bốn nước g5g0 là bốn lần cả thế cờ lặp lại. Tại 288 của ván masters, sau f2a2 Đỏ bị chiếu và không còn nước hợp lệ.

Hai ván phụ cũng đã kiểm. Ván control 187 lượt treo kết quả khi lặp sau 175, 179, 183, 187, chiếu xen kẽ cần trọng tài theo WXF 20.2. S01 chỉ là thử nghiệm. Ván Pikafish 232 lượt chạy nghiên cứu nội bộ, không vào kho sản xuất. Không gán kết luận AXF cho WXF. Trọng tài V5 bảo lưu các tình huống đuổi, sát, ghim và nghĩa vụ đổi nước chưa xác định. Cần người xác nhận trước khi công bố kết quả chính thức.

## Kiểm lời và hình

Hậu kiểm sâu trên tiến trình riêng cho 15, 7 và 11 thế của ba ván, tổng 33 lần. Mọi lượt còn lại có chứng cứ tìm kiếm khi đấu. 12 nhánh của PV01 có hai lượt liên tiếp nằm trong cùng một PV khác nước thật, đúng lịch sử, đúng thế sau khi quay lại. So sánh điểm chỉ dùng mục cp không có cận. Trước lượt 13, b0b9 được +36 và h6c6 được −46 cho Đỏ. Trước lượt 23, e3e4 được +15 và d4e6 được +10. Điểm là kết quả tìm hữu hạn. Không nhận định một nước cứu thua duy nhất từ ba PV.

klib.editorial đối chiếu lại toàn bộ kịch bản mẫu với timeline, chứng cứ nhánh, ngòi pháo, số đường đỡ và chuỗi bắt quân chọn lọc. Xem klib/evidence/editorial.json. Chưa có đánh giá của kỳ thủ cho từng nhận xét định tính.

| Tệp | Giây | Khung hình | Phụ đề | Mẫu bàn | Lệch đầu hoặc độ dài, ms | Tương quan âm thấp nhất | LUFS tích hợp | dBTP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PV01 | 1.101,800 | 33.054 | 256 | 924 | 0 | 0,9856 | −19,5 | −2,3 |
| S02 | 43,267 | 1.298 | 9 | 23 | 0,667 | 0,9990 | −19,5 | −3,1 |
| S03 | 43,267 | 1.298 | 9 | 21 | 0,667 | 0,9987 | −19,0 | −3,1 |
| S04 | 45,233 | 1.357 | 9 | 21 | 0,333 | 0,9992 | −19,2 | −3,1 |

H.264 BT.709 yuv420p, 30 fps. Phim 1920×1080, Shorts 1080×1920. AAC 48 kHz. Giải mã toàn bộ, kiểm PTS, phụ đề theo khung và biên âm thanh. Ở mỗi cảnh lấy hình gần cuối. Với quân di chuyển lấy thêm khung thứ 8 và thời điểm hạ quân ở mốc 16. So sánh đủ 90 ô từng mẫu với ảnh tham chiếu do cùng bộ vẽ sinh ra. Phép thử này bắt lệch thời điểm và sai khác sau mã hóa, có thể bỏ sót lỗi chung của bộ vẽ. So tín hiệu tiếng sau giải mã với WAV tại điểm lời và hạ quân, độ trễ lớn nhất trên các cửa sổ đo là 0 ms. Không suy ra mọi âm tiết đều phát chuẩn.

## Kho và hồi quy

- 28 kiểm thử qua. Hồi quy 152 lượt và 153 thế, 8 điểm rẽ, danh trận 33 lượt và 34 thế, 4 sheet gốc. SHA-256 workbook gốc vẫn là 6a38b8735372234db4b102de08845a7d623f6b192c25fdb14fd2dae6f606f003.
- 3 ván nội bộ, 823 mục diễn biến tính cả 3 thế đầu và 763 bố trí phân biệt theo bên đi. Phục hồi bản sao SQLite đạt integrity_check và không có vi phạm khóa ngoại. 3 đường khai cuộc, 9 phiên bản gồm cả lịch sử, thử rollback đạt. 12 thế chiến thuật và 3.834 thế tàn KR-k được chọn. 666 sát cục là tập con. Không cộng các nhóm giao nhau.
- 8.287 tệp XQF theo metadata, đủ quyền 0, nhập 0, QA nội dung 0, tích hợp 0. Chỉ thử XQF v10 không mã hóa trên mẫu tự tạo. 12 nhóm sách, 18 bảng và 17 sheet bổ sung đều là DRAFT. Chưa nhập danh trận chưa đủ quyền, chưa dùng Felicity làm trọng tài. Không huấn luyện NNUE.
- Master Matrix chứa 100 dòng phim và 60 dòng Shorts. Chạy lại bảo toàn bốn sheet và cột biên tập, từ chối mã trùng. Một lần thử Autopilot trong vùng tạm đã đi từ dòng S05 READY và ván masters đến MP4 kiểm đủ 1.337 khung, SRT, bìa và metadata. Đoạn kiểm tích hợp này không tính vào bộ ba Shorts.

## Cần duyệt trước phát hành

1. Kỳ thủ kiểm các lời bình, ngòi, lựa chọn biến và cách diễn đạt ưu thế. Trọng tài xác nhận luật và kết quả.
2. Nghe hết giọng Hải Đăng, tên riêng, nhịp kể, nhạc và tiếng quân. Kiểm đọc phụ đề, kích thước quân, mũi tên và chuyển động hai nhân vật trên điện thoại thật.
3. Xác nhận quyền hình nhân vật từ assets/rig.webp cùng các thành phần khác theo LICENSE_REGISTER.md. Duyệt bìa, tiêu đề, mô tả và điểm từng hạng mục trước sản xuất. Chưa tự chấm đạt 8/10.
