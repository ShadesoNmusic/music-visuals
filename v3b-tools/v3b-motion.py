# Measure motion on ref punch3 frames vs v2d ref-aligned frames (same metric, same seconds)
import numpy as np; from PIL import Image
S='/workspace/mv-v3b-stills'
def load(kind,n):
  f=f'{S}/ref/p3_{n:04d}.png' if kind=='ref' else f'{S}/sbs/v{n:04d}.png'
  return np.array(Image.open(f).convert('RGB').resize((360,640))).astype(float)
def series(kind,n0,n1):
  C=[];M=[];L=[];WR=[];prev=None
  for n in range(n0,n1+1):
    a=load(kind,n); C.append(a[5:40,5:40].reshape(-1,3).mean(0)); L.append((a@[.2126,.7152,.0722]).mean())
    row=a[320]; wh=np.where(row.min(1)>200)[0]; WR.append(np.abs(wh-180).max()/360 if len(wh) else 0)
    M.append(np.abs(a-prev).mean() if prev is not None else np.nan); prev=a
  return np.array(C),np.array(M),np.array(L),np.array(WR)
def period(C):
  x=C-C.mean(0); best=None
  ac=[(x[:-l]*x[l:]).sum()/ (x*x).sum() for l in range(1,min(40,len(x)-2))]
  # first local max after first dip
  for i in range(1,len(ac)-1):
    if ac[i]>ac[i-1] and ac[i]>=ac[i+1] and ac[i]>0.2: return i+1, ac[i]
  return None, None
rows=[]
for name,(n0,n1) in {'build f360-430':(360,430),'high f431-517':(431,517),'black f518-535':(518,535),'soft f536-540':(536,540)}.items():
  out=[name]
  for kind in ['ref','v3b']:
    C,M,L,WR=series(kind,n0,n1); p,_=period(C)
    out.append(f"{kind}: MAD {np.nanmean(M):.0f} (min {np.nanmin(M):.0f}) | luma {L.mean():.0f} | whiteR {WR.mean():.2f} [{WR.min():.2f}-{WR.max():.2f}] | corner cycle {p if p else '-'} fr ({(30/p if p else 0):.1f}/s)")
  rows.append(out)
for r in rows: print(r[0]); print('  ',r[1]); print('  ',r[2])
