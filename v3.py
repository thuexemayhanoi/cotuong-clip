from sound3 import *
import os
from PIL import ImageChops
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
T=json.load(open('out/Van02-V3.json'))
B=json.load(open('out/branches.json'))
sheet=Image.open('assets/rig.webp').convert('RGB')
parts=[]
for side in range(2):
 pair=[]
 for y in [0,627]:
  p=sheet.crop((627*side,y,627*(side+1),y+627)).resize((428,428))
  a=np.array(p).astype(float);mask=np.uint8(np.clip((105-a[:,:,1]+np.maximum(a[:,:,0],a[:,:,2]))*3,0,255))
  a[:,:,1]=np.minimum(a[:,:,1],np.maximum(a[:,:,0],a[:,:,2])+24)
  p=Image.fromarray(a.astype('uint8'));p.putalpha(Image.fromarray(mask));pair.append(p)
 parts.append(pair)
@lru_cache(300)
def rig(side,phase,act):
 head,body=parts[side];sg=1-2*side;col=['#ff5521','#67eaff'][side]
 val=phase*math.pi/24
 breath=int(5*math.sin(val));angle=sg*(3.4*math.sin(val+.3)+act*3)
 im=Image.new('RGB',(458,590),'#06101c');d=ImageDraw.Draw(im)
 for j in range(34):
  x=(j*153+round(15*math.sin(val+j)))%458;y=(j*79-phase*12)%576
  d.ellipse((x,y,x+j%4,y+j%4),fill=col)
 im.paste(body,(14,315+breath),body)
 h=head.copy();q=ImageDraw.Draw(h)
 x,y=[(308,210),(132,220)][side]
 blink=phase in [11,12]
 q.ellipse((x-15,y-9,x+16,y+9),fill='#10131d')
 if not blink:
  q.ellipse((x-12,y-6,x+12,y+5),fill=col)
  x+=sg*round(4+4*math.cos(val*2))
  q.ellipse((x-4,y-4,x+4,y+4),fill='#fffddc')
 q.line((x-16,y-9-sg*act*2,x+16,y-9+sg*act*2),fill='#514335' if not side else '#738c9e',width=5)
 h=h.rotate(angle,resample=Image.Resampling.BILINEAR,center=(214,320))
 im.paste(h,(22 if not side else 3,15+breath//2-3*act),h)
 return im
def notation(f,m):
 w=ff.get_san(V,f,up(m),False,ff.NOTATION_XIANGQI_WXF)
 return {'K':'Tg','A':'S','E':'T','H':'M','R':'X','C':'P','P':'B'}[w[0]]+(('t' if w[1]=='+' else 's' if w[1]=='-' else w[1])+w[2:]).replace('=',' – ').replace('+',' + ').replace('-',' . ')
def state(tag):
 i=int(tag.split(':')[0]);r=position(tag)
 if not i:return r,None,None
 pre=R[i-1] if ':' not in tag else position(tag.rsplit(',',1)[0] if ',' in tag else str(i))
 pv=pre.get('pv',B.get(tag.rsplit(',',1)[0]))
 return r,pre['fen'],pv[0]['line'][0]
def arr(d,m,col):
 x,y=pos(m);u,v=pos(m[2:]);dx=u-x;dy=v-y;L=math.hypot(dx,dy);u-=42*dx/L;v-=42*dy/L
 d.line((x+min(41,L-44)*dx/L,y+min(41,L-44)*dy/L,u,v),col,6);d.polygon([(u,v)]+[(u+(-18*dx+h*dy)/L,v+(-18*dy-h*dx)/L) for h in [-11,11]],fill=col)
def plate(tag):
 r,f,best=state(tag);m=r['move'];im=jade.copy();g=board(r['fen'])
 for k,c in g.items():
  if k!=m[2:]:drop(im,pos(k),c)
 def frame(h):
  p=im.copy();d=ImageDraw.Draw(p)
  if m:
   x,y=pos(m);u,v=pos(m[2:]);t=(1-math.cos(math.pi*max(0,min(1,(h-3)/11))))/2
   if t<.7 and r['captured']:drop(p,(u,v),r['captured'])
   if h>=14:arr(d,m,'#ffdc65')
   else:d.ellipse((x-45,y-45,x+45,y+45),outline='#fff598',width=6)
   d.ellipse((x-8,y-8,x+8,y+8),outline=gold,width=4)
   drop(p,(round(x+t*(u-x)),round(y+t*(v-y))),g[m[2:]],int(9*math.sin(t*math.pi)))
   if h>=14:
    for k,c in [(m[2:],'#ffcf5c')]+([(next(k for k,vv in g.items() if vv==('k' if g[m[2:]].isupper() else 'K')),'#ff493e')] if 'check' in r['flags'] else []):
     a,b=pos(k)
     for z in range(0,360,90):d.arc((a-45,b-45,a+45,b+45),z+8,z+82,c,5)
    if r['captured'] and h<20:
     radius=43+(h-14)*4;d.ellipse((u-radius,v-radius,u+radius,v+radius),outline=cream,width=3)
    for line in {'26':'c5c0','30':'c0a0','44':'c0c1','44:e1d2':'b1d1','148':'c3c0','152':'d1d0','136':'d1d0','17':'b7g7'}.get(tag,'').split():arr(d,line,'#65fff1' if tag in ['152','136','17'] else '#ff7359')
  return p
 return frame
def layout(tag,back=False):
 i=int(tag.split(':')[0]);r,f,best=state(tag);br=':' in tag;side=r['fen'].split()[1]=='b'
 im=Image.new('RGB',(1920,1080),'#071320');d=ImageDraw.Draw(im)
 for k,x in enumerate([239,1681]):
  col=['#ff8861','#81e2fa'][k]
  label(d,x,36,['ĐỎ    •    FAIRY-STOCKFISH','ĐEN    •    PIKAFISH'][k],22,col)
  label(d,x,695,['XÍCH LONG','HUYỀN CƠ'][k],46,cream,1)
  d.line((x-155,742,x+155,742),gold,2)
  if k==side and 'mate' not in r['flags']:label(d,x,778,'ĐẾN LƯỢT',25,col)
  if 'mate' in r['flags']:label(d,x,778,('THẮNG' if k==1 else 'THUA') if not br else 'BIẾN THỬ',25,col)
 label(d,238,841,'PHÂN TÍCH' if br else 'VỀ VÁN CHÍNH' if back else 'AI  ×  AI    /    02',31,'#62f8df' if br else gold)
 label(d,238,895,('Sau lượt ' if br else 'Lượt ')+str(i)+('' if br else ' / 152'),30)
 if i:
  label(d,1682,840,('Đỏ   ' if side else 'Đen   ')+notation(f,r['move']),36,gold)
  label(d,1682,899,'CHIẾU BÍ' if 'mate' in r['flags'] else 'CHIẾU TƯỚNG' if 'check' in r['flags'] else 'Máy chọn   '+notation(f,best),25)
 pre=R[i-1]['red'] if i else 0
 if br:
  pv=B[tag];value=score(pv[0])*(-1 if side else 1) if pv else -30000
  pre=R[i]['red']
 else:value=r['red']
 def fmt(x):return ('Đỏ sát' if x>0 else 'Đen sát') if abs(x)>29000 else '%+d'%x
 label(d,238,970,'Đỏ   '+fmt(pre)+'   /   '+fmt(value),24)
 d.rectangle((70,987,406,998),fill='#70d5ef');d.rectangle((70,987,70+168*(1+math.tanh(value/450)),998),fill='#f46747')
 label(d,1681,952,'VÂN  CÁC',31,gold,1);label(d,1681,989,'NHẤT TỐT ĐỊNH CÀN KHÔN',20)
 return im
def make(event):
 tag,a,b,anim=event
 frames=plate(tag);bg=layout(tag,not anim and a>0);r=position(tag)
 subs=[x for x in T['subs'] if a<=x[2]<b]
 cuts=sorted(set([a,b]+[t for sub in subs for t in sub[2:]]+list(range(a,b,4))+list(range(a,min(a+21,b)))+([240] if a==0 else [])))
 base=None;prev=None
 for n,e in zip(cuts,cuts[1:]):
  h=n-a;txt=next((s for _,s,l,u in subs if l<=n<u),'')
  demo=n<240;large=':' in tag or demo
  marker=(txt,min(h,20) if anim else 20,demo,n//4 if 240<=n<600 else 0)
  if prev!=marker:
   prev=marker;im=layout('30') if demo else bg.copy();d=ImageDraw.Draw(im)
   p=plate('30')(21) if demo else frames(min(h,20) if anim else 21)
   size=936 if large else 922
   if 240<=n<600:size=round(800+122*(n-240)/360)
   size=min(size,936)
   hh=round(size*930/840);im.paste(p.resize((size,hh),Image.Resampling.BILINEAR),((1920-size)//2,(1026-hh)//2))
   if demo:d.rectangle((0,800,465,950),fill='#071320');label(d,235,855,'ĐỠ THẾ NÀO?',35,gold)
   if txt:
    d.rectangle((0,1011,1920,1080),fill='#030c16')
    label(d,960,1042,txt,37 if len(txt)<65 else 34)
   base=im
  im=base.copy()
  for k,x in enumerate([6,1456]):
   side=int(r['fen'].split()[1]=='b')
   act=0
   if h<48 and anim:act=(-2 if k==side else 1) if r['captured'] or 'check' in r['flags'] else int(k!=side)
   if 'mate' in r['flags']:act=3 if k else -3
   im.paste(rig(k,(n//4+19*k)%48,act),(x,65))
  yield im,e-n
def segment(j):
 a=groups[j];dest=Path(f'cache/p{j:02}.mp4')
 sig=hashlib.sha256(str((a,[s for s in T['subs'] if a[0][1]<=s[2]<a[-1][2]],Path('v3.py').read_text())).encode()).hexdigest()
 check=dest.with_suffix('.sig')
 if dest.exists() and check.exists() and check.read_text()==sig:return
 start=time.time();o=av.open(str(dest),'w');st=o.add_stream('libx264',rate=30,width=1920,height=1080,pix_fmt='yuv420p')
 st.codec_context.options={'preset':'veryfast','crf':'18','threads':'3','x264-params':'colorprim=bt709:transfer=bt709:colormatrix=bt709'}
 count=0
 for event in a:
  for im,n in make(event):
   v=av.VideoFrame.from_ndarray(np.asarray(im),format='rgb24').reformat(format='yuv420p',dst_colorspace='ITU709')
   for _ in range(n):
    v.pts=count;count+=1
    for pkt in st.encode(v):o.mux(pkt)
 for pkt in st.encode():o.mux(pkt)
 o.close();assert count==a[-1][2]-a[0][1];check.write_text(sig);print(j,count,time.time()-start,flush=True)
groups=[T['events'][:14]]
for event in T['events'][14:]:
 if groups[-1] is groups[0] or groups[-1][-1][2]-groups[-1][0][1]>1100:groups.append([])
 groups[-1].append(event)
if __name__=='__main__':
 test='test' in sys.argv
 if test:segment(0)
 else:
  with ProcessPoolExecutor(3) as pool:list(pool.map(segment,range(len(groups))))
 Path('cache/list').write_text(''.join("file 'p%02d.mp4'\n"%j for j in range(1 if test else len(groups))))
 subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','cache/list','-i','cache/master.m4a','-c','copy','-shortest','-movflags','+faststart','out/'+('V3-Preview' if test else 'Van02-V3')+'.mp4'],check=True)
