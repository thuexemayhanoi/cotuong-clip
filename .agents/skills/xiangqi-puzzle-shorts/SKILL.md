---
name: xiangqi-puzzle-shorts
description: Dựng Shorts đố thế cờ tướng một ảnh từ cổ phổ hoặc FEN đã xác minh, có nhạc và lời mời bình luận. Dùng khi cần câu đố sát cục hoặc thử thách 10 nước trở lên; không thay quy trình AI đấu AI hay bình giải ván dài.
---

- Chọn cổ phổ có thế ban đầu (FEN) và lời giải ICCS đối chiếu được. Ưu tiên sách cổ, vẽ lại bàn, không lấy ảnh và lời bình hiện đại chưa rõ quyền. Lưu tên sách, số thế và URL. Khi nguồn bất đồng, dừng ở bản nháp.
- Độ khó cao: ưu tiên đường chính từ 10 lượt Đỏ, không tính lượt Đen vào con số trên clip. Đối chiếu bằng `engine.legal` và `engine.step` của repo. Xác nhận Đen bị chiếu và không còn nước hợp lệ ở cuối. Một tuyến hợp lệ không chứng minh sát cục bắt buộc/tối thiểu hay nước đầu duy nhất; chỉ dùng các nhãn đó nếu đã chứng minh mọi nhánh phòng thủ.
- Tạo JSON theo [mẫu cổ phổ](references/shiqingyaqu-009.json). Chạy tại gốc repo: `python .agents/skills/xiangqi-puzzle-shorts/scripts/render.py .agents/skills/xiangqi-puzzle-shorts/references/shiqingyaqu-009.json --out out/puzzles/09`. Dùng môi trường Python của repo có pyffish, Pillow, NumPy và FFmpeg. Không cần API hay GPU.
- Giao MP4 dọc 1080×1920, 30 fps, mở bằng INTRO SHORTS 10 giây (script tự nối, intro mang cùng thủy vân XQW1; xem mục Shorts trong AGENTS.md), rồi bàn cố định, chữ tiếng Việt dễ đọc, nhạc nguyên bản; khung hình không có lời giải. Kèm nguồn và kết quả kiểm tra riêng; không tự đăng hay đổi lịch kênh.
- Giữ nguyên `SKILL.md` cấp repo (Vân Các), engine, pipeline phim và lịch CI. Nếu thiếu phụ thuộc hoặc kiểm tra thất bại, báo trạng thái thay vì gọi clip là đã đạt.
- QA Gate tên MC bắt buộc (luật vĩnh viễn trong AGENTS.md): sau khi dựng chạy `python -m klib.namegate post out/puzzles/09/short.mp4`. Chỉ giao khi `short.namegate.json` báo PASS; FAIL hoặc REVIEW thì sửa chữ/lời rồi dựng lại.
