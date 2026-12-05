import sys,glob,os,numpy as np
from PIL import Image,ImageDraw
S='/workspace/mv-v2b-stills'; R='/workspace/slowmo/refs-raw'
pairs=[('01-idle','punch3_100'),('02-b1+0','punch3_431'),('03-b1+1','punch3_432'),('04-b1+2','punch3_433'),('05-b1+3','punch3_434'),
 ('06-b1-decay+20','punch3_300'),('07-b2+0','punch3_436'),('08-b2+1',None),('09-b2+2',None),('10-b2+3',None),('11-flash-white','beatflash_434'),('12-flash-black','beatflash_435')]
w,h=180,320
def st(a):
  a=a.astype(float); l=.2126*a[...,0]+.7152*a[...,1]+.0722*a[...,2]
  u=len(np.unique((a.astype(np.uint8)//1).reshape(-1,3)@np.array([65536,256,1])))
  return l.mean(),(l<16).mean(),(l>240).mean(),u
sheet=Image.new('RGB',(w*2*6+10, (h+30)*2),(20,20,20)); d=ImageDraw.Draw(sheet)
print('still | luma | nearBlack | nearWhite | unique')
for i,(s,r) in enumerate(pairs):
  a=np.array(Image.open(f'{S}/{s}.png').convert('RGB')); L,B,W,U=st(a)
  print(f'{s} | {L:.1f} | {B:.3f} | {W:.3f} | {U}')
  x=(i%6)*w*2+ (10 if i%6>=3 else 0)*0; y=(i//6)*(h+30)
  if r: sheet.paste(Image.open(f'{R}/{r}.png').convert('RGB').resize((w,h)),(x,y))
  sheet.paste(Image.fromarray(a).resize((w,h)),(x+w,y))
  d.text((x+2,y+h+2),f'REF {r or "-"}',fill=(200,200,200)); d.text((x+w+2,y+h+2),s,fill=(255,255,0)); d.text((x+w+2,y+h+14),f'L{L:.0f} B{B:.2f} W{W:.2f} u{U}',fill=(200,200,200))
sheet.save(f'{S}/contact-v2b.png')
fs=sorted(glob.glob(f'{S}/seq/*.png')); prev=None; ds=[]
for f in fs:
  a=np.array(Image.open(f).convert('RGB')).astype(float)
  if prev is not None: ds.append(np.abs(a-prev).mean())
  prev=a
print('frame-to-frame MAD f58..91:',' '.join(f'{x:.1f}' for x in ds)); print('min',min(ds))
