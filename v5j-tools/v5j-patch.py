# v5j: built on frozen v5i (8b26eaa). Bright-phase rim band r>.9: hot-ring cells continue to the disc edge (lighter rim mix, cyan kept to the edge,
# edge-band gain applied to the bright cores only, cores widen toward the edge to hold the annulus luma); soft cyan smear (wider smoothstep falloff).
import subprocess, os
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5j-tools/v5j-params.py').read(),P)
g=lambda k: type(P[k])(os.environ[k]) if k in os.environ else P[k]
OUTV=os.environ.get('OUTV','v5j')
s=subprocess.check_output(['git','-C',A,'show','8b26eaa:visual.v5i.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("cell = mix(cell, vec3(.80,.82,.66), 0.550*smoothstep(.90, 1., c)); }",
    "cell = mix(cell, vec3(.80,.82,.66), 0.550*smoothstep(.90, 1., c));\n      { float mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D));   /* v5j: mid radius only (ref r .3-.7) */\n        cell = mix(cell, mix(vec3(.05,.02,.04), vec3(.32,.04,.05), smoothstep(-.6, .6, gdir)), %.3f*mr*abs(par - wb)*smoothstep(.56, .86, c));   /* v5j: near-black / dark-red core inside the blue, only on the cold-parity cells (keeps the lag-3 inversion) */\n        cell = mix(cell, vec3(1.,.90,.52), %.3f*mr*smoothstep(.15, .75, -gdir)*smoothstep(.16, .36, c)*(1. - smoothstep(.52, .72, c))); } }   /* v5j: yellow-white on the outward side of each cell (holds disc luma) */"%(g('DK'),g('YS')))
F=lambda L:",".join("%.3f"%x for x in L)
if g('SOFT'):
    rep("hc = mix(vec3(.98,.52,.10), mix(vec3(.12,.48,.92), vec3(.98,.55,.12), smoothstep(.92, .98, rr)), 1.000*smoothstep(.10, .18, coF)*(1. - smoothstep(.40, .52, coF)));",
        "hc = mix(vec3(.98,.52,.10), mix(mix(vec3(.12,.48,.92), vec3(.40,.80,1.), smoothstep(.10, .45, coF)), vec3(.98,.55,.12), smoothstep(.985, 1.02, rr)), .900*smoothstep(.04, .22, coF)*(1. - smoothstep(.30, .62, coF)));   /* v5j: soft cyan smear (deep blue -> light cyan falloff, wide smoothstep), kept to the disc edge */")
else:
    rep("smoothstep(.92, .98, rr)), 1.000*","smoothstep(.985, 1.02, rr)), 1.000*")
rim=g('RIM'); ce=g('CE')*rim
rep("hc = mix(hc, vec3(1.,1.,.90), smoothstep(.46, .66, coF));","hc = mix(hc, vec3(1.,1.,.90), smoothstep(.46 - %.3f*smoothstep(.86, .98, rr), .66 - %.3f*smoothstep(.86, .98, rr), coF));   /* v5j: cores widen toward the edge (hold the annulus luma with cores) */"%(.10*ce,.14*ce))
rep("gm = mix(gm, vec3(.97,.58,.16), 0.300*smoothstep(.90, .96, r/D));","gm = mix(gm, vec3(.97,.58,.16), %.3f*smoothstep(.90, .96, r/D));   /* v5j: lighter rim mix, cells reach the edge */"%(g('RM') if rim else .300))
if g('GATE') and rim:
    rep("gm *= mix(1., APF[pi6], smoothstep(.248, .262, r));","gm *= mix(1., APF[pi6], smoothstep(.248, .262, r)*(wb > .5 ? smoothstep(.30, .70, dot(gm, vec3(.299,.587,.114))) : 1.));   /* v5j: bright phases: edge gain on the cores only, lines/cyan not washed */")
rep("const float APF[6] = float[6](1.300,1.200,0.900,0.430,0.760,0.950)","const float APF[6] = float[6](%s)"%F(g('APF')))
s=s.replace("v5i",OUTV)
open(A+'visual.%s.js'%OUTV,'w').write(s); print('ok',OUTV)
