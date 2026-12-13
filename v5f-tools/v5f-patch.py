# v5f: built on frozen v5e (bf2cb3e). Disc growth after 9.1 s matched to the ref's measured edge radius (ref 258/279/306/336 px at 9.2/9.4/9.6/9.8 s vs 255/270/288/303);
# lighter outer-band orange mix (crisp hot-ring cells show through); brighter cream-ice ridges (less grey).
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5f-tools/v5f-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','bf2cb3e:visual.v5e.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
rep("*mix(1., 1.000, smoothstep(0., .3, tR));","*(1. + %.3f*pow(clamp((tR - 1.9)/.7, 0., 1.), 1.3));   /* v5f: disc growth after 9.1 s matched to the ref's measured edge radius */"%g('DGR'))
rep("gm = mix(gm, vec3(.97,.58,.16), 0.550*smoothstep(.87, .94, r/D));","gm = mix(gm, vec3(.97,.58,.16), %.3f*smoothstep(.90, .96, r/D));   /* v5f: lighter rim mix, crisp hot-ring cells show */"%g('OBK'))
rep("vec3(.694,.788,.769),vec3(.694,.788,.769),vec3(.694,.788,.769)",",".join(["vec3(%.3f,%.3f,%.3f)"%g('RDG')]*3))
rep("const float APF[6] = float[6](1.170,1.120,0.930,0.550,0.780,0.950)","const float APF[6] = float[6](%s)"%F(g('APF')))
s=re.sub(r"const float SPG\[6\] = float\[6\]\([^)]*\);","const float SPG[6] = float[6](%s);"%F(g("SPG")),s,count=1)
s=s.replace("v5e","v5f")
open(A+'visual.v5f.js','w').write(s); print('ok v5f')
