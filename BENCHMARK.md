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
