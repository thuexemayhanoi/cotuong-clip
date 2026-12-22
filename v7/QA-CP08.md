# CP08 — giông mở trận và Foley chất liệu

Ngày 21/12/2026. Nền CP07 `87a1d3f0acf0ba0ff818f8241ae874e4eb2dd2bc`. Không đổi kỳ phổ, preset giọng, chữ phụ đề, hình quân đã duyệt hoặc nhánh Shorts. Không phát hành video.

## Quy tắc
- V5/CP09 và ghép V6 từ timeline CP08: chỉ mở ván dài có hai đối thủ, cảnh main ply=0 trước khi đi quân. 60 khung / 96.000 mẫu stereo 48 kHz. Mây vào 0–12, 1 sấm/tia sét khung 15 (0,50 s), mây tan 42–59, tắt trước khung 60. Không phủ khung tên, không nháy trắng toàn màn. Không lặp. Timeline cũ không bật mây. Đối với đoạn reel không phải mở ván không có sấm.
- Sáu vật liệu Foley nguyên bản, vó ngựa theo dáng đi/chạy/phi, dây Pháo và đường bay; điểm chạm stereo theo vị trí mục tiêu trong reel V7. Hiệu ứng nước thật trong phim dài giữ hit=16, không thêm Foley giao chiến vào biến. Stereo phim dài và kiểm QA riêng từng kênh; V6 giữ stereo, hạ tiếng bộ cũ để tránh dội.
- Nền/hiệu ứng nhường lời nhưng giọng giữ giữa. Giữ thời lượng các cảnh trừ khi intro ngắn hơn 60 khung thì tạo lại timeline trước dựng. Cache hash đổi khi mã tiếng/hình đổi.

## Chứng cứ chạy thật
- [Số đo mẫu mở đầu](evidence/cp08-intro.json); montage 4 khung kiểm tra nội bộ, không đưa ảnh lên Git. Bản QA 3,2 s, 96 khung, 1 câu đọc thật của preset nội bộ. Khung 60 đúng lại bàn nguyên bản, ngoài vùng bàn không đổi; đuôi hiệu ứng sau mẫu 96.000 bằng 0. Master −13,8 LUFS / −1,8 dBTP, namegate OCR 4 khung + ASR 1 đoạn PASS. Mẫu dùng studio.frames thật với plan lịch sử; kiểm lại guard profile CP08 và khung 60. Mẫu không phải tập LD01 hoàn chỉnh.
- [Bản phối reel 42 giây](evidence/cp08-audio.json), giữ 1.260 JPEG CP07 và cùng lời đọc thật đối chứng. 7/7 mốc chạm và phát lại đúng, AAC trễ 47–48 mẫu (xấp xỉ 1 ms), cả hai kênh phân biệt, độ lệch L/R −0,002 dB, −13,9 LUFS / −1,9 dBTP; so 112 mẫu hình với nguồn, max RGB MAE 3,393. OCR 35 khung/ASR 7 đoạn PASS. Hai mốc chuyển máy quay 91/18 vẫn cần xem cảm quan (không thuộc thay đổi audio).
- Đối chứng mix thô cùng nguồn: true peak −4,4 → −6,7 dBTP, loudness tương đương −19,8 → −19,9 LUFS; headroom tăng 2,3 dB. Stereo balance −0,026 → −0,011 dB. Sáu mẫu chất liệu có phổ khác nhau; kiểm được duck còn 27% mức hiệu ứng khi lời mạnh. Không dùng thư viện âm thanh bên ngoài.
- Đánh giá **kỹ thuật nội bộ 8,4/10** trên mẫu (không phải khảo sát người nghe): Foley phân loại 8; cân mức/headroom master 9; đồng bộ 10; stereo 8; ưu tiên lời 7 (đo duck và ASR, chưa nghiệm thu khả năng nghe bằng loa điện thoại). Trung bình 5 tiêu chí. Chưa xác minh cảm nhận 8/10 với người nghe thật, chưa dựng đủ phim dài. Không đổi điểm QA lịch sử.

## Hướng dẫn
Dựng từ plan mới bằng tuyến sản xuất hiện tại, để mixer tạo `sound_profile=CP08` và ghi timeline trước khi dựng trái. Không ghép mây vào timeline không có profile. Cổng XQW1 phải dùng registry/chủ sở hữu gốc; máy QA không có cấu hình gốc, chỉ tạo bản REVIEW nội bộ; không tải MP4/WAV lên Git, không xuất bản. Cần duyệt nghe trên điện thoại và QA toàn tập trước phát hành.
