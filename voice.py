from engine import *
import numpy as np, wave,random,sys
from piper_tts import PiperVoice,SynthesisConfig
from scipy.io import wavfile
from scipy.signal import resample
N=dict(zip('rncabpk','xe mã pháo sĩ tượng tốt tướng'.split()))
num='không một hai ba bốn năm sáu bảy tám chín'.split()
def say(f,m):
 w=ff.get_san(V,f,up(m),False,ff.NOTATION_XIANGQI_WXF)
 return N[board(f)[m[:2]].lower()]+' '+' '.join(num[int(s)] if s.isdigit() else {'+':'tiến','-':'thoái','=':'bình'}.get(s,'') for s in w[1:])
def scenes(d):
 rows=d['positions'];names=[d['meta'][x] for x in ['Black','Red']]
 special={0:'Đêm nay trên đỉnh Vân Các, hai trí tuệ nhân tạo giao đấu. Bích Hải cầm đỏ, Hỏa Vân cầm đen. Hãy để mắt đến con tốt biên bên trái.',1:'Bích Hải mở hội bằng pháo đầu. Giữa chín đường dọc, chọn ngay đường khó nhường nhau nhất.',9:'Binh đỏ ăn tốt qua sông. Qua được sông thì đi ngang được, nhưng qua nổi cửa xe hay không lại là chuyện khác.',27:'Pháo đỏ nổ giữa lòng thành! Lấy tốt chiếu tướng. Đằng sau tiếng vang ấy là một cuộc đổi quân cực kỳ dữ dội.',28:'Mã đen nhảy vào nuốt pháo. Hãy nhìn sang cánh trái màn hình, hai xe đen cùng đứng trên một đường.',29:'Xe đỏ đòi lại mã. Nếu chỉ tính riêng chỗ này thì sổ nợ đã cân. Nhưng Hỏa Vân còn một khoản bên kia!',30:'Xe đen lao xuống, lấy tượng chiếu tướng. Con xe phía sau đứng xa mà tiếp sức được ngay.',31:'Đỏ dùng xe ăn xe để giải vây. Khổ nỗi, vừa dọn xong chiếc đầu thì chiếc thứ hai đã trông thấy đáy thành.',32:'Lại chiếu! Xe sau thu hồi vốn, giờ đến lượt Bích Hải phải tìm vật chắn ngang.',33:'Pháo về lót đáy. Một quân sinh ra để đánh cách mặt, hôm nay phải đem thân che ngay mặt tướng.',54:'Nhớ chú tốt biên đầu phim chứ? Giờ mới bước bước đầu tiên. Mấy vị cao thủ đánh nhau mỏi tay rồi mới thấy anh này đến.',82:'Tốt biên của Hỏa Vân qua sông. Từ đây anh chàng đi bộ đã có quyền rẽ ngang.',128:'Đến đây tốt mới rẽ. Mỗi bước có một gang, nhưng cứ nhìn khoảng cách từ nó tới cửa cung mà xem.',134:'Đen thu luôn tốt đỏ bằng tướng. Cuộc đua của hai chú lính kết thúc, chỉ còn người bên trái tiếp tục hành trình.',136:'Tốt đen áp sát cung. Từ một góc rất xa, bây giờ chính nó làm nhiệm vụ khóa cửa.',148:'Xe đen bình sang trái. Đường xuống đáy đã thông. Thử tìm xem Đỏ còn lấy gì đỡ được?',150:'Chiếu sát đáy! Bích Hải chỉ còn một câu trả lời. Mời vị cận thần bước ra chịu trận.',151:'Sĩ lùi che. Và giờ, hãy nhìn xem ai đang giữ chân cho chiếc xe sắp tới.',152:'Xe lấy sĩ, chiếu bí! Tốt đen giữ xe. Người đi bộ đến muộn lại là người đóng cánh cửa cuối cùng. Hỏa Vân thắng ván đấu giữa hai máy.'}
 pilot=load("data/pilot.pgn")[1]
 for i,r in enumerate(rows):
  if [x['move'] for x in rows[1:]]==pilot and names==['Hỏa Vân','Bích Hải'] and i in special:yield i,special[i];continue
  if not i:yield i,'Kỳ đài Vân Các mở hội. Mời chư vị theo dõi cuộc giao đấu giữa hai trí tuệ nhân tạo.';continue
  f=rows[i-1]['fen'];m=r['move'];b=board(f);name=names[i%2];p=N[b[m[:2]].lower()]
  move=say(f,m);cap=r['captured'];opts=legal(r['fen']);a=board(r['fen'])
  start=random.choice([name+' đi '+move,'Đến lượt '+name+', '+move,'Bên '+('đỏ' if i%2 else 'đen')+' đi '+move,move.capitalize(),name+' chọn '+move])
  if cap:start+=', lấy '+N[cap.lower()]
  pv=r['pv']
  if not opts:end='Hết đường thoát, ván đấu khép lại tại đây.'
  elif 'check' in r['flags']:end='Chiếu tướng! '+('Chỉ có một đường giải vây, '+say(r['fen'],opts[0]) if len(opts)==1 else 'Có '+str(len(opts))+' cách hợp lệ để đỡ đòn.')
  elif i%5==1 and len(pv[0]['line'])>=2:
   x,y=pv[0]['line'][:2];end='Thử tính một nhánh, '+say(r['fen'],x)+', rồi '+say(step(r['fen'],x),y)
  elif i%4==2 and len(pv)>1:end='Nếu là chư vị, sẽ chọn '+say(r['fen'],pv[0]['line'][0])+' hay '+say(r['fen'],pv[1]['line'][0])+'?'
  elif any(x[2:]==m[2:] for x in opts):end='Quân này có thể bị bắt ngay bằng '+say(r['fen'],next(x for x in opts if x[2:]==m[2:]))+'. Có nên ăn không?'
  elif i%3==0:
   left=[N[x] for x in 'rcnp' for q in a.values() if q.lower()==x and q.isupper()==bool(i%2)]
   end='Điểm lại lực lượng tấn công của '+name+', còn '+', '.join(left) if left else 'Chỉ còn quân phòng thủ.'
  elif rows[i-1]['pv'][0]['line'][0]!=m:end=random.choice(['Ở đây máy phân tích lại thiên về ','Có một ngả khác vừa bỏ qua, ','Một phương án đáng cân nhắc trước đó là '])+say(f,rows[i-1]['pv'][0]['line'][0])
  else:end=random.choice(['Đối phương có thể đáp bằng ','Thử đứng bên kia bàn cờ, chư vị có nghĩ tới ','Máy tính gợi ý một đường đáp trả, '])+say(r['fen'],pv[0]['line'][0])
  yield i,start+'. '+end.rstrip('.')+'.'
def speech(lines,key,v='tramvang',target=955,speed=1):
 model=PiperVoice.load(str(next(Path('cache').glob(v+'*.onnx'))));clips=[]
 for i,text in lines:
  for phrase in re.split(r'(?<=[.!?]) ',text):
   path=Path('cache/'+hashlib.sha256((v+phrase).encode()).hexdigest()+'.wav')
   if not path.exists():
    with wave.open(str(path),'wb') as w:model.synthesize_wav(phrase,w,syn_config=SynthesisConfig(noise_scale=.52,noise_w_scale=.41))
   x=wavfile.read(path)[1].astype(float)/32768
   clips.append((i,phrase,x))
 raw=sum(len(x) for _,_,x in clips)/22050
 print(key,raw,len(clips),flush=True)
 rate=(target-len(clips)*.38)/raw
 track=np.zeros(target*22050);t=0;timeline=[]
 for j,(i,phrase,x) in enumerate(clips):
  n=round(len(x)*rate);a=round((t+.18)*22050)
  y=resample(x,n);track[a:a+n]=y*min(.67/max(.01,max(abs(y))),.115/max(.01,np.std(y)))
  t+=n/22050+.38
  timeline.append([i,phrase,round(a/735),round((a+n)/735)])
  if not j or clips[j-1][0]!=i:
   z=np.arange(6000)/22050;track[a:a+6000]+=.105*np.sin(1300*z+5*np.sin(z*170))*np.exp(-24*z)
 for j in range(target):
  z=np.arange(min(len(track)-j*22050,66150))/22050
  f=[110,165,220,247,330,294,220,165,147,220,294,330,440,392,294,220][j%16]
  track[j*22050:j*22050+len(z)]+=.012*np.sin(6.283*f*z)*(1-np.exp(-80*z))*np.exp(-1.9*z)
 wavfile.write('out/'+key+'.wav',22050,np.int16(track*31000))
 Path('out/'+key+'.json').write_text(json.dumps(timeline,ensure_ascii=False))
 def stamp(f):return time.strftime('%H:%M:%S',time.gmtime(f//30))+',%03d'%round(f%30*1000/30)
 Path('out/'+key+'.srt').write_text(''.join(f'{j+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n' for j,(_,s,a,b) in enumerate(timeline)))
if __name__=='__main__':
 random.seed(13);speech(list(scenes(json.load(open('out/AI.json')))),'Arena')
