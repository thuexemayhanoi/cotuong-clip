# V7 · Hán Sở — CP07

Nhánh 3D tiếp tục từ LDT CP09 và V7 CP03. Giữ lệnh V6 và phương án atlas ngoại tuyến `node v7/bake.mjs` của CP03. Bản dựng cận cảnh dùng cùng Three.js và 14 bộ xương với tùy chọn `cinema`, lấy mẫu trực tiếp ở 560 × 912. Không dùng atlas 160 px khi quay cận.

## Chọn phiên bản

- CP05 `3935a24` có hai bản LD01 và bản đối chứng bảy pha. CP06 áp dụng trước cho reel. Cùng một đường dựng, cùng lời và nhịp. Bật lớp cận cảnh bằng `XQ_CLOSEUP=1` khi chạy capture cho LD01 hoặc v7.layer, hoặc đặt `XQ_CLOSEUP=0` để so với bản cũ. Từ CP07, mặc định bật cận cảnh cho reel, LD01 và lớp trái phim dài; dùng `XQ_CLOSEUP=0` để tắt riêng chế độ cận. So đúng CP06 thì dùng commit `184b922`. Dùng cùng giá trị khi tạo gallery và clip. Tạo cache riêng nếu cần giữ cả hai lần thử.
- Ở chế độ cận cảnh, bộ dựng thêm chi tiết vào mesh trước khi gắn bộ xương. Phép tính tầm với dùng đúng tư thế ở khung chạm. Chênh lệch lớn hơn biên bước chân được bù bằng khoảng cách dàn cảnh. `anchor_error` là khoảng cách giữa đầu vũ khí và điểm đỡ quy ước trong hệ tọa độ 3D. Điểm đỡ chưa phải phép phát hiện va chạm tam giác. `nearest_heads_px` là khoảng cách chiếu ngắn nhất giữa hai khớp đầu trước khi quân bị bắt mờ dần. Bóng chân chiếu lên mặt đất theo khớp xương.
- Cảnh bảy pha có góc sau vai, góc thấp theo kỵ binh và góc cao bám đạn. Cột 3D chỉ phát lại sau nước thật. Phần âm nhận diện chế độ từ thông tin khung, thêm tiếng đất sỏi và phản xạ ngắn riêng từng kênh. Phép đo stereo so tương quan trái phải, chênh mức hai kênh và tỷ lệ năng lượng tín hiệu hiệu trên tín hiệu tổng.
- Đọc [QA.md](QA.md) để xem ma trận và sai số. Không dùng các mốc đo trong đợt thử thay cho kiểm thử bản dựng mới.

## Nguồn và giới hạn

- LD01 là trọn 39 lượt theo `klib/records/LD01.json`. Reel là 7 trích đoạn độc lập trong LD01, TH01, TH06. Mỗi thế được dựng lại từ đầu ván bằng pyffish. Đường đi, quân bị bắt, quân ngòi và mã quân do `v6.episode.build` đối chiếu.
- Bản sao Git không chứa timeline đã xuất của tập dài. Hai kịch bản thử có Master Timeline riêng, 30 fps, dùng `HIT` của V5. Chỉ hình bên trái phát lại. Dữ liệu bảng phải lấy từ `ld01_facts.txt` hoặc nhật ký UCI CP17, đối chiếu chuỗi nước trước khi hiển thị. Không suy đoán số nước tới bí.
- Cảnh minh họa dùng sân khấu đấu đôi, giữ thứ tự bên đi, ngòi, bên bị bắt. Khoảng cách chiến trường rút gọn để thấy rõ hành động. Vị trí chính xác đọc trên bàn ngọc V5. Nền núi, thành, cờ, mặt nước và bụi là đồ họa thủ tục nhiều lớp, bóng tiếp xúc xấp xỉ. Nhân vật, vũ khí, chuyển động và máy quay dựng 3D. Không thêm dữ kiện lịch sử.
- Âm thanh tổng hợp từ V6 và V7, phối theo khoảng cách trong ảnh, lời từ preset của dự án. Không gọi API. Kiểm quyền trong LICENSE_REGISTER.md trước khi phát hành.

## Dựng thử từ gốc repo

Dùng Python 3.12, phụ thuộc repo, OpenCV, PyAV, VieNeu và bộ trọng số đã kiểm SHA theo `klib/setup-voice.sh`, Node 24, Playwright, Chromium, ffmpeg, Noto Sans và CJK. Cổng sau dựng cần tesseract vie, faster-whisper base và small nếu có nghi vấn. Có thể dùng XQ_WHISPER_DIR cho mô hình cục bộ. Không đưa cache vào Git.

```sh
npm ci --prefix v6/web
npm install --prefix cache playwright
export NODE_PATH="$PWD/cache/node_modules" CHROMIUM=/usr/bin/chromium
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m v7.plan
for t in reel ld01; do
  python -m klib.speech cache/v7/$t/plan.json
done
python -m v7.plan --timed
for t in reel ld01; do
  node v7/capture.mjs "$t" full
  python -m v7.compose "$t"
done
for f in cache/v7/reel/reel-review.mp4 cache/v7/ld01/{ld01,iphone}-review.mp4; do
  python -m klib.namegate post "$f" --threads 4 && python -m v7.qa "$f" || exit 1
done
```

Để kiểm nhanh, dùng `node v7/capture.mjs reel probe` lấy các mốc chính và phát lại (tối đa 13 khung mỗi cảnh). Hai đối số sau `full` là chỉ số cảnh đầu và cuối (không gồm cuối). Chạy lại lệnh capture sau gián đoạn để so SHA từng JPEG, trạng thái chuyển động và phiên bản dựng. Ghi tiến độ sau mỗi 24 khung vào frames.json.pending. Chỉ đổi sang frames.json khi đã đủ cảnh. Tệp cuối được đổi tên nguyên tử. Không chạy hai tiến trình ghi vào cùng một cảnh. `--follow` khi ghép dành cho thư mục mới đang dựng, đợi tối đa 300 giây mỗi cảnh.

Lệnh kiểm thử CP06 từ gốc kho với Bash

```sh
node --test v7/*.test.mjs
python -m pytest -q -rs v7 klib/test_{copyright_guard,namegate,seopack,longform,audio_mux,perf_gates,mix,render_cache,history,referee,noname,uci}.py
```

Cần xem lại hình, nghe trực tiếp AAC và duyệt mọi cảnh camera_review. Các phép đo không thay thế đánh giá nghệ thuật.

## XQW1

Tệp trong cache là bản xem thử nội bộ. Để cấp mã, cần đúng cấu hình và sổ đang sử dụng theo COPYRIGHT-GUARD.md. Không tạo sổ khác. Đặt XQ_COPYRIGHT_CONFIG và XQ_COPYRIGHT_REGISTRY tới đường dẫn riêng. Với mỗi tên `reel`, `ld01`, `iphone`, chạy `python -m v7.compose TÊN --seal` một lần. Lệnh kiểm cổng tên, đánh dấu vào MP4 mới, kiểm giải mã, tạo hồ sơ riêng rồi chạy lại cổng tên và đo âm lượng. Chạy `python -m v7.qa out/v7/TÊN.mp4` và duyệt bản đã đánh dấu trước khi bàn giao. Không đăng tự động.

## Dùng với tập LDT đã có Master Timeline

`python -m v7.layer LD01` đọc hai tệp kế hoạch và timeline trong `out/v5`. Lệnh tạo manifest riêng trong `cache/v7/ldt-LD01`, giữ đoạn intro V6, kiểm từng nước thật theo `left_segments` và để nhánh biến cho bàn gốc. Phiên bản này xuất **lớp hình** 504 × 526 của CP09, giữ âm thanh tập cũ. Chỉ dùng `--install` trên một bản dựng mới chưa có manifest, lệnh từ chối ghi đè. Khi dùng manifest này phải giữ nguyên cache chứa clip. Các lệnh dựng cuối, kiểm XQW1 và cổng tên của dự án vẫn áp dụng.

## Tái hiện báo cáo

Sau khi dựng và chạy QA cho cả ba video, tạo bảng nhân vật bằng `node v7/capture.mjs reel gallery`. Để chụp nền đối chiếu, chạy từ gốc repo với cùng môi trường:

```sh
for t in k a b n r c p; do
  node v6/render/capture.mjs still --episode cache/v7/reel/$t.json --t 0.53333334 --out cache/v7/old-$t.jpg
done
python -m v7.report cache/v7/qa.html
```

Điểm chủ quan trong `matrix.json` chỉ dành cho đợt thử mô tả trong báo cáo. Phải duyệt lại nếu thay hình, âm thanh hoặc nguồn.

## CP07 · Nâng chất lượng lớp trái

Giữ CP06 làm nền, bật cận cảnh mặc định ở tất cả đường dựng V7. Máy quay kiểm thêm neo vũ khí, bánh, chân, vòi và đuôi; lớp 504×526 bảo toàn các neo khi cắt, không sửa bàn V5. Đòn thép, kỵ binh, Tượng và Pháo có hiệu ứng khác nhau; đá có vệt theo đường chiếu thực. Phản ứng của bên bị bắt rõ hơn, không mờ trước va chạm. `python -m v7.visual_qa --mode probe` hoặc `--mode full` đối chiếu JPEG, kỳ phổ, neo và thời điểm; cổng này chỉ dành cho khung trái, không thay QA MP4 và cổng bản quyền.

Đọc `QA-CP07.md` trước khi triển khai phim dài. Không tự chuyển nhánh Shorts đang chạy.
