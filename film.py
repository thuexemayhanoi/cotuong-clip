from engine import *
from PIL import Image,ImageDraw,ImageFont
import av, numpy as np,sys,textwrap,functools,math
@functools.lru_cache(None)
def font(size,style=0):
 return ImageFont.truetype(['/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf','/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'][style],size)
gold='#ffdb92';cream='#fff6db';dark='#061422'
def label(d,x,y,s,z,c=cream,f=0):d.text((x,y),s,font=font(z,f),fill=c,anchor='mm',stroke_width=1,stroke_fill=dark)
def pos(q):return 60+90*(ord(q[0])-97),60+90*(9-int(q[1]))
def stone(d,q,c):
 x,y=q;ink='#ad1c10' if c.isupper() else '#102538'
 for r,off,col in [(41,4,'#482d19'),(41,0,ink),(38,0,'#efb962'),(34,0,ink),(32,0,'#ffebbd')]:d.ellipse((x-r,y-r+off,x+r,y+r+off),fill=col)
 d.text((x,y-3),'車馬炮仕相兵帥車馬砲士象卒將'['RNCABPKrncabpk'.index(c)],font=font(49,2),fill=ink,anchor='mm')
def render(key,src,portrait=False):
 t=time.time();data=json.load(open('out/'+src+'.json'));R=data['positions'];meta=data['meta'];ai=src=='AI'
 W,H=(1080,1920) if portrait else (1920,1080)
 bg=Image.open('assets/hall.jpg').resize((1920,1080));d=ImageDraw.Draw(bg)
 d.rectangle((0,935,1920,1080),fill=dark)
 for x,name,side in [(235,meta['Red'],'ĐỎ'),(1685,meta['Black'],'ĐEN')]:
  label(d,x,620,name,45,gold,1);label(d,x,693,side+'   •   '+({'Hỏa Vân':'Pikafish','Bích Hải':'Fairy-Stockfish'}.get(name,'2004')),26)
 label(d,235,78,'VÂN  CÁC',46,gold,1);label(d,1685,78,'AI  ×  AI' if ai else 'DANH TRẬN',40,gold,1)
 plate=Image.new('RGB',(840,930),'#e0bb82');q=ImageDraw.Draw(plate)
 for i,c in enumerate(['#542c1d','#ffe7a3','#865021']):q.rectangle((i*5,i*5,839-i*5,929-i*5),outline=c,width=5)
 for y in range(10):q.line((60,60+y*90,780,60+y*90),'#684124',3)
 for x in range(9):
  for a,b in [(60,420),(510,870)] if 0<x<8 else [(60,870)]:q.line((60+x*90,a,60+x*90,b),'#684124',3)
 for y in [60,690]:
  for x in [330,510]:q.line((x,y,840-x,y+180),'#684124',3)
 for x,s in [(205,'楚 河'),(635,'漢 界')]:q.text((x,461),s,fill='#8c5328',font=font(42,2),anchor='mm')
 tl=json.load(open('out/'+key+'.json'));tmp='cache/'+key+'.mp4'
 out=av.open(tmp,'w');st=out.add_stream('libx264',rate=30);st.width=W;st.height=H;st.pix_fmt='yuv420p';st.options={'preset':'ultrafast','crf':'18','threads':'5','g':'180','tune':'stillimage'}
 count=0
 def put(im,n):
  nonlocal count
  v=av.VideoFrame.from_image(im).reformat(format='yuv420p')
  for _ in range(n):
   v.pts=count;count+=1
   for p in st.encode(v):out.mux(p)
 for j,(i,s,a,b) in enumerate(tl):
  end=tl[j+1][2] if j+1<len(tl) else round(__import__('wave').open('out/'+key+'.wav').getnframes()/735)
  r=R[i];m=r['move'];grid=board(r['fen']);pl=plate.copy();dr=ImageDraw.Draw(pl)
  for k,c in grid.items():
   if k!=m[2:]:stone(dr,pos(k),c)
  base=bg.copy();d=ImageDraw.Draw(base)
  label(d,235,818,'LƯỢT   '+str(i if ai or i<34 else "BIẾN")+'  /  '+str(min(33,len(R)-1) if not ai else len(R)-1),31)
  label(d,1685,813,'CHIẾU BÍ' if 'mate' in r['flags'] else 'CHIẾU TƯỚNG' if 'check' in r['flags'] else 'ĂN QUÂN' if r['captured'] else m.upper(),35,gold)
  d.rectangle((1525,875,1845,890),fill='#67b4c9');d.rectangle((1525,875,1525+int(160*(1+math.tanh(r['red']/500))),890),fill='#ef5941')
  d.line((1685,867,1685,898),cream,3)
  if m:
   x,y=pos(m);u,v=pos(m[2:]);dx=u-x;dy=v-y;L=math.hypot(dx,dy);ex=u-43*dx/L;ey=v-43*dy/L
   dr.line((x,y,ex,ey),'#008076',9);dr.polygon([(ex,ey)]+[(ex+(-22*dx+h*dy)/L,ey+(-22*dy-h*dx)/L) for h in [-15,15]],fill='#008076')
   dr.ellipse((u-45,v-45,u+45,v+45),outline='#fff780',width=6)
  def frame(t):
   p=pl.copy();d=ImageDraw.Draw(p)
   if m:
    if t<.65 and r['captured']:stone(d,(u,v),r['captured'])
    stone(d,(round(x+t*dx),round(y+t*dy)),grid[m[2:]])
   if portrait:
    im=Image.new('RGB',(1080,1920),dark);im.paste(bg.crop((0,0,1920,550)).resize((1080,310)))
    im.paste(p.resize((1020,1129)),(30,337));d=ImageDraw.Draw(im);label(d,540,1535,meta['Red']+'  •  '+meta['Black'],46,gold)
   else:
    im=base.copy();im.paste(p,(540,2));d=ImageDraw.Draw(im)
   lines=textwrap.wrap(s,35 if portrait else 77);size=min(43,round((280 if portrait else 125)/len(lines)/1.37))
   for l,txt in enumerate(lines):label(d,W//2,(1710 if portrait else 1002)+int((l-(len(lines)-1)/2)*size*1.35),txt,size)
   return im
  if m and (not j or tl[j-1][0]!=i):
   for h in range(min(12,end-count-1)):put(frame((1-math.cos(h/12*math.pi))/2),1)
  put(frame(1),end-count)
 for p in st.encode():out.mux(p)
 out.close()
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',tmp,'-i','out/'+key+'.wav','-c:v','copy','-c:a','aac','-b:a','112k','-movflags','+faststart','out/'+key+'.mp4'],check=True)
 print(key,count,time.time()-t)
if __name__=='__main__':render(sys.argv[1],sys.argv[2],len(sys.argv)>3)
