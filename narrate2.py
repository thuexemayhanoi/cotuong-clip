from pathlib import Path
import sys,hashlib,time,json
def cues():
 for line in Path('data/storm.txt').read_text().splitlines():
  if not line.strip():continue
  tag,*clauses=line.split('|')
  for s in clauses:yield tag,s
def wav(s):return Path('cache/hd-'+hashlib.sha256(s.encode()).hexdigest()+'.wav')
if __name__=='__main__':
 from offline import isolate
 isolate()
 from vieneu.v3turbo import V3TurboVieNeuTTS
 from vieneu._v3_turbo_engine.onnx_runtime_lite import OnnxV3LiteEngine
 import soundfile as sf
 if Path("cache/codec").exists():
  OnnxV3LiteEngine._fetch=staticmethod(lambda *args:Path('cache/codec'))
  model=V3TurboVieNeuTTS(backbone_repo="cache/model",onnx_dir="cache/model/onnx_int8",threads=2)
 else:model=V3TurboVieNeuTTS(device='cpu',precision='int8',threads=2)
 while True:
  for j,(tag,s) in enumerate(cues()):
   if j%3!=int(sys.argv[1]) or wav(s).exists():continue
   for _ in range(3):
    x=model.infer(s,voice='Hải Đăng',temperature=.68,denoise=False)
    if .13<len(x)/48000/len(s.split())<.44:break
   print(j,len(x)/48000,s,flush=True)
   sf.write(str(wav(s)),x,48000)
  break
