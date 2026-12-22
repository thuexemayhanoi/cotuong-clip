"""GIÔNG mở trận: trời đen phủ kín bàn cờ, hai tia sét rạch ngang, rồi trời quang và bàn trở về nguyên bản.

Vào ngay sau INTRO KÊNH, trước GIỚI THIỆU VÁN (số đo ở `klib/brand_intro.py`). Chỉ phủ bàn cờ, không đụng quân, kỳ phổ, tên kỳ thủ.
Khung ở đây tính từ đầu ván: khung 0 là khung 300 của Master Timeline."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .brand_intro import STORM_FRAMES, STRIKES, applies as match, offset

BOARD_XY = (540,2)
COVER, CLEAR = 11, 22                        # số khung mây kéo tới và số khung trời quang dần
SKY = np.array((4, 6, 11), np.float32)
LIGHT = np.array((186, 208, 240), np.float32)
FLASH = (.62, .40, .20, .09, .04)            # độ sáng sau mỗi tia sét, tắt dần để không chói


def eligible(plan,c,frame):
    return match(plan) and c.get('ply')==0 and not c.get('move') and c.get('kind')=='main' and 0 <= frame < STORM_FRAMES


def enabled(plan,c,frame):
    """Không thêm mây lên timeline cũ chưa có tiếng sấm CP08. `frame` là khung của Master Timeline."""
    return plan.get("sound_profile") == "CP08" and eligible(plan,c,frame-offset(plan))


@lru_cache(maxsize=1)
def texture():
    rng=np.random.default_rng(8903);w,h=420,264;out=np.zeros((h,w),np.float32)
    for n,weight in [(4,.34),(8,.28),(17,.20),(33,.12),(65,.06)]:
        tile=np.uint8(np.tile(rng.random((n,n)),(1,3))*255)  # lặp ngang để mây trôi không lộ vết nối
        patch=Image.fromarray(tile).resize((3*w,h),Image.Resampling.BICUBIC).crop((w,0,2*w,h))
        out+=weight*np.asarray(patch,dtype=np.float32)/255
    return np.clip((out-.22)*1.75,0,1)


@lru_cache(maxsize=8)
def bolt(k,w,h):
    """Tia sét thứ k rạch ngang hết bề rộng bàn, có nhánh. Trả về (lõi, quầng) dạng 0–1."""
    rng=np.random.default_rng(4100+k)
    y0,y1=((.30,.44),(.66,.50))[k%2]
    pts=[(-.03,y0),(1.03,y1)]
    for step in (.115,.062,.034,.018,.010):
        nxt=[pts[0]]
        for a,b in zip(pts,pts[1:]):
            nxt+=[((a[0]+b[0])/2+rng.normal(0,step*.22),(a[1]+b[1])/2+rng.normal(0,step)),b]
        pts=nxt
    lines=[(pts,1.0)]
    for start in rng.choice(np.arange(5,len(pts)-6),5,replace=False):
        x,y=pts[start];away=1 if y<.5 else -1;twig=[(x,y)]
        for _ in range(rng.integers(5,9)):
            x+=abs(rng.normal(.022,.012));y+=away*abs(rng.normal(.030,.016));twig.append((x,y))
        lines.append((twig,.55))
    core=Image.new('L',(w,h));wide=Image.new('L',(w,h));c,g=ImageDraw.Draw(core),ImageDraw.Draw(wide)
    for path,power in lines:
        xy=[(a*w,b*h) for a,b in path];v=round(255*power)
        c.line(xy,fill=v,width=max(2,round(w/(150 if power==1 else 280))),joint='curve')
        g.line(xy,fill=v,width=max(4,round(w/(46 if power==1 else 90))),joint='curve')
    core=core.filter(ImageFilter.GaussianBlur(.8));wide=wide.filter(ImageFilter.GaussianBlur(w/52))
    return np.asarray(core,np.float32)[...,None]/255,np.asarray(wide,np.float32)[...,None]/255


def darkness(frame,w,h):
    """Độ phủ 0–1 của trời đen: kéo ngang từ trái qua kín bàn, giữ nguyên, rồi rút dần."""
    x=np.linspace(0,1,w,dtype=np.float32)[None,:]
    if frame<COVER:
        return np.clip((frame/COVER)*1.9-x*.9,0,1)
    left=STORM_FRAMES-1-frame
    return np.full((1,w),min(1,left/CLEAR),np.float32)


def overlay_board(base, frame, xy=BOARD_XY,size=(840,930)):
    if not 0<frame<STORM_FRAMES-1:return base
    x,y=xy;w,h=size
    board=np.asarray(base.crop((x,y,x+w,y+h)).convert('RGB'),np.float32)
    roll=np.roll(texture(),round(frame*3.2),axis=1)[:,:240]
    cloud=np.asarray(Image.fromarray(np.uint8(roll*255)).resize((w,h),Image.Resampling.BICUBIC),np.float32)[...,None]/255
    cover=(darkness(frame,w,h)[...,None])*(.84+.13*cloud)   # quân cờ chỉ còn bóng mờ dưới trời đen
    sky=SKY+cloud*np.array((24,29,42),np.float32)
    im=board*(1-cover)+sky*cover
    for k,strike in enumerate(STRIKES):
        age=frame-strike
        if 0<=age<len(FLASH):
            core,glow=bolt(k,w,h);power=(1,.9,.55,.28,.12)[age]
            near=.35+.65*np.clip(glow*1.6,0,1)              # chớp sáng quanh tia sét, không nháy trắng cả bàn
            im=im+(LIGHT*.55+board*.45-im)*(FLASH[age]*near)
            im=im+(np.array((120,170,255),np.float32)-im)*np.clip(glow*.85*power,0,1)
            im=im+(np.array((244,249,255),np.float32)-im)*np.clip(core*power,0,1)
    out=base.copy();out.paste(Image.fromarray(np.uint8(np.clip(im,0,255))),(x,y));return out
