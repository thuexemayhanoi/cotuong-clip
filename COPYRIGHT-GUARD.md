# COPYRIGHT-GUARD V1 • Watermark pixel XQW1

Áp dụng cho **video tự sản xuất hoặc được cấp quyền đánh dấu**. Đây là dấu bản quyền thực nghiệm, không phải hệ thống Content ID/C2PA và không phải chứng minh pháp lý độc lập.

## Kích hoạt một lần

Repo công khai. Đặt cấu hình do chủ sở hữu cung cấp tại thư mục gốc (đã gitignore), ví dụ cấu trúc:

```json
{"owner":"Tên chủ sở hữu (UTF-8 tối đa 32 byte)","phone":"0000000000"}
```

Tên file `copyright-owner.local.json`. Không dùng số điện thoại mẫu cho phim thật. Có thể trỏ `XQ_COPYRIGHT_CONFIG` đến cấu hình riêng ngoài repo. Điện thoại nhúng có thể được người có decoder đọc: không phải thông tin bí mật trong chính video, dù không hiển thị trực quan.

Registry SQLite mặc định `out/copyright/registry.sqlite3`. **Phải duy trì cùng một registry qua mọi máy/runner/phiên** (đường dẫn qua `XQ_COPYRIGHT_REGISTRY`); dùng một worker cấp số duy nhất, sao lưu registry an toàn cùng MP4, kịch bản, chứng cứ nguồn và thời điểm đăng. Không tạo SQLite mới trên từng CI runner: mã có thể trùng. Số tăng tự động XQ-00000001, XQ-00000002… Mỗi lần dựng cấp số mới; lỗi có thể bỏ số nhưng không tái sử dụng. Không commit registry/cấu hình/sidecar lên GitHub. Mã video cũ nếu đã cấp không được gán lại.

## Dựng và kiểm
- V5: `python -m klib.studio out/v5/PV01.json` hoặc Autopilot. Watermark được nhúng tại frame RGB trước encode; không thay nhạc/giọng/lời hoặc kỳ phổ. Chỉ nâng MP4 ra đường dẫn cuối khi giải mã đúng danh tính. Preview không được cấp mã. Thiếu config sẽ dừng trước render thật.
- Shorts đố thế cờ từ skill xiangqi-puzzle-shorts: tự nhúng khi dựng từ ảnh tĩnh trước encode, kiểm giải mã trước khi xuất MP4.
- Các pipeline cũ ngoài V5/Shorts đố thế cờ và MP4 đã có: tạo một **bản sao mới** (chỉ hỗ trợ CFR, bắt đầu timestamp 0). Không sửa clip gốc hoặc bản đã đăng:
  `python -m klib.copyright_guard mark old.mp4 out/marked.mp4`
  Kiểm QA video/âm thanh lại trên bản mới trước phát hành. Không tự đăng.
- Kiểm tra file nghi ngờ:
  `python -m klib.copyright_guard decode suspect.mp4`
- Đối chiếu hồ sơ nội bộ:
  `python -m klib.copyright_guard compare suspect.mp4`
  `python -m klib.copyright_guard lookup XQ-00000001`
  AI agent có thể chạy các lệnh này và đọc JSON; ChatGPT/Claude/YouTube không mặc nhiên hiểu XQW1.

Mã nhúng chứa magic/version, tên UTF-8, số ĐT 10 chữ số, ID 32-bit và CRC32, đi vào độ sáng theo lưới chuẩn hóa, lượng tử hóa hệ số mẫu cosin, xáo thứ tự và lặp theo không gian/thời gian. Đây là tín hiệu pixel, không dựa vào metadata MP4. Mỗi đầu ra đã xác nhận có sidecar .copyright.json chứa ID, chủ sở hữu, số ĐT, SHA-256, thời gian UTC và dHash của các frame mẫu. `compare` cho biết khớp thông tin, SHA và độ tương đồng dHash trên frame cùng vị trí (không đáng tin nếu clip bị cắt/đổi timeline). Nếu không giải mã được, không được kết luận video không thuộc chủ sở hữu hay bị trộm.

## QA và giới hạn
`OPENBLAS_NUM_THREADS=1 python -m unittest klib.test_copyright_guard -v`

Fixture tổng hợp giống bàn cờ dọc/ngang: H.264 CRF19, tiếp tục scale 50% + H.264 CRF28; kiểm payload/CRC khớp, PSNR frame RGB trước encode >40 dB, từ chối clip sạch. Kiểm ledger tăng số, giữ nguyên nguồn, chặn ghi đè. Kết quả không đại diện cho mọi video hoặc mọi encoder. Dấu có thể thấy ở một số vùng phẳng khi soi kỹ, có thể mất khi crop, xoay, đổi tỉ lệ khung hình, encode quá mạnh, sửa bằng AI hoặc tấn công có chủ ý. Chưa có kiểm thử tải lên/tải về YouTube (VP9/AV1), chưa QA mắt với tất cả phong cách phim trường. Chạy QA thực clip trước khi dùng đại trà; không cam kết 100% chống xóa. Thuật toán và CRC công khai, không phải chữ ký số chống giả mạo. Giữ MP4 gốc, nhật ký thời gian phát hành, registry và nguồn kịch bản độc lập; watermark và dHash chỉ hỗ trợ đối chiếu, không tự động khiếu nại.

Không dùng thuật toán để khai nhận nội dung của người khác. Nếu cần chống giả mạo mạnh, nâng cấp bằng chữ ký số có khóa riêng và hồ sơ timestamp độc lập. 
