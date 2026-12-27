# TK-CP01 • 27/12/2026 • 30 Shorts "Thế cờ khó" TK01–TK30 • Chủ kênh yêu cầu làm và hẹn giờ đăng
- Khung mỗi clip (51,2–56,8 giây): INTRO SHORTS 10 giây, câu đố, 10 giây đếm ngược, lời giải từng nước, kêu gọi đăng ký. Mã `klib/the_kho.py` (dùng chung bộ dựng `klib/nhap_mon.py`), lời và SEO `klib/scripts/the_kho/viet_bai.py` (ghi ra `bai.json`), FEN và nước đi `du_kien.json`, bản giao SRT, JPG, JSON ở `giao/`, bảng Excel cùng thư mục, kiểm thử `klib/test_the_kho.py`.
- Nguồn: 25 thế nguyên từ sách cổ, 5 thế (TK01, TK10, TK17, TK19, TK20) là đoạn cuối của thế dài hơn, đã ghi rõ trong mô tả. Không trùng thế nào của loạt 60 Shorts. Fairy-Stockfish chứng minh Đỏ chiếu bí bắt buộc: 1 thế 3 nước, 9 thế 4 nước, 10 thế 5 nước, 7 thế 6 nước, 3 thế 7 nước; thế chiếu liên tục còn được vét cạn lại trong kiểm thử.
- QA: 30/30 đúng intro, −14 LUFS, true peak ≤ −1, cổng tên MC PASS, XQW1 XQ-00002161 tới XQ-00002190.
- Lịch: 18:15 (giờ Việt Nam) mỗi ngày, 28/12/2026 tới 26/01/2027, đăng qua repo `stickman-studio` nhánh `yt-test`. YouTube đã đọc lại đúng giờ, đủ bìa, 13 thẻ mỗi clip; mã video ở `klib/scripts/the_kho/youtube.json`. **Không đăng lại.**
- **Chưa làm:** chưa ai nghe duyệt giọng bằng tai; SRT, danh sách phát và bình luận ghim chưa tải được vì thiếu quyền.

# NM-CP01 • 27/12/2026 • 3 Shorts "Cờ tướng cho người mới" NM01–NM03 • Chủ kênh yêu cầu làm và hẹn giờ đăng
- NM01 cách đi 7 quân (2:48), NM02 chiếu Tướng và chiếu bí (2:48), NM03 ván đầu tiên (2:46), đã gồm INTRO SHORTS. Mã `klib/nhap_mon.py`, lời và SEO `klib/scripts/nhap_mon/viet_bai.py` (ghi ra `bai.json`), bản giao SRT, JPG, JSON ở `klib/scripts/nhap_mon/giao/`, kiểm thử `klib/test_nhap_mon.py`.
- QA: đúng intro, −14 LUFS, true peak ≤ −1, cổng tên MC PASS, XQW1 XQ-00002158 tới XQ-00002160. Mọi nước và mọi câu "chiếu, chiếu bí, hết nước đi, bị ghim" đều được máy thử lại.
- Lịch: 22h (giờ Việt Nam) ngày 27, 28, 29/12/2026. Đăng qua repo `stickman-studio`, nhánh `yt-test` (đọc `yt_test/README.md` ở đó), kênh `@kydaiphongvan`. Khóa và quyền kênh nằm bên đó, không chép sang repo này. Quyền hiện có chưa tải được SRT và chưa thêm được vào danh sách phát.

# TC-CP01 • 24/12/2026 • Loạt 60 Shorts "Thế cờ cổ" TC01–TC60 • Chủ kênh yêu cầu làm và giao thẳng
- Hướng dẫn và bảng 60 thế: `SERIES_THE_CO_CO.md`. Mã `klib/the_co.py`, nội dung và SEO `klib/scripts/the_co/60.json`, kiểm thử `klib/test_the_co.py`.
- 60/60 qua QA của loạt: intro đúng tệp, 58,7–62,5 giây, −14 LUFS, true peak ≤ −1, cổng tên MC PASS. TC14 và TC38 từng bị cổng tên MC chặn vì ASR nghe nhầm ở câu kết: đã sửa câu kết và dựng lại, không nới cổng.
- `jade.py` lấy bản chữ quân rõ nét từ nhánh `claude/awesome-mayer-c0oulb`.
- Chủ kênh cấp cấu hình ngày 24/12/2026: cả 60 clip đóng XQW1, mã từ XQ-00002001, bằng lệnh `klib.the_co dong`. Giải mã, cổng tên MC và QA chạy lại trên bản đã đóng dấu.
- **Chưa làm:** chưa ai nghe duyệt bằng tai; chưa đăng nên vẫn ở trạng thái REVIEW.

# LDT-CP20 • 23/12/2026 • Bàn 3D cột trái bỏ ô xen kẽ kiểu cờ vua • Chủ kênh duyệt ngày 23/12/2026, dựng cả 18 tập
- Yêu cầu của chủ kênh sau khi xem TH21: bàn bên trái nhìn như bàn cờ vua, intro ổn hơn, sửa trong repo.
- Mặc định mới: sân `hanso_san`, nền đất đá như INTRO KÊNH, đường kẻ đen đậm. Mẫu thứ hai: `XQ_LEFT3D=ngoc`, nền xanh ngọc như bàn 2D. Dáng quân, góc máy, đòn đánh, nhịp và bàn 2D không đổi.
- Quân 3D cột trái sơn lại theo quân của intro: màu trầm, mặt lì, không phủ bóng (`BAN_LI` trong `boardUnits.js`, đế quân trong `boardView.js`). `BAN` giữ nguyên vì mã dựng intro dùng.
- Bớt chữ theo yêu cầu của chủ kênh: trên đầu chỉ còn một nhãn tiếng Việt của quân đang đi, bỏ nhãn quân bị ăn. Chữ Hán trên quân 3D đổi từ bảng vuông lớn sang vòng tròn ngà nhỏ, mực đậm, cùng kiểu với bàn 2D. Chữ 楚河 漢界 giữ nguyên.
- Bàn 2D ở giữa: chủ kênh yêu cầu chữ quân dễ đọc, nét nhỏ hơn. `jade.py` đổi từ Noto Serif Bold tô viền sang Noto Sans CJK Medium, không viền. Màu, quân, đường kẻ, luật giữ nguyên. Áp dụng cho mọi video dựng mới.
- Mã: `v6/web/battle/js/battlefield.js`, `BOARD3D` trong `klib/ldt.py`; hậu tố bộ nhớ đệm `_ban3`, `_ngoc1`.
- **Chưa làm:** mới có ảnh tĩnh và clip mẫu 10 giây (lượt 10–11 của TH21, ID XQ-00001002, chủ kênh đã duyệt), chưa dựng tập nào với nền và quân mới. TH21 đã giao vẫn là nền cũ. Không đăng.

# LDT-CP19 • 22/12/2026 • Gộp nốt PR #2, đồng bộ luật nguồn kỳ phổ vào AGENTS.md • Chủ kênh yêu cầu
- PR #2 (17/12, chặn tên MC) đã được `klib/namegate.py` thay bằng bản mạnh hơn. Gộp nhánh theo bản `main`, không giữ `klib/public_guard.py` để khỏi có hai cổng. Lấy lại một điểm hay: `longform check` bắt tên MC ngay ở kịch bản và hồ sơ tập.
- Luật nguồn kỳ phổ, ngoại lệ Hồ – Vương và chống làm lại ván cũ nay có trong `AGENTS.md`, `LICENSE_REGISTER.md`, `SERIES_TAMHUNG.md`.
- Sau mốc này không còn nhánh nào chứa thay đổi chưa vào `main`.

# LDT-CP18 • 22/12/2026 • Ván Hồ Vinh Hoa – Vương Gia Lương chỉ cần một nguồn kỳ phổ; chặn làm lại ván cũ • Chủ kênh quyết
- Ngoại lệ nằm ở `klib.history.ONE_SOURCE`; cặp khác vẫn 2 nguồn. Ván một nguồn thì lời đọc và mô tả phải nói rõ, có cổng trong `longform check`.
- Hồ sơ mới trùng nước đi với tập đã làm thì `klib.history` dừng và báo mã tập.
- Danh sách 18 ván còn dùng được và 5 tập đã làm: `SERIES_TAMHUNG.md`.
- **Chưa làm:** chưa chọn ván, chưa viết hồ sơ hay kịch bản tập mới.

# LDT-CP17 • 22/12/2026 • Tiếng GIÔNG dùng bản thu sét thật CC0 thay tiếng tổng hợp • Chủ kênh yêu cầu tiếng sét hay hơn
- `assets/brand/giong-3s.flac` (3 giây giông + 2 giây rền dưới lời MC), dựng bằng `v7/brand/giong.py`, nguồn trong `LICENSE_REGISTER.md`. Hình, mốc sét và thời lượng GIÔNG không đổi.
- Bản cũ dồn năng lượng dưới 250 Hz nên loa điện thoại gần như không phát được. Bản mới mạnh ở 250–2000 Hz; kiểm thử chặn quay lại bản cũ.
- Chủ kênh nghe thử và cho đưa lên ngày 22/12/2026, chấp nhận dùng mẫu thu âm CC0 cho riêng tiếng sét.
- Tiếng và timeline đã phối trước CP17 vẫn hợp lệ, nhưng muốn có tiếng sét mới thì phối lại.

# LDT-CP16 • 22/12/2026 • GIÔNG 3 giây tách riêng khỏi lời giới thiệu, đồng bộ số đo giữa mã, QA, tài liệu và đề bài • Chủ kênh yêu cầu
- Thứ tự chuẩn: INTRO KÊNH 10 giây → GIÔNG 3 giây (trời đen phủ kín bàn cờ, hai tia sét rạch ngang, MC im lặng, chưa có phụ đề) → GIỚI THIỆU VÁN tối đa 30 giây → nước đầu, chậm nhất giây 43. Thay cho bản CP15 (giông 2 giây chạy chồng lên lời, nước đầu trước giây 40).
- Số đo chỉ còn một nơi: `klib/brand_intro.py`. `AGENTS.md`, `v7/QA-MO-DAU.md`, đề bài `klib.ldt brief` và `system.txt` có kiểm thử bắt phải khớp mã. Tên gọi thống nhất ở `v7/QA-MO-DAU.md`.
- Timeline phối bằng mã CP08 hoặc CP15 không còn hợp lệ cho video dài mới: phối lại tiếng và timeline.
- **Chưa làm:** chưa dựng tập dài nào với phần mở đầu này; chủ kênh chưa nghe duyệt tiếng sấm mới. Không đăng.

# LDT-CP15 • 22/12/2026 • (Thứ tự và số giây ĐÃ THAY bởi LDT-CP16) Mở đầu chuẩn cho video dài: intro 10 giây → giông → giới thiệu ván ≤ 30 giây • Chủ kênh duyệt intro bản 4
- Luật và cổng: `AGENTS.md` mục "Mở đầu video dài", `v7/QA-MO-DAU.md`, mã `klib/brand_intro.py`. Áp tự động cho mọi video dài dựng mới; Shorts và video đã giao không đổi.
- Intro `assets/brand/mo-man-10s.mp4`: nhạc hiệu tự soạn, hình dựng từ bộ quân 3D của kho, mã ở `v7/brand/`.
- Đề bài cho người viết (`klib.ldt brief`) đổi: lượt 0 từ khoảng 480 từ xuống tối đa 100 từ, bối cảnh dời vào trong ván.
- **Việc cho người dựng tiếp:** viết lượt 0 theo khuôn mới; LD04 và mọi kịch bản cũ phải rút lượt 0 trước khi dựng lại. Phần giới thiệu ngắn đi khoảng 100 giây nên kiểm lại tổng thời lượng tối thiểu 15 phút.
- **Chưa làm:** chưa dựng tập dài nào với phần mở đầu này. Không đăng.

# LDT-CP14 • 22/12/2026 • Tiếng trận đầy đủ cho nước ăn quân trong phim dài • Chủ kênh nghe duyệt, giảm 40% âm lượng
- Trước đây mỗi pha chỉ có vài tiếng va khoảng 1 giây, nhỏ hơn lời 17–28 dB nên gần như không nghe thấy. Nay có ngựa hí, voi rống, lính hò, xe lăn, đá nổ dội, trống và gió. Mã: `v7/battle_sound.py`; số đo và cách chỉnh to nhỏ ở `v7/QA-CP08.md`.
- Không đổi giọng, lời, kỳ phổ, mốc chạm khung 16 hay giông mở trận. Áp cho phim dài phối mới từ `main`; không chắp lên timeline cũ.
- **Chưa làm:** chưa phối trọn tập nào với lớp này, chưa duyệt nghe trên loa điện thoại trong cả tập. Không đăng.

# LDT-CP13 • 22/12/2026 • Bộ tượng lính mới cho ô 3D góc "bàn cờ" • Chủ kênh duyệt ảnh tĩnh và yêu cầu chữ rõ hơn
- Yêu cầu: quân bên trái dễ nhận ra hơn, không dẹt, ra dáng binh lính và chiến trận. Nay mỗi loại một dáng riêng, đế tròn khối thật, bảng chữ lớn trước đế luôn quay về người xem; hai phe to gần bằng nhau nhờ ống kính dài; chữ 楚河 漢界 hết bị chìm dưới nước.
- Mã: `v6/web/battle/js/boardUnits.js`, `boardView.js`; hậu tố bộ nhớ đệm `_ban2`. Quân cũ vẫn dùng cho cảnh cận (`XQ_LEFT3D=can`) và V7. Mô tả ở `CHARACTER_BIBLE.md` mục 3b.
- Đã kiểm: mọi nước thật của LD01–LD03 trong khung, khung cuối nối liền nước sau, 14 mẫu quân dựng được. Dựng thử 5 đoạn qua đường ống: lệch va chạm 0 khung, 0,44–0,65 s/khung (trước 0,31–0,45) trên máy 2 lõi.
- **Chưa làm:** chưa dựng trọn tập nào với bộ quân này, chưa chấm lại Vision QA. Không đăng.

# LDT-CP12 • 22/12/2026 • Chủ kênh BỎ 3 video dài LD01, LD02, LD03 và 3 Short LD01S, LD02S, LD03S
- Không dựng lại, không đăng 6 video này. 3 Short trên Google Drive đã chuyển vào thùng rác ngày 22/12/2026. Mục "Chưa làm" về dựng lại LD01–LD03 ở LDT-CP11 và phần gộp nhánh hết hiệu lực.
- Trong Git không có file video nên không có gì để xóa. Trên máy đã dựng: xóa file video của LD01–LD03 và LD01S–LD03S sau khi liệt kê cho chủ kênh xem.
- **Giữ lại:** lời đọc, kỳ phổ, số liệu máy chấm và điểm QA cũ trong kho, vì mã V7 và kiểm thử ô 3D đang dùng làm dữ liệu mẫu. Bảng Excel giữ nguyên. LD04 vẫn chờ chủ kênh.
- Góc "bàn cờ vua", tiếng trận và phụ đề theo nước áp cho các video dài dựng mới.

# GỘP NHÁNH • 22/12/2026 • `main` gồm đủ V6, V7 CP08, Shorts khai cuộc và phụ đề theo nước • Chủ kênh yêu cầu gộp
- Đã gộp `pilot-portrait-move-cue`, `codex/v7-han-so-cinema` (CP07–CP08) và `codex/opening-shorts-20261221` (lô 01–03) vào `main`. Hai chỗ trùng ở `klib/studio.py` và `klib/parallel.py`: giữ cả hai phần. Từ nay làm việc trên `main`.
- **Thay đổi khi dựng mới phim dài:** có giông mở trận (số đo hiện hành ở LDT-CP16), tiếng đánh trận theo quân, và phụ đề của câu gắn với nước đi chỉ hiện khi quân đã đáp (`hit_frame`, trễ 16 khung) để không lộ kết quả. Dựng lại LD01–LD03 sẽ mang cả ba thay đổi, không chỉ ô 3D.
- Đã kiểm: 156 kiểm thử Python, 8 kiểm thử Node; dựng thử 150 khung LD03 lượt 73 đủ ba khung và tiếng; khung 60 của cảnh mở sạch mây; nhãn "ĐANG ĐI QUÂN" đổi đúng khi quân đáp ở bản dọc.
- **Chưa làm:** chưa dựng trọn tập nào bằng bản gộp; chủ kênh chưa nghe duyệt tiếng CP08; 48/57 Shorts Matrix chưa dựng. Không đăng.

# LDT-CP11 • 22/12/2026 • Ô 3D cột trái đổi sang góc "bàn cờ vua" • Chủ kênh duyệt mẫu tĩnh và yêu cầu hợp nhất
- Lý do: chủ kênh thấy ô 3D khó theo dõi. Nay máy đặt cao, đứng yên, thấy trọn bàn ô kem và nâu; vệt vàng chỉ đường đi, đế đỏ/xanh phân phe, vòng đỏ khi chiếu; ăn quân thì tiến nhẹ rồi lùi về. Bàn 2D V5, bảng máy chấm, quân 3D, đòn đánh, tiếng và nhịp không đổi.
- Mã: `v6/web/battle/js/boardView.js`, sân `hanso_ban`, `klib.ldt.left_episode` (hậu tố `_ban1`). Trở lại mẫu B: `XQ_LEFT3D=can`.
- Đã kiểm: mọi nước thật của LD01–LD03 theo độ dài đoạn đã giao, quân đi, quân bị bắt và Tướng bị chiếu luôn trong khung (`klib/test_left3d.py`). Dựng thử 5 đoạn qua đường ống của kho: lệch va chạm 0 khung, khoảng 0,31–0,45 s/khung trên máy 2 lõi (llvmpipe).
- **Chưa làm:** LD01–LD03 đã giao vẫn là góc cũ. Muốn đổi phải chạy lại `battle3d`, `final` và QA trên máy còn `out/v5` của tập đó. Chưa chấm lại Vision QA. Không đăng.

# V7 CP06 • 19/12/2026 • Duyệt bảy pha chiến đấu • Chưa nghiệm thu
- Nối CP05 `3935a24` trên nhánh `codex/v7-han-so-cinema`. Bản 42 giây gồm 7 pha bắt theo kỳ phổ thật dùng CP06. LD01 196,8 giây và bản 720p giữ CP05. Dùng `XQ_CLOSEUP=1` để thử lớp mới với tập dài. Chưa đo toàn bộ tập ở chế độ này.
- Thêm giáp vai và cổ áo, cơ ngựa, bóng theo khớp chân, góc sau vai và phép tính tầm với cho Tướng, Sĩ, Mã, Tốt. Đã sửa hiện tượng giật khi chỉnh hướng cổ tay và kích vượt điểm đỡ. Tách giai điệu theo quân, thêm tiếng đất sỏi và phản xạ hai kênh. Ghi tiến độ mỗi 24 khung, thử khôi phục cảnh Mã thành công.
- Clip bảy pha đạt −13,9 LUFS và −1,6 dBTP. Hai bản LD01 đạt −14 LUFS và −2,2 dBTP. Cổng tên PASS, lệch chạm 0 khung và trễ AAC tối đa 1 ms ở cả ba bản. Bảng xem ảnh trước và sau kèm sáu giai đoạn và góc phát lại đã kiểm ở ba độ rộng. Xem [báo cáo](v7/QA.md) và [cách chạy lại](v7/README.md).
- Vẫn thiếu tệp cấu hình và registry XQW1 gốc. Chưa xuất bản phát hành. Chưa kiểm thiết bị iPhone thật. Tiếp tục với khuôn mặt, động tác chân thú và tiếp xúc vật lý. Không dùng API trả phí, không đăng YouTube.

# V7 CP05 • 19/12/2026 • Ba bản xem thử nội bộ • Chưa nghiệm thu
- Nhánh `codex/v7-han-so-cinema` kế thừa V6 CP09, gộp atlas V7 CP03 và cập nhật CP10. Mã mới chỉ bật khi chọn V7. Giữ bàn V5, kỳ phổ, luật và XQW1.
- Đã dựng LD01 39 lượt, 8 pha bắt, 196,8 giây ở 1080p và 720p. Đã dựng riêng 7 pha bắt thật cho đủ 7 loại quân, 42 giây. Dùng Master Timeline thử vì không có bản xuất tập dài trong Git. Chỉ thử ghép lớp hình CP09 trên một cảnh.
- Ba cổng tên PASS, lệch mốc hình 0 khung, độ trễ AAC tối đa 48 mẫu ở 48 kHz, −14 LUFS, đỉnh từ −2,2 tới −2,1 dBTP. Đã sửa cú nhảy zoom, âm phát lại và dải đen lớp CP09. Xem cách dựng ở [v7/README.md](v7/README.md), điểm và lỗi ở [v7/QA.md](v7/QA.md) cùng số đo từng lượt trong `v7/evidence`.
- Chưa có cấu hình và registry gốc XQW1. Không cấp mã cho preview, không phát hành. Cần kiểm tra quyền nguồn LDT, iPhone thật, chuyển động và âm sắc. Không dùng API trả phí, không đăng YouTube.

# LDT-CP10 • 19/12/2026 • Giao 28 clip dài đánh số 01–28 + 3 Short lên Drive • chưa đăng
- Theo yêu cầu chủ kênh: gửi lại từng clip dài theo thứ tự đăng, mỗi tin một file: 01 PV01M, 02 C01, 03 C02, 04 B01, 05 B02, 06–25 TH01–TH20, 26–28 LD01–LD03. Tên file `out/v5/giao1080/NN_CODE.mp4` (liên kết cứng tới bản master 1080p); cổng tên MC PASS cả 28.
- Công cụ gửi giới hạn 400 MiB: C02 (404 MiB) và LD03 (498 MiB) nén lại x264 2 lượt, vẫn 1080p30, gắn BT.709, tiếng chép nguyên (MD5 âm thanh trùng bản master): C02 373 MiB (SSIM 0,9986), LD03 376 MiB (SSIM 0,998). Bản master gốc giữ nguyên.
- 3 Short LD01S–LD03S tải lên thư mục Drive “Kỳ Đài Phong Vân – Shorts Lâm Dịch Tiên (3 clip, 2026-12-19)”, dung lượng khớp từng byte. Connector Drive lúc này trỏ tới tài khoản khác tài khoản chứa gói SEO 25 video, nên thư mục mới nằm ở gốc Drive của tài khoản đang kết nối.
- Còn chặn trước khi đăng: PV01M phải dựng lại từ gói duyệt; C02 chờ xác nhận tên khai cuộc; LDT chờ duyệt LICENSE_REGISTER. LD04 BLOCKED_OWNER_DECISION; LD05–LD10 HOLD.

# LDT-CP09 • 18/12/2026 • Nhãn 3D ghi phe + sáng hơn • LD01–LD03 QA_PASS 92,7 / 93,0 / 93,2 • REVIEW, chưa đăng
- Theo đề xuất CP08, chủ kênh đồng ý: biển tên quân trong ô 3D ghi kèm phe (“Tốt Đỏ” / “Tốt Đen”, “Tượng Đen” / “Mã Đỏ”), chữ tự co (49→34 px) cho vừa nửa khung khi có quân bị bắt; phơi sáng cảnh cận 1,1 (sân mặc định 0,92). Đoạn mới đặt tên `_focus2` (mẫu B gốc `_focus1` giữ nguyên).
- Dựng lại 3D (LD02 51, LD03 83, LD01 40 đoạn; lệch 0 khung), video, Shorts; cổng tên MC PASS cả 6 file. QA: LD01 **92,7**, LD02 **93,0**, LD03 **93,2**. Điểm 3D Vision 6 / 5,5 / 5: vẫn chê khung nhỏ, cảnh xa còn tối — giới hạn của cột 504 px khi giữ nguyên bàn 2D V5.
- Bản CP08 cất ở `cache/ldt/cp08_focus1`. Sổ chi API 19,42/40 USD.

# LDT-CP08 • 18/12/2026 • Mẫu B cho 3D cột trái LD01–LD03 • QA_PASS 92,5 / 92,9 / 93,4 • REVIEW, chưa đăng
- Chủ kênh cho phép tăng tốc. API không thay được dựng hình CPU, nên tăng tốc bằng bản PR #4 đã gộp (3D 63 s/đoạn 144 khung; dựng video 18 phút ≈ 14 phút thay vì ≈ 45 phút) và chấm QA 3 tập song song bằng API.
- Mẫu B (`focusMove`, máy quay giữ quân đi và quân bị bắt, nhãn tên quân, quân bị bắt gạch chéo) áp cho mọi tập LDT trong `klib.ldt battle3d` (trước chỉ LD01). Dựng lại 3D: LD02 51 đoạn, LD03 83, LD01 40; tất cả lệch 0 khung.
- QA: LD01 **92,5**, LD02 **92,9**, LD03 **93,4**; đồng bộ 15/15; cổng tên MC PASS cả 3 tập dài và 3 Short. Điểm 3D của Vision API 6 / 6 / 5 (bản trước 4 / 5 / 5). Còn chê: cảnh tối, hai nhãn cùng tên quân khó phân biệt bên (“Tốt”/“Tốt”), chữ nhãn khung nhỏ.
- Bản trước mẫu B cất ở `cache/ldt/cp07_nofocus`. Sổ chi API chung 19,19/40 USD.

# LDT-CP07 • 18/12/2026 • LD02, LD03 dựng lại bố cục V6 • QA_PASS 92,5 và 93,2 • REVIEW, chưa đăng
- Chủ kênh duyệt mẫu LD01 V6, yêu cầu làm lại LD02 và LD03. **LD02** 17:58, 3D 51 đoạn (6.724 khung), lệch 0 khung, QA **92,5/100**. **LD03** 29:29, 3D 83 đoạn (12.247 khung), lệch 0 khung, QA **93,2/100**. Cả hai −14 LUFS, cổng tên MC PASS, gói SEO `out/v5/goi_ldt/0{2,3}_LD0{2,3}`.
- **Lỗi tìm thấy và đã sửa:** câu phụ đề 4 dòng trong Short đè lên dòng “Xem trọn ván trong video dài” (mỗi Short LD01S/LD02S/LD03S có 1 câu như vậy). `ldseo.compose` thu cỡ chữ đến khi dòng cuối dừng trên chân khung; dựng lại cả 3 Short, cổng tên MC PASS, chấm QA lại (LD01 91,7; LD02 92,5; LD03 93,2). Bản LD01S, LD02S gửi trước đó có lỗi này.
- Nhánh chung có thêm PR #4 (tăng tốc dựng CPU, giọng Chiến Quốc) và **mẫu B cho ô 3D trái LD01** (giữ quân đi và quân bị bắt trong khung, giảm lóa) từ phiên khác; đã gộp không xung đột, 125 kiểm thử đạt. LD02–LD03 dựng trước khi có mẫu B nên chưa có góc máy mới.
- Bản bố cục cũ cất ở `cache/ldt/LD02_v1_oldlayout`, Short lỗi ở `cache/ldt/shorts_overlap`. LD04 BLOCKED_OWNER_DECISION; LD05–LD10 HOLD.

# LDT-CP06 • 18/12/2026 • Bố cục V6 cho phim dài • LD01 dựng lại QA_PASS 91,7 • CHỜ DUYỆT MẪU, chưa đăng
- Chủ kênh duyệt: dừng LD03, làm lại LD01 theo bàn V6. **3D Hán Sở ở cột trái cho mọi nước thật** (`klib.ldt battle3d`): 40 đoạn (1 toàn cảnh + 39 nước), 5.693 khung, va chạm lệch tối đa **0 khung**; giữa hai nước giữ khung cuối, nhánh biến hiện bàn thế gốc. Nhãn “MINH HỌA 3D · LƯỢT n · NƯỚC THẬT” trên mọi khung. Bàn 2D V5 giữ nguyên.
- Bảng máy cột phải chữ lớn hơn; dải “DỪNG LẠI SUY NGHĨ” đếm ngược cỡ lớn ở đáy.
- **Lỗi tìm thấy khi xem lại và đã sửa:** (1) cảnh dừng in tên nước sắp đi ở cột phải → lộ đáp án; nay ghi “CÂU ĐỐ CHO KHÁN GIẢ”. Bản LD01 cũ đã gửi trước đó có lỗi này; 25 video Tam Hùng/lô 1 không có cảnh dừng. (2) Thẻ Tuyệt kỹ/so sánh biến đè dòng chú thích máy → bỏ chú thích khi có thẻ. (3) Thẻ Tuyệt kỹ nước Đỏ nằm dưới khung 3D → luôn ở cột phải. (4) Tia kiếm quanh chân dung không còn vẽ đè bảng máy.
- LD01 mới: 15:03, −14,4 LUFS / −1,0 dBTP, cổng tên MC PASS, QA **91,7/100**: đồng bộ 3D 15/15 (phủ 39/39). Vision API chấm “đọc rõ trên điện thoại” 6,0/10, riêng 3D 4/10 vì khung nhỏ, khó thấy quân nào đánh quân nào. Shorts LD01S 58,5 s PASS. Bằng chứng `klib/evidence/LDT/LD01.*` (bản cũ đổi tên `LD01.v2_oldlayout.*`).
- API: sổ chi chung 18,67/40 USD (LDT 7,70). LD02 (bố cục cũ, QA 93,0) và LD03 (đã dừng; timeline/srt lưu `cache/ldt/LD03.*.pre`) chờ duyệt mẫu để dựng lại. LD04 BLOCKED_OWNER_DECISION; LD05–LD10 HOLD.

# LDT-CP05 • 18/12/2026 • Lâm Dịch Tiên – Vô Địch Trung Pháo • LD01 QA_PASS • REVIEW, chưa đăng
- **LD01** (Lâm Dịch Tiên – Vương Hạo Nhiên, 39 lượt): 15:03, 1080p30, bảng máy chấm + đồ thị lợi thế, 4 màn dừng 5 s, 3 đoạn 3D lệch 0 khung, −14,4 LUFS / −1,0 dBTP, cổng tên MC PASS (OCR 311 khung, ASR 903 s). QA **93,2/100** (85,7 chưa tính chấm hình). Shorts LD01S 58,5 s PASS. Gói `out/v5/goi_ldt/01_LD01` (SRT 303 dòng, bìa, JSON).
- Nhãn máy khi có đường bí ghi rõ bên: “ĐỎ CÓ ĐƯỜNG BÍ” / “ĐỎ ĐÃ CHIẾU BÍ” (bản trước “BÍ · ĐỎ” dễ hiểu ngược; đã dựng lại).
- Bước mới `klib.ldt tune`: tập ≤ 29:50, lượt quá ngắn thêm một câu bám facts. LD02 nhịp ước 0,92, đang dựng; LD03 ước 29:49 (bỏ 5 nhánh), chờ dựng.
- **Chặn:** API chạm hạn mức tài khoản (mở lại 01/01/2027) dù sổ chi 18,45/40 USD → chờ chủ tài khoản; chấm hình và câu bổ sung làm trong phiên, ghi `vision_mode`. **LD04** 124 lượt: nhịp tối thiểu ≈ 31 phút > 30 phút; lời đủ 124 lượt ước 37:28 → BLOCKED_OWNER_DECISION (đề xuất chia 2 tập). LD05–LD10 HOLD (chưa nhận 10 ván).
- Matrix: `LAM_DICH_TIEN_MASTER_MATRIX.xlsx` (11 trang, recalc 0 lỗi). Không đăng, không tự tăng ngân sách.

# KLIB-CP21 • 17/12/2026 • Gói SEO 25 video lưu lên Google Drive • REVIEW, chưa đăng

Tiếp nối CP20. Chủ kênh yêu cầu lưu gói SEO lên Google Drive, không tải 25 video.

- Thư mục Drive mới "Kỳ Đài Phong Vân – Gói SEO 25 video (2026-12-17)" (id `1G5ZzlKpJQy6OcnviBOIEshkhGLZhVSf5`): 25 thư mục con `NN_MÃ`, mỗi thư mục 3 file `.srt`, `.jpg`, `.json` (75 file), cộng ảnh xem trước 25 bìa. Không có file MP4 nào.
- Excel tổng hợp chuyển thành Google Sheet "TongHop_SEO_25_video" (id `1PJ9aNLRiIoy4g_tJtyAEN5FxABMDDNbDK3u--WmDE50`): 9 tab như bản Excel, công thức tính lại đúng (25 video, 8:53:18, 9.765 câu, 25/25 PASS), không ô lỗi. Tab "Tổng hợp" thêm cột AA "Thư mục Drive" (HYPERLINK tới thư mục từng video); cột này chỉ có trên bản Drive.
- Kiểm: dung lượng Drive báo lại khớp từng byte với file trong out/v5/goi, 75/75 và ảnh xem trước. Không tìm thấy sheet SEO cũ nào của kênh cờ tướng trên Drive nên không ghi vào file có sẵn. Sửa gói về sau: ghi vào đúng Sheet và thư mục trên, không tạo bản mới.

# KLIB-CP20 • 17/12/2026 • Gói SEO 25 video (SRT, bìa, JSON, Excel) • REVIEW, chưa đăng

Tiếp nối CP19. Chủ kênh yêu cầu gói SEO cho cả 25 video: SRT đồng bộ lời, thumbnail JPG, JSON tiêu đề/mô tả/từ khóa/hashtag/metadata, kèm Excel tổng hợp. Không đăng.

- Công cụ [klib/seopack.py](klib/seopack.py) dựng `out/v5/goi/NN_MÃ/{NN_MÃ.srt,.jpg,.json}`; biên tập tiêu đề, câu mở, chữ bìa và câu hỏi ghim nằm trong [klib/scripts/seo.json](klib/scripts/seo.json), viết theo kỳ phổ, hồ sơ và bối cảnh đã kiểm. Kiểm thử [test_seopack.py](klib/test_seopack.py); toàn bộ 84 đạt, 1 bỏ qua.
- **SRT**: mỗi câu lấy đúng vị trí mẫu tiếng trong bản dựng; câu dài chia ≤ 2 dòng × 42 ký tự, ranh giới chốt vào chỗ ngắt hơi của giọng đọc, không tách tên riêng; UTF-8, 0 chồng lấn, 9.765 câu. Đo bằng faster-whisper small trên 3 video: lệch trung vị 25–95 ms, 90% câu lệch ≤ 0,2 giây ([số liệu](klib/evidence/CP20/srt_sync_check.json)); sau đó dời sớm 0,08 giây.
- **Bìa** 1280×720: lô 1 ghi "AI ĐẤU AI", Tam Hùng ghi "KỲ PHỔ THẬT năm" với huy hiệu tên kỳ thủ, không dùng ảnh người thật; bàn cờ là thế thật trong ván. OCR đọc lại từng bìa để kiểm tên MC.
- **JSON** theo trường YouTube Data API (title, description, tags, categoryId, ngôn ngữ vi, privacyStatus private) và phần SEO: từ khóa chính không trùng giữa 25 video, từ khóa phụ, ý định tìm kiếm, hashtag, chapters từ mốc thật, playlist, bình luận ghim, sự kiện, nguồn, hàng chờ sau khi đăng. Từ khóa chọn từ [gợi ý YouTube Autocomplete](klib/evidence/CP20/youtube_autocomplete_2026-12-17.json), không có số lượt tìm kiếm; không dùng tên kênh khác làm tag. Tiêu đề 50–70 ký tự, tags ≤ 500 ký tự theo cách YouTube đếm.
- Cổng tên MC chạy trên cả gói (chữ JSON, từng dòng SRT, OCR bìa): 25/25 PASS. Mỗi gói gắn sha256 của file master đã qua cổng ở CP19.
- [Excel tổng hợp](klib/evidence/CP20/TongHop_SEO_25_video.xlsx): 9 sheet, tổng 25 video, 8:53:18. JSON của 25 gói trong [klib/evidence/CP20/seo](klib/evidence/CP20/seo); SRT và JPG nằm trong out/v5/goi (tạo lại được bằng lệnh `python -m klib.seopack out/v5/goi`).
- CHỜ DUYỆT: danh mục (đề xuất Gaming 20), không dành cho trẻ em, không bật nhãn nội dung tổng hợp, thứ tự phát hành; PV01M còn chặn vì phải dựng lại từ gói duyệt, C02 chờ xác nhận tên khai cuộc. Không gọi API Claude, không tiêu credit dịch vụ ngoài.

# KLIB-CP19 • 17/12/2026 • QA Gate tên MC (vĩnh viễn) • Tam Hùng 20/20 tập • REVIEW, chưa phát hành

Tiếp nối CP18. Chủ kênh cấm tuyệt đối hiển thị hoặc đọc tên MC trong mọi video dài và Shorts (phụ đề, mở đầu, kết thúc, nhánh phân tích). Preset giọng giữ nguyên, chỉ dùng nội bộ. Luật ghi trong [AGENTS.md](AGENTS.md), áp dụng cả Autopilot.

- **Cổng bắt buộc** [klib/namegate.py](klib/namegate.py). `pre` quét mọi chuỗi của plan và kịch bản tập trước khi tổng hợp giọng hoặc render; trường nội bộ `preset`/`voice` được bỏ qua. `post` quét video đã master: chuỗi timeline, plan và SEO, từng dòng SRT, OCR tiếng Việt (tesseract) trên ảnh bìa và khung hình (giữa mỗi cảnh, mỗi giây ở 12 giây đầu và 20 giây cuối, mỗi 10 giây, dải trên phóng 2 lần), ASR toàn bộ tiếng (faster-whisper base, xác nhận lại bằng small ±1,5 giây). So khớp mờ chịu dấu, tách chữ, viết liền, sai 1 ký tự; không bắt nhầm "Thượng Hải đang", "cả hai đang", "đăng quang". Có tên thì QA FAIL và dừng; báo cáo `.namegate.json` khóa theo sha256 của file.
- **Gắn vào quy trình**: studio.render gọi `pre`; speech.generate chặn từng câu trước TTS; autopilot thêm bước `name_gate_pre` và `name_gate_post`; bundle từ chối giao gói khi báo cáo chưa PASS hoặc sha không khớp; skill Shorts đố thế thêm bước cổng. [test_namegate.py](klib/test_namegate.py) 21 ca. Toàn bộ kiểm thử: 79 đạt, 1 bỏ qua.
- **Đối chứng dương**: bản xem TH01 cũ còn tên MC → QA FAIL, OCR thấy tên ở 169/169 khung, ASR bắt 6/6 lần đọc (5 xác nhận bằng small). [Biên bản](klib/evidence/CP18/control_OLDTH01.namegate.json).
- **Rà toàn bộ 25 video đã sản xuất** (PV01M, C01, C02, B01, B02, TH01–TH20): 25/25 PASS, sha khớp bản giao, 0 lần trúng. Đã quét 11.908 khung OCR, 7.762 dòng phụ đề, 76.167 chuỗi timeline, 32.004,5 giây lời (khoảng 8,9 giờ). Quét chữ toàn kho kịch bản, plan, timeline, SRT: 129.870 chuỗi, 0 lần trúng. Biên bản từng video trong [klib/evidence/CP18](klib/evidence/CP18). Tên MC chỉ còn ở trường preset nội bộ, hằng số trong mã và tài liệu nội bộ.
- **Tam Hùng đủ 20 tập**: 19 tập TH02–TH20 đã viết lời (API), qua `longform check`, render, videoqa, master, cổng tên MC; bản xem 720p đã gửi chủ kênh. Biên bản pgn, seal, QA và nhật ký UCI nén trong [klib/evidence/CP17](klib/evidence/CP17).

| Tập | Nước kiểm | Dài | Tương quan tiếng | LUFS | True peak | Cổng tên MC |
|---|---|---|---|---|---|---|
| TH01 | 152 | 23:04 | 0,9978 | −14,4 | −1,6 | PASS |
| TH02 | 56 | 19:13 | 0,9984 | −14,4 | −1,3 | PASS |
| TH03 | 147 | 23:16 | 0,9984 | −14,4 | −1,1 | PASS |
| TH04 | 118 | 23:23 | 0,998 | −14,3 | −1,2 | PASS |
| TH05 | 103 | 22:11 | 0,9983 | −14,4 | −1,4 | PASS |
| TH06 | 66 | 19:13 | 0,998 | −14,4 | −1,3 | PASS |
| TH07 | 67 | 19:56 | 0,9976 | −14,4 | −1,6 | PASS |
| TH08 | 97 | 23:26 | 0,998 | −14,4 | −1,6 | PASS |
| TH09 | 127 | 24:06 | 0,9986 | −14,3 | −1,1 | PASS |
| TH10 | 90 | 22:54 | 0,9983 | −14,5 | −1,3 | PASS |
| TH11 | 91 | 22:35 | 0,9983 | −14,4 | −1,6 | PASS |
| TH12 | 135 | 22:38 | 0,9981 | −14,4 | −1,5 | PASS |
| TH13 | 90 | 22:02 | 0,998 | −14,4 | −1,4 | PASS |
| TH14 | 59 | 18:59 | 0,9979 | −14,4 | −1,6 | PASS |
| TH15 | 137 | 24:36 | 0,9983 | −14,4 | −1,4 | PASS |
| TH16 | 107 | 22:06 | 0,9973 | −14,4 | −2,1 | PASS |
| TH17 | 98 | 23:05 | 0,9984 | −14,3 | −1,0 | PASS |
| TH18 | 172 | 25:44 | 0,9979 | −14,3 | −1,2 | PASS |
| TH19 | 77 | 19:43 | 0,9983 | −14,5 | −1,0 | PASS |
| TH20 | 67 | 19:07 | 0,9985 | −14,4 | −1,1 | PASS |

- Sửa trong lô: giọng đọc đánh vần tên miền nguồn (`speech.voiced`) vì TH06 đọc quá nhanh ở câu có tên miền; master cho phép 6 vòng chỉnh (TH16 cần hơn 4); TH18 bỏ một tên chiêu vượt trần 8.
- Chi phí Claude API toàn phiên: khoảng 39,1 trên 50 USD. Không cần gọi thêm.
- Còn mở: nghe từng câu, xem trên điện thoại, chủ kênh duyệt nguồn và quyền (REVIEW), chốt thứ tự phát hành trong [SERIES_TAMHUNG.md](SERIES_TAMHUNG.md). Chín ván kế hoạch đầu đã được thay vì thiếu nguồn thứ hai; một số ngày, nơi, năm chỉ có một nguồn sách nên lời không khẳng định. Không tự đăng.

# KLIB-CP18 • 17/12/2026 • Bỏ tên MC • Tam Hùng 20 tập đủ nguồn • REVIEW, chưa phát hành

Tiếp nối CP17. Chủ kênh yêu cầu không nói tên MC trong clip và sửa lại 5 clip lô 1 (cùng TH01).

- **Bỏ tên MC**: `stage.header` không còn in tên MC lên đầu hình; lời B01, B02, C01, C02, TH01 bỏ câu nêu tên. Giọng đọc giữ nguyên preset. [test_noname.py](klib/test_noname.py) chặn tên MC trong mọi kịch bản tập và trên đầu hình; mẫu brief và bộ kiểm lời của các tập mới cũng cấm người dẫn xưng tên.
- Dựng lại cả 6 clip, qua videoqa và master (báo cáo QA cập nhật trong evidence CP16/CP17):

| Clip | Nước kiểm | Dài (giây) | Tương quan tiếng | Sai số ô tối đa | LUFS | True peak |
|---|---|---|---|---|---|---|
| PV01M | 276 | 1052,0 | 0,9895 | 8,50 | −14,5 | −1,1 |
| C01 | 156 | 1125,4 | 0,9984 | 7,22 | −14,4 | −1,2 |
| C02 | 234 | 1131,2 | 0,9885 | 8,00 | −14,5 | −1,4 |
| B01 | 152 | 1101,0 | 0,9923 | 7,49 | −14,4 | −1,3 |
| B02 | 107 | 1110,5 | 0,9978 | 7,39 | −14,3 | −1,3 |
| TH01 | 152 | 1383,6 | 0,9978 | 7,89 | −14,4 | −1,6 |

- **Tam Hùng**: cả 19 hồ sơ TH02–TH20 qua `history verify` (mỗi nước, điểm dừng, kết quả ≥2 nguồn khác site; bản sao cùng sách tính một nguồn). Chín ván kế hoạch đầu thiếu nguồn thứ hai đã được thay, không nới luật kiểm. Chi tiết, thông tin chỉ có một nguồn và thứ tự phát hành đề xuất trong [SERIES_TAMHUNG.md](SERIES_TAMHUNG.md).
- Lời đã viết và qua `longform check`: TH02, TH03, TH06, TH07, TH08, TH09, TH11, TH14, TH15, TH16. Các tập còn lại đang chạy máy phân tích và viết lời; render từng tập theo hàng đợi.
- Còn mở: nghe từng câu, xem trên điện thoại, chủ kênh duyệt nguồn/quyền (REVIEW) và thứ tự phát hành. Không tự đăng.

# KLIB-CP17 • 17/12/2026 • Tam Hùng Kỳ Đài • pilot TH01 • REVIEW, chưa phát hành

Tiếp nối CP16 trên nhánh claude/charming-thompson-ggiotd. Chủ kênh giao làm loạt 20 tập dài 15–30 phút về các ván có thật giữa Dương Quan Lân, Hồ Vinh Hoa và Vương Gia Lương, lời bình theo khuôn 60/30/10. Lô này làm nền móng và tập pilot TH01. Theo AGENTS.md, các tập còn lại chờ duyệt, không sản xuất hàng loạt.

- **Chế độ kỳ phổ thật** [klib/history.py](klib/history.py): kỳ phổ gốc nằm trong `klib/records/THxx.json`. `verify` đòi mỗi nước, điểm dừng và kết quả có ít nhất 2 nguồn độc lập (tính theo site; nguồn đảo thứ tự nước không được tính ở các lượt bị đảo). Máy Fairy-Stockfish NNUE chấm sau ván, 1M nút mỗi thế, MultiPV 2, 1 luồng; kết quả niêm phong và audit lại từ nhật ký UCI. longform gắn nhãn máy (sai lầm nặng, sai lầm, nước kém chính xác, nước hay) và chặn câu gán suy nghĩ, cảm xúc, lời nói hay dấu ngoặc kép cho người thật. Lượt 0 phải nói "có thật", không được viết "AI đấu AI". Video dùng biển tên kỳ thủ thay nhân vật hoạt hình, nhãn "KỲ PHỔ THẬT 1960".
- **Nghiên cứu** [SERIES_TAMHUNG.md](SERIES_TAMHUNG.md): 84 ván giữa ba người trong kho wxf.ca (qua wukong-xiangqi), bỏ trùng còn 78; đã chọn 20 tập kèm dự phòng. Tôn trọng chặn máy: dpxq và trang ván xqipu không tải tự động. Riêng TH01 đã đủ nguồn từng nước; 19 tập kia chờ nguồn chuỗi nước thứ hai. Sổ quyền thêm 4 nguồn REVIEW.
- **TH01** Dương Quan Lân – Hồ Vinh Hoa, giải cá nhân toàn quốc 1960, Bắc Kinh, vòng 3, Đen thắng. 152 lượt, đối chiếu xqipu, wxf.ca và bilibili: mỗi nước có ≥2 nguồn, điểm dừng 2 nguồn, kết quả 3 nguồn. Xqipu dư 4 nước và wxf đảo lượt 4 và 6, đều đã ghi chú. Hồi ký ghi 78 hiệp và ngày khác, nên lời không nêu ngày. Biên bản [TH01.pgn](klib/evidence/CP17/TH01.pgn), seal, QA và nhật ký UCI cùng 36 điểm đo sâu (3M nút) đã nén.
- Lời 302 câu do API viết (2 phần), 11 nhánh biến máy, 8 tên chiêu đúng lượt. Tỷ lệ từ A 60,8% / B 29,4% / C 9,8%, ước 1406 giây. Đã sửa tay 5 câu: số đọc quá dài, số lặp, cách diễn đạt điểm kết thúc (chỉ 1 nguồn nêu Đỏ chịu thua, nên lời nói "chưa đủ 2 nguồn"). 8 câu C chuyển sang B vì thời lượng C vượt trần 13%.
- Render 23:04 (1383,6 giây, 1920×1080, H.264 BT.709). Videoqa: 152/152 nước, 22 cảnh biến, 11 lần quay về, sai số ô tối đa 7,46, tương quan tiếng ≥0,998. Master −14,4 LUFS / −1,5 dBFS, kèm bản xem 720p (out/v5, không vào Git).
- Sửa lỗi: bộ lọc người thật khớp nhầm chữ "khoảng"; so nhánh có chiếu bí bị đảo chiều; thông báo lỗi kiểm. Kiểm thử 55 đạt, 1 bỏ qua (thêm [test_history.py](klib/test_history.py)).
- Chi phí Claude API của TH01: 1,39 USD. Tổng phiên: 13,62 trên 50 USD.
- Còn mở: nghe từng câu, xem trên điện thoại, chủ kênh duyệt nguồn và quyền (REVIEW), tìm nguồn nước thứ hai cho TH02–TH20 trước khi dựng tiếp.

# KLIB-CP16 • 17/12/2026 • Lô 1 (P1) • REVIEW, chưa phát hành

Tiếp nối CP15 trên nhánh claude/charming-thompson-ggiotd. Chủ kênh duyệt dùng Claude API (Opus 5.5, effort high, ngân sách 50 USD) làm lô 1 gồm 5 tập P1 của Matrix: A01, B01, C01, C02, B02. Nguyên tắc giữ nguyên: AI đấu AI, không sửa nước máy đi, không phát hành, không chạy hàng loạt.

- **A01 (PV01M)** đã render: dài 17:32 (1052 giây), qua videoqa (276/276 nước). Master −14,2 LUFS, true peak −1,0 dBFS. Đây là bản xem trước dựng từ [first.pgn](klib/evidence/first.pgn) đã niêm phong và điểm nhánh gốc trong editorial.json ([klib/preview.py](klib/preview.py)), vì container không có nhật ký UCI gốc. Cần dựng lại trên máy có gói duyệt trước khi phát hành.
- **Bộ dựng tập dài cho ván mới** [klib/longform.py](klib/longform.py), dùng cùng khuôn phối 60/30/10 của CP15. Bảng sự kiện máy tính ra từ ván: ký hiệu Việt, ăn quân, chiếu, quân còn lại, điểm máy (không đọc số) và tên chiêu đúng lượt. Mỗi nhánh đo sâu so nước đã đi với nước biến trong cùng một lần tìm 3 triệu nút; câu đố có thêm khảo sát MultiPV. Bộ kiểm từ chối khi số liệu, ký hiệu nước, số quân hoặc số hiệp không khớp thế cờ, khi câu C nằm ngoài cửa sổ, sai tỷ lệ từ, hoặc khi thời lượng ước ngoài 930–1170 giây. Số trong lời viết bằng chữ số, giọng đọc nhận bản đổi sang chữ. Bộ ước thời lượng hiệu chỉnh trên A01 lệch 1%. Master âm thanh ở [klib/master.py](klib/master.py).
- **C01**: ván mới c01b (Pháo đầu gặp Bình Phong Mã dựng sẵn 3 hiệp, mỗi nước 1,2 triệu nút), 156 lượt, hòa theo luật đếm. Có 16 lần ăn quân, đổi Xe ở lượt 12–13; nhánh lượt 12 cho thấy Đen né đổi thì thiệt nặng. Lời 252 câu do API viết rồi cắt bớt tay, có 7 nhánh. Render 18:47, qua videoqa và audit, master −14,4 LUFS / −1,1 dBFS.
- **B02**: thế tự dựng (giữ 15 lượt đầu ván tập free3, lượt 16 Đen chiếu Pháo 2 bình 5). Khảo sát cho thấy nước vừa đỡ vừa chiếu lại (Pháo 5 tiến 4) bị máy chấm nghiêng về Đen, nước tốt nhất là Mã 3 tiến 5 ăn quân chiếu. Ván b02 dài 107 lượt, Đỏ thắng vì Đen hết nước. Render 18:32, qua videoqa 107/107, master −14,3 LUFS / −1,4 dBFS.
- **B01**: lọc 2.018 thế ứng viên trong kho ván tập, chỉ một thế đạt đề "ăn Xe là thua" mà Đen vẫn có nước giữ thế: ván free2 lượt 41, Đỏ đi Pháo 6 bình 7 (nước thứ ba của máy, không phải nước hỏng). Đen ăn Xe bằng Mã 2 tiến 3 thì Pháo 7 tiến 7 chiếu bí ngay; Tướng 5 bình 6 giữ thế (kiểm ở 3 triệu nút). Ván b01 từ thế đó dài 152 lượt, hòa theo luật đếm. Lời 222 câu (API viết, cắt bớt đoạn tàn cuộc lặp), render 18:22, qua videoqa 152/152, master −14,4 LUFS / −1,1 dBFS.
- **C02**: bài hướng dẫn tiếng Việt chỉ tả "Pháo đầu Mã đội" (giáp mã pháo) là Pháo đầu rồi lên Mã liên kết kiểu tiền mã hậu pháo, không có thứ tự nước chuẩn. Kênh dựng 13 lượt: Đỏ Pháo 2 bình 5, Mã 2 tiến 3, Tốt 5 tiến 1, Mã 3 tiến 5, Tốt 5 tiến 1, Pháo 5 tiến 3, Mã 5 tiến 4; mọi nước Đen trong đoạn này do máy chọn. Máy chấm vài nước dựng sẵn của Đỏ kém nước máy chọn, lời đã nói rõ. Ván c02b dài 234 lượt, hòa theo luật đếm: Đen đổi Pháo, Mã Đỏ vào cung ăn Pháo rồi bị Tượng bắt lại; khảo sát xếp Tốt 7 tiến 1 trên nước đổi Pháo. Lời 208 câu, 7 nhánh; render 18:53, qua videoqa 234/234, master −14,4 LUFS / −1,4 dBFS. Tên khai cuộc và thứ tự nước cần chủ kênh xác nhận trước khi phát hành.
- Biên bản [c01b](klib/evidence/CP16/c01b.pgn), [b02](klib/evidence/CP16/b02.pgn), [b01](klib/evidence/CP16/b01.pgn), [c02b](klib/evidence/CP16/c02b.pgn) đã niêm phong, kèm gói nhật ký UCI và đo sâu đã nén để audit lại, cùng báo cáo videoqa của 5 tập. Chi phí Claude API cả lô: 12,23 USD trên 50 USD.
- Cả 5 tập dừng ở REVIEW: chưa nghe từng câu, chưa xem trên điện thoại, chưa duyệt quyền và nội dung. Bản xem 720p và master nằm trong out/v5, không vào Git.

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

## COPYRIGHT-GUARD • 18/12/2026
Bổ sung watermark thử nghiệm XQW1 chạy CPU: nhúng tên, điện thoại, mã số tự tăng; kiểm giải mã MP4 trước QA V5; lập hồ sơ SHA-256/dHash/UTC. Không thay đổi phim đã đăng. Xem COPYRIGHT-GUARD.md về cấu hình riêng, giới hạn và kiểm thử; chưa thử qua YouTube thực tế.

## PERF-P01 • V6 CP13 • 18/12/2026

Nhánh codex/performance-v6-resume từ 8511c8c. Đã khảo sát hai trình dựng CPU, sửa lỗi cổng tên MC, mốc OCR, đối chiếu hit_frame và ghi sheet Hiệu năng CPU trong V6_MASTER_MATRIX.xlsx. 25 ca kiểm thử qua. [Báo cáo P01](PERFORMANCE_REPORT.md). Đang đo dựng mới, chưa kết luận tốc độ. Không dùng API trả phí, không xuất bản.

## PERF-P02 • Dựng song song và phục hồi

Đã chia đoạn V5/V6, dùng lại scene 3D và bản phối, kiểm khung và SHA khi phục hồi, giữ nguyên XQW1 và QA cờ. Sửa lỗi DTS đoạn cuối, vùng đệm nội suy và nhận diện dải màu của lớp trung gian. Đạt hồi quy V3, 96 kiểm thử và 2 kiểm thử bổ sung. [Báo cáo](PERFORMANCE_REPORT.md) · [Đo thử](v6/evidence/performance/P02.json). Đối chứng toàn tập còn đang chạy. Không tự xuất bản.

## PERF-P03 • Đối chứng bốn độ dài

Đã dựng và kiểm 8 MP4 thử nghiệm V5. Đạt cổng tên MC, XQW1, SHA, kiểm logic cờ và toàn bộ PTS. Tập dài 33.054 khung đạt 2,45× tính đến niêm phong. Đã sửa lỗi OCR tập dài, khóa SHA tệp đi kèm và kiểm thay đổi timeline khi chạy V6. 100 kiểm thử và 2 ca con qua, giữ nguyên hồi quy V3. [Số liệu](v6/evidence/performance/P03.json) · [Giới hạn phép đo](PERFORMANCE_REPORT.md). Đang tối ưu ba mẫu ngắn và đo riêng V6.

## PERF-P04 • Cân bằng tải và giảm kiểm lặp

Đã kiểm sáu bản thử sau hai vòng tối ưu. Mẫu 15 giây đạt 2,38×, Short đạt 2,11×. Mẫu 75 giây 1,77× còn dưới mục tiêu. Kiểm đủ các mốc watermark và dHash, ngưỡng tên MC, bộ đếm trong FEN và chia nhóm không rơi cảnh. 20 kiểm thử tập trung qua. [Báo cáo](PERFORMANCE_REPORT.md) · [Đo P04](v6/evidence/performance/P04.json).

## PERF-P05 • Đối chứng 3D và ghép V6

17/17 mốc đúng khung, giải mã đủ 2.250 khung, lệch hình tiếng 8 ms. Cả hai bản thử qua XQW1, SHA, cổng MC và kiểm bàn. Lớp 3D 75 giây đạt 4,25× với CPU llvmpipe, tổng thời gian 3D và ghép đạt 3,82×. Đã sửa lỗi tải biểu tượng và chạy lại probe. Bổ sung kiểm media vào quy trình V6. [Phạm vi](PERFORMANCE_REPORT.md) · [Bằng chứng](v6/evidence/performance/P05.json). Đang đo lại bản V5 sau thay đổi xử lý vùng ảnh tĩnh.

## PERF-P06 • Kiểm lại bốn độ dài

Tối ưu vùng ảnh tĩnh và cổng MC đã qua đối chiếu từng SHA. Tập dài P06 418,471 giây đến niêm phong và 261,4 giây kiểm tên. Mẫu 75 giây 1,96× còn thiếu mục tiêu. Đã xác định bước xử lý AAC có thể chạy song song. [Bảng thời gian](PERFORMANCE_REPORT.md) · [Bằng chứng](v6/evidence/performance/P06.json).

## PERF-P07 • Kết quả bốn độ dài

Đã tách AAC và sửa thang thời gian, trường bitrate, kiểm phục hồi khi âm thanh hỏng. Bốn mẫu V5 đạt 2,59×, 2,23×, 2,34× và 2,82× từ kiểm nguồn đến niêm phong. Cả bốn MP4 trùng SHA P06 và qua cổng MC. 122 kiểm thử và 2 ca con đạt. [Kết quả](v6/evidence/performance/P07.json) · [Phạm vi](PERFORMANCE_REPORT.md). Chưa merge hoặc phát hành.

## PERF-P08 • Tích hợp V6 tới 2b69455 và thử giọng Chiến Quốc

Đã xử lý xung đột trên nhánh riêng. Giữ ô minh họa 3D, điểm máy, dòng ghi nước vừa đi và dữ liệu Lâm Dịch Tiên. Hồi quy 125 ca cùng 2 ca con đạt. Mẫu 15 giây kiểm khung, bàn, XQW1 thử và tên MC đạt. Bản nghe PV01 dài 46,7 giây chờ duyệt giọng. [QA và lệnh chạy](PERFORMANCE_REPORT.md) · [Số liệu](v6/evidence/performance/P08.json). Chưa giao bản sản xuất.

## PERF-P09 • Đồng bộ V6 đến 11e188f và thử khẩu lệnh Chiến Quốc

Giữ thế cờ 3D lúc ngắt đoạn và kiểm lại mốc va chạm. Đã thêm trống trận, tù và và nhịp hô riêng cho bản nghe AI đấu AI PV01. Chín câu giữ mốc phụ đề, có 6 lượt thật, một biến 2 lượt và một lần về thế gốc. Đạt 128 kiểm thử, 2 ca con và hồi quy V3. [Kết quả](v6/evidence/performance/P09.json) · [Hướng dẫn nghe và kiểm](PERFORMANCE_REPORT.md). Chờ duyệt giọng và hiệu ứng. Chưa dựng tập dài bằng bản phối mới, chưa phát hành.

## V7 CP01–02 · Nhánh 2D

PR #4 hợp nhất tại 384bb21, gồm LDT CP06 và PERF P09. Đọc sổ gốc 4 sheet, KLIB 21, kế hoạch 100 tập 9, V6 6 và Lâm Dịch Tiên 11. Giữ đường chạy v6.make và ngăn đầu ra V7 riêng. Chưa có cấu hình chủ sở hữu cùng registry thật. Chỉ thử với sổ QA biệt lập.

## V7 CP03 · Atlas

Xuất thành công 14 atlas PNG trong 47,85 giây CPU-only (thời gian thực). Mỗi mẫu có 94 tư thế, gồm ba đòn, hai chu kỳ di chuyển và các phản ứng. Ảnh giữ cục bộ, tái tạo bằng node v7/bake.mjs.

## Matrix 100 · Lô 2 (từ 25/12/2026)

Chủ kênh giao làm hết 94 tập còn lại (trừ A16 chờ khán giả bình chọn), duyệt luôn 6 tập kỳ phổ H01–H06, làm xong tập nào gửi tập đó. Nhánh `claude/matrix-100-phan-con-lai`, không đụng main, không đăng YouTube.

- Dây chuyền `klib/m100.py`: play → deep → lời trong `klib/scripts/ep` → render → finish → note. `note` cất PGN vào `klib/evidence/M100` và ghi [MATRIX_100.xlsx](MATRIX_100.xlsx), bảng lô 2 trong [MATRIX_100.md](MATRIX_100.md).
- Thế xuất phát: đoạn đầu ván nháp trong kho (`klib/scout.py`), thế tự soạn (`klib/mutate.py`, `klib/compose.py`), cặp thế so sánh (`klib/pairs.py`). Lời luôn nói rõ thế do kênh dựng.
- Luật mới của kênh: hai máy cùng chấm gần 0 trong 30 lượt không ăn quân thì thỏa thuận hòa (`klib/referee.py`).
- Tập nhiều thế dùng khóa `more` trong hồ sơ; mỗi thế là một ván riêng, có biên bản riêng.
- Cột QA để `Chưa kiểm`: chưa có người nghe hết từng câu.

### Xong lô 2 • 27/12/2026

- Đủ 94/94 tập đã dựng và giao cho chủ kênh. Mỗi tập qua `videoqa`, master −14 LUFS và cổng tên MC, khớp sha256, có XQW1; mã cuối XQ-00002157. Vài mã bị bỏ vì dựng lại (G07 hai lần, B18 một lần).
- Hồ sơ tập có thêm khóa: `hints` (vòng xanh là ô tới được, dấu đỏ là ô cấm hoặc chân bị cản), `files` (số cột), `flip` (xoay bàn), `pauses` (ô câu đố đếm ngược).
- D12, B06, E10, E03, F10, B11 có thêm ván "nếu đi nước kia" từ cùng một thế; lời nói rõ là thế kênh dựng lại.
- Mở đầu có ô câu đố 5 giây thì lời trước nước đầu nên từ 83 từ trở xuống, không thì vượt mốc 30 giây. B18 từng vướng.
- G07 bị cổng chặn hai lần do ASR nghe nhầm ở câu không có tên ai: đã sửa lời và dựng lại, không nới cổng.
- Ô câu đố nay đọc bên sắp đi từ thế cờ (`studio.turn`). Trước đó suy từ số lượt nên sai khi Đen đi trước. Chỉ B18 dính và đã sửa trước khi giao.
- **Chưa làm:** A16 chờ khán giả bình chọn; chưa ai nghe hết bằng tai; chưa đăng tập nào; chưa gộp nhánh vào `main`.
