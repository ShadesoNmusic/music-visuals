# v4o: built on the frozen v4n (c5088f7).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4o-tools/v4o-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','c5088f7:visual.v4n.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
# ---- edits (append below, in order)
# 7-10 s: ref motion = half-cycle luma INVERSION of the cell structure every 0.1 s (struct corr k,k+1 = -0.67), not zoom
rep("  { float rm = smoothstep(D*0.930, D*0.975, r);","  { float lm0 = dot(m, vec3(.2126,.7152,.0722)); float ci = gLate*(1. - smoothstep(.88, .93, r/D)); m = mix(m, m/max(lm0, .03)*clamp(%.3f + (lm0 - %.3f)*mix(1.2, %.3f, smoothstep(.2, .75, r/D)), 0., 1.), ci); }   /* v4o: ref lattice contrast (in-disc luma std 61 vs 44) */\n  { float lm = dot(m, vec3(.2126,.7152,.0722)); float iv = %.3f*gLate*step(2.5, ph6s)*(1. - smoothstep(.88, .93, r/D))*mix(.4, 1., smoothstep(.15, .45, r/D));   /* v4o: alternate 0.1 s frames show the inverted (negative-luma) lattice, like the ref */\n    m = mix(m, m/max(lm, .06)*clamp((1. - lm)*%.3f/(1. - %.3f), 0., 1.), iv); }\n  { float rm = smoothstep(D*0.930, D*0.975, r);"%(g('LMB'),g('LMB'),g('CON'),g('INV'),g('LMB'),g('LMB')))
rep("  float zz = 1.000 + tR*1.600 + 1.600*max(tR - 0.120, 0.);","  float zz = 1.000 + tR*1.600 + %.3f*max(tR - 0.120, 0.);   /* v4o: near-static lattice (ref geometry barely moves per 0.1 s; the motion is the luma inversion) */"%g('ZRL'))
rep('        { float ra = 1.000*smoothstep(1.05, 1.32, sSweep.y)*(1. - tw);   /* v4n: ref bright orange ring round the hub ~3.3-3.6 s */\n          col = mix(col, vec3(.05,.15,.80), ra*0.800*exp(-pow((r - .056)/.009, 2.)));\n          col = mix(col, vec3(1.,.95,.85), ra*0.850*exp(-pow((r - .076)/.016, 2.)));\n          col = mix(col, vec3(1.,.55,.08), ra*exp(-pow((r - .100)/.022, 2.))); }', '        { float ra = smoothstep(%.3f, %.3f, sSweep.y)*(1. - tw); float q = r/(0.78*(1. + %.3f*max(sSweep.y - 1.27, 0.)));   /* v4o: crisp ref hub ring (n400-412): dark gap, blue, white-cyan, yellow, orange, red, expanding */\n          col = mix(col, col*0.15, ra*(1. - smoothstep(.095, .13, q)));\n          col = mix(col, vec3(.55,.03,.02), ra*exp(-pow((q - .092)/.018, 2.)));\n          col = mix(col, vec3(1.,.45,.04), ra*exp(-pow((q - .078)/.008, 2.)));\n          col = mix(col, vec3(1.,.85,.25), ra*exp(-pow((q - .069)/.004, 2.)));\n          col = mix(col, vec3(.85,1.,1.), ra*exp(-pow((q - .062)/.004, 2.)));\n          col = mix(col, vec3(.05,.20,.95), ra*max(exp(-pow((q - .053)/.006, 2.)), smoothstep(.040, .046, q)*(1. - smoothstep(.052, .058, q))));\n          col = mix(col, vec3(.04,.0,.02), ra*exp(-pow((q - .042)/.003, 2.))); }'%(g("RA0"),g("RA1"),g("RSC")))
rep("float yz = sSweep.y < 0. ? sSweep.y*0.700 : sSweep.y;","float yz = sSweep.y < 0. ? sSweep.y*%.3f : sSweep.y;   /* v4o: gentler 0-2 s drift (MAD toward ref 63/58) */"%g('YZE'))
rep("gFN*(1. + 0.300*gEA*(1. - gLD));","gFN*(1. + 0.300*smoothstep(0., 0.15, gEA)*(1. - gLD));   /* v4o: weave factor held constant through 0-2 s (a gEA-ramped factor slid the cells -> extra MAD) */")
rep("*(1. + 0.300*gEA*(1. - gLD)*(1. - smoothstep(.15, .45, r)))","*(1. + 0.300*smoothstep(0., 0.15, gEA)*(1. - gLD)*(1. - smoothstep(.15, .45, r)))")
rep("mix(26.00, 24.000, gBF)","mix(26.00, mix(%.3f, 24.000, smoothstep(%.3f, %.3f, sSweep.y)), gBF)"%(g('NPF'),g('FT0'),g('FT1')))   # v4o: fine petals at f20-25 growing to the long v4n petals (ref)
rep("*mix(2.360, 1.400, gBF)*","*mix(2.360, mix(%.3f, 1.400, smoothstep(%.3f, %.3f, sSweep.y)), gBF)*"%(g('KUF'),g('FT0'),g('FT1')))
rep("gBF = (isBuild && sSweep.y >= 0.) ? 1. : 0.;","gBF = isBuild ? smoothstep(0., %.3f, sSweep.y) : 0.;   /* v4o: ramp into the build (soften the f19/20 jump) */"%g('BFR'))
rep("        col *= mix(1., 0.870*","        col *= 1. - %.3f*smoothstep(.030, .034, r)*(1. - smoothstep(.037, .042, r))*(1. - smoothstep(.5, .9, sSweep.y))*(1. - tw);   /* v4o: dark core round the hub at f20-25 (ref darkcore .14) */\n        col *= mix(1., 0.870*"%g('DCR'))
s=s.replace("v4n","v4o")
open(A+'visual.v4o.js','w').write(s); print('ok v4o')
