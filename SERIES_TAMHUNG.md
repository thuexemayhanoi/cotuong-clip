# Tam Hùng Kỳ Đài · kế hoạch 20 tập

Loạt tập dài 15–30 phút trên kênh Kỳ Đài Phong Vân. Mỗi tập tái hiện một ván **có thật** giữa Dương Quan Lân (杨官璘), Hồ Vinh Hoa (胡荣华) và Vương Gia Lương (王嘉良). Người dẫn giữ một giọng xuyên suốt nhưng không nêu tên trong lời bình và trên hình (yêu cầu chủ kênh, có `klib/test_noname.py`). Lời bình theo khuôn đã duyệt: 60% kiếm hiệp, 30% phim chưởng, 10% Phong Thần.

## Luật của loạt

- Giữ nguyên diễn biến lịch sử. Mỗi nước, điểm dừng và kết quả phải có ít nhất 2 nguồn độc lập trùng khớp (`python -m klib.history verify THxx`). Ván chưa đủ nguồn thì không dựng. Ngoại lệ: ván Hồ Vinh Hoa – Vương Gia Lương chỉ cần 1 nguồn, xem mục riêng bên dưới.
- Máy Fairy-Stockfish NNUE chỉ chấm sau ván: 1M nút mỗi thế, MultiPV 2. Nhánh biến được đo sâu 3M nút và luôn được nói rõ là biến máy thử, không có trong ván thật.
- Không gán suy nghĩ, cảm xúc, lời nói hay tiểu sử chưa kiểm cho kỳ thủ. Bộ kiểm (`INNER`) chặn các cụm như thầm nghĩ, run tay, nói rằng… và mọi dấu ngoặc kép.
- Bối cảnh (năm, giải, xếp hạng) chỉ dùng mục `context` trong `klib/records/THxx.json`, mỗi mục có địa chỉ nguồn.
- Không chép chú thích, lời bình, điểm máy hay hình của nguồn. Chỉ dùng chuỗi nước và kết quả, là dữ kiện của ván.

## Quy trình một tập

1. `klib/records/THxx.json`: chuỗi nước chuẩn và các nguồn (site, url, note, moves, ends_at, result). Chạy `python -m klib.history verify THxx`.
2. `python -m klib.history analyse THxx` (niêm phong `out/v5/history/THxx/seal.json`), sau đó `audit`.
3. `klib/scripts/ep/THxx.json` (`source: history/THxx`, `history`, `brand`, `seconds`). Chạy `python -m klib.longform deep THxx`, rồi `facts`.
4. Viết lời qua API theo 2 phần. Lượt 0 là GIỚI THIỆU VÁN, tối đa 30 giây, không quá 100 từ; INTRO KÊNH và GIÔNG do máy tự chèn (`v7/QA-MO-DAU.md`). Sau đó `python -m klib.longform check THxx` → `build` → TTS → `studio` → `videoqa` → `master`.

## Kho kỳ phổ đã khảo sát (17/12/2026)

- **wxf.ca qua wukong-xiangqi/xqdb** (mã MIT; quyền dữ liệu ván không thuộc MIT): 84 ván giữa ba người. Sau khi bỏ trùng còn 78 ván khác nhau.
- **xqipu.com**: trang ván chuyển sang `/robotverify`, nên đã dừng tải tự động. Chỉ đọc đoạn trích qua chỉ mục tìm kiếm.
- **dpxq.com**: chặn máy (yêu cầu đăng nhập). Không vượt chặn, chỉ dùng trang tin `news_1426` công khai cho bảng thành tích.
- **xqbase.com**: chỉ phủ khoảng 1990–2008, không có ván Dương Quan Lân.
- **xiangqiqipu.com**: robots.txt cho phép, crawl-delay 120 giây; tải từng trang cách nhau ≥125 giây, đọc dữ liệu DhtmlXQ (chỉ chuỗi nước). Có các bộ sách 胡荣华妙局精萃 (tới ván 73, 3/1979), 王嘉良棋路 và các bộ khác.
- **xqdao.com**: bản chép sách 胡荣华妙局精萃; cùng sách với bản trên xiangqiqipu nên chỉ tính MỘT nguồn.
- sachess.com và mistboard.com chép lại xqipu, không tính là nguồn độc lập.
- Đối chiếu thứ hai cho thông tin giải: zh.wikipedia, Baidu Baike, sport.gov.cn, gdchess.com, mistboard.com, sachess.com, hlj.chinanews (2021).

### Kỳ phổ trùng đã loại (84 → 78)

| Ván giữ | Bản trùng bị loại | Lý do |
|---|---|---|
| 1960 Dương–Vương | bản ghi "1985 đồng đội" | cùng chuỗi nước, nhãn giải sai |
| 1965 Dương–Hồ | bản thứ hai | trùng chuỗi nước |
| 1979 Dương–Hồ | bản thứ hai | trùng chuỗi nước |
| 1977 Vương–Dương | bản ghi "1985 đồng đội" | cùng chuỗi nước, nhãn giải sai |
| 1980 Hồ–Vương | bản thứ hai | trùng chuỗi nước |
| 1982 Hồ–Dương | bản thứ hai | trùng chuỗi nước |

Không dùng: `6883269d528c` (nước không hợp lệ từ lượt 172) và `feecd59a529f` (1965 Dương–Hồ, 32 lượt, nghi bản cắt).

## 20 tập (cập nhật 17/12/2026)

Cả 20 tập đều **VERIFIED**: mỗi nước, điểm dừng và kết quả khớp ít nhất 2 nguồn khác site (`python -m klib.history verify THxx` OK). Bản sao cùng một cuốn sách chỉ tính một nguồn. Mã tập là mã định danh, không phải thứ tự phát hành.

| Tập | Năm · giải/nơi | Đỏ – Đen | Kết quả | Lượt | Mã ván (wxf) | Vì sao chọn (chỉ dùng bối cảnh đã kiểm) | Nguồn chuỗi nước | Trạng thái |
|---|---|---|---|---|---|---|---|---|
| TH01 | 1960 · Giải cá nhân toàn quốc Trung Quốc năm 1960, Bắc Kinh | Dương Quan Lân – Hồ Vinh Hoa | 0-1 | 152 | 2548 | Hồ Vinh Hoa 15 tuổi thắng nhà vô địch, năm mở đầu chuỗi 10 chức liên tiếp | xqipu.com, wxf.ca, bilibili.com | **VERIFIED** |
| TH02 | 1962 · Ván giao hữu năm 1962 | Vương Gia Lương – Hồ Vinh Hoa | 0-1 | 56 | 24401 | Vương Gia Lương cầm Đỏ gặp Hồ Vinh Hoa trong một ván giao hữu năm 1962. Ván này không thuộc giải cá nhân toàn quốc; bối cảnh năm 1962 chỉ để biết năm đó diễn ra những gì. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH03 | 1956 · Giải cá nhân toàn quốc Trung Quốc năm 1956, Bắc Kinh | Vương Gia Lương – Dương Quan Lân | 1-0 | 147 | 83 | Cùng giải 1956, Vương Gia Lương cầm Đỏ thắng nhà vô địch. | wxf.ca, xqipu.com | **VERIFIED** |
| TH04 | 1962 · Ván đấu năm 1962, kho kỳ phổ không ghi tên giải | Dương Quan Lân – Hồ Vinh Hoa | ½ | 118 | 24400 | Dương Quan Lân cầm Đỏ hòa Hồ Vinh Hoa năm 1962, năm hai người đồng vô địch toàn quốc. Không rõ ván thuộc giải nào nên không gán vào giải cá nhân toàn quốc. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH05 | 1964 · Giải mời sáu danh thủ hàng đầu toàn quốc, Quảng Châu cuối năm 1964 (theo sách) | Dương Quan Lân – Hồ Vinh Hoa | 1-0 | 103 | 27742 | Dương Quan Lân thắng Hồ Vinh Hoa cuối năm 1964, vài tháng sau khi Hồ vô địch toàn quốc ở Hàng Châu. Tên giải, ngày và nơi đấu chỉ có trong sách. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH06 | 1960 · Giải cá nhân toàn quốc Trung Quốc năm 1960, Bắc Kinh | Hồ Vinh Hoa – Vương Gia Lương | 0-1 | 66 | 6228 | Ván thua duy nhất của Hồ Vinh Hoa ở vòng chung kết 1960. | wxf.ca, xqipu.com, xiangqiqipu.com | **VERIFIED** |
| TH07 | 1962 · Giải cá nhân toàn quốc Trung Quốc năm 1962, Hợp Phì | Hồ Vinh Hoa – Dương Quan Lân | ½ | 67 | 3185 | Năm hai người đồng vô địch. | wxf.ca, xqdao.com | **VERIFIED** |
| TH08 | 1964 · Giải cá nhân toàn quốc Trung Quốc năm 1964, Hàng Châu | Hồ Vinh Hoa – Dương Quan Lân | 1-0 | 97 | 3187 | Ván được bình chọn hay nhất giải 1964. | wxf.ca, xqipu.com | **VERIFIED** |
| TH09 | 1964 · Giải cá nhân toàn quốc Trung Quốc năm 1964, Hàng Châu | Vương Gia Lương – Hồ Vinh Hoa | 1-0 | 127 | 7171 | Vương Gia Lương thắng nhà vô địch giữa giải 1964. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH10 | 1973 · Ván tại Quảng Châu đầu năm 1973 (theo sách) | Dương Quan Lân – Hồ Vinh Hoa | 0-1 | 90 | 27746 | Ván đấu đầu năm 1973, khi giải toàn quốc còn gián đoạn; năm và nơi đấu chỉ có trong sách tuyển ván của Hồ Vinh Hoa. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH11 | 1965 · Giải cá nhân toàn quốc Trung Quốc năm 1965, Ngân Xuyên | Vương Gia Lương – Dương Quan Lân | 1-0 | 91 | 6304 | Năm ba người cùng đứng đầu bảng. | wxf.ca, xqipu.com | **VERIFIED** |
| TH12 | 1974 · Giải cá nhân toàn quốc Trung Quốc năm 1974, Thành Đô | Dương Quan Lân – Hồ Vinh Hoa | ½ | 135 | 3192 | Dương Quan Lân hòa Hồ Vinh Hoa ở giải toàn quốc 1974, giải đầu tiên sau tám năm gián đoạn; năm đó Hồ vô địch, Dương về nhì. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH13 | 1975 · Ván tại Thượng Hải tháng 3 năm 1975 (theo sách) | Hồ Vinh Hoa – Dương Quan Lân | ½ | 90 | 27564 | Hồ Vinh Hoa cầm Đỏ hòa Dương Quan Lân ở Thượng Hải đầu năm 1975, trước Đại hội Thể thao toàn quốc cùng năm; năm và nơi đấu chỉ có trong sách. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH14 | 1974 · Giải cá nhân toàn quốc Trung Quốc năm 1974, Thành Đô | Vương Gia Lương – Hồ Vinh Hoa | 1-0 | 59 | 7183 | Giải trở lại năm 1974, Vương Gia Lương thắng nhà vô địch. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH15 | 1975 · Đại hội Thể thao toàn quốc lần thứ 3, năm 1975, Bắc Kinh | Hồ Vinh Hoa – Dương Quan Lân | 1-0 | 137 | 6397 | Ván ở Đại hội Thể thao toàn quốc 1975, năm Hồ Vinh Hoa vô địch cá nhân. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH16 | 1977 · Giải cá nhân toàn quốc Trung Quốc năm 1977, Thái Nguyên | Hồ Vinh Hoa – Vương Gia Lương | 1-0 | 107 | 7203 | Hồ Vinh Hoa giữ ngôi năm 1977. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH17 | 1977 · Ván tại Manila đầu năm 1977 (theo sách) | Hồ Vinh Hoa – Dương Quan Lân | 0-1 | 98 | 27610 | Hai người cùng là thành viên đội Trung Quốc mà vẫn đấu với nhau ở Manila; Dương Quan Lân cầm Đen thắng. Ngày và nơi đấu chỉ có trong sách. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH18 | 1979 · Giải cá nhân toàn quốc Trung Quốc năm 1979, Bắc Kinh | Dương Quan Lân – Hồ Vinh Hoa | 0-1 | 172 | 3239 | Năm chức vô địch thứ 10 liên tiếp. | wxf.ca, xqipu.com | **VERIFIED** |
| TH19 | 1981 · Cúp Ngũ Dương lần thứ nhất, năm 1981, Quảng Châu | Hồ Vinh Hoa – Dương Quan Lân | 1-0 | 77 | 835 | Cúp Ngũ Dương chỉ mời các nhà vô địch toàn quốc, mở màn vài tháng sau thất bại của Hồ Vinh Hoa ở Lạc Sơn năm 1980; Hồ thắng Dương Quan Lân. | wxf.ca, xiangqiqipu.com | **VERIFIED** |
| TH20 | 1984 · Cúp Ngũ Dương lần thứ tư, năm 1984, Quảng Châu | Hồ Vinh Hoa – Dương Quan Lân | ½ | 67 | 865 | Hai người hòa ở Cúp Ngũ Dương lần thứ tư; từ lần thứ năm danh sách dự giải không còn Dương Quan Lân. | wxf.ca, xqipu.com | **VERIFIED** |

### Thay đổi so với kế hoạch đầu

Chín ván trong kế hoạch đầu không tìm được nguồn thứ hai có đủ chuỗi nước, hoặc nguồn thứ hai dừng ở lượt khác. Chúng đã được thay, không nới luật kiểm:
3179 (1956 Dương–Vương), 3227 (1960 Dương–Vương), 6352 (1960 Vương–Hồ), 3188 (1965 Dương–Hồ), 6332 (1965 Hồ–Vương, sách 179 lượt so với wxf 151), 3191 (1966 Hồ–Dương), 3195 (1978 Dương–Hồ), 24137 (1980 Hồ–Dương, Lạc Sơn), 832 (1981 Dương–Hồ). TH18 (3239) giữ nguyên vì đã có bản xqipu 172/172 lượt.

### Ngoại lệ Hồ Vinh Hoa – Vương Gia Lương: một nguồn là đủ (chủ kênh duyệt 22/12/2026)

- Chỉ áp cho ván giữa đúng hai người này, bất kể ai cầm Đỏ (`klib.history.ONE_SOURCE`). Mọi cặp khác vẫn cần 2 nguồn.
- Nguồn duy nhất đó phải có đủ mọi nước, điểm dừng và kết quả. Nước đi vẫn phải hợp lệ từng lượt.
- Ván chỉ có một nguồn thì lời đọc phải nói rõ "theo một nguồn"; `longform check` chặn câu khoe đã đối chiếu nhiều nguồn. Mô tả YouTube tự ghi đúng như vậy.
- **Không làm lại ván cũ:** `klib.history` so nước đi với mọi hồ sơ trong `klib/records/`, trùng từ 60% trở lên tính từ nước đầu là dừng và báo mã tập đã làm. Áp cho mọi loạt.

Hai người đã có 5 tập: TH02, TH06, TH09, TH14, TH16. Kho wxf.ca (qua wukong-xiangqi) còn 18 ván đủ nước đi, đều qua được luật mới. Tên giải và năm lấy theo kho, cần kiểm lại khi viết bối cảnh; kho này từng ghi sai nhãn giải.

| Mã wxf | Giải | Đỏ – Đen | Kết quả | Lượt | Ghi chú |
|---|---|---|---|---|---|
| 6352 | Giải 5 tỉnh thành 1960 | Vương Gia Lương – Hồ Vinh Hoa | 0-1 | 66 |  |
| 27617 | Kho không ghi giải, 1963 | Hồ Vinh Hoa – Vương Gia Lương | 0-1 | 68 |  |
| 6236 | Giải đồng đội 1963 | Vương Gia Lương – Hồ Vinh Hoa | 1-0 | 69 |  |
| 6244 | Giải 5 tỉnh thành 1964 | Hồ Vinh Hoa – Vương Gia Lương | 0-1 | 128 |  |
| 6332 | Giải cá nhân toàn quốc 1965 | Hồ Vinh Hoa – Vương Gia Lương | 1-0 | 151 | Sách 胡荣华妙局精萃 ghi 179 lượt, kho ghi 151: phải chọn một bản và nói rõ |
| 26602 | Giải đồng đội 1977 | Vương Gia Lương – Hồ Vinh Hoa | 1-0 | 73 |  |
| 11821 | Giải đồng đội 1978 | Vương Gia Lương – Hồ Vinh Hoa | ½ | 101 |  |
| 6412 | Đại hội Thể thao toàn quốc 1979 | Hồ Vinh Hoa – Vương Gia Lương | 1-0 | 103 |  |
| 3245 | Giải đồng đội 1980 | Vương Gia Lương – Hồ Vinh Hoa | 0-1 | 50 |  |
| 6415 | Giải cá nhân toàn quốc 1980 | Hồ Vinh Hoa – Vương Gia Lương | ½ | 70 | Bản 1993 cùng ván, thiếu 2 lượt cuối |
| 1797 | Giải đồng đội 1981 | Vương Gia Lương – Hồ Vinh Hoa | 0-1 | 102 |  |
| 1798 | Cúp Thượng Hải 1982 | Vương Gia Lương – Hồ Vinh Hoa | 0-1 | 82 |  |
| 1799 | Giải đồng đội 1982 | Vương Gia Lương – Hồ Vinh Hoa | 0-1 | 60 |  |
| 1800 | "3 Chu Cup" 1982 (tên theo kho) | Vương Gia Lương – Hồ Vinh Hoa | ½ | 141 |  |
| 29047 | Giải cá nhân toàn quốc 1982 | Vương Gia Lương – Hồ Vinh Hoa | 0-1 | 70 |  |
| 3269 | Giải đồng đội 1985 | Vương Gia Lương – Hồ Vinh Hoa | ½ | 139 |  |
| 8699 | Giải đồng đội 1986 | Vương Gia Lương – Hồ Vinh Hoa | ½ | 93 |  |
| 29038 | Đối kháng Nam Bắc 1987 | Vương Gia Lương – Hồ Vinh Hoa | ½ | 67 |  |

### Trạng thái loạt TH21–TH38 (cập nhật 23/12/2026)

Mã bản quyền của loạt cấp từ sổ mới, bắt đầu XQ-00001000 (sổ cũ không còn trong phiên dựng 22/12/2026). Phiên sau phải dùng tiếp sổ này, hoặc cấp từ số lớn hơn mã cao nhất trong bảng; không quay về số nhỏ hơn.

Đọc bảng này khi chủ kênh nói "Tiếp tục". Ngày 23/12/2026 chủ kênh duyệt hình mới (LDT-CP20) và cho dựng cả 18 tập, TH21 dựng lại với ID mới. Giọng và 3D nằm trên máy tạm, phiên mới phải làm lại từ bước voice.

Bìa TH21–TH38 (chủ kênh chọn 24/12/2026): một khung giao chiến trong intro kênh, giây 7,9, ghi đủ tiêu đề. Mẫu ở `klib/ldseo.py` (`thumbnail_hv`); tiêu đề không có dấu hai chấm thì đặt `cover_head` trong `seo_hv.json`.

| Tập | Ván wxf | Lượt | Kịch bản | Soát | Giọng | Dựng | Giao |
|---|---|---|---|---|---|---|---|
| TH21 | 6415 | 70 | xong | sạch | xong | xong hình mới, QA 93,9, XQ-00001003 | 23/12, gói SEO trên Drive |
| TH22 | 6352 | 66 | xong | sạch | xong | xong, QA 94,2, XQ-00001001 | 23/12, gói SEO trên Drive |
| TH23 | 6332 | 151 | xong | sạch | xong | xong, QA 89,3 (lượt 13 và 101 hình ghi số cột, lời nói trước/sau), XQ-00001004 | 23/12, gói SEO trên Drive |
| TH24 | 27617 | 68 | xong | sạch | xong | xong, QA 94,0, XQ-00001005 | 23/12, gói SEO trên Drive |
| TH25 | 6236 | 69 | xong | sạch | xong | xong, QA 94,3, XQ-00001006 | 23/12, gói SEO trên Drive |
| TH26 | 6244 | 128 | xong | sạch | xong | xong, QA 93,4, XQ-00001007 | 23/12, gói SEO trên Drive |
| TH27 | 26602 | 73 | xong | sạch | xong | xong, QA 94,1, XQ-00001008 | 23/12, gói SEO trên Drive |
| TH28 | 6412 | 103 | xong | sạch | xong | xong, QA 94,4, XQ-00001009 | 23/12, gói SEO trên Drive |
| TH29 | 3245 | 50 | xong | sạch | xong | xong, QA 93,8, XQ-00001010 | 23/12, gói SEO trên Drive |
| TH30 | 1797 | 102 | xong | sạch | xong | xong, QA 93,7, XQ-00001011 | 23/12, gói SEO trên Drive |
| TH31 | 1798 | 82 | xong | sạch | xong | xong, QA 94,3, XQ-00001012 | 23/12, gói SEO trên Drive |
| TH32 | 1799 | 60 | xong | sạch | xong | xong, QA 93,5, XQ-00001013 | 23/12, gói SEO trên Drive |
| TH33 | 29047 | 70 | xong | sạch | xong | xong, QA 94,3, XQ-00001014 | 23/12, gói SEO trên Drive |
| TH34 | 11821 | 101 | xong | sạch | xong | xong, QA 94,1, XQ-00001015 | 23/12, gói SEO trên Drive |
| TH35 | 1800 | 141 | xong | sạch | xong | xong, QA 93,7, XQ-00001016 | 23/12, gói SEO trên Drive |
| TH36 | 3269 | 139 | xong | sạch | xong | xong, QA 94,0, XQ-00001017 | 23/12, gói SEO trên Drive |
| TH37 | 8699 | 93 | xong | sạch | xong | xong, QA 94,1, XQ-00001018 | 23/12, gói SEO trên Drive |
| TH38 | 29038 | 67 | xong | sạch | xong | xong, QA 93,5, XQ-00001019 | 24/12, gói SEO trên Drive |

### Thông tin chỉ có một nguồn (phải nói rõ trong lời)

- TH05, TH10, TH13, TH17: tên giải, ngày và nơi đấu chỉ có trong sách 胡荣华妙局精萃 (bản trên xiangqiqipu). Tên sự kiện ghi "(theo sách)".
- TH10, TH13, TH17: kho wxf ghi "NA NA", nên năm cũng chỉ lấy từ sách.
- TH02, TH04: tên sự kiện chỉ theo wxf.ca. Danh mục video bilibili có tiêu đề cùng cặp đấu, cùng năm và kết quả, nhưng không ghi nước đi nên chưa đối chiếu được chuỗi nước.
- TH06: thứ tự nước ở lượt 6–9 và 22–25 có hai cách ghi (cùng thế cờ sau mỗi khối). Lời bình không khẳng định thứ tự ở hai khối này.

### Thứ tự phát hành đề xuất (theo thời gian, CHỜ DUYỆT)

1. TH03 (1956) → 2. TH01 (1960) → 3. TH06 (1960) → 4. TH07 (1962, Hợp Phì) → 5. TH02 (1962) → 6. TH04 (1962) → 7. TH08 (1964) → 8. TH09 (1964) → 9. TH05 (cuối 1964) → 10. TH11 (1965) → 11. TH10 (đầu 1973) → 12. TH12 (1974) → 13. TH14 (1974) → 14. TH13 (3/1975) → 15. TH15 (1975) → 16. TH17 (đầu 1977, Manila) → 17. TH16 (1977) → 18. TH18 (1979) → 19. TH19 (1981) → 20. TH20 (1984).

Trong cùng năm, thứ tự giữa TH02, TH04 và TH07 chưa xác định được vì TH02 và TH04 không có ngày. Lời bình chỉ nói "tập sau", không nêu tên tập, nên đổi thứ tự không phải sửa lời.

## Quyền sử dụng

Chuỗi nước và kết quả là dữ kiện của ván đấu. Lời bình do kênh tự viết, phân tích do máy chạy cục bộ. Không chép chú thích, bình luận, hình hay điểm máy của nguồn. Mọi nguồn trong loạt đang ở trạng thái REVIEW trong `LICENSE_REGISTER.md`; chủ kênh duyệt trước khi phát hành. Không tự đăng tập nào.
