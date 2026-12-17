# Tam Hùng Kỳ Đài · kế hoạch 20 tập

Loạt tập dài 15–30 phút trên kênh Kỳ Đài Phong Vân. Mỗi tập tái hiện một ván **có thật** giữa Dương Quan Lân (杨官璘), Hồ Vinh Hoa (胡荣华) và Vương Gia Lương (王嘉良). MC Hải Đăng dẫn xuyên suốt. Lời bình theo khuôn đã duyệt: 60% kiếm hiệp, 30% phim chưởng, 10% Phong Thần.

## Luật của loạt

- Giữ nguyên diễn biến lịch sử. Mỗi nước, điểm dừng và kết quả phải có ít nhất 2 nguồn độc lập trùng khớp (`python -m klib.history verify THxx`). Ván chưa đủ nguồn thì không dựng.
- Máy Fairy-Stockfish NNUE chỉ chấm sau ván: 1M nút mỗi thế, MultiPV 2. Nhánh biến được đo sâu 3M nút và luôn được nói rõ là biến máy thử, không có trong ván thật.
- Không gán suy nghĩ, cảm xúc, lời nói hay tiểu sử chưa kiểm cho kỳ thủ. Bộ kiểm (`INNER`) chặn các cụm như thầm nghĩ, run tay, nói rằng… và mọi dấu ngoặc kép.
- Bối cảnh (năm, giải, xếp hạng) chỉ dùng mục `context` trong `klib/records/THxx.json`, mỗi mục có địa chỉ nguồn.
- Không chép chú thích, lời bình, điểm máy hay hình của nguồn. Chỉ dùng chuỗi nước và kết quả, là dữ kiện của ván.

## Quy trình một tập

1. `klib/records/THxx.json`: chuỗi nước chuẩn và các nguồn (site, url, note, moves, ends_at, result). Chạy `python -m klib.history verify THxx`.
2. `python -m klib.history analyse THxx` (niêm phong `out/v5/history/THxx/seal.json`), sau đó `audit`.
3. `klib/scripts/ep/THxx.json` (`source: history/THxx`, `history`, `brand`, `seconds`). Chạy `python -m klib.longform deep THxx`, rồi `facts`.
4. Viết lời qua API theo 2 phần. Sau đó `python -m klib.longform check THxx` → `build` → TTS → `studio` → `videoqa` → `master`.

## Kho kỳ phổ đã khảo sát (17/12/2026)

- **wxf.ca qua wukong-xiangqi/xqdb** (mã MIT; quyền dữ liệu ván không thuộc MIT): 84 ván giữa ba người. Sau khi bỏ trùng còn 78 ván khác nhau.
- **xqipu.com**: trang ván chuyển sang `/robotverify`, nên đã dừng tải tự động. Chỉ đọc đoạn trích qua chỉ mục tìm kiếm.
- **dpxq.com**: chặn máy (yêu cầu đăng nhập). Không vượt chặn, chỉ dùng trang tin `news_1426` công khai cho bảng thành tích.
- **xqbase.com**: chỉ phủ khoảng 1990–2008, không có ván Dương Quan Lân.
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

## 20 tập

Trạng thái:
- **VERIFIED**: mỗi nước có ≥2 nguồn, đã phân tích máy.
- **CHỜ NGUỒN 2**: chuỗi nước mới có 1 nguồn (wxf). Thông tin giải có thể đã khớp nguồn khác, nhưng chưa được dựng.

| Tập | Năm · giải | Đỏ – Đen | Kết quả | Lượt | Mã ván (wxf) | Vì sao chọn | Nguồn thứ hai đã thấy | Trạng thái |
|---|---|---|---|---|---|---|---|---|
| TH01 | 1960 · cá nhân toàn quốc, vòng 3 | Dương – Hồ | 0-1 | 152 | 2548 | Hồ Vinh Hoa 15 tuổi thắng nhà vô địch 3 kỳ, năm mở đầu 10 chức liên tiếp | xqipu + bilibili (nước); dpxq, wikipedia (bối cảnh) | **VERIFIED**, pilot |
| TH02 | 1956 · cá nhân toàn quốc | Dương – Vương | ½ | 120 | 3179 | Ván đầu của cặp kình địch; Vương Gia Lương kể ván đầu hòa | hlj.chinanews 2021 (kết quả) | CHỜ NGUỒN 2 |
| TH03 | 1956 · cá nhân toàn quốc | Vương – Dương | 1-0 | 147 | 83 | Ván phục thù: Vương thắng ván thứ hai | hlj.chinanews 2021 (kết quả) | CHỜ NGUỒN 2 |
| TH04 | 1960 · cá nhân toàn quốc | Dương – Vương | 1-0 | 193 | 3227 | Trận dài cùng giải với TH01 | — | CHỜ NGUỒN 2 |
| TH05 | 1960 · 5 tỉnh thị (Hàng Châu) | Vương – Hồ | 0-1 | 66 | 6352 | Hồ thắng Vương trước giải toàn quốc | xiangqiqipu (ngày 19/6/1960) | CHỜ NGUỒN 2 |
| TH06 | 1960 · cá nhân toàn quốc | Hồ – Vương | 0-1 | 66 | 6228 | Ván thua duy nhất của Hồ năm vô địch đầu tiên, Vương phục thù | dpxq news_1426 (bảng điểm) | CHỜ NGUỒN 2 |
| TH07 | 1962 · cá nhân toàn quốc | Hồ – Dương | ½ | 67 | 3185 | Năm hai người đồng vô địch | sport.gov.cn (trận cuối hòa; chưa chắc là ván này) | CHỜ NGUỒN 2 |
| TH08 | 1964 · cá nhân toàn quốc | Hồ – Dương | 1-0 | 97 | 3187 | Hồ giữ ngôi | — | CHỜ NGUỒN 2 |
| TH09 | 1964 · cá nhân toàn quốc | Vương – Hồ | 1-0 | 127 | 7171 | Vương hạ nhà vô địch | bảng thành tích (Hồ thua Vương) | CHỜ NGUỒN 2 |
| TH10 | 1965 · cá nhân toàn quốc | Dương – Hồ | 1-0 | 183 | 3188 | Dương phục thù | mistboard (12/11/1965, 90 hiệp) | CHỜ NGUỒN 2 |
| TH11 | 1965 · cá nhân toàn quốc | Vương – Dương | 1-0 | 91 | 6304 | Năm ba người cùng lên bục (Hồ nhất, Dương nhì, Vương ba) | sachess (91 lượt) | CHỜ NGUỒN 2 |
| TH12 | 1965 · cá nhân toàn quốc | Hồ – Vương | 1-0 | 151 | 6332 | Hồ thắng Vương ở giải ba người cùng lên bục | — | CHỜ NGUỒN 2 |
| TH13 | 1966 · cá nhân toàn quốc | Hồ – Dương | 1-0 | 76 | 3191 | Giải năm 1966, trước khoảng gián đoạn tới 1974 | — | CHỜ NGUỒN 2 |
| TH14 | 1974 · cá nhân toàn quốc | Vương – Hồ | 1-0 | 59 | 7183 | Giải trở lại, Vương thắng nhanh nhà vô địch | — | CHỜ NGUỒN 2 |
| TH15 | 1975 · Đại hội Thể thao toàn quốc lần 3 | Hồ – Dương | 1-0 | 137 | 6397 | Ván chung kết | xqipu (tiêu đề 第三届全运会决赛) | CHỜ NGUỒN 2 |
| TH16 | 1977 · cá nhân toàn quốc | Hồ – Vương | 1-0 | 107 | 7203 | Hồ giữ chuỗi vô địch | — | CHỜ NGUỒN 2 |
| TH17 | 1978 · cá nhân toàn quốc | Dương – Hồ | 1-0 | 99 | 3195 | Dương thắng Hồ, hai người bằng điểm | bảng thành tích 1978 | CHỜ NGUỒN 2 |
| TH18 | 1979 · cá nhân toàn quốc | Dương – Hồ | 0-1 | 172 | 3239 | Năm Hồ giành chức thứ 10 liên tiếp | bảng thành tích 1979 | CHỜ NGUỒN 2 |
| TH19 | 1980 · cá nhân toàn quốc (Lạc Sơn) | Hồ – Dương | 0-1 | 253 | 24137 | Trận marathon, năm chuỗi vô địch của Hồ dừng lại | xqipu (24/8/1980, Lạc Sơn) | CHỜ NGUỒN 2 |
| TH20 | 1981 · Cúp Ngũ Dương | Dương – Hồ | 1-0 | 81 | 832 | Mỗi người thắng một ván khi cầm Đỏ ở cùng giải; ván Hồ–Dương (835) để dự phòng | xqipu (tiêu đề) | CHỜ NGUỒN 2 |

Ghi chú và việc chờ làm:
- "Lượt" là số nửa nước trong bản wxf. Bản cuối có thể khác sau khi đối chiếu, như TH01 (xqipu dư 4 nước).
- Các mục "Vì sao chọn" lấy từ bảng thành tích đã kiểm (1956–1981). Không suy diễn thêm.
- Dự phòng nếu một ván không tìm được nguồn thứ hai: 1957 Vương–Dương ½ (3180), 1959 Vương–Dương ½ (3182), 1960 Vương–Dương ½ (6310), 1974 Dương–Hồ ½ (3192), 1977 Vương–Dương 0-1 (3229), 1981 Hồ–Dương 1-0 (835).
- Nguồn nước thứ hai cần tìm: các kỳ phổ in (ví dụ 《胡荣华象棋生涯》, 《杨官璘棋谱》) hoặc trang có chuỗi nước công khai, không chặn máy. Không vượt chặn robot.

## Quyền sử dụng

Chuỗi nước và kết quả là dữ kiện của ván đấu. Lời bình do kênh tự viết, phân tích do máy chạy cục bộ. Không chép chú thích, bình luận, hình hay điểm máy của nguồn. Mọi nguồn trong loạt đang ở trạng thái REVIEW trong `LICENSE_REGISTER.md`; chủ kênh duyệt trước khi phát hành. Không tự đăng tập nào.
