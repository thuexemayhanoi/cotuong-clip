# Chung Trân (钟珍, 1889–1946) · matrix 5 ván thâm sâu nhất có trong kỳ phổ

Cập nhật 27/12/2026. Đây là tư liệu nghiên cứu, **chưa phải loạt video được duyệt**. Bảng tính: [CHUNG_TRAN_MATRIX.xlsx](CHUNG_TRAN_MATRIX.xlsx). Hồ sơ nước đi: [data/chungtran.json](data/chungtran.json).

Chung Trân là kỳ thủ giang hồ Quảng Đông, biệt danh Kỳ Tiên (棋仙) và Thất Tinh Vương (七星王), thuộc Việt Đông Tam Phụng, thầy của Trần Tùng Thuận (陈松顺). Có nguồn ghi ông mất năm 1944.

## Matrix

| Hạng | Mã | Đỏ – Đen | Năm, nơi | Chung Trân | Kết quả | Nước then chốt | Nguồn nước đi | Nên dựng |
|---|---|---|---|---|---|---|---|---|
| 1 | CT01 | Đường Xương – Chung Trân | Khoảng 1908, Quảng Châu | Đen (đi sau) | Đen thắng, 40 lượt (20 hiệp) | 10...M7/5 | **CHỜ DUYỆT NGUỒN** | 3 |
| 2 | CT02 | Chung Trân – Chu Đức Dụ | 1938, trà lâu Cao Thăng, Hồng Kông | Đỏ (đi trước) | Đỏ thắng, 127 lượt (64 hiệp) | 55.B5-4 và 56.B4.1 | **THIẾU NGUỒN 2** | 4 |
| 3 | CT03 | Chung Trân – Lý Quý | Thập niên 1920–1930, Quảng Châu | Đỏ (đi trước) | Đỏ thắng, 45 lượt (23 hiệp) | 9.M6.8 | **THIẾU NGUỒN 2** | 5 |
| 4 | CT04 | Chung Trân – Đổng Văn Uyên | 27/9/1939, Hồng Kông | Đỏ (đi trước) | Đỏ thắng, 47 lượt (24 hiệp) | 17.X4-2 rồi 18.X3-1 | **ĐỦ 2 NGUỒN** | 1 |
| 5 | CT05 | Chu Đức Dụ – Chung Trân | 11/3/1938, Hồng Kông | Đen (đi sau) | Hòa, 114 lượt (57 hiệp) | 24...P4.3 rồi 26–30...B5.1 năm lần liền | **ĐỦ 2 NGUỒN** | 2 |

**Hạng** là đánh giá tổng hợp: độ sâu của đòn, sức đối thủ, mức được sách nhắc tới, ý nghĩa lịch sử. Không phải bảng xếp hạng chính thức. **Nên dựng** xếp theo mức sẵn sàng về nguồn, theo luật 2 nguồn trong `AGENTS.md`.

## Vì sao chọn

Điểm máy tính theo quân Tốt, dương là Đỏ hơn. Máy: Fairy-Stockfish 14, hàm lượng giá cổ điển (không NNUE), 1,5 triệu nút mỗi thế. Đây là bản chấm sơ bộ; khi dựng phải chấm lại bằng `klib.history analyse`.

### CT01 · Đường Xương – Chung Trân (唐昌 – 钟珍)

- **Khai cuộc:** Pháo đầu Xe tuần hà đối Bình phong mã, thế Bỏ Mã hãm Xe (弃马陷车).
- **Đòn:** Chung Trân để ngỏ con Mã. Đỏ ăn (10.X7.2) thì Mã kia lùi về giữa cung, Xe Đỏ hết đường ra. Tiếp theo 11...P7.8 chiếu rồi 13...P2-1 mở đường cho Xe.
- **Máy chấm:** Trước khi ăn Mã thế cân bằng (0). Ăn xong Đỏ kém 3,8. Cả ba nước 10...M7/5, 11...P7.8, 13...P2-1 đều trùng lựa chọn số 1 của máy.
- **Độ tin cậy của biên bản:** Trung bình.
- **Thế trước nước then chốt (FEN):** `1rbaka2r/6c2/1cR1b1n2/p3p3p/9/9/P1P1P3P/2N1C1C2/9/2BAKABNR b - - 0 10`

### CT02 · Chung Trân – Chu Đức Dụ (钟珍 – 周德裕)

- **Khai cuộc:** Ngũ thất pháo đối Bình phong mã tiến Tốt 3.
- **Đòn:** Tàn cuộc Xe Tốt. Chung Trân đưa Tốt vòng sang lộ 4 rồi ép xuống sát cung. Chu Đức Dụ đáp 55...B5.1 là vỡ thế.
- **Máy chấm:** Suốt hiệp 27–45 gần như hòa. Bước ngoặt là 55...B5.1 (từ +0,7 lên +3,6). Chung Trân bỏ lỡ chiếu bí ở hiệp 59–60, Chu Đức Dụ lại sai ở 61...Tg5-4 (chiếu bí trong 9). Hay và khó, nhưng không hoàn hảo.
- **Độ tin cậy của biên bản:** Trung bình–Cao.
- **Thế trước nước then chốt (FEN):** `9/4k4/3rb1R2/5P3/9/9/5p3/4p4/4A4/4KA3 w - - 34 56`

### CT03 · Chung Trân – Lý Quý (钟珍 – 李贵)

- **Khai cuộc:** Pháo đầu tiến Tốt 3 đối Bán đồ liệt pháo.
- **Đòn:** Bỏ Mã lấy thế công. Giai thoại kể ông giả vờ đi nhầm 6.M3.4 để Lý Quý chịu tăng tiền cược.
- **Máy chấm:** Cú bỏ Mã chỉ giữ thế cân bằng (−0,1), chưa thắng. Ván ngã ngũ vì Lý Quý đi 14...M3/1 (từ +1,4 lên +5,0). Bẫy tâm lý nhiều hơn là đòn ép thắng.
- **Độ tin cậy của biên bản:** Trung bình.
- **Thế trước nước then chốt (FEN):** `r1bakabn1/9/2n1c4/p1p1p1p1p/3N5/6P2/P1P1P3P/1Cc1C4/9/R1BAKAB2 w - - 0 9`

### CT04 · Chung Trân – Đổng Văn Uyên (钟珍 – 董文渊)

- **Khai cuộc:** Pháo đầu Mã đội đối Bình phong mã (kho ghi: Trung pháo thất lộ mã).
- **Đòn:** Hai Xe trói cứng Xe, Pháo, Mã cánh trái của Đen vào hai lộ 8 và 9. Tốt biên tiến lên, 22.M4.3 đánh vào chỗ trói, 23.X1.1 ăn Mã. Bài trên dpxq gọi lối này là "dây trói tiên" (捆仙索).
- **Máy chấm:** Gần cân bằng tới hiệp 17. Sau 17...M7/8 Đỏ hơn 1,2, sau 21...T5/3 hơn 4,3. Đỏ không mắc sai lầm lớn nào.
- **Độ tin cậy của biên bản:** Cao.
- **Thế trước nước then chốt (FEN):** `r3kab2/4a4/4b1nr1/p5R1p/2p3pc1/5R3/P1P1N1P1P/4B1N2/9/3AKAB2 w - - 3 17`

### CT05 · Chu Đức Dụ – Chung Trân (周德裕 – 钟珍)

- **Khai cuộc:** Tiên nhân chỉ lộ đối Kim câu pháo.
- **Đòn:** Pháo Đen cắm sâu, rồi Tốt giữa đi một mạch năm bước vào tận cung, buộc Tướng Đỏ phải tự ăn ở hiệp 31.
- **Máy chấm:** Đen hơn khoảng 1–2 điểm từ hiệp 17 tới 34. Nước 35...S4.5 làm mất gần hết lợi thế (từ −1,5 về −0,3), ván trôi về hòa. Cầm Đen mà ông vẫn ép được danh thủ hàng đầu suốt nửa ván.
- **Độ tin cậy của biên bản:** Cao.
- **Thế trước nước then chốt (FEN):** `3ak1b2/4a4/3cb4/R3p3p/2r2n3/2C5P/P3r4/4B3N/4A4/R3KAB2 b - - 0 24`

## Nguồn và mức khớp

| Mã | Nguồn | Lượt khớp | Ghi chú |
|---|---|---|---|
| CT01 | [sohu.com](https://www.sohu.com/a/242211419_495634) | 40/40 | Bài 民国棋王争雄录 tập 21, đủ 40 lượt, ghi Đỏ nhận thua. |
| CT01 | [xqipu.com](https://www.xqipu.com/qipu/68b8cba8-13e5-41a2-a034-7b6fba8a58d5) | 40/40 | 唐昌 先负 钟珍（十九岁成名作）, đọc đủ 40 lượt qua chỉ mục tìm kiếm. |
| CT02 | [sohu.com](https://www.sohu.com/a/230019970_495634) | 127/127 | Bài 民国棋王争雄录 tập 5, đủ 127 lượt, ghi Chung Trân cầm Đỏ thắng. |
| CT02 | [xqipu.com](https://www.xqipu.com/qipu/4f04c80a-1efa-4fbd-b462-4f6a3c227259) | 97/127 | 周德裕先负钟珍, 127 lượt. Đọc được qua chỉ mục: lượt 1–90 và 121–127, đều khớp. Lượt 39 trang ghi 炮九平三, thiếu chữ 前/后. Nhãn trang đặt Chu Đức Dụ bên Đỏ, mâu thuẫn với chính nước đi nên không tính là xác nhận kết quả. |
| CT03 | [sohu.com](https://www.sohu.com/a/230273507_495634) | 45/45 | Bài 民国棋王争雄录, đủ 45 lượt. |
| CT03 | [xqipu.com](https://www.xqipu.com/qipu/e697dc28-8757-4c45-beb0-bdd33edeb478) | 20/45 | Bài nghiên cứu cạm bẫy khai cuộc của Chung Trân: trùng 20 lượt đầu rồi rẽ sang biến khác, không phải biên bản ván. |
| CT04 | [wxf.ca](https://github.com/maksimKorzh/wukong-xiangqi/tree/main/xqdb) | 47/47 | Kho ván cao thủ lấy từ wxf.ca, bản sao trong wukong-xiangqi (MIT), tệp games_html/24397.html: ZHONG Zhen (W) DONG WenYuan, 1939, 47 lượt. |
| CT04 | [xqdao.com](https://m.xqdao.com/qipu/show/54424/) | 47/47 | Trang số 54424: 广东 钟珍 胜 浙江 董文渊, mục 近代名家对局, 47 lượt. |
| CT05 | [wxf.ca](https://github.com/maksimKorzh/wukong-xiangqi/tree/main/xqdb) | 114/114 | Kho ván cao thủ lấy từ wxf.ca, bản sao trong wukong-xiangqi (MIT), tệp games_html/26437.html: ZHOU DeYu (D) ZHONG Zhen, 1938, 114 lượt. |
| CT05 | [xqdao.com](https://m.xqdao.com/qipu/show/54425/) | 114/114 | Trang số 54425: 扬州 周德裕 和 广东 钟珍, mục 近代名家对局, 114 lượt. |

- **CT01:** Hai trang trùng 40/40 lượt nhưng có thể cùng chép từ sách 广州棋坛六十年史 (ván #014). Luật của kho tính bản chép cùng một cuốn sách là MỘT nguồn, nên cần chủ kênh quyết.
- **CT01:** Truyện kể nói đòn quyết định ở hiệp 13; biên bản và máy chấm đều cho thấy là hiệp 10.
- **CT02:** Ai cầm Đỏ: mọi nguồn đều nói Chung Trân thắng, mà ở thế cuối bên Đỏ chiếu bí trong 5 nước. Vậy Chung Trân cầm Đỏ, nhãn của xqipu sai bên.
- **CT02:** Còn thiếu lượt 91–120 ở nguồn thứ hai.
- **CT02:** dpxq ghi thêm một ván khác cũng do Chung Trân thắng ngày 14/3/1938, dài 117 lượt. Độ dài khác nên tạm coi là hai ván, chưa có nước đi để so.
- **CT03:** Năm không thống nhất: sách ghi thập niên 1920–1930, sohu đoán cuối thập niên 1920, một bài trên xiangqi.com ghi 1912.
- **CT03:** dpxq liệt kê ván này 45 lượt, khớp độ dài, nhưng trang chặn đọc nước đi.
- **CT04:** Ngày 27/9/1939 theo mục lục dpxq; wxf.ca chỉ ghi 1939.
- **CT04:** Hai kho trùng từng lượt nên chưa loại trừ cùng một gốc xa; mô tả video cần ghi rõ như loạt Lâm Dịch Tiên.
- **CT05:** Ngày 11/3/1938 theo dpxq; wxf.ca chỉ ghi 1938.
- **CT05:** Có bản chép đối xứng trái–phải trên xqipu (兵三进一 炮2平7…). Kho này dùng bản 兵七进一 炮8平3 vì hai nguồn cùng ghi như vậy.

## Biên bản

X Xe, M Mã, P Pháo, T Tượng, S Sĩ, Tg Tướng, B Tốt. Dấu chấm là tiến, gạch ngang là bình, gạch chéo là thoái. Chữ t, s sau tên quân là quân trước, quân sau. Mọi nước đã kiểm hợp lệ bằng `engine.py`.

**CT01 · Đường Xương – Chung Trân · Đen thắng, 40 lượt (20 hiệp)**

```text
1. P8-5 M2.3   2. M8.7 X1-2   3. X9-8 B7.1   4. X8.4 M8.7   5. B3.1 B7.1
6. X8-3 P8/1   7. P2-3 P8-7   8. X3-7 B3.1   9. X7.1 T7.5   10. X7.2 M7/5
11. P5.4 P7.8   12. Tg5.1 P7-9   13. X7-6 P2-1   14. Tg5-6 X2.8   15. Tg6.1 P1/2
16. B7.1 X9-7   17. S6.5 P9/1   18. S5/6 P9-8   19. P3-4 X7.8   20. S6.5 X7/5
```

**CT02 · Chung Trân – Chu Đức Dụ · Đỏ thắng, 127 lượt (64 hiệp)**

```text
1. P2-5 M8.7   2. M2.3 M2.3   3. X1-2 X9-8   4. M8.9 B3.1   5. B3.1 X1.1
6. P8-7 M3.2   7. M3.4 T3.5   8. M4.5 P8-9   9. X2.9 M7/8   10. X9.1 S4.5
11. X9-6 P9.4   12. X6.5 P2-4   13. X6-8 M2.3   14. M9.7 P9-3   15. P7-9 M8.9
16. P9.4 B9.1   17. M5/4 B3.1   18. M4.6 T5/3   19. P5-9 X1-3   20. Pt-3 M9.7
21. X8-3 X3.3   22. P9-3 T3.5   23. M6.4 B3-4   24. X3.3 P3-2   25. X3/4 X3.5
26. X3-8 P2.3   27. M4.6 S5.4   28. T3.5 X3/2   29. X8/5 X3-5   30. S6.5 X5-7
31. X8.9 Tg5.1   32. X8-4 X7/2   33. X4/4 B9.1   34. X4-6 B9.1   35. X6.2 B9-8
36. B9.1 B8-7   37. B9.1 B7-6   38. X6/1 B6-5   39. B9.1 B4.1   40. B9-8 X7-3
41. X6-5 B5-6   42. B8-7 B4-5   43. B7-6 X3-4   44. B6-7 X4-3   45. B7-6 X3-4
46. X5-2 T5/7   47. X2-3 T7.5   48. B6-5 X4-5   49. X3.2 Tg5/1   50. B5-6 X5-4
51. B6-5 X4/3   52. X3/1 Tg5.1   53. X3.1 Tg5/1   54. X3/1 Tg5.1   55. B5-4 B5.1
56. B4.1 X4-1   57. S5/6 B6.1   58. X3.1 Tg5/1   59. X3/2 Tg5.1   60. X3-5 X1-4
61. S4.5 Tg5-4   62. B4-5 X4.6   63. Tg5-4 X4/4   64. X5-4
```

**CT03 · Chung Trân – Lý Quý · Đỏ thắng, 45 lượt (23 hiệp)**

```text
1. P2-5 M8.7   2. M2.3 X9-8   3. X1-2 P8.4   4. B3.1 P2-5   5. M8.7 M2.3
6. M3.4 P8.1   7. M4.6 P8-3   8. X2.9 M7/8   9. M6.8 P5.4   10. P5-6 Tg5.1
11. X9.1 T7.5   12. X9-4 M8.6   13. X4.2 P5/2   14. Tg5.1 M3/1   15. M8.7 X1-2
16. Tg5-4 Tg5-4   17. X4.5 S4.5   18. X4/4 S5.6   19. M7/6 P5-4   20. X4.3 P3.1
21. X4.1 Tg4/1   22. X4.1 Tg4.1   23. P8.6
```

**CT04 · Chung Trân – Đổng Văn Uyên · Đỏ thắng, 47 lượt (24 hiệp)**

```text
1. P2-5 M8.7   2. M2.3 M2.3   3. M8.7 B3.1   4. B5.1 T3.5   5. M7.5 B7.1
6. B5.1 P8.2   7. B5.1 M3.5   8. P5.4 M7.5   9. X1-2 X9-8   10. X2.4 M5/7
11. P8-5 P2.1   12. X9-8 P2-8   13. X2-4 Ps-5   14. X8.6 P5.4   15. T7.5 S4.5
16. X8-3 X8.2   17. X4-2 M7/8   18. X3-1 M8.9   19. B1.1 X8/2   20. B1.1 P8/2
21. M5.4 T5/3   22. M4.3 X8.1   23. X1.1 P8.1   24. Mt/5
```

**CT05 · Chu Đức Dụ – Chung Trân · Hòa, 114 lượt (57 hiệp)**

```text
1. B7.1 P8-3   2. T7.5 M8.7   3. B3.1 X9-8   4. P2-3 T3.5   5. M8.7 M2.4
6. M2.1 B3.1   7. B7.1 X8.4   8. X1.1 P3.5   9. P3-7 X8-3   10. P7.2 M4.6
11. X1-4 B7.1   12. P8-7 X3-6   13. X4-8 P2-4   14. X8.5 X6-5   15. Pt-5 B7.1
16. T5.3 M6.7   17. P7-5 Mt.5   18. P5.2 X1-3   19. X8-6 S6.5   20. Tt/5 X3.6
21. B1.1 X3-5   22. P5-7 M7.6   23. S6.5 Xs-3   24. X6-9 P4.3   25. Xs.2 X5-4
26. Xs-7 B5.1   27. X9-6 B5.1   28. X6-3 B5.1   29. M1.3 B5.1   30. M3.4 B5.1
31. Tg5.1 X3-6   32. X3.3 S5/6   33. X7-5 X6/2   34. P7.3 P4/3   35. X3/7 S4.5
36. X3-4 X6-7   37. X4-3 X7-6   38. Tg5/1 X6.3   39. P7-5 S5.6   40. P5/1 Tg5-4
41. P5-2 P4-5   42. X5-6 X6-5   43. S4.5 X5-9   44. Tg5-4 X9-6   45. X3-4 X6.2
46. X6-4 X4-5   47. B9.1 Ss.5   48. P2/4 P5.6   49. X4.4 B9.1   50. X4-6 Tg4-5
51. X6-1 P5-8   52. X1/1 P8.1   53. T3.1 S5.4   54. X1-4 X5.3   55. Tg4.1 P8-6
56. P2-4 P6/2   57. X4/3 X5/4
```

## Chưa đưa vào 5 ván

- **Đổng Văn Uyên thắng Chung Trân, 1939, 49 lượt:** ván biểu diễn thứ hai, Đỏ bỏ hai Xe để chiếu bí. Có ở wxf.ca (26512) và [xqdao 54422](https://m.xqdao.com/qipu/show/54422/). Là ván thua, hợp làm cặp với CT04.
- **Chung Trân thắng Chu Đức Dụ, 14/3/1938, 117 lượt:** chỉ thấy tên trong mục lục dpxq, chưa có nước đi. xqipu còn hai ván thắng dài 121 và 148 lượt, chưa đối chiếu.
- **Hoàng Tùng Hiên thua "Trần mỗ", 30 lượt:** lặp lại thế Bỏ Mã hãm Xe, tương truyền Chung Trân ngồi phòng bên chỉ nước. Nguồn tự gọi là truyền thuyết.
- **Các ván ở Việt Nam:** 广州棋坛六十年史 nói rõ không còn biên bản.
- **Thất Tinh Tụ Hội (七星聚会) và Tuyết Ủng Lam Quan (雪拥蓝关):** là cờ thế, không phải ván đấu.

## Trước khi dựng video

1. Chủ kênh quyết có làm loạt này không, và hai trang của CT01 có được tính là hai nguồn không.
2. CT04, CT05 đã đủ điều kiện nguồn: chép hồ sơ sang `klib/records/` rồi chạy `python -m klib.history verify`.
3. CT02 còn thiếu lượt 91–120, CT03 còn thiếu lượt 21–45 ở nguồn thứ hai. Chưa đủ thì không dựng.

## Quyền sử dụng

Chuỗi nước và kết quả là dữ kiện của ván đấu. Phần nhận xét ở đây tự viết, không chép lời bình, hình hay điểm máy của nguồn. Các nguồn để REVIEW trong `LICENSE_REGISTER.md`. Không tự đăng.
