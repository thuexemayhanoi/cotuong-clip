# Hiệu năng CPU • V5 và V6

## P01 · Đo nền và sửa cổng nghiệm thu

Nhánh riêng từ V6 CP13 `8511c8c`. Máy Xeon Platinum 8573C, 5 CPU trong affinity nhưng quota 400000/100000, RAM 16 GiB. Mọi bản thử ở cache riêng. Chỉ dùng sổ XQW1 thử nghiệm cho kiểm thử khi máy thiếu cấu hình chủ sở hữu. Không giao các tệp này để phát hành.

- Engine và bình luận chạy trước bước dựng. Kỳ phổ, seal, log UCI và bằng chứng MultiPV là dữ liệu đầu vào để kiểm lại. Thay đổi trình dựng không cần đánh lại ván. Giữ nguyên sức máy, cấu hình và trọng số. Tái dùng tiếng khi văn bản, preset, tham số đọc và model khớp, kiểm lại WAV và timeline.
- V6 CP13 chia 240 khung mỗi tiến trình Chromium, mỗi đoạn phải tạo lại scene, mô hình, texture và shader. Tệp .done cũ không kiểm SHA, cấu hình hay số khung. Đường dẫn tương đối trong danh sách nối có thể lặp thư mục. Bộ ghép V6 tuần tự vẽ bàn, nhãn và phụ đề, dán lớp 3D, chiếu và cộng mẫu XQW1 trên toàn ảnh, đổi RGB sang YUV và nén. V5 đã gộp phần khung đứng, vẫn nối tiếp từng cảnh. Kiểm tra OCR cũ sinh thêm một tiến trình FFmpeg cho mỗi ảnh.
- Phép thăm dò thực tế [P01](v6/evidence/performance/P01.json) dùng 5 khung đầu cùng đoạn giữa ván AI đấu AI, 576×928, 781.358 tam giác ở khung đầu. Chromium headless yêu cầu ANGLE GL tự lùi sang SwiftShader. Chromium X11 trong Xvfb xác nhận Mesa llvmpipe LLVM 19. Tổng thời gian gọi renderAt gồm khung biên dịch shader đầu là 49,493 và 32,867 giây. SSIM 0,982842 sau nén H.264. Có tranh chấp CPU với phép khảo sát đang chạy nên chưa tính hệ số. Không tắt bóng, MSAA hoặc hạ chất lượng JPEG.
- V6 kiểm tên trước khi dựng và đối chiếu lại SHA của bản giao. Khi OCR lỗi hoặc ASR rỗng, chặn giao và vô hiệu hóa PASS trước. Cắt SRT và mốc OCR theo đoạn. Đối chiếu danh sách quân di chuyển, quân bị bắt và hit_frame, chặn thiếu, trùng hoặc lệch quá một khung. FFmpeg tạo ảnh toàn khung và dải đầu phóng 2 lần trong cùng lần giải mã. Kiểm tra thực tế Tesseract vie trên hai ảnh từ cùng khung đã chạy được.
- 25 kiểm thử đạt trong klib/test_namegate.py và klib/test_perf_gates.py. Chưa kết luận hiệu năng toàn tập, quyền phát hành, chất lượng tiếng hay tiêu chí hình ảnh V6. Các mốc sau ghi riêng thời gian dựng mới và tái sử dụng.
