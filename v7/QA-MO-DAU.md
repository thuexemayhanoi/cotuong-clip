# QA mở đầu video dài

Chủ kênh duyệt ngày 22/12/2026. Áp cho mọi video dài dựng mới có hai đối thủ. Shorts và video đã giao trước đó không đổi.

| Thứ tự | Phần | Giây | Khung (30 fps) | Người xem thấy và nghe | MC nói? |
|---|---|---|---|---|---|
| 1 | INTRO KÊNH | 0–10 | 0–299 | Tệp cố định `assets/brand/mo-man-10s.mp4`: trận 3D, nhạc hiệu, tên kênh | Không |
| 2 | GIÔNG | 10–13 | 300–389 | Trời đen phủ kín bàn cờ, 2 tia sét rạch ngang bàn, tiếng sấm | Không, chưa có phụ đề |
| 3 | GIỚI THIỆU VÁN | 13 tới chậm nhất 43 | 390 tới chậm nhất 1289 | Trời quang, MC tóm tắt trận đấu, tối đa 30 giây | Có |
| 4 | NƯỚC ĐẦU TIÊN | chậm nhất giây 43 | chậm nhất khung 1290 | Ván cờ bắt đầu | Có |

Ba phần nối nhau, không chồng lên nhau. Số đo chỉ đặt ở `klib/brand_intro.py`. Bảng trên in bằng `python -m klib.brand_intro`; `klib/test_brand_intro.py` báo lỗi nếu tài liệu, đề bài và mã lệch nhau.

## Tên gọi, để không hiểu lầm
| Gọi là | Nghĩa | Trong mã |
|---|---|---|
| INTRO KÊNH | 10 giây nhạc hiệu và tên kênh, giống nhau ở mọi video | `brand_intro.FRAMES`, khóa `brand_intro` của timeline |
| GIÔNG | 3 giây trời đen và sấm sét trên bàn cờ, báo vào trận | `brand_intro.STORM_FRAMES`, `STRIKES`; hình `klib/storm_intro.py`, tiếng `v7/sound_cp08.thunder` |
| GIỚI THIỆU VÁN | MC tóm tắt trận đấu, tối đa 30 giây | `brand_intro.SUMMARY_FRAMES`; kịch bản là các dòng `0|...` (lượt 0) |
| Toàn cảnh 3D | Đoạn 3D đầu tiên ở cột trái, chạy cùng lúc với GIÔNG và GIỚI THIỆU VÁN | `kind: "intro"` trong `left3d.json`. Không phải INTRO KÊNH |
| Khai cuộc | Những nước đầu của ván | `opening` trong mã. Không phải phần mở đầu video |

## Ai làm phần nào
- **Máy tự làm:** INTRO KÊNH và GIÔNG. Không ghép tay, không viết lại mã sấm sét, không viết lời cho hai phần này.
- **Người viết kịch bản:** GIỚI THIỆU VÁN. 5–6 câu, không quá 100 từ: câu móc, ván có thật (hoặc AI đấu AI), hai kỳ thủ, vai trò của máy, mời vào nước đầu. Không tả sấm sét.

## GIÔNG trông và nghe thế nào
- Trời đen kéo ngang từ trái qua, phủ kín bàn cờ trong khoảng 0,4 giây. Quân chỉ còn bóng mờ.
- Tia sét thứ nhất ở giây 10,5, tia thứ hai ở giây 11,5, đều rạch suốt bề ngang bàn. Tiếng sét nổ đúng khung có tia sét.
- Tiếng sét là **bản thu sét thật, CC0** (ba bản, ghi trong `LICENSE_REGISTER.md`), ghép sẵn thành `assets/brand/giong-3s.flac` bằng `v7/brand/giong.py`. Mã kiểm SHA-256, sai tệp là dừng. Đuôi sấm rền thêm 2 giây sau giây 13, tự lùi xuống khi MC nói. Không thay bằng tiếng tổng hợp, không lấy tiếng sét từ video kênh khác.
- Trời quang dần trong 0,7 giây cuối. Khung 390 bàn cờ trở về nguyên bản, MC bắt đầu nói và phụ đề bắt đầu hiện.
- Chỉ phủ bàn cờ, không phủ cột trái, cột phải. Mỗi giây tối đa một chớp, không nháy trắng cả màn hình.

## Cổng nằm ở đâu
1. `python -m klib.longform opening <MÃ>`: ước GIỚI THIỆU VÁN từ kịch bản, chưa tốn giọng đọc. `klib.ldt tune` và `klib.ldt voice` tự gọi.
2. `klib.score.mix` và `klib.studio`: đo thật khi phối tiếng, dừng ngay nếu quá 30 giây, trước khi dựng 3D.
3. `klib.videoqa`: so trong MP4 thật 8 khung INTRO KÊNH, nhạc hiệu, hai khung có tia sét và hai khung trời đen; ghi mục `opening` vào `.qa.json`.
4. `klib.ldqa`: thiếu mục này thì không chấm điểm.

## Khi bị chặn
| Báo lỗi | Cách sửa |
|---|---|
| Giới thiệu ván quá 30 giây | Rút lượt 0 còn 5–6 câu. Nguồn kỳ phổ, tiểu sử, bối cảnh dời sang lượt trung cuộc ít biến, mỗi lượt một ý. Không tăng tốc giọng, không nới cổng |
| Thiếu intro kênh hoặc timeline theo chuẩn cũ | Phối lại tiếng và timeline bằng mã mới nhất của `main`, rồi dựng lại 3D và hình |
| MC hoặc phụ đề chen vào lúc đang giông | Không sửa tay timeline. Phối lại tiếng và timeline |

Kịch bản viết trước ngày này đều có lượt 0 dài 48–145 giây (B01, B02, C01, C02, TH01–TH20, LD01–LD04). Video đã giao giữ nguyên; muốn dựng lại thì phải rút lượt 0 trước. LD04 đang chờ chủ kênh cũng vậy (ước 136 giây).

## Kỹ thuật
- Cả ba phần nằm trong Master Timeline: cảnh đầu của ván có `from_frame = 300`, `caption_frame = 390`. Phụ đề, mốc chạm quân, ô 3D trái, chương YouTube, SEO và OCR tự dời theo. Timeline cũ không có khóa `brand_intro` nên giữ nguyên.
- Giới hạn 15–30 phút tính riêng phần ván, không gồm 13 giây INTRO KÊNH và GIÔNG.
- Nhạc hiệu được đưa về cùng mức to với phần ván trước khi master, để cả phim cùng −14 LUFS. Nhạc nền hạ xuống khi đang giông.
- Thủy vân XQW1 phủ cả INTRO KÊNH.
- `v6.make` chỉ dựng đoạn từ khung 300 trở đi; trọn ván dựng bằng `klib.ldt final` hoặc `klib.studio`.
- Đổi INTRO KÊNH: thay `assets/brand/mo-man-10s.mp4`, cập nhật SHA-256 trong `klib/brand_intro.py`, chủ kênh duyệt lại. Mã dựng ở `v7/brand/` và `v6/web/battle/js/intro.js`:
  `node v7/brand/capture.mjs <thư mục> 1920 1080 0 269 1` rồi `python -m v7.brand.film <thư mục> <ra.mp4>` (cần gói `musescore-general-soundfont` và FluidSynth; bộ tiếng không đưa vào Git).

## Đã kiểm ngày 22/12/2026
Chạy bộ mã hóa thật với INTRO KÊNH, GIÔNG và 10 giây ván mẫu (một câu đọc thật, thủy vân thử), rồi qua `videoqa` và master:
- 677 khung đủ PTS; INTRO KÊNH sai số hình 3,3 (ngưỡng 9); 11 mẫu bàn cờ gồm 4 khung giông, sai số tối đa 6,3 (ngưỡng 14).
- Tương quan tiếng 0,995, trễ 0 ms. Master −14,0 LUFS, đỉnh −1,9 dBTP.
- Phụ đề đầu tiên hiện đúng 00:00:13,000, không có chữ nào lúc đang giông.

Chưa dựng trọn tập dài nào với phần mở đầu này. Tiếng sét thu thật (CC0) được chủ kênh nghe thử và cho đưa vào kho ngày 22/12/2026.

## INTRO SHORTS dọc 10 giây (chủ kênh duyệt và khóa 23/12/2026)
Cùng nhạc, cùng cảnh, cùng quân và bàn cờ với INTRO KÊNH; chỉ đổi khung hình cho màn hình dọc 1080×1920.
- 0–9 giây: trận 3D dựng lại ở khung dọc, không cắt từ bản ngang. Ống kính dọc của từng cảnh nằm trong bảng `DOC` của `v6/web/battle/js/intro.js`. Cảnh hai Tướng đối mặt đặt máy sau vai Tướng Đen để cả hai Tướng cùng nằm trong khung dọc. Bản ngang không dùng bảng này; đã kiểm ba khung ngang trùng từng byte với trước khi sửa.
- Tên kênh nhỏ đặt phía trên (bản ngang ở viền dưới), mép trên tối dần thay cho viền đen.
- 9–10 giây: bàn 2D V5 giữ nguyên màu, quân, chữ và động tác quân rơi. Hai nhân vật cắt thẳng từ tranh gốc `assets/hall.jpg` ở tỉ lệ 0,86, không phóng to, không làm mờ: đủ đầu, nhìn nhau phía trên bàn, áo đỏ và áo lam lộ hai bên bàn. Bàn rộng 830 điểm ảnh, mép trên ở 470. Tên kênh một dòng ở y≈1500, trên vùng chữ của Shorts; chừa mép phải cho cột nút. Chữ vàng kim sáng, viền đồng sẫm, dựng ở cỡ gấp đôi rồi thu nhỏ nên nét sắc.
- Nhạc: chép nguyên luồng tiếng của `assets/brand/mo-man-10s.mp4` (`-c:a copy`), trùng từng bit với intro video dài.
- Dựng: `node v7/brand/capture.mjs <thư mục> 1080 1920 0 269 1` rồi `python -m v7.brand.doc <thư mục> <ra.mp4>`. Kiểm thử: `v7/test_brand_doc.py`.
- Đã khóa: `assets/brand/mo-man-short-10s.mp4`, SHA-256 trong `klib/brand_intro.py`. Mọi Short dựng mới tự mở bằng tệp này, có thủy vân XQW1. Cách nối của từng luồng: mục "Shorts" trong AGENTS.md. Kiểm thử: `klib/test_brand_short.py`.
- **Bản 2 (23/12/2026), sửa theo góp ý chủ kênh:**
  - Màu Short lệch (đỏ ngả cam, xanh nhạt) vì bước đóng XQW1 toàn tệp (`copyright_guard.mark_file`) mã hóa lại theo BT.601 và bỏ thẻ màu. Nay bước này giải mã đúng ma trận của tệp nguồn, mã hóa BT.709 và gắn thẻ. `brand_intro.verify_short` chặn Short thiếu thẻ BT.709 hoặc có màu intro ngả (lệch giữa các kênh từ 1,5 mức).
  - Khung kết: bản 1 làm mờ và phóng to tranh nên mặt nhân vật nhòe, đầu bị cắt; tên kênh phóng to từ ảnh chữ nên mềm. Bản 2 như mô tả ở trên; kiểm thử đo độ nét mặt và màu chữ.
  - Thủy vân XQW1 giữ nguyên cường độ; trên nền phẳng tối vẫn có thể thấy hạt rất nhỏ khi phóng to.
