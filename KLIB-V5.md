# Xiangqi Knowledge Library V5

Nhánh codex/xiangqi-knowledge-library-v5 tách từ studio/v3-van02 tại b0ed2eaf72fc632117cdc7800b7e14a06fc7fd70, hơn main hai commit. Không ghi vào dữ liệu gốc. Chỉ dùng out/v5 và cache/v5. Xem lịch sử theo tên commit KLIB-CPxx. Hồ sơ chờ duyệt không đủ điều kiện thương mại.

## KLIB-CP01 • Đạt hồi quy dữ liệu

4 CPU theo quota, 16 GiB RAM, khoảng 30 GiB trống. Python 3.12 và pyffish 0.0.91. Chạy python -m klib.regression khớp từng nước và từng FEN trên 4 sheet gốc. AI đấu AI có 152 nửa nước, 153 thế. Danh trận có 33 nửa nước, 34 thế. Phát lại hợp lệ các nhánh ở 10, 27, 30, 44, 48, 65, 90, 148. Chưa tái dựng video V3. Danh sách chi tiết 12 nhóm, tên 18 bảng, 17 sheet chưa có trong commit nền, tất cả đều là DRAFT. Hoãn nhập sách theo chỉ đạo, không coi tên dự thảo là đặc tả gốc.

## KLIB-CP02 • Sổ quyền, duyệt một phần

16 nguồn vận hành, 84 mục thư mục thuộc 12 nhóm DRAFT, 8.287 tệp XQF phát hiện trong các mục này. Không lấy nội dung sách. SHA cây số được ghi theo chỉ mục gốc, không suy đoán ấn bản giấy. Xem LICENSE_REGISTER.md và chạy python -m klib.sources để tái tạo SOURCE_REGISTER.xlsx. Gói Felicity 1–0 qua kiểm SHA, CRC đủ 324 tệp, chưa dùng phán quyết DTM. Fairy 14 không nạp được mạng. Bản LB biên dịch tại 4779441 nạp đúng mạng CC0 và tìm 500.000 nodes hai thế thành công.

## KLIB-CP03 • SQLite DRAFT và kiểm thử phục hồi

Cả 12 nhóm sách, 18 bảng chính và 17 sheet mới là DRAFT. Hoãn nhập sách. Ba kiểm thử qua 5 định dạng, hai trình tự chuyển vị, chống trùng, nhiều nguồn, khóa ngoại, từ chối nước và FEN lỗi, backup và khôi phục sang tệp khác. Ba bảng liên kết và lịch sử ngoài 18 bảng chính, thêm _scope bảo vệ phạm vi. XQF chưa hỗ trợ.

## KLIB-CP07 • Kiểm chứng Fairy, lịch sử và bestmove chính thức

Ưu tiên thử AI đấu AI, đưa bộ điều khiển vào trước các hạng mục dữ liệu. 6 kiểm thử UCI và 3 kiểm thử SQLite đạt. Hai chế độ xác nhận chuỗi NNUE hoặc classical trong từng tìm kiếm. Mạng vắng hay SHA không khớp thì mặc định tắt. Dùng cache cho phân tích có xác minh log, không dùng khi đấu đồng hồ. Thử 500.000 nodes là đối chứng ngắn, không phải FULL STRENGTH. Cài trên máy cùng kiến trúc bằng bash klib/setup.sh. Bản này dùng tiến trình Fairy độc lập.

## KLIB-CP10a • Lưu biên bản AI đấu AI và kiểm 719 lượt trên nền CP07

Kế thừa mã cục bộ trên CP07 bbea3a2. Chạy lại python -m klib.audit cho control, rapid/first và rapid/return. Đối chiếu 719/719 nửa nước với từng FEN, bestmove, PV, NNUE và ngân sách gốc. Đảo màu 10+5 được 276 và 256 lượt, cả hai hòa theo WXF 3.2D và 8. Ván thử 187 lượt ngân sách 500.000 nodes còn chờ xử lặp, không đưa vào bảng xếp hạng. 6 thử nghiệm WXF đạt. Xử tự động mọi trường tróc vẫn để mở.

## KLIB-CP07b • Đối chứng NNUE và tách hai tiến trình Pikafish

Đã chạy 32 phép đo 500 nghìn đến 10 triệu nodes, 1/2/4 luồng, 128/512/1024 MiB. 16 kiểm thử đạt. Kiểm từng nước của ván Pikafish đấu Pikafish bằng hai PID độc lập. Ghi cờ research, không dùng mạng này cho kho thương mại. Xem BENCHMARK.md. Các cấu hình theo đồng hồ và theo nút tách riêng.

## KLIB-CP11a • Khôi phục đoạn bình cờ và đối chiếu tiếng hình với nhật ký

Giữ bộ dựng cục bộ đã dùng cho Mượn ngòi. Ván control 187 lượt chờ trọng tài. Đoạn thử 119,73 giây gồm 15 nửa nước, 2 lượt giả định, 1 lần về gốc, 26 câu, 3.592 khung hình đã giải mã. Báo cáo klib/evidence/clip.qa.json. Giọng cài sẵn của VieNeu được xác nhận theo FAQ về thương mại trong model card. Quyền công bố ảnh và duyệt người thật còn mở. Không đưa media vào Git.

## KLIB-CP03b • Xác minh chỉ mục và thử đọc XQF v10 với nhánh riêng

Xác nhận 84 cây số, 8.287 blob XQF riêng biệt, tổng 16.104.536 byte theo metadata. 12 nhóm DRAFT. Không tải nội dung sách, không suy từ blob sang số ván. 0 tệp được cấp quyền, nhập, QA hay tích hợp. Ba kiểm thử mẫu tự tạo đạt, gồm nhánh rẽ, từ chối tệp lỗi và chặn nguồn. Phạm vi hiện có là XQF v10 không mã hóa.

## KLIB-CP11b • Kỳ Đài Phong Vân và ba Shorts kiểm hình tiếng

Lời gắn với PGN theo SHA, 12 nhánh khác nước đấu được đối chiếu với MultiPV. Kiểm ngòi pháo, số đường thoát, điểm kết thúc đếm. Ba bản dọc 1.322, 1.298, 1.298 khung qua giải mã, đối chiếu tổng 63 mẫu bàn và âm thanh. Mốc 8, 16 và cuối cảnh đều kiểm theo bàn tham chiếu. Ván thử S01 chưa có phán quyết WXF, chỉ dùng đoạn chiến thuật. Bản dài đang mã hóa, chưa nghiệm thu. Xem README.md.

## KLIB-CP09a • Tuyển ván theo chiến thuật và lưu chuỗi cần trọng tài

Selector kiểm seal, nhật ký UCI, diễn biến và kết quả trước khi chấm. Điểm phục vụ biên tập, không thay Elo. Ván 10+5 lượt đi 76, lượt về 63. Ván 187 lượt tạm loại theo WXF. Ván Pikafish nội bộ tách riêng. Xem klib/evidence/ranking.json. Chuỗi 175–179–183–187 có chiếu xen kẽ, WXF 20.2 cần người xác nhận. Phân tích đuổi dựa trên danh tính quân, so tập nước bắt trước và sau, trả lời hợp lệ và căn thật. Chưa tự động xử trọn bộ ngoại lệ đuổi hoặc sát.

## KLIB-CP08 • Định nghĩa 16 hồ sơ chưa kiểm chứng

16 cấu hình riêng, ứng viên khai cuộc hợp lệ, tên preset, biểu tượng, màu và trọng số dự kiến. Chỉ hai nhân vật đầu có hình thực tế. Phong cách chưa kiểm chứng, không thay bestmove. Bảng chỉ số tích lũy theo hồ sơ được tách khỏi NNUE.

## KLIB-CP10b • Ghi nhận ván 288 lượt kết thúc bằng chiếu bí

Đã hoàn thành thêm ván Fairy NNUE không ép khai cuộc, 4 luồng và 512 MiB mỗi bên, ngân sách 5 triệu nodes mỗi nửa nước. 288/288 lượt khớp bestmove. Đen thắng ở lượt 288 khi pháo dạt ra biên mở đường cho xe chiếu bí, 38 lần chiếu và 28 lần ăn. Tổng 1.421.161.380 nodes, trung vị depth 23. Cùng cặp 10+5 đã xác minh được 820/820 nửa nước trong ba ván có kết quả, không suy ra cấp bậc cao thủ.

## KLIB-CP04 • Mở kho SQLite đã kiểm, phiên bản khai cuộc và tra cứu khi đấu

Đã phát lại và lưu 3 đường khai cuộc do máy tự đấu, 16 lượt mỗi đường. Qua thử đổi phiên bản, rollback rồi khôi phục, 9 phiên bản gồm cả lịch sử. 3 ván, 763 bố trí phân biệt theo bên đi và 823 bản ghi kể cả 3 thế đầu. Dữ liệu tra cứu chỉ tư vấn. Chưa huấn luyện NNUE. 12 thế chiến thuật có MultiPV, 3.834 thế KR-k bên Đỏ đi đưa tới thắng và 666 sát cục nằm trong số đó. Dữ liệu bên ngoài chưa nhập.

## KLIB-CP05 • Chứng cứ tàn cuộc và hậu kiểm chiến thuật

Bảng KR-k tự tính có 8.748 thế, 8.640 chứng minh Đỏ thắng (kể cả thế đã hết nước), 108 để mở. Không dùng làm phán quyết khi có lịch sử hoặc đồng hồ đếm. Đối chiếu 33 lượt hậu kiểm sâu cho ba ván chính, ngân sách tăng so với ván gốc. Máy có thể dừng trước ngân sách ở thế sát hoặc buộc đi. Các lần tìm ở lượt 283–288 thuộc ván masters xác nhận đòn pháo mượn tướng rồi mở đường xe. Bản ghi gốc và kết quả xem klib/evidence/games.qa.json. Sổ tuyển cuối thêm ván masters sau khi đã chốt phim lượt đi.

## KLIB-CP12 • Dựng phim 18 phút 22 giây và ba đoạn AI đấu AI

Đã dựng Bốn lần chiếu từ 276 lượt của ván 10+5 lượt đi. Phim 1.101,8 giây, 33.054 khung 1080p30, 256 câu VieNeu, 12 nhánh MultiPV và 12 lần hoàn nguyên. Giải mã trọn vẹn, 924 mẫu kiểm bàn cờ. Ba Shorts S02–S04 từ ba ván có kết quả đạt 43,27 / 43,27 / 45,23 giây. Đã sửa vị trí nhân vật khi đổi màu. Bìa và metadata để REVIEW. S01 chỉ là thử nghiệm trên ván chờ trọng tài. Chưa duyệt thủ công hay phát hành. Xem klib/evidence/*.qa.json và levels.json.

## KLIB-CP06 • Giữ danh trận chờ duyệt và phục hồi kỳ phổ AI có chứng cứ

Mẫu 33 lượt gốc qua phát lại. Nguồn xqipu cần xác minh người truy cập, Paper Generals khác trình tự hiệp 12–13. Giữ REVIEW và hoãn nhập danh trận, chưa nhận đủ quyền. Thử nhập lại ba kỳ phổ AI nội bộ từ PGN và nhật ký gốc vào thư mục tạm, so với SHA lưu riêng trên nhánh, đạt 820 lượt. Phục hồi bản sao SQLite được ba ván, integrity_check trả ok và không có lỗi khóa ngoại.

## KLIB-CP10c • Cảnh báo đuổi cùng quân khi lặp thế lần thứ ba

Đã nối kiểm tra nguy cơ đuổi cùng một quân vào lúc thế xuất hiện lần thứ ba. Thử nghiệm xe đuổi pháo yêu cầu xem xét, không xử thua tự động. Trong ván 10+5 lượt đi, các thế sau lượt 72, 76 và 80 trùng nhau, Đỏ đổi nước ở 81. Ván 187 lượt tiếp tục để dấu * chờ trọng tài. Hậu kiểm lại 1.239 lượt của cả năm ván và mọi biên bản tìm riêng khớp báo cáo CP05. Vẫn phải duyệt các ngoại lệ WXF.

## KLIB-CP09b • Đối chứng bốn cấu hình và tối ưu tra khai cuộc

Bốn cấu hình Fairy trên sáu thế cùng lịch sử đều khớp nước của đối chứng 5 triệu nodes. Kho chỉ tư vấn, dữ liệu mẫu lấy từ kho. Chưa thể đánh giá tăng sức mạnh. Chỉ mục khai cuộc theo phiên bản và chuỗi giảm trung vị tra cứu khi đã nạp từ 223–235 ms xuống 2,43–2,68 ms. Đã đối chiếu gợi ý và rollback. Xem BENCHMARK.md.

## KLIB-CP13 • Bàn giao Autopilot từng dòng, Matrix, báo cáo và chứng cứ QA

Đã kiểm lại 28 thử nghiệm, 4 sheet V3 cùng các kỳ phổ gốc, 17 sheet DRAFT và 160 dòng kế hoạch. Ba biên bản chính của kỳ đài có 820 lượt. Phim PV01 và S02–S04 qua giải mã, đối chiếu timeline với chứng cứ lời bình. Thử một dòng tự động từ ván có sẵn mất 64,67 giây sau khi đọc Matrix. Tập dài được biên tập và chạy theo công đoạn. Còn chờ duyệt con người, xác minh quyền hình, WXF phức tạp, nguồn sách và kiểm định sức cờ. Xem QA-V5.md, BENCHMARK.md và README.md. Không phát hành tự động.
