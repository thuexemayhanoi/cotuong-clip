# V6 · Báo cáo QA · Hán Sở Tranh Hùng

Bản giao: `out/v6/TH01_v6_mau75b.mp4`. TH01, khung V5 5855–8095, 74,7 s, 1920×1080, 30 fps.
Kèm bản điện thoại `TH01_v6_mau75b_720p.mp4`. Không đăng, không sản xuất hàng loạt.

## Kết luận

| Cổng | Kết quả | Bằng chứng |
|---|---|---|
| Logic cờ 100 % | **ĐẠT** 10/10 | mọi nước kiểm `legal()` + so FEN trước/sau; nhánh biến có nhãn "NHÁNH BIẾN · MINH HỌA" và trở về thế gốc |
| Đồng bộ ≤1 khung | **ĐẠT** 10/10 | 14/14 sự kiện lệch 0 khung (`TH01_v6_mau75b.probe.json`) |
| Âm thanh | **ĐẠT** 9/10 | −14,5 LUFS, true peak −1,6 dBTP; giọng chiếm 91 % thời lượng có tiếng |
| Bản quyền XQW1 | **ĐẠT** 10/10 | XQ-00000003, giải mã khớp trên 1080p và 720p, SHA-256 khớp sổ đăng ký |
| Cổng tên MC | **PASS** | OCR 38 khung, ASR 17 đoạn, 0 lần xuất hiện |
| Thị giác ≥6 mọi mục (BASIC) | **CHƯA ĐẠT** | TB 5,73; 5/11 mục dưới 6 (bảng dưới) |

Đã chạy đủ 3 vòng cải tiến (trần của nhiệm vụ). Giữ bản vòng 3: điểm TB bằng vòng 1, nhưng phân biệt phe tăng 5 → 6 và có thêm phát lại chậm, máy quay mới, bảng phải mới.

## Điểm 15 tiêu chí (Vision QA: Opus 5.5 chấm trên khung thật trích từ video; 4 mục cuối đo bằng máy)

| Tiêu chí | V1 (70 s) | V2 (75 s) | V3 (75 s, giao) |
|---|---|---|---|
| Bàn cờ 2D | 7 | 7 | 7 |
| Bố cục | 7 | 7 | 7 |
| Thiết kế quân | 5 | 5 | 5 |
| Phân biệt phe | 5 | 6 | 6 |
| Chiến trường | 6 | 6 | 6 |
| Động tác | 5 | 5 | 5 |
| Giao chiến | 4 | 3 | 4 |
| Máy quay | 5 | 5 | 5 |
| Ánh sáng/màu | 6 | 6 | 6 |
| Bảng phải | 7 | 7 | 7 |
| Điện ảnh | 6 | 5 | 5 |
| Logic cờ | 10 | 10 | 10 |
| Đồng bộ | 10 | 10 | 10 |
| Âm thanh | 9 | 9 | 9 |
| Bản quyền | 10 | 10 | 10 |
| **TB thị giác / TB 15** | **5,73 / 6,80** | **5,64 / 6,73** | **5,73 / 6,80** |

## Đã sửa qua các vòng (kiểm lại trên ảnh render, không chỉ dựa điểm AI)

- **Che khuất:** quân tiền cảnh không còn cắt đôi khung. Ma trận máy quay được cập nhật trước khi chiếu, và quân lọt khung bị kiểm theo 8 góc hộp.
- **Bụi:** hạt bụi quá to thành đốm lóa; giảm kích thước còn 0,018, độ đục còn 0,3.
- **Phát lại chậm:** pha Pháo bắn qua ngòi bị nén vào 0,53 s để khớp 2D. Thêm phát lại ×0,3 kèm nhãn "PHÁT LẠI · CHẬM", chỉ chiếu nước đã đi.
- **Shot Pháo:** máy đặt sau máy bắn đá, thấy tổ pháo thủ, đường đá bay và điểm trúng.
- **Shot va chạm:** góc 3/4 nâng cao, đặt máy phía giữa bàn, có rung máy 0,3 s khi trúng.
- **Giới hạn máy:** máy luôn ở trong sân, không lọt vào hàng giáo quân nền. Có tự lùi máy để không cắt đầu chủ thể.
- **Phân biệt phe:** áo phe Đỏ đổi đỏ son; vòng đế son/bạc dày gấp đôi; áo chàm phe Đen sáng hơn.
- **Bảng phải:** số điểm có nền riêng, đồ thị co giãn theo biên độ thật và có vạch 0, nhãn Đỏ/Đen, chữ máy to hơn.
- **Nhãn khung 3D:** "Minh họa nghệ thuật · không phải sử liệu".

## Nhận xét vòng 3 còn lại (ĐÃ XÁC MINH bằng mắt trên khung thật, trừ khi ghi khác)

1. **Giao chiến (4):** đá Pháo có bay trong đoạn phát lại nhưng nhỏ (bán kính 0,058) và vượt mép trên khung. Pha Xe ăn Pháo nhiều vật thể chồng nhau.
2. **Thiết kế quân (5):** lính bộ và tổ pháo thủ vẫn giống ma-nơ-canh ở cận cảnh; voi khối thô.
3. **Động tác (5):** tư thế đứng cứng; chân ngựa ít khớp gập.
4. **Máy quay (5):** shot va chạm ở hàng cuối có hậu cảnh trại (trống, chiêng) gây rối.
5. **Điện ảnh (5):** 3D chưa kể đủ "chuẩn bị – đòn – phản ứng" cho mỗi nước ăn quân.

Nhận xét không đúng, không sửa:
- "Xe không có thùng, Pháo không có máy bắn đá" — đều đã có.
- Đề xuất sửa bàn 2D (viền quân, dời chữ sông) — bàn 2D giữ nguyên theo bản đã duyệt.

## Đề xuất vòng sau (MỚI ĐỀ XUẤT, CHỜ DUYỆT)

1. **Đá Pháo:** phóng to ×2,5 khi bay, có vệt bụi; shot phát lại bám theo đường cong thay vì đứng yên sau máy bắn đá.
2. **Va chạm:** chia 3 nhịp (chuẩn bị 0,4 s – đòn – phản ứng); kẻ bị ăn ngã ngửa rõ, 0,5 s, rồi mờ.
3. **Quân:**
   - mặt có mắt và mày tương phản hơn;
   - giáp vảy instanced;
   - mũ có chỏm lông;
   - cờ lưng theo phe cho Tốt và Sĩ;
   - voi: thân lathe có tai mỏng.
4. **Động tác:** IK hai đốt cho tay cầm giáo, tư thế "sẵn sàng" gối khuỵu và thân nghiêng.
5. **Hậu cảnh hàng cuối:** lùi trống và chiêng ra xa mép bàn 1,5 ô.

Ước tính 1–2 phiên làm việc; không cần thêm chi phí API ngoài Vision QA (khoảng 0,14 USD mỗi vòng).
