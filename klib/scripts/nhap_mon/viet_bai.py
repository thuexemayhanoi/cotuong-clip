"""Soạn 3 bài nhập môn: sửa lời và chỉ dẫn ở đây rồi chạy tệp này để ghi lại bai.json."""
import json
from pathlib import Path
S = "dau"
def b(loi, chu=None, the=None, may=None, ve=(), **k):
    d = dict(loi=loi)
    if chu: d["chu"] = list(chu)
    if the: d["the"] = the
    if may: d["may"] = may
    if ve: d["ve"] = list(ve)
    return d | k
def di(m, luc=0., **k): return dict(k="di", m=m, luc=luc) | k
def cham(o, luc=0., so=None, **k): return dict(k="cham", o=o, luc=luc) | ({"so": so} if so else {}) | k
def cam(*o, luc=0., **k): return dict(k="cam", o=list(o), luc=luc) | k
def vong(*o, luc=0., mau="vang", **k): return dict(k="vong", o=list(o), luc=luc, mau=mau) | k
def ten(a, z, luc=0., mau="vang", **k): return dict(k="ten", m=[a, z], luc=luc, mau=mau) | k
def vung(a, z, chu=None, luc=0., mau="vang", **k): return dict(k="vung", o=[a, z], chu=chu, luc=luc, mau=mau) | k
def dau(chu, luc=0., **k): return dict(k="dau", chu=chu, luc=luc) | k
def nhan(*o, luc=0., mau="vang", **k): return dict(k="nhan", o=[list(x) for x in o], luc=luc, mau=mau) | k
HET = "het"

bai1 = [
 b("Chưa biết gì về cờ tướng? Xem hết clip này là bạn đi được cả bảy loại quân.", ("CHƯA BIẾT GÌ?", "Xem xong đi được cả 7 quân"), S, vao=True, nhan="DỄ HIỂU TỪ SỐ 0"),
 b("Chữ trên quân khó đọc thì đừng lo. Bên dưới có dán sẵn tên tiếng Việt.", ("NHÌN TÊN BÊN DƯỚI", "Khỏi cần đọc chữ Hán"), may=[4, 1.2, 1.75], ve=[vong("e0", luc=.55)]),
 b("Quân cờ đứng ở chỗ hai đường cắt nhau, chứ không đứng trong ô như cờ vua.", ("ĐỨNG Ở GIAO ĐIỂM", "Không đứng trong ô"), "9/9/9/9/9/4R4/9/9/9/9", [4.3, 4, 2.1], [vong("e4", luc=.2, mau="xanh"), cam([5.5, 4.5], luc=.6)]),
 b("Khoảng trống ở giữa là con sông. Hai khung có dấu chéo là cung, nhà của Tướng.", ("SÔNG VÀ CUNG", "Hai chỗ cần nhớ"), S, HET, [vung("a5", "i4", "SÔNG", .05, "xanh", le=-.06), vung("d2", "f0", "CUNG", .5), vung("d9", "f7", "CUNG", .6)]),
 b("Mỗi bên có mười sáu quân. Đỏ đi trước, rồi hai bên thay phiên nhau, mỗi lượt một nước.", ("ĐỎ ĐI TRƯỚC", "Mỗi lượt đi một nước"), ve=[di("h2e2", .3), di("h9g7", .62)]),
 b("Muốn thắng thì dồn Tướng bên kia vào đường cùng. Giờ học cách đi từng quân nhé.", ("LÀM SAO THẮNG?", "Dồn Tướng bên kia hết đường"), ve=[vong("e9", luc=.2, mau="do")]),
 b("Mạnh nhất là Xe, đứng ở góc bàn. Xe đi thẳng, ngang hay dọc, xa bao nhiêu cũng được.", ("XE", "Đi thẳng, bao xa cũng được"), "9/9/9/9/9/9/2R6/9/9/9", HET, [cham("c3", .45, 17)], nhan="QUÂN 1 / 7"),
 b("Gặp quân địch trên đường thì ăn, rồi đứng luôn vào chỗ đó. Quân nào cũng ăn như vậy.", None, "9/9/9/2p6/9/9/2R6/9/9/9", [3.2, 4.5, 1.35], [ten("c3", "c6", .02, "do"), di("c3c6", .3)]),
 b("Nhưng Xe không nhảy qua đầu ai hết. Có quân chắn là phải dừng.", None, "9/9/2n6/2P6/9/9/2R6/9/9/9", None, [vong("c6", luc=.45), cam("c7", luc=.7, cua="c3")]),
 b("Pháo đi y như Xe. Nhưng muốn ăn thì phải nhảy qua đúng một quân, giống chơi nhảy cóc.", ("PHÁO", "Muốn ăn phải nhảy qua 1 quân"), "9/9/2n6/9/9/2P6/9/2C6/9/9", [3.2, 4.5, 1.35], [vong("c4", luc=.52), di("c2c7", .64)], nhan="QUÂN 2 / 7"),
 b("Quân ở giữa gọi là cái ngòi, của bên nào cũng được. Không có ngòi thì Pháo đành đứng nhìn.", None, "9/9/2n6/9/9/9/9/2C6/9/9", None, [ten("c2", "c7", .5, "do"), cam("c4", luc=.72)]),
 b("Mã đi thẳng một ô, rồi chéo thêm một ô ra ngoài, nhìn giống chữ L.", ("MÃ", "Thẳng 1 ô, rồi chéo 1 ô"), "9/9/9/9/9/4N4/9/9/9/9", [4, 4, 1.55], [dict(k="duong", o=["e4", "e5", "f6"], luc=.12, dai=44, mau="vang")], nhan="QUÂN 3 / 7"),
 b("Đứng giữa bàn, Mã nhảy được tới tám chỗ.", ve=[cham("e4", .1, 8)]),
 b("Nhưng có quân đứng sát bên thì Mã bị cản chân, hết nhảy về hướng đó. Luật này người mới hay quên nhất.", ("CẢN CHÂN MÃ", "Luật hay bị quên nhất"), "9/9/9/9/4p4/4N4/9/9/9/9", None, [vong("e5", luc=.1, mau="do"), cam("d6", "f6", luc=.32, cua="e4"), cham("e4", .5, 6)]),
 b("Mẹo nhìn cho nhanh: chỗ ngay trước mặt Mã còn trống thì mới nhảy được.", ("MẸO NHÌN NHANH", "Trước mặt trống mới nhảy"), "9/9/9/9/9/4N4/9/9/9/9", None, [vong("e5", luc=.3, mau="xanh"), dict(k="duong", o=["e4", "e5", "f6"], luc=.6, dai=30, mau="vang")]),
 b("Tượng đi chéo đúng hai ô, và không bao giờ qua sông. Nó chỉ lo giữ nhà.", ("TƯỢNG", "Chéo 2 ô, không qua sông"), "9/9/9/9/9/9/9/4B4/9/9", [4, 2.8, 1.45], [cham("e2", .2, 4), vung("a5", "i4", "SÔNG", .5, "do", co=52, le=-.06)], nhan="QUÂN 4 / 7"),
 b("Có quân đứng giữa đường chéo thì Tượng cũng bị chặn luôn.", None, "9/9/9/9/9/9/3p5/4B4/9/9", None, [vong("d3", luc=.1, mau="do"), cam("c4", luc=.5, cua="e2")]),
 b("Sĩ đi chéo một ô, chỉ quanh quẩn trong cung như cận vệ.", ("SĨ", "Chéo 1 ô, chỉ ở trong cung"), "9/9/9/9/9/9/9/9/4A4/4K4", [4, 1.3, 2.1], [vung("d2", "f0", None, .02), cham("e1", .3, 4)], nhan="QUÂN 5 / 7"),
 b("Tướng đi thẳng một ô, cũng không được bước ra khỏi cung. Mất Tướng là hết ván.", ("TƯỚNG", "Thẳng 1 ô, chỉ ở trong cung"), "9/9/9/9/9/9/9/9/5K3/9", [4.7, 1.3, 2.0], [vung("d2", "f0", None, .02), cham("f1", .1, 3), cam("g1", luc=.42, cua="f1")], nhan="QUÂN 6 / 7"),
 b("Trong cung chỉ có chín chỗ đứng, nên Tướng ít đường chạy. Lúc nào cũng phải có quân canh.", ("CHỈ CÓ 9 CHỖ", "Tướng cần quân canh"), "9/9/9/9/9/9/9/4B4/4A4/3AK4", [4, 1.3, 2.0], [vung("d2", "f0", None, .05), vong("d0", "e1", "e2", luc=.7, mau="xanh")]),
 b("Cuối cùng là Tốt. Mỗi lần tiến một ô. Qua sông rồi thì được đi ngang thêm.", ("TỐT", "Chỉ tiến, không bao giờ lùi"), "9/9/9/9/9/4P4/9/9/9/9", [4, 4.7, 1.5], [di("e4e5", .35), cham("e5", .68, 3)], nhan="QUÂN 7 / 7"),
 b("Nhưng Tốt không bao giờ lùi. Đi là đi tới cùng!", ve=[cam("e4", luc=.3, cua="e5")]),
 b("Nhớ nhanh nhé: Xe đi thẳng, Pháo cần ngòi, Mã chữ L.", ("NHỚ NHANH", "Đọc theo một lần là nhớ"), S, HET, [vong("a0", "i0", luc=.28, toi=.5), vong("b2", "h2", luc=.52, toi=.78), vong("b0", "h0", luc=.8)], nhan="ÔN LẠI 7 QUÂN"),
 b("Tượng chéo hai, Sĩ chéo một, Tướng một bước, Tốt không lùi.", ve=[vong("c0", "g0", luc=.02, toi=.25), vong("d0", "f0", luc=.27, toi=.5), vong("e0", luc=.52, toi=.75), vong("a3", "c3", "e3", "g3", "i3", luc=.77)]),
 b("Đố bạn: lúc mới bày bàn, con Mã này nhảy được mấy chỗ?", ("ĐỐ BẠN", "Mã này nhảy được mấy chỗ?"), may=[2, 1.6, 1.9], ve=[vong("b0", luc=.35)], dem=5, nhan="THỬ TÀI"),
 b("Hai chỗ thôi. Muốn nhảy ngang thì con Tượng đứng sát bên cản chân rồi.", ("ĐÁP ÁN: 2 CHỖ", "Tượng nhà mình cản chân"), ve=[cham("b0", .02, 2), vong("c0", luc=.55, mau="do"), cam("d1", luc=.7, cua="b0")]),
 b("Bài sau: chiếu Tướng là gì, và vì sao có người thua mà không hiểu sao mình thua. Theo dõi kênh để xem tiếp nhé!", ("BÀI 2: LUẬT CHIẾU", "Theo dõi kênh để xem tiếp"), may=HET, nhan="HẾT BÀI 1"),
]

CHECK = "3ak4/9/9/9/9/r3R4/9/9/9/3K5"
bai2 = [
 b("Đang đánh ngon lành, tự nhiên người ta nói bạn thua. Ủa, sao lại thua?", ("ỦA, SAO THUA?", "Luật chiếu Tướng cho người mới"), "R3k4/7R1/9/9/9/9/9/9/9/3K5", HET, [vong("e9", luc=.5, mau="do")], nhan="DỄ HIỂU TỪ SỐ 0", kiem=dict(bi=True)),
 b("Xem hết clip này là bạn hiểu. Trước hết, nhớ một điều: cả ván cờ chỉ xoay quanh con Tướng.", ("CẢ VÁN VÌ TƯỚNG", "Hết đường cứu Tướng là thua"), S, None, [vong("e0", luc=.6), vong("e9", luc=.75, mau="do")]),
 b("Khi một quân sẵn sàng ăn Tướng ở nước sau, người ta gọi là chiếu Tướng.", ("CHIẾU TƯỚNG", "Dọa ăn Tướng ở nước sau"), "3ak4/9/9/9/9/r7R/9/9/9/3K5", None, [di("i4e4", .05), ten("e4", "e9", .5, "do")], nhan="PHẦN 1: CHIẾU", kiem=dict(chieu=True, ben="b")),
 b("Mã cũng chiếu được. Nó nhảy vào đây, nước sau là ăn Tướng.", ("MÃ CŨNG CHIẾU", "Nhìn theo hình chữ L"), "4k4/7c1/9/9/6N2/9/9/9/9/3K5", [5, 6.6, 1.35], [di("g5f7", .28), dict(k="duong", o=["f7", "f8", "e9"], luc=.6, dai=30, mau="do")], kiem=dict(chieu=True, ben="b")),
 b("Tốt qua sông cũng đừng xem thường. Đứng ngay trước mặt Tướng là chiếu luôn.", ("TỐT CŨNG CHIẾU", "Qua sông là nguy hiểm"), "4k4/5P3/9/9/9/9/9/9/9/3K5", [5, 6.6, 1.35], [di("f8e8", .4), vong("e9", luc=.75, mau="do")], kiem=dict(chieu=True, ben="b")),
 b("Chỉ có Tướng, Sĩ và Tượng là không chiếu được, vì ba loại này không được qua bên kia.", ("AI KHÔNG CHIẾU ĐƯỢC?", "Tướng, Sĩ và Tượng"), S, HET, [vong("e0", "d0", "f0", "c0", "g0", luc=.1)]),
 b("Có người hô chiếu, có người im re. Nên tới lượt mình, việc đầu tiên là xem Tướng mình có bị chiếu không.", ("KHÔNG AI NHẮC ĐÂU", "Tự nhìn Tướng của mình trước"), "4k4/7c1/5N3/9/9/9/9/9/9/3K5", [5, 6.6, 1.35], [vong("e9", luc=.55, mau="do")]),
 b("Bị chiếu là phải lo ngay, không được đi nước khác. Bạn có ba cách đỡ.", ("BỊ CHIẾU RỒI!", "Có 3 cách đỡ"), CHECK, [3, 6.2, 1.35], [ten("e4", "e9", 0, "do"), vong("e9", luc=.1, mau="do")], nhan="PHẦN 2: ĐỠ CHIẾU"),
 b("Cách một: cho Tướng né sang chỗ khác.", ("CÁCH 1: NÉ", "Tướng bước sang chỗ an toàn"), CHECK, [3, 6.2, 1.35], [ten("e4", "e9", 0, "do", toi=.4), di("e9f9", .45)], kiem=dict(chieu=False, ben="b")),
 b("Nhưng chỗ mới phải an toàn. Né vào chỗ vẫn bị ăn thì không được tính.", ("NÉ CHO ĐÚNG CHỖ", "Đứng đây vẫn bị ăn"), CHECK, [3, 6.2, 1.35], [ten("e4", "e8", .25, "do", ho=70), cam("e8", luc=.5)], kiem=dict(cam=["e9e8"], ben="b")),
 b("Cách hai: đem quân khác ra che.", ("CÁCH 2: CHE", "Lấy quân khác chắn ở giữa"), CHECK, [3, 6.2, 1.35], [ten("e4", "e9", 0, "do", toi=.4), di("d9e8", .45)], kiem=dict(chieu=False, ben="b")),
 b("Cách ba, sướng nhất: ăn luôn quân đang chiếu.", ("CÁCH 3: ĂN", "Ăn luôn quân đang chiếu"), CHECK, [3, 6.2, 1.35], [ten("e4", "e9", 0, "do", toi=.4), di("a4e4", .55)], kiem=dict(chieu=False, ben="b")),
 b("Riêng Pháo chiếu thì có thêm một chiêu: rút cái ngòi ra. Mất ngòi là Pháo tịt.", ("PHÁO CHIẾU?", "Rút ngòi ra là hết chiếu"), "4k4/4a4/9/9/9/9/9/4C4/9/3K5", HET, [ten("e2", "e9", .05, "do", toi=.6), vong("e8", luc=.35, toi=.62), di("e8d7", .64)], kiem=dict(chieu=False, ben="b")),
 b("Còn Mã chiếu thì cản chân nó. Đặt một quân sát bên là nó hết nhảy.", ("MÃ CHIẾU?", "Cản chân Mã là xong"), "4k4/7c1/5N3/9/9/9/9/9/9/3K5", [5, 6.6, 1.35], [dict(k="duong", o=["f7", "f8", "e9"], luc=.02, dai=20, toi=.45, mau="do"), di("h8f8", .5)], kiem=dict(chieu=False, ben="b")),
 b("Né không được, che không được, ăn cũng không được, thì gọi là chiếu bí. Hết cờ!", ("CHIẾU BÍ", "Hết cách đỡ là thua"), "4k4/7R1/9/9/R8/9/9/9/9/3K5", HET, [di("a5a9", .1), dau("CHIẾU BÍ!", .82)], nhan="PHẦN 3: CHIẾU BÍ", kiem=dict(bi=True)),
 b("Nhìn kỹ này. Xe này khóa hết hàng trên cùng. Xe kia khóa luôn hàng dưới. Tướng đứng đâu cũng dính.", ("VÌ SAO BÍ?", "Hai Xe khóa hai hàng"), ve=[vung("b9", "i9", None, .2, "do"), vung("a8", "g8", None, .5, "do"), vong("e9", luc=.8)]),
 b("Muốn làm được vậy thì cho hai Xe thay nhau leo thang. Chiếu, Tướng lùi. Chiếu nữa, lùi nữa. Hết chỗ lùi là bí.", ("HAI XE LEO THANG", "Chiêu thắng dễ học nhất"), "9/9/5k3/R8/1R7/9/9/9/9/3K5", [3, 6.4, 1.35], [di("b5b7", .3), di("f7f8", .42), di("a6a8", .54), di("f8f9", .66), di("b7b9", .82)], kiem=dict(bi=True)),
 b("Giờ tới ba chỗ người mới hay sai. Thứ nhất: hai Tướng không được nhìn thẳng mặt nhau.", ("HAI TƯỚNG ĐỐI MẶT", "Luật không cho phép"), "3k5/9/9/9/9/9/9/9/9/4K4", HET, [ten("e0", "d0", .4, ho=60), vung("d8", "d0", None, .62, "do"), cam("d0", luc=.75)], nhan="CHỖ HAY SAI 1 / 3", kiem=dict(cam=["e0d0"], ben="w")),
 b("Vì vậy con Mã đứng giữa này không nhảy đi được. Nó nhảy là hai Tướng thấy nhau ngay.", ("MÃ BỊ GHIM", "Nhảy đi là lộ mặt Tướng"), "4k4/9/9/9/9/4N4/9/9/9/4K4", None, [vong("e4", luc=.1), cam("d6", "f6", "g5", "g3", "f2", "d2", "c3", "c5", luc=.4)], kiem=dict(ghim="e4", ben="w")),
 b("Thứ hai: tới lượt mình mà hết nước đi, cũng là thua. Cờ vua thì hòa, còn cờ tướng thì không.", ("HẾT NƯỚC ĐI", "Không bị chiếu vẫn thua"), "3k5/2P6/9/9/4R4/9/9/9/9/4K4", [4, 6.6, 1.35], [vong("d9", luc=.12, mau="do"), cam("d8", "e9", luc=.35)], nhan="CHỖ HAY SAI 2 / 3", kiem=dict(het=True, ben="b")),
 b("Thứ ba: đang bị chiếu mà ham ăn quân khác. Nước đó sai luật, phải lo cho Tướng trước.", ("HAM ĂN QUÊN TƯỚNG", "Đi vậy là sai luật"), "3ak4/9/9/9/9/r3R4/9/9/P8/3K5", HET, [ten("e4", "e9", .02, "do"), ten("a4", "a1", .3), cam([0, 2.5], luc=.55)], nhan="CHỖ HAY SAI 3 / 3", kiem=dict(cam=["a4a1"], ben="b")),
 b("Thêm một luật nên biết: không được chiếu mãi không thôi. Bên chiếu phải đổi nước, không đổi là bị xử thua.", ("CẤM CHIẾU MÃI", "Bên chiếu phải đổi nước"), "4k4/9/9/9/3R5/9/9/9/9/5K3", [4, 6.4, 1.35], [di("d5e5", .12), di("e9d9", .25), di("e5d5", .38), di("d9e9", .51), di("d5e5", .64)], nhan="LUẬT NÊN BIẾT", kiem=dict(chieu=True, ben="b")),
 b("Đố bạn: Đỏ đi A hay đi B thì chiếu bí?", ("ĐỐ BẠN", "Đi A hay B là chiếu bí?"), "4k4/R8/9/9/7R1/9/9/9/9/3K5", HET, [ten("h5", "e5", .3, "vang", chu="A", ho=20, cho=.6), ten("h5", "h9", .5, "xanh", chu="B", ho=20, cho=.62)], dem=6, nhan="THỬ TÀI"),
 b("Đi A thì Tướng né sang bên, thoát mất.", ("A: CHƯA BÍ", "Tướng còn chỗ né"), "4k4/R8/9/9/7R1/9/9/9/9/3K5", None, [di("h5e5", .02), di("e9f9", .5)], kiem=dict(chieu=False, ben="b")),
 b("Đi B mới đúng. Hàng trên, hàng dưới đều bị khóa. Chiếu bí!", ("ĐÁP ÁN: B", "Hai Xe khóa hai hàng"), "4k4/R8/9/9/7R1/9/9/9/9/3K5", None, [di("h5h9", .05), dau("CHIẾU BÍ!", .85)], kiem=dict(bi=True)),
 b("Bài sau: ván đầu tiên nên đi nước gì, và ba lỗi làm mất quân oan. Theo dõi kênh để xem tiếp nhé!", ("BÀI 3: VÁN ĐẦU TIÊN", "Theo dõi kênh để xem tiếp"), S, HET, nhan="HẾT BÀI 2"),
]

VAL = "9/1R2C2N1/9/9/4P4/9/1P2B2A1/9/9/9"
LOI2 = "rnbakabnr/9/1c5c1/p1p1p1p1p/9/P8/2P1P1P1P/1C5C1/9/RNBAKABNR"
bai3 = [
 b("Biết đi quân rồi, mà ngồi vào bàn lại không biết đi gì trước? Làm theo bốn bước này.", ("ĐI GÌ TRƯỚC?", "4 bước mở đầu cho người mới"), S, HET, vao=True, nhan="VÁN ĐẦU TIÊN CỦA BẠN"),
 b("Bước một: kéo Pháo vào giữa. Nó nhắm thẳng con Tốt giữa của đối phương, phía sau là Tướng.", ("BƯỚC 1", "Kéo Pháo vào giữa"), ve=[di("h2e2", .1), ten("e2", "e6", .4, "do"), vong("e9", luc=.85, mau="do")], nhan="BƯỚC 1 / 4"),
 b("Đường giữa chạy thẳng tới Tướng, nên giữ được đường này là dễ đánh hơn.", ("ĐƯỜNG GIỮA", "Chạy thẳng tới Tướng"), ve=[vung("e1", "e8", None, .1)]),
 b("Đối phương cho Mã ra, giữ con Tốt đó. Bạn mà ăn thì Mã ăn lại Pháo.", ("ĐỐI PHƯƠNG ĐỠ", "Mã ra giữ Tốt giữa"), ve=[di("h9g7", .05), vong("e6", luc=.4, mau="xanh"), ten("g7", "e6", .7, "xanh", ho=120)], kiem=dict(giu=[["e6", "g7"]], ben="w")),
 b("Bước hai: mình cũng cho Mã ra, giữ Tốt giữa nhà mình.", ("BƯỚC 2", "Cho Mã ra giữ Tốt giữa"), ve=[di("h0g2", .15), vong("e3", luc=.65, mau="xanh")], nhan="BƯỚC 2 / 4", kiem=dict(giu=[["e3", "g2"]], ben="b")),
 b("Bên kia ra Xe. Bước ba: mình cũng đưa Xe ra đường trống. Để Xe ngủ trong góc là phí nhất.", ("BƯỚC 3", "Đưa Xe ra đường trống"), ve=[di("i9h9", .02), di("i0h0", .36), ten("h0", "h6", .62)], nhan="BƯỚC 3 / 4"),
 b("Bước bốn: cho nốt con Mã còn lại ra. Vậy là xong phần mở đầu!", ("BƯỚC 4", "Ra nốt con Mã còn lại"), ve=[di("b9c7", .02), di("b0c2", .3)], nhan="BƯỚC 4 / 4"),
 b("Nhớ một câu thôi: mỗi nước ra một quân mới, đừng đi mãi một con.", ("NHỚ MỘT CÂU", "Mỗi nước ra một quân mới"), ve=[vong("e2", "g2", "h0", "c2", luc=.3, mau="xanh")], nhan="MẸO MỞ ĐẦU"),
 b("Không thích kéo Pháo thì đẩy con Tốt này lên. Nó mở đường cho Mã nhảy ra.", ("CÁCH KHÁC", "Đẩy Tốt mở đường cho Mã"), S, None, [di("g3g4", .35), dict(k="duong", o=["h0", "h1", "g2"], luc=.62, dai=20, mau="xanh"), dict(k="duong", o=["g2", "g3", "f4"], luc=.8, dai=20, mau="xanh")]),
 b("Quân nào quý hơn? Tính cho dễ nhớ: Xe chín điểm, Pháo bốn rưỡi, Mã bốn.", ("QUÂN NÀO QUÝ?", "Nhớ điểm để đổi cho lời"), VAL, [4, 5.6, 1.15], [nhan(("b8", "9 điểm"), luc=.42), nhan(("e8", "4,5 điểm"), luc=.62), nhan(("h8", "4 điểm"), luc=.85)], nhan="ĐIỂM TỪNG QUÂN"),
 b("Tượng với Sĩ hai điểm. Tốt một điểm, qua sông rồi thì tính hai.", ve=[nhan(("b8", "9 điểm"), ("e8", "4,5 điểm"), ("h8", "4 điểm")), nhan(("e3", "2 điểm"), ("h3", "2 điểm"), luc=.1), nhan(("b3", "1 điểm"), ("e5", "Qua sông: 2"), luc=.55)]),
 b("Vậy nên đổi Xe lấy một con Mã là lỗ nặng. Còn Mã đổi Mã thì hòa vốn.", ("LỜI HAY LỖ?", "Cộng điểm là biết ngay"), ve=[vong("b8", "h8", luc=.12, mau="do", toi=.6), vong("h8", luc=.65, mau="xanh"), nhan(("b8", "9 điểm"), ("e8", "4,5 điểm"), ("h8", "4 điểm"), ("e3", "2 điểm"), ("h3", "2 điểm"), ("b3", "1 điểm"), ("e5", "Qua sông: 2"))]),
 b("Giờ tới ba lỗi mất quân oan. Lỗi một: thấy là ăn. Pháo nhảy qua ăn Mã ngay nước đầu, sướng chưa?", ("LỖI 1: THẤY LÀ ĂN", "Quên xem có ai giữ không"), S, HET, [di("h2h9", .7)], nhan="LỖI 1 / 3"),
 b("Xe người ta ăn lại ngay. Mất Pháo bốn rưỡi, được Mã có bốn. Lỗ!", ve=[di("i9h9", .05), dau("LỖ RỒI!", .85)]),
 b("Trước khi ăn, hỏi một câu: con đó có ai giữ không?", ("HỎI TRƯỚC KHI ĂN", "Con đó có ai giữ không?"), S, None, [ten("h2", "h9", .2, "do"), ten("i9", "h9", .6, "xanh", ho=95)]),
 b("Có quân giữ, mà con đó quý hơn con mình thì cứ ăn. Đổi Mã lấy Xe là lời to.", ("KHI NÀO CỨ ĂN?", "Mã 4 điểm đổi Xe 9 điểm"), "4k4/1n7/3r5/9/4N4/9/9/9/9/5K3", [4, 6.6, 1.35], [di("e5d7", .3), di("b8d7", .6), dau("LỜI TO!", .8, tot=1)]),
 b("Lỗi hai: không xem đối phương vừa đi gì. Họ kéo Pháo vào giữa, mình lại lo đẩy Tốt ngoài biên.", ("LỖI 2: KHÔNG NHÌN", "Đối phương vừa dọa gì?"), LOI2, HET, [di("h7e7", .4), di("i3i4", .78)], nhan="LỖI 2 / 3"),
 b("Bụp! Mất con Tốt giữa. Pháo của họ đứng ngay trước cửa nhà mình.", ("BỤP! MẤT TỐT", "Pháo họ tới trước cửa nhà"), ve=[di("e7e3", .02), vong("e3", luc=.5, mau="do")]),
 b("Đúng ra phải cho Mã ra giữ, như ở bước hai. Đối phương đi xong, hỏi ngay: họ đang nhắm con nào?", ("SỬA LẠI CHO ĐÚNG", "Hỏi: họ đang nhắm con nào?"), "rnbakabnr/9/1c2c4/p1p1p1p1p/9/P8/2P1P1P1P/1C5C1/9/RNBAKABNR", None, [di("h0g2", .1), vong("e3", luc=.35, mau="xanh")], kiem=dict(giu=[["e3", "g2"]], ben="b")),
 b("Lỗi ba: đem hết quân đi đánh, bỏ Tướng ở nhà một mình. Sĩ với Tượng sinh ra là để giữ nhà.", ("LỖI 3: BỎ NHÀ TRỐNG", "Giữ Sĩ, Tượng quanh Tướng"), "4k4/9/9/9/9/9/9/4B4/4A4/2BAK4", [4, 1.6, 1.6], [vung("d2", "f0", None, .3, "do", toi=.55), vong("e1", "d0", "e2", "c0", luc=.6, mau="xanh")], nhan="LỖI 3 / 3"),
 b("Đố bạn: Xe đỏ nên ăn Mã hay ăn Tốt?", ("ĐỐ BẠN", "Ăn Mã hay ăn Tốt?"), "2r1k4/9/2n6/9/9/2R3p2/9/9/9/3K5", [4, 5.6, 1.12], [ten("c4", "c7", .3, "vang", chu="?", cho=.5), ten("c4", "g4", .55, "xanh", chu="?", cho=.5)], dem=5, nhan="THỬ TÀI"),
 b("Ăn Tốt! Con Mã có Xe giữ phía sau. Ham ăn Mã là mất luôn chiếc Xe chín điểm.", ("ĐÁP ÁN: ĂN TỐT", "Mã có Xe đứng sau giữ"), ve=[di("c4g4", .02), ten("c9", "c7", .4, "do", ho=118), vong("c7", luc=.55, mau="do")]),
 b("Tóm lại, trước mỗi nước, tự hỏi ba câu. Tướng mình có sao không? Họ đang nhắm con nào? Mình đi xong có bị ăn lại không?", ("3 CÂU TỰ HỎI", "Trước mỗi nước đi"), S, HET, [vong("e0", luc=.36, toi=.56), vong("e3", luc=.58, toi=.76, mau="do"), di("h2e2", .78)], nhan="GHI NHỚ"),
 b("Đi chậm một chút cũng không sao. Hỏi đủ ba câu rồi hãy nhấc quân.", ("CỨ TỪ TỪ", "Hỏi xong rồi mới nhấc quân")),
 b("Xong rồi đó! Mở bàn ra đánh thử một ván đi. Kẹt chỗ nào, hỏi ngay dưới bình luận nhé!", ("ĐÁNH THỬ MỘT VÁN!", "Kẹt chỗ nào, hỏi bình luận"), may=HET, nhan="HẾT 3 BÀI NHẬP MÔN"),
]
KW = dict(nguon="vidIQ, YouTube, Việt Nam", ngay_do="27/12/2026")
AI = "Hình và giọng đọc do máy tính dựng (giọng tổng hợp). Mọi nước đi trong clip đều được máy kiểm đúng luật."
def seo(title, opts, desc, pk, kws, vol, tags, hs, pin, at):
    return dict(title=title, title_options=opts, description=desc, primary_keyword=pk, keywords=kws, keyword_data=KW | dict(luot_tim_moi_thang=vol), tags=tags, hashtags=hs, pinned_comment=pin, publish_at=at)
out = [
 dict(id="NM01", so="Bài 1/3", nhan="DỄ HIỂU TỪ SỐ 0", nhip=bai1,
  bia=dict(the="9/9/9/9/9/2R1C1N2/9/1B1A1K1P1/9/9", may=[4, 3, 1.28], chu=["7 QUÂN CỜ", "ĐI THẾ NÀO?"], duoi="Người mới xem là hiểu"),
  seo=seo("Cách chơi cờ tướng cho người mới: 7 quân cờ đi thế nào? | Bài 1 #Shorts",
   ["Học cờ tướng từ số 0: nhớ cách đi 7 quân trong 3 phút | Bài 1 #Shorts", "Cờ tướng cơ bản: Xe, Pháo, Mã, Tượng, Sĩ, Tướng, Tốt đi sao? #Shorts"],
   "Cách chơi cờ tướng cho người chưa biết gì: xem một clip là đi được cả 7 quân. Quân nào cũng dán tên tiếng Việt, khỏi cần đọc chữ Hán.\n\nTrong bài này:\n• Bàn cờ: sông, cung, quân đứng ở giao điểm\n• Xe đi thẳng, bao xa cũng được\n• Pháo muốn ăn phải nhảy qua đúng một quân\n• Mã đi chữ L và luật cản chân Mã\n• Tượng chéo hai ô, không qua sông\n• Sĩ, Tướng ở trong cung\n• Tốt qua sông được đi ngang, không bao giờ lùi\n\nLoạt 3 bài nhập môn:\nBài 1: 7 quân cờ đi thế nào\nBài 2: Chiếu Tướng, chiếu bí và những chỗ hay sai\nBài 3: Ván đầu tiên đi gì, 3 lỗi mất quân oan\n\n" + AI + "\n\n#CoTuong #CachChoiCoTuong #HocCoTuong #CoTuongCoBan #Shorts",
   "cách chơi cờ tướng", ["cách chơi cờ tướng", "học cờ tướng", "cờ tướng cơ bản", "cờ tướng cho người mới", "luật cờ tướng"],
   {"cách chơi cờ tướng": 18827, "học cờ tướng": 21429, "cờ tướng cơ bản": 7581, "cờ tướng": 487407},
   ["cách chơi cờ tướng", "cách chơi cờ tướng cho người mới", "học cờ tướng", "học chơi cờ tướng", "cờ tướng cơ bản", "hướng dẫn chơi cờ tướng", "cách đi quân cờ tướng", "luật cờ tướng", "cản chân mã", "cờ tướng cho người mới bắt đầu", "cờ tướng", "how to play chinese chess", "xiangqi"],
   ["#CoTuong", "#CachChoiCoTuong", "#HocCoTuong", "#CoTuongCoBan", "#Shorts"],
   "Quân nào bạn thấy khó nhớ nhất? Bình luận tên quân đó nhé 👇 Bài 2 dạy chiếu Tướng và chiếu bí.", "2026-12-27T22:00:00+07:00")),
 dict(id="NM02", so="Bài 2/3", nhan="DỄ HIỂU TỪ SỐ 0", nhip=bai2,
  bia=dict(the="1R2k4/7R1/9/9/9/9/9/9/9/9", may=[4, 7.6, 1.25], chu=["ỦA, SAO THUA?", "CHIẾU BÍ LÀ GÌ"], duoi="Luật chiếu cho người mới", ve=[dict(k="vong", o=["e9"], mau="do"), dict(k="vung", o=["c9", "h9"], mau="do")]),
  seo=seo("Học cờ tướng: chiếu Tướng, chiếu bí là gì? 3 chỗ người mới hay sai | Bài 2 #Shorts",
   ["Luật cờ tướng cho người mới: bị chiếu thì đỡ thế nào? | Bài 2 #Shorts", "Đang đánh tự nhiên thua? Luật cờ tướng người mới hay quên | Bài 2 #Shorts"],
   "Học cờ tướng bài 2: đang đánh ngon lành mà người ta nói bạn thua, vì sao? Clip này giải thích chiếu Tướng và chiếu bí bằng hình, người chưa biết gì cũng hiểu.\n\nTrong bài này:\n• Chiếu Tướng là gì\n• 3 cách đỡ: né, che, ăn. Pháo chiếu thì rút ngòi, Mã chiếu thì cản chân\n• Chiếu bí là gì, và chiêu hai Xe leo thang\n• 3 chỗ hay sai: hai Tướng đối mặt, hết nước đi là thua, bị chiếu mà ham ăn\n• Câu đố: đi A hay B thì chiếu bí?\n\nLoạt 3 bài nhập môn:\nBài 1: 7 quân cờ đi thế nào\nBài 2: Chiếu Tướng, chiếu bí và những chỗ hay sai\nBài 3: Ván đầu tiên đi gì, 3 lỗi mất quân oan\n\n" + AI + "\n\n#CoTuong #HocCoTuong #LuatCoTuong #ChieuBi #Shorts",
   "học cờ tướng", ["học cờ tướng", "luật cờ tướng", "chiếu bí", "chiếu tướng", "cách chơi cờ tướng", "cờ tướng cơ bản"],
   {"học cờ tướng": 21429, "cách chơi cờ tướng": 18827, "cờ tướng cơ bản": 7581, "cờ tướng": 487407},
   ["học cờ tướng", "luật cờ tướng", "cờ tướng luật", "chiếu tướng", "chiếu bí", "chiếu bí cờ tướng", "hai tướng đối mặt", "cách chơi cờ tướng", "cờ tướng cơ bản", "cờ tướng cho người mới", "hướng dẫn chơi cờ tướng", "cờ tướng", "xiangqi"],
   ["#CoTuong", "#HocCoTuong", "#LuatCoTuong", "#ChieuBi", "#Shorts"],
   "Câu đố trong clip bạn chọn A hay B lúc chưa xem đáp án? Nói thật nhé 😄", "2026-12-28T22:00:00+07:00")),
 dict(id="NM03", so="Bài 3/3", nhan="VÁN ĐẦU TIÊN CỦA BẠN", nhip=bai3,
  bia=dict(the="dau", may=[5.2, 1.7, 1.6], chu=["ĐI GÌ TRƯỚC?", "4 BƯỚC MỞ ĐẦU"], duoi="Thêm 3 lỗi mất quân oan", ve=[dict(k="ten", m=["h2", "e2"], mau="do", ho=70)]),
  seo=seo("Cờ tướng cơ bản: ván đầu tiên đi gì? 4 bước mở đầu, 3 lỗi mất quân | Bài 3 #Shorts",
   ["Người mới chơi cờ tướng nên đi nước gì trước? | Bài 3 #Shorts", "Học cờ tướng: 4 nước khai cuộc dễ nhớ cho người mới | Bài 3 #Shorts"],
   "Cờ tướng cơ bản bài 3: biết đi quân rồi mà ngồi vào bàn không biết đi gì trước? Làm theo 4 bước mở đầu này, rồi tránh 3 lỗi làm mất quân oan.\n\nTrong bài này:\n• 4 bước mở đầu: Pháo vào giữa, ra Mã, ra Xe, ra nốt Mã\n• Điểm từng quân để biết đổi lời hay lỗ (cách tính quen thuộc, chỉ để ước lượng)\n• Lỗi 1: thấy là ăn\n• Lỗi 2: không nhìn nước đối phương vừa đi\n• Lỗi 3: bỏ Tướng ở nhà một mình\n• Câu đố: Xe nên ăn Mã hay ăn Tốt?\n• 3 câu tự hỏi trước mỗi nước đi\n\nLoạt 3 bài nhập môn:\nBài 1: 7 quân cờ đi thế nào\nBài 2: Chiếu Tướng, chiếu bí và những chỗ hay sai\nBài 3: Ván đầu tiên đi gì, 3 lỗi mất quân oan\n\n" + AI + "\n\n#CoTuong #CoTuongCoBan #KhaiCuocCoTuong #HocCoTuong #Shorts",
   "cờ tướng cơ bản", ["cờ tướng cơ bản", "khai cuộc cờ tướng", "học cờ tướng", "cách chơi cờ tướng", "cờ tướng cho người mới"],
   {"cờ tướng khai cuộc": 38705, "học cờ tướng": 21429, "cách chơi cờ tướng": 18827, "cờ tướng cơ bản": 7581},
   ["cờ tướng cơ bản", "khai cuộc cờ tướng", "cờ tướng khai cuộc", "học cờ tướng", "cách chơi cờ tướng", "cách chơi cờ tướng giỏi", "pháo đầu", "cờ tướng cho người mới", "hướng dẫn chơi cờ tướng", "lỗi người mới chơi cờ tướng", "cờ tướng", "xiangqi"],
   ["#CoTuong", "#CoTuongCoBan", "#KhaiCuocCoTuong", "#HocCoTuong", "#Shorts"],
   "Bạn hay dính lỗi nào nhất: 1, 2 hay 3? Bình luận số nhé 👇", "2026-12-29T22:00:00+07:00")),
]
json.dump(out, open(Path(__file__).with_name("bai.json"), "w"), ensure_ascii=False, indent=1)
