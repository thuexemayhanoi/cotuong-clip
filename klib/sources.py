"""Danh mục nguồn. USE có phạm vi, không suy ra quyền với dữ liệu dẫn xuất khác."""
import json
from pathlib import Path
from urllib.parse import quote
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from . import OUT

BASE='https://github.com/'
GH='https://github.com/fairy-stockfish/'
HF='https://huggingface.co/'
SRC=[
 ('local','KLIB • dữ liệu tự tạo','local:klib','USE','Chỉ thế tự soạn, điểm và kỳ phổ AI mới. Không mở quyền ảnh, âm thanh hay sách.'),
 ('fairy','Fairy-Stockfish LB',GH+'Fairy-Stockfish/tree/4779441312a5ddfbee5e340ce46a6b95d23cd421','USE','GPLv3, thực thi cục bộ. Khi phân phối cần tuân thủ GPL. Không đóng gói binary.'),
 ('net','xiangqi-c07e94a5c7cb.nnue',GH+'Fairy-Stockfish-NNUE/commit/5fbbb9e15fd882cec18a2a5c3d4bfa25dc07169b','USE','CC0 theo ngoại lệ Fairy Xiangqi tại official-pikafish/Networks. Commit ghi Pikafish trained net. SHA-256 c07e94a5c7cbeae443ed79a8fa412875d833a7f8e04333815e39729c59d52e11.'),
 ('pika','Pikafish Networks',BASE+'official-pikafish/Networks#nnue-license','BLOCKED','Cần phép thương mại cho pikafish.nnue. Riêng mạng do nhóm huấn luyện cho Fairy Xiangqi được cấp CC0.'),
 ('ff','pyffish 0.0.91','https://pypi.org/project/pyffish/0.0.91/','USE','GPLv3. Kiểm hợp lệ và sinh FEN. Không chứng nhận xử đuổi quân WXF.'),
 ('fel','Felicity EGTB',BASE+'nguyenpham/MoonRiverChineseChessHub/releases/tag/felicity-xq-1-0','REVIEW','MIT theo nguyenpham/FelicityEgtb. Đã kiểm CRC 324 tệp .fexq, gói 55.938.389 byte, SHA-256 4ceae3d0da662e8eed477a23742b297ff352218fa2a8a412d46e6673b4db0a0a. Chưa đối chiếu DTM với WXF.'),
 ('moon','MoonRiver',BASE+'nguyenpham/MRXqOpeningBook','REVIEW','MIT theo README. Chưa xác minh thư viện dữ liệu dẫn nhập.'),
 ('wxf','WXF 2018','https://www.wxf-xiangqi.org/images/wxf-rules/2018_World_XiangQi_Rules_English2018.pdf','REVIEW','Tham chiếu điều 3, 6, 8, 19, 20. Không phân phối PDF hoặc nhập kho ván giải.'),
 ('kydao','Kỳ Đạo','https://kydao.net/ky-thu','REVIEW','Chưa có giấy phép nhập dữ liệu.'),
 ('hf','Hugging Face Xiangqi',HF+'datasets?search=xiangqi','REVIEW','Không có giấy phép chung. Xét từng tập.'),
 ('vie','VieNeu V3 Turbo',HF+'pnnbao-ump/VieNeu-TTS-v3-Turbo/tree/b5daee790bf7f94da74232259b4d8388dd2b80a7','USE','Model card, mục FAQ về preset và audio thương mại, cho phép dùng giọng có sẵn theo Apache 2.0. Chỉ tổng hợp cục bộ, Hải Đăng trong gói vieneu 3.8.7. Không clone.'),
 ('moss','MOSS Audio tokenizer',HF+'OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX','USE','Card ghi Apache 2.0, đối chiếu storm.sha256. Chỉ giải mã âm thanh. Không kèm model.'),
 ('rig','Tài sản V3','local:assets/rig.webp','REVIEW','Chỉ bản dựng nội bộ. Duyệt quyền hình trước phát hành.'),
 ('xqipu','李智屏 先胜 吕钦','https://www.xqipu.com/qipu/e8214d1a-24dc-4424-9ada-9aac07531d40','REVIEW','Trang yêu cầu xác minh người dùng. Giữ nguyên nguồn cũ data/game.pgn.'),
 ('pg','李智屏 先胜 吕钦','https://papergenerals.com/zh/games/xiangqi/li-zhiping-vs-lu-qin','REVIEW','Khớp người, giải, năm và Đỏ thắng. Thứ tự hiệp 12–13 khác. Không nhập thương mại.'),
 ('pilot','AI đấu AI • ván 02','local:data/pilot.pgn','REVIEW','Hồi quy. Bản cũ có dùng Pikafish. Không nhập sản xuất.'),
 ('wukong','wukong-xiangqi xqdb (dữ liệu wxf.ca)',BASE+'maksimKorzh/wukong-xiangqi/tree/main/xqdb','REVIEW','Mã MIT; kho ván lấy từ wxf.ca, MIT không bảo đảm quyền dữ liệu ván. Đối chiếu chuỗi nước Tam Hùng; riêng ván Hồ Vinh Hoa – Vương Gia Lương được dùng làm nguồn duy nhất (chủ kênh quyết 22/12/2026). Không phân phối kho.'),
 ('xqipu-th','xqipu.com • kỳ phổ Tam Hùng','https://www.xqipu.com/qipu/1da318a5-f42d-432f-959a-44c2977c6e87','REVIEW','Trang ván chặn truy cập tự động (/robotverify); chỉ đọc đoạn trích qua chỉ mục tìm kiếm. Không chép chú thích.'),
 ('bili-th','bilibili opus 715731818739925063','https://www.bilibili.com/opus/715731818739925063','REVIEW','Bài người dùng (2022): 21 hiệp đầu bằng chữ, số hiệp và kết quả TH01. Chỉ đối chiếu, không trích lời bình.'),
 ('ctx-th','Bảng thành tích giải cá nhân 1956–1989','http://www.dpxq.com/hldcg/news_1426.html','REVIEW','Bối cảnh năm, giải, xếp hạng; khớp gdchess.com, zh.wikipedia, sport.gov.cn. Chỉ dùng dữ kiện, không chép văn bản.'),
]
def catalog():
    d=json.loads(Path(__file__).with_name('catalog.json').read_text())
    for i,(group,category,name,author,rev,n) in enumerate(d['rows'],1):
        url=BASE+'weiyinfu/xqp/tree/'+d['rev']+'/'+quote(name)
        yield f'B{i:03}',name,url,'REVIEW','Chưa rõ quyền bản số và bản chú giải',group,category,author,rev,n

def sheet(ws,columns,rows):
    ws.append(columns)
    for r in rows:ws.append(r)
    ws.freeze_panes='B2'
    ws.auto_filter.ref=ws.dimensions
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width=min(65,max(15,max(len(str(x.value or '')) for x in col)+3))
    for j,row in enumerate(ws.rows):
        ws.row_dimensions[j+1].height=30 if not j else 62
        for c in row:
            c.alignment=Alignment(wrap_text=True,vertical='center')
            c.font=Font(name='Calibri',size=11,bold=not j,color='F8DB97' if not j else '143445')
            c.fill=PatternFill('solid',fgColor='113744' if not j else 'E1F1EA' if j%2 else 'F9F3E5')
            if isinstance(c.value,str) and c.value.startswith('https://'):c.hyperlink=c.value

def export():
    OUT.mkdir(exist_ok=True,parents=True)
    wb=Workbook()
    wb.active.title='Nguồn'
    head=['ID','Tên gốc','Nguồn','Trạng thái','Căn cứ và phạm vi']
    sheet(wb.active,head,SRC)
    books=list(catalog())
    sheet(wb.create_sheet('12 nhóm DRAFT'),head+['Nhóm','Chủ đề','Tác giả cần đối chiếu','SHA cây số','Tệp XQF phát hiện'],books)
    wb.save(OUT/'SOURCE_REGISTER.xlsx')
    lines=['# Sổ quyền V5','','Chỉ dùng USE đúng phạm vi. REVIEW và BLOCKED không vào kho thương mại. Kiểm riêng quyền đầu ra trước phát hành.','']
    for k,title,url,state,note in SRC:
        lines+=['## '+k+' • '+title+' • '+state,'',url,'',note,'']
    lines+=['## Sách và tuyển tập','',f'Có {len(books)} thư mục được phát hiện, {sum(r[-1] for r in books)} tệp XQF theo chỉ mục. Không phải số ván độc lập. Chưa nhập tệp nào. Mọi tác giả là gợi ý thư mục, SHA phiên bản số không xác nhận ấn bản giấy. DRAFT. Chưa có đặc tả 12 nhóm gốc.','']
    lines+=[f'- {r[0]} • {r[6]} • [{r[1]}]({r[2]}) • {r[7]} • REVIEW' for r in books]
    Path('LICENSE_REGISTER.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':export()
