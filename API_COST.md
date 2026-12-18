# V6 · Chi phí Claude API

Trần được duyệt: **40 USD** cho V6 và series Lâm Dịch Tiên (30 USD ngày 17/12 + 10 USD chủ dự án duyệt ngày 18/12/2026), ngoài 39,03 USD đã dùng trước V6, ghi ở `v6/evidence/api_baseline.json`.
Mọi lệnh đi qua `v6/claude_api.py`. Trước khi gọi, module ước tính chi phí tối đa và giữ chỗ dưới khóa file; sau khi gọi, ghi sổ `v6/evidence/api_cost_ledger.jsonl`.
Khóa đọc từ biến môi trường, không in, không ghi sổ, không commit.
Giá tính (USD / 1 triệu token, vào/ra): Opus 5.5 4/20, Sonnet 5.5 2/10, Haiku 5.5 0,1/0,5.

## Sổ chi tiết

| Việc | Mô hình | Kết thúc | Token vào | Token ra | USD |
|---|---|---|---|---|---|
| Thử kết nối | Haiku 5.5 | end_turn | 34 | 19 | 0,0000 |
| Sinh mã động tác (high) | Opus 5.5 | **max_tokens** | 1.897 | 48.000 | 1,1970 |
| Sinh mã chiến trường (high) | Opus 5.5 | **max_tokens** | 1.462 | 48.000 | 1,0653 |
| Sinh mã quân (high) | Opus 5.5 | **max_tokens** | 2.883 | 64.000 | 1,5210 |
| Sinh mã động tác (medium) | Opus 5.5 | **max_tokens** | 1.897 | 100.000 | 2,2370 |
| Sinh mã chiến trường (medium) | Opus 5.5 | **max_tokens** | 1.462 | 90.000 | 1,9053 |
| Sinh mã quân (medium) | Opus 5.5 | **max_tokens** | 2.883 | 120.000 | 2,6410 |
| Vision QA vòng 1 (mẫu 70 s) | Opus 5.5 | end_turn | 14.817 | 2.830 | 0,1259 |
| Vision QA vòng 2 (mẫu 75 s) | Opus 5.5 | end_turn | 16.749 | 3.051 | 0,1380 |
| Vision QA vòng 3 (mẫu 75 s, giao) | Opus 5.5 | end_turn | — | — | 0,1453 |
| **Tổng V6** | | | | | **10,9759 / 40** (còn 29,02) |

Tổng hiện tại và số dư: xem trang `Chi_phi_API` trong `V6_MASTER_MATRIX.xlsx` (tính thẳng từ sổ).

## Bài học (đã áp dụng)

- 6 lệnh sinh mã dài bằng Opus 5.5 đều hết `max_tokens` (10,57 USD).
  Mô hình luôn suy nghĩ, và phần suy nghĩ ăn gần hết hạn mức token ra.
  Lần đầu (high) không còn chữ nào; lần hai (medium) có 682 dòng động tác, 838 dòng chiến trường, 37 dòng quân.
  Phần dùng được đã giữ lại, viết tay phần còn thiếu (`clips6.js`, `battlefield.js`) và toàn bộ `units.js`.
- Từ đó không dùng API để sinh tệp mã dài nữa. API chỉ dùng cho Vision QA: khoảng 0,13 USD mỗi vòng (8 khung + 1 khung 480p).
- Lần sau nếu cần sinh mã: chia một tệp thành nhiều lệnh nhỏ (≤600 dòng mỗi lệnh), effort low, kiểm `stop_reason` trước khi dùng.
