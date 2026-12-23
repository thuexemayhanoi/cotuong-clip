"""Dựng bài khai cuộc dọc trên bàn và quân ngọc V5 của dự án. Bản xem trước riêng tư.

Mở bằng INTRO SHORTS 10 giây (klib/brand_intro.py); phụ đề, timeline và mốc giây dời theo."""
import json, sys, math, re, wave, subprocess, hashlib, tempfile, os, difflib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from .prepare import ROOT
from klib.studio import table, music, stamp, note, HIT, FPS, RATE, BLOCK
from klib.speech import voice_file
from klib.namegate import pre, require_clean, strings
from klib import digest
from klib import brand_intro
W,H=1080,1920
GOLD='#F5CF86';CREAM='#FFF2D5';MUTED='#91B9B5'; DARK='#071923';TEAL='#8CF2DA'
FONTDIR=Path('/usr/share/fonts/truetype/noto')
from functools import lru_cache
@lru_cache(None)
def font(n,bold=True):
    return ImageFont.truetype(str(FONTDIR/('NotoSans-Bold.ttf' if bold else 'NotoSans-Regular.ttf')),n)
def txt(d, xy, s, n, col=CREAM, bold=True, anchor='mm'):
    d.text(xy,s,font=font(n,bold),fill=col,anchor=anchor)
def fit(s,n,mx):
    while font(n).getlength(s)>mx and n>18:n-=1
    return n
def wrap(s,size,width=890):
    lines=[];line=''
    for t in s.split():
        cand=(line+' '+t).strip()
        if line and font(size).getlength(cand)>width:
            lines.append(line);line=t
        else:line=cand
    if line:lines.append(line)
    return lines
def canvas(p,c,i,thumb=False):
    # dark jade gradient, large board with safe-area margin on right/bottom.
    y,x=np.mgrid[:H,:W]
    glow=np.clip(1-((x-W*.38)/(W*.9))**2-((y-H*.34)/(H*.86))**2,0,1)
    colors=np.clip(np.array([5,17,26])+glow[:,:,None]*np.array([12,34,33]),0,255).astype(np.uint8)
    im=Image.fromarray(colors,'RGB');d=ImageDraw.Draw(im)
    d.rounded_rectangle((42,55,946,125),14,outline='#56756D',width=2)
    txt(d,(67,90),'KỲ ĐÀI PHONG VÂN',29,GOLD,True,'lm')
    txt(d,(920,90),p['id'],28,MUTED,True,'rm')
    a,b=p['cover']
    txt(d,(494,203),a,fit(a,78,890),GOLD)
    txt(d,(494,289),b,fit(b,69,890),CREAM)
    if not thumb:
        d.rounded_rectangle((46,334,944,397),12,fill='#183B3C')
        txt(d,(495,365),c['label'],fit(c['label'],33,850),TEAL)
    else:
        txt(d,(494,365),'BÀI HỌC CỜ TƯỚNG' if p.get('series') else 'HỌC KHAI CUỘC CỜ TƯỚNG',32,TEAL)
    d.rounded_rectangle((39,408,952,1421),18,fill='#09141B',outline=GOLD,width=3)
    if not thumb:
        if c['move']:
            mover='ĐỎ' if c['before'].split()[1]=='w' else 'ĐEN'
            title=mover+'  '+note(c['before'],c['move']).upper()
        elif c['kind']=='return':title='BIẾN MINH HỌA • VỀ THẾ GỐC'
        else:title='BÀI HỌC CỜ TƯỚNG' if p.get('series') else 'BÀI HỌC KHAI CUỘC'
        txt(d,(495,1473),title,fit(title,36,895),GOLD)
        d.rounded_rectangle((45,1524,944,1741),18,fill='#091923',outline='#42615D',width=2)
        d.rounded_rectangle((45,1783,944,1791),4,fill='#2F4D4C')
        d.rounded_rectangle((45,1783,45+round(899*(i+1)/len(p['scenes'])),1791),4,fill=GOLD)
        txt(d,(46,1830),f'BÀI {p["id"][-2:]}  /  {i+1:02d}–{len(p["scenes"]):02d}',23,MUTED,True,'lm')
        txt(d,(946,1830),'THẾ MINH HỌA',23,MUTED,True,'rm')
    else:
        txt(d,(494,1510),('THỬ TÀI TRONG %d GIÂY' % p['duration']) if p.get('series') else 'HỌC CỜ TRONG 3 PHÚT',55,GOLD)
        txt(d,(494,1595),'XEM NƯỚC ĐI • HIỂU Ý ĐỒ',32,CREAM)
        txt(d,(494,1700),('BÀI TẬP  /  ' if p.get('series') else 'KHAI CUỘC  /  ')+p['id'],29,MUTED)
    return im

def frame(im,plate,sub):
    z=im.copy(); z.paste(plate.resize((900,996),Image.Resampling.LANCZOS),(45,415))
    if sub:
        d=ImageDraw.Draw(z)
        lines=wrap(sub,45,845)
        if len(lines)>3:raise ValueError(lines)
        for j,l in enumerate(lines):txt(d,(495,1632+int((j-(len(lines)-1)/2)*56)),l,45,CREAM)
    return z

def chunks(text):
    # Cues 6–15 words, each up to two lines at 45pt.
    result=[]; cur=''
    for word in text.split():
        cand=(cur+' '+word).strip()
        if cur and len(wrap(cand,45,845))>2:
            result.append(cur);cur=word
        else:cur=cand
        if cur.endswith(('.', '?', '!')) and cur:
            result.append(cur);cur=''
    if cur:result.append(cur)
    return result

def align(text, samples, model=None):
    cs=chunks(text)
    # Align to clipped TTS using timestamp of decoded words. If unavailable
    # use proportional syllable count and nearby natural pauses.
    n=len(samples); words=text.split(); weights=np.array([max(1,len(w))**.35 for w in words]); acc=np.r_[0, np.cumsum(weights)]; acc*=n/acc[-1]
    if model:
        try:
            from scipy.signal import resample_poly
            segs,_=model.transcribe(resample_poly(samples,1,3),language='vi',word_timestamps=True,beam_size=1,condition_on_previous_text=False)
            real=[]
            def normal(s):
                import unicodedata
                return re.sub(r'\W','',unicodedata.normalize('NFKD',s.lower().replace('đ','d')).encode('ascii','ignore').decode())
            for s in segs:
                for a in s.words or []:
                    ww=a.word.split()
                    for j,b in enumerate(ww):
                        real.append((normal(b),int((a.start+(a.end-a.start)*j/len(ww))*RATE)))
            match=difflib.SequenceMatcher(a=[normal(w) for w in words],b=[w for w,_ in real],autojunk=False)
            pairs={0:0,len(words):n}
            for a,b,k in match.get_matching_blocks():
                for z in range(k):
                    if a+z:pairs[a+z]=min(n,real[b+z][1])
            if len(pairs)>len(words)*.55:
                ix=sorted(pairs); acc=np.interp(np.arange(len(words)+1),ix,[pairs[i] for i in ix])
        except Exception as e:print('Alignment fallback',str(e)[:200],flush=True)
    pts=[0];wi=0
    # Find nearby quiet region to improve estimated boundary when no word match.
    for c in cs[:-1]:
        wi+=len(c.split()); q=int(acc[wi]); delta=int(.16*RATE)
        opts=list(range(max(pts[-1]+int(.24*RATE),q-delta),min(n-int(.25*RATE),q+delta)+1,int(.02*RATE)))
        if opts:q=min(opts,key=lambda a:np.mean(samples[max(0,a-400):min(n,a+400)]**2)+.0001*abs(a-int(acc[wi]))/RATE)
        pts.append(max(pts[-1]+1,min(n-1,q)))
    pts.append(n);return list(zip(cs,pts[:-1],pts[1:]))

def run(id):
    src=ROOT/(id+'.plan.json');pre(src);p=json.loads(src.read_text())
    scenes=p['scenes']; target=p['duration']*FPS
    wavs=[]
    for c in scenes:
        sr, pcm=wavfile.read(voice_file(c['text']));assert sr==RATE and pcm.dtype==np.int16
        a=pcm.astype(np.float32)/32768
        a*=min(.135/(np.sqrt(np.mean(a*a))+1e-7),.82/(np.max(np.abs(a))+1e-7))
        wavs.append(a)
    # Account for spoken duration, lead animation/quiet tail, then spread
    # remaining frames across scenes, with extra thinking time on questions.
    lead=25
    base=[lead+math.ceil(len(a)/BLOCK)+30 for a in wavs]
    spare=target-sum(base)
    if spare<0:raise ValueError(f'Lời quá dài cho {p["id"]}: {p["duration"]} giây')
    weight=[2 if 'THỬ THÁCH' in c['label'] or 'CHỌN TỐT' in c['label'] else 1 for c in scenes]
    extra=[spare*w//sum(weight) for w in weight];extra[-1]+=spare-sum(extra)
    durations=[b+e for b,e in zip(base,extra)]
    out=ROOT/id;out.mkdir(exist_ok=True)
    stem=out/id
    # No private copyright config or persistent registry mounted. Private preview
    # carries no allocated XQW1 ID; attach evidence for release-stage marking.
    model=None
    if os.environ.get('XQ_WHISPER_DIR'):
        try:
            from faster_whisper import WhisperModel
            model=WhisperModel(str(Path(os.environ['XQ_WHISPER_DIR'])/'base'),device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
        except Exception as e:print('Word alignment unavailable',e)
    mix=np.zeros(target*BLOCK,np.float32);srt=[];timeline=[];pos=0
    with tempfile.TemporaryDirectory(prefix=id+'-') as t:
        t=Path(t);ffconcat=['ffconcat version 1.0'];j=0;timed=0
        def put(im,frames):
            nonlocal j,timed
            if frames<=0:return
            dest=t/f'{j:05d}.jpg'; im.save(dest,quality=92,subsampling=0);j+=1;timed+=frames
            ffconcat.extend([f"file '{dest}'",f"duration {frames/FPS:.9f}"])
        for i,(c,a,dur) in enumerate(zip(scenes,wavs,durations)):
            start=pos; end=start+dur
            c=dict(c);c.update(from_frame=start,to_frame=end,voice_start=(start+lead)*BLOCK,voice_samples=len(a),hit_frame=start+HIT if c['move'] else None)
            timeline.append(c)
            m=np.zeros(dur*BLOCK,dtype=float);music(m,start,True)
            u=lead*BLOCK;m[u:u+len(a)]+=a
            if c['move']:
                hit=HIT*BLOCK;z=np.arange(min(len(m)-hit,int(.24*RATE)))/RATE
                m[hit:hit+len(z)]+=.12*np.exp(-z*27)*(np.sin(2*np.pi*350*z)+.35*np.sin(2*np.pi*900*z))
            mix[start*BLOCK:end*BLOCK]=m
            im=canvas(p,c,i);make_plate=table(c)
            if c['move']:
                # A real moving piece from the V5 board renderer, same HIT frame.
                for h in range(HIT+1):put(frame(im,make_plate(h),''),1)
                put(frame(im,make_plate(HIT+12),''),lead-HIT-1)
            else:put(frame(im,make_plate(HIT+12),''),lead)
            plate=make_plate(HIT+12);spoken=0
            for sub,left,right in align(c['text'],a,model):
                lo=round(left/BLOCK);hi=math.ceil(right/BLOCK); lo=max(spoken,lo); hi=max(lo+1,hi)
                if lo>spoken:put(frame(im,plate,''),lo-spoken)
                put(frame(im,plate,sub),hi-lo);spoken=hi
                srt.append((start+lead+lo,start+lead+hi,'\n'.join(wrap(sub,45,845))))
            tail=dur-lead-spoken
            put(frame(im,plate,'Bạn chọn nước nào?' if 'THỬ THÁCH' in c['label'] or 'CHỌN TỐT' in c['label'] else ''),tail)
            pos=end
            print(id,i+1,'/',len(scenes),'time',round(pos/FPS,1),'speech',round(len(a)/RATE,2),flush=True)
        assert timed==target,(timed,target)
        # final file repeated to make concat demuxer honor the last image.
        ffconcat.append(f"file '{t/f'{j-1:05d}.jpg'}'")
        # Use a 30fps image stream and integer frame count. The concat demuxer
        # uses 25fps timestamps for image2 unless we set framerate on each file.
        revised=[]
        for line in ffconcat:
            revised.append(line)
            if line.startswith('file '):revised.append('option framerate 30')
        listing=t/'frames.ffconcat';listing.write_text('\n'.join(revised)+'\n')
        wav=t/'mix.wav';wavfile.write(wav,RATE,np.int16(np.clip(mix,-.99,.99)*32767))
        # Loudness target. First pass measure then second pass linear normalize.
        audio=t/'norm.wav'
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-ac','1',str(audio)]
        subprocess.run(cmd,check=True)
        video=stem.with_suffix('.mp4')
        if video.exists(): raise FileExistsError(video)
        body=t/'noi-dung.mp4'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(listing),'-i',str(audio),'-vf','fps=30,format=yuv420p','-frames:v',str(target),'-t',str(p['duration']),'-c:v','libx264','-preset','veryfast','-crf','19','-threads','5','-c:a','aac','-b:a','160k','-movflags','+faststart',str(body)],check=True)
        intro=brand_intro.prepend_short(body,video)  # INTRO SHORTS 10 giây trước nội dung
    I=brand_intro.FRAMES; lead_s=I/FPS
    srt=[(a+I,b+I,s) for a,b,s in srt]
    for c in timeline:
        c.update(from_frame=c['from_frame']+I,to_frame=c['to_frame']+I,voice_start=c['voice_start']+I*BLOCK,hit_frame=c['hit_frame']+I if c['hit_frame'] is not None else None)
    srttext=''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(srt));stem.with_suffix('.srt').write_text(srttext)
    hi=0 if p.get('series') else (5 if id=='KC02' else 4); hero=scenes[hi]; thumbnail=frame(canvas(p,hero,hi,True),table(hero)(HIT+12),'');thumbnail.save(stem.with_suffix('.jpg'),quality=94)
    desc=p['title']+'\n\nMinh họa khai cuộc trên bàn 2D từ thế cờ tự soạn. Xem từng nước, so sánh hai phương án và thử trả lời câu hỏi trước khi xem đáp án.\n\nBạn chọn phương án nào? Bình luận nước đi của bạn. Đăng ký Kỳ Đài Phong Vân để học thêm khai cuộc và giải thế cờ.\n\n#CoTuong #KhaiCuoc #Shorts'
    seo=dict(title=p['title'],description=desc,tags=p['tags'],keywords=p['tags'],primary_keyword=p['keyword'],hashtags=['#CoTuong','#KhaiCuoc','#Shorts'],categoryId=20,defaultLanguage='vi',defaultAudioLanguage='vi',privacyStatus='private',playlist='Học khai cuộc cờ tướng',duration_seconds=p['duration']+lead_s,aspect_ratio='9:16',resolution='1080x1920',matrix_id=p['matrix'],episode=id,pinned_comment='Bạn chọn phương án A hay B? Hãy giải thích nước đi của mình.',status='REVIEW',source='Thế minh họa tự soạn, kiểm từng nước bằng pyffish.')
    if p.get('series') == 'matrix57':
        seo.update(description=f"{p['description']}\n\n{p['question']}\n\n" + ' '.join(p['hashtags']),
                   hashtags=p['hashtags'], pinned_comment=p['question'], playlist=p['playlist'])
    require_clean(list(strings(seo)),'seo');stem.with_suffix('.json').write_text(json.dumps(seo,ensure_ascii=False,indent=2))
    stem.with_suffix('.timeline.json').write_text(json.dumps(dict(title=p['title'],fps=FPS,frames=target+I,brand_intro=brand_intro.record(dict(format='short')),scenes=timeline),ensure_ascii=False,indent=2))
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames:format=duration','-of','json',str(video)]))
    dur=float(meta['format']['duration']);v=next(s for s in meta['streams'] if s['codec_type']=='video')
    low, high = (50, 55) if p.get('series') == 'matrix57' else (170, 175)
    low, high = low+lead_s, high+lead_s  # cộng 10 giây intro Shorts
    assert low<=dur<=high and v['width']==1080 and v['height']==1920 and v['r_frame_rate']=='30/1' and int(v['nb_frames'])==target+I
    assert all(I<=a<b<=target+I for a,b,s in srt) and all(a>=srt[i-1][1] for i,(a,b,s) in enumerate(srt) if i)
    qa=dict(status='REVIEW',duration=dur,frames=target+I,intro=dict(intro,check=brand_intro.verify_short(video)),resolution=[W,H],legal_moves=sum(bool(c['move']) for c in scenes),srt_cues=len(srt),audio='VieNeu TTS local; speech cue timing measured from WAV; individual cue boundaries via ASR when available and silence alignment',sha256=digest(video),watermark='XQW1 pending existing private owner config and persistent registry',source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),dhash={})
    for sec in (8+lead_s,lead_s+p['duration']//2,lead_s+p['duration']-10):
        img=stem.with_name(f'{id}-{sec}s.jpg');subprocess.run(['ffmpeg','-v','error','-y','-ss',str(sec),'-i',str(video),'-frames:v','1',str(img)],check=True)
        d=np.asarray(Image.open(img).convert('L').resize((9,8)));qa['dhash'][str(sec)]=format(int(''.join(map(str,(d[:,1:]>d[:,:-1]).flatten().astype(int))),2),'016x')
    stem.with_suffix('.qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
    print(json.dumps(qa,ensure_ascii=False),flush=True)
if __name__=='__main__':run(sys.argv[1])
