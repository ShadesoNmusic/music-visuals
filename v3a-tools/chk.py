import sys; from PIL import Image, ImageDraw; import numpy as np
P=sys.argv[1]; R='/workspace/mv-v2g-stills/ref/p3_%04d.png'; out=sys.argv[2]
tiles=[]
for n in (370,390):
  for f in (R%n, P%n):
    im=Image.open(f).convert('RGB').resize((540,960)); tiles.append(im.crop((135,345,405,615)).resize((400,400)))
a=Image.open('/workspace/slowmo/refs-raw/punch3_100.png').convert('RGB').resize((540,960)); b=Image.open(P.replace('%d','idle')).convert('RGB')
tiles += [a.crop((135,345,405,615)).resize((400,400)), b.crop((135,345,405,615)).resize((400,400))]
s=Image.new('RGB',(800,1200))
for i,t in enumerate(tiles): s.paste(t,((i%2)*400,(i//2)*400))
s.save(out)
for n in (370,390):
  x=np.array(Image.open(P%n).convert('RGB').resize((360,640))).astype(int)
  print(n,'luma',(x@[.2126,.7152,.0722]).mean().round(1),'blue',((x[...,2]>150)&(x[...,0]<90)).mean().round(2))
