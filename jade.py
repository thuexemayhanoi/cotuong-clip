from film import *
import cv2
from PIL import ImageFilter
cv2.setNumThreads(2)
rng=np.random.default_rng(27)
CHU_QUAN='/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'
def texture():
 y,x=np.mgrid[:930,:840]
 a=(.68+.34*np.cos((x-400)/340)*np.cos((y-380)/380))
 noise=sum(cv2.resize(rng.normal(size=(s,s)),(840,930),interpolation=cv2.INTER_CUBIC)*amp for s,amp in [(5,4),(14,2),(100,1),(600,1.6)])
 im=Image.fromarray(np.uint8(np.clip(a[:,:,None]*np.array([72,119,109])+noise[:,:,None],0,255)))
 d=ImageDraw.Draw(im)
 for k,c,w in [(0,'#211918',14),(3,'#b6834f',6),(5,'#f4d191',2),(12,'#e4bf78',2),(18,'#162f30',3),(48,'#afae7b',2)]:
  d.rounded_rectangle((k,k,839-k,929-k),14,outline=c,width=w)
 def groove(x,y,X,Y):
  d.line((x+1,y+2,X+1,Y+2),'#95b498',2);d.line((x,y,X,Y),'#142f2d',3)
 for i in range(10):groove(60,60+i*90,780,60+i*90)
 for i in range(9):
  for a,b in [(60,420),(510,870)] if i in range(1,8) else [(60,870)]:groove(60+i*90,a,60+i*90,b)
 for j in (60,690):
  for i in [330,510]:groove(i,j,840-i,j+180)
 for j in [2,3,6,7]:
  for i in ([1,7] if j in [2,7] else [0,2,4,6,8]):
   for dx in [-1,1]:
    for dy in [-1,1]:
     x=60+i*90+dx*7;y=60+j*90+dy*7
     if 60<x<780:d.line((x+dx*11,y,x,y,x,y+dy*11),'#c8c99e',2)
 for i,s in [(203,'楚  河'),(637,'漢  界')]:d.text((i,460),s,fill='#e6d398',font=font(41,2),anchor='mm')
 for i in range(5):
  d.arc((350+12*i,445+3*i,490-12*i,482-3*i),185,355,'#a1c2a5',1)
 return im
@functools.lru_cache(None)
def disc(c):
 im=Image.new('RGBA',(180,180));d=ImageDraw.Draw(im)
 ink='#a21e12' if c.isupper() else '#102836'
 for r,col in [(82,'#381f16'),(80,'#e3a359'),(76,'#ffe2a1'),(72,'#ac6633'),(69,'#ffe2ad'),(62,ink),(59,'#ffe6b2')]:
  d.ellipse((90-r,90-r,90+r,90+r),fill=col)
 d.arc((10,10,170,170),185,306,'#fff5ce',5)
 s='車馬炮仕相兵帥車馬砲士象卒將'['RNCABPKrncabpk'.index(c)]
 # Nét đều, mảnh hơn, không tô viền để chữ không dính nét khi xem trên điện thoại (chủ kênh, 23/12/2026).
 d.text((90,86),s,font=ImageFont.truetype(CHU_QUAN,92),anchor='mm',fill=ink)
 return im.resize((90,90),Image.Resampling.LANCZOS)
shadow=Image.new('RGBA',(110,110));ImageDraw.Draw(shadow).ellipse((12,15,99,103),fill='#081016cb');shadow=shadow.filter(ImageFilter.GaussianBlur(4))
def drop(im,xy,c,lift=0):
 x,y=map(int,xy)
 im.paste(shadow,(x-53,y-50),shadow)
 d=ImageDraw.Draw(im)
 for off,col in [(6,'#462715'),(4,'#905025'),(2,'#c38440')]:
  d.ellipse((x-40,y-40+off-lift,x+40,y+40+off-lift),fill=col)
 im.paste(disc(c),(x-45,y-45-lift),disc(c))
jade=texture()
hall=Image.open('assets/hall.jpg').convert('RGB').resize((1920,1080))
def sky():
 data=np.array(hall)
 cloud=cv2.resize(data[18:780,470:1440],(1920,1080)).astype(float)
 return np.uint8(cloud*.73)
def lightning(seed):
 g=np.random.default_rng(seed);im=np.zeros((1080,1920),np.uint8)
 def bolt(x,y,dx,h,w):
  while h>0 and y<1080:
   nx=int(x+dx+g.normal()*16);ny=y+int(g.integers(8,27))
   cv2.line(im,(x,y),(nx,ny),255,w,cv2.LINE_AA)
   if w>1 and g.random()<.16:bolt(nx,ny,g.choice([-16,16]),g.integers(55,320),1)
   x,y=nx,ny;h-=17
 bolt(930,0,1,850,4)
 low=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA)
 light=cv2.resize(cv2.GaussianBlur(low,(0,0),9),(1920,1080))*1.
 return np.uint8(np.clip(im[...,None]*np.ones(3)+light[...,None]*[6,11,16]+cv2.GaussianBlur(im,(0,0),5)[...,None]*np.array([1.,2.,3.]),0,255))
def intro(put):
 cloud=sky();bolts=[lightning(14),lightning(31)]
 # Perspective camera with extruded board and 32 individually projected cylinders.
 corners=np.float32([[0,0],[839,0],[839,929],[0,929]])
 pieces=board(START)
 mat=np.array(jade)
 top={c:np.array(disc(c).convert('RGB')) for c in set(pieces.values())}
 def proj(x,y,z):
  a=(x-420)*cs-(y-465)*sn;b=(x-420)*sn+(y-465)*cs
  depth=dist-b*si-z*co
  return (cx+1450*a/depth,cy+1450*(b*co-z*si)/depth)
 stars=rng.random((95,3))
 for j in range(288):
  t=j/30;p=np.clip((t-1.2)/8.35,0,1);p=p*p*(3-2*p)
  a=-.54*(1-p);cs,sn=np.cos(a),np.sin(a);si,co=np.sin(1.18*(1-p)),np.cos(1.18*(1-p))
  dist=1090+360*p+340*min(1,p*6,(1-p)*4);cx=960-326*min(1,p*6,(1-p)*4);cy=467-96*min(1,p*6,(1-p)*4)
  img=cloud.copy()
  for at,b in zip([.5,1.58],bolts):
   if t>=at:img=cv2.addWeighted(img,1,b,math.exp(-4*(t-at)),0)
  for sx,sy,v in stars:
   cv2.circle(img,(int((1920*sx+17*t*v)%1920),int((1080*sy-75*t*(.3+v))%1080)),1+int(v*2),(179,150,110),-1)
  if t>1.25:
   cy+=750*max(0,1-(t-1.25)/1.6)**3
   for h,col in [(-33,(39,23,18)),(-27,(160,96,44)),(-23,(47,34,24)),(-10,(168,111,62)),(-6,(51,31,21))]:
    cv2.fillConvexPoly(img,np.int32([proj(x,y,h) for x,y in corners]),col,cv2.LINE_AA)
   M=cv2.getPerspectiveTransform(corners,np.float32([proj(x,y,0) for x,y in corners]))
   cv2.warpPerspective(mat,M,(1920,1080),img,borderMode=cv2.BORDER_TRANSPARENT)
   for k in sorted(pieces,key=lambda k:pos(k)[0]*sn+pos(k)[1]*cs):
    x,y=pos(k);z=21-15*p
    def ellipse(h):
     q=np.arange(40)*np.pi/20
     return np.int32(np.array(proj(x+40*np.sin(q),y+40*np.cos(q),h)).T)
    for h,col in [(0,(58,29,12)),(.32*z,(148,82,39)),(.71*z,(209,141,63))]:
     cv2.fillConvexPoly(img,ellipse(h),col,cv2.LINE_AA)
    pts=np.float32([proj(x+dx,y+dy,z) for dx,dy in [(-45,-45),(45,-45),(45,45),(-45,45)]])
    l,u=np.maximum(np.floor(pts.min(0)).astype(int),0);r,b=np.minimum(np.ceil(pts.max(0)).astype(int),[1920,1080])
    if r<=l or b<=u:continue
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[89,0],[89,89],[0,89]]),np.float32(pts-[l,u]))
    tile=cv2.warpPerspective(top[pieces[k]],M,(r-l,b-u));mask=np.zeros((b-u,r-l),np.uint8)
    cv2.fillConvexPoly(mask,ellipse(z)-np.int32([l,u]),255)
    cv2.copyTo(tile,mask,img[u:b,l:r])
  im=Image.fromarray(img)
  if 3.65<t<7.6:
   layer=Image.new('RGBA',im.size);d=ImageDraw.Draw(layer)
   d.rounded_rectangle((1240,292,1830,722),18,fill='#071629ef',outline='#bd8954',width=3)
   for y,s,z,col in [(363,'KỲ ĐÀI  •  VÂN CÁC',34,gold),(464,'NHẤT TỐT',75,cream),(558,'ĐỊNH CÀN KHÔN',54,gold),(659,'AI  ĐẤU  AI     /     VÁN  02',30,cream)]:
    label(d,1535,y,s,z,col,1)
   im=Image.blend(im,Image.alpha_composite(im.convert('RGBA'),layer).convert('RGB'),min(1,(t-3.65)*3,(7.6-t)*3))
  if j in (24,135,285):im.save(f'cache/open{j}.jpg')
  put(im,1)
if __name__=='__main__':
 out=av.open('cache/open.mp4','w');st=out.add_stream('libx264',rate=30);st.width=1920;st.height=1080;st.pix_fmt='yuv420p';st.options={'preset':'veryfast','crf':'16','threads':'4'}
 def put(im,n):
  for p in st.encode(av.VideoFrame.from_image(im)):out.mux(p)
 intro(put)
 for p in st.encode():out.mux(p)
 out.close()
