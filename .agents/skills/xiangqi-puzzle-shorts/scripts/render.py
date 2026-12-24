from PIL import Image,ImageDraw,ImageFont
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]))
import engine
from klib.copyright_guard import Watermark, load_owner, register, seal, write_evidence
from klib import brand_intro
import os

def validate(spec):
    fen=spec['fen']
    if not spec.get('line_only') or fen.split()[1]!='w' or engine.ff.validate_fen(fen,engine.V)!=1:
        raise ValueError('Cần FEN hợp lệ với Đỏ đi và chế độ đường chính.')
    moves=spec['iccs'].split()
    if len(moves)%2!=1 or not all(re.fullmatch('[a-i][0-9][a-i][0-9]',m) for m in moves):
        raise ValueError('Chuỗi ICCS phải kết thúc sau lượt Đỏ.')
    for m in moves:
        fen=engine.step(fen,m)
    if engine.legal(fen): raise ValueError("Đen còn nước hợp lệ.")
    if not engine.ff.gives_check(engine.V, spec['fen'], [engine.up(m) for m in moves]):
        raise ValueError('Nước cuối không chiếu tướng.')
    return (len(moves)+1)//2

p=argparse.ArgumentParser()
p.add_argument('spec',type=Path); p.add_argument('--out',type=Path,required=True)
a=p.parse_args(); spec=json.loads(a.spec.read_text()); red_moves=validate(spec)
a.out.mkdir(parents=True,exist_ok=True)
load_owner()
if (a.out/'short.mp4').exists() or (a.out/'short.copyright.json').exists():
    raise ValueError('Đầu ra đã có; dùng thư mục mới')
B={(ord(k[0])-97,int(k[1])):v for k,v in engine.board(spec['fen']).items()}
import numpy as np, math, wave
W,H=1080,1920
y,x=np.ogrid[:H,:W]; g=np.exp(-((x-540)/700)**2-((y-750)/1050)**2); q=np.exp(-((x-1000)/600)**2-((y-1360)/1000)**2); n=np.random.default_rng(88).normal(0,1.15,(H,W))
im=Image.fromarray(np.uint8(np.clip(np.stack([6+12*g+35*q+n,12+17*g+2*q+n,21+26*g+4*q+n],-1),0,255))); d=ImageDraw.Draw(im)
gold='#e3b879'; cream='#fff0d1'; subtle='#b8b7b2'
fonts='/usr/share/fonts/truetype/dejavu/'
def ft(s,face='Sans-Bold'):return ImageFont.truetype(fonts+'DejaVu'+face+'.ttf',s)
def tx(t,yy,s,fill=cream,face='Sans-Bold',xx=540):d.text((xx,yy),t,font=ft(s,face),fill=fill,anchor='mm')
for z in (18,34):d.rounded_rectangle((z,120+z,W-z,1730-z),radius=32,outline='#504133',width=2)
d.rounded_rectangle((220,172,860,242),radius=35,fill='#172436',outline='#786148',width=2)
tx('KỲ ĐÀI PHONG VÂN  /  CỔ PHỔ',206,33,gold)
tx('CHIẾU BÍ',322,84,cream,'Serif-Bold')
tx(f'SAU {red_moves} NƯỚC?',430,79,cream,'Serif-Bold')
tx('ĐỎ ĐI TRƯỚC  •  '+spec['title'].upper(),528,31,gold)
dx=87;x0=148;y0=645
d.rounded_rectangle((83,570,909,1495),radius=25,fill='#e0ba7c',outline='#a97541',width=5)
d.rounded_rectangle((97,585,895,1480),radius=20,outline='#865433',width=2)
def xy(cx,cy):return (x0+dx*cx,y0+dx*(9-cy))
for j in range(10):d.line([xy(0,j),xy(8,j)],fill='#553822',width=3)
for i in range(9):
 if i in (0,8):d.line([xy(i,0),xy(i,9)],fill='#553822',width=3)
 else:
  for u,v in [(0,4),(5,9)]:d.line([xy(i,u),xy(i,v)],fill='#553822',width=3)
for base in (0,7):
 d.line([xy(3,base),xy(5,base+2)],fill='#553822',width=3)
 d.line([xy(5,base),xy(3,base+2)],fill='#553822',width=3)
for i in range(9):
 xx,_=xy(i,0); tx(str(9-i),1470,24,'#654226','Sans-Bold',xx)
tx('SỞ HÀ',1035,27,'#8a583d',xx=315);tx('HÁN GIỚI',1035,27,'#8a583d',xx=687)
chars=dict(zip('KABNRCPkabnrcp','帥仕相傌俥炮兵將士象馬車砲卒'))
han=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',46)
for (i,j),p in B.items():
 xx,yy=xy(i,j); red=p.isupper(); ink='#a52826' if red else '#172633'
 d.ellipse((xx-35,yy-30,xx+39,yy+43),fill='#986a43')
 d.ellipse((xx-37,yy-37,xx+37,yy+37),fill='#fff0cd' if red else '#ecd8b0',outline=ink,width=3)
 d.ellipse((xx-30,yy-30,xx+30,yy+30),outline=ink,width=2)
 d.text((xx,yy-4),chars[p],font=han,fill=ink,anchor='mm')
d.rounded_rectangle((82,1522,909,1647),radius=23,fill='#872e35',outline='#c88c67',width=2)
tx('Đố bạn: nước đầu đi gì? ↓',1584,42,cream,xx=495)
still=a.out/'the-co.png'; im.save(still)
# Original synthesized suspense bed: plucked motif, soft pedal and percussion.
sr=48000; dur=30; t=np.arange(sr*dur)/sr
rng=np.random.default_rng(3); wav=.042*np.sin(2*np.pi*55*t)*(.58+.42*np.cos(2*np.pi*.26*t))+.022*np.sin(2*np.pi*82.41*t)
for beat in range(59):
 start=.22+beat*.5; et=t-start; k=np.maximum(et,0); env=(et>=0)*(1-np.exp(-k*110))*np.exp(-k*6)
 f=[220,261.63,293.66,329.63,293.66,261.63,207.65,196][beat%8]
 wav+=.13*env*(np.sin(2*np.pi*f*k)+.30*np.sin(2*np.pi*2*f*k)+.12*np.sin(2*np.pi*3*f*k))
 if beat%2==0:
  wav+=.16*(et>=0)*np.exp(-k*19)*np.sin(2*np.pi*(50*k+.9*(1-np.exp(-18*k))))
 else: wav+=.035*env*np.exp(-k*19)*rng.normal(0,1,len(t))
wav*=np.minimum(1,t*9)*np.minimum(1,(dur-t)*2.1)
tmp=tempfile.TemporaryDirectory(); music=Path(tmp.name)/'music.wav'
with wave.open(str(music),'wb') as f:f.setparams((1,2,sr,0,'NONE',''));f.writeframes(np.int16(wav*30000).tobytes())

raw=register('puzzle:'+a.spec.stem)
marked_still=Path(tmp.name)/'marked.png'
Watermark(raw,W,H).apply(im).save(marked_still)
marked_mp4=Path(tmp.name)/'marked.mp4'
body_mp4=Path(tmp.name)/'body.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(marked_still),'-i',str(music),'-t',str(dur),'-af','volume=6dB','-c:v','libx264','-preset','veryfast','-crf','21','-threads','4','-c:a','aac','-b:a','128k','-pix_fmt','yuv420p','-movflags','+faststart',str(body_mp4)],check=True)
# INTRO SHORTS 10 giây (klib/brand_intro.py) trước câu đố; intro mang cùng thủy vân XQW1 với ảnh thế cờ.
intro=brand_intro.prepend_short(body_mp4,marked_mp4,watermark=Watermark(raw,W,H))
proof=seal(marked_mp4,raw,'puzzle:'+a.spec.stem)
# Copy to a temporary name in the destination to allow cross-filesystem promotion.
with tempfile.TemporaryDirectory(dir=a.out) as destdir:
    import shutil
    dest=Path(destdir)/'marked.mp4'
    shutil.copyfile(marked_mp4,dest)
    os.link(dest,a.out/'short.mp4')
write_evidence(a.out/'short.mp4',proof)
(a.out/'qa.json').write_text(json.dumps({'legal_plies':2*red_moves-1,'red_moves_in_book_line':red_moves,'checkmate':True,'forced_or_minimal_proven':False,'source':spec['source_url'],'copyright_video_id':proof['video_id'],'intro':dict(intro,check=brand_intro.verify_short(a.out/'short.mp4'))},ensure_ascii=False,indent=2))
