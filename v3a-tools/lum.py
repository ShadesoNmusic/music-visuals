from PIL import Image; import numpy as np
f=lambda p:(np.array(Image.open(p).convert('RGB').resize((360,640))).astype(float)@[.2126,.7152,.0722]).mean()
b=lambda p:(lambda x:((x[...,2]>150)&(x[...,0]<90)).mean())(np.array(Image.open(p).convert('RGB').resize((360,640))).astype(int))
out=[]
for n in [370,380,390,400,406,410,412,414,416,418,419,420,421,422,423,424,425,426,427,428,429,430,431,432]:
  out.append(f"{n}:{f('/workspace/mv-v2g-stills/ref/p3_%04d.png'%n):.0f}/{f('/workspace/mv-v3a-work/o%d.png'%n):.0f}"+(f" b{b('/workspace/mv-v3a-work/o%d.png'%n):.2f}" if n<=400 else ''))
print(' '.join(out))
