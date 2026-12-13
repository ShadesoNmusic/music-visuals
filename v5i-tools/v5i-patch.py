# v5i: built on frozen v5h (5ffda43). Line colour/width untouched (waiting on BossKin). Phase: APF n549/n550 toward .24.
# Cyan/blue visible between hot-ring cores as in the ref: stronger, wider cyan-blue band on the inner side of the cell, which fades to orange only at the very rim.
import subprocess, os, sys
OUTV=os.environ.get('OUTV','v5i')
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5i-tools/v5i-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','5ffda43:visual.v5h.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L); c=g('CC')
rep("mix(vec3(.35,.80,1.), vec3(.98,.55,.12), smoothstep(.88, .95, rr)), .70*smoothstep(.16, .24, coF)*(1. - smoothstep(.30, .40, coF)));",
    "mix(vec3(%.3f,%.3f,%.3f), vec3(.98,.55,.12), smoothstep(.92, .98, rr)), %.3f*smoothstep(.12, .20, coF)*(1. - smoothstep(.36, .48, coF)));   /* v5i: visible cyan-blue between the hot-ring cores (ref) */"%(c[0],c[1],c[2],g('CW')))
k=float(os.environ.get('LK',g('LK'))); lw=float(os.environ.get('LW',g('LW'))); fd=int(os.environ.get('FD',g('FD'))); m=lambda a,b:a+(b-a)*k
rep("hc = mix(vec3(0.952,0.412,0.082), hc, smoothstep(0., 0.036, sdm));","hc = mix(vec3(%.3f,%.3f,%.3f), hc, smoothstep(0., %.3f, sdm));   /* v5i: hot-ring line at %.2f of v5h->(.90,.30,.06), wide soft edge */"%(m(.952,.90),m(.412,.30),m(.082,.06),lw,k))
if fd:
    rep("hc = mix(hc, vec3(1.,.80,.30), smoothstep(.34, .50, coF)); hc = mix(hc, vec3(1.,.96,.80), smoothstep(.50, .78, coF));",
        "hc = mix(hc, vec3(1.,.80,.30), smoothstep(.44, .56, coF)); hc = mix(hc, vec3(1.,1.,.90), smoothstep(.46, .66, coF));   /* v5i: darker fills (yellow later), wider brighter cores to hold bright-phase luma */")
    s=s.replace("*smoothstep(.12, .20, coF)*(1. - smoothstep(.36, .48, coF)));   /* v5i: visible cyan-blue","*smoothstep(.10, .18, coF)*(1. - smoothstep(.40, .52, coF)));   /* v5i FD: wider")
    s=s.replace("mix(vec3(0.250,0.660,1.000), vec3(.98,.55,.12)","mix(vec3(.12,.48,.92), vec3(.98,.55,.12)")
rep("const float APF[6] = float[6](1.240,1.200,0.900,0.430,0.760,0.950)","const float APF[6] = float[6](%s)"%F(g('APF')))
s=s.replace("v5h",OUTV)
open(A+'visual.%s.js'%OUTV,'w').write(s); print('ok v5i')
