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

## P03 · Đối chứng V5 đủ bốn độ dài

[Mốc đo và SHA-256](v6/evidence/performance/P03.json). So CP13 với P02 trên cùng máy và phiên bản thư viện. Đầu vào gồm kỳ phổ AI đấu AI rapid/first 10+5, timeline CP13 và WAV cố định. Mẫu ngang là PV01, hai đoạn ngắn lấy từ đầu tập. Mẫu dọc là S02. Hai lượt dùng cùng giá trị gói XQW1 thử nghiệm trong sổ tách biệt. H.264 BT.709, 30 fps, AAC 48 kHz. Mỗi ô thời gian tính bằng giây.

| Mẫu | Khung | Hình trước → sau | Tổng trước → sau | Hệ số tổng | Ghép lại hình | SSIM |
|---|---:|---:|---:|---:|---:|---:|
| 15 giây | 450 | 11,468 → 8,420 | 31,969 → 19,830 | 1,61× | 0,260 | 0,996513 |
| 75 giây | 2.250 | 61,482 → 30,045 | 82,162 → 44,607 | 1,84× | 0,459 | 0,997204 |
| Dọc 43,27 giây | 1.298 | 40,285 → 22,527 | 55,868 → 31,792 | 1,76× | 0,196 | 0,998407 |
| Tập 18 phút 21,8 giây | 33.054 | 990,223 → 383,595 | 1.039,845 → 424,906 | 2,45× | 6,497 | 0,996442 |

- Tổng gồm kiểm kịch bản, nguồn và biến, dựng từ cache hình trống, nối, ghép AAC, giải mã XQW1, lập SHA và 12 dHash. Ghép lại hình chỉ đo đọc, băm và nối các đoạn đã xác minh, SHA trùng với bản hình dựng mới. Mỗi cấu hình đo một lượt. Có một số kiểm thử nhẹ cùng lúc với bản nền dài. Chưa có khoảng tin cậy. Hệ số không áp dụng cho khâu thi đấu, tạo WAV, lớp 3D, videoqa hay nhận dạng giọng và OCR sau dựng.
- CPU tập dài theo getrusage tăng từ 1.369,35 lên 1.562,21 giây CPU cộng cha và con. Lượt sau dùng trung bình 3,68 trên 4 lõi. Đỉnh RSS tiến trình con 920.680 KiB, không phải tổng RAM của nhóm. Số khối ghi hệ thống cộng cha và con từ 1.787.016 lên 2.752.872 do lưu thêm đoạn. Đọc vật lý ít vì dữ liệu nóng trong page cache. FFmpeg ghép AAC chiếm 29,815 giây. Tỷ lệ sử dụng CPU cao và thời gian ghi thêm giải thích giới hạn khi tăng số tiến trình.
- Đã kiểm lại 276 nửa nước, 12 điểm phân tích, 24 lượt trong biến và 12 lần trở về. Theo nhật ký ván đã có, máy tìm 1.155.949.725 nodes trong 2.492,065 giây. Giữ nguyên kết quả tìm kiếm. Đo riêng một câu VieNeu tạo mới 7,102 → 5,498 giây, WAV trùng SHA. Kết quả một câu chưa đại diện cho cả tập.
- Đối chiếu SSIM trên toàn bộ khung. Các điểm chia GOP thay đổi ảnh nén. Từng cặp AAC trùng SHA khi tách ra ADTS. Tập dài sau tối ưu có 924 mẫu bàn, 256 dòng SRT, sai lệch PCM lớn nhất 0 ms, tương quan thấp nhất 0,9856. Cần con người nghe phát âm và xem chữ, chuyển động trên điện thoại trước khi duyệt. Không công bố các tệp thử.
- Sửa AVExpr từ chuỗi cộng thành cây cân bằng vì FFmpeg từ chối biểu thức chọn 465 mốc OCR. Ca hồi quy chọn đúng 500/500 khung mục tiêu. Cổng sau dựng kiểm lại SHA video và các tệp chữ, timeline, SEO, ảnh bìa hiện có. Thay phụ đề hoặc thêm ảnh sau kiểm làm mất hiệu lực báo cáo mới. Khóa V6 từ lúc tạo tập, chặn timeline bị sửa khi dựng và lỗi phân tích âm thanh.
- Chạy lại bằng `python -m v6.compare_cpu full after` và `python -m v6.perf_report` sau khi đủ báo cáo và mẫu đo. Cần giữ các bản ghi TTS thử nghiệm trong cache/perf/tts-probe để tổng hợp phép đo một câu.
- Cả 8 lần hậu kiểm đạt. Hai bản dài đều kiểm 465 khung OCR, 230 đoạn lời với SHA văn bản nhận dạng trùng nhau. Mất 371,3 và 440,3 giây cho cổng tên MC bằng cùng mã hậu kiểm đã sửa. Có chạy kiểm thử hồi quy ưu tiên thấp trong lần sau. Thời lượng hai lần hậu kiểm này không đo khác biệt giữa mã cũ và mới. 100 kiểm thử và 2 ca con qua, hồi quy V3 đúng 152/153, 33/34 và 8 nhánh.

## P04 · Mẫu ngắn và xác minh dấu

[Đo P04](v6/evidence/performance/P04.json). So lại nền CP13 với hai vòng chỉnh trên cùng máy. Lượt giữa dùng cân bằng nhóm cảnh, khởi động tiến trình trước lúc kiểm biên bản nhưng chỉ gửi việc sau khi kiểm thành công. FFmpeg lấy chung 15 mốc giải mã và 12 mốc dHash, giữ các mốc trùng trong từng nhóm. Chỉ áp dụng cho master CFR 30 fps tối đa 2.250 khung, bắt đầu từ PTS 0. Kiểm riêng 37 khung tổng hợp và ba bản thật thấy ảnh trùng phương pháp cũ. Lượt tiếp theo thêm bộ nhớ đệm chuyển thế theo biến thể, FEN đủ bộ đếm và nước đã kiểm. Ngưỡng khoảng cách chỉnh sửa 1 của cổng tên được tính tuyến tính, đã đối chứng toàn bộ 14.641 cặp chuỗi ngắn. Bàn dọc chỉ phóng lại khi còn chuyển động, đưa mảng RGB trực tiếp vào PyAV.

| Độ dài | CP13 | P03 | Lượt giữa | P04 | Hệ số P04 |
|---|---:|---:|---:|---:|---:|
| 15 giây | 31,969 | 19,830 | 16,778 | 13,457 | 2,38× |
| Short 43,27 giây | 55,868 | 31,792 | 28,783 | 26,461 | 2,11× |
| 75 giây | 82,162 | 44,607 | 44,806 | 46,468 | 1,77× |

Đơn vị giây, từ kiểm đầu vào đến niêm phong thử nghiệm. Các phép đo xuất phát từ cache hình trống. Với 75 giây, bốn nhóm hết 27,69–28,70 giây mỗi nhóm trước bước ghép. Thời gian hình tăng lên 32,181 giây so với 30,045 ở P03, kiểm dấu cũng mất 5,893 giây. Chưa đạt 2× cho mẫu này. Chạy tổng hợp bằng `python -m v6.perf_report P04` với các thư mục fast và next. 20 ca kiểm thử tập trung đã đạt.

Sáu bản ngắn của hai vòng đều qua hậu kiểm MC, XQW1 thử nghiệm, mốc thời gian và đối chiếu bàn. AAC từng cặp trùng SHA. SSIM lượt cuối theo thứ tự trong bảng là 0,996513, 0,997983 và 0,997411. Thay đổi ở lần này chưa đo lại trên bản dài.

## P05 · Chiến trường 3D, ghép và kiểm lại V6

[Đo P05](v6/evidence/performance/P05.json). Chromium 156 trên CPU, SwiftShader của CP13 đối chiếu Mesa llvmpipe LLVM 19 trong Xvfb. Mỗi cặp dùng đúng một episode với cùng SHA-256. Cùng chất lượng JPEG 0,94 và H.264 CRF 14 của lớp trung gian, không đổi mức chi tiết, bóng, hình học, kịch bản, thời điểm hoặc tốc độ khung. Mesa có MSAA 4 mẫu. Số đo lớp 3D CP13 dừng trước lệnh nối stream, bản mới gồm nối, kiểm SHA và giải mã. Chỉ dùng số P05 cho hai đoạn đã thử.

| Đoạn 3D | Khung | Trước (s) | Sau (s) | Dùng lại (s) | SSIM toàn đoạn |
|---|---:|---:|---:|---:|---:|
| PV02 giữa ván, 576×928 | 450 | 774,2 | 175,279 | 2,120 | 0,979405 |
| PV01 cuối ván, 560×912 | 2.250 | 2.583,6 | 607,796 | 2,187 | 0,983923 |

- Mẫu 75 giây cho thấy mức tăng 4,25× ở bước dựng 3D với bốn CPU. Bản nền 15 giây có tải khảo sát khác nên chỉ ghi thời gian. Bản mới chia 4 và 12 đoạn, tùy hạn mức máy, ưu tiên cân bằng đợt cuối và giữ mức tối đa 240 khung. Khi chỉ đổi --jobs, biên đoạn mặc định không đổi trên cùng máy. Mỗi trình duyệt giữ scene qua ba đoạn trong mẫu 75 giây. Kiểm lại 12/12 đoạn từ cache không phải mở lại cảnh. Băm thêm thư viện Mesa và LLVM nhận diện được trên Linux.
- Lấy mẫu /proc và cgroup v2 mỗi 4 giây trong lượt 75 giây. CPU trung bình 3,995 → 3,652 lõi, đỉnh bộ nhớ ẩn danh 2.796,1 → 2.681,7 MiB. CPU ước lượng theo tiến trình Chromium 10.094,3 → 2.055,1 giây, FFmpeg 87,4 → 72,9 giây. Các tiến trình ngắn hơn khoảng lấy mẫu có thể bị bỏ sót. Đọc khối 6,6 → 3,7 MiB, ghi 111,2 → 115,1 MiB. Cgroup gồm cả hoạt động khác của máy. Một nhóm kiểm thử chạy ưu tiên thấp trong phần đầu bản nền 75 giây. Cả hai lượt không chạy đồng thời với phép đo dựng khác.
- Mỗi khung trong 2.700 cặp khớp thời gian, góc máy, cảnh, số quân bị ẩn, số tam giác và số lệnh vẽ. Đỉnh 807.374 và 492.218 tam giác. Ảnh nén giữa hai backend có sai khác. Đã xem cặp khung 8,7 giây trong mẫu đầu, còn cần người duyệt thẩm mỹ. Điều tra HTTP 404 khi thử Mesa xác định chỉ thiếu /favicon.ico. Khai báo biểu tượng trống trong HTML, thử lại hết lỗi và tệp probe không đổi. Thay HTML làm khóa cache đổi cho lần dựng tiếp theo.
- Bản ghép 75 giây dùng PV01 khung 30.804 đến trước 33.054, AI đấu AI. Bản CP13 chỉ có bảng danh trận nên cả hai dùng cùng bộ cung cấp dữ liệu bảng AI đã đối chiếu log máy. So sánh bộ ghép trên hai lớp 3D tương ứng. Không tách riêng ảnh hưởng của khác biệt điểm ảnh đầu vào. Có một lần kiểm biểu tượng và kiểm thử ưu tiên thấp trong thời gian ghép nền. Dùng watermark thử nghiệm, tắt xuất thêm bản xem trước 720p trong cả hai lượt đo.
- Mở rộng cổng V6 để so đúng SRT, kiểm khung va chạm và mẫu bàn theo 90 ô, giải mã toàn bộ hình và tiếng, đối chiếu SHA media với XQW1 trước khi cho phép giao. Chuẩn hóa mốc ở cảnh cắt dở. Khi bàn V5 đã đứng, chỉ tính lại XQW1 ở hai vùng nhân vật có chừa biên nội suy. Trường hợp có hiệu ứng phong cách toàn khung vẫn tính toàn ảnh. PNG cho OCR giữ đủ điểm ảnh, giảm công nén. Nhận dạng toàn bộ tiếng có một lõi riêng khi chạy cùng OCR. Không bỏ lớp kiểm tra nào. 34 ca tập trung qua sau khi thêm kiểm SHA và trường hợp lỗi ASR.

### Tái lập phần 3D

Đặt `NODE`, `CHROMIUM`, Playwright và model hậu kiểm như P02. Để đo nền, mã capture.mjs của CP13 chỉ thêm tùy chọn đường dẫn Chromium cài sẵn. Đặt episode tạo bằng `v6.episode.build` vào hai thư mục cache/perf/base và cache/perf/accel, giữ nguyên từng byte. PV02 lấy khung 6000–6449, PV01 lấy 30804–33053. Ví dụ cho bản mới sau khi chuẩn bị episode và chọn Xvfb cục bộ riêng.

```bash
export LP_NUM_THREADS=1 XQ_CPU_RENDERER=llvmpipe
xvfb-run -a python -m v6.render.render cache/perf/accel/75.ep.json --jobs 4
cp cache/perf/accel/75.battle.bench.json cache/perf/accel/75.cold.json
xvfb-run -a python -m v6.render.render cache/perf/accel/75.ep.json --jobs 4
xvfb-run -a node v6/render/capture.mjs probe --episode cache/perf/accel/75.ep.json --out cache/perf/probe75.json
PYTHONPATH=cache/perf/reference python v6/benchmark_composite.py before
PYTHONPATH=. python v6/benchmark_composite.py after
```

Thu tài nguyên ngoài tiến trình bằng `python -m v6.profile_cpu PID --interval 4 >cache/perf/cgroup3d.jsonl`. Ghi clip timeline, SRT và chạy các cổng cho cả hai MP4 thử. Sau kiểm, `python -m v6.perf_3d_report` đối chiếu các lượt đo với mọi tệp liên quan. Mã 3D mặc định vẫn dùng SwiftShader cho môi trường thiếu X11. Để dùng cấu hình nhanh đã đo, áp dụng hai biến trên và `xvfb-run -a python -m v6.make` với tập có hồ sơ hợp lệ. Trình dựng kiểm renderer CPU và MSAA khi khởi tạo.

### Kết quả bản ghép có tiếng

Ghép V6 và niêm phong 277,841 → 140,905 giây (1,97×), trong đó phần hình 248,4 → 109,3 giây (2,27×). Tổng hai thời gian đo 3D và ghép 2.861,441 → 748,701 giây (3,82×) trước hậu kiểm. Cả hai MP4 đạt H.264 BT.709 1920×1080 30 fps và AAC 48 kHz. Mức âm −14,4 LUFS, đỉnh thực −1,6 dBFS, độ lệch 8 ms, SHA luồng AAC trùng, SSIM 0,993753. Cả hai giải mã đủ 2.250 khung, kiểm 53 mẫu bàn, khớp 17/17 mốc của episode kể cả trạng thái đầu đoạn, lệch tối đa 0 khung. Cổng MC đạt với 16 dòng SRT, 57 mốc OCR và 12 đoạn ASR mỗi bản. Đây là thử nghiệm V6 75 giây. Tập dài và Short của bộ đo dùng V5.

## P06 · Đo lại ảnh tĩnh và cổng MC

[Đo P06](v6/evidence/performance/P06.json). Lượt V5 với mã dựng P05. Hai cột tổng từ kiểm đầu vào tới niêm phong, đơn vị giây. Đo cổng MC sau dựng độc lập so với P04 cho mẫu ngắn và P03 cho tập dài, cùng SHA-256 video cho từng cặp. Thời gian P03 có một phần tải kiểm thử ưu tiên thấp. Mỗi cấu hình một lượt.

| Mẫu | CP13 | P06 | Hệ số tổng | MC trước → sau | MC nhanh hơn |
|---|---:|---:|---:|---:|---:|
| 15 giây | 31,969 | 15,774 | 2,03× | 17,2 → 10,9 | 1,58× |
| 75 giây | 82,162 | 41,896 | 1,96× | 42,9 → 28,3 | 1,52× |
| Short 43,27 giây | 55,868 | 24,745 | 2,26× | 26,9 → 20,4 | 1,32× |
| Tập 18 phút 21,8 giây | 1.039,845 | 418,471 | 2,48× | 440,3 → 261,4 | 1,68× |

- Xử lý vùng nhân vật sau lúc bàn đứng cho kết quả trùng SHA cả bốn MP4 với các lượt tính toàn ảnh trước đó. Văn bản nhận dạng trùng SHA và đủ lớp ở mọi cặp. Cổng sau dựng vẫn bắt buộc. P06 giảm chi phí thông qua chạy đồng thời, không dùng báo cáo cũ thay cho phép đo. Các lần ghép lại hình đều trùng SHA. Tập dài tái dùng 78/78 đoạn trong 7,631 giây.
- Mẫu 75 giây đạt 2,29× riêng phần hình nhưng tổng chỉ đạt 1,96×. Ghép và mã hóa AAC còn mất 3,097 giây trên đoạn này và 34,151 giây trên tập dài. Mốc tiếp theo tách AAC ra đo. Chạy `python -m v6.perf_report P06` với thư mục final để tổng hợp.

## P07 · Kết quả V5 với AAC song song

[Đo và SHA-256](v6/evidence/performance/P07.json). Mỗi mẫu bắt đầu từ cache hình và AAC trống. Cùng nguồn PV01 và S02, cấu hình và cách tính như P03. Tất cả số đo là giây, mỗi lượt chỉ chạy một lần trên máy 4 lõi CPU. Hệ số lấy từ kiểm đầu vào đến khi xác nhận watermark thử nghiệm. Cột cổng MC đo thêm sau dựng, ngoài hệ số. Không cộng thời gian thi đấu, thu giọng, phối WAV, phân tích SSIM hay hậu kiểm vào thời gian dựng.

| Mẫu V5 | CP13 | P07 | Hệ số | Ghép lại hình | MC sau dựng | SSIM |
|---|---:|---:|---:|---:|---:|---:|
| 15 giây | 31,969 | 12,324 | 2,59× | 0,244 | 10,0 | 0,996513 |
| 75 giây | 82,162 | 36,785 | 2,23× | 0,363 | 26,9 | 0,997411 |
| Short 43,27 giây | 55,868 | 23,897 | 2,34× | 0,204 | 23,7 | 0,997983 |
| Tập 18 phút 21,8 giây | 1.039,845 | 368,690 | 2,82× | 6,159 | 256,6 | 0,996442 |

- Với từ hai lõi, mã hóa AAC song song từ WAV đã kiểm, lưu theo băm mã nguồn, cấu hình, phiên bản FFmpeg và WAV. Khi sửa WAV hoặc hỏng file âm thanh sẽ mã hóa lại. Máy một lõi vẫn ghép trực tiếp. M4A dùng thang thời gian 48.000 để tránh sai 32 mẫu ở bước trung gian của Short. Khi chép AAC, giữ cả trường bitrate tối đa của esds và btrt. Ca 37 khung với âm thanh có bitrate trung bình dưới 160 kbps đã phát hiện sai khác này.
- Cả bốn MP4 trùng SHA với P06, tách AAC trùng SHA với nền CP13. Không đổi giọng, lời hay chất lượng tìm kiếm. Tập dài dựng mới 78/78 đoạn, ảnh và mã hóa mất 355,629 giây. Ghép sau khi AAC sẵn sàng mất 2,549 giây so với bước ghép kèm mã hóa 34,151 giây ở P06. Chi phí tạo AAC đã nằm trong thời gian chạy đồng thời. Không quy toàn bộ chênh lệch tổng cho một thay đổi vì thời gian CPU dao động.
- Giải mã đủ 33.054 khung tập dài, 924 mẫu bàn, 256 dòng SRT, 465 khung OCR và 230 đoạn ASR. Đối chiếu đủ từng cặp MP4, SHA văn bản nhận dạng và số mốc trùng P06. Độ lệch PCM lớn nhất 0 ms cho cả bốn mẫu. 122 kiểm thử và 2 ca con đạt, V3 giữ nguyên dữ liệu và 8 nhánh. Kiểm theo `python -m v6.perf_report P07` sau khi có bộ mẫu avmux.
- Giới hạn còn lại là CPU vẽ hình, duyệt tay và nhận dạng tiếng cùng hình. Bản 3D V6 chỉ đo đoạn 15 và 75 giây, chưa đo cả tập 18 phút bằng V6. Không suy rộng sang cấu hình khác hoặc quy trình từ thi đấu đến phát hành. Không giao MP4 thử nghiệm làm bản sản xuất.

## P08 · Tích hợp Lâm Dịch Tiên và bản nghe Chiến Quốc

Đã đưa lịch sử đến `2b69455` của nhánh V6 vào nhánh làm việc. Giữ các tệp kịch bản, sổ API và LAM_DICH_TIEN_MASTER_MATRIX.xlsx của nhánh nguồn. Giải quyết xung đột bộ dựng bằng cách đưa dữ liệu bảng điểm, tên nước vừa đi và lớp minh họa vào đúng từng đoạn. Khi thay một clip 3D chỉ vô hiệu hóa các đoạn phủ thời gian đó. Bảng máy giữ điểm qua nhánh biến, chỉ đổi sau khi quân chạm bàn. Tắt tối ưu vùng nhân vật nếu có bảng động hoặc lớp minh họa.

- [Bằng chứng](v6/evidence/performance/P08.json). Dựng lại mẫu 15 giây sau khi ghép hai dòng mã mất 14,611 giây đến niêm phong. 450 khung, 6 mẫu bàn, 4 dòng SRT, 19 mốc OCR, 5 đoạn ASR, 0 ms lệch. Kiểm lại 4/4 đoạn từ cache mất 0,258 giây. Luồng AAC trùng CP13. Giao diện mới thay đổi điểm ảnh, SSIM 0,994198. Vòng này chỉ kiểm khói 15 giây cùng hồi quy 125 ca và 2 ca con. Bảng đủ bốn độ dài ở P07 đo trước tích hợp Lâm Dịch Tiên.
- Nghe thử nhịp chiến quốc cho ván AI đấu AI PV01, lượt 12–17, có một biến hai lượt đã đối chiếu MultiPV rồi về thế thật. Giữ preset nội bộ. Phân tích 58,60%, kể chuyện 31,33%, cao trào 10,06% theo thời lượng cảnh. WAV 48 kHz dài 46,7 giây, 2.241.600 mẫu, −14,1 LUFS, đỉnh −1,9 dBFS. Kiểm kịch bản, phụ đề và 9 đoạn ASR không thấy tên MC. Đã thay câu hô ở giây 21 sau hai lần ASR nhận nhầm. ASR còn có thể nhầm tên nhân vật và thuật ngữ, cần nghe duyệt. Đây là tệp nghe thử, chưa làm video mới từ giọng này.

### Chạy thử giọng cục bộ

Cần PV01.timeline.json, nhật ký rapid/first và first-deep, tài nguyên VieNeu có SHA trong storm.sha256, cùng model ASR ngoại tuyến. Dùng Python của môi trường TTS ở dòng thứ hai.

```bash
python -m klib.chien_quoc --prepare
python -m klib.speech cache/v5/chien_quoc/script.json
python -m klib.chien_quoc
python -m klib.chien_quoc --master
```

Âm thanh và SRT nằm trong cache/v5/chien_quoc. Đặt trường `delivery` bằng `chien_quoc` trên plan phối M khi muốn thử cách dẫn này. Giữ nguyên nhịp mẫu A/B/C có thời gian cố định. Không bật tự động cho các tập đã duyệt.

## P09 · Trống trận, khẩu lệnh và thế cờ cột trái

[Bằng chứng](v6/evidence/performance/P09.json) · [Lời bình AI đấu AI](klib/scripts/vo/chien_quoc.txt)

Bản nghe Chiến Quốc giữ nguyên chín câu và băm SRT của P08. Khi có dấu chấm than sau cụm hô ngắn và đủ khoảng lặng, bộ phối nâng nhẹ cao độ, kéo dài tiếng hô trong khoảng nghỉ và giữ nguyên vị trí câu giảng theo sau. Trống da đánh theo mốc hạ quân, tù và đáp lời, phần nhạc hạ âm khi MC nói. Cách phối riêng này cần bật bằng trường delivery của bản M. Không đổi preset, giọng và nhịp mặc định của các tập cũ.

- Nghe ở giây 5,23 khi MC đặt câu hỏi, giây 20,77 khi Xe đỏ lao xuống và giây 40,53 lúc Pháo đỏ lấy lại Tốt. Biến giả định có hai lượt theo MultiPV và một lần trở về thế thật. Sáu lượt chính đối chiếu với ván PV01.
- Bản nghe dài 46,7 giây, 2.241.600 mẫu mono 48 kHz, −14,1 LUFS, đỉnh −1,8 dBFS. Phân tích 58,60%, kể chuyện 31,33%, cao trào 10,06% theo thời lượng cảnh. Kiểm tên MC trên kịch bản, SRT và chín đoạn nhận dạng đều sạch. Cần người duyệt thanh điệu, tên quân, độ hùng hồn và cân bằng hiệu ứng trước khi dùng vào phim.
- Đồng bộ với V6 đến `11e188f`. Trình dựng lấy đoạn 3D liền trước khi cần giữ hình trong lúc giảng. Thử hai clip trên 50 khung, thay clip đầu làm mất hiệu lực đúng ba trong năm đoạn, giữ hai đoạn sau. Đối chiếu va chạm bằng cùng hàm kiểm mốc của V6.
- 128 kiểm thử và 2 ca con đạt. Hồi quy V3 đạt 152/153, 33/34, 8 điểm rẽ và 4 sheet. P09 chỉ kiểm phần âm thanh và hồi quy mã. Số đo dựng dài V5 thuộc P07. Chưa đo lại cả tập 3D V6 hoặc xuất video mới với giọng này.

## P10 · Tăng tốc dựng tập dài, giữ nguyên hình và tiếng

Nhánh `claude/charming-thompson-ggiotd` từ `6047906`. Đo trên TH21 (21 phút, 70 nửa nước, 37.693 khung), máy 4 nhân, XQ_NO_API=1 nên không tốn API. Chạy lần lượt từ đầu đến cuối hết 66,7 phút: prep 169 giây, tiếng 304, timeline 87, 3D 1.358, ghép hình 1.053, videoqa 100, master 189, cổng tên MC 459, bản 720p 286.

- **Ghép hình** ([klib/text_cache.py](klib/text_cache.py)). Đo một đoạn 427 khung: FreeType vẽ chữ 3.202 lần nhưng chỉ có 116 dòng khác nhau, tức 96% là vẽ lại dòng cũ (bảng máy chấm, nhãn Đỏ/Đen, phụ đề). Bộ nhớ nét chữ dùng lại mặt nạ đã vẽ khi trùng phông, chữ và mọi tham số. Bỏ qua chế độ RGBA vì Pillow tô thẳng vào mặt nạ đó. Tổng thời gian các tiến trình ghép hình giảm từ 3.935 xuống 3.381 giây (−14%).
- **Bước cuối** ([klib/finish.py](klib/finish.py)). Trước đây bốn bước chạy lần lượt dù videoqa và master gần như chỉ dùng một nhân. Nay chạy videoqa song song với master, rồi cổng tên MC (4 luồng: ASR 1, OCR 3) song song với bản 720p. Bản master chỉ mang tên `<mã>_master.mp4` khi videoqa đạt, vì `klib.ldt run` thấy tệp này thì bỏ qua bước dựng. Bản 720p chỉ mang tên thật khi cổng tên MC PASS. Lệnh, tham số và chuẩn của từng bước giữ nguyên. Bước cuối giảm từ 1.034 xuống 568 giây.
- **Kiểm hình và tiếng.** Dựng lại toàn bộ hình TH21 với cùng mã XQW1: 37.693/37.693 khung có framemd5 trùng bản cũ. Bản master và bản 720p trùng từng byte với bản cũ. Cổng tên MC PASS đủ lớp, băm lời nhận dạng `b9c4189e54963781` như bản cũ, 246 đoạn. Intro kênh vẫn khóa SHA-256 trong klib/brand_intro.py, không đổi.
- Ước tính cả tập còn khoảng 56,5 phút (−15%), tính bằng cộng các bước đã đo, chưa chạy lại liền một mạch. Chưa đổi 3D (1.358 giây, 91% là vẽ khung trên SwiftShader; dùng lại trình duyệt giữa các đoạn không nhanh hơn). Chưa song song hóa prep vì bản ghi máy có log, pid và seal.
- 9 kiểm thử mới trong klib/test_text_cache.py và klib/test_finish.py. Toàn bộ: 358 đạt, 1 bỏ qua. test_storm.py ở gốc repo lỗi sẵn từ trước vì thiếu out/AI.json, không liên quan thay đổi này.
