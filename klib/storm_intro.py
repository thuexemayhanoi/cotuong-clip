"""Giông mở màn: chỉ phủ bàn cờ, không đụng kỳ phổ/nhãn kỳ thủ; frame 60 trở về nguyên bản.

Khung ở đây tính từ đầu ván. Phim dài có intro thương hiệu thì giông vào ngay sau intro (khung 300 của timeline)."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from v7.sound_cp08 import INTRO_FRAMES, FLASH_FRAME

BOARD_XY = (540,2)


def match(plan):
    return plan.get('format') == 'long' and len(plan.get('players',[]))==2


def eligible(plan,c,frame):
    return match(plan) and c.get('ply')==0 and not c.get('move') and c.get('kind')=='main' and 0 <= frame < INTRO_FRAMES


def enabled(plan,c,frame):
    """Không thêm mây lên timeline cũ chưa có tiếng sấm CP08. `frame` là khung của Master Timeline."""
    from .brand_intro import offset
    return plan.get("sound_profile") == "CP08" and eligible(plan,c,frame-offset(plan))


@lru_cache(maxsize=1)
def texture():
    rng=np.random.default_rng(8903);w,h=240,264;out=np.zeros((h,w),np.float32)
    for n,weight in [(4,.36),(8,.28),(17,.20),(33,.11),(65,.05)]:
        patch=Image.fromarray(np.uint8(rng.random((n,n))*255)).resize((w,h),Image.Resampling.BICUBIC)
        out+=weight*np.asarray(patch,dtype=np.float32)/255
    # Vách mây thay đổi độ dày, không phải một lớp xám đồng nhất.
    return np.clip((out-.17)*1.5,0,1)


def overlay_board(base, frame, xy=BOARD_XY,size=(840,930)):
    if not 0<=frame<INTRO_FRAMES:return base
    # 0–12 vào mây; 42–59 tan hoàn toàn. Một nháy dịu ở frame 15.
    amount=min(1,frame/12,(INTRO_FRAMES-1-frame)/17)
    if amount<=0:return base
    x,y=xy;w,h=size
    board=base.crop((x,y,x+w,y+h)).convert('RGB')
    tx=np.roll(texture(),shift=(round(frame*.26),-round(frame*.52)),axis=(0,1))
    alpha=np.uint8((.19+.57*tx)*amount*255)
    mask=Image.fromarray(alpha,'L').resize((w,h),Image.Resampling.BICUBIC)
    color=Image.new('RGB',(w,h),(22,29,42))
    cloud=Image.composite(color,board,mask)
    # Không chớp trắng toàn màn hình; nét sét nằm ở dải mây của bàn.
    flash={FLASH_FRAME-1:.045,FLASH_FRAME:.23,FLASH_FRAME+1:.10,FLASH_FRAME+2:.03}.get(frame,0)
    if flash:
        cloud=Image.blend(cloud,Image.new('RGB',(w,h),(180,201,227)),flash)
        if frame in (FLASH_FRAME,FLASH_FRAME+1):
            pts=[(.66,.04),(.60,.16),(.64,.22),(.53,.34),(.56,.39),(.48,.52)]
            line=[(round(a*w),round(b*h)) for a,b in pts]
            glow=Image.new('RGBA',(w,h),(0,0,0,0));g=ImageDraw.Draw(glow)
            g.line(line,fill=(128,192,255,110),width=max(2,w//70),joint='curve')
            glow=glow.filter(ImageFilter.GaussianBlur(max(2,w//180)))
            g=ImageDraw.Draw(glow);g.line(line,fill=(221,239,255,235 if frame==FLASH_FRAME else 86),width=max(2,w//260),joint='curve')
            cloud=Image.alpha_composite(cloud.convert('RGBA'),glow).convert('RGB')
    out=base.copy();out.paste(cloud,(x,y));return out
