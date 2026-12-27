"""Soạn loạt 30 Shorts "Thế cờ khó" (TK01–TK30): sửa lời ở đây rồi chạy tệp này để ghi lại bai.json.

du_kien.json là đường giải do máy cờ chứng minh (FEN, từng nước, số nước đáp hợp lệ, nước Đen đang dọa). Mỗi dòng lời giải ứng với
một nước Đỏ; dấu | ngăn phần nói về nước Đỏ và phần nói về nước đáp của Đen, để quân di chuyển đúng lúc MC đọc tới.
"""
import json
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
FACT = json.loads((HERE / "du_kien.json").read_text())
SO = "không một hai ba bốn năm sáu bảy".split()
DAY = date(2026, 12, 28)

# mã: (hai dòng chữ hook, lời hook, các dòng lời giải, tiêu đề, dòng lớn trên bìa)
V = {
"TK01": (("BỎ XE NGAY?", "Còn hai Xe, bỏ một con"), "Đỏ còn đủ hai Xe. Vậy mà cách thắng nhanh nhất lại là bỏ bớt một con.", [
  "Thí Xe! Xe lao thẳng vào mặt Tướng. | Đen chỉ có một nước, là Tướng ăn Xe.",
  "Pháo bỏ đi ăn Tượng, mở chân cho con Mã trong góc. Mã chiếu! | Tướng phải chạy lên.",
  "Xe giữa lao tới sát Tướng. Tướng không dám ăn, vì ăn là lộ mặt Tướng Đỏ. Chiếu bí!"],
  "Cờ thế khó: thí Xe ngay nước đầu, chiếu bí 3 nước", "BỎ XE NGAY?"),
"TK02": (("ĐI SAI LÀ THUA", "Đen sắp chiếu bí bằng Tốt"), "Đen sắp chiếu bí bằng Tốt. Đỏ chỉ có một nước để thắng, đi khác là thua.", [
  "Mã nhảy vào cung, tự làm ngòi cho Pháo chiếu. | Đen chỉ còn cách kéo Tượng về chắn.",
  "Tốt bước sang, chiếu tiếp. | Có Mã giữ Tốt, Tướng phải né vào giữa.",
  "Mã lùi về. Giờ chính con Tượng lại thành ngòi cho Pháo! | Tượng phải bỏ chạy.",
  "Con Mã thứ hai nhảy vào. Hai Mã một Tốt khóa kín cung. Chiếu bí!"],
  "Cờ thế khó: hai Mã một Tốt khóa cung, chiếu bí 4 nước", "ĐI SAI LÀ THUA"),
"TK03": (("CÒN MỘT NHỊP", "Xe Đen sắp chiếu bí"), "Xe Đen chỉ cần một nước nữa là chiếu bí. Đỏ phải ra tay trước.", [
  "Xe xuống sát đáy, chiếu. | Tướng chỉ còn một chỗ để bước lên.",
  "Xe chui luôn ra sau lưng Tướng. Bỏ Xe! | Tướng buộc phải quay lại ăn.",
  "Giờ Pháo mới ăn Xe Đen, lấy Sĩ làm ngòi mà chiếu. | Sĩ phải tránh ra.",
  "Mã nhảy lên đứng trước Pháo. Đây là đòn Mã hậu Pháo, chiếu bí!"],
  "Giải cờ thế: thí Xe rồi Mã hậu Pháo, chiếu bí 4 nước", "MÃ HẬU PHÁO"),
"TK04": (("CHỈ CÓ 9 QUÂN", "Mà vẫn không dễ"), "Trên bàn chỉ còn chín quân. Nhìn thì dễ, nhưng Đen đang dọa chiếu bí.", [
  "Xe xuống đáy, chiếu. | Tướng bước lên.",
  "Xe sang ngang, chiếu từ sau lưng. Có Mã giữ nên Tướng không dám ăn, | phải né vào giữa.",
  "Pháo kéo vào giữa, lấy chính con Mã làm ngòi. | Tướng ăn luôn con Mã!",
  "Trúng kế rồi! Con Mã còn lại nhảy vào trước Pháo. Mã hậu Pháo, chiếu bí!"],
  "Cờ thế 9 quân: bỏ một Mã, chiếu bí 4 nước", "CHỈ CÒN 9 QUÂN"),
"TK05": (("AI KẾT LIỄU?", "Một quân đứng im từ đầu"), "Quân quyết định thế này đứng im từ đầu tới cuối. Bạn đoán ra quân nào không?", [
  "Pháo xuống góc, chiếu. | Tượng Đen bay lên để bỏ ngòi.",
  "Xe theo xuống ngay, chiếu tiếp. | Sĩ giữa phải lùi về chắn.",
  "Giờ thí Xe! Xe đâm thẳng vào giữa cung. | Sĩ còn lại ăn Xe, lộ bốn bị mở toang.",
  "Xe ăn Sĩ, chiếu. Tướng Đen không dám ăn lại, vì Tướng Đỏ đứng canh từ dưới nhà. Chiếu bí!"],
  "Cờ thế khó: quân kết liễu là Tướng Đỏ, chiếu bí 4 nước", "AI KẾT LIỄU?"),
"TK06": (("HAI XE, HAI PHÁO", "Bỏ quân nào trước?"), "Đỏ có hai Xe, hai Pháo. Muốn thắng nhanh nhất thì phải bỏ quân nào trước?", [
  "Bỏ Xe! Xe giữa lao vào miệng Tướng. | Tướng ăn Xe.",
  "Xe còn lại lên hàng tám, chiếu. | Tướng phải bước lên nữa.",
  "Pháo tiến lên chiếu ngang, lấy Mã làm ngòi. | Tướng hết đường, đành ăn Mã.",
  "Pháo thứ hai nhích một bước. Hai Pháo chồng nhau, gọi là trùng Pháo. Chiếu bí!"],
  "Giải cờ thế: bỏ Xe, bỏ Mã, trùng Pháo chiếu bí 4 nước", "BỎ QUÂN NÀO?"),
"TK07": (("KHÔNG CHIẾU", "Mà vẫn thắng nhanh nhất"), "Nước hay nhất ở đây không chiếu, cũng không ăn quân nào. Bạn tìm ra không?", [
  "Pháo Đỏ bỏ đi thật xa. Nó vừa rút mất ngòi của Pháo Đen ngoài biên. | Đen đâm Xe xuống chiếu.",
  "Tướng ăn luôn Xe. | Đen kéo Tượng về giữa, nhưng muộn rồi.",
  "Tốt xuống đáy, chiếu. | Sĩ phải ăn Tốt.",
  "Mã nhảy vào ăn Pháo, chiếu bí! Pháo biên mất ngòi rồi, không ăn lại Mã được."],
  "Cờ thế khó: nước lặng rút ngòi Pháo, chiếu bí 4 nước", "KHÔNG CẦN CHIẾU"),
"TK08": (("MÃ, PHÁO, TỐT", "Đủ để chiếu bí không?"), "Đỏ chỉ còn một Mã, một Pháo, một Tốt để tấn công. Vậy có đủ chiếu bí không?", [
  "Tốt bước sang trước mặt Tướng. | Có Mã giữ, Tướng không dám ăn, phải né.",
  "Tốt xuống tận đáy, tự nộp mạng! | Tướng buộc phải ăn.",
  "Mã nhảy lên chiếu. | Tướng chỉ còn một chỗ để bước.",
  "Pháo kéo sang đúng lộ Tướng, mượn Sĩ Đen làm ngòi. Chiếu bí!"],
  "Cờ thế khó: Mã Pháo Tốt có đủ chiếu bí? Giải trong 4 nước", "ĐỦ CHIẾU BÍ?"),
"TK09": (("ĐI SAI LÀ THUA", "Đen đang dọa chiếu bí"), "Đen đang dọa chiếu bí. Đỏ đi sai một nước là thua.", [
  "Pháo xuống góc, chiếu. | Mã Đen lùi về đỡ.",
  "Thí Xe ngay sát Tướng! | Sĩ buộc phải ăn.",
  "Pháo nhảy vào ăn Tượng, chiếu tiếp. | Sĩ lại phải chạy về giữa.",
  "Mã nhảy vào giữa Pháo và Tướng. Mã hậu Pháo nằm ngang, chiếu bí!"],
  "Thế cờ khó: thí Xe, Mã hậu Pháo nằm ngang, chiếu bí 4 nước", "MỘT NƯỚC DUY NHẤT"),
"TK10": (("ĐỪNG VỘI CHIẾU", "Nhanh nhất là nước lặng"), "Ở thế này, chiếu ngay chưa phải là nhanh nhất. Vậy Đỏ nên đi gì?", [
  "Xe chỉ nhích ngang một ô, rồi dọa lên hàng tám. | Đen đem Tốt ra chiếu trả.",
  "Tướng ăn Tốt, vẫn bình tĩnh. | Đen vội kéo Sĩ lên.",
  "Xe lên hàng tám, chiếu. | Tướng phải lùi về đáy.",
  "Mã nhảy vào đứng cạnh Pháo. Mã hậu Pháo, chiếu bí!"],
  "Giải cờ thế: đừng vội chiếu, nước lặng thắng trong 4 nước", "ĐỪNG VỘI CHIẾU"),
"TK11": (("VỪA ĐỠ, VỪA BÍ", "Nước cuối đẹp nhất loạt"), "Nước cuối của thế này vừa đỡ chiếu, vừa chiếu bí. Bạn thấy được không?", [
  "Xe sang chiếu. | Đen chỉ có một nước, lên Sĩ che.",
  "Xe tránh qua, lộ Pháo phía sau. Sĩ vừa che lại thành ngòi! | Đen phải rút Sĩ.",
  "Đỏ đưa Sĩ mình ra làm ngòi. Pháo lại chiếu. | Đen lại lên Sĩ.",
  "Thí Xe sát mặt Tướng! | Đen phải ăn, và chiếu ngược lại Đỏ.",
  "Sĩ Đỏ lùi về che Tướng, mở luôn đường Pháo. Chiếu bí!"],
  "Cờ thế khó: nước cuối vừa đỡ vừa chiếu bí, giải 5 nước", "VỪA ĐỠ VỪA BÍ"),
"TK12": (("ĐEN DỌA BÍ RỒI", "Chỉ một nước cứu được"), "Đen dọa chiếu bí tới nơi. Chỉ một nước cứu được Đỏ, mà còn thắng luôn.", [
  "Mã nhảy vào chiếu. | Tướng phải né sang cánh.",
  "Xe sang trước mặt Tướng, chiếu. | Tướng quay lại giữa.",
  "Xe bỏ đi, mở chân cho Mã. Mã chiếu! | Tướng lại phải né.",
  "Xe ăn Sĩ, chiếu từ dưới đáy. | Tướng phải bước lên.",
  "Mã lùi về ngay trước Pháo. Mã hậu Pháo, chiếu bí!"],
  "Giải cờ thế: một nước cứu Đỏ, chiếu bí 5 nước", "MỘT NƯỚC CỨU ĐỎ"),
"TK13": (("XE ĐEN HẠI TƯỚNG", "Làm sao bắt nó tự hại?"), "Có một cách bắt Xe Đen tự tay hại Tướng nhà mình. Bạn tìm ra không?", [
  "Pháo xuống góc, chiếu. | Xe Đen chạy về đỡ.",
  "Thí Xe ăn Sĩ! | Tướng bước lên ăn lại.",
  "Xe thứ hai vào chiếu, có Tốt giữ. | Tướng phải lùi.",
  "Xe ăn nốt Sĩ, chiếu. | Tướng lại phải lên.",
  "Xe lùi một bước. Tướng muốn về đáy thì chính Xe Đen làm ngòi cho Pháo. Chiếu bí!"],
  "Cờ thế khó: bắt Xe Đen tự hại Tướng, chiếu bí 5 nước", "XE ĐEN HẠI TƯỚNG"),
"TK14": (("BỎ PHÁO, BỎ XE", "Rồi mới thắng"), "Đỏ phải bỏ một Pháo, bỏ một Xe, rồi mới thắng. Theo kịp không?", [
  "Bỏ Pháo! Pháo nhảy xuống đáy chiếu, | Tượng phải ăn.",
  "Mã nhảy vào chiếu. | Đen lùi Mã về cản chân, nước đỡ duy nhất.",
  "Bỏ luôn Xe! Xe ăn Pháo, | Tướng phải ăn lại.",
  "Xe cuối cùng phóng một mạch xuống đáy. | Xe Đen vội về che.",
  "Xe ăn Xe, chiếu bí! Con Mã Đỏ khóa mất chỗ chạy của Tướng."],
  "Cờ thế khó: bỏ Pháo, bỏ Xe rồi chiếu bí 5 nước", "BỎ PHÁO, BỎ XE"),
"TK15": (("CÒN ĐÚNG 1 MÃ", "Mà vẫn chiếu bí"), "Đỏ sẽ bỏ hai Xe, bỏ cả một Mã. Còn đúng một con Mã, mà vẫn thắng.", [
  "Xe xuống đáy, chiếu. | Tướng chỉ có nước bước lên.",
  "Thí Xe thứ nhất! | Sĩ phải ăn.",
  "Thí luôn Mã! | Xe Đen ăn Mã, mà Pháo Đen lại thành chiếu Đỏ.",
  "Thí nốt Xe thứ hai, vừa đỡ vừa chiếu lại! | Pháo Đen buộc phải ăn.",
  "Đỏ còn đúng một con Mã. Nó nhảy vào ăn Sĩ, chiếu bí!"],
  "Cờ thế khó: bỏ hai Xe một Mã, còn đúng một Mã vẫn chiếu bí", "CÒN ĐÚNG 1 MÃ"),
"TK16": (("QUÂN NÀO ĐI TRƯỚC?", "Hai Xe, hai Pháo, một Mã"), "Hai Xe, hai Pháo, một Mã cùng muốn đánh. Quân nào phải đi trước?", [
  "Mã nhảy vào góc cung, làm ngòi cho Pháo chiếu. | Xe Đen vội về che.",
  "Thí Xe ăn Sĩ giữa! | Sĩ kia ăn lại.",
  "Pháo thứ hai xuống đáy, mượn Tượng Đen làm ngòi. | Sĩ phải quay về.",
  "Xe ăn Sĩ, chiếu. | Tướng phải bước lên.",
  "Xe lùi một bước, có Mã giữ. Tướng hết đường, chiếu bí!"],
  "Giải cờ thế: hai Xe hai Pháo một Mã, quân nào đi trước?", "AI ĐI TRƯỚC?"),
"TK17": (("CỨU TƯỚNG ĐỎ", "Xe Đen sắp chiếu bí"), "Xe Đen còn một nước nữa là chiếu bí. Đỏ phải đánh thế nào?", [
  "Tốt ăn Sĩ, chiếu. | Sĩ kia ăn lại Tốt.",
  "Xe ăn tiếp Sĩ, chiếu. | Tướng né sang cánh.",
  "Xe xuống đáy, chiếu. | Tướng chỉ còn nước bước lên.",
  "Pháo lên đứng trước Pháo. Trùng Pháo chiếu ngang! | Tướng phải lên thêm một ô.",
  "Xe vòng ra sau lưng, chiếu bí! Muốn né vào giữa thì đụng mặt Tướng Đỏ."],
  "Cờ thế khó: trùng Pháo chiếu ngang, chiếu bí 5 nước", "TRÙNG PHÁO"),
"TK18": (("ĐUA TỪNG NHỊP", "Hai bên thi nhau chiếu"), "Thế này hai bên thi nhau chiếu. Ai nhanh hơn một nhịp thì thắng.", [
  "Mã vào sát cung, chưa chiếu gì. | Đen chiếu trước bằng Xe.",
  "Xe rút về che Tướng, mở chân cho Mã. Vừa đỡ, vừa chiếu! | Xe Đen ăn Mã, lại thành chiếu Đỏ.",
  "Xe phóng ngược lên đáy, thoát chiếu mà vẫn chiếu. | Tướng phải ăn Xe.",
  "Xe còn lại xuống đáy, chiếu. | Xe Đen chạy về che.",
  "Xe ăn Xe. Đỏ nhanh hơn một nhịp, chiếu bí!"],
  "Cờ thế khó: hai bên thi nhau chiếu, Đỏ thắng 5 nước", "ĐUA TỪNG NHỊP"),
"TK19": (("LÙI ĐỂ THẮNG", "Vừa chiếu, vừa bắt Xe"), "Có một nước lùi Xe, vừa chiếu Tướng, vừa bắt luôn Xe Đen. Nhìn ra chưa?", [
  "Xe lùi một mạch, mở chân cho Mã chiếu, mà vẫn nhắm Xe Đen! | Tướng chạy về đáy.",
  "Xe ăn Xe, chiếu tiếp. | Sĩ lên che.",
  "Xe ăn luôn Sĩ. | Tướng phải né vào giữa.",
  "Mã thứ hai nhảy vào, chiếu. | Tướng bước lên.",
  "Xe ăn Tượng ngay trước mặt Tướng, có Mã giữ. Chiếu bí!"],
  "Giải cờ thế: lùi Xe vừa chiếu vừa bắt Xe, thắng 5 nước", "LÙI ĐỂ THẮNG"),
"TK20": (("23 QUÂN RỐI MÙ", "Đường thắng chỉ có một"), "Hai mươi ba quân rối mù. Đỏ phải chiếu liên tục, lệch một nước là thua.", [
  "Mã nhảy vào chiếu. | Tướng chỉ có một chỗ để né.",
  "Xe vào đúng lộ Tướng, chiếu. | Sĩ phải lên che.",
  "Thí Xe ăn Sĩ! | Pháo Đen buộc phải ăn lại.",
  "Pháo giữa sang ngang, lấy chính Pháo Đen làm ngòi. | Pháo Đen bỏ chạy, ăn được con Sĩ.",
  "Nhưng Pháo thứ hai đã vào kịp. Trùng Pháo, chiếu bí!"],
  "Cờ thế 23 quân rối mù: đường thắng chỉ có một, giải 5 nước", "23 QUÂN RỐI MÙ"),
"TK21": (("BỎ CẢ HAI XE", "Bỏ thêm một Tốt"), "Bỏ một Tốt, bỏ cả hai Xe, rồi một phát Pháo là xong. Thứ tự thế nào?", [
  "Tốt nộp mạng trước. | Tướng phải ăn.",
  "Xe thứ nhất vào chiếu. | Tướng lùi về đáy.",
  "Thí luôn Xe đó! | Tướng lại phải ăn.",
  "Xe thứ hai vào chiếu tiếp. | Tướng lại phải lùi.",
  "Thí nốt Xe thứ hai! | Tướng ăn hết sạch.",
  "Giờ Pháo mới ra tay, mượn Sĩ Đen làm ngòi. Chiếu bí!"],
  "Cờ thế khó: bỏ Tốt, bỏ cả hai Xe, chiếu bí 6 nước", "BỎ CẢ HAI XE"),
"TK22": (("HAI MÃ ĐUỔI TƯỚNG", "Chạy vòng quanh cung"), "Đen dọa chiếu bí rồi. Đỏ phải đuổi Tướng Đen chạy không ngừng nghỉ.", [
  "Mã nhảy ra góc, làm ngòi cho Pháo chiếu. | Pháo Đen về che.",
  "Thí Xe xuống đáy! | Tướng phải ăn.",
  "Mã quay lại, Pháo chiếu tiếp. | Tướng phải lên.",
  "Mã ăn Tốt, chiếu. | Tướng lên nữa.",
  "Mã tránh ra, mở chân cho Mã thứ hai. | Tướng né vào giữa.",
  "Mã quay lại lần cuối. Hai Mã kẹp Tướng, chiếu bí!"],
  "Cờ thế khó: hai Mã đuổi Tướng quanh cung, chiếu bí 6 nước", "HAI MÃ ĐUỔI TƯỚNG"),
"TK23": (("PHÁO ĐỨNG IM", "Mà chiếu tới hai lần"), "Khẩu Pháo ở nhà không hề nhúc nhích, mà chiếu được tới hai lần. Làm sao?", [
  "Mã nhảy ra, mở đường cho Pháo phía sau. Chiếu! | Sĩ tránh đi.",
  "Xe vào lộ Tướng, chiếu tiếp. | Pháo Đen chen vào đỡ.",
  "Thí Xe ăn Sĩ! | Sĩ kia ăn lại.",
  "Xe ăn Mã, lại lộ Pháo phía sau. | Tướng né vào giữa.",
  "Mã ăn Pháo, chiếu. | Tướng phải bước lên.",
  "Xe lên hàng tám. Chiếu bí!"],
  "Giải cờ thế: Pháo đứng im chiếu hai lần, thắng 6 nước", "PHÁO ĐỨNG IM"),
"TK24": (("ÉP TỪNG BƯỚC", "Lệch một nước là thua"), "Đỏ phải ép Tướng Đen đi đúng từng ô một. Lệch một nước là thua.", [
  "Xe xuống đáy, chiếu. | Sĩ phải về che.",
  "Tốt đâm vào giữa cung. | Tướng ăn Tốt.",
  "Xe quay lại, chiếu. | Tướng phải lên.",
  "Mã nhảy vào, chiếu. | Tướng né sang cánh.",
  "Thí Xe! | Mã Đen buộc phải ăn.",
  "Pháo ăn Pháo dưới đáy, mượn con Mã vừa ăn làm ngòi. Chiếu bí!"],
  "Cờ thế khó: ép Tướng từng bước, chiếu bí 6 nước", "ÉP TỪNG BƯỚC"),
"TK25": (("HAI QUÂN CÙNG CHIẾU", "Nước cuối tìm ra không?"), "Nước cuối, hai quân cùng chiếu một lúc. Bạn tìm được đường tới đó không?", [
  "Xe xuống đáy, chiếu. | Pháo Đen lùi về che.",
  "Thí Xe ăn Pháo! | Tướng phải ăn lại.",
  "Xe kia ăn Sĩ, chiếu. | Tướng bước lên.",
  "Pháo vào lộ Tướng, lấy Mã làm ngòi. | Sĩ phải chen vào.",
  "Xe lùi một bước, chiếu. | Tướng phải về đáy.",
  "Mã nhảy đi, cả Mã lẫn Pháo cùng chiếu. Chiếu bí!"],
  "Cờ thế khó: Mã và Pháo cùng chiếu một lúc, thắng 6 nước", "CHIẾU ĐÔI"),
"TK26": (("ĐỂ ĐEN CHIẾU", "Đỏ vẫn thắng"), "Đen được chiếu liền hai lần, mà Đỏ vẫn thắng. Nhờ đúng nước đầu tiên.", [
  "Xe xuống đáy, chưa chiếu mà đã dọa kết liễu. | Đen đem Xe ra chiếu trước.",
  "Tướng né vào giữa. | Xe Đen xuống tận đáy, chiếu tiếp.",
  "Tướng ăn luôn Xe. | Đen đưa Xe kia xuống, nhưng chậm rồi.",
  "Xe Đỏ tự nộp mạng sát Tướng. | Tướng phải ăn.",
  "Tốt xuống đáy, làm ngòi cho Pháo. | Tượng phải về che.",
  "Tốt bước ngang một ô. Chiếu bí!"],
  "Giải cờ thế: để Đen chiếu hai lần, Đỏ vẫn thắng 6 nước", "ĐỂ ĐEN CHIẾU?"),
"TK27": (("HAI PHÁO, MỘT MÃ", "Phối hợp kiểu gì?"), "Hai Pháo ở hai bên cánh, một con Mã chạy giữa. Đỏ thắng kiểu gì đây?", [
  "Pháo phóng xuống góc, chiếu. | Tượng phải bay đi.",
  "Tốt xuống đáy nộp mạng. | Tướng phải ăn.",
  "Thí luôn Xe! | Sĩ Đen ăn Xe.",
  "Pháo thứ hai vào lộ Tướng, mượn Sĩ làm ngòi. | Sĩ phải tránh.",
  "Mã nhảy vào làm ngòi. | Xe Đen chen vào đỡ.",
  "Mã nhảy sang cạnh Pháo kia. Hai Pháo cùng chiếu, chiếu bí!"],
  "Cờ thế khó: hai Pháo cùng chiếu, chiếu bí 6 nước", "HAI PHÁO, MỘT MÃ"),
"TK28": (("CHIẾU 7 NƯỚC", "Nước nào cũng chiếu"), "Bảy nước liền, nước nào cũng chiếu. Bạn tính được tới đâu?", [
  "Xe vào chiếu. | Tướng né sang giữa.",
  "Tốt ăn Sĩ, chiếu. | Sĩ kia ăn lại.",
  "Xe ăn nốt Sĩ. | Tướng phải né tiếp.",
  "Thí Mã! | Mã Đen phải ăn.",
  "Thí Xe! | Tướng cũng phải ăn.",
  "Pháo sang ngang, chiếu. | Tướng chạy vào giữa.",
  "Pháo thứ hai chờ sẵn. Chiếu bí!"],
  "Cờ thế siêu khó: chiếu liền 7 nước tới bí", "CHIẾU LIỀN 7 NƯỚC"),
"TK29": (("TỐT KẾT LIỄU", "Bỏ hai Xe, bỏ cả Pháo"), "Bỏ hai Xe, bỏ cả Pháo, để một con Tốt kết liễu. Bạn có dám không?", [
  "Xe phóng một mạch xuống đáy. | Tượng về che.",
  "Thí Xe ăn Tượng! | Tượng kia ăn lại.",
  "Xe thứ hai xuống đáy. | Tướng phải lên.",
  "Thí Pháo! | Mã Đen phải ăn.",
  "Thí nốt Xe! | Sĩ phải ăn.",
  "Mã nhảy ra góc, chiếu. | Pháo Đen về cản chân.",
  "Tốt bước ngang một ô. Chiếu bí!"],
  "Cờ thế siêu khó: bỏ hai Xe một Pháo, Tốt chiếu bí 7 nước", "TỐT KẾT LIỄU"),
"TK30": (("THẾ CUỐI: 7 NƯỚC", "Đi sai là thua"), "Thế cuối cùng của loạt, dài bảy nước. Đi sai nước đầu là thua.", [
  "Xe vào giữa, chiếu. | Tượng về che.",
  "Xe ăn luôn Tượng. | Tướng né sang cánh.",
  "Thí Xe kia! | Tướng phải ăn.",
  "Mã nhảy lên, chiếu. | Tướng phải lùi.",
  "Mã nhảy tiếp. | Tướng lại phải lên.",
  "Pháo vào lộ Tướng. | Sĩ phải tránh.",
  "Mã nhảy vào trước Pháo. Mã hậu Pháo, chiếu bí!"],
  "Cờ thế siêu khó: thế cuối, chiếu bí 7 nước", "THẾ CUỐI: 7 NƯỚC"),
}
CTA = ["Bạn giải được mấy nước? Đăng ký kênh nhé, mỗi ngày một thế cờ khó!",
       "Giải được thì bình luận số một. Nhớ đăng ký kênh, mai có thế mới!",
       "Thấy hay thì đăng ký kênh nhé. Mỗi ngày một thế cờ khó!"]
CUOI = "Hết loạt ba mươi thế rồi. Đăng ký kênh, để không lỡ loạt mới nhé!"
SACH = dict(LK1="Lạn Kha Thần Cơ (烂柯神机)", LK2="Lạn Kha Thần Cơ (烂柯神机)", LK3="Lạn Kha Thần Cơ (烂柯神机)")
TAGS = ["cờ thế", "giải cờ thế", "thế cờ khó", "cờ thế khó giải", "giải thế cờ tướng", "cờ tướng", "chiếu bí cờ tướng", "sát pháp cờ tướng", "cờ thế hay", "đánh cờ tướng",
        "Kỳ Đài Phong Vân", "xiangqi", "象棋残局"]
KW = {"nguon": "vidIQ, YouTube, Việt Nam", "ngay_do": "21/12/2026", "luot_tim_moi_thang": {"cờ thế": 229855, "giải cờ thế": 57444, "đánh cờ tướng": 31390, "cờ tướng": 516206}}


def nguon(f):
    s = SACH.get(f["goc"]) or f"Thích Tình Nhã Thú (适情雅趣), thế {int(f['goc'])}"
    return f"{s}, {f['vi']} ({f['zh']})" + (f", trích từ sau lượt {f['trich']} của đường giải" if f["trich"] else "")


def giai(f):
    s = [x["ten"] for x in f["giai"]]
    return "\n".join(f"{i // 2 + 1}. {s[i]}" + (f" – {s[i + 1]}" if i + 1 < len(s) else " (chiếu bí)") for i in range(0, len(s), 2))


def bai(i, f):
    chu, hook, lines, title, bia = V[f["id"]]
    n, last = f["mate"], i == len(FACT)
    assert len(lines) == n, (f["id"], len(lines), n)
    at = f"{DAY + timedelta(days=i - 1)}T18:15:00+07:00"
    king = next(q for q, p in f["ban"].items() if p == "k")
    ve = [dict(k="ten", m=[f["doa_nuoc"][:2], f["doa_nuoc"][2:]], mau="do", luc=.25, ho=70)] if f["doa_nuoc"] else [dict(k="vong", o=[king], mau="do", luc=.3)]
    nhip = [dict(loi=hook, chu=list(chu), the=f["fen"].split()[0], vao=True, may="het", nhan=f"THẾ CỜ KHÓ {i} / {len(FACT)}", ve=ve, nghi=4),
            dict(loi=f"Đỏ đi trước, chiếu bí trong {SO[n]} nước. Bạn có mười giây!", chu=["ĐỎ ĐI TRƯỚC", f"Chiếu bí trong {n} nước"], nhan="BẠN CÓ 10 GIÂY", dem=10, nghi=3)]
    for j, l in enumerate(lines):
        red, _, black = l.partition("|")
        loi = " ".join((red + " " + black).split())
        a, b = f["giai"][2 * j], f["giai"][2 * j + 1] if 2 * j + 1 < len(f["giai"]) else None
        assert bool(b) == bool(black), (f["id"], j)
        ops = [dict(k="di", m=a["m"], luc=.04)]
        kiem = {}
        if b:
            ops.append(dict(k="di", m=b["m"], luc=round(min(.85, max(.4, len(red) / (len(red) + len(black)))), 2)))
            kiem = dict(chieu=b["chieu"], ben="w")
        else:
            end = {q: p for q, p in f["ban_cuoi"].items()}
            k = next(q for q, p in end.items() if p == "k")
            ops += [dict(k="vong", o=[k], mau="do", luc=.45), dict(k="dau", chu="CHIẾU BÍ!", luc=.8, cao=.6)]
            kiem = dict(bi=True, ben="b")
        nhip.append(dict(loi=loi, chu=[f"NƯỚC {j + 1}", a["ten"]], nhan=f"LỜI GIẢI {j + 1} / {n}", ve=ops, kiem=kiem, nghi=3 if b else 8))
    nhip.append(dict(loi=CUOI if last else CTA[i % 3], chu=["ĐĂNG KÝ KÊNH", "Mỗi ngày một thế cờ khó" if not last else "Để không lỡ loạt mới"],
                     nhan="KỲ ĐÀI PHONG VÂN", ve=[dict(k="dau", chu="ĐĂNG KÝ", tot=1, luc=.3, cao=.5)], nghi=10))
    full = f"{title} | Thế {i}/{len(FACT)} #Shorts"
    desc = (f"{hook} Đỏ đi trước, chiếu bí trong {n} nước. Bạn có 10 giây trước khi xem lời giải!\n\n"
            f"👉 ĐĂNG KÝ kênh Kỳ Đài Phong Vân (@kydaiphongvan) để giải cờ thế mỗi ngày: 18h15 có một thế cờ khó mới.\n\n"
            f"Lời giải (Đỏ – Đen):\n{giai(f)}\n\n"
            f"Thế cờ: {nguon(f)}. Mọi nước được máy cờ kiểm: Đen đỡ cách nào cũng bị chiếu bí trong tối đa {n} nước.\n"
            "Hình và giọng đọc do máy tính dựng (giọng tổng hợp).\n\n#CoThe #GiaiCoThe #CoTuong #TheCoKho #Shorts")
    seo = dict(title=full, title_options=[f"Giải cờ thế: {bia.capitalize()} Đỏ thắng trong {n} nước #Shorts".replace("? Đỏ", "? Đỏ"), f"Đỏ đi trước, chiếu bí {n} nước. Bạn có 10 giây! | Cờ thế khó #Shorts"],
               description=desc, primary_keyword="giải cờ thế" if title.startswith("Giải") else "cờ thế",
               keywords=["cờ thế", "giải cờ thế", "thế cờ khó", "cờ tướng", "chiếu bí"], keyword_data=KW, tags=TAGS,
               hashtags=["#CoThe", "#GiaiCoThe", "#CoTuong", "#TheCoKho", "#Shorts"],
               pinned_comment=f"Bạn tìm ra nước đầu ({f['giai'][0]['ten']}) trước khi hết 10 giây không? Bình luận 1 nếu có nhé 👇 Đăng ký kênh, 18h15 mai có thế mới!" if not last
               else f"Bạn giải được bao nhiêu thế trong 30 thế? Bình luận con số nhé 👇 Đăng ký kênh để không lỡ loạt mới!", publish_at=at)
    return dict(id=f["id"], so=f"Thế {i}/{len(FACT)}", nhan=f"THẾ CỜ KHÓ {i} / {len(FACT)}", nhip=nhip,
                bia=dict(chu=[bia, f"CHIẾU BÍ {n} NƯỚC"], duoi="Đỏ đi trước • 10 giây để nghĩ", the=f["fen"].split()[0], may=[4, 4.5, 1.0]),
                them=dict(nguon=nguon(f), url=f"http://www.dpxq.com/hldcg/search/view_u_{f['url']}.html", fen=f["fen"], so_nuoc=n, loi_giai=[x["ten"] for x in f["giai"]],
                          cta="Đăng ký kênh, mỗi ngày một thế cờ khó"), seo=seo)


if __name__ == "__main__":
    (HERE / "bai.json").write_text(json.dumps([bai(i, f) for i, f in enumerate(FACT, 1)], ensure_ascii=False, indent=1))
