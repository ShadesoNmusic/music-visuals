# Structure check: petal area, rows crossed along radii (core edge -> frame edge), blue-gap share and widest blue run
import sys, numpy as np
from grade import load, mask, hsv
def runs(b):
    out=[]; n=0; start=None
    for i,x in enumerate(b):
        if x and start is None: start=i
        if not x and start is not None: out.append((start,i)); start=None
    if start is not None: out.append((start,len(b)))
    return out
def struct(p, R0=110):
    a=load(p); m,h,s,v=mask(a); H,W=v.shape; cx,cy=W/2,H/2
    blue=(h>=200)&(h<=260)&(s>.55)&(v>.25)
    rows=[]; plen=[]; bmax=[]
    for ang in np.linspace(0,2*np.pi,24,endpoint=False):
        dx,dy=np.cos(ang),np.sin(ang)
        tmax=min((W/2-1)/abs(dx) if abs(dx)>1e-6 else 1e9,(H/2-1)/abs(dy) if abs(dy)>1e-6 else 1e9)
        t=np.arange(R0,tmax); xs=(cx+dx*t).astype(int); ys=(cy+dy*t).astype(int)
        pm=m[ys,xs]; bm=blue[ys,xs]
        pr=[r for r in runs(pm) if r[1]-r[0]>=3]; rows.append(len(pr)); plen+= [r[1]-r[0] for r in pr]
        br=[r[1]-r[0] for r in runs(bm)]; bmax.append(max(br) if br else 0)
    rr=np.hypot(*np.mgrid[:H,:W][::-1]-np.array([cx,cy])[:,None,None]); out=rr>R0
    L=float(np.median(plen)) if plen else 1
    return dict(area=100*m[out].mean(), rows=np.mean(rows), blue=100*blue[out].mean(), bmax=float(np.median(bmax)), bmaxmax=max(bmax), plen=L)
if __name__=='__main__':
    lab,fmt=sys.argv[1],sys.argv[2]
    for n in [int(x) for x in sys.argv[3:]] or [370,390]:
        d=struct(fmt%n)
        print(f"{lab:6s} f{n}: petal-area {d['area']:4.1f}% | rows/radius {d['rows']:.1f} | blue-gap {d['blue']:4.1f}% | widest blue run median {d['bmax']:.0f}px (max {d['bmaxmax']}) = {d['bmax']/d['plen']:.2f} petal-len | petal run len {d['plen']:.0f}px")
