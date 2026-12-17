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

## Kỳ Đài Phong Vân • V5

Tiếp tục trên codex/xiangqi-knowledge-library-v5 từ CP07. Xem KLIB-V5.md và LICENSE_REGISTER.md. Mọi lệnh dưới đây chạy ở gốc repo trên Linux CPU x86-64, Python 3.12. Giữ nguyên dữ liệu và workflow V1–V3. Chọn thư mục mới cho từng giải.

```bash
bash klib/setup.sh
source cache/v5/env/bin/activate
python -m klib.regression
python -m klib.match out/v5/rapid --mode rapid --threads 4 --hash-mb 512
python -m klib.audit out/v5/rapid/first
python -m klib.audit out/v5/rapid/return
```

Hai ván đổi màu lần lượt, mỗi bên dùng một tiến trình. Tùy chọn --single chạy một ván trong chính thư mục đích. Bỏ --nodes để đấu theo đồng hồ. Dùng PIKA_RESEARCH=1 bash klib/setup.sh riêng cho nghiên cứu nội bộ và chạy python -m klib.bench out/v5/cpu hoặc python -m klib.match out/v5/pika-duel --single --engines pika pika --nodes 1000000. Không dùng mạng pikafish.nnue cho bản thương mại khi chưa có quyền. Phiên bản và SHA bị khóa. Chạy unittest với python -m unittest discover -s klib -t .

### XQF

Đối chiếu trường dữ liệu với read_xqf.py trong https://pypi.org/project/cchess/1.25.5/ (mục License của gói ghi LGPL, tệp kèm và đầu mã ghi GPL, không đóng gói hay phụ thuộc thư viện). klib.xqf tự đọc v10 không mã hóa. Đường chính và nhánh được phát lại riêng với pyffish. Bỏ chú thích. Tệp rỗng, thiếu trường, phiên bản chưa hỗ trợ, cây quá lớn và nước sai đều bị từ chối. Dùng approved_import với tệp tự tạo, source local, SHA-256 đã kiểm độc lập. Không gán local cho bản số hóa của bên thứ ba. Vẫn hoãn nhập sách. Chạy lại thống kê chỉ cần cây metadata lưu ở cache/v5/corpus.json lấy từ https://api.github.com/repos/weiyinfu/xqp/git/trees/7a9a02f0b52f51511513267de7b9ff31dc05e0c2?recursive=1 và python -m klib.xqf.
