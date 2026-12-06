from PIL import Image; import numpy as np
L=lambda p:(np.array(Image.open(p).convert('RGB').resize((360,640))).astype(float)@[.2126,.7152,.0722]).mean()
o=['frame ref v4c v2r']
for n in range(410,433):
  o.append(f"{n} {L('/workspace/mv-v4c-stills/ref/p3_%04d.png'%n):.0f} {L('/workspace/mv-v4c-stills/sbs/v%04d.png'%n):.0f} {L('/workspace/mv-v2r-stills/sbs/v%04d.png'%n):.0f}")
open('/workspace/mv-v4c-stills/luma-f410-f432-ref-vs-v4c.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
