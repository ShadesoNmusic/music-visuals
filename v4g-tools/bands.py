# warm/blue share per radius band (grader hue defs). usage: bands.py label pathfmt [frames]
import sys, numpy as np
from grade import load, hsv
B=[(40,110),(110,180),(180,260),(260,360),(360,560)]
def bands(p):
    a=load(p); h,s,v=hsv(a); H,W=v.shape; yy,xx=np.mgrid[:H,:W]; rr=np.hypot(xx-W/2,yy-H/2)
    wh=(s<.2)&(v>.85)
    warm=(v>.35)&~wh&((h<60)|(h>=340))&(s>=.2)
    blue=(h>=200)&(h<=260)&(s>.55)&(v>.12)
    out=[]
    for r0,r1 in B:
        m=(rr>=r0)&(rr<r1); out.append((100*(warm&m).sum()/m.sum(),100*(blue&m).sum()/m.sum()))
    return out
if __name__=='__main__':
    lab,fmt=sys.argv[1],sys.argv[2]
    for n in [int(x) for x in sys.argv[3:]] or [370,390]:
        print(f"{lab:4s} f{n}: "+" | ".join(f"r{r0}-{r1} W{w:4.1f} B{b:4.1f}" for (r0,r1),(w,b) in zip(B,bands(fmt%n))))
