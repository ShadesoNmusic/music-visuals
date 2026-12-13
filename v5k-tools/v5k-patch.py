# v5k: built on frozen v5i (8b26eaa); ports v5j's lighter rim mix (.08), core-only edge gain and soft cyan (no core widening).
# Mid radius: irregular dark cores (per-cell hash: which cells, size, darkness) + small dark specks + a visible yellow-white outward side;
# dark phases get bright cores on hashed cells (keeps the in-cell polarity inversion / lag-3). Orange-red with yellow on the last ~.05R.
import subprocess, os
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5k-tools/v5k-params.py').read(),P)
g=lambda k: type(P[k])(os.environ[k]) if k in os.environ else P[k]
OUTV=os.environ.get('OUTV','v5k')
s=subprocess.check_output(['git','-C',A,'show','8b26eaa:visual.v5i.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
# per-cell id: hashed sum over the set of rosette circles containing the point
rep("float par = 0.; float cpro = 0.; float cid = 0.;","float par = 0.; float cpro = 0.; float cid = 0.; float cH = 0.;")
rep("cnt += step(dc, aR); dF","cnt += step(dc, aR); cH += step(dc, aR)*fract(sin(float(k)*78.233 + 1.7)*43758.5453); dF")
HS="float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(%.3f, h1), sz = mix(.48, .76, h2);"%(1.-g('DF'))
rep("cell = mix(cell, vec3(.80,.82,.66), 0.550*smoothstep(.90, 1., c)); }",
    "cell = mix(cell, vec3(.80,.82,.66), 0.550*smoothstep(.90, 1., c));\n      { "+HS+"   /* v5k: per-cell hash, mid radius only */\n"
    "        cell = mix(cell, vec3(1.,.90,.52), %.3f*mr*smoothstep(.10, .70, -gdir)*smoothstep(.12, .30, c)*(1. - smoothstep(.50, .70, c)));   /* v5k: yellow-white outward side */\n"%g('YS')+
    "        cell = mix(cell, mix(vec3(.04,.02,.03), vec3(.36,.05,.06), h3), %.3f*mr*on*mix(.6, 1., h3)*smoothstep(sz, sz + .20, c));   /* v5k: irregular near-black / dark-red cores */\n"%g('DK')+
    "        float spk = smoothstep(.86, .97, sin(sdF*41. + h2*6.28)*sin(sdC*37. + h3*6.28))*smoothstep(.28, .40, c)*(1. - smoothstep(.62, .74, c)); cell = mix(cell, vec3(.05,.02,.05), %.3f*mr*step(.35, h2)*spk); } }   /* v5k: small dark specks inside the blue */"%g('SP'))
# dark phases: bright cores on hashed cells (polarity inversion)
a="cell = mix(cell, vec3(.15,.68,1.), ice); }"
rep(a,"cell = mix(cell, vec3(.15,.68,1.), ice);\n      { "+HS+" cell = mix(cell, vec3(1.,.72,.28), %.3f*mr*on*smoothstep(sz, sz + .20, coF)); } }   /* v5k: dark phases: bright cores on the hashed cells (in-cell polarity inversion) */"%g('BK'))
# v5j ports
rep("hc = mix(vec3(.98,.52,.10), mix(vec3(.12,.48,.92), vec3(.98,.55,.12), smoothstep(.92, .98, rr)), 1.000*smoothstep(.10, .18, coF)*(1. - smoothstep(.40, .52, coF)));",
    "hc = mix(vec3(.98,.52,.10), mix(mix(vec3(.12,.48,.92), vec3(.40,.80,1.), smoothstep(.10, .45, coF)), vec3(.98,.55,.12), smoothstep(.985, 1.02, rr)), .900*smoothstep(.04, .22, coF)*(1. - smoothstep(.30, .62, coF)));   /* v5k (from v5j): soft cyan smear */")
rep("gm = mix(gm, vec3(.97,.58,.16), 0.300*smoothstep(.90, .96, r/D));",
    "gm = mix(gm, vec3(.97,.58,.16), %.3f*smoothstep(.90, .96, r/D)); if (wb > .5) gm = mix(gm, mix(vec3(.90,.30,.06), vec3(1.,.80,.30), smoothstep(.30, .80, coF)), %.3f*smoothstep(.94, .985, r/D));   /* v5k: lighter rim mix; last ~.05R orange-red with yellow cores (ref) */"%(g('RM'),g('ER')))
rep("gm *= mix(1., APF[pi6], smoothstep(.248, .262, r));","gm *= mix(1., APF[pi6], smoothstep(.248, .262, r)*(wb > .5 ? smoothstep(.30, .70, dot(gm, vec3(.299,.587,.114))) : 1.));   /* v5k (from v5j): bright-phase edge gain on the cores only */")
rep("const float APF[6] = float[6](1.300,1.200,0.900,0.430,0.760,0.950)","const float APF[6] = float[6](%s)"%F(g('APF')))
sg=g('SPGS'); rep("const float SPG[6] = float[6](1.010,0.857,0.748,1.085,1.280,1.355);","const float SPG[6] = float[6](%s);"%F([a*b for a,b in zip([1.010,0.857,0.748,1.085,1.280,1.355],sg)]))
s=s.replace("v5i",OUTV)
open(A+'visual.%s.js'%OUTV,'w').write(s); print('ok',OUTV)
