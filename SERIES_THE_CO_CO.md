# Loạt 60 Shorts "Thế cờ cổ" (TC01–TC60)

Mỗi Short đố một thế cờ trong kỳ phổ xưa: 10 giây INTRO SHORTS, rồi khoảng 50 giây nội dung. Người xem thấy thế cờ, nước Đen đang dọa, một nước dễ nhầm và hậu quả, độ khó, một gợi ý, hai lượt đếm ngược. **Đáp án không xuất hiện trong hình hay lời**, chỉ nằm ở bình luận ghim (`seo.pinned_comment`).

Nội dung: `klib/scripts/the_co/60.json`. Mã: `klib/the_co.py`. Kiểm thử: `klib/test_the_co.py`.

## Dựng

```bash
bash klib/setup.sh && bash klib/setup-voice.sh
python -m klib.the_co kiem
python -m klib.the_co loi TC01
cache/v5/tts/bin/python -m klib.speech out/the_co/TC01.plan.json
python -m klib.the_co dung TC01
python -m klib.namegate post out/the_co/TC01/TC01.mp4 --threads=2
python -m klib.the_co qa TC01
```

- `tieng TC01`: đổi cách phối tiếng thì tăng `SOUND` rồi chạy lệnh này, không phải dựng lại hình.
- Tệp giữ dưới 7 MB vì cổng tải lên Google Drive chỉ nhận tới khoảng đó: intro mã hóa kỹ một lần (khoảng 4 MB) rồi chép luồng.
- `dong TC01`: đóng XQW1 cho clip đã qua QA. Cần `copyright-owner.local.json` (không đưa lên Git). Hình dựng lại từ gốc có thủy vân ở mọi khung, kể cả intro; tiếng chép nguyên luồng nên không phải nghe duyệt lại; tệp vẫn dưới 7 MB. Bản chưa đóng dấu dời vào `chua_dong/`. Xong phải chạy lại `namegate post` và `qa`.
- Số XQW1 của loạt này bắt đầu từ XQ-00002001 vì sổ gốc không có trên máy dựng; các số tới XQ-00001019 đã dùng ở loạt khác. Sổ `out/copyright/registry.sqlite3` phải sao lưu riêng, lần dựng sau dùng lại đúng sổ đó.

## Cách kiểm thế cờ

- Mọi nước đi chạy qua pyffish. Với thế "thắng", Fairy-Stockfish tìm ra chiếu bí bắt buộc và đường giải được đi tới tận chiếu bí. Ngoại lệ TC02, TC03, TC57: máy chấm Đỏ hơn hẳn, còn đường thắng lấy theo kỳ phổ nên lời đọc nói "kỳ phổ ghi Đỏ thắng".
- "x/y nước chết ngay": đếm bằng luật cờ, mỗi nước còn lại của Đỏ đều được thử xem Đen có chiếu bí ngay không.
- "Chỉ một nước thắng" hoặc "giữ hòa": theo điểm chấm của máy cờ khi so mọi nước đầu.
- Thế hòa (TC04, TC08, TC10, TC59, TC60): luôn nói "phổ cổ ghi hòa". Kết quả TC10 và TC59 còn tranh luận giữa các nguồn.
- Loại khỏi loạt vì máy cờ thấy kỳ phổ sai hoặc không chứng minh được: Lương Câu Thụ Khốn (良驹受困, Đen thắng), Xuất Hộ Thừa Phong (出户乘风), Tam Tướng Đoạt Quan (三将夺关), Song Mã Ẩm Tuyền (双马饮泉) bản Quất Trung Bí thế 5.

| Mã | Thế cờ | Kỳ phổ | Kết quả | Chiếu bí trong | Số nguồn |
|---|---|---|---|---:|---:|
| TC01 | Thoái Nhàn Thức Bộ (退闲式步) | Thích Tình Nhã Thú, quyển 1, thế 17 | Đỏ thắng | 5 | 2 |
| TC02 | Binh Cường Mạc Ngự (兵强莫御) | Thao Lược Nguyên Cơ, thế 117 | Đỏ thắng | – | 1 |
| TC03 | Dã Mã Toàn Điền (野马踅田) | Thích Tình Nhã Thú, quyển 5, thế 452 | Đỏ thắng | – | 3 |
| TC04 | Đới Tử Nhập Triều (带子入朝) | Cờ giang hồ Trung Hoa | Hòa theo phổ | – | 3 |
| TC05 | Hổ Tọa Trung Đường (虎坐中堂) | Thao Lược Nguyên Cơ, thế 128 | Đỏ thắng | 7 | 1 |
| TC06 | Thoái Nhất Bộ Thắng (退一步胜) | Mộng Nhập Thần Cơ, thế 18 | Đỏ thắng | 7 | 1 |
| TC07 | Trí Thiên Chi Thảo (致天之讨) | Thao Lược Nguyên Cơ, thế 107 | Đỏ thắng | 5 | 1 |
| TC08 | Tam Tiên Luyện Đan (三仙炼丹) | Thích Tình Nhã Thú, quyển 6, thế 477 | Hòa theo phổ | – | 2 |
| TC09 | Độc Tốt Cầm Vương (独卒擒王) | Thích Tình Nhã Thú, quyển 3, thế 257 | Đỏ thắng | 12 | 2 |
| TC10 | Thất Tinh Tụ Hội (七星聚会) | Cờ giang hồ Trung Hoa | Hòa theo phổ | – | 3 |
| TC11 | Thoát Võng Phùng Câu (脱网逢钩) | Thích Tình Nhã Thú | Đỏ thắng | 6 | 1 |
| TC12 | Trầm Ngư Lạc Nhạn (沉鱼落雁) | Thích Tình Nhã Thú, quyển 1, thế 83 | Đỏ thắng | 6 | 2 |
| TC13 | Giang Tâm Hạ Điếu (江心下钓) | Thích Tình Nhã Thú, quyển 2, thế 152 | Đỏ thắng | 8 | 2 |
| TC14 | Song Thước Đầu Lâm (双鹊投林) | Thích Tình Nhã Thú, quyển 5, thế 405 | Đỏ thắng | 7 | 2 |
| TC15 | Ngư Du Thiển Lại (鱼游浅濑) | Thích Tình Nhã Thú, quyển 3, thế 222 | Đỏ thắng | 11 | 2 |
| TC16 | Hỏa Viêm Côn Cương (火炎昆冈) | Thích Tình Nhã Thú, quyển 3, thế 278 | Đỏ thắng | 5 | 2 |
| TC17 | Tứ Tướng Xuất Tái (四将出塞) | Thích Tình Nhã Thú, quyển 1, thế 79 | Đỏ thắng | 14 | 2 |
| TC18 | Đồng Tâm Phụ Chính (同心辅政) | Thích Tình Nhã Thú, quyển 3, thế 247 | Đỏ thắng | 10 | 2 |
| TC19 | Ngư Dược Vu Uyên (鱼跃于渊) | Thích Tình Nhã Thú, quyển 1, thế 73 | Đỏ thắng | 14 | 2 |
| TC20 | Tuấn Kỵ Truy Phong (骏骑追风) | Thích Tình Nhã Thú, quyển 1, thế 72 | Đỏ thắng | 13 | 2 |
| TC21 | Cử Chỉ Xúc Mi (举趾触眉) | Thích Tình Nhã Thú, quyển 1, thế 69 | Đỏ thắng | 9 | 2 |
| TC22 | Dã Mã Vũ Phong (野马舞风) | Thích Tình Nhã Thú, quyển 3, thế 221 | Đỏ thắng | 10 | 2 |
| TC23 | Trực Đảo Hoàng Long (直捣黄龙) | Thích Tình Nhã Thú, quyển 3, thế 267 | Đỏ thắng | 8 | 2 |
| TC24 | Sĩ Mã Như Vân (士马如云) | Thích Tình Nhã Thú, quyển 3, thế 210 | Đỏ thắng | 11 | 2 |
| TC25 | Động Anh La Cương (动撄罗纲) | Thích Tình Nhã Thú, quyển 2, thế 172 | Đỏ thắng | 9 | 2 |
| TC26 | Lăng Diệp Xuyên Bình (菱叶穿萍) | Thích Tình Nhã Thú, quyển 3, thế 207 | Đỏ thắng | 11 | 2 |
| TC27 | Ngộ Thủy Điệp Kiều (遇水叠桥) | Thích Tình Nhã Thú, quyển 2, thế 165 | Đỏ thắng | 9 | 2 |
| TC28 | Liễu Doanh Xạ Liệp (柳营射猎) | Thích Tình Nhã Thú, quyển 2, thế 121 | Đỏ thắng | 9 | 2 |
| TC29 | Đình Xa Bạn Mã (停车绊马) | Thích Tình Nhã Thú, quyển 3, thế 233 | Đỏ thắng | 8 | 2 |
| TC30 | Lạc Hoa Lưu Thủy (落花流水) | Thích Tình Nhã Thú, quyển 3, thế 200 | Đỏ thắng | 7 | 2 |
| TC31 | Quân Trung Liệt Sĩ (军中烈士) | Thích Tình Nhã Thú, quyển 3, thế 223 | Đỏ thắng | 6 | 2 |
| TC32 | Phong Điên Đắc Lộ (峰巅得路) | Thích Tình Nhã Thú, quyển 3, thế 264 | Đỏ thắng | 5 | 2 |
| TC33 | Trực Tạo Trúc Sở (直造竹所) | Thích Tình Nhã Thú, quyển 3, thế 259 | Đỏ thắng | 5 | 2 |
| TC34 | Lộ Cách Tinh Hà (路隔星河) | Thích Tình Nhã Thú, quyển 3, thế 218 | Đỏ thắng | 6 | 2 |
| TC35 | Điêu Ưng Tróc Thố (雕鹰捉兔) | Thích Tình Nhã Thú, quyển 3, thế 199 | Đỏ thắng | 6 | 2 |
| TC36 | Mãnh Hổ Nhập Sơn (猛虎入山) | Thích Tình Nhã Thú, quyển 3, thế 229 | Đỏ thắng | 6 | 2 |
| TC37 | Khai Thác Tâm Hung (开拓心胸) | Thích Tình Nhã Thú, quyển 3, thế 248 | Đỏ thắng | 14 | 2 |
| TC38 | Dương Hương Khóa Hổ (杨香跨虎) | Thích Tình Nhã Thú, quyển 3, thế 269 | Đỏ thắng | 9 | 2 |
| TC39 | Hãm Địch Vi Trung (陷敌为忠) | Thích Tình Nhã Thú, quyển 2, thế 153 | Đỏ thắng | 6 | 2 |
| TC40 | Tầm Tung Mịch Tích (寻踪觅迹) | Thích Tình Nhã Thú, quyển 1, thế 81 | Đỏ thắng | 12 | 2 |
| TC41 | Tứ Hải Nhất Gia (四海一家) | Thích Tình Nhã Thú, quyển 4, thế 358 | Đỏ thắng | 14 | 2 |
| TC42 | Phiên Giang Nhiễu Hải (翻江扰海) | Thích Tình Nhã Thú, quyển 1, thế 78 | Đỏ thắng | 14 | 2 |
| TC43 | Ngư Du Phủ Tắng (鱼游釜甑) | Thích Tình Nhã Thú, quyển 3, thế 241 | Đỏ thắng | 9 | 2 |
| TC44 | Phóng Di Lục Hợp (放弥六合) | Thích Tình Nhã Thú, quyển 1, thế 57 | Đỏ thắng | 5 | 2 |
| TC45 | Phục Binh Yếu Lộ (伏兵要路) | Thích Tình Nhã Thú, quyển 4, thế 376 | Đỏ thắng | 7 | 2 |
| TC46 | Kiển Ti Tự Phược (茧丝自缚) | Thích Tình Nhã Thú, quyển 3, thế 262 | Đỏ thắng | 6 | 2 |
| TC47 | Dược Lý Thôn Nhị (跃鲤吞饵) | Thích Tình Nhã Thú, quyển 3, thế 263 | Đỏ thắng | 6 | 2 |
| TC48 | Xích Tâm Báo Quốc (赤心报国) | Thích Tình Nhã Thú, quyển 3, thế 271 | Đỏ thắng | 6 | 2 |
| TC49 | Nhị Long Nhiễu Thất (二龙绕室) | Thích Tình Nhã Thú, quyển 3, thế 252 | Đỏ thắng | 6 | 2 |
| TC50 | Khí Đoản Thủ Trường (弃短取长) | Thích Tình Nhã Thú, quyển 3, thế 239 | Đỏ thắng | 6 | 2 |
| TC51 | Mãnh Hổ Xuất Lâm (猛虎出林) | Thích Tình Nhã Thú, quyển 3, thế 215 | Đỏ thắng | 9 | 2 |
| TC52 | Tư Hạ Tam Quan (私下三关) | Thích Tình Nhã Thú, quyển 5, thế 415 | Đỏ thắng | 10 | 2 |
| TC53 | Tam Thiện Đăng Đường (三鳝登堂) | Mộng Nhập Thần Cơ, thế 5 | Đỏ thắng | 5 | 1 |
| TC54 | Vô Lộ Thông Ngân (无路通垠) | Mộng Nhập Thần Cơ, thế 15 | Đỏ thắng | 5 | 1 |
| TC55 | Phù Dục Xung Bình (凫浴冲萍) | Mộng Nhập Thần Cơ, thế 30 | Đỏ thắng | 5 | 1 |
| TC56 | Lao Vấn Tướng Sĩ (劳问将士) | Thích Tình Nhã Thú, quyển 3, thế 191 | Đỏ thắng | 3 | 3 |
| TC57 | Lý Lăng Nhập Tái (李陵入塞) | Mộng Nhập Thần Cơ, thế 50 | Đỏ thắng | – | 1 |
| TC58 | Cập Đệ Tư Hương (及第思乡) | Thích Tình Nhã Thú, quyển 1, thế 22 | Đỏ thắng | 13 | 3 |
| TC59 | Khâu Dẫn Hàng Long (蚯蚓降龙) | Tâm Vũ Tàn Biên, thế 69 | Hòa theo phổ | – | 1 |
| TC60 | Phó Tam Túy (副三醉) | Trúc Hương Trai, tập 2 | Hòa theo phổ | – | 1 |
