from storm import *
from PIL import ImageEnhance
from bisect import bisect_right
meta=json.load(open('out/NhatTot.json'))
events,subs=meta['events'],meta['subs']
chapters={0:'KHAI ĐÀI',1:'PHÁO ĐẦU',15:'HAI NGẢ ĐƯỜNG',26:'SONG XA',34:'ĐỔI QUÂN',47:'MƯỢN NGÒI',54:'KHÁCH ĐẾN MUỘN',64:'PHẢN KÍCH',82:'TỐT QUA SÔNG',96:'CHẠY ĐUA',128:'ÁP SÁT',144:'KHÓA CỬA'}
points={'10':['c5','h5'],'12':['c0'],'17':['b7','c7','g7'],'26':['c5','c8','c0'],'27':['e7'],'30':['a0','d2','e1'],'44':['c1','c0','b1'],'48':['d0'],'54':['a5'],'57':['b0','c0','d0'],'64':['c9'],'65':['c9'],'82':['a4'],'84':['g5','h5'],'90':['h5'],'108':['b0','d0'],'119':['g8'],'128':['b2'],'136':['d1','d0'],'148':['f2','f0'],'152':['d1','d0']}
bg=ImageEnhance.Brightness(hall).enhance(.86)
shade=Image.new('RGBA',bg.size);d=ImageDraw.Draw(shade)
for y in range(1080):
 v=round(235*max(0,min(1,(y-465)/255),(143-y)/170))
 d.line((0,y,1920,y),fill=(4,15,26,v))
bg.paste(shade,(0,0),shade)
d=ImageDraw.Draw(bg)
for x,nm,code,col in [(266,'Bích Hải','ĐỎ   /   FAIRY-STOCKFISH','#ff976b'),(1654,'Hỏa Vân','ĐEN   /   PIKAFISH','#99e5db')]:
 label(d,x,636,nm,58,cream,1);label(d,x,707,code,25,col)
 d.line((x-173,755,x+173,755),'#957951',2)
 d.polygon([(x-8,755),(x,747),(x+8,755),(x,763)],gold)
label(d,266,72,'VÂN  CÁC',43,gold,1);label(d,1654,72,'AI  ĐẤU  AI    •    02',30,gold)
d.rectangle((0,938,1920,1080),fill=dark)
def shot(tag,anim):
 i=int(tag.split(':')[0]);branch=':' in tag;back=not anim and i!=0
 row=position(tag);m=row['move'];g=board(row['fen'])
 pl=jade.copy();base=bg.copy();d=ImageDraw.Draw(base)
 col='#64ead5' if branch else gold
 label(d,266,815,'BIẾN THỬ' if branch else 'VỀ VÁN CHÍNH' if back else chapters[max(k for k in chapters if k<=i)],31,col,1)
 label(d,266,873,('SAU LƯỢT  ' if branch else 'LƯỢT  ')+str(i)+'   /   152',24,cream)
 flag='CHIẾU BÍ' if 'mate' in row['flags'] else 'CHIẾU TƯỚNG' if 'check' in row['flags'] else 'ĂN QUÂN' if row['captured'] else 'KHAI CUỘC' if not i else m[:2].upper()+'   –   '+m[2:].upper()
 label(d,1654,815,flag,34,col,1)
 if branch:
  label(d,1654,875,'GIẢ ĐỊNH   •   '+m.upper(),24,col)
  d.rectangle((537,0,1382,934),outline=col,width=4)
 else:
  d.rectangle((1494,865,1814,876),fill='#68b7b4')
  d.rectangle((1494,865,1494+int(160*(1+math.tanh(row['red']/530))),876),fill='#ef7653')
  d.line((1654,858,1654,883),cream,2)
  label(d,1654,903,'ƯU THẾ   •   PIKAFISH',18,cream)
 dr=ImageDraw.Draw(pl)
 if m:
  x,y=pos(m);u,v=pos(m[2:]);dx=u-x;dy=v-y;L=math.hypot(dx,dy);ex=u-42*dx/L;ey=v-42*dy/L
  dr.ellipse((x-11,y-11,x+11,y+11),outline=col,width=4)
  dr.line((x,y,ex,ey),col,6);dr.polygon([(ex,ey)]+[(ex+(-21*dx+h*dy)/L,ey+(-21*dy-h*dx)/L) for h in [-12,12]],fill=col)
 for k,c in g.items():
  if k!=m[2:]:drop(pl,pos(k),c)
 def frame(t=1):
  p=pl.copy()
  if m:
   if t<.75 and row['captured']:drop(p,(u,v),row['captured'])
   drop(p,(x+t*dx,y+t*dy),g[m[2:]],round(9*math.sin(t*math.pi)))
  dr=ImageDraw.Draw(p)
  if t==1:
   for k in points.get(tag,([m[2:]] if m else [])):
    cx,cy=pos(k)
    for angle in range(0,360,90):dr.arc((cx-45,cy-45,cx+45,cy+45),angle+13,angle+77,fill='#ffe36c',width=5)
  im=base.copy();im.paste(p,(540,2));return im
 return frame
def render():
 start=time.time();out=av.open('cache/fine.mp4','w');st=out.add_stream('libx264',rate=30)
 st.width=1920;st.height=1080;st.pix_fmt='yuv420p';st.options={'preset':'superfast','crf':'17','threads':'6','g':'240'}
 now=0
 def put(im,n):
  nonlocal now
  v=av.VideoFrame.from_image(im).reformat(format='yuv420p')
  for _ in range(n):
   v.pts=now;now+=1
   for p in st.encode(v):out.mux(p)
 with av.open('cache/open.mp4') as opening:
  for frame in opening.decode(video=0):put(frame.to_image(),1)
 for tag,a,b,anim in events:
  assert now==a
  frame=shot(tag,anim)
  if anim:
   for j in range(13):put(frame(.5-.5*math.cos(math.pi*j/13)),1)
  im=frame()
  for k,s,l,r in subs:
   if k!=tag or l<a or l>=b:continue
   assert l>=now and r<=b
   if l>now:put(im,l-now)
   sub=im.copy();d=ImageDraw.Draw(sub);size=41
   while d.textlength(s,font=font(size))>1800:size-=1
   label(d,960,1002,s,size)
   put(sub,r-l)
  if b>now:put(im,b-now)
  if tag in ('30','82','148','152'):print(tag,now,time.time()-start,flush=True)
 for p in st.encode():out.mux(p)
 out.close()
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i','cache/fine.mp4','-i','cache/storm.wav','-c:v','copy','-c:a','aac','-b:a','144k','-ar','48000','-movflags','+faststart','out/Van02.mp4'],check=True)
if __name__=='__main__':render()
