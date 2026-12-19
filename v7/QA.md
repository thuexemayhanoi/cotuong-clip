# V7 · kiểm tra chiến trường Hán Sở

**Trạng thái: bản dựng thử nội bộ. Chưa nghiệm thu và chưa cấp mã phát hành.** Không dùng API trả phí hay đăng video. Các tệp nguồn nhạy cảm, trọng số, MP4 và registry không nằm trong Git.

## Điểm xuất phát

Đối chiếu 13 nhánh trên origin lúc bắt đầu. Không có tag. Nhánh nâng cấp riêng là `codex/v7-han-so-cinema`.

| Nhánh | SHA đầu nhánh | Vai trò |
|---|---|---|
| claude/v6-han-so-tranh-hung | 9ff680a | LDT CP09 khi bắt đầu, nhãn hai phe, mẫu B |
| codex/ld01-iphone-3d | 9e021d7 | Đã vào V6 qua 2b1dc56 |
| codex/performance-v6-resume | 04722f7 | PERF-P09 đã vào V6 qua 384bb21 |
| codex/v7-cinematic-battle-2d | fb3603b | CP03 atlas, hợp nhất ở f198acd |
| codex/copyright-guard-xqw1 | d6a3a33 | Giữ bộ cấp mã, giải mã, sổ riêng |
| claude/charming-thompson-ggiotd | e43981e | V5 CP21 |
| main | b234f0f | Thông báo bản quyền, không đẩy vào main |

Các nhánh còn lại là V3, KLIB, tích hợp Shorts, kho nguồn cờ thế, bình luận và kiểm tên. Không dùng các nhánh đó thay V6. Trong lúc dựng, nhánh V6 tiến tới CP10 `2598443` (chỉ thay CHECKPOINT.md), đã hợp nhất. CP04 `b48d4c1` đưa vào sân khấu 3D và bộ ghép thử. CP05 tiếp tục sửa nhạc phát lại, đường ghép CP09 và phép đo AAC.

## Phạm vi

- LD01 dùng trọn 39 lượt của Lâm Dịch Tiên và Vương Hạo Nhiên, gồm 8 pha bắt, kết thúc bằng Xe chiếu bí. Không thay kỳ phổ.
- Reel ghép các trích đoạn riêng. Tướng TH06/57, Sĩ TH01/91, Tượng LD01/38, Mã LD01/15, Xe TH01/12, Pháo LD01/35 và Tốt LD01/18.
- Git không lưu bản dựng tập dài cùng cache tiếng. Hai Master Timeline thử dùng lời mới, bộ giọng VieNeu hiện có, 30 fps và HIT=16 của V5. CP09 có đường ghép lớp hình riêng qua `v7.layer`. Đã thử một cảnh 144 khung bằng Left3D, chưa chạy trên cả tập LDT cũ.
- Đối chứng hình V6 dựng lại ở cùng thế, cùng khung, không bật bóng. V7 lấy ảnh đã giải mã từ MP4. Xem bảng tương tác để so bảy pha. Duyệt riêng 14 mẫu, khung ngang 844 px và ảnh thu nhỏ 390 px. Không thử ngoài đời trên iPhone, loa hoặc tai nghe thật.
- Hình 3D chỉ minh họa tương tác. Nền đồ họa nhiều lớp, quân là skinned mesh Three.js. Bàn ngọc vẽ qua `klib.studio.table`. Chỉ số máy ở LD01 đối chiếu kịch bản dữ kiện, TH01 và TH06 lấy log CP17 gồm cả kiểm chuỗi nước, tên mạng, số nút và dấu cận điểm.

## Các vòng sửa

1. Khung V6 có quân nền, đế chồng và cỡ nhân vật nhỏ. Đặt sân đấu cận, bỏ đế riêng khi bật chế độ điện ảnh. Giảm phơi sáng, chỉnh hướng vũ khí và cán thương. Hiện ngòi thật, nhãn phát lại và kết quả.
2. Bản đầu nhảy zoom ngay lúc quân bị bắt mờ hết. Trì hoãn tiến máy đến sau phát lại. Khi không tính cắt sang phát lại, bước nhảy lớn nhất của điểm đầu Tướng giảm từ 60 xuống 25,6 px và Sĩ từ 56 xuống 22,8 px. Đây là phép đo chuyển điểm trên màn hình, không tự chứng minh chuyển động tự nhiên.
3. Nghe thử phát hiện tiếng gió như nhiễu và âm va chạm phát lại lặp. Đã giảm nền, thêm dây gảy, tách xung lực theo từng loại, rồi nghe lại AAC. Mô phỏng tiếng voi và tù và vẫn thiếu độ tự nhiên. Đánh giá nghe qua bản trích mono, không chấm không gian stereo bằng tai.
4. Khung 504 × 526 nhập vào Left3D bị dải đen. Nới vùng lấy nền mà không kéo giãn quân. Thử lấy riêng khung số 16 ra khỏi cache, chạy lại dùng 143/144 ảnh và tái tạo khung thiếu cùng SHA-256 `eabd98196fb5b07ffaf811563f3b359480959930c7e7785fe3c8f58726199375`.
5. Kiểm thử Python đạt 77, bỏ qua 1 ca thiếu ván c01b và gói đo sâu. Hai kiểm thử mốc JS đạt. Ruff đạt. Không thay đổi bất cứ mã kiểm luật hay XQW1 nào.

## Đo trên bản xem thử

| Bản thử | Thời lượng | Khung | Cảnh | Lệch hình tối đa | Trễ AAC tối đa | LUFS | dBTP | OCR | Kiểm ảnh |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bảy pha | 42.0 s | 1260 | 7 | 0 khung | 48 mẫu | -14.0 | -2.1 | 35 | 70 |
| LD01 1080p | 196.8 s | 5904 | 39 | 0 khung | 48 mẫu | -14.0 | -2.2 | 88 | 390 |
| iPhone 720p | 196.8 s | 5904 | 39 | 0 khung | 48 mẫu | -14.0 | -2.2 | 88 | 390 |

Mỗi cảnh kiểm 5 ảnh trong MP4 (đầu, trước va chạm, va chạm, phản ứng, gần cuối), đối chiếu riêng cột trái với JPEG nguồn và bàn với bộ vẽ V5. Kiểm PTS mọi khung. Đo trễ AAC trên hai kênh cộng lại, tương quan chéo với bản phối 48 kHz trong 0,5 giây quanh mốc chạm. 48 mẫu bằng 1 ms. Cổng tên kiểm chữ, lời, OCR và SHA file. Chi tiết từng nước nằm trong thư mục `v7/evidence`.

### SHA-256 bản xem thử

- Bảy pha · `f94bd18fb8f79f27fd8dbc6b017ecdd05e7417278c66b7264cf829f8f2d479c7`
- LD01 1080p · `55e1d42990b9b444c870b0bae5392d9af37913857c146b2005203f4849f196d8`
- iPhone 720p · `485acc0673373ae141c58d30e1a00e94117e51c94d197f10f3c6d0393b860943`

## Ma trận đánh giá và lỗi tồn tại

Điểm đầu là đánh giá của chủ dự án. Điểm sau là nhận định trên mẫu, không phải kết quả nghiệm thu độc lập.

| Hạng mục | V6 | V7 | Mục tiêu | Nhận xét |
|---|---:|---:|---:|---|
| Chiến trường | 6 | 7.5 | 9 | Thành, sông và hai cờ lùi sau nhân vật. Núi và mặt đất vẫn là nền nhiều lớp. Bóng chân chưa bám từng móng. |
| Nhân vật | 5 | 7 | 9 | Nhận ra 14 mẫu bằng giáp, vật cưỡi, đội pháo và màu phe. Gương mặt còn ít biểu cảm. Chân ngựa và tay pháo thủ còn thô. |
| Chuyển động | 5 | 7 | 9 | Có chùng gối, chuyển trọng lượng, xoay bánh xe và đổi hướng của Mã. IK mới áp dụng cho chân người đứng và hướng vũ khí. Chưa chứng minh hết trượt chân. |
| Góc quay | 5 | 7.5 | 9 | Theo quân, chuyển góc khi phát lại, kiểm biên đầu và chân. Đã sửa cú nhảy cỡ cảnh lúc quân bị bắt biến mất. Chưa có góc qua vai chuẩn. |
| Giao chiến | 4 | 7 | 9 | Bảy đòn bắt từ kỳ phổ thật. Có đỡ, va chạm và ngã. Cảnh Pháo có ngòi và đạn. Vẫn dùng chung hiệu ứng sáng và chưa kiểm chứng mọi điểm tiếp xúc. |
| Điện thoại | 5 | 8 | 9 | Bàn ngọc không đổi. Tên phe và chủ thể rõ khi thu nhỏ khung ngang. Ba quân trong cảnh Pháo nhỏ hơn, chữ bảng máy mảnh. Chưa thử thiết bị thật. |
| Âm thanh | 9 | 7.5 | 10 | Lời rõ, stereo và tiếng phát lại phân biệt tốt hơn sau khi phối lại. Voi và tù và còn nghe như âm tổng hợp. Chưa có bản V6 gốc cùng lời để đối chứng nghe mù. |
| Đồng bộ | 10 | 10 | 10 | Theo phạm vi mẫu đã kiểm. Khung chạm so với bàn V5 và cue, độ trễ AAC đo riêng bằng tương quan với bản phối. Không suy rộng sang mọi ván. |

## Điều kiện còn thiếu

- Không có `copyright-owner.local.json` và registry XQW1 gốc trong workspace. Không dùng số mẫu, không tạo sổ mới, không đưa cấu hình riêng vào Git. Các bản xem thử trong cache không được dùng làm bản phát hành. Chạy lại mark, giải mã, đối chiếu, kiểm tên, hình và âm trên tệp mới khi có hai tệp riêng đúng nguồn.
- Duyệt LICENSE_REGISTER.md trước phát hành LDT theo CP10. Không tải lên YouTube.
- Cần đánh giá trên iPhone thật, kiểm thêm điểm tiếp xúc từng vũ khí, chuyển động chân thú, dây kéo, gương mặt và âm thanh trên loa nhỏ. Chưa có chứng cứ đạt đích 9/10 hoặc 10/10 toàn bộ.
