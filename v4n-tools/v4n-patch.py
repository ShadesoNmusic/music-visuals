# v4n: built on the frozen v4m (ab61bfa).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4n-tools/v4n-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','ab61bfa:visual.v4m.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
# ---- v4n MERGE (BossKin 20:33): 0-2 s = v4k as is (+ finer weave, dark hub core, 1-2 s dark); 2-4 s = v4m petals darker; 7-10 s = v4m cells, luma/motion
K=subprocess.check_output(['git','-C',A,'show','9ee328a:visual.v4k.js']).decode().split('\n')
M=s.split('\n')
for kl in (488,491,497):
    key=K[kl-1].split('/*')[0][:45]; idx=[i for i,l in enumerate(M) if l.startswith(key)]
    assert len(idx)==1, key; M[idx[0]]=K[kl-1].replace('v4k','v4m')
i0=[i for i,l in enumerate(M) if l.startswith('    col = mix(col, vec3(.03,.16,.85)*(.35 + .9*dot(col, vec3(.2126,.7152,.0722))), 0.300*lt')]
assert len(i0)==1 and 'vec3(.02,.08,.62)' in M[i0[0]+2]
M[i0[0]:i0[0]+3]=[K[495-1].replace('v4k','v4m')]
s='\n'.join(M)
rep("gBF = (isBuild && gEA <= 0.) ? 1. : 0.;","gBF = (isBuild && sSweep.y >= 0.) ? 1. : 0.;")   # fix v4m gate (gEA is set later, so 0-2 s wrongly took the build geometry)
rep("col *= 1. - 0.900*ltD*(1. - smoothstep(0.220, 0.450, vD));","col *= 1. - %.3f*ltD*(1. - smoothstep(0.220, %.3f, vD));"%(g('DK1'),g('DKV1')))
rep("*mix(2.360, 1.650, gBF)*(1. - 0.090*gIK/.05)*gFN - zoom;","*mix(2.360, %.3f, gBF)*(1. - 0.090*gIK/.05)*gFN*(1. + %.3f*gEA*(1. - gLD)*(1. - smoothstep(.15, .45, r))) - zoom;   /* v4n: finer centre weave 0-2 s */"%(g('KUB'),g('FW')))
rep("  float vA = (a + rot)/TAU*mix(26.00, 22.000, gBF)*gFN;","  float vA = (a + rot)/TAU*mix(26.00, %.3f, gBF)*gFN*(1. + %.3f*gEA*(1. - gLD));   /* v4n: finer centre weave 0-2 s */"%(g('NPB'),g('FWA')))
rep("float jk = mix(gIK/.05*(1. - 1.000), 0.600, gBF);","float jk = mix(gIK/.05*(1. - 1.000), %.3f, gBF);"%g('JKB'))
rep("        vec4 bc = buildCore(r);\n        col = mix(col, bc.rgb, bc.a);\n","        col *= mix(1., %.3f*(1. - %.3f*(1. - smoothstep(.12, %.3f, max(col.r, max(col.g, col.b))))), (1. - tw)*smoothstep(0.0, 0.25, sSweep.y));   /* v4n: 2-4 s darker, dark gaps back */\n        { float ra = %.3f*smoothstep(1.05, 1.32, sSweep.y)*(1. - tw);   /* v4n: ref bright orange ring round the hub ~3.3-3.6 s */\n          col = mix(col, vec3(.05,.15,.80), ra*0.800*exp(-pow((r - .056)/.009, 2.)));\n          col = mix(col, vec3(1.,.95,.85), ra*0.850*exp(-pow((r - .076)/.016, 2.)));\n          col = mix(col, vec3(1.,.55,.08), ra*exp(-pow((r - .100)/.022, 2.))); }\n        vec4 bc = buildCore(r);\n        col = mix(col, bc.rgb, bc.a);\n"%(g('BLM'),g('BDK'),g('BDKV'),g('ORA')))
rep("  float zz = 1.000 + tR*1.600;","  float zz = 1.000 + tR*1.600 + %.3f*max(tR - 0.120, 0.);   /* v4n: more late motion */"%g('MOT'))
rep("m *= 1. + 0.060*gLate;","m *= 1. + %.3f*gLate;"%g('LLIFT'))
#@@EDIT@@
s=s.replace("v4m","v4n")
open(A+'visual.v4n.js','w').write(s); print('ok v4n')
