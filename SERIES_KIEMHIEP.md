# Kiếm Hiệp Kỳ Đài: 100 phim dài, 21:30 mỗi tối

Chủ kênh yêu cầu ngày 31/12/2026: 100 phim dài, bình luận kiểu kiếm hiệp, phim chưởng, hạn chế nhắc tới máy; mỗi phim đủ SRT, JPG, JSON; làm xong phim nào hẹn 21:30 phim đó, thêm vào các khung giờ đang có.

## Làm một phim

1. Hồ sơ `klib/records/KHxxx.json`: ván khớp trọn nước, điểm dừng, kết quả ở hai kho (dpxq.com và WXF trong qp-corpus).
2. `python -m klib.history analyse KHxxx 1`, rồi `python -m klib.kiemhiep do KHxxx` (đo sâu 16 lượt).
3. Viết lời gọn ở `klib/scripts/kh/KHxxx.txt`, chạy `python -m klib.kiemhiep bung KHxxx` tới khi hết lỗi, ước lượng từ 935 giây.
4. `python -m klib.longform build KHxxx`, giọng (`klib.speech`), dựng (`klib.studio`), `klib.videoqa`, `klib.master`, `klib.namegate post`.
5. Thêm mục vào `klib/scripts/kh/seo.json`, chạy `python -m klib.kiemhiep pack KHxxx`: SRT, JPG, JSON nằm ở `klib/scripts/kh/goi/KHxxx/`.
6. Đăng qua `stickman-studio`, nhánh `yt-test`, `package` + `parts` ở nhánh tạm, `publishAt` 21:30 giờ Việt Nam. Đăng xong xóa nhánh tạm.

Dấu XQW1: dùng sổ đăng ký chung trên Drive của chủ kênh, đợt này cấp số từ XQ-00004001. Không đưa cấu hình, sổ hay sidecar lên Git.

## Lịch

| STT | Ngày 21:30 | Mã | Tiêu đề | Trạng thái |
|---|---|---|---|---|
| 1 | 31/12/2026 | KH008 | Phế Xe rồi thắng ở hiệp 37: Hồ Vinh Hoa vs Lữ Khâm 1993 · Cờ tướng hay | Đã hẹn, `UlIUSc7k3uE` |
| 2 | 1/1/2027 | KH018 | Hồ Vinh Hoa dùng Bình Phong Mã hạ Hứa Ngân Xuyên năm 1992 · Cờ tướng hay | Đã hẹn, `0iIxSfB_0Nw` |
| 3 | 2/1/2027 | KH007 | Phế Xe, Hồ Vinh Hoa hạ Lý Lai Quần năm 1983 · Cờ tướng hay | Đã hẹn, `uQV7cGWYPrA` |
| 4 | 3/1/2027 | KH010 | Cờ tướng hay: Kỳ Thánh Lý Lai Quần vs Kỳ Tiên Hồ Vinh Hoa 1988 | Đã hẹn, `2XxM4pLVlPo` |
| 5 | 4/1/2027 | KH014 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hồ Vinh Hoa hạ Liễu Đại Hoa năm 1982 | Đã hẹn, `jHpHdb5g8f4` |
| 6 | 5/1/2027 | KH031 | Phế Xe ở hiệp 38: Lý Lai Quần vs Hồ Vinh Hoa 1986 · Cờ tướng hay | Đã hẹn, `Kid3x2OmN7k` |
| 7 | 6/1/2027 | KH022 | Cờ tướng Pháo đầu phá Bình Phong Mã: Liễu Đại Hoa vs Hồ Vinh Hoa 1989 | Đã hẹn, `QJjfQl6YK6E` |
| 8 | 7/1/2027 | KH004 | Nghệ thuật cờ tướng: Lý Lai Quần phế Pháo hạ Hồ Vinh Hoa năm 1990 | Đã hẹn, `UsCUIJzYOqw` |
| 9 | 8/1/2027 | KH013 | Nghệ thuật cờ tướng: Phế Mã, Liễu Đại Hoa vs Hồ Vinh Hoa 1991 | Đã hẹn, `clkwhgelqdA` |
| 10 | 9/1/2027 | KH006 | Phế Pháo ở hiệp 36: Hồ Vinh Hoa vs Lý Lai Quần 1983 · Nghệ thuật cờ tướng | Đã viết lời |
| 11 | 10/1/2027 | KH036 | Cờ tướng hay: Kỳ Thánh Lý Lai Quần hạ Kỳ Tiên Hồ Vinh Hoa, 1985 | Đã viết lời |
| 12 | 11/1/2027 | KH019 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hứa Ngân Xuyên vs Lữ Khâm 2001 | Đã viết lời |
| 13 | 12/1/2027 | KH017 | Cờ tướng danh thủ: Kỳ Tiên Hồ Vinh Hoa vs Lữ Khâm 2001 | Đã viết lời |
| 14 | 13/1/2027 | KH061 | Cờ tướng hay năm 1982: Kỳ Tiên Hồ Vinh Hoa hạ Kỳ Ma Dương Quan Lân sau 54 hiệp | Đã viết lời |
| 15 | 14/1/2027 | KH012 | Phế Xe, có dám không? Từ Thiên Hồng vs Lý Lai Quần 1990 · Cờ tướng hay | Đã viết lời |
| 16 | 15/1/2027 | KH027 | Cờ tướng tàn cuộc: Triệu Quốc Vinh vs Hồ Vinh Hoa 1989, bên Đỏ thắng ở hiệp 37 | Đã viết lời |
| 17 | 16/1/2027 | KH055 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hồ Vinh Hoa hạ Triệu Quốc Vinh năm 1992 | Đã viết lời |
| 18 | 17/1/2027 | KH062 | Hứa Ngân Xuyên dùng Bình Phong Mã hạ Liễu Đại Hoa năm 2009 · Cờ tướng hay | Đã viết lời |
| 19 | 18/1/2027 | KH041 | Cờ tướng tàn cuộc: Lữ Khâm vs Hứa Ngân Xuyên 1999, bên Đỏ thắng ở hiệp 50 | Đã viết lời |
| 20 | 19/1/2027 | KH059 | Cờ tướng tàn cuộc: Liễu Đại Hoa hạ Hồ Vinh Hoa ở hiệp 54, năm 1985 | Đã viết lời |
| 21 | 20/1/2027 | KH015 | Pháo đầu Mã đội: Liễu Đại Hoa vs Dương Quan Lân 1983, bên Đỏ thắng · Cờ tướng hay | Đã viết lời |
| 22 | 21/1/2027 | KH075 | Cờ tướng tàn cuộc: Hồ Vinh Hoa vs Liễu Đại Hoa 1983, bên Đen thắng ở hiệp 60 | Đã viết lời |
| 23 | 22/1/2027 | KH116 | Bình Phong Mã, đi hậu vẫn thắng: Triệu Quốc Vinh vs Hồ Vinh Hoa 1990 · Cờ tướng hay | Chờ |
| 24 | 23/1/2027 | KH137 | Cờ tướng tàn cuộc: Hứa Ngân Xuyên vs Hồ Vinh Hoa 2000, bên Đỏ thắng ở hiệp 50 | Chờ |
| 25 | 24/1/2027 | KH151 | Cờ tướng hay: Từ Thiên Hồng hạ Kỳ Tiên Hồ Vinh Hoa, 1994 | Chờ |
| 26 | 25/1/2027 | KH065 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lữ Khâm hạ Liễu Đại Hoa năm 1999 | Chờ |
| 27 | 26/1/2027 | KH110 | Cờ tướng tàn cuộc: Hồ Vinh Hoa vs Từ Thiên Hồng 1991, bên Đỏ thắng ở hiệp 46 | Chờ |
| 28 | 27/1/2027 | KH131 | Cờ tướng danh thủ năm 1996: Kỳ Tiên Hồ Vinh Hoa hạ Lữ Khâm sau 43 hiệp | Chờ |
| 29 | 28/1/2027 | KH101 | Trận cờ tướng hay năm 1984: Liễu Đại Hoa hạ Kỳ Thánh Lý Lai Quần sau 53 hiệp | Chờ |
| 30 | 29/1/2027 | KH133 | Nghệ thuật cờ tướng: Triệu Quốc Vinh phế Pháo hạ Liễu Đại Hoa năm 1983 | Chờ |
| 31 | 30/1/2027 | KH088 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lý Lai Quần vs Liễu Đại Hoa 1985 | Chờ |
| 32 | 31/1/2027 | KH074 | Cờ tướng tàn cuộc: Triệu Quốc Vinh hạ Hồ Vinh Hoa ở hiệp 52, năm 1990 | Chờ |
| 33 | 1/2/2027 | KH113 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hứa Ngân Xuyên hạ Liễu Đại Hoa năm 2000 | Chờ |
| 34 | 2/2/2027 | KH069 | Bình Phong Mã, đi hậu vẫn thắng: Liễu Đại Hoa vs Lý Lai Quần 1988 · Cờ tướng hay | Chờ |
| 35 | 3/2/2027 | KH078 | Thuận Pháo: Dương Quan Lân vs Hồ Vinh Hoa 1982, bên Đen thắng · Cờ tướng hay | Chờ |
| 36 | 4/2/2027 | KH035 | Nghệ thuật cờ tướng: Phế Pháo, Triệu Quốc Vinh vs Lữ Khâm 1997 | Chờ |
| 37 | 5/2/2027 | KH086 | Phế Mã ở hiệp 26: Lý Lai Quần vs Hồ Vinh Hoa 1987 · Nghệ thuật cờ tướng | Chờ |
| 38 | 6/2/2027 | KH195 | Cờ tướng hay: Nguyễn Thành Bảo vs Hứa Ngân Xuyên 2010 | Chờ |
| 39 | 7/2/2027 | KH066 | Nghệ thuật cờ tướng: Hứa Ngân Xuyên phế Mã hạ Vương Bân năm 2004 | Chờ |
| 40 | 8/2/2027 | KH081 | Bình Phong Mã phản công: Đào Hán Minh vs Hứa Ngân Xuyên 2012 · Cờ tướng hay | Chờ |
| 41 | 9/2/2027 | KH087 | Cờ tướng hay: Liễu Đại Hoa hạ Lữ Khâm, 1991 | Chờ |
| 42 | 10/2/2027 | KH139 | Cờ tướng đánh nhanh thắng nhanh: Hứa Ngân Xuyên vs Hồ Vinh Hoa 2004, xong ở hiệp 28 | Chờ |
| 43 | 11/2/2027 | KH092 | Nghệ thuật cờ tướng: Phế Mã, Triệu Quốc Vinh vs Hồ Vinh Hoa 1988 | Chờ |
| 44 | 12/2/2027 | KH142 | Cao thủ đánh cờ tướng: Kỳ Tiên Hồ Vinh Hoa vs Hứa Ngân Xuyên 1997 | Chờ |
| 45 | 13/2/2027 | KH093 | Cờ tướng tàn cuộc: Hứa Ngân Xuyên vs Liễu Đại Hoa 2003, bên Đỏ thắng ở hiệp 58 | Chờ |
| 46 | 14/2/2027 | KH099 | Cờ tướng đánh nhanh thắng nhanh: Hứa Ngân Xuyên hạ Triệu Quốc Vinh sau 26 hiệp, 2004 | Chờ |
| 47 | 15/2/2027 | KH111 | Cờ tướng tàn cuộc: Hồ Vinh Hoa hạ Liễu Đại Hoa ở hiệp 62, năm 1993 | Chờ |
| 48 | 16/2/2027 | KH089 | Liễu Đại Hoa dùng Bình Phong Mã hạ Dương Quan Lân năm 1983 · Cờ tướng hay | Chờ |
| 49 | 17/2/2027 | KH072 | Trận cờ tướng hay: Lữ Khâm vs Liễu Đại Hoa 1988 | Chờ |
| 50 | 18/2/2027 | KH132 | Cờ tướng đánh nhanh thắng nhanh: Lữ Khâm hạ Hồ Vinh Hoa sau 29 hiệp, 1993 | Chờ |
| 51 | 19/2/2027 | KH122 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hứa Ngân Xuyên vs Triệu Quốc Vinh 1994 | Chờ |
| 52 | 20/2/2027 | KH138 | Hứa Ngân Xuyên dùng Bình Phong Mã hạ Liễu Đại Hoa năm 2011 · Cờ tướng hay | Chờ |
| 53 | 21/2/2027 | KH100 | Cờ tướng đánh nhanh thắng nhanh: Vương Gia Lương vs Dương Quan Lân 1982, xong ở hiệp 30 | Chờ |
| 54 | 22/2/2027 | KH071 | Thuận Pháo, ai chậm một nhịp? Từ Thiên Hồng vs Lý Lai Quần 1992 · Cờ tướng hay | Chờ |
| 55 | 23/2/2027 | KH119 | Cờ tướng đánh nhanh thắng nhanh: Vương Gia Lương vs Dương Quan Lân 1980, xong ở hiệp 27 | Chờ |
| 56 | 24/2/2027 | KH135 | Bình Phong Mã, đi hậu vẫn thắng: Dương Quan Lân vs Liễu Đại Hoa 1980 · Cờ tướng hay | Chờ |
| 57 | 25/2/2027 | KH136 | Phế Mã ở hiệp 55: Dương Quan Lân vs Liễu Đại Hoa 1984 · Nghệ thuật cờ tướng | Chờ |
| 58 | 26/2/2027 | KH150 | Trận cờ tướng hay năm 1983: Kỳ Tiên Hồ Vinh Hoa hạ Triệu Quốc Vinh sau 42 hiệp | Chờ |
| 59 | 27/2/2027 | KH183 | Cờ tướng hay: Kỳ Thánh Lý Lai Quần vs Hứa Ngân Xuyên 1991 | Chờ |
| 60 | 28/2/2027 | KH166 | Thuận Pháo đối công: Dương Quan Lân vs Hồ Vinh Hoa 1982 · Cờ tướng hay | Chờ |
| 61 | 1/3/2027 | KH145 | Cờ tướng tàn cuộc: Liễu Đại Hoa vs Dương Quan Lân 1982, bên Đỏ thắng ở hiệp 51 | Chờ |
| 62 | 2/3/2027 | KH155 | Cờ tướng đánh nhanh thắng nhanh: Lữ Khâm vs Liễu Đại Hoa 2000, xong ở hiệp 29 | Chờ |
| 63 | 3/3/2027 | KH163 | Cao thủ đánh cờ tướng năm 1986: Lữ Khâm hạ Liễu Đại Hoa sau 35 hiệp | Chờ |
| 64 | 4/3/2027 | KH175 | Cao thủ đánh cờ tướng: Liễu Đại Hoa hạ Lữ Khâm, 2000 | Chờ |
| 65 | 5/3/2027 | KH187 | Thuận Pháo, ai chậm một nhịp? Hồ Vinh Hoa vs Lý Nghĩa Đình 1960 · Cờ tướng hay | Chờ |
| 66 | 6/3/2027 | KH003 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lưu Điện Trung vs Hồ Vinh Hoa 2005 | Chờ |
| 67 | 7/3/2027 | KH005 | Phế Xe, có dám không? Liễu Đại Hoa vs Lưu Điện Trung 2000 · Cờ tướng hay | Chờ |
| 68 | 8/3/2027 | KH030 | Bình Phong Mã, đi hậu vẫn thắng: Lưu Điện Trung vs Hồ Vinh Hoa 1975 · Cờ tướng hay | Chờ |
| 69 | 9/3/2027 | KH009 | Phế Xe ở hiệp 40: Lữ Khâm vs Lưu Điện Trung 1999 · Cờ tướng hay | Chờ |
| 70 | 10/3/2027 | KH001 | Phế Xe ở hiệp 51: Lưu Điện Trung vs Trương Cường 2000 · Cờ tướng hay | Chờ |
| 71 | 11/3/2027 | KH011 | Bình Phong Mã, đi hậu vẫn thắng: Từ Thiên Hồng vs Lữ Khâm 1985 · Cờ tướng hay | Chờ |
| 72 | 12/3/2027 | KH025 | Phế Xe, Diêm Văn Thanh hạ Đào Hán Minh năm 2011 · Cờ tướng hay | Chờ |
| 73 | 13/3/2027 | KH026 | Cờ tướng hay năm 1988: Kỳ Thánh Lý Lai Quần hạ Vạn Xuân Lâm sau 44 hiệp | Chờ |
| 74 | 14/3/2027 | KH064 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hồ Vinh Hoa vs Triệu Nhữ Quyền 2001 | Chờ |
| 75 | 15/3/2027 | KH040 | Cờ tướng hay: Vương Gia Lương vs Triệu Quốc Vinh 1981 | Chờ |
| 76 | 16/3/2027 | KH029 | Bình Phong Mã phản công: Lưu Điện Trung vs Lữ Khâm 1987 · Cờ tướng hay | Chờ |
| 77 | 17/3/2027 | KH042 | Phế Xe, có dám không? Triệu Quốc Vinh vs Vạn Xuân Lâm 2008 · Cờ tướng hay | Chờ |
| 78 | 18/3/2027 | KH024 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lưu Điện Trung hạ Từ Thiên Hồng năm 2001 | Chờ |
| 79 | 19/3/2027 | KH023 | Cao thủ đánh cờ tướng: Lưu Điện Trung vs Triệu Quốc Vinh 1984 | Chờ |
| 80 | 20/3/2027 | KH077 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hồ Vinh Hoa hạ Triệu Nhữ Quyền năm 1982 | Chờ |
| 81 | 21/3/2027 | KH044 | Bình Phong Mã, đi hậu vẫn thắng: Lữ Khâm vs Lý Lai Quần 1980 · Cờ tướng hay | Chờ |
| 82 | 22/3/2027 | KH047 | Phế Xe, Vu Ấu Hoa hạ Lưu Điện Trung năm 2002 · Cờ tướng hay | Chờ |
| 83 | 23/3/2027 | KH057 | Phế Xe rồi thắng ở hiệp 27: Lữ Khâm vs Lưu Điện Trung 1984 · Cờ tướng hay | Chờ |
| 84 | 24/3/2027 | KH082 | Bình Phong Mã, đi hậu vẫn thắng: Vương Bân vs Hồ Vinh Hoa 2001 · Cờ tướng hay | Chờ |
| 85 | 25/3/2027 | KH090 | Cờ tướng hay: Hứa Ngân Xuyên vs Diêm Văn Thanh 1998 | Chờ |
| 86 | 26/3/2027 | KH091 | Bình Phong Mã phản công: Từ Thiên Hồng vs Hồ Vinh Hoa 1985 · Cờ tướng hay | Chờ |
| 87 | 27/3/2027 | KH032 | Phế Pháo ở hiệp 30: Vương Bân vs Lữ Khâm 2002 · Nghệ thuật cờ tướng | Chờ |
| 88 | 28/3/2027 | KH073 | Thuận Pháo đối công: Diêm Văn Thanh vs Hồ Vinh Hoa 1990 · Cờ tướng hay | Chờ |
| 89 | 29/3/2027 | KH054 | Cờ tướng đánh nhanh thắng nhanh: Diêm Văn Thanh vs Lữ Khâm 1999, xong ở hiệp 29 | Chờ |
| 90 | 30/3/2027 | KH034 | Trận cờ tướng hay năm 1985: Lữ Khâm hạ Bốc Phượng Ba sau 37 hiệp | Chờ |
| 91 | 31/3/2027 | KH051 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lưu Điện Trung vs Vu Ấu Hoa 1996 | Chờ |
| 92 | 1/4/2027 | KH045 | Nghệ thuật cờ tướng: Vu Ấu Hoa phế Pháo hạ Triệu Quốc Vinh năm 1988 | Chờ |
| 93 | 2/4/2027 | KH049 | Thuận Pháo đối công: Dương Quan Lân vs Từ Thiên Hồng 1983 · Cờ tướng hay | Chờ |
| 94 | 3/4/2027 | KH085 | Phế Xe ở hiệp 33: Lý Lai Quần vs Triệu Quốc Vinh 1991 · Cờ tướng hay | Chờ |
| 95 | 4/4/2027 | KH038 | Cờ tướng danh thủ năm 1997: Lữ Khâm hạ Lưu Điện Trung sau 36 hiệp | Chờ |
| 96 | 5/4/2027 | KH103 | Nghệ thuật cờ tướng: Từ Thiên Hồng phế Pháo hạ Hồ Vinh Hoa năm 1993 | Chờ |
| 97 | 6/4/2027 | KH098 | Phế Mã ở hiệp 35: Triệu Nhữ Quyền vs Hồ Vinh Hoa 1977 · Nghệ thuật cờ tướng | Chờ |
| 98 | 7/4/2027 | KH052 | Cờ tướng tàn cuộc: Lý Lai Quần hạ Vu Ấu Hoa ở hiệp 56, năm 1990 | Chờ |
| 99 | 8/4/2027 | KH058 | Nghệ thuật cờ tướng: Phế Pháo, Lữ Khâm vs Trương Cường 2010 | Chờ |
| 100 | 9/4/2027 | KH106 | Cờ tướng Pháo đầu phá Bình Phong Mã: Trương Cường vs Hứa Ngân Xuyên 2010 | Chờ |
