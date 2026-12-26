# Sổ quyền V5

Chỉ dùng USE đúng phạm vi. REVIEW và BLOCKED không vào kho thương mại. Kiểm riêng quyền đầu ra trước phát hành.

## local • KLIB • dữ liệu tự tạo • USE

local:klib

Chỉ thế tự soạn, điểm và kỳ phổ AI mới. Không mở quyền ảnh, âm thanh hay sách.

## fairy • Fairy-Stockfish LB • USE

https://github.com/fairy-stockfish/Fairy-Stockfish/tree/4779441312a5ddfbee5e340ce46a6b95d23cd421

GPLv3, thực thi cục bộ. Khi phân phối cần tuân thủ GPL. Không đóng gói binary.

## net • xiangqi-c07e94a5c7cb.nnue • USE

https://github.com/fairy-stockfish/Fairy-Stockfish-NNUE/commit/5fbbb9e15fd882cec18a2a5c3d4bfa25dc07169b

CC0 theo ngoại lệ Fairy Xiangqi tại official-pikafish/Networks. Commit ghi Pikafish trained net. SHA-256 c07e94a5c7cbeae443ed79a8fa412875d833a7f8e04333815e39729c59d52e11.

## pika • Pikafish Networks • BLOCKED

https://github.com/official-pikafish/Networks#nnue-license

Cần phép thương mại cho pikafish.nnue. Riêng mạng do nhóm huấn luyện cho Fairy Xiangqi được cấp CC0.

## ff • pyffish 0.0.91 • USE

https://pypi.org/project/pyffish/0.0.91/

GPLv3. Kiểm hợp lệ và sinh FEN. Không chứng nhận xử đuổi quân WXF.

## fel • Felicity EGTB • REVIEW

https://github.com/nguyenpham/MoonRiverChineseChessHub/releases/tag/felicity-xq-1-0

MIT theo nguyenpham/FelicityEgtb. Đã kiểm CRC 324 tệp .fexq, gói 55.938.389 byte, SHA-256 4ceae3d0da662e8eed477a23742b297ff352218fa2a8a412d46e6673b4db0a0a. Chưa đối chiếu DTM với WXF.

## moon • MoonRiver • REVIEW

https://github.com/nguyenpham/MRXqOpeningBook

MIT theo README. Chưa xác minh thư viện dữ liệu dẫn nhập.

## wxf • WXF 2018 • REVIEW

https://www.wxf-xiangqi.org/images/wxf-rules/2018_World_XiangQi_Rules_English2018.pdf

Tham chiếu điều 3, 6, 8, 19, 20. Không phân phối PDF hoặc nhập kho ván giải.

## kydao • Kỳ Đạo • REVIEW

https://kydao.net/ky-thu

Chưa có giấy phép nhập dữ liệu.

## hf • Hugging Face Xiangqi • REVIEW

https://huggingface.co/datasets?search=xiangqi

Không có giấy phép chung. Xét từng tập.

## vie • VieNeu V3 Turbo • USE

https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo/tree/b5daee790bf7f94da74232259b4d8388dd2b80a7

Model card, mục FAQ về preset và audio thương mại, cho phép dùng giọng có sẵn theo Apache 2.0. Chỉ tổng hợp cục bộ, Hải Đăng trong gói vieneu 3.8.7. Không clone.

## moss • MOSS Audio tokenizer • USE

https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX

Card ghi Apache 2.0, đối chiếu storm.sha256. Chỉ giải mã âm thanh. Không kèm model.

## rig • Tài sản V3 • REVIEW

local:assets/rig.webp

Chỉ bản dựng nội bộ. Duyệt quyền hình trước phát hành.

## xqipu • 李智屏 先胜 吕钦 • REVIEW

https://www.xqipu.com/qipu/e8214d1a-24dc-4424-9ada-9aac07531d40

Trang yêu cầu xác minh người dùng. Giữ nguyên nguồn cũ data/game.pgn.

## pg • 李智屏 先胜 吕钦 • REVIEW

https://papergenerals.com/zh/games/xiangqi/li-zhiping-vs-lu-qin

Khớp người, giải, năm và Đỏ thắng. Thứ tự hiệp 12–13 khác. Không nhập thương mại.

## pilot • AI đấu AI • ván 02 • REVIEW

local:data/pilot.pgn

Hồi quy. Bản cũ có dùng Pikafish. Không nhập sản xuất.

## wukong • wukong-xiangqi xqdb (dữ liệu wxf.ca) • REVIEW

https://github.com/maksimKorzh/wukong-xiangqi/tree/main/xqdb

Mã MIT; kho ván lấy từ wxf.ca, MIT không bảo đảm quyền dữ liệu ván. Đối chiếu chuỗi nước Tam Hùng; riêng ván Hồ Vinh Hoa – Vương Gia Lương được dùng làm nguồn duy nhất (chủ kênh quyết 22/12/2026). Không phân phối kho.

## xqipu-th • xqipu.com • kỳ phổ Tam Hùng • REVIEW

https://www.xqipu.com/qipu/1da318a5-f42d-432f-959a-44c2977c6e87

Trang ván chặn truy cập tự động (/robotverify); chỉ đọc đoạn trích qua chỉ mục tìm kiếm, không truy cập trực tiếp. Dùng cho TH01, TH03, TH06, TH08, TH11, TH18, TH20 và tiêu đề TH17. Không chép chú thích.

## bili-th • bilibili opus 715731818739925063 • REVIEW

https://www.bilibili.com/opus/715731818739925063

Bài người dùng (2022): 21 hiệp đầu bằng chữ, số hiệp và kết quả TH01. Chỉ đối chiếu, không trích lời bình.

## ctx-th • Bảng thành tích giải cá nhân 1956–1989 • REVIEW

http://www.dpxq.com/hldcg/news_1426.html

Bối cảnh năm, giải, xếp hạng; khớp gdchess.com, zh.wikipedia, sport.gov.cn. Chỉ dùng dữ kiện, không chép văn bản.

## xqq-th • xiangqiqipu.com • kỳ phổ Tam Hùng • REVIEW

https://www.xiangqiqipu.com/Category/View-12581.html

robots.txt cho phép, crawl-delay 120 giây; tải từng trang cách nhau ≥125 giây, chỉ đọc chuỗi nước DhtmlXQ và tiêu đề ván. Các trang dùng: sách 胡荣华妙局精萃 (View-12571, 12575, 12516, 12581, 12464, 12452, 12413, 12349) và 王嘉良棋路 (View-9269), cùng View-8556 (Cúp Ngũ Dương 1981). Không chép chú thích, không phân phối dữ liệu trang.

## xqdao-th • xqdao.com • sách 胡荣华妙局精萃 • REVIEW

https://www.xqdao.com

Bản chép cùng sách với xiangqiqipu; tính chung là MỘT nguồn. Chỉ đối chiếu chuỗi nước TH07.

## xqdao-ldt • xqdao.com • mục 近代名家对局, 1950年上海寒衣劝募义赛 và sách 弈乘 • REVIEW

https://m.xqdao.com/qipu/show/54471/ (LD01), 54508 (LD02), 31507 (LD03), 54463 (LD04); 弈乘 68151, 68107 (bản sách lược phần sau, chỉ đối chiếu)

Trang ghi chuỗi nước theo định dạng DhtmlXQ của dpxq.com. robots.txt (đọc 18/12/2026) chỉ có phần chú thích về content signal, không đặt chỉ thị cấm hay content-signal. Chỉ đọc tiêu đề, kết quả, chuỗi nước; không chép chú thích, không phân phối dữ liệu trang. Loạt Lâm Dịch Tiên tính xqdao.com là nguồn thứ hai bên cạnh wxf.ca; hai trang trùng từng nước nên chưa loại trừ cùng gốc xa (ghi trong mô tả video). Các ván chỉ có trên xqdao.com: HOLD.

## wukong-ldt • wukong-xiangqi xqdb (dữ liệu wxf.ca) cho loạt Lâm Dịch Tiên • REVIEW

https://github.com/maksimKorzh/wukong-xiangqi/tree/main/xqdb — tệp games_html 26459 (LD01), 26472 (LD02), 28934 (LD03), 26460 (LD04); 28531 chỉ một nguồn, HOLD.

Như mục wukong: mã MIT, không bảo đảm quyền dữ liệu ván; chỉ đối chiếu chuỗi nước, không phân phối kho.

## ctx-ldt • Bối cảnh tiểu sử Lâm Dịch Tiên, Vương Hạo Nhiên • REVIEW

http://m.gdchess.com/Show.asp?id=1962 (tiểu sử danh thủ các thời kỳ) · http://xqmuseum.cn/articledetail/95.html (bảo tàng cờ tướng Kỳ Quốc, Thâm Quyến) · https://www.newton.com.tw/wiki/林弈仙

Chỉ dùng dữ kiện (năm sinh mất, quê, biệt danh, cuộc đấu 50 ván giữa thập niên 1910). Hai nguồn không thống nhất kết quả cuộc đấu 50 ván: lời bình nêu cả hai, không chọn bên, không gán ván nào vào cuộc đấu đó. Không chép văn bản, không dùng ảnh hay lời trích của kỳ thủ.

## xqdao-ct • xqdao.com • mục 近代名家对局, ván Chung Trân • REVIEW

https://m.xqdao.com/qipu/show/54424/ (CT04), 54425 (CT05), 54422 (ván thua Đổng Văn Uyên, chỉ đối chiếu)

Nguồn thứ hai bên cạnh kho wxf.ca trong wukong-xiangqi (tệp 24397, 26437, 26512). Hai kho trùng từng lượt nên chưa loại trừ cùng gốc xa. Chỉ dùng chuỗi nước, kết quả, tên kỳ thủ; không chép chú thích.

## sohu-ct • sohu.com • loạt bài 民国棋王争雄录 • REVIEW

https://www.sohu.com/a/242211419_495634 (CT01), 230019970_495634 (CT02), 230273507_495634 (CT03)

Chỉ dùng chuỗi nước và dữ kiện ván. Không chép lời bình. Bài có thể lấy từ sách 广州棋坛六十年史.

## xqipu-ct • xqipu.com • ván Chung Trân • REVIEW

https://www.xqipu.com/qipu/68b8cba8-13e5-41a2-a034-7b6fba8a58d5 (CT01), 4f04c80a-1efa-4fbd-b462-4f6a3c227259 (CT02), e697dc28-8757-4c45-beb0-bdd33edeb478 (CT03)

Trang chặn truy cập tự động; chỉ đọc đoạn trích qua chỉ mục tìm kiếm. CT01 đủ 40 lượt, CT02 được 97/127, CT03 chỉ trùng 20 lượt khai cuộc. Không chép chú thích.

## jb-th • 季本涵, bài lịch sử cờ tướng (PDF, wxf-xiangqi.org) • REVIEW

Bối cảnh: Lạc Sơn 1980, Cúp Ngũ Dương 1981–1985, chức vô địch 1983 Côn Minh. Chỉ dùng dữ kiện, không chép văn bản.

## og-th • ourgame.com tin cờ tướng • REVIEW

https://www.ourgame.com/news/db/46/45929.html

Đối chiếu thứ hai cho các dữ kiện Cúp Ngũ Dương. Chỉ dùng dữ kiện.

## bili-list-th • bilibili danh mục video BV1Te34zNEcv • REVIEW

https://www.bilibili.com/video/BV1Te34zNEcv/

Tiêu đề danh mục khớp cặp đấu, năm và kết quả TH02, TH04; không có nước đi nên không tính là nguồn chuỗi nước.

## Sách và tuyển tập

Có 84 thư mục được phát hiện, 8287 tệp XQF theo chỉ mục. Không phải số ván độc lập. Chưa nhập tệp nào. Mọi tác giả là gợi ý thư mục, SHA phiên bản số không xác nhận ấn bản giấy. DRAFT. Chưa có đặc tả 12 nhóm gốc.

- B001 • Cổ phổ toàn cục • [全局/事林广记（总2局）](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E4%BA%8B%E6%9E%97%E5%B9%BF%E8%AE%B0%EF%BC%88%E6%80%BB2%E5%B1%80%EF%BC%89) • Chưa xác minh • REVIEW
- B002 • Họ Mai Hoa • [全局/反梅花谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E5%8F%8D%E6%A2%85%E8%8A%B1%E8%B0%B1) • Chưa xác minh • REVIEW
- B003 • Họ Mai Hoa • [全局/吴氏梅花谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E5%90%B4%E6%B0%8F%E6%A2%85%E8%8A%B1%E8%B0%B1) • Chưa xác minh • REVIEW
- B004 • Cổ phổ toàn cục • [全局/吴绍龙象棋谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E5%90%B4%E7%BB%8D%E9%BE%99%E8%B1%A1%E6%A3%8B%E8%B0%B1) • Chưa xác minh • REVIEW
- B005 • Họ Mai Hoa • [全局/善庆堂重订梅花变](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E5%96%84%E5%BA%86%E5%A0%82%E9%87%8D%E8%AE%A2%E6%A2%85%E8%8A%B1%E5%8F%98) • Chưa xác minh • REVIEW
- B006 • Cổ phổ toàn cục • [全局/奕乘](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E5%A5%95%E4%B9%98) • Chưa xác minh • REVIEW
- B007 • Họ Mai Hoa • [全局/崇本堂梅花谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E5%B4%87%E6%9C%AC%E5%A0%82%E6%A2%85%E8%8A%B1%E8%B0%B1) • Chưa xác minh • REVIEW
- B008 • Họ Mai Hoa • [全局/无双品梅花谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E6%97%A0%E5%8F%8C%E5%93%81%E6%A2%85%E8%8A%B1%E8%B0%B1) • Chưa xác minh • REVIEW
- B009 • Cổ phổ toàn cục • [全局/林兴荣遗局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E6%9E%97%E5%85%B4%E8%8D%A3%E9%81%97%E5%B1%80) • Chưa xác minh • REVIEW
- B010 • Họ Mai Hoa • [全局/梅花变法谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E6%A2%85%E8%8A%B1%E5%8F%98%E6%B3%95%E8%B0%B1) • Chưa xác minh • REVIEW
- B011 • Họ Mai Hoa • [全局/梅花泉](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E6%A2%85%E8%8A%B1%E6%B3%89) • Chưa xác minh • REVIEW
- B012 • Họ Mai Hoa • [全局/梅花谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E6%A2%85%E8%8A%B1%E8%B0%B1) • Chưa xác minh • REVIEW
- B013 • Cổ phổ toàn cục • [全局/橘中秘](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E6%A9%98%E4%B8%AD%E7%A7%98) • Chưa xác minh • REVIEW
- B014 • Cổ phổ toàn cục • [全局/石杨遗局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E7%9F%B3%E6%9D%A8%E9%81%97%E5%B1%80) • Chưa xác minh • REVIEW
- B015 • Cổ phổ toàn cục • [全局/胜象棋大师III之法](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E8%83%9C%E8%B1%A1%E6%A3%8B%E5%A4%A7%E5%B8%88III%E4%B9%8B%E6%B3%95) • Chưa xác minh • REVIEW
- B016 • Cổ phổ toàn cục • [全局/自出洞来无敌手](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E8%87%AA%E5%87%BA%E6%B4%9E%E6%9D%A5%E6%97%A0%E6%95%8C%E6%89%8B) • Chưa xác minh • REVIEW
- B017 • Cổ phổ toàn cục • [全局/金鹏十八变](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E9%87%91%E9%B9%8F%E5%8D%81%E5%85%AB%E5%8F%98) • Chưa xác minh • REVIEW
- B018 • Cổ phổ toàn cục • [全局/韬略元机](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%85%A8%E5%B1%80/%E9%9F%AC%E7%95%A5%E5%85%83%E6%9C%BA) • Chưa xác minh • REVIEW
- B019 • Tuyển tập cá nhân • [大师专集/万春林专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E4%B8%87%E6%98%A5%E6%9E%97%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B020 • Tuyển tập cá nhân • [大师专集/于幼华专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E4%BA%8E%E5%B9%BC%E5%8D%8E%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B021 • Tuyển tập cá nhân • [大师专集/于红木专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E4%BA%8E%E7%BA%A2%E6%9C%A8%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B022 • Tuyển tập cá nhân • [大师专集/刘殿中专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E5%88%98%E6%AE%BF%E4%B8%AD%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B023 • Tuyển tập cá nhân • [大师专集/吴贵临专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E5%90%B4%E8%B4%B5%E4%B8%B4%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B024 • Chuyên tập danh thủ • [大师专集/吴陶十局赛](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E5%90%B4%E9%99%B6%E5%8D%81%E5%B1%80%E8%B5%9B) • Chưa xác minh • REVIEW
- B025 • Tuyển tập cá nhân • [大师专集/女子特级大师王琳娜专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E5%A5%B3%E5%AD%90%E7%89%B9%E7%BA%A7%E5%A4%A7%E5%B8%88%E7%8E%8B%E7%90%B3%E5%A8%9C%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B026 • Tuyển tập cá nhân • [大师专集/孙勇征专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E5%AD%99%E5%8B%87%E5%BE%81%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B027 • Tuyển tập cá nhân • [大师专集/戴荣光专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E6%88%B4%E8%8D%A3%E5%85%89%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B028 • Tuyển tập cá nhân • [大师专集/王嘉良专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E7%8E%8B%E5%98%89%E8%89%AF%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B029 • Tuyển tập cá nhân • [大师专集/王斌专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E7%8E%8B%E6%96%8C%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B030 • Tuyển tập cá nhân • [大师专集/王秉国专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E7%8E%8B%E7%A7%89%E5%9B%BD%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B031 • Chuyên tập danh thủ • [大师专集/胡荣华集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E8%83%A1%E8%8D%A3%E5%8D%8E%E9%9B%86) • Chưa xác minh • REVIEW
- B032 • Tuyển tập cá nhân • [大师专集/阎文清专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%A4%A7%E5%B8%88%E4%B8%93%E9%9B%86/%E9%98%8E%E6%96%87%E6%B8%85%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B033 • Khai cuộc khác • [布局/《马炮争雄》](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E3%80%8A%E9%A9%AC%E7%82%AE%E4%BA%89%E9%9B%84%E3%80%8B) • Chưa xác minh • REVIEW
- B034 • Pháo đầu và đối sách • [布局/中炮](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E4%B8%AD%E7%82%AE) • Chưa xác minh • REVIEW
- B035 • Pháo đầu và đối sách • [布局/五六炮对反宫马](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E4%BA%94%E5%85%AD%E7%82%AE%E5%AF%B9%E5%8F%8D%E5%AE%AB%E9%A9%AC) • Chưa xác minh • REVIEW
- B036 • Khai cuộc khác • [布局/仙人指路布局667作](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E4%BB%99%E4%BA%BA%E6%8C%87%E8%B7%AF%E5%B8%83%E5%B1%80667%E4%BD%9C) • Chưa xác minh • REVIEW
- B037 • Khai cuộc khác • [布局/会珍阁－绿榕桥](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E4%BC%9A%E7%8F%8D%E9%98%81%EF%BC%8D%E7%BB%BF%E6%A6%95%E6%A1%A5) • Chưa xác minh • REVIEW
- B038 • Khai cuộc khác • [布局/其他布局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%85%B6%E4%BB%96%E5%B8%83%E5%B1%80) • Chưa xác minh • REVIEW
- B039 • Thuận pháo, liệt pháo • [布局/列手炮布局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%88%97%E6%89%8B%E7%82%AE%E5%B8%83%E5%B1%80) • Chưa xác minh • REVIEW
- B040 • Thuận pháo, liệt pháo • [布局/列炮纵横谈 黄少龙](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%88%97%E7%82%AE%E7%BA%B5%E6%A8%AA%E8%B0%88%20%E9%BB%84%E5%B0%91%E9%BE%99) • 黄少龙 • REVIEW
- B041 • Khai cuộc khác • [布局/单提马横车过宫专辑](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%8D%95%E6%8F%90%E9%A9%AC%E6%A8%AA%E8%BD%A6%E8%BF%87%E5%AE%AB%E4%B8%93%E8%BE%91) • Chưa xác minh • REVIEW
- B042 • Khai cuộc khác • [布局/双炮过河](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%8F%8C%E7%82%AE%E8%BF%87%E6%B2%B3) • Chưa xác minh • REVIEW
- B043 • Pháo đầu và đối sách • [布局/反宫马专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%8F%8D%E5%AE%AB%E9%A9%AC%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B044 • Bẫy và phương pháp • [布局/后手布局应对方略](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%90%8E%E6%89%8B%E5%B8%83%E5%B1%80%E5%BA%94%E5%AF%B9%E6%96%B9%E7%95%A5) • Chưa xác minh • REVIEW
- B045 • Khai cuộc khác • [布局/士角炮布局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%A3%AB%E8%A7%92%E7%82%AE%E5%B8%83%E5%B1%80) • Chưa xác minh • REVIEW
- B046 • Bẫy và phương pháp • [布局/布局研究](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%B8%83%E5%B1%80%E7%A0%94%E7%A9%B6) • Chưa xác minh • REVIEW
- B047 • Bẫy và phương pháp • [布局/布局陷阱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E5%B8%83%E5%B1%80%E9%99%B7%E9%98%B1) • Chưa xác minh • REVIEW
- B048 • Bẫy và phương pháp • [布局/流行布局新变探索](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E6%B5%81%E8%A1%8C%E5%B8%83%E5%B1%80%E6%96%B0%E5%8F%98%E6%8E%A2%E7%B4%A2) • Chưa xác minh • REVIEW
- B049 • Bẫy và phương pháp • [布局/特级大师布局精华](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E7%89%B9%E7%BA%A7%E5%A4%A7%E5%B8%88%E5%B8%83%E5%B1%80%E7%B2%BE%E5%8D%8E) • Chưa xác minh • REVIEW
- B050 • Pháo đầu và đối sách • [布局/特级大师的五七炮对屏风马布局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E7%89%B9%E7%BA%A7%E5%A4%A7%E5%B8%88%E7%9A%84%E4%BA%94%E4%B8%83%E7%82%AE%E5%AF%B9%E5%B1%8F%E9%A3%8E%E9%A9%AC%E5%B8%83%E5%B1%80) • Chưa xác minh • REVIEW
- B051 • Bẫy và phương pháp • [布局/现代布局精要](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E7%8E%B0%E4%BB%A3%E5%B8%83%E5%B1%80%E7%B2%BE%E8%A6%81) • Chưa xác minh • REVIEW
- B052 • Bẫy và phương pháp • [布局/象棋定式与战理](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E8%B1%A1%E6%A3%8B%E5%AE%9A%E5%BC%8F%E4%B8%8E%E6%88%98%E7%90%86) • Chưa xác minh • REVIEW
- B053 • Thuận pháo, liệt pháo • [布局/象棋定式与战理［顺炮部分］](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E8%B1%A1%E6%A3%8B%E5%AE%9A%E5%BC%8F%E4%B8%8E%E6%88%98%E7%90%86%EF%BC%BB%E9%A1%BA%E7%82%AE%E9%83%A8%E5%88%86%EF%BC%BD) • Chưa xác minh • REVIEW
- B054 • Bẫy và phương pháp • [布局/象棋布局基本战术](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E8%B1%A1%E6%A3%8B%E5%B8%83%E5%B1%80%E5%9F%BA%E6%9C%AC%E6%88%98%E6%9C%AF) • Chưa xác minh • REVIEW
- B055 • Bẫy và phương pháp • [布局/象棋布局疑形攻击](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E8%B1%A1%E6%A3%8B%E5%B8%83%E5%B1%80%E7%96%91%E5%BD%A2%E6%94%BB%E5%87%BB) • Chưa xác minh • REVIEW
- B056 • Bẫy và phương pháp • [布局/象棋布局陷阱100局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E8%B1%A1%E6%A3%8B%E5%B8%83%E5%B1%80%E9%99%B7%E9%98%B1100%E5%B1%80) • Chưa xác minh • REVIEW
- B057 • Khai cuộc khác • [布局/过宫炮](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E8%BF%87%E5%AE%AB%E7%82%AE) • Chưa xác minh • REVIEW
- B058 • Thuận pháo, liệt pháo • [布局/顺炮全集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E9%A1%BA%E7%82%AE%E5%85%A8%E9%9B%86) • Chưa xác minh • REVIEW
- B059 • Pháo đầu và đối sách • [布局/飞相对左中炮](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E9%A3%9E%E7%9B%B8%E5%AF%B9%E5%B7%A6%E4%B8%AD%E7%82%AE) • Chưa xác minh • REVIEW
- B060 • Khai cuộc khác • [布局/飞相局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E5%B8%83%E5%B1%80/%E9%A3%9E%E7%9B%B8%E5%B1%80) • Chưa xác minh • REVIEW
- B061 • Tàn cuộc thực dụng • [残局/《实用残局窥秘》（郑德丰著）](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E3%80%8A%E5%AE%9E%E7%94%A8%E6%AE%8B%E5%B1%80%E7%AA%A5%E7%A7%98%E3%80%8B%EF%BC%88%E9%83%91%E5%BE%B7%E4%B8%B0%E8%91%97%EF%BC%89) • 郑德丰 • REVIEW
- B062 • Tàn cuộc thực dụng • [残局/《象棋实用残局》第一集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E3%80%8A%E8%B1%A1%E6%A3%8B%E5%AE%9E%E7%94%A8%E6%AE%8B%E5%B1%80%E3%80%8B%E7%AC%AC%E4%B8%80%E9%9B%86) • Chưa xác minh • REVIEW
- B063 • Tàn cuộc thực dụng • [残局/《象棋实用残局》第二集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E3%80%8A%E8%B1%A1%E6%A3%8B%E5%AE%9E%E7%94%A8%E6%AE%8B%E5%B1%80%E3%80%8B%E7%AC%AC%E4%BA%8C%E9%9B%86) • Chưa xác minh • REVIEW
- B064 • Sát cục và bài thế • [残局/《象棋绝杀与妙和》（郑德丰、樊文兆、潘煜春编著）](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E3%80%8A%E8%B1%A1%E6%A3%8B%E7%BB%9D%E6%9D%80%E4%B8%8E%E5%A6%99%E5%92%8C%E3%80%8B%EF%BC%88%E9%83%91%E5%BE%B7%E4%B8%B0%E3%80%81%E6%A8%8A%E6%96%87%E5%85%86%E3%80%81%E6%BD%98%E7%85%9C%E6%98%A5%E7%BC%96%E8%91%97%EF%BC%89) • 郑德丰、樊文兆、潘煜春 • REVIEW
- B065 • Tàn cuộc thực dụng • [残局/中国象棋中局妙手300](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E4%B8%AD%E5%9B%BD%E8%B1%A1%E6%A3%8B%E4%B8%AD%E5%B1%80%E5%A6%99%E6%89%8B300) • Chưa xác minh • REVIEW
- B066 • Sát cục và bài thế • [残局/四大名局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E5%9B%9B%E5%A4%A7%E5%90%8D%E5%B1%80) • Chưa xác minh • REVIEW
- B067 • Tàn cuộc thực dụng • [残局/残局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E6%AE%8B%E5%B1%80) • Chưa xác minh • REVIEW
- B068 • Sát cục và bài thế • [残局/江湖八大排局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E6%B1%9F%E6%B9%96%E5%85%AB%E5%A4%A7%E6%8E%92%E5%B1%80) • Chưa xác minh • REVIEW
- B069 • Tàn cuộc thực dụng • [残局/炮卒专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E7%82%AE%E5%8D%92%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B070 • Sát cục và bài thế • [残局/烂柯神机](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E7%83%82%E6%9F%AF%E7%A5%9E%E6%9C%BA) • Chưa xác minh • REVIEW
- B071 • Sát cục và bài thế • [残局/绝对精妙杀局4000局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E7%BB%9D%E5%AF%B9%E7%B2%BE%E5%A6%99%E6%9D%80%E5%B1%804000%E5%B1%80) • Chưa xác minh • REVIEW
- B072 • Sát cục và bài thế • [残局/蕉窗逸品](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E8%95%89%E7%AA%97%E9%80%B8%E5%93%81) • Chưa xác minh • REVIEW
- B073 • Sát cục và bài thế • [残局/象局汇存](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E8%B1%A1%E5%B1%80%E6%B1%87%E5%AD%98) • Chưa xác minh • REVIEW
- B074 • Tàn cuộc thực dụng • [残局/车马专集](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E8%BD%A6%E9%A9%AC%E4%B8%93%E9%9B%86) • Chưa xác minh • REVIEW
- B075 • Sát cục và bài thế • [残局/适情雅趣](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AE%8B%E5%B1%80/%E9%80%82%E6%83%85%E9%9B%85%E8%B6%A3) • Chưa xác minh • REVIEW
- B076 • Giải đội, liên đoàn • [比赛对局/2004将军杯象棋甲级联赛](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/2004%E5%B0%86%E5%86%9B%E6%9D%AF%E8%B1%A1%E6%A3%8B%E7%94%B2%E7%BA%A7%E8%81%94%E8%B5%9B) • Chưa xác minh • REVIEW
- B077 • Giải đội, liên đoàn • [比赛对局/2004年全国团体赛](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/2004%E5%B9%B4%E5%85%A8%E5%9B%BD%E5%9B%A2%E4%BD%93%E8%B5%9B) • Chưa xác minh • REVIEW
- B078 • Tuyển đấu và vô địch • [比赛对局/互联星空杯电子竞技大会象棋赛](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/%E4%BA%92%E8%81%94%E6%98%9F%E7%A9%BA%E6%9D%AF%E7%94%B5%E5%AD%90%E7%AB%9E%E6%8A%80%E5%A4%A7%E4%BC%9A%E8%B1%A1%E6%A3%8B%E8%B5%9B) • Chưa xác minh • REVIEW
- B079 • Tuyển đấu và vô địch • [比赛对局/全国最佳一盘棋5局](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/%E5%85%A8%E5%9B%BD%E6%9C%80%E4%BD%B3%E4%B8%80%E7%9B%98%E6%A3%8B5%E5%B1%80) • Chưa xác minh • REVIEW
- B080 • Tuyển đấu và vô địch • [比赛对局/冠军赛](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/%E5%86%A0%E5%86%9B%E8%B5%9B) • Chưa xác minh • REVIEW
- B081 • Tuyển đấu và vô địch • [比赛对局/华山对局棋谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/%E5%8D%8E%E5%B1%B1%E5%AF%B9%E5%B1%80%E6%A3%8B%E8%B0%B1) • Chưa xác minh • REVIEW
- B082 • Giải đội, liên đoàn • [比赛对局/象甲联赛22轮](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/%E8%B1%A1%E7%94%B2%E8%81%94%E8%B5%9B22%E8%BD%AE) • Chưa xác minh • REVIEW
- B083 • Tuyển đấu và vô địch • [比赛对局/越南队访华实录](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/%E8%B6%8A%E5%8D%97%E9%98%9F%E8%AE%BF%E5%8D%8E%E5%AE%9E%E5%BD%95) • Chưa xác minh • REVIEW
- B084 • Tuyển đấu và vô địch • [比赛对局/雷霆最新五大赛棋谱](https://github.com/weiyinfu/xqp/tree/7a9a02f0b52f51511513267de7b9ff31dc05e0c2/%E6%AF%94%E8%B5%9B%E5%AF%B9%E5%B1%80/%E9%9B%B7%E9%9C%86%E6%9C%80%E6%96%B0%E4%BA%94%E5%A4%A7%E8%B5%9B%E6%A3%8B%E8%B0%B1) • Chưa xác minh • REVIEW

---

# Bổ sung V6 · Hán Sở Tranh Hùng

Mọi tài sản trong video V6 phải có nguồn và quyền rõ ràng. Không dùng mô hình, ảnh, âm thanh, nhạc hay phông chữ của bên thứ ba ngoài các mục dưới đây.

| Hạng mục | Nguồn | Giấy phép / quyền | Ghi chú |
|---|---|---|---|
| three.js 0.187.0 | npm `three` | MIT | Thư viện dựng hình, không kèm mô hình mẫu |
| Chromium + SwiftShader | Playwright có sẵn trong môi trường | BSD / Apache-2.0 | Dựng WebGL bằng CPU |
| FFmpeg, PyAV, libx264 | Có sẵn | LGPL / GPL (công cụ, không nhúng vào sản phẩm) | Mã hóa video |
| Pillow, numpy | pip | HPND / BSD | Ghép khung, tổng hợp âm thanh |
| Phông Noto Sans, Noto Serif, Noto Serif CJK TC | Có sẵn trong hệ thống | SIL OFL 1.1 | Chữ Việt và chữ Hán trên bảng phải, phụ đề, quân cờ 3D |
| Fairy-Stockfish NNUE | Bản đã cài từ CP trước (ngoài Git) | GPL-3.0 (công cụ phân tích, không phân phối kèm) | Số liệu đánh giá trên bảng phải |
| Khung xương, công cụ điêu khắc, hạt FX | Mã covua-clip V3.1 của chủ kênh, chép sang (không sửa repo gốc) | Mã của chủ kênh | `rig.js`, `sculpt.js`, `fx.js` |
| Mô hình 7 loại quân, chiến trường, động tác | Sinh thủ tục bằng mã, do Claude API viết theo đặc tả `v6/prompts/` | Mã của chủ kênh | Không tải mô hình ngoài |
| Hiệu ứng âm thanh (trống, vó ngựa, xe, giáp, kiếm, nỏ, máy bắn đá, gió cờ, quân xa, voi, nước) | Tổng hợp bằng numpy trong `v6/sfx.py`; ngựa hí, lính hò, xe lăn trong `v7/battle_sound.py` | Mã của chủ kênh | Không dùng mẫu thu âm |
| Nhạc nền phong cách cổ phong | Bản mix V5 (`cache/v5/<mã>.wav`), tổng hợp nguyên bản ở các CP trước | Mã của chủ kênh | Không dùng nhạc ngoài |
| Giọng MC | Preset VieNeu-TTS nội bộ (CP trước) | Apache-2.0 (mô hình), giọng tổng hợp | Không đọc hay hiện tên MC (cổng namegate) |
| Kỳ phổ TH01 | Ván lịch sử, đối chiếu 3 nguồn ở CP trước | Dữ kiện ván cờ (sự kiện), không sao chép bình luận của nguồn | Không bịa lời kỳ thủ |
| Bàn cờ 2D | Mã V5 đã duyệt (`klib.studio.table`) | Mã của chủ kênh | Giữ nguyên, không đổi |
| Dấu bản quyền XQW1, watermark ẩn | `klib.copyright_guard` | Của chủ kênh | Không tắt cổng |
| Sử liệu Hán Sở | Sử ký (Tư Mã Thiên), Tả truyện; tham khảo Wikipedia, World History Encyclopedia, historyofwar.org | Dữ kiện lịch sử | Tách sử liệu và hư cấu trong `CHARACTER_BIBLE.md` |
| INTRO KÊNH 10 giây `assets/brand/mo-man-10s.mp4` | Dựng từ `v7/brand/` và `v6/web/battle/js/intro.js` | Mã, hình, giai điệu của chủ kênh | Chủ kênh duyệt 22/12/2026. Giai điệu tự viết, chưa đối chiếu bằng công cụ nhận diện nhạc |
| Bộ tiếng nhạc cụ MuseScore General HQ SF3 0.2.1 (dây, kèn đồng, hợp xướng, đàn tranh trong nhạc hiệu) | Gói Debian `musescore-general-soundfont`, S. Christian Collins, Frank Wen, Michael Cowgill và cộng sự | MIT, một phần CC0 / phạm vi công cộng | Chỉ dùng để tạo âm thanh, không đưa bộ tiếng vào Git |
| FluidSynth 2.3.4 | Gói Debian | LGPL-2.1 (công cụ, không phân phối kèm) | Tạo tiếng nhạc cụ từ nốt nhạc |
| Tiếng sét GIÔNG `assets/brand/giong-3s.flac` | Freesound qua bộ FSD50K: [325503](https://freesound.org/s/325503/) "Big rolling thunder and rain" (borralbi), [354023](https://freesound.org/s/354023/) "Thunder at close range" (stondi), [242586](https://freesound.org/s/242586/) "thunder.wav" (hifijohn) | CC0 1.0, cả ba | Mẫu thu âm duy nhất trong phần hiệu ứng. Kiểm trang Freesound ngày 22/12/2026. Ghép bằng `v7/brand/giong.py`; bản thu gốc không đưa vào Git |
