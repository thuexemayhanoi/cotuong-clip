# Lâm Dịch Tiên – Vô Địch Trung Pháo (1879–1969) · loạt ván có thật

Loạt tập dài 15–30 phút, 1920×1080, 30 fps trên kênh Kỳ Đài Phong Vân. Mỗi tập tái hiện một ván **có thật** của Lâm Dịch Tiên (林弈仙), danh thủ cận đại được gọi là Vô Địch Trung Pháo theo tiểu sử. Có một giọng dẫn xuyên suốt nhưng **không nêu tên người dẫn** trong lời, chữ hay phụ đề (cổng `klib.namegate`, `klib/test_noname.py`). Mỗi tập có thêm một Shorts 45–60 giây cắt từ khoảnh khắc đố khán giả.

## Trạng thái (18/12/2026)

| Mã | Ván | Nguồn nước (2 trang) | Trạng thái |
|---|---|---|---|
| LD01 | Lâm Dịch Tiên – Vương Hạo Nhiên, Đỏ thắng, 39 lượt | wxf.ca 26459, xqdao 54471 | **KHÔNG DÙNG (chủ kênh bỏ 22/12/2026), không dựng lại.** Điểm bản cũ: **QA_PASS 92,7/100, V6 mẫu B** (15:03, 3D 39/39 nước, Shorts 58,5 s) — mẫu đã duyệt |
| LD02 | Thẩm Văn Huỳnh – Lâm Dịch Tiên, Đen thắng, 50 lượt | wxf.ca 26472, xqdao 54508 | **KHÔNG DÙNG (chủ kênh bỏ 22/12/2026), không dựng lại.** Điểm bản cũ: **QA_PASS 93,0/100, V6 mẫu B** (17:58, 3D 51 đoạn, Shorts 57,4 s) |
| LD03 | Liên Học Chính – Lâm Dịch Tiên, Đen thắng, 82 lượt, Thượng Hải 1950 | wxf.ca 28934, xqdao 31507 | **KHÔNG DÙNG (chủ kênh bỏ 22/12/2026), không dựng lại.** Điểm bản cũ: **QA_PASS 93,2/100, V6 mẫu B** (29:29, 3D 83 đoạn, bỏ 5 nhánh cho vừa 30 phút, Shorts 57,3 s) |
| LD04 | Lâm Dịch Tiên – Lý Khánh Toàn, Đen thắng, 124 lượt | wxf.ca 26460, xqdao 54463 | **BLOCKED_OWNER_DECISION**: nhịp tối thiểu ≈ 31 phút > trần 30 phút; lời đủ 124 lượt (API) ước 37:28, 20 câu chờ sửa |
| LD05–LD10 | — | — | **HOLD**: chờ chủ kênh |

**Chưa nhận được “10 ván cờ đã cung cấp”** (không có trong tin nhắn, repo hay tệp tải lên). Bốn ván trên do nghiên cứu tìm ra và đủ chuẩn 2 trang. 11 ván khác chỉ có một trang hoặc mâu thuẫn, xem trang `HOLD` trong `LAM_DICH_TIEN_MASTER_MATRIX.xlsx`. Để mở LD05–LD10, chủ kênh chọn một trong hai cách: gửi 10 ván, hoặc duyệt chuẩn một nguồn sách 弈乘 (bản chép trên xqdao.com).

## Luật của loạt

- Mỗi nước, điểm dừng và kết quả cần ít nhất 2 trang kỳ phổ khác nhau trùng khớp (`klib.history verify`). Ván thiếu nguồn hoặc mâu thuẫn thì HOLD, không dựng. Hai trang wxf.ca và xqdao.com trùng từng nước nên chưa loại trừ khả năng cùng một gốc xa; mô tả video ghi rõ điều này.
- Ván cũ không ghi năm, nơi đấu hay tên giải thì video nói rõ “kho kỳ phổ không ghi” (`era: cận đại`), không đoán. Không gán ván nào vào cuộc đấu 50 ván ở Thượng Hải.
- Bối cảnh tiểu sử chỉ lấy từ mục `context` của record, mỗi câu có URL. Khi hai nguồn mâu thuẫn (kết quả cuộc đấu 50 ván), lời bình nêu cả hai.
- Không gán suy nghĩ, cảm xúc hay lời nói cho người thật (bộ kiểm `INNER`). Không dùng ảnh, giọng hay lời trích của kỳ thủ.
- Fairy-Stockfish NNUE chấm sau ván: 1M nút mỗi thế, MultiPV 2; nhánh sâu 3M nút. Nhánh máy luôn được nói rõ là biến máy thử, có viền riêng, và quay lại ván thật.
- Ván lịch sử không ghi “AI đấu AI”; câu mở đầu nói rõ đây là ván người thật.

## Nhịp và cấu trúc một tập

- **Mở đầu (22/12/2026):** INTRO KÊNH 10 giây → GIÔNG 3 giây → GIỚI THIỆU VÁN tối đa 30 giây (lượt 0 không quá 100 từ) → nước đầu. Bối cảnh, nguồn kỳ phổ dời vào các lượt sau. Xem `v7/QA-MO-DAU.md`.
- Khai cuộc 5–8 giây mỗi nước, trung cuộc phức tạp 10–20 giây, nước then chốt 20–40 giây (`klib.longform.PACE`; đo thật sau phối tiếng, `out/v5/<mã>.pace.json`).
- Trước nước hay: cảnh **DỪNG LẠI SUY NGHĨ** 5 giây có đếm ngược và câu hỏi “Quý vị sẽ đi nước nào cho Đỏ/Đen?”.
- Câu bình giải thích vì sao đi nước này, vì sao không đi nước khác (nhánh máy), đối phương đáp thế nào. Tỷ lệ giọng A/B/C trong khoảng 55–65 / 25–35 / 7–13%.
- **Bố cục V6 (duyệt 18/12/2026):** chiến trường 3D Hán Sở ở **cột trái** (thay huy hiệu kỳ thủ) cho **mọi nước của ván thật**: mỗi nước 5 giây tính từ đầu cảnh, va chạm trùng `hit_frame` của bàn 2D (≤ 1 khung, `klib.ldt battle3d`); giữa hai nước giữ khung cuối của nước gần nhất; mở đầu 10 giây toàn cảnh. Khung luôn có nhãn `MINH HỌA 3D · LƯỢT n · NƯỚC THẬT` / `THẾ SAU LƯỢT n`. Lúc chiếu nhánh máy, cột trái là bàn thế gốc V5 (không dựng 3D cho biến). Bàn 2D V5 giữ nguyên; cột phải luôn là bảng máy chấm + đồ thị lợi thế. Bản cũ (3 đoạn 3D nhỏ ở cột phải) đã thay; QA chỉ cho đủ điểm đồng bộ khi 3D phủ 100 % nước thật. **Mẫu B** (duyệt 18/12): máy quay 3D cận cảnh quân đi và quân bị bắt, có nhãn tên quân kèm phe ("Tốt Đỏ"/"Tốt Đen", chữ tự co cho vừa), quân bị bắt gạch chéo, phơi sáng 1,1, giảm lóa khi chạm; áp cho các tập dựng trước 22/12 (`focusMove`). **Từ 22/12/2026 mặc định là góc "bàn cờ vua"** (`boardView`): thấy trọn bàn, máy đứng yên, vệt vàng chỉ đường đi, quân dạng tượng lính mang chữ, xem `CAMERA_BIBLE.md` và `CHARACTER_BIBLE.md` mục 3b. Cảnh dừng suy nghĩ không in tên nước sắp đi (cột phải ghi “CÂU ĐỐ CHO KHÁN GIẢ”); thẻ Tuyệt kỹ luôn ở cột phải, lúc có thẻ thì bỏ hai dòng chú thích máy để không đè chữ.

## Quy trình (`klib/ldt.py`)

```
python -m klib.ldt prep LD0x      # deep + facts + nhịp
python -m klib.ldt brief LD0x     # chia 2 phần, ứng viên dừng
python -m klib.ldt write LD0x     # API, 2 phần (trần chung v6/claude_api.py)
python -m klib.ldt fix LD0x       # sửa câu bị bộ kiểm từ chối (API), cân bằng giọng, check
python -m klib.ldt tune LD0x      # ≤ 29:50: bỏ nhánh ở lượt vượt khung; lượt quá ngắn: thêm 1 câu bám facts, kiểm lại
python -m klib.ldt run LD0x       # trọn chuỗi tune → giọng → timeline → 3D → dựng → SEO → Shorts → QA
python -m klib.ldt voice LD0x     # build + TTS 4 luồng
python -m klib.ldt timeline LD0x  # phối tiếng, kiểm phụ đề 2 dòng, báo cáo nhịp
python -m klib.ldt battle3d LD0x  # 3D V6 cột trái cho mọi nước thật (song song, tiếp tục được), cổng đồng bộ
python -m klib.ldt final LD0x     # dựng 1080p + thủy vân + 3D, videoqa, master −14 LUFS, cổng tên MC, 720p
python -m klib.ldseo pack LD0x    # SRT, bìa, JSON SEO (out/v5/goi_ldt)
python -m klib.ldseo short LD0x   # Shorts 1080×1920 (out/v5/shorts)
python -m klib.ldqa LD0x          # chấm 100 điểm, đạt ≥ 85
python -m klib.ldmatrix           # LAM_DICH_TIEN_MASTER_MATRIX.xlsx
```

## SEO

- Từ khóa thật từ YouTube Autocomplete (`klib/scripts/ldt/keywords_2026-12-18.json`, không có lượng tìm kiếm). “lâm dịch tiên” chỉ gợi chính nó, nên tiêu đề ghép tên với cụm phổ biến: pháo đầu mã đội, hoành xe, trung pháo đối bình phong mã.
- Biên tập từng tập trong `klib/scripts/ldt/seo.json` (tiêu đề, chữ bìa, từ khóa chính, câu hỏi ghim, Shorts).
- Mọi gói ở chế độ riêng tư, không tự đăng. Danh mục, “dành cho trẻ em”, nhãn nội dung tổng hợp: CHỜ DUYỆT.

## Chi phí API

Trần chung V6 + loạt này 40 USD (`v6/evidence/api_baseline.json`). Không tự tăng trần.

**18/12/2026 (cập nhật 08:55 UTC):** API dùng lại được (chấm hình LD02 qua Vision API 0,087 USD), nên chấm hình trở lại bằng API. Trước đó, API Anthropic trả 400 “đã chạm giới hạn chi tiêu đã đặt, mở lại 01/01/2027” khi sổ chi mới 18,45/40 USD (loạt LDT 7,47 USD): đó là hạn mức cấp tài khoản do chủ tài khoản đặt trong Console, không tự nâng. Trong lúc chờ: câu bổ sung nhịp (LD02, 15 câu) và chấm khả năng đọc (thay Vision API) làm trong phiên, qua cùng bộ kiểm; `score.json` ghi `vision_mode` và bản chấm chỉ được nhận khi khớp sha256 của master và đúng các ảnh `ldqa` trích. LD04 phần 1 từng bị cắt ở 48k token (mất 1,10 USD); trần token mỗi phần nâng lên 96k. Chi tiết từng lần gọi ở trang `Chi_phi` của Matrix và `v6/evidence/api_cost_ledger.jsonl`.
