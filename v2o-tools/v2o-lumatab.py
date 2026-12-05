from PIL import Image; import numpy as np
L=lambda p:(np.array(Image.open(p).convert('RGB').resize((360,640))).astype(float)@[.2126,.7152,.0722]).mean()
o=['frame ref v2o v2n']
for n in range(410,433):
  o.append(f"{n} {L('/workspace/mv-v2o-stills/ref/p3_%04d.png'%n):.0f} {L('/workspace/mv-v2o-stills/sbs/v%04d.png'%n):.0f} {L('/workspace/mv-v2n-stills/sbs/v%04d.png'%n):.0f}")
open('/workspace/mv-v2o-stills/luma-f410-f432-ref-vs-v2o.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
