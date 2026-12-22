# Lần chạy CPU ngày 16/12/2026
Linux x86-64, 9 CPU logic khả dụng, RAM môi trường khoảng 9,7 GiB. Không đo RSS cực đại. Không tính tải model và TTS trong thời gian render.
|Tập|Giây dựng|Khung|Giây phát|Câu|
|---|---:|---:|---:|---:|
|Arena|87,52|28650|955|330|
|DanhTran|85,22|28140|938|317|
|Shorts|10,32|1560|52|22|

Cả ba H.264 AAC, 30 fps, giải mã đầy đủ bằng FFmpeg, sai khác độ dài audio/video dưới 0,1 giây. SRT không chồng thời gian. Kiểm khung mẫu và nghe thử, chưa duyệt từng âm tiết. Phân tích lại ván 2 mất 18,13 giây. Danh trận Pikafish 600.000 nút mất 23,05 giây và Fairy 250.000 nút mất 26,79 giây. Kết quả không phải benchmark tốc độ cùng cấu hình.

## Kỳ Đài Phong Vân • CP07b • 17/12/2026

32 lần tìm từ hash trống trong 67,14 giây, Linux x86-64, hạn mức 4 CPU và 16 GiB. Xem từng PV, bound, nodes thực, độ sâu, NPS, đỉnh RSS của tiến trình và thời gian monotonic ở klib/evidence/cpu.json. Chạy python -m klib.bench out/v5/cpu trong thư mục đích mới. Ba thế trước lượt 1, 23, 109 của control.pgn với đủ lịch sử. Cấu hình chính 4 luồng và 512 MiB mỗi tiến trình. Sau đây là trung vị ba thế, mỗi ô một lượt đo cho mỗi thế.

| Giới hạn nodes | Pikafish ms | Độ sâu | Fairy ms | Độ sâu |
|---:|---:|---:|---:|---:|
|500.000|188|18|309|15|
|1.000.000|414|19|608|15|
|5.000.000|1.916|25|3.099|20|
|10.000.000|4.849|31|6.334|22|

Ở lượt 23 và 1 triệu nodes với Hash 128 MiB, thời gian 1/2/4 luồng lần lượt là 1263/659/493 ms cho Pikafish và 1876/1032/625 ms cho Fairy. Tăng 512 lên 1024 MiB trên 4 luồng mất 414 → 505 và 621 → 660 ms trong lần đo này. Giữ 512 MiB và 4 luồng khi đấu tuần tự, ponder tắt, không ép độ sâu. Tăng luồng có thể hạ độ sâu ở cùng số nút. Ở lượt 23 hai máy đảo lựa chọn giữa e2e6 và h6e6 khi đổi 5 sang 10 triệu. Chưa đủ mẫu để ước lượng Elo, tuyên bố mức tối ưu hay so sánh trực tiếp hai thang cp. Chế độ mạnh theo đồng hồ không áp trần nodes. Chạy nghiên cứu Pikafish tách khỏi nguồn xuất thương mại.

Tự đấu nghiên cứu Pikafish 2026-09-06 có hai PID 1154 và 1165. Mỗi bên 4 luồng, 512 MiB, 1 triệu nodes mỗi lượt. Đối chiếu đủ 232 lượt, 124,99 giây tính từ go tới bestmove cộng dồn. Hòa theo đếm tự nhiên. Một ván với mạng bị chặn thương mại, không dùng làm nguồn hình, bình luận hay khai cuộc.

## CP09b • Đối chứng kho tư vấn

Đã chạy 30 lần tìm Fairy NNUE, một luồng, Hash 512 MiB, xóa hash trước mỗi thế, giữ đủ lịch sử. Mỗi nhóm 6 thế, trước lượt 1, 13, 42 của ván đi, 2, 36 của lượt về và 286 của masters. Mỗi lần tìm một triệu nodes, đối chiếu 5 triệu với cùng phiên bản và mạng. Đo trong 145,52 giây gồm khởi động, xóa hash và kiểm log. Lần chạy này cùng máy với các tác vụ QA khác. Xem klib/evidence/compare.json.

| Nhóm | Thế có gợi ý | Hợp lệ | Trùng nước đối chứng | Depth trung vị | Tổng giây tìm | RSS đỉnh engine, KiB |
|---|---:|---:|---:|---:|---:|---:|
| Engine | 0 | 6/6 | 6/6 | 20 | 10,25 | 904.552 |
| Khai cuộc | 3 | 6/6 | 6/6 | 20 | 10,91 | 905.612 |
| KLIB | 6 | 6/6 | 6/6 | 20 | 11,13 | 905.084 |
| KLIB và hồ sơ | 6 | 6/6 | 6/6 | 20 | 11,12 | 905.624 |
| Đối chứng | 0 | 6/6 | — | 26 | 52,42 | 905.688 |

Sai khác tuyệt đối trung bình 10,6 cp trên 5 thế có điểm cp không kèm cận ở cả hai mức. Bỏ qua một thế không so được bằng cp. Các thế lấy từ chính kho để xác minh truy xuất. Mỗi nhóm cùng một bestmove do chưa bật ưu tiên phong cách. Không suy rộng tỷ lệ trùng sang thế mới hoặc tỷ lệ thắng. Hai ván đảo màu có 0 thắng, 2 hòa, 0 thua cho mỗi bên và hai đường mở đầu khác nhau. Chưa có loạt đối đầu đổi màu đủ lớn giữa bốn nhóm, dữ liệu phụ thuộc lẫn nhau và không ước lượng Elo hay khoảng tin cậy sức mạnh.

Sau đối chứng, lập chỉ mục khai cuộc trong RAM theo phiên bản và chuỗi. Lần đầu mất 231–239 ms. Sau đó trung vị lần lượt 2,43 / 2,68 / 2,59 ms cho khai cuộc / KLIB / hồ sơ, trước đó 228,12 / 235,01 / 222,76 ms. Kiểm 30 lần sau khi nạp cho mỗi nhóm. Mọi gợi ý trùng hồ sơ cũ. Kiểm riêng đổi phiên bản và rollback trong test_strategy. Chạy python -m klib.compare out/v5/compared trên thư mục mới. python -m klib.lookup_bench đo lại với kết quả đã lưu. Để đo chi phí lập chỉ mục từ đầu, gọi opening_index.cache_clear() trước mỗi lần tra.

## CP13 • Thời gian sản xuất đo được

CPU-only. Thời gian là giây thực hoặc tổng bộ đếm monotonic của từng lượt theo ghi chú. Hai ván Rapid đã có ở checkpoint cùng nhật ký. Hình và tiếng của phim thử được thực hiện theo các công đoạn, có chỉnh lời và kiểm tra giữa chừng.

| Công đoạn | Giây | Cách đo |
|---|---:|---|
| 10+5 đi, về | 2.492,07 và 2.382,01 | Tổng từ go tới bestmove mỗi ván, hai ván chạy đồng thời, 1 luồng và 128 MiB mỗi máy |
| masters | 1.340,22 | Tổng từ go tới bestmove, 4 luồng và 512 MiB mỗi máy |
| Hậu kiểm đi, về, masters | 140,05 / 59,92 / 73,82 | Tổng thời gian tìm riêng 15 / 7 / 11 thế |
| Chấm lại 5 ván | 44,19 | Gồm kiểm log, vị trí và trùng lặp |
| Dựng kịch bản mẫu | 51,97 | Lần đầu gồm phim và các đoạn S01–03 |
| TTS CPU theo phần | 502,90 / 602,11 / 238,54 | Các phần chạy chồng thời gian, gồm cả lời ngắn. Một câu sửa mất 13,80 giây |
| TTS S04 | 36,51 | Chín câu của sát cục |
| PV01 hòa âm | 33,63 | 900,40 giây giọng trong tập 1.101,80 giây |
| PV01 kiểm cờ trước dựng | 22,36 | Kiểm lại biên bản, thứ tự và nhánh |
| PV01 hoạt hình và H.264 | 834,09 | 33.054 khung |
| PV01 ghép AAC | 33,54 | MP4 faststart |
| PV01 tổng dựng | 923,61 | Đồng hồ trong hàm render, gồm bốn hàng trên |
| PV01 QA sau dựng | 198,13 | Giải mã toàn bộ và kiểm âm, hình, bàn, phụ đề |
| S02 dựng / QA | 102,42 / 37,50 | Thời gian lệnh đã tính mở tiến trình |
| S03 dựng / QA | 91,05 / 28,38 | Bản đã sửa nhận diện khi đảo màu |
| S04 dựng / QA | 37,53 / 13,87 | Bản có nhãn chiếu bí |
| Kiểm lời và mốc bốn phim | 45,42 | Chạy lại klib.editorial |
| Tạo bản xem nhẹ | 143,96 | Hạ độ phân giải bản gốc, giữ tiếng |

Từ đầu lượt TTS thứ nhất lúc 02:02:39 đến khi ghi kết quả QA phim lúc 02:34:55 UTC là khoảng **32 phút 16 giây** trên máy này. Khoảng đo có các tác vụ song song, chờ và sửa mã. Không bao gồm tạo hai ván có sẵn, viết lời ban đầu, chia sẻ, duyệt tay hay chạy lại QA lời. Không cộng thời gian song song. Chưa đo một lượt khởi động mới từ thi đấu đến hết tập dài trong cùng lệnh.

Chạy riêng Autopilot từ một dòng READY trên bản sao Matrix, nguồn masters. Đo 64,67 giây trong hàm sau khi đọc dòng, 67,13 giây toàn lệnh gồm tạo bản sao. Tuyển chọn 5,34, kiểm lại 5,23, chọn đoạn và sinh lời 0,78, VieNeu 18,67, dựng 24,69, QA 9,89, bìa và metadata 0,08 giây. Dùng lại các câu đã có trong bộ nhớ đệm. Bản dọc thử tích hợp 44,57 giây. Xem klib/evidence/S05.stages.json. Chưa ngoại suy cho 160 dòng.

## CP14 • Ba bản 80 giây ngày 17/12/2026

Môi trường Linux, CPU-only, cgroup 4 CPU và 16 GiB. Chạy các bản song song, VieNeu V3 Turbo 3.8.7 ONNX dùng một luồng mỗi tiến trình. Số liệu giây theo đồng hồ thực, gồm tổng hợp câu sửa. Tổng là cộng thời gian từng công đoạn trên mỗi bản. Các bản có thời gian chạy chồng nhau. Không tính cài đặt, biên tập, lượt thử trước, đo lại, đóng gói hoặc thời gian sản xuất ván CP13.

| Bản | TTS | Lập cảnh và kiểm log | Studio | QA | Tổng giây | LUFS-I | Đỉnh dBTP |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 73,034 | 8,016 | 64,889 | 17,044 | 162,983 | −19,5 | −2,6 |
| B | 76,876 | 7,764 | 64,437 | 19,937 | 169,014 | −19,0 | −2,2 |
| C | 62,175 | 6,532 | 62,699 | 20,943 | 152,349 | −18,6 | −2,6 |

[Đo từng lệnh](klib/evidence/CP14/benchmark.json) tính cả khởi động Python. [Thời gian nội bộ](klib/evidence/CP14/compare.json) tách phối âm, kiểm log, hoạt hình và mã hóa, ghép tiếng. Độ lớn đo bằng FFmpeg ebur128 trên AAC đã xuất. Chênh lệch giữa các bản tối đa 0,9 LU. Không chạy lại engine thi đấu hoặc nội suy tốc độ dựng tập dài.

## P01 • Khảo sát V6 CP13

Năm khung chung 576×928, AI đấu AI. Thời gian renderAt gồm lần khởi động đầu, SwiftShader 49,493 giây và llvmpipe 32,867 giây. Có tải đồng thời nên không tính hệ số. [Bằng chứng](v6/evidence/performance/P01.json) · [Điều kiện đo](PERFORMANCE_REPORT.md).

## PERF-P02 • Khôi phục cache

[Phép đo](v6/evidence/performance/P02.json) · [Cấu hình và cách chạy](PERFORMANCE_REPORT.md). Tái sử dụng 9 WAV S02 mất 0,419 giây so với 2,416 giây. Thử hỏng một đoạn 3D, dựng lại 1/2 đoạn và giữ SHA. Tổng thời gian bản đối chứng V5 tính từ kiểm kịch bản tới niêm phong thử nghiệm là 31,969 giây cho 15 giây, 82,162 giây cho 75 giây, 55,868 giây cho Short 43,27 giây. Chưa tính thời gian videoqa hoặc cổng tên MC sau dựng.

## PERF-P03 • Đối chứng V5 từ kiểm đầu vào đến niêm phong

[Đo từng bước](v6/evidence/performance/P03.json) · [Phạm vi, CPU và QA](PERFORMANCE_REPORT.md). 15 giây 31,969 → 19,830 giây, 75 giây 82,162 → 44,607 giây, Short 43,27 giây 55,868 → 31,792 giây. Tập 18 phút 21,8 giây 1.039,845 → 424,906 giây (2,45×), dựng hình riêng 2,58×. Tất cả đều ghép lại được từ cache với cùng SHA bản hình. Cổng MC chạy riêng sau dựng, 440,3 giây cho bản dài mới. Chưa đạt 2× cho cả ba mẫu ngắn.

## PERF-P04 • Đo hai vòng tối ưu mẫu ngắn

[Chi tiết](v6/evidence/performance/P04.json). 15 giây 31,969 → 13,457 giây, Short 55,868 → 26,461 giây, 75 giây 82,162 → 46,468 giây. Đo cả kiểm nguồn và niêm phong thử, hậu kiểm tách riêng. Mẫu 75 giây giảm hiệu quả so với P03.

## PERF-P05 • V6 trên bốn lõi CPU

[Đo P05](v6/evidence/performance/P05.json). Lớp 3D 75 giây 2.583,6 → 607,796 giây (4,25×), dùng lại cả 12 đoạn mất 2,187 giây. Ghép V6 277,841 → 140,905 giây (1,97×). Tổng hai bước 3,82×. MP4 có AAC cùng SHA, 2.250 khung khớp mốc và SSIM 0,993753. [Điều kiện, mẫu 15 giây và giới hạn](PERFORMANCE_REPORT.md).

## PERF-P06 • Cổng MC và vùng tĩnh

[Đo P06](v6/evidence/performance/P06.json). Tổng kiểm đầu vào tới niêm phong V5 cho 15 giây, 75 giây, Short và tập dài đạt 2,03×, 1,96×, 2,26× và 2,48×. Cổng tên MC trên cùng MP4 dài giảm từ 440,3 xuống 261,4 giây. Cả bốn cặp trùng SHA của luồng nhận dạng và đủ số mốc kiểm.

## PERF-P07 • AAC và kết quả cuối vòng đo V5

[Đối chứng](v6/evidence/performance/P07.json) · [Điều kiện đo](PERFORMANCE_REPORT.md). 15 giây 12,324 giây (2,59×), 75 giây 36,785 giây (2,23×), dọc 43,27 giây 23,897 giây (2,34×), tập 18 phút 21,8 giây 368,690 giây (2,82×). Cổng MC tách riêng, 256,6 giây cho tập dài. Luồng AAC trùng nền, bốn MP4 trùng SHA với P06. Đây là V5, các phép đo 3D V6 ở P05.

## PERF-P08 • Sau tích hợp V6 và nhịp chiến quốc

[Mẫu hồi quy 15 giây và âm thanh](v6/evidence/performance/P08.json). Dựng 14,611 giây, ghép lại hình 0,258 giây với giao diện mới. WAV thử 46,7 giây ở 48 kHz đạt −14,1 LUFS. Kết quả đo bốn độ dài P07 và hai đoạn 3D P05 giữ riêng theo phiên bản.

## PERF-P09 • Khẩu lệnh Chiến Quốc và cột trái V6

[Phép đo](v6/evidence/performance/P09.json). Bản nghe AI đấu AI PV01 46,7 giây, 48 kHz, −14,1 LUFS, đỉnh −1,8 dBFS. Giữ nguyên SHA-256 phụ đề P08 và vị trí câu giảng sau khẩu lệnh. Kiểm hai clip 3D theo năm đoạn, thay clip đầu chỉ ảnh hưởng ba đoạn đầu. 128 ca và 2 ca con đạt trong 47,26 giây. Thời gian này chỉ tính pytest.
