import numpy as np; from PIL import Image; from collections import deque
def blobs(m):
  lab=np.zeros(m.shape,int); n=0; sizes=[]
  for y,x in zip(*np.nonzero(m)):
    if lab[y,x]: continue
    n+=1; q=deque([(y,x)]); lab[y,x]=n; c=0
    while q:
      a,b=q.popleft(); c+=1
      for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        u,v=a+dy,b+dx
        if 0<=u<m.shape[0] and 0<=v<m.shape[1] and m[u,v] and not lab[u,v]: lab[u,v]=n; q.append((u,v))
    sizes.append(c)
  return np.array(sizes)
def meas(p, label):
  a=np.array(Image.open(p).convert('RGB').resize((540,960))).astype(float); H,W=a.shape[:2]; cy,cx=H/2,W/2
  yy,xx=np.mgrid[0:H,0:W]; r=np.hypot(yy-cy,xx-cx)
  L=a@[.2126,.7152,.0722]; star=L<20
  # disc radius: farthest radius where mean luma of ring > 40 (rest is starfield)
  prof=[L[(r>=k)&(r<k+2)].mean() for k in range(0,300,2)]
  D=next((2*k for k,v in enumerate(prof) if 2*k>60 and v<25), 300)
  # centre: radius where ring luma std (stripe contrast) first exceeds 45
  sd=[L[(r>=k)&(r<k+2)].std() for k in range(0,D,2)]
  C=next((2*k for k,v in enumerate(sd) if 2*k>15 and v>45), None)
  # dots: dark blobs (L<45) fully inside centre radius band
  m=(L<45)&(r<C*0.98)&(r>8); sizes=blobs(m); nd=int(((sizes>=4)&(sizes<400)).sum())
  # gaps: fraction of lattice annulus that is near-black background (L<12)
  ann=(r>C*1.05)&(r<D*0.92); gaps=(L[ann]<12).mean()
  print(f"{label}: disc radius {D}px, centre radius {C}px -> centre = {100*C/D:.0f}% of disc diameter, dark dots {nd}, black-gap fraction in lattice {gaps:.3f}")
meas('/workspace/slowmo/refs-raw/punch3_100.png','REF punch3_100')
meas('/workspace/mv-v3c-stills/01-idle.png','v3c idle')
meas('/workspace/mv-v2j-stills/01-idle.png','v2j idle')
