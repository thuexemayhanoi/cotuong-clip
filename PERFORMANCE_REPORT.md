# Hiệu năng CPU • V5 và V6

## P01 · Đo nền và sửa cổng nghiệm thu

Nhánh riêng từ V6 CP13 `8511c8c`. Máy Xeon Platinum 8573C, 5 CPU trong affinity nhưng quota 400000/100000, RAM 16 GiB. Mọi bản thử ở cache riêng. Chỉ dùng sổ XQW1 thử nghiệm cho kiểm thử khi máy thiếu cấu hình chủ sở hữu. Không giao các tệp này để phát hành.

- Engine và bình luận chạy trước bước dựng. Kỳ phổ, seal, log UCI và bằng chứng MultiPV là dữ liệu đầu vào để kiểm lại. Thay đổi trình dựng không cần đánh lại ván. Giữ nguyên sức máy, cấu hình và trọng số. Tái dùng tiếng khi văn bản, preset, tham số đọc và model khớp, kiểm lại WAV và timeline.
- V6 CP13 chia 240 khung mỗi tiến trình Chromium, mỗi đoạn phải tạo lại scene, mô hình, texture và shader. Tệp .done cũ không kiểm SHA, cấu hình hay số khung. Đường dẫn tương đối trong danh sách nối có thể lặp thư mục. Bộ ghép V6 tuần tự vẽ bàn, nhãn và phụ đề, dán lớp 3D, chiếu và cộng mẫu XQW1 trên toàn ảnh, đổi RGB sang YUV và nén. V5 đã gộp phần khung đứng, vẫn nối tiếp từng cảnh. Kiểm tra OCR cũ sinh thêm một tiến trình FFmpeg cho mỗi ảnh.
- Phép thăm dò thực tế [P01](v6/evidence/performance/P01.json) dùng 5 khung đầu cùng đoạn giữa ván AI đấu AI, 576×928, 781.358 tam giác ở khung đầu. Chromium headless yêu cầu ANGLE GL tự lùi sang SwiftShader. Chromium X11 trong Xvfb xác nhận Mesa llvmpipe LLVM 19. Tổng thời gian gọi renderAt gồm khung biên dịch shader đầu là 49,493 và 32,867 giây. SSIM 0,982842 sau nén H.264. Có tranh chấp CPU với phép khảo sát đang chạy nên chưa tính hệ số. Không tắt bóng, MSAA hoặc hạ chất lượng JPEG.
- V6 kiểm tên trước khi dựng và đối chiếu lại SHA của bản giao. Khi OCR lỗi hoặc ASR rỗng, chặn giao và vô hiệu hóa PASS trước. Cắt SRT và mốc OCR theo đoạn. Đối chiếu danh sách quân di chuyển, quân bị bắt và hit_frame, chặn thiếu, trùng hoặc lệch quá một khung. FFmpeg tạo ảnh toàn khung và dải đầu phóng 2 lần trong cùng lần giải mã. Kiểm tra thực tế Tesseract vie trên hai ảnh từ cùng khung đã chạy được.
- 25 kiểm thử đạt trong klib/test_namegate.py và klib/test_perf_gates.py. Chưa kết luận hiệu năng toàn tập, quyền phát hành, chất lượng tiếng hay tiêu chí hình ảnh V6. Các mốc sau ghi riêng thời gian dựng mới và tái sử dụng.

## P02 · Các đoạn độc lập và khôi phục sau lỗi

[Đo P02](v6/evidence/performance/P02.json). Giữ nguyên thông số x264, CRF, lịch sử luật, mạng Fairy và giọng. Cả V5 và V6 đọc quota CPU và bộ nhớ cgroup v2. Mỗi đoạn chỉ có biên bản .done sau khi giải mã đúng số khung, PTS, fps và kích thước. Mỗi lần dùng lại đều băm SHA-256 của MP4. Thiếu, sai hoặc hỏng thì dựng lại đoạn đó. Tệp tạm cùng hệ thống được đổi tên sau khi đóng. Có khóa theo thư mục, không ghép lẫn hai lượt đang chạy. Mã XQ chưa niêm phong được tra lại bằng token riêng, chủ sở hữu và tên tập. Đổi chủ hoặc đã niêm phong sẽ cần mã mới. Không dùng đoạn đã gắn một mã cho mã khác.

- Trình dựng V5 chia theo biên cảnh. Phụ đề, bàn và nhân vật dùng số khung tuyệt đối. Tái dùng WAV đã kiểm và bản phối khi hàm phối, timeline, FFmpeg, phiên bản thư viện và băm từng WAV khớp. Kiểm tra lại kịch bản và nguồn. VieNeu chỉ khởi tạo khi thiếu câu hợp lệ. S02 có 9 câu, kiểm trên cùng CPU và kho WAV, đo 2,416 → 0,419 giây (5,76×), đỉnh RSS 462.056 → 46.524 KiB. Đây là thời gian gọi lại TTS có WAV. Số đo có tải dựng nền.
- Phân tích cProfile trên rapid/first cho 865 lần gọi sinh nước hợp lệ, phần pyffish chiếm 1,919 giây CPU trong lần khảo sát. Bổ sung bộ nhớ đệm có giới hạn cho danh sách nước theo biến thể và FEN đầy đủ. Trả danh sách mới để tránh thay đổi dữ liệu. Mọi lần kiểm vẫn đọc seal, đối chiếu lệnh và kết quả UCI, đi lại ván và xét lịch sử lặp riêng.
- V6 giữ scene Three.js, model, texture, sân và shader trong mỗi trình duyệt qua nhiều đoạn. Cùng một lượt gọi lấy ảnh và thống kê, ghi riêng từng MP4. Thông số tam giác lấy từ khung đã vẽ thay vì số 12 lúc khởi tạo. Cache gồm tập, mã JS/HTML, Three, trình duyệt, Node, FFmpeg, backend và CRF. Thay đổi nguyên tập 3D sẽ vô hiệu hóa lớp chiến trường. Sửa riêng lời hoặc phụ đề mà hình 3D không đổi thì giữ lại lớp này.
- Ghép V6 tra đúng PTS, giữ nguyên bàn 2D, nhãn, phụ đề và hit_frame. Tiến trình cha kiểm nguồn và truyền dữ liệu máy cho các thợ ghép. Bảng AI đấu AI dùng điểm máy trước nước đi và chỉ hiện sau khi hạ quân. Bảng danh trận giữ thang điểm sau lượt. Âm thanh chạy đồng thời và có băm riêng. Vùng thay đổi 3D có biên đệm qua hai lần nội suy XQW1. Khắc phục sai pixel ở biên crop bằng cách tăng vùng đọc từ 640×1000 lên 680×1040. Kiểm khớp từng pixel với thuật toán gốc trên ảnh ngẫu nhiên ngang, dọc và ảnh động.
- Sửa DTS ở đoạn chỉ một khung, xác nhận 140 khung đúng PTS 30 fps. Lớp 3D trung gian của FFmpeg 7 có thể là yuvj420p vì ảnh JPEG full range. Giữ kiểm yuv420p ở bản ghép cuối. Thử làm hỏng đoạn 2 trong 2 đoạn của PV01 ở khung 31000–31005. Mesa, một lõi, dựng 6 khung mất 12,278 giây, phục hồi một đoạn mất 9,759 giây, SHA trùng. Đã ghép thật 6 khung 1920×1080 hai lần với 2/2 đoạn tái sử dụng ở lần sau.
- Hồi quy V3 đạt 152 lượt, 153 thế, 8 nhánh và danh trận 33 lượt. 96 ca pytest đạt, 2 ca thiếu dữ liệu đã chạy bổ sung đạt sau khi khôi phục timeline A và nhật ký c01b. Chờ bảng so sánh đủ bốn mẫu và kiểm cổng bản dựng sau.

### Cách chạy

Chạy tại gốc repo trong môi trường V5 có PyAV, Pillow, SciPy, pyffish, openpyxl, FFmpeg, font Noto. V6 cần Node, Playwright, Chromium và `npm ci --prefix v6/web --ignore-scripts --no-audit --no-fund`. Cài Tesseract vie và faster-whisper với base/small. Biến `XQ_WHISPER_DIR` tùy chọn chỉ thư mục chứa hai thư mục model `base`, `small` để chạy ngoại tuyến. Dùng cấu hình riêng theo COPYRIGHT-GUARD.md cho phim thực tế.

```bash
export OPENBLAS_NUM_THREADS=1
python -m klib.regression
python -m pytest -q klib
python -m v6.make TH01 --from 5989 --to 8095 --tag TH01_test
python -m v6.perf_matrix
```

Mặc định dùng SwiftShader. Có thể đặt `CHROMIUM=/usr/bin/chromium`. Để thử Mesa, đặt `XQ_CPU_RENDERER=llvmpipe LP_NUM_THREADS=1` và chạy lệnh V6 bằng `xvfb-run -a` trong Xvfb riêng. Chương trình từ chối renderer sai hoặc mất MSAA. Khi gián đoạn, giữ cache và chạy lại cùng lệnh. Tránh dùng chung tên đầu ra với tập đã niêm phong. Không thay đổi cờ duyệt lịch sử.

Đo riêng bằng `PYTHONPATH=. python v6/benchmark_cpu.py short after --parallel` và `python -m v6.benchmark_resume short after`. Thay short bằng 15, 75 hoặc full. Với bản gốc, giải nén `git archive 8511c8c` vào cache/perf/reference, chạy từ thư mục hiện tại `PYTHONPATH=cache/perf/reference python v6/benchmark_cpu.py short before`. Dùng các timeline, plan, WAV PV01 và S02 của CP13 cùng rapid/first và first-deep. Mỗi thư mục benchmark tạo sổ thử nghiệm riêng với danh tính giả. Không dùng MP4 trong cache làm bản giao. Kiểm bằng `python -m v6.verify_cpu short after` và `python -m klib.namegate post cache/perf/after/short/S02.mp4`.
