# v5g: built on frozen v5f (921b3d4). Hot ring aimed at the ref's outer cells: distinct white-yellow cores, orange rims, some cyan, soft glow edges
# (lines take the rim colour with a wide smoothstep, so they don't read as dark runs); n549/n550 edge-band gains toward the ref's per-phase shape (phase .24).
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5g-tools/v5g-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','921b3d4:visual.v5f.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
rep("hc = mix(vec3(.90,.30,.06), mix(vec3(.30,.78,1.), vec3(.98,.55,.12), smoothstep(.88, .95, rr)), .85*smoothstep(.10, .18, coF)*(1. - smoothstep(.24, .34, coF))); hc = mix(hc, vec3(1.,.76,.22), smoothstep(.26, .44, coF)); hc = mix(hc, vec3(1.,.90,.58), smoothstep(.58, .88, coF));",
    "hc = mix(vec3(.98,.52,.10), mix(vec3(.35,.80,1.), vec3(.98,.55,.12), smoothstep(.88, .95, rr)), .70*smoothstep(.16, .24, coF)*(1. - smoothstep(.30, .40, coF))); hc = mix(hc, vec3(1.,.80,.30), smoothstep(.34, .50, coF)); hc = mix(hc, vec3(1.,.96,.80), smoothstep(.50, .78, coF));   /* v5g: ref outer cells: orange rim, cyan accent, yellow, distinct white-yellow core */")
rep("hc = mix(vec3(.95,.40,.08), hc, smoothstep(0., 0.025, sdm));","hc = mix(vec3(.96,.46,.09), hc, smoothstep(0., %.3f, sdm));   /* v5g: soft glow edges: lines take the rim colour */"%g('HLW'))
rep("const float APF[6] = float[6](1.240,1.140,0.840,0.430,0.760,0.950)","const float APF[6] = float[6](%s)"%F(g('APF')))
s=s.replace("v5f","v5g")
open(A+'visual.v5g.js','w').write(s); print('ok v5g')
