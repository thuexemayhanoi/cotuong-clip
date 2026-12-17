from openpyxl import Workbook,load_workbook
from openpyxl.styles import PatternFill,Font,Alignment
from openpyxl.utils import get_column_letter
import json
w=Workbook();w.remove(w.active)
def tab(name,head,rows,widths):
 s=w.create_sheet(name);s.append(head)
 for r in rows:s.append(r)
 for j,k in enumerate(widths,1):s.column_dimensions[get_column_letter(j)].width=k
 for i,row in enumerate(s.rows,1):
  s.row_dimensions[i].height=35
  for cell in row:
   cell.alignment=Alignment(vertical='center',wrap_text=True)
   cell.fill=PatternFill('solid',fgColor='153146' if i==1 else 'E4F3F1' if i%2==0 else 'FFF6E7')
   cell.font=Font(name='Calibri',bold=i==1,color='FFC763' if i==1 else '143444')
 s.freeze_panes='B2';s.auto_filter.ref=s.dimensions
tab('Giải AI',['Ván','Đỏ','Đen','Kết quả','Lượt','Lặp','Chiếu','Ăn','Mời bắt*','Phản chiếu*','Điểm (-1 loại)'],[list(x.values()) for x in json.load(open('out/cup/ranking.json'))],[8,18,18,12,9,9,10,9,14,17,18])
for game in ['AI','pikafish']:
 r=json.load(open('out/'+game+'.json'))['positions']
 tab(game,['Lượt','ICCS','Điểm Đỏ¹','Cờ báo sơ bộ','Biến gợi ý sau lượt','FEN'],[[x['ply'],x['move'],x['red'],', '.join(x['flags']),' '.join(x['pv'][0]['line']) if x['pv'] else '',x['fen']] for x in r],[10,12,14,36,52,77])
tab('Nghiệm thu',['Tài sản','Thời lượng','Trạng thái','Ghi chú'],[['Arena','15:55','Giải mã đạt','AI gặp AI, ván 2'],['DanhTran','15:38','Giải mã đạt','Tách 3 nhánh sau nhận thua'],['Shorts','00:52','Giải mã đạt','Phim dọc'],['MC A / B / C','71 / 76 / 66 giây','Chờ duyệt','Hai giọng nền, ba cách dẫn'],['Quyền khai thác','—','Chưa duyệt','Kiểm tra trọng số và nguồn giọng'],['* Chỉ báo','—','Ước tính','Quân vừa đi không ăn bị bắt ngay / chiếu sau nước ăn'],['¹ Điểm','—','Theo Đỏ','cp hoặc ±(30000 trừ khoảng cách sát)']],[24,22,22,56])
# Giữ bản gốc và mọi chỉnh sửa tay khi chạy lại V1.
from pathlib import Path
target = Path('MASTER_MATRIX.xlsx')
if target.exists():
 target = Path('out/MASTER_MATRIX-V1.xlsx')
 i = 1
 while target.exists():
  i += 1
  target = Path(f'out/MASTER_MATRIX-V1-{i}.xlsx')
w.save(target)
assert len(load_workbook(target).worksheets)==4
print(target)
