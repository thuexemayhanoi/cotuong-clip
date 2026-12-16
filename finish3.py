from v3 import *
# Only update late mate captions, reusing the other encoded segments.
import v3
def corrected(tag,back=False):
 im=layout(tag,back);i=int(tag.split(':')[0])
 if i<133:return im
 d=ImageDraw.Draw(im);d.rectangle((6,933,451,985),fill='#071320')
 if ':' in tag:
  scoreline='BIẾN CHIẾU BÍ' if 'mate' in position(tag)['flags'] else 'ĐEN CÓ ĐƯỜNG SÁT'
 elif i==152:scoreline='XE ĐƯỢC TỐT GIỮ'
 elif abs(R[i]['red'])>29000:scoreline='ĐEN CÓ ĐƯỜNG SÁT'
 else:scoreline='Điểm Đỏ   %+.0f'%R[i]['red']
 label(d,238,960,scoreline,23)
 return im
v3.layout=corrected
if __name__=='__main__':
 for j in range(18,len(groups)):Path(f'cache/p{j:02}.sig').unlink(missing_ok=True)
 with ProcessPoolExecutor(3) as pool:list(pool.map(segment,range(18,len(groups))))
 Path('cache/final-list').write_text(''.join("file 'p%02d.mp4'\n"%j for j in range(len(groups))))
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','cache/final-list','-i','cache/master.m4a','-c','copy','-shortest','-movflags','+faststart','out/NhatTot-V3.mp4'],check=True)
