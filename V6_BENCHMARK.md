# V6 · Benchmark dựng trên CPU

Máy: 4 vCPU Intel Xeon @ 2,10 GHz, không GPU. Chromium headless + SwiftShader (WebGL2 trên CPU), three.js r187, FFmpeg/PyAV.
Đo thật trên mẫu TH01 (Dương Quan Lân – Hồ Vinh Hoa, 1960), không ước đoán.

## Cảnh 3D (khung 560×912)

| Đo | Giá trị | Nguồn |
|---|---|---|
| Tam giác mỗi khung | 0,80–1,06 triệu | `lastStats` của `renderAt` khi chụp ảnh tĩnh |
| Lệnh vẽ mỗi khung | 666–795 | như trên |
| Dựng trang + 32 quân (setup) | 1,1–2,2 s mỗi tiến trình | `bench.setup_s_mean` |
| Thời gian một khung, một tiến trình | 0,49–0,54 s | `s_per_frame_process` |
| 4 tiến trình song song | 3,84 khung/s (mẫu 15 s), 5,99 khung/s (mẫu 70 s) | `fps_wall` |

Chia đoạn 240 khung, mỗi đoạn ghi tệp `.done`; chạy lại lệnh thì đoạn đã xong được bỏ qua (dựng tiếp được sau khi gián đoạn).
Mẫu 15 s chỉ có 2 đoạn nên chỉ dùng 2/4 nhân. Từ 4 đoạn trở lên mới dùng đủ 4 nhân.

## Ngân sách hình học mỗi nguyên mẫu (LOD0 / LOD1 / LOD2)

| Quân | LOD0 | Trần | Ghi chú |
|---|---|---|---|
| Tướng 帥/將 | 14,2k | 22k | |
| Sĩ 仕/士 | 13,3–14,0k | 22k | |
| Tượng 相/象 | 15,3k | 40k | voi + quản tượng |
| Mã 傌/馬 | 18,1k | 30k | ngựa + kỵ sĩ |
| Xe 俥/車 | 30,0k | 40k | thùng xe, 2 ngựa, 2 người |
| Pháo 炮/砲 | 17,5–17,8k | 40k | máy bắn đá + 3 người |
| Tốt 兵/卒 | 10,7–11,2k | 22k | |

LOD1 ≈ 42 %, LOD2 ≈ 23 % số tam giác LOD0 (đổi mức ở khoảng cách 9 và 18).
Hình học dùng chung theo loại/phe/LOD. Mỗi quân có xương và vật liệu riêng (để làm mờ hoặc ẩn từng quân).
Quân nền dùng InstancedMesh.

## Ghép UI + âm thanh + master

| Bước | Mẫu 70 s (2.106 khung) |
|---|---|
| 3D, 4 tiến trình | 351,8 s |
| Ghép UI 1920×1080 + thủy vân XQW1 + x264 CRF 17 | 279,7 s (≈7,5 khung/s, một tiến trình) |
| Trộn SFX + nhạc + giọng, master −14 LUFS, niêm phong, bản 720p | phần còn lại |
| **Tổng** | **672,9 s (11 phút 13 giây) cho 70,2 s video** |

## Ước tính trọn ván TH01

41.509 khung (23 phút video) ≈ 41.509 / 6,0 + 41.509 / 7,5 ≈ 6.900 s 3D + 5.500 s ghép ≈ **3,4 giờ** trên máy này.
Phần ghép UI đang chạy một tiến trình, đây là điểm nghẽn tiếp theo (có thể chia theo đoạn giống phần 3D).

## Các lần dựng mẫu (cùng máy, đo thật)

| Mẫu | Khung | 3D khung/s | 3D (s) | Ghép UI (s) | Tổng (s) | Ghi chú |
|---|---|---|---|---|---|---|
| TH01_s15 (nháp) | 450 | 3,84 | 117,2 | 24,3 | 151,9 | 2 đoạn, không thủy vân |
| TH01_v6_mau70 | 2.106 | 5,99 | 351,8 | 279,7 | 672,9 | vòng 1 |
| TH01_v6_mau75 | 2.240 | 5,81 | 385,3 | 269,8 | 698,5 | vòng 2, thêm phát lại chậm |
| TH01_v6_mau75b (giao) | 2.240 | 5,81 | 385,5 | 297,5 | 763,1 | vòng 3, gồm cổng đồng bộ + tên MC tự động |

Bản giao 74,7 s video mất 12 phút 43 giây trên 4 vCPU (≈10× thời gian thực).
