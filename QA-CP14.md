# Kỳ Đài Phong Vân • Duyệt giọng cho “Một xe, hai ngòi”

**REVIEW • 17/12/2026.** Ba bản thử AI đấu AI, mỗi bản 80 giây. Chưa chọn phong cách. Chưa dựng phim dài CP14.

Giải nén toàn bộ Phong-Van-CP14.zip, mở index.html rồi bấm A, B, C ở cùng một lượt cờ. Có thể xem riêng các MP4 và SRT trong out/v5/duyet. Trang so sánh chạy cục bộ, không cần gửi dữ liệu hoặc cài trình phát. Nếu trình duyệt chặn video cục bộ, mở từng MP4. Dùng `sha256sum -c SHA256SUMS` ở gốc thư mục giải nén để kiểm tệp.

| Bản | MC nam VieNeu V3 Turbo | Chỉ đạo | Nhạc gốc |
|---|---|---|---|
| A · Kiếm hiệp truyền thống | Thiện Minh | Mời người xem chọn pháo, ngắt nhẹ khi đổi biến | Dây gảy và tiếng sáo tổng hợp, 76 BPM |
| B · Phim chưởng hùng hồn | Hải Đăng | Đếm nhịp, câu ngắn, nhấn lúc khai hỏa | Trống dồn và tiếng kim khí, 116 BPM |
| C · Phong Thần sử thi | Thanh Bình | Lấy hình ảnh cột đồng và lôi phù xuyên suốt đoạn cờ | Dây trầm, chuông và chiêng, 84 BPM |

Cả ba dùng cùng 20 cảnh, 12 cảnh phân tích trong 48 giây, 6 cảnh kể chuyện trong 24 giây và 2 cao trào trong 8 giây. Tỷ lệ 60/30/10 đo theo thời lượng cảnh, tính cả nhịp nghỉ và minh họa. Thời gian phát âm riêng từng vai trò có trong [compare.json](klib/evidence/CP14/compare.json). Phần nền khi MC nói có hệ số biên độ 0,285, gần −10,9 dB. Độ lớn lời, khoảng lấy hơi, nhạc và hiệu ứng thay đổi theo cảnh. Không thu hoặc nhân bản giọng người khác.

## Đối chiếu trên bàn

Kỳ phổ [first.pgn](klib/evidence/first.pgn) từ ván rapid 10+5 đã lưu ở CP13. Đối chiếu cả 276 lượt, hai log UCI, niêm phong, từng FEN và các PV. Tái dùng kết quả tìm kiếm độc lập của Fairy-Stockfish 161226 LB, mạng c07e94a5c7cb, MultiPV 3, hai luồng và hash 128 MiB. Hai phương án đem so ở mỗi mốc đều có depth 21, điểm cp không có cận. Dấu điểm trên hình nhìn từ Đỏ, log gốc nhìn từ bên đi. Đây là đánh giá hữu hạn.

| Mốc | Hình và lời cần khớp |
|---|---|
| 00:00 | Dừng sau lượt 39. Huyền Cơ lùi pháo biên. Xích Long dùng tốt c4 làm ngòi lấy mã e4. |
| 00:15,467 | Trước lượt 42, thử h3e3 e5e3. Đỏ dùng pháo e4 làm ngòi bắt pháo vừa đến. Điểm từ phía Đỏ là +662 cp, trong khi i4e4 là +5 cp. Máy đã xét 5.002.927 nodes. |
| 00:28,233 | Mượn Tượng Xuyên Cung. Pháo đen i4e4 nhảy qua tượng g4, lấy pháo và chiếu qua sĩ e1. Tượng g4e2 thêm lớp chắn thứ hai. |
| 00:47,900 | Trước lượt 45, thử h0h3 e6e5. Xe đỏ lấy pháo cánh ngay, xe đen ăn pháo giữa. Máy chấm +7 cp, so với +12 cp cho e5e7 sau 5.688.903 nodes. Không gọi đây là sai lầm quyết định. |
| 00:59,633 | Nhất Xa Dẫn Song Lôi. Pháo đỏ e5e7 qua xe e6 bắt tượng, chiếu qua sĩ e8. Pháo đen e4e7 mượn lại xe ấy ăn trả. Chỉ sau đó xe đỏ mới lấy pháo h3. |

## Kết quả kiểm tra

- Từng bản có 8 lượt chính, 4 lượt minh họa từ 2 PV liên tục và 2 lần hoàn nguyên đúng FEN. Chặn sửa lời, vị trí, tên chiêu, bằng chứng, điểm hoặc giọng. Cùng thời điểm hạ quân trên cả ba bản.
- Giải mã 7.200 khung hình và cả ba luồng tiếng. Mỗi bản H.264 BT.709 1920×1080 30 fps, AAC 48 kHz, 44 mẫu so hình bàn tại 90 ô, 20 đoạn SRT khớp timeline. Độ lệch thời gian bắt đầu và thời lượng giữa hai luồng là 0 ms. Tại 20 mốc vào lời và 12 mốc hạ quân mỗi bản, đỉnh tương quan tiếng giải mã với WAV gốc ở 0 ms, tương quan thấp nhất 0,9985. Đo này kiểm khâu mã hóa. Chưa đo khớp từng âm tiết với chữ.
- Đã xem khung hình trích ở giây 19 của A, 30 của B và 61 của C. Kiểm tra cú pháp và mô phỏng thao tác chuyển nguồn giữ thời điểm, trạng thái dừng/phát và năm mốc trong Node. Chưa thử tương thích trình phát trên từng thiết bị.
- [108 tên chiêu](klib/evidence/CP14/chieu.csv) đều có thế minh chứng trong first, return hoặc masters. Mỗi dòng chứa điều kiện đồng thời, kỳ phổ, lượt, ICCS và FEN trước khi đi. Một lượt có thể thỏa nhiều điều kiện. Chỉ chọn một tên, ưu tiên điều kiện cụ thể. Chỉ hai tên được đọc trong mỗi bản thử. Không suy diễn thí quân, nước duy nhất cứu thua hay sức mạnh kỳ thủ từ tên chiêu.
- [34 kiểm thử](klib/evidence/CP14/regression.txt) qua cùng gói chứng cứ, gồm thử sửa sai điểm, nhánh, tên chiêu và trạng thái duyệt. Hồi quy kỳ phổ 152/153, 33/34, 8 điểm rẽ và 4 sheet. Bộ kiểm tra dùng timeline đầy đủ cần có dữ liệu giải nén. Không đổi mã engine, đồng hồ, trọng tài, Shorts đố thế, các workbook CP13 và V3.
- [Matrix CP14](klib/evidence/CP14/MASTER_MATRIX.xlsx) giữ 21 sheet và toàn bộ giá trị trước nâng cấp. Cột I/J trên 100 dòng phim dài và 60 dòng Shorts để trống. Thử nâng cấp, chạy lại, giữ giá trị đã biên tập, chặn cột trùng và trạng thái chọn khác mã duyệt.

## Cần duyệt trước bước tiếp theo

Nghe độ tự nhiên và tuổi giọng, phát âm tên riêng, nhịp trống so với lời. So trên điện thoại ở hai đoạn phân tích, đặc biệt độ rõ bàn phụ và bảng điểm. Duyệt nội dung, quyền hình, phạm vi sử dụng preset và các tình huống WXF còn treo trước phát hành. Chưa coi bộ câu tự động là kịch bản đã duyệt cho tập mới. Chưa sản xuất hàng loạt hoặc đăng YouTube.
