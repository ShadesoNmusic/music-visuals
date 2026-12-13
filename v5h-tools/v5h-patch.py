# v5h: built on frozen v5g (2ce9466). Hot-ring line colour and width interpolated between v5f (.95,.40,.08 / .025) and v5g (.96,.46,.09 / .080) by LK (picked by eye from the 4-variant strip);
# APF n549/n550 1.20/0.90 (phase .24). Outer crossings informational only (BossKin), no line-pattern change.
import subprocess, os
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5h-tools/v5h-params.py').read(),P); g=lambda k:P[k]
k=float(os.environ.get('LK',g('LK')))
s=subprocess.check_output(['git','-C',A,'show','2ce9466:visual.v5g.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L); m=lambda a,b:a+(b-a)*k
rep("hc = mix(vec3(.96,.46,.09), hc, smoothstep(0., 0.080, sdm));","hc = mix(vec3(%.3f,%.3f,%.3f), hc, smoothstep(0., %.3f, sdm));   /* v5h: line colour/width at %.2f of the v5f->v5g span */"%(m(.95,.96),m(.40,.46),m(.08,.09),m(.025,.080),k))
rep("const float APF[6] = float[6](1.240,1.220,0.920,0.430,0.760,0.950)","const float APF[6] = float[6](%s)"%F(g('APF')))
s=s.replace("v5g","v5h")
open(A+'visual.v5h.js','w').write(s); print('ok v5h LK=%.2f'%k)
