from voice import *
lines=[(26,'Chư vị thấy con tốt ngoài biên kia không? Lý Trí Bình sắp dùng một khẩu pháo để lấy đúng một con tốt. Ngang qua bảy khoảng, mượn chính tốt của đối phương làm ngòi.'),(27,'Pháo tám bình một! Lữ Khâm có thể dùng mã ăn ngay. Nhưng hãy nhìn chỗ con mã sắp bỏ trống.'),(28,'Mã ăn pháo. Đỏ chẳng buồn lấy lại. Nếu cũng chạy ra biên thì còn ai ở nhà mà chiếu tướng? Khách vừa rời cửa thì chủ đã vào nhà!'),(29,'Mã chiếu trước. Tướng đen chỉ còn một đường.'),(30,'Tiến một bước. Đúng hàng mà xe đỏ chờ sẵn.'),(31,'Xe lên chiếu tiếp, đồng thời nhường lối cho khẩu pháo thứ hai.'),(32,'Tướng lại phải tiến. Giờ giữa pháo và tướng còn mấy quân?'),(33,'Chỉ một mã đỏ. Nếu mã đen còn ở chỗ cũ, có tới hai quân ở giữa, pháo đành im tiếng. Pháo tiến năm, chiếu! Lữ Khâm nhận thua. Chỗ trống ban nãy chính là cái giá của khẩu pháo.')]
speech(lines,'Shorts',target=52)
a=Path('data/script.txt').read_text().splitlines()
for key,v,ids,intro in [('A','tramvang',[27,28,29,30],'Hồi thứ nhất. Mở tiệc ngoài thành, đón khách trong cung!'),('B','diemdam',[31,32,33,34],'Ta đi thật chậm để xem vì sao pháo vào được giữa hai xe.'),('C','tramvang',[27,28,29,30],'Quán trà kỳ đạo xin báo giá hôm nay. Một khẩu pháo, đổi lấy cả tòa thành!')]:
 text=intro+' '+' '.join(a[i].split('|')[1] for i in ids)
 speech([(0,text)],key,v,target={'A':71,'B':76,'C':66}[key])
 subprocess.run(['ffmpeg','-y','-loglevel','error','-i','out/'+key+'.wav','-b:a','160k','out/'+key+'.mp3'],check=True)
