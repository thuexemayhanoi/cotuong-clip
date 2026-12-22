---
name: van-cac
description: Dựng và kiểm tra một tập cờ tướng thử nghiệm trên CPU.
---
Kiểm tra quyền sử dụng và chuẩn bị môi trường theo README. Chọn arena hoặc classic. Kiểm tra opening, bên đi, tên đối thủ và kết quả. Chạy run.sh với chế độ đã chọn. Đối chiếu ranking.json, PV và timeline. Đọc lại lời có số liệu và diễn biến. Xem đầu, giữa, cuối, nghe toàn bộ trước quyết định phát hành. Khi QA lỗi, giữ log, sửa nguyên nhân rồi dựng lại riêng tập. Không tự đăng.

## V6 · Hán Sở Tranh Hùng (chiến trường 3D + bàn 2D + bảng phải)
Điều kiện: đã có bản V5 được duyệt (`out/v5/<mã>.timeline.json`, `cache/v5/<mã>.wav`), Node 22 và `v6/web/node_modules` (`npm ci` trong `v6/web`), cấu hình chủ sở hữu riêng.
1. Video dài trọn ván để giao: `python -m klib.ldt final <mã>` (tự có INTRO KÊNH, GIÔNG, xem `v7/QA-MO-DAU.md`). `python -m v6.make <mã>` chỉ dựng trọn ván với timeline cũ. Một đoạn: `python -m v6.make <mã> --from <khung> --to <khung> --tag <tên>`. Bản nháp nội bộ thêm `--no-watermark`.
2. Đo đồng bộ: `node v6/render/capture.mjs probe --episode out/v6/<tên>.ep.json --out out/v6/<tên>.probe.json`. Lệch phải ≤1 khung.
3. Cổng tên MC trên bản giao: `python -m klib.namegate post out/v6/<tên>.mp4`. Phải PASS.
4. Vision QA (tối đa 3 vòng, giữ bản điểm cao nhất): `python -m v6.qa out/v6/<tên>.mp4 --episode … --probe … --compose out/v6/<tên>.compose.json --round N`.
5. Sổ theo dõi: `python -m v6.matrix --sample <tên> --qa out/v6/qa/*.json`.
Xem ảnh tĩnh: `node v6/render/capture.mjs still --episode … --t 1,5,9 --out x.jpg`. Ảnh dàn quân: `gallery --out dir`. Chân dung: `portraits --out dir`.
Không đăng, không dựng hàng loạt khi chủ sở hữu chưa duyệt mẫu.
