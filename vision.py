"""Never infer side to move from a still. Explicit confirmation required."""
from engine import *
from PIL import Image,ImageDraw
import numpy as np
def detect(im):
 from film import stone
 im=im.convert('RGB').resize((1920,1080))
 def sample(a,x,y):return np.array(a.crop((x-30,y-30,x+30,y+30)).resize((30,30)),dtype=float)
 templates={}
 for c in 'RNCABPKrncabpk':
  p=Image.new('RGB',(100,100));stone(ImageDraw.Draw(p),(50,50),c);templates[c]=sample(p,50,50)
 lines=[];review=[]
 for j in range(10):
  line=''
  for i in range(9):
   a=sample(im,600+90*i,62+90*j)
   err,c=min((np.abs(a-v).mean(),c) for c,v in templates.items())
   if 20<err<43:review.append(chr(97+i)+str(9-j))
   line+=c if err<31 else '.'
  lines.append(re.sub(r'\.+',lambda x:str(len(x[0])),line))
 return '/'.join(lines),review
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('image');a.add_argument('side',choices=['w','b']);a.add_argument('--backend',choices=['studio','tsoj','raku'],default='studio');a.add_argument('--confirm')
 x=a.parse_args();review=[]
 if x.backend=='raku':
  import requests
  d=requests.post('http://127.0.0.1:8000/v1/recognitions',files={'image':open(x.image,'rb')},data={'side_to_move':x.side},timeout=40,allow_redirects=False).json()
  if d['status']!='accepted':raise SystemExit('Review required')
  layout=d['fen'].split()[0]
 elif x.backend=='tsoj':
  from chess_diagram_to_fen import get_fen
  layout=get_fen(img=Image.open(x.image),game='xiangqi',auto_rotate_image=True,auto_rotate_board=True).fen.split()[0]
 else:layout,review=detect(Image.open(x.image))
 f=layout+' '+x.side+' - - 0 1'
 print('Candidate',f,'Review',review)
 if x.confirm!=layout or ff.validate_fen(f,V)!=1:raise SystemExit('Check every square and confirm layout')
 Path('out/approved.fen').write_text(f)
