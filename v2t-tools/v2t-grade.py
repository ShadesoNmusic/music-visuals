# Petal grading: hue shares, saturation, aspect of petal blobs. usage: grade.py label pathfmt(with %d for frame) [frames]
import sys, numpy as np
from PIL import Image
from collections import deque
def hsv(a):
    a=a/255.; mx=a.max(2); mn=a.min(2); d=mx-mn+1e-9
    r,g,b=a[...,0],a[...,1],a[...,2]
    h=np.where(mx==r, ((g-b)/d)%6, np.where(mx==g, (b-r)/d+2, (r-g)/d+4))*60
    s=np.where(mx>0,(mx-mn)/(mx+1e-9),0); return h,s,mx
def load(p):
    return np.asarray(Image.open(p).convert('RGB').resize((540,960),Image.BILINEAR)).astype(float)
def mask(a):
    h,s,v=hsv(a); H,W=v.shape; yy,xx=np.mgrid[:H,:W]; rr=np.hypot(xx-W/2,yy-H/2)
    field=(h>=200)&(h<=260)&(s>.55)            # royal-blue field / gaps
    m=(v>.35)&~field&(rr>110)
    return m,h,s,v
def blobs(m):
    H,W=m.shape; lab=np.zeros((H,W),int); n=0; out=[]
    for y0 in range(0,H):
        for x0 in np.where(m[y0]&(lab[y0]==0))[0]:
            if lab[y0,x0]: continue
            n+=1; q=deque([(y0,x0)]); lab[y0,x0]=n; pts=[]
            while q:
                y,x=q.popleft(); pts.append((y,x))
                for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                    yy,xx=y+dy,x+dx
                    if 0<=yy<H and 0<=xx<W and m[yy,xx] and not lab[yy,xx]: lab[yy,xx]=n; q.append((yy,xx))
            out.append(np.array(pts))
    return out
def aspect(m):
    # erode once to split touching petals, then PCA per blob
    e=m.copy(); e[1:]&=m[:-1]; e[:-1]&=m[1:]; e[:,1:]&=m[:,:-1]; e[:,:-1]&=m[:,1:]
    rs=[]
    for p in blobs(e):
        if 60<=len(p)<=4000:
            c=np.cov((p-p.mean(0)).T); ev=np.sort(np.linalg.eigvalsh(c))
            if ev[0]>0: rs.append(np.sqrt(ev[1]/ev[0]))
    return (np.median(rs) if rs else float('nan')), len(rs)
def grade(p):
    a=load(p); m,h,s,v=mask(a); N=m.sum()
    wh=m&(s<.2)&(v>.85); hm=m&~wh
    o=lambda x:100*x.sum()/N
    orange=o(hm&(h>=20)&(h<60)); red=o(hm&((h<20)|(h>=340))); blue=o(hm&(h>=200)&(h<=260)); white=o(wh)
    ar,nb=aspect(m)
    return dict(orange=orange,red=red,blue=blue,white=white,sat=float(s[m].mean()),area=100*N/m.size,aspect=ar,nblob=nb)
if __name__=='__main__':
    lab,fmt=sys.argv[1],sys.argv[2]; fr=[int(x) for x in sys.argv[3:]] or [370,390]
    for n in fr:
        g=grade(fmt%n)
        print(f"{lab:6s} f{n}: orange/yellow {g['orange']:5.1f} | red {g['red']:5.1f} | blue {g['blue']:5.1f} | white {g['white']:5.1f} | sat {g['sat']:.2f} | petal-area {g['area']:4.1f}% | aspect {g['aspect']:.2f} (n={g['nblob']})")
