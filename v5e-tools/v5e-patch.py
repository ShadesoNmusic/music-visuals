# v5e: built on frozen v5d (ba69432). Outer band carried by a hot-orange mix (no clipped cream), X Scour colours: dark hot cores yellow-orange
# (236,152,63)->(244,183,80), cream-ice ridges (177,201,196) bright / (195,184,163) dark; thinner hot-ring glow lines, less cream in the cores.
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5e-tools/v5e-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','ba69432:visual.v5d.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
rep("gm = min(gm*SPG[pi6]*(wb > .5 ? mix(1., 1.450, smoothstep(.87, .93, r/D)) : 1.), vec3(1.));",
    "gm = min(gm*SPG[pi6], vec3(1.)); if (wb > .5) gm = mix(gm, vec3(.97,.58,.16), %.3f*smoothstep(.87, .94, r/D));   /* v5e: outer band = hot orange (ref r .91-1), no clipping to cream */"%g('OBK'))
rep("hc = mix(vec3(.98,.50,.12), hc, smoothstep(0., 0.040, sdm));","hc = mix(vec3(.95,.40,.08), hc, smoothstep(0., %.3f, sdm));   /* v5e: thinner orange glow lines */"%g('LGW'))
rep("hc = mix(hc, vec3(1.,.94,.72), smoothstep(.52, .82, coF));","hc = mix(hc, vec3(1.,.90,.58), smoothstep(.58, .88, coF));   /* v5e: less cream */")
rep("cell = mix(cell, vec3(1.,.96,.82), smoothstep(.70, 1., h));","cell = mix(cell, vec3(.945,.67,.28), smoothstep(.62, .85, h)); cell = mix(cell, vec3(.957,.718,.314), smoothstep(.85, 1., h));   /* v5e: X Scour hot cores (236,152,63)->(244,183,80), yellow, not white/ice */")
rep("const vec3 SRB[3] = vec3[3](vec3(1.000,0.620,0.180),vec3(1.000,0.700,0.280),vec3(0.980,0.640,0.300));","const vec3 SRB[3] = vec3[3](vec3(.694,.788,.769),vec3(.694,.788,.769),vec3(.694,.788,.769));   /* v5e: cream-ice ridges (177,201,196) */")
s=re.sub(r"const vec3 SRG\[6\] = vec3\[6\]\([^;]*\);","const vec3 SRG[6] = vec3[6](vec3(0.847,0.851,0.757),vec3(0.745,0.827,0.847),vec3(0.675,0.808,0.902),vec3(.765,.722,.639),vec3(.765,.722,.639),vec3(.765,.722,.639));",s,count=1)
s=re.sub(r"const float SPG\[6\] = float\[6\]\([^)]*\);","const float SPG[6] = float[6](%s);"%F(g('SPG')),s,count=1)
rep("gm = min(gm*SPG[pi6], vec3(1.)); if (wb > .5)","{ const float DKF[3] = float[3](%s); if (wb < .5) gm *= mix(1., DKF[max(pi6 - 3, 0)], smoothstep(%.3f, 1., r/D)); }   /* v5e: dark-phase edge falloff matched to the ref annuli (r .88-1.25R) */\n    gm = min(gm*SPG[pi6], vec3(1.)); if (wb > .5)"%(F(g('DKF')),g('DKS')))
rep("gm = min(gm*SPG[pi6], vec3(1.)); if (wb > .5)","{ const float APF[6] = float[6](%s); gm *= mix(1., APF[pi6], smoothstep(.248, .262, r)); }   /* v5e: per-phase edge-band gain beyond r .9R (fixed frame radius), matched to the ref annuli r .88-1.25R */\n    gm = min(gm*SPG[pi6], vec3(1.)); if (wb > .5)"%F(g('APF')))
s=s.replace("v5d","v5e")
open(A+'visual.v5e.js','w').write(s); print('ok v5e')
