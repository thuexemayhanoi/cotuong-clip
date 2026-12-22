"""Deterministic portrait status strip separated from board geometry."""
BOX=(88,1491,900,1556)
CENTER=((BOX[0]+BOX[2])//2,(BOX[1]+BOX[3])//2)
WAITING="ĐANG ĐI QUÂN"

def landing_frame(scene, default_delay):
    hit=scene.get("hit_frame")
    return scene["from_frame"]+default_delay if hit is None else hit

def move_landed(scene, frame, default_delay):
    """Đã được hiện phụ đề chưa. Cảnh giới thiệu ván có `caption_frame`: chờ hết giông."""
    if not scene.get("move"):
        return scene.get("caption_frame") is None or frame>=scene["caption_frame"]
    return frame>=landing_frame(scene,default_delay)

def subtitle_start(scene, default_delay):
    """Hold the whole move caption so wording cannot reveal the outcome early."""
    if scene.get("move"):
        return landing_frame(scene, default_delay)
    return scene["from_frame"] if scene.get("caption_frame") is None else scene["caption_frame"]


def split_at_landing(scene, frame, count, default_delay):
    """Do not repeat a pre-landing image over the first landed frame."""
    if scene.get("move") or scene.get("caption_frame") is not None:
        hit = subtitle_start(scene, default_delay)
        if frame < hit < frame + count:
            return hit - frame
    return count


def draw_move_cue(draw, landed, event, move, font):
    text=(f"{event}  •  {move}" if event else move) if landed else WAITING
    for size in range(41,17,-1):
        face=font(size)
        l,t,r,b=draw.textbbox(CENTER,text,font=face,anchor="mm")
        if BOX[0]+20<=l and r<=BOX[2]-20 and BOX[1]+4<=t and b<=BOX[3]-4:
            break
    else:
        raise ValueError("Nhãn không vừa vùng an toàn")
    draw.rectangle(BOX,fill="#07121b")
    draw.rounded_rectangle(BOX,radius=12,fill="#0d2c25",outline="#b58a4c",width=2)
    draw.text(CENTER,text,font=face,fill="#fff0d1",anchor="mm")
    return text
