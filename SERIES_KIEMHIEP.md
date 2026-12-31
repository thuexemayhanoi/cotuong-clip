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
| 10 | 9/1/2027 | KH006 | Phế Pháo ở hiệp 36: Hồ Vinh Hoa vs Lý Lai Quần 1983 · Nghệ thuật cờ tướng | Đã hẹn, `fapuM0eKQN0` |
| 11 | 10/1/2027 | KH036 | Cờ tướng hay: Kỳ Thánh Lý Lai Quần hạ Kỳ Tiên Hồ Vinh Hoa, 1985 | Đã hẹn, `CG4nGvdxjWY` |
| 12 | 11/1/2027 | KH019 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hứa Ngân Xuyên vs Lữ Khâm 2001 | Đã hẹn, `2gMcjc-Tdfg` |
| 13 | 12/1/2027 | KH017 | Cờ tướng danh thủ: Kỳ Tiên Hồ Vinh Hoa vs Lữ Khâm 2001 | Đã hẹn, `KdBDv6VIw5U` |
| 14 | 13/1/2027 | KH061 | Cờ tướng hay năm 1982: Kỳ Tiên Hồ Vinh Hoa hạ Kỳ Ma Dương Quan Lân sau 54 hiệp | Đã hẹn, `0QEV37RnvqU` |
| 15 | 14/1/2027 | KH012 | Phế Xe, có dám không? Từ Thiên Hồng vs Lý Lai Quần 1990 · Cờ tướng hay | Đã hẹn, `CDb_5lJMgTs` |
| 16 | 15/1/2027 | KH027 | Cờ tướng tàn cuộc: Triệu Quốc Vinh vs Hồ Vinh Hoa 1989, bên Đỏ thắng ở hiệp 37 | Đã hẹn, `lRSemuk8XUs` |
| 17 | 16/1/2027 | KH055 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hồ Vinh Hoa hạ Triệu Quốc Vinh năm 1992 | Đã hẹn, `2rCkStvAmF0` |
| 18 | 17/1/2027 | KH062 | Hứa Ngân Xuyên dùng Bình Phong Mã hạ Liễu Đại Hoa năm 2009 · Cờ tướng hay | Đã hẹn, `OzMdTQqpcPI` |
| 19 | 18/1/2027 | KH041 | Cờ tướng tàn cuộc: Lữ Khâm vs Hứa Ngân Xuyên 1999, bên Đỏ thắng ở hiệp 50 | Đã hẹn, `hVHj0Kehlfk` |
| 20 | 19/1/2027 | KH059 | Cờ tướng tàn cuộc: Liễu Đại Hoa hạ Hồ Vinh Hoa ở hiệp 54, năm 1985 | Đã hẹn, `d286oBX3-Lg` |
| 21 | 20/1/2027 | KH015 | Pháo đầu Mã đội: Liễu Đại Hoa vs Dương Quan Lân 1983, bên Đỏ thắng · Cờ tướng hay | Đã hẹn, `GVYRug9I4oQ` |
| 22 | 21/1/2027 | KH075 | Cờ tướng tàn cuộc: Hồ Vinh Hoa vs Liễu Đại Hoa 1983, bên Đen thắng ở hiệp 60 | Đã hẹn, `6s_kYVKj57k` |
| 23 | 22/1/2027 | KH116 | Bình Phong Mã, đi hậu vẫn thắng: Triệu Quốc Vinh vs Hồ Vinh Hoa 1990 · Cờ tướng hay | Đã hẹn, `wiJ3Fu8MGew` |
| 24 | 23/1/2027 | KH137 | Cờ tướng tàn cuộc: Hứa Ngân Xuyên vs Hồ Vinh Hoa 2000, bên Đỏ thắng ở hiệp 50 | Đã hẹn, `YTFzD4C0R3s` |
| 25 | 24/1/2027 | KH151 | Cờ tướng hay: Từ Thiên Hồng hạ Kỳ Tiên Hồ Vinh Hoa, 1994 | Đã hẹn, `xNIo3S8Pwxk` |
| 26 | 25/1/2027 | KH065 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lữ Khâm hạ Liễu Đại Hoa năm 1999 | Đã hẹn, `-IbXZxaiCD4` |
| 27 | 26/1/2027 | KH110 | Cờ tướng tàn cuộc: Hồ Vinh Hoa vs Từ Thiên Hồng 1991, bên Đỏ thắng ở hiệp 46 | Đã hẹn, `ZvWc9rgkylE` |
| 28 | 27/1/2027 | KH131 | Cờ tướng danh thủ năm 1996: Kỳ Tiên Hồ Vinh Hoa hạ Lữ Khâm sau 43 hiệp | Đã hẹn, `oeAKy2xIiUk` |
| 29 | 28/1/2027 | KH101 | Trận cờ tướng hay năm 1984: Liễu Đại Hoa hạ Kỳ Thánh Lý Lai Quần sau 53 hiệp | Đã hẹn, `2IlRt5ZssVw` |
| 30 | 29/1/2027 | KH133 | Nghệ thuật cờ tướng: Triệu Quốc Vinh phế Pháo hạ Liễu Đại Hoa năm 1983 | Đã hẹn, `iL_JxhVyCf8` |
| 31 | 30/1/2027 | KH088 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lý Lai Quần vs Liễu Đại Hoa 1985 | Đã hẹn, `iuXBmO8Z1Ww` |
| 32 | 31/1/2027 | KH074 | Cờ tướng tàn cuộc: Triệu Quốc Vinh hạ Hồ Vinh Hoa ở hiệp 52, năm 1990 | Đã hẹn, `y_oHL_AVFzw` |
| 33 | 1/2/2027 | KH113 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hứa Ngân Xuyên hạ Liễu Đại Hoa năm 2000 | Đã hẹn, `MavkYkKdyNg` |
| 34 | 2/2/2027 | KH069 | Bình Phong Mã, đi hậu vẫn thắng: Liễu Đại Hoa vs Lý Lai Quần 1988 · Cờ tướng hay | Đã hẹn, `guH2sVC1jS0` |
| 35 | 3/2/2027 | KH078 | Thuận Pháo: Dương Quan Lân vs Hồ Vinh Hoa 1982, bên Đen thắng · Cờ tướng hay | Đã hẹn, `qUoBErN20W4` |
| 36 | 4/2/2027 | KH035 | Nghệ thuật cờ tướng: Phế Pháo, Triệu Quốc Vinh vs Lữ Khâm 1997 | Đã hẹn, `E1zN0OkOj5Q` |
| 37 | 5/2/2027 | KH195 | Cờ tướng hay: Nguyễn Thành Bảo vs Hứa Ngân Xuyên 2010 | Đã hẹn, `KrxZtFdpX9E` |
| 38 | 6/2/2027 | KH066 | Nghệ thuật cờ tướng: Hứa Ngân Xuyên phế Mã hạ Vương Bân năm 2004 | Đã hẹn, `v_fpeE9VFKA` |
| 39 | 7/2/2027 | KH081 | Bình Phong Mã phản công: Đào Hán Minh vs Hứa Ngân Xuyên 2012 · Cờ tướng hay | Đã hẹn, `kpkIB66C8aU` |
| 40 | 8/2/2027 | KH093 | Cờ tướng tàn cuộc: Hứa Ngân Xuyên vs Liễu Đại Hoa 2003, bên Đỏ thắng ở hiệp 58 | Đã hẹn, `YVN8T7cw2Zc` |
| 41 | 9/2/2027 | KH111 | Cờ tướng tàn cuộc: Hồ Vinh Hoa hạ Liễu Đại Hoa ở hiệp 62, năm 1993 | Đã hẹn, `OEV8bmz1ibA` |
| 42 | 10/2/2027 | KH122 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hứa Ngân Xuyên vs Triệu Quốc Vinh 1994 | Đã hẹn, `rLAgQlEYxMs` |
| 43 | 11/2/2027 | KH138 | Hứa Ngân Xuyên dùng Bình Phong Mã hạ Liễu Đại Hoa năm 2011 · Cờ tướng hay | Có gói SEO |
| 44 | 12/2/2027 | KH071 | Thuận Pháo, ai chậm một nhịp? Từ Thiên Hồng vs Lý Lai Quần 1992 · Cờ tướng hay | Có gói SEO |
| 45 | 13/2/2027 | KH136 | Phế Mã ở hiệp 55: Dương Quan Lân vs Liễu Đại Hoa 1984 · Nghệ thuật cờ tướng | Có gói SEO |
| 46 | 14/2/2027 | KH150 | Trận cờ tướng hay năm 1983: Kỳ Tiên Hồ Vinh Hoa hạ Triệu Quốc Vinh sau 42 hiệp | Đã viết lời |
| 47 | 15/2/2027 | KH145 | Cờ tướng tàn cuộc: Liễu Đại Hoa vs Dương Quan Lân 1982, bên Đỏ thắng ở hiệp 51 | Đã viết lời |
| 48 | 16/2/2027 | KH175 | Cao thủ đánh cờ tướng: Liễu Đại Hoa hạ Lữ Khâm, 2000 | Đã viết lời |
| 49 | 17/2/2027 | KH003 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lưu Điện Trung vs Hồ Vinh Hoa 2005 | Đã viết lời |
| 50 | 18/2/2027 | KH005 | Phế Xe, có dám không? Liễu Đại Hoa vs Lưu Điện Trung 2000 · Cờ tướng hay | Đã viết lời |
| 51 | 19/2/2027 | KH030 | Bình Phong Mã, đi hậu vẫn thắng: Lưu Điện Trung vs Hồ Vinh Hoa 1975 · Cờ tướng hay | Đã viết lời |
| 52 | 20/2/2027 | KH009 | Phế Xe ở hiệp 40: Lữ Khâm vs Lưu Điện Trung 1999 · Cờ tướng hay | Đã viết lời |
| 53 | 21/2/2027 | KH001 | Phế Xe ở hiệp 51: Lưu Điện Trung vs Trương Cường 2000 · Cờ tướng hay | Đã viết lời |
| 54 | 22/2/2027 | KH025 | Phế Xe, Diêm Văn Thanh hạ Đào Hán Minh năm 2011 · Cờ tướng hay | Đã viết lời |
| 55 | 23/2/2027 | KH026 | Cờ tướng hay năm 1988: Kỳ Thánh Lý Lai Quần hạ Vạn Xuân Lâm sau 44 hiệp | Đã viết lời |
| 56 | 24/2/2027 | KH064 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hồ Vinh Hoa vs Triệu Nhữ Quyền 2001 | Đã viết lời |
| 57 | 25/2/2027 | KH029 | Bình Phong Mã phản công: Lưu Điện Trung vs Lữ Khâm 1987 · Cờ tướng hay | Đã viết lời |
| 58 | 26/2/2027 | KH042 | Phế Xe, có dám không? Triệu Quốc Vinh vs Vạn Xuân Lâm 2008 · Cờ tướng hay | Đã viết lời |
| 59 | 27/2/2027 | KH023 | Cao thủ đánh cờ tướng: Lưu Điện Trung vs Triệu Quốc Vinh 1984 | Đã viết lời |
| 60 | 28/2/2027 | KH077 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hồ Vinh Hoa hạ Triệu Nhữ Quyền năm 1982 | Đã viết lời |
| 61 | 1/3/2027 | KH044 | Bình Phong Mã, đi hậu vẫn thắng: Lữ Khâm vs Lý Lai Quần 1980 · Cờ tướng hay | Đã viết lời |
| 62 | 2/3/2027 | KH047 | Phế Xe, Vu Ấu Hoa hạ Lưu Điện Trung năm 2002 · Cờ tướng hay | Đã viết lời |
| 63 | 3/3/2027 | KH090 | Cờ tướng hay: Hứa Ngân Xuyên vs Diêm Văn Thanh 1998 | Chờ |
| 64 | 4/3/2027 | KH091 | Bình Phong Mã phản công: Từ Thiên Hồng vs Hồ Vinh Hoa 1985 · Cờ tướng hay | Chờ |
| 65 | 5/3/2027 | KH034 | Trận cờ tướng hay năm 1985: Lữ Khâm hạ Bốc Phượng Ba sau 37 hiệp | Chờ |
| 66 | 6/3/2027 | KH051 | Cờ tướng Pháo đầu phá Bình Phong Mã: Lưu Điện Trung vs Vu Ấu Hoa 1996 | Chờ |
| 67 | 7/3/2027 | KH045 | Nghệ thuật cờ tướng: Vu Ấu Hoa phế Pháo hạ Triệu Quốc Vinh năm 1988 | Chờ |
| 68 | 8/3/2027 | KH049 | Thuận Pháo đối công: Dương Quan Lân vs Từ Thiên Hồng 1983 · Cờ tướng hay | Chờ |
| 69 | 9/3/2027 | KH085 | Phế Xe ở hiệp 33: Lý Lai Quần vs Triệu Quốc Vinh 1991 · Cờ tướng hay | Chờ |
| 70 | 10/3/2027 | KH052 | Cờ tướng tàn cuộc: Lý Lai Quần hạ Vu Ấu Hoa ở hiệp 56, năm 1990 | Chờ |
| 71 | 11/3/2027 | KH058 | Nghệ thuật cờ tướng: Phế Pháo, Lữ Khâm vs Trương Cường 2010 | Chờ |
| 72 | 12/3/2027 | KH114 | Cao thủ đánh cờ tướng: Kỳ Tiên Hồ Vinh Hoa hạ Trương Cường, 1996 | Chờ |
| 73 | 13/3/2027 | KH108 | Cờ tướng Pháo đầu phá Bình Phong Mã: Hứa Ngân Xuyên vs Bốc Phượng Ba 1992 | Chờ |
| 74 | 14/3/2027 | KH067 | Bình Phong Mã phản công: Vạn Xuân Lâm vs Từ Thiên Hồng 2001 · Cờ tướng hay | Chờ |
| 75 | 15/3/2027 | KH070 | Cờ tướng Pháo đầu phá Bình Phong Mã: Triệu Quốc Vinh vs Trang Ngọc Đình 1992 | Chờ |
| 76 | 16/3/2027 | KH079 | Lữ Khâm dùng Bình Phong Mã hạ Bốc Phượng Ba năm 1986 · Cờ tướng hay | Chờ |
| 77 | 17/3/2027 | KH076 | Cờ tướng tàn cuộc: Lý Lai Quần hạ Lữ Khâm ở hiệp 43, năm 1981 | Chờ |
| 78 | 18/3/2027 | KH063 | Cờ tướng tàn cuộc: Vu Ấu Hoa vs Triệu Quốc Vinh 1991, bên Đỏ thắng ở hiệp 49 | Chờ |
| 79 | 19/3/2027 | KH127 | Bình Phong Mã phản công: Lưu Điện Trung vs Hồ Vinh Hoa 2001 · Cờ tướng hay | Chờ |
| 80 | 20/3/2027 | KH056 | Thuận Pháo: Vạn Xuân Lâm vs Đào Hán Minh 2002, bên Đen thắng · Cờ tướng hay | Chờ |
| 81 | 21/3/2027 | KH096 | Liễu Đại Hoa dùng Bình Phong Mã hạ Ngô Quý Lâm năm 1990 · Cờ tướng hay | Chờ |
| 82 | 22/3/2027 | KH068 | Cờ tướng danh thủ: Từ Thiên Hồng hạ Bốc Phượng Ba, 2007 | Chờ |
| 83 | 23/3/2027 | KH102 | Nghệ thuật cờ tướng: Phế Pháo, Vương Bân vs Liễu Đại Hoa 2010 | Chờ |
| 84 | 24/3/2027 | KH107 | Cờ tướng Pháo đầu phá Bình Phong Mã: Từ Thiên Hồng hạ Lưu Điện Trung năm 1993 | Chờ |
| 85 | 25/3/2027 | KH162 | Bình Phong Mã, đi hậu vẫn thắng: Hồ Vinh Hoa vs Vu Ấu Hoa 2007 · Cờ tướng hay | Chờ |
| 86 | 26/3/2027 | KH118 | Phế Pháo ở hiệp 44: Liễu Đại Hoa vs Triệu Quốc Vinh 1978 · Nghệ thuật cờ tướng | Chờ |
| 87 | 27/3/2027 | KH144 | Cờ tướng tàn cuộc: Hứa Ngân Xuyên hạ Từ Thiên Hồng ở hiệp 40, năm 2003 | Chờ |
| 88 | 28/3/2027 | KH149 | Nghệ thuật cờ tướng: Phế Pháo, Hứa Ngân Xuyên vs Vu Ấu Hoa 2002 | Chờ |
| 89 | 29/3/2027 | KH123 | Cờ tướng Pháo đầu phá Bình Phong Mã: Vạn Xuân Lâm hạ Đào Hán Minh năm 2005 | Chờ |
| 90 | 30/3/2027 | KH168 | Phế Xe rồi thắng ở hiệp 46: Vu Ấu Hoa vs Lữ Khâm 1986 · Cờ tướng hay | Chờ |
| 91 | 31/3/2027 | KH173 | Cờ tướng hay: Vu Ấu Hoa vs Kỳ Thánh Lý Lai Quần 1987 | Chờ |
| 92 | 1/4/2027 | KH161 | Nghệ thuật cờ tướng: Lý Lai Quần phế Mã hạ Lữ Khâm năm 1980 | Chờ |
| 93 | 2/4/2027 | KH148 | Quá Cung Pháo: Từ Thiên Hồng vs Ngô Quý Lâm 1995, bên Đen thắng · Cờ tướng hay | Chờ |
| 94 | 3/4/2027 | KH159 | Cờ tướng danh thủ: Liễu Đại Hoa vs Kỳ Thánh Lý Lai Quần 1985 | Chờ |
| 95 | 4/4/2027 | KH191 | Cờ tướng hay năm 2000: Liễu Đại Hoa hạ Lưu Điện Trung sau 59 hiệp | Chờ |
| 96 | 5/4/2027 | KH160 | Cờ tướng tàn cuộc: Triệu Quốc Vinh hạ Lý Lai Quần ở hiệp 59, năm 1999 | Chờ |
| 97 | 6/4/2027 | KH193 | Cờ tướng hay: Vương Gia Lương hạ Từ Thiên Hồng, 1985 | Chờ |
| 98 | 7/4/2027 | KH194 | Cờ tướng danh thủ năm 1999: Kỳ Tiên Hồ Vinh Hoa hạ Lưu Điện Trung sau 43 hiệp | Chờ |
| 99 | 8/4/2027 | KH167 | Thuận Pháo: Lý Lai Quần vs Lữ Khâm 1985, bên Đen thắng · Cờ tướng hay | Chờ |
| 100 | 9/4/2027 | KH186 | Trận cờ tướng hay: Lữ Khâm vs Từ Thiên Hồng 2000 | Chờ |
