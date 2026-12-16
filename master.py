import subprocess,json,re
def scan(p):
 r=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','loudnorm=I=-14:TP=-1.7:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True)
 return json.JSONDecoder().raw_decode(r.stderr[r.stderr.rfind('{'):])[0]
if __name__=='__main__':
 d=scan('cache/v3.wav')
 filt='loudnorm=I=-14:TP=-1.7:LRA=9:linear=true:'+':'.join('measured_'+k+'='+d['input_'+k] for k in ['i','tp','lra','thresh'])+':offset='+d['target_offset']
 subprocess.run(['ffmpeg','-v','error','-y','-i','cache/v3.wav','-af',filt,'-ar','48000','-c:a','aac','-b:a','160k','cache/master.m4a'],check=True)
