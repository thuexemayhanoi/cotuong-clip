# Phong Vân PV9 • Bình cờ 50/30/20

## Phạm vi và bàn giao

Nhánh `codex/binh-co-qa9-50-30-20` xuất phát từ `141dd40` của `claude/matrix-100-phan-con-lai`. Trong lúc lô cũ đang chạy, không đổi nhánh tại máy dựng, không sửa Matrix hay dùng lại thư mục đầu ra. Khi lô hoàn tất, kiểm tra cả tiến trình dựng, hậu kỳ và mốc giao cuối. Tích hợp thay đổi PV9 trên bản mới nhất của nhánh sản xuất trong thư mục riêng, giữ đủ commit giao phim, chạy kiểm thử rồi mới gộp. Không đẩy cưỡng bức, không ghi đè phim đã giao.

PV9 áp dụng cho lời mới của Matrix 100 và các loạt lịch sử LD/TH qua `klib.longform`. Hồ sơ không có trường `commentary` vẫn chạy theo chuẩn đã giao. Shorts và tập mẫu PV01 giữ nguyên. Không chép bản thử vào thư mục sản xuất.

## Người viết

Đọc [hướng dẫn giọng kể](huong_dan.txt). Đầu tiên chọn một câu hỏi có thể trả lời bằng chính bàn cờ. Đặt người xem vào đúng lượt phải chọn, cho họ thấy nước hấp dẫn nhất rồi mới lật ra cái giá của nó. Khi một quân rời lộ, chỉ cả đường vừa mở. Mỗi lần dùng hình ảnh võ hiệp cần giúp khán giả hiểu thêm một chi tiết trên bàn.

| Mã | Chất lời | Mục tiêu | Khoảng nhận theo từ đã đọc | Theo thời lượng cảnh có lời |
|---|---|---:|---:|---:|
| A | Phân tích kỳ nghệ, gồm nhánh và lời trở lại | 50% | 48–52% | 47–53% |
| B | Đấu trí, câu hỏi và phản đòn | 30% | 28–32% | 27–33% |
| C | Phim chưởng, kiếm hiệp, cao trào Phong Thần | 20% | 18,5–21,5% | 17–23% |

Tính từ sau khi đọc số thành chữ. Cảnh dừng không lời nằm ngoài mẫu số thời lượng. Nếu thiếu C, viết lại đòn đánh và cách hóa giải trong đúng cửa sổ. Không đổi nhãn câu kể thường hay chèn tiếng hô. Lời C phải có quân và hành động. Người chấm đọc lại để xác nhận đúng chất võ hiệp và đúng thế. Máy chỉ phát hiện được một số lỗi.

## Quy trình cho tập mới

1. Chuẩn bị hồ sơ tập. Matrix dùng `python -m klib.m100 play MÃ` rồi `python -m klib.m100 deep MÃ` theo quy trình thường lệ. LD/TH dùng `python -m klib.ldt prep MÃ` và `python -m klib.ldt brief MÃ`. Các bước này bật PV9 khi chưa có tệp lời. Nếu viết tay từ đầu hãy đặt `"commentary": "PV9"` trong JSON ngay khi tạo hồ sơ.
2. Với Matrix, đọc `python -m klib.binh brief MÃ`. Với LD/TH, dùng hai đề bài và bảng sự kiện của loạt. Gợi ý nhận dạng ngòi, quân chắn, đòn chiếu mở và nước đỡ bắt buộc dựa trên từng thế. Không thêm nước ngoài ván hoặc nhánh có biên bản. Viết đủ ký hiệu của từng nước thực chiến, từng nước biến và lời chuyển ván.
3. Chạy `python -m klib.binh audit MÃ`, tiếp theo `python -m klib.longform check MÃ`. LD/TH chạy thêm `python -m klib.ldt tune MÃ` trước lúc chấm. Sửa cả nội dung và nhịp nếu có lỗi. Không hạ ngưỡng.
4. Xuất phiếu trống bằng `python -m klib.binh form MÃ`. Lưu JSON ở `klib/scripts/ep/MÃ.review.json`. Giữ phiếu trước nếu đã có. Người biên tập hoặc AI đọc độc lập, ghi rõ danh tính hoặc tên mô hình tại `reviewer`, điền `score`, `ply`, `evidence` và hướng sửa `fix` khi cần. Chỉ ra nước cờ và hệ quả cụ thể. Không điền cùng một nhận xét cho nhiều mục. Phiếu mẫu không có điểm mặc định.
5. Chạy `python -m klib.binh verify MÃ`. Từng mục cần ít nhất 8, trung bình cộng cần ít nhất 9 trước khi làm tròn. Sau bất kỳ sửa đổi nội dung nào, tạo lại phiếu đúng mã băm và đọc chấm lại. Nếu đã có bản dựng, dùng thư mục đầu ra sạch cho bản mới.
6. Dựng theo quy trình của loạt. Kiểm tỷ lệ thời lượng sau phối tiếng, đồng bộ và mã băm lời. LD/TH yêu cầu bảng kỹ thuật ≥90/100, từng mục ≥80% số điểm tối đa và từng mục hình ảnh ≥8/10. Matrix kiểm đồng bộ theo mốc LD/TH, độ trễ tối đa 1 ms, tương quan âm thanh từ 0,99. Giữ nguyên các bước kiểm nguồn, tên MC, thủy vân, hậu kỳ và duyệt thủ công. Chưa nghe, xem bản hoàn chỉnh thì giữ trạng thái chờ duyệt.

## B15 thử nghiệm • Đổi bên đi trước

[Bản lời](B15.txt) và [mười nhánh](B15.json) lấy từ hai biên bản [Đỏ đi trước](../../evidence/M100/b15.pgn) và [Đen đi trước](../../evidence/M100/b15b.pgn). Cùng thế xuất phát, ván đầu Đỏ chiếu bí ở lượt 55. Lượt 56 bày lại bàn, ván sau Đen chiếu bí ở lượt 119. Có 118 lượt đi thật và 20 lượt ở biến. Tổng 3.950 từ quy đổi gồm 1.975 A (407 từ nhánh), 1.185 B và 790 C. Có 41 câu C trong 6 đoạn, 4 lần dừng tự tính.

| Mục | Tự đánh giá bản viết | Chỗ cần xem |
|---|---:|---|
| Nước đi | 9,5 | Lượt 55 và 119 đúng hai nước chiếu bí, có phân biệt đổi bên ở 56. |
| Chiến thuật | 9,4 | Lượt 27 thiếu ngòi, sang 31 thừa một quân chắn nên Pháo hết chiếu. |
| Biến phụ | 8,9 | Lượt 58 ăn Xe dẫn tới chiếu bí. Biến lượt 7 còn nói khá ngắn về mức lợi. |
| Kỳ nghệ | 9,0 | Lượt 43–45 chiếu Tướng đứng trước để lấy Xe ở sau. Lượt 53–55 dùng Tốt kéo Tướng. |
| Kiếm hiệp | 9,0 | Lượt 21 lấy chính Tướng làm ngòi. Lượt 61 đảo vai con Mã từng đánh Pháo ở ván đầu. |
| Tự nhiên | 8,6 | Lượt 57–60 đối đáp ngắn. Lượt 61 có ba câu nhấn liên tiếp, cần nghe thử nhịp lấy hơi. |
| Kịch tính | 9,2 | Lượt 42 hỏi ai phải nhường đường. Lượt 57 đặt bẫy mời ăn Xe trước khi dừng. |
| Dễ hiểu | 9,3 | Lượt 21 giải thích ngòi, 45 giải thích đòn xiên, 102 chỉ cách chặn chân Mã. |
| Chống lặp | 8,5 | Lượt 75 nhắc lại Tốt ở ván đầu để so sánh. Hình ảnh trường kiếm ở 43, 55 và 115 còn lặp. |

Điểm biên tập tự đánh giá của AI là 81,4/90, tương đương 9,04/10. Đây là bản đọc thử trên giấy. Chưa chấm giọng, hình, nhạc hay mức giữ chân người xem. Không có phiếu duyệt dựng đi kèm. Kiểm thử phát lại kỳ phổ bằng luật cờ và đối chiếu các đường biến đã lưu. Để kiểm chứng điểm máy và độ sâu vẫn cần nhật ký UCI gốc tại máy sản xuất.

## Kiểm tra lại từ thư mục gốc

```bash
python -m klib.binh audit B15 --pilot
XQ_NO_API=1 python -m pytest -q klib/test_binh.py klib/test_mix.py klib/test_longform.py klib/test_ldt.py klib/test_history.py klib/test_noname.py -rs
```

Bài thử tích hợp dựng kế hoạch dùng dữ liệu thử thay cho nhật ký tìm kiếm ngoài Git. Lệnh dựng thực vẫn kiểm tra biên bản niêm phong và bằng chứng từng nhánh.
