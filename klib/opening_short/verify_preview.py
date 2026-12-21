"""Validate the actual 50–55s preview and print a non-sensitive receipt."""
import argparse
import json
import re
import subprocess
from pathlib import Path

from PIL import Image

from engine import step, ff, V, up
from klib import digest
from klib.namegate import passed

TIME = re.compile(r'(\d{2}):(\d{2}):(\d{2}),(\d{3})')


def require(x, description):
    if not x:
        raise ValueError(description)


def ms(t):
    h, m, s, f = map(int, t)
    return ((h*60+m)*60+s)*1000+f


def verify(video):
    name = video.with_suffix('')
    required = [name.with_suffix(ext) for ext in ('.mp4', '.srt', '.jpg', '.json',
                                                  '.timeline.json', '.namegate.json', '.qa.json')]
    require(all(x.is_file() and x.stat().st_size for x in required), 'Thiếu tệp')
    require(passed(video), 'Namegate không PASS hoặc mã băm không khớp')
    meta = json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(video)]))
    length = float(meta['format']['duration'])
    v = next(s for s in meta['streams'] if s['codec_type']=='video')
    a = next(s for s in meta['streams'] if s['codec_type']=='audio')
    require(50 <= length <= 55 and v['r_frame_rate']=='30/1' and v['avg_frame_rate']=='30/1'
            and (v['width'],v['height'])==(1080,1920) and v['codec_name']=='h264'
            and a['codec_name']=='aac' and a['sample_rate']=='48000', 'Sai chuẩn video/audio')
    with Image.open(name.with_suffix('.jpg')) as jpg:
        require(jpg.size==(1080,1920), 'Sai kích thước JPG')
        jpg.verify()
    timeline=json.loads(name.with_suffix('.timeline.json').read_text())
    frames=timeline['frames']
    require(frames==int(v['nb_frames'])==round(length*30), 'Sai tổng số khung')
    move_count=0
    for c in timeline['scenes']:
        if m := c['move']:
            require(step(c['before'],m)==c['after'] and c['check']==ff.gives_check(V,c['before'],[up(m)]),
                    'Nước đi hoặc kết luận chiếu không khớp engine')
            require(c['from_frame']<=c['hit_frame']<c['to_frame'], 'Sai thời điểm quân đáp')
            move_count+=1
    spans=0
    end=0
    for block in name.with_suffix('.srt').read_text().strip().split('\n\n'):
        lines=block.splitlines()
        require(len(lines)>=3 and lines[0]==str(spans+1), 'Cấu trúc SRT sai')
        cue=TIME.findall(lines[1])
        require(len(cue)==2, 'Timestamp SRT sai')
        start, stop = map(ms,cue)
        require(end<=start<stop<=round(length*1000), 'Cue vượt đoạn hoặc chồng nhau')
        end=stop
        spans+=1
    seo=json.loads(name.with_suffix('.json').read_text())
    require(all(seo[k] for k in ('title','description','tags','keywords','primary_keyword','hashtags'))
            and seo['matrix_id']==video.stem and seo['duration_seconds']==round(length)
            and seo['privacyStatus']=='private' and seo['status']=='REVIEW','SEO không khớp clip')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(video),'-map','0:v','-map','0:a',
                    '-f','null','-'],check=True)
    mix=subprocess.run(['ffmpeg','-hide_banner','-i',str(video),'-vn','-af',
                        'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json',
                        '-f','null','-'],capture_output=True,text=True,check=True).stderr
    marker = mix.rfind('{')
    metrics = json.JSONDecoder().raw_decode(mix[marker:])[0]
    lufs, peak = float(metrics['input_i']), float(metrics['input_tp'])
    require(-17 < lufs < -12 and peak < 0, 'Âm lượng ngoài ngưỡng preview')
    gate=json.loads(name.with_suffix('.namegate.json').read_text())
    return dict(id=video.stem,duration=length,frames=frames,moves=move_count,cues=spans,lufs=lufs,
                true_peak_dbtp=peak,ocr_frames=gate['layers']['ocr_frames'],
                asr_segments=gate['layers']['asr_segments'],sha256=digest(video),
                preview='PASS',watermark='REVIEW_XQW1',youtube='NOT_UPLOADED')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('video',type=Path)
    print(json.dumps(verify(p.parse_args().video),ensure_ascii=False))
