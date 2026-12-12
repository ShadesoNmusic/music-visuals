# v4m: built on the frozen v4k (9ee328a). Ports v4l's 0-2 s tone + hub + late sat/cyan (NOT v4l's rounded-cell daisy), then v4m edits.
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4m-tools/v4m-params.py').read(),P); g=lambda k:P[k]
K=subprocess.check_output(['git','-C',A,'show','9ee328a:visual.v4k.js']).decode().split('\n')
L=subprocess.check_output(['git','-C',A,'show','54dd534:visual.v4l.js']).decode().split('\n')
# v4k line numbers (1-based) -> v4l lines
port={488:[488],491:[491],495:[495,496,497],497:[499],631:None,716:[719],723:[726],724:[727,728,729]}
out=[]
for i,l in enumerate(K,1):
    if i in port:
        if i==631: out.append(l); out.append(L[634-1]); continue   # v4l hub-darkening line after v4k 631
        out += [L[j-1] for j in port[i]]
    else: out.append(l)
s='\n'.join(out)
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("float gCY = 0., gPH = 0., gCVa = 0.;","float gCY = 0., gPH = 0., gCVa = 0., gBF = 0.;")
rep("      bool isBuild = sSweep.x > 0. && sStrobe.x <= 0. && sRestart.x <= 0.;\n","      bool isBuild = sSweep.x > 0. && sStrobe.x <= 0. && sRestart.x <= 0.;\n      gBF = (isBuild && gEA <= 0.) ? 1. : 0.;   /* v4m: build-section petal star gate */\n")
rep("  float vA = (a + rot)/TAU*26.00*gFN;","  float vA = (a + rot)/TAU*mix(26.00, %.3f, gBF)*gFN;   /* v4m: fewer, longer build petals */"%g('NPB'))
rep("*2.360*(1. - 0.090*gIK/.05)*gFN - zoom;","*mix(2.360, %.3f, gBF)*(1. - 0.090*gIK/.05)*gFN - zoom;"%g('KUB'))
rep("float jk = gIK/.05*(1. - 1.000);","float jk = mix(gIK/.05*(1. - 1.000), %.3f, gBF);"%g('JKB'))
rep("gFN = mix(1., 0.780, gLate)","gFN = mix(1., %.3f, gLate)"%g('FNL'))
rep("  float pp = vA + 0.860*uL, mm = vA - 0.860*uL;\n","  float pp = vA + 0.860*uL, mm = vA - 0.860*uL;\n  { float cv = %.3f*gLD*gLate; float pp0 = pp; pp += cv*sin(mm*6.2832); mm += cv*sin(pp0*6.2832); }   /* v4m: curved (scale-like) late cells */\n"%g('CRV'))
#@@EDIT@@
s=s.replace("v4k","v4m").replace("v4l","v4m")
open(A+'visual.v4m.js','w').write(s); print('ok v4m')
