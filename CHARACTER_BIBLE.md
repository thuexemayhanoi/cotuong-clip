# CHARACTER BIBLE · V6 Hán Sở Tranh Hùng

Mọi hình khối, chất liệu và động tác đều **nguyên bản, sinh thủ tục bằng mã**: không mô hình, ảnh hay âm thanh của bên thứ ba, không nhân vật có bản quyền. Mã dựng hình (`v6/web/battle/js/units.js`, `clips6.js`, `battlefield.js`) do Claude API (Opus 5.5) viết theo đặc tả trong `v6/prompts/`. Khung xương nền và công cụ điêu khắc lấy từ covua-clip V3.1 (mã của chủ kênh).

## 1. Sử liệu và hư cấu

| Nội dung | Loại | Nguồn / ghi chú |
|---|---|---|
| Sở–Hán tranh hùng 206–202 TCN: Hạng Vũ (Tây Sở) và Lưu Bang (Hán) tranh thiên hạ sau khi nhà Tần sụp đổ | **Sử liệu** | Sử ký (Tư Mã Thiên) q.7–8. World History Encyclopedia, "Battle of Gaixia" |
| Năm 203 TCN hai bên giảng hòa, lấy kênh Hồng Câu (鴻溝) làm ranh giới. "楚河漢界" trên bàn cờ thường được giải thích bằng sự kiện này | **Sử liệu** (hòa ước); **truyền thống** (gắn với bàn cờ) | historyofwar.org "Treaty of the Hong Canal, 203 BC"; Wikipedia "Chu–Han Contention" |
| Trận Cai Hạ 202 TCN kết thúc chiến tranh, Lưu Bang lập nhà Hán | **Sử liệu** | như trên |
| Lưu Bang chém rắn trắng, được gọi là "con Xích Đế" (赤帝子) | **Truyền thuyết ghi trong Sử ký** (q.8) | Dùng làm lý do nghệ thuật cho màu đỏ của phe Hán |
| Quân **Đỏ = Hán 漢**, quân **Đen = Sở 楚** | **Quy ước nghệ thuật** của V6 | Không có quy định lịch sử. Người Sở cũng chuộng màu đỏ (尚赤), nên đây chỉ là lựa chọn kể chuyện |
| Phượng hoàng là mô-típ nổi bật trong mỹ thuật nước Sở (đồ sơn mài, lụa thời Chiến Quốc) | **Sử liệu mỹ thuật**, dùng có cách điệu | Chỉ dùng hình gợi ý (chữ V, lông trĩ) trên khiên và mũ phe Sở |
| Giáp vảy (lamellar) ghép phiến, búi tóc, khăn chít | **Có cơ sở khảo cổ** (tượng binh mã Tần, giáp Hán) | Cách điệu, không phục dựng chính xác từng mẫu |
| Voi trận | **Có ghi chép nhưng hiếm**: Tả truyện (Định công năm 4, 506 TCN) chép quân Sở thả voi đuốc vào quân Ngô | Voi trận Hán–Sở là **hư cấu nghệ thuật**, mượn tên quân Tượng 相/象 |
| Chiến xa 2 bánh, kích (戟), nỏ | **Sử liệu** (đã có từ Xuân Thu – Chiến Quốc; đến thời Hán chiến xa giảm vai trò) | Chiến xa đóng 2 ngựa cho vừa giao điểm (thực tế thường 4 ngựa) |
| Máy bắn đá kéo dây (砲) | **Sử liệu**: máy bắn đá kéo dây được ghi từ thời Chiến Quốc (Mặc Tử); chữ 炮/砲 của quân Pháo bắt nguồn từ máy bắn đá | Bánh xe dưới khung là hư cấu để quân di chuyển được |
| Tên kỳ thủ, giải, năm, vòng, nơi đấu trên bảng phải | **Dữ kiện ván đấu** đã đối chiếu 3 nguồn (`history` trong timeline) | Không bịa lời nói hay tiểu sử của kỳ thủ thật |

## 2. Hai phe

| | Đỏ · Hán 漢 | Đen · Sở 楚 |
|---|---|---|
| Kim loại | Đồng ánh vàng (bronze) | Thép xanh đen, viền bạc sáng |
| Sơn mài, vải | Son (vermilion), kem ngà | Chàm (indigo), sơn đen |
| Mũ | Tròn, tua đỏ | Loe góc cạnh, lông trĩ đen–bạc |
| Khiên | Tròn, đĩa mặt trời vàng | Chữ nhật cao, chữ V bạc gợi phượng |
| Bệ | Bát giác son, vòng sáng ấm | Bát giác chàm, vòng sáng lạnh |
| Đọc ở 480p | Mảng sáng, ấm | Mảng tối có viền sáng: khác cả độ sáng, không chỉ khác màu |

## 3. Bảy loại quân (14 nguyên mẫu = 7 × 2 phe)

| Quân | Chữ (Đỏ/Đen) | Khung xương | Hình tượng | Vũ khí (Đỏ / Đen) |
|---|---|---|---|---|
| Tướng | 帥 / 將 | HUMANOID | Chủ soái: áo giáp vảy dài tới gối, phi phong, cờ lệnh sau lưng mang chữ 帥/將 | Kiếm (jian) |
| Sĩ | 仕 / 士 | HUMANOID | Cận vệ cung: giáp nặng, mũ che gáy | Kích + khiên tròn / kích + khiên chữ nhật |
| Tượng | 相 / 象 | ELEPHANT_RIDER | Voi trận, giáp đầu, đệm lưng màu phe, khung kiệu nhỏ có cờ, quản tượng cầm móc | Ngà bọc kim loại, vòi |
| Mã | 傌 / 馬 | HORSE_RIDER | Kỵ binh: ngựa phủ vải chần có tua, người giáp vảy, mũ dải | Kích dài / đao cong + giáo |
| Xe | 俥 / 車 | CHARIOT | Chiến xa 2 bánh nan cao, 2 ngựa, kích binh đứng, người đánh xe quỳ | Kích |
| Pháo | 炮 / 砲 | TREBUCHET | Máy bắn đá kéo dây: khung gỗ bánh xe, cần ném, túi đá, 1 sĩ quan + 2 lính kéo dây | Đá tròn quấn dây |
| Tốt | 兵 / 卒 | HUMANOID | Bộ binh giáo: áo giáp vảy ngắn, xà cạp, khăn búi (Đỏ) / mũ sắt nón (Đen), khiên nhỏ sau lưng | Thương (qiang) / mâu có cờ đuôi nheo |

Chiều cao trên bàn (khoảng cách giao điểm = 1): Tướng 1,0 · Sĩ 0,9 · Tượng 1,18 · Mã 1,06 · Xe 1,0 · Pháo 1,0 · Tốt 0,82.
Dấu chân: người và ngựa bán kính ≤ 0,42. Voi, xe và pháo dài ≤ 1,12, rộng ≤ 0,85.

## 3b. Bộ tượng lính cho góc "bàn cờ" (cột trái video dài)

Mã: `v6/web/battle/js/boardUnits.js`. Chỉ dùng khi `boardView` bật; cảnh cận và V7 giữ quân ở mục 3. Lý do: nhìn từ trên cao ở ô 504×526, quân cũ gần giống nhau. Hai phe cùng loại thì **cùng dáng**, chỉ khác màu (Đỏ vàng / Xanh bạc). Đế tròn hai bậc theo màu phe, riêng Tướng đế vàng/bạc. Mỗi quân có **một bảng chữ lớn trước đế, luôn ngửa mặt về người xem kể cả lúc đang đi, không bị quân đứng phía trước che**; chữ trùng bàn 2D ở giữa (車 馬 炮, không dùng 俥 傌), đọc được ở đúng cỡ ô 504×526.

**Cập nhật 23/12/2026 (LDT-CP20, theo chủ kênh):** quân sơn lì, màu trầm như intro; chữ Hán trước đế nay là vòng tròn ngà nhỏ, mực đậm, không còn bảng vuông lớn như mô tả ở trên; bỏ nhãn quân bị ăn, chỉ quân đang đi có nhãn tiếng Việt trên đầu.

| Quân | Dấu nhận ra |
|---|---|
| Tướng | Cao nhất, bốn cờ lưng xòe quạt, soái kỳ, lông trĩ |
| Sĩ | Khiên cao, đao lưỡi trăng |
| Tượng | Voi giơ vòi, cõng tháp |
| Mã | Ngựa chồm hai chân trước, giáo dài |
| Xe | Bánh lớn, hai ngựa kéo, cờ đuôi nheo |
| Pháo | Máy bắn đá giơ cần, tảng đá to (vẫn không thuốc súng) |
| Tốt | Nhỏ nhất, nón tròn rộng, khiên tròn, giáo |

Tên xương giữ nguyên nên mọi đòn đánh trong `clips6.js` chạy được. Thế đứng và góc xoay nằm ở `TU_THE`, `XOAY`.

## 4. 32 thực thể

Mỗi quân có mã cố định theo ô xuất phát, ví dụ `rc_b2` là Pháo Đỏ xuất phát ở b2 và `bp_e6` là Tốt Đen ở e6 (`v6/episode.py:start_ids`). Mã này theo quân suốt ván, kể cả nhánh biến và lúc trở về ván chính. Quân bị ăn được ẩn, không xóa, nên có thể "đứng dậy" khi cảnh trở về ván chính.

## 5. Ảnh kiểm tra

`out/v6/gallery/` (không đưa vào Git): `idle_front_red.jpg`, `idle_front_black.jpg`, `idle_high.jpg`, `idle_side.jpg`, chân dung 14 nguyên mẫu `portraits/<mã>_<động tác>.jpg`, `units.json` (tam giác theo LOD, hộp bao, tỷ lệ).
