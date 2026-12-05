# REF | v2r side-by-side, aligned on the kick (ref f431 <-> v2r t=4.3 s), 10 fps output
import os,sys,subprocess
from PIL import Image,ImageDraw
S='/workspace/mv-v2r-stills'; os.makedirs(S+'/sbsimg',exist_ok=True)
def build(n0,n1,name):
  for f in os.listdir(S+'/sbsimg'): os.remove(S+'/sbsimg/'+f)
  for i,n in enumerate(range(n0,n1+1)):
    a=Image.open(f'{S}/ref/p3_{n:04d}.png').convert('RGB').resize((360,640))
    b=Image.open(f'{S}/sbs/v{n:04d}.png').convert('RGB').resize((360,640))
    W=Image.new('RGB',(724,680),(15,15,15)); W.paste(a,(0,0)); W.paste(b,(364,0)); d=ImageDraw.Draw(W)
    tk=(n-431)/30
    d.text((6,648),f'REF punch3 f{n}  kick{tk:+.3f}s',fill=(255,255,255)); d.text((370,648),f'v2r t={4.3+tk:.3f}s  kick{tk:+.3f}s',fill=(255,255,0))
    W.save(f'{S}/sbsimg/s{i:04d}.png')
  subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','10','-i',f'{S}/sbsimg/s%04d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','17',f'{S}/{name}'],check=True)
build(416,456,'v2r-vs-ref-beat-10fps.mp4')
build(360,540,'v2r-vs-ref-360-540-10fps.mp4')
