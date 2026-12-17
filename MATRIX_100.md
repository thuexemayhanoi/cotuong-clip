# Matrix 100 tập • Cờ Tướng – Kỳ Đài Phong Vân

Chủ kênh gửi ngày 17/12/2026. [MATRIX_100.xlsx](MATRIX_100.xlsx) là bản gốc, giữ nguyên từng byte. Có 9 sheet, số liệu vidIQ ngày 16/12/2026. File này là kế hoạch nội dung và SEO. [MASTER_MATRIX.xlsx](MASTER_MATRIX.xlsx) vẫn là sổ kỹ thuật về ván, engine và dựng. Hai file bổ sung cho nhau, không thay thế nhau.

## Đã kiểm • 17/12/2026

- 100 tập, 8 hub: A 16, B 18, C 18, D 12, E 10, F 12, G 8, H 6. Lô P1 12 tập, P2 28, P3 60. Tổng 1.931 phút. Số tập, số tập P1 và số phút từng hub khớp sheet SEO_Hub.
- 468 công thức tính lại bằng LibreOffice, 0 lỗi. Mã tập và tiêu đề không trùng. Cột Xem tiếp không trỏ tới mã nào thiếu.
- Trạng thái hiện tại: 93 Ý tưởng, 6 Chờ nguồn (H01–H06), 1 Chờ bình chọn (A16). Cột URL, Mã ván và QA còn trống ở cả 100 dòng.
- Bat_dau đếm theo đúng chữ: Q = `Chờ nguồn` hoặc `Đã đăng`, T = `Đạt`. Phải ghi đúng các chữ này thì bộ đếm mới chạy.

## Cần chủ kênh quyết

1. **Tên kỳ thủ.** Matrix dùng Hỏa Vân và Bích Hải ở 17 chỗ, kể cả mô tả kênh. Repo đã đổi sang Huyền Cơ và Xích Long từ V3 ([QA-V3](QA-V3.md)). Các ván V5 và tập CP15 đều dùng tên mới. Ở V2, Hỏa Vân gắn với Pikafish, engine chỉ dùng cho nghiên cứu. Đề xuất: dùng Xích Long (Đỏ) và Huyền Cơ (Đen) trong Matrix.
2. **Thời lượng.** 28 tập dự kiến dài hơn 20 phút, trong P1 có C01 và A02 cùng 21 phút. Bộ dựng hiện chặn tập dài ngoài khoảng 900–1.200 giây. Đề xuất: P1 giữ 15–20 phút. Chỉ nâng giới hạn lên 1.500 giây khi số liệu giữ chân cho thấy cần.
3. **Tập đầu tiên.** Không tiêu đề nào trong 100 dòng khớp ván đã dựng. A01 hỏi "ai dám thí Xe trước?", nhưng ván rapid/first không có nước thí Xe. Đề xuất đặt PV01M ([CP15](CHECKPOINT.md), khoảng 17:16) vào vị trí A01, đặt tiêu đề theo ván thật:
   - Cờ tướng hay – Bốn lần chiếu cùng một nước, vì sao ván vẫn hòa? (63 ký tự)
   - Cờ tướng hay – Xích Long đấu Huyền Cơ, chiếu bốn lần vẫn chưa hết cờ (68 ký tự)
   - Chữ ảnh bìa: CHIẾU 4 LẦN VẪN HÒA?

   Sự kiện đã kiểm trong [first.pgn](klib/evidence/first.pgn): Huyền Cơ cầm Đen, đi g5g0 ở các lượt 68, 74, 78 và 88. Ván hòa sau 276 lượt.

## Repo đáp ứng được đến đâu

| Hub | Matrix cần | Repo hiện có |
|---|---|---|
| A • Kỳ đài AI | Ván AI trọn vẹn có bình luận | 3 ván V5 dùng được: rapid/first (đã có kịch bản CP15), rapid/return, masters. Mỗi tập mới cần lời bình riêng và kiểm từng lượt. |
| B • Cờ thế | FEN, bên đi, phản bác | Có Shorts đố thế. Chưa có bộ dựng tập dài cho cờ thế. |
| C • Khai cuộc | Ván từ một thế khai cuộc | Arena chạy được ván AI. Cần xác thực tên khai cuộc. |
| D–G | Thế trung cuộc, đòn phối hợp, tàn cuộc, nhập môn | Chưa có. |
| H • Kỳ phổ | Bản phổ có nguồn và quyền dùng | Chờ nguồn, đúng như Matrix ghi. |

Hiện `story.episode` chỉ dựng được tập dài từ ván rapid/first, vì kiểm cứng các lượt của ván đó. Muốn làm tập A02 trở đi, cần tách phần kiểm này ra để áp dụng cho từng ván đã xác minh. Làm từng tập một, có duyệt, không chạy hàng loạt.

## Bước tiếp

1. Chủ kênh chốt ba điểm ở trên.
2. Trên máy dựng: render PV01M, nghe trọn tập, chạy videoqa. Sau đó ghi vào dòng A01 của Matrix_100: S = `rapid/first • PV01M`. T chỉ ghi `Đạt` sau khi người duyệt đã nghe. Q chỉ ghi `Đã đăng` khi chủ kênh tự đăng.
3. Tách `story.episode` khỏi rapid/first, rồi chọn ván cho A02 (rapid/return hoặc masters) sau khi kiểm ván có đúng đề bài.
4. Đủ 7 ngày sau khi đăng thì điền sheet Do_luong.
