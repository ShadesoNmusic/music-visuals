# v4p: built on the frozen v4o (336ba75).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4p-tools/v4p-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','336ba75:visual.v4o.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("float gCY = 0., gPH = 0., gCVa = 0., gBF = 0.;","float gCY = 0., gPH = 0., gCVa = 0., gBF = 0., gSDa = 0., gSDn = 0.;")
rep("  float sd = hw - (abs(lu) + abs(lv));\n","  float sd = hw - (abs(lu) + abs(lv));\n  gSDa += sd; gSDn += 1.;\n")
rep("  vec3 m = petalsSN(uv*sc, .92*zz + .4, .35*zz, NPO);","  gSDa = 0.; gSDn = 0.;\n  vec3 m = petalsSN(uv*sc, .92*zz + .4, .35*zz, NPO);")
rep('  { float lm0 = dot(m, vec3(.2126,.7152,.0722)); float ci = gLate*(1. - smoothstep(.88, .93, r/D)); m = mix(m, m/max(lm0, .03)*clamp(0.300 + (lm0 - 0.300)*mix(1.2, 2.600, smoothstep(.2, .75, r/D)), 0., 1.), ci); }   /* v4o: ref lattice contrast (in-disc luma std 61 vs 44) */\n  { float lm = dot(m, vec3(.2126,.7152,.0722)); float iv = 1.000*gLate*step(2.5, ph6s)*(1. - smoothstep(.88, .93, r/D))*mix(.4, 1., smoothstep(.15, .45, r/D));   /* v4o: alternate 0.1 s frames show the inverted (negative-luma) lattice, like the ref */\n    m = mix(m, m/max(lm, .06)*clamp((1. - lm)*0.300/(1. - 0.300), 0., 1.), iv); }', "  { float sdm = gSDa/max(gSDn, 1.); float st = smoothstep(%.3f, %.3f, sdm); float lm = dot(m, vec3(.2126,.7152,.0722));   /* v4p: phase-stable value field from the lattice geometry */\n    float v = mix(st, clamp(lm, 0., 1.), %.3f); float ph = fract(tR*5.);   /* ref (30 fps native): CONTINUOUS fire/ice palette cycle, period 6 native frames (5 Hz) */\n    vec3 gm = cyc(%.3f - ph + %.3f*v); { float Lp = dot(cyc(%.3f - ph + %.3f*0.82), vec3(.2126,.7152,.0722)); gm *= mix(1., clamp(%.3f/max(Lp, .08), .6, 3.0), %.3f); gm *= mix(1., %.3f, smoothstep(.0, .30, sdm)); gm = mix(gm, cyc(%.3f + .5 - ph + %.3f*v)*0.55, %.3f*smoothstep(.08, .32, sdm)); }   /* phase-brightness compression (ref in-disc luma swings 70-140) + dark cell centres */\n    m = mix(m, gm, %.3f*gLate*(1. - smoothstep(.88, .93, r/D))); }   /* v4p: gradient-mapped lattice; replaces v4o's hard alternate-frame stretch+invert */"%(g('ST0'),g('ST1'),g('VLM'),g('PH0'),g('SPR'),g('PH0'),g('SPR'),g('LPT'),g('CMP'),g('CSH'),g('PH0'),g('SPR'),g('ACC'),g('GMA')))
rep("gFN = mix(1., 0.950, gLate)","gFN = mix(1., %.3f, gLate)"%g("FNL"))   # v4p: halve late lattice density (f75 edges 98 vs ref 51)
rep("float gCY = 0., gPH = 0., gCVa = 0., gBF = 0., gSDa = 0., gSDn = 0.;","float gCY = 0., gPH = 0., gCVa = 0., gBF = 0., gSDa = 0., gSDn = 0., gTL = 0.;")
rep("if (gEA > 0.) { float lt = (1. - pow(gEA, 0.450))*(1. - gLD);","if (gEA > 0. || gTL > 0.) { float lt = (gEA > 0. ? 1. - pow(gEA, 0.450) : gTL)*(1. - gLD);   /* v4p: 1-2 s grade carried into the build start and faded (f19/20 entry) */")
rep("if (gEA > 0.) { float ltD = (1. - pow(gEA, 0.450))*(1. - gLD);","if (gEA > 0. || gTL > 0.) { float ltD = (gEA > 0. ? 1. - pow(gEA, 0.450) : gTL)*(1. - gLD);")
rep("gBF = isBuild ? smoothstep(0., 0.150, sSweep.y) : 0.;","gBF = isBuild ? smoothstep(0., 0.150, sSweep.y) : 0.; gTL = (isBuild && sSweep.y >= 0.) ? 1. - smoothstep(0., %.3f, sSweep.y) : 0.;"%g('TLW'))
rep("col = mix(col, col*0.15, ra*(1. - smoothstep(.095, .13, q)));","col = mix(col, col*%.3f, ra*(1. - smoothstep(.095, .13, q)));   /* v4p: lighter surround (f35 core .34 vs ref .11) */"%g('RSD'))
rep("float yz = sSweep.y < 0. ? sSweep.y*0.700 : sSweep.y;","float yz = sSweep.y < 0. ? sSweep.y*%.3f : sSweep.y*%.3f;   /* v4p: slower build drift (2-3 s MAD toward ref 55); slower 0-2 s drift (native lag-1 MAD 58 vs ref 22) */"%(g("YZE"),g("BZ")))
rep("gPH = sSweep.y*1.3 + -0.290;","gPH = sSweep.y*%.3f + (1.010 - %.3f);   /* v4p: slower palette sweep, same phase at f390 */"%(g("GPS"),g("GPS")))
rep("mix(2.600, 1.400, smoothstep(0.300, 1.100, sSweep.y))","mix(%.3f, 1.400, smoothstep(0.300, %.3f, sSweep.y))"%(g('KUF'),g('FT1')))   # v4p: gentler petal transition (2-3 s MAD)
rep("mix(40.000, 24.000, smoothstep(0.300, 1.100, sSweep.y))","mix(%.3f, 24.000, smoothstep(0.300, %.3f, sSweep.y))"%(g('NPF'),g('FT1')))
rep("break; } }   /* v4o: fineness schedule fitted to the ref radial frequency */","break; } gFN = mix(gFN, %.3f, %.3f); }   /* v4o: fineness schedule fitted to the ref radial frequency */   /* v4p: flattened (its slope drove most of the 0-2 s native motion: lag-1 MAD 58 vs ref 22) */"%(g("FKC"),g("FKF")))
s=s.replace("smoothstep(0., 0.15, gEA)","gWV")   # v4p: weave factor held through all of 0-2 s, faded in the build instead (its fade at 1.47-1.77 s slid the cells: native MAD spike 80)
rep("float gCY = 0., gPH = 0., gCVa = 0., gBF = 0., gSDa = 0., gSDn = 0., gTL = 0.;","float gCY = 0., gPH = 0., gCVa = 0., gBF = 0., gSDa = 0., gSDn = 0., gTL = 0., gWV = 0.;")
rep("gTL = (isBuild && sSweep.y >= 0.) ?","gWV = isBuild ? 1. - smoothstep(0., %.3f, sSweep.y) : 0.; gTL = (isBuild && sSweep.y >= 0.) ?"%g('WVW'))
#@@END@@
s=s.replace("v4o","v4p")
open(A+'visual.v4p.js','w').write(s); print('ok v4p')
