# CAMERA BIBLE · V6 Hán Sở Tranh Hùng

Khung 3D bên trái rộng 560×912 điểm ảnh (dọc ≈ 0,61:1), nên các cảnh quay chọn **trung cảnh, cận cảnh và góc dọc**, không dùng toàn cảnh ngang.
Máy quay di chuyển thật trong không gian 3D: có thị sai, không phải ảnh phẳng trượt.

| Thành phần | Tệp |
|---|---|
| Kế hoạch cảnh quay từ Master Timeline | `v6/episode.py:plan_shots` |
| Tư thế máy quay, là hàm thuần của t | `v6/web/battle/js/camera6.js` |

## Quy tắc chung

1. Không cảnh nào bắt đầu trước `from_frame` của nước nó minh họa, để không lộ nước sắp đi trước lời bình.
2. Các cảnh nối liền nhau, không có khoảng trống. Thời lượng tối thiểu `MIN_SHOT`.
3. Máy luôn ở độ cao y ≥ 0,28, không chui xuống đất.
4. Quân che khuất giữa máy và chủ thể được làm mờ dần (`hideOccluders`), tránh xuyên mô hình.
5. Đầu nhân vật nằm trong khung. Kiểm bằng ảnh tĩnh đã dựng, không suy đoán.
6. Đổi hướng `flip` xen kẽ giữa các phân đoạn, giữ trục hành động 180° trong một nước đi.

## 11 kiểu cảnh

| Kiểu | Khi dùng | Chuyển động | FOV |
|---|---|---|---|
| `establish` | Mở đầu, khi trở về ván chính, khi bình luận dài | Toàn chiến trường từ sau lưng một phe, lia ngang chậm | 46 |
| `track` | Quân di chuyển không ăn quân | Bám sau và trên quân đang đi, nhìn về đích | 44 |
| `ots` | Bình luận sau nước đi | Qua vai quân vừa đi, nhìn về Tướng đối phương | 40 |
| `impact` | Khoảnh khắc ăn quân | Hai quân từ bên hông, máy thấp, đẩy vào dần, nghiêng nhẹ 0,04 rad | 40 |
| `low` | Anh hùng sau nước đi | Góc thấp phía trước quân | 42 |
| `close` | Chân dung | Đầu–vai người, hoặc đầu voi, đầu ngựa | 32 |
| `orbit` | Bình luận ngắn | Xoay quanh quân vừa đi | 42 |
| `dolly` | Chiếu tướng | Đẩy máy vào Tướng bị chiếu, khoảng cách 3,6 → 1,8 | 40 |
| `cannon` | Pháo ăn quân | Sau và trên máy bắn đá, nhìn dọc đường đạn để thấy đá bay **qua ngòi** | 48 |
| `river` | Tốt sang sông | Thấp trên mặt nước nhìn từ bờ | 42 |
| `victory` | Hết ván, chiếu bí | Hạ máy về phía phe thắng | 44 |

## Chậm chọn lọc

Ở mỗi va chạm, đồng hồ hoạt hình chậm lại còn 0,42 trong 0,9 giây (`SLOW`, `SLOW_LEN` trong `choreo6.js`).
Chỉ đồng hồ hoạt hình chậm, còn Master Timeline, âm thanh và bàn cờ 2D vẫn chạy đúng thời gian thật, nên đồng bộ giữ ≤ 1 khung.

## Kế hoạch theo nước đi

| Loại nước | Chuỗi cảnh |
|---|---|
| Pháo ăn quân | `cannon` (tới tHit+0,55) → `impact` (tới tHit+2,4) → cảnh bình luận |
| Ăn quân thường | `track` (tới tHit−0,12) → `impact` (tới tHit+2,0) → cảnh bình luận |
| Sang sông | `river` (tới tHit+1,6) → cảnh bình luận |
| Đi thường | `track` (tới tHit+0,7) → cảnh bình luận |
| Có chiếu | sau va chạm luôn là `dolly` vào Tướng bị chiếu |
| Cảnh bình luận | xoay vòng `low`, `orbit`, `close`, `ots` theo số cảnh |
| Trở về ván chính | `establish` |

## Góc "bàn cờ vua" cho cột trái video dài (chủ kênh duyệt 22/12/2026)

Mặc định của `klib.ldt battle3d`. Mã: `v6/web/battle/js/boardView.js`, sân `hanso_ban` trong `battlefield.js`. Lý do: cảnh cận mẫu B khó theo dõi quân đang ở đâu.

- Máy đặt cao 52°, ống kính dài (fov 14) để hai phe to gần bằng nhau, nhìn thẳng từ phía Đỏ, **đứng yên và giống hệt nhau ở mọi nước**, thấy trọn 90 giao điểm. Khung cuối luôn trở về góc này vì studio giữ khung đó tới nước sau.
- Sân ô kem và nâu xen kẽ, sông xanh. Chữ 楚河 漢界 nằm trên mặt sông. Đòn đánh và nhịp va chạm giữ nguyên của V6. Quân dùng **bộ tượng lính riêng** (`boardUnits.js`, xem `CHARACTER_BIBLE.md` mục 3b), đứng nghiêng để lộ dáng; khi đi thì quay theo hướng đi, tới nơi quay nghiêng lại.
- Đi quân: vệt vàng từ ô cũ sang ô mới, chỉ hiện vòng ở ô đến khi quân đã tới (không lộ nước trước). Bị chiếu: vòng đỏ quanh Tướng.
- Ăn quân: máy tiến nhẹ rồi lùi về, không cắt cảnh. Ô đi, ô đến và Tướng bị chiếu luôn nằm trong khung.
- Kiểm: `python -m pytest klib/test_left3d.py`, hoặc `node v6/web/check-board.mjs out/v6/<mã>_L*_ban2.ep.json`.
- Trở lại cảnh cận mẫu B: `XQ_LEFT3D=can python -m klib.ldt battle3d LD0x`. Hai góc quay có bộ nhớ đệm riêng.
