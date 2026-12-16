# Kỳ đài Vân Các • Studio V1
Hai bản thử CPU, chưa duyệt thương mại. Không có chức năng đăng YouTube. Video và dữ liệu kỳ phổ AI lưu trong gói duyệt riêng. Hai nhân vật minh họa hư cấu, không phải chân dung.

## Chạy trên Ubuntu x86-64
Dùng Python 3.12, venv, curl, FFmpeg, fonts-noto-core và fonts-noto-cjk. Đọc RESEARCH trước khi dùng trọng số. Dùng bash run.sh arena để đấu theo arena.json rồi chấm, phân tích và dựng một ván. Dùng bash run.sh classic để dựng tập mẫu cố định và Shorts. Workflow studio.yml phải kích hoạt bằng tay. Kho công khai có thể lộ artifact cho người có quyền tải. Không đưa dữ liệu riêng lên Actions.

## Điều chỉnh
Trong arena.json mỗi bên chọn pika true hoặc false, threads, skill nếu engine hỗ trợ và limit dạng nodes 3000, depth 10 hoặc movetime 300 (ms). Hai bên có thể cùng chọn Pikafish. Dùng hai tên riêng. Mỗi khai cuộc là nước đầu ICCS, thi đấu hai lần đảo màu. Không đổi tên trong cùng một giải. Giới hạn 300 lượt, ván chưa xong mang dấu * và bị loại. Điểm đánh giá trong log lúc thi đấu nhìn từ bên đi, nước sách đầu ghi đánh giá tìm kiếm trước khi thay nước. Không dùng kết quả để xếp hạng sức mạnh chung.

## Đầu vào
python engine.py data/game.pgn --pika --out out/custom.json nhận PGN tọa độ tuyến chính, ICCS liền hoặc cách, FEN sáu trường trên dòng đầu hoặc thẻ FEN. Không đọc XQF nhị phân, ký pháp Hán hay biến lồng. Đổi FEN cần kịch bản riêng. classic.py chỉ dành cho data/game.pgn. Tuyệt đối không ghép lời bình danh trận vào kỳ phổ khác.

python vision.py image.png w đề xuất FEN từ ảnh ngang studio 16:9 tĩnh. Kiểm thủ công rồi thêm --confirm cùng chuỗi bố trí. Chọn b khi Đen đi. Hai adapter --backend tsoj và --backend raku cần cài riêng mô hình hoặc máy chủ local, chưa thử đầu cuối. Không nhận dạng tự động ảnh điện thoại bất kỳ bằng mẫu nội bộ.

Đọc ARCHITECTURE, BENCHMARK, CHECKPOINT và SKILL trước khi vận hành. MASTER_MATRIX.xlsx là ảnh chụp đợt đầu. Tạo lại sau một giải bằng python matrix.py.
