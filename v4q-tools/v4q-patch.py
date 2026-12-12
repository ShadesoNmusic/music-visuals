# v4q: built on the frozen v4o (36bd797).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4q-tools/v4q-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','36bd797:visual.v4p.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep('    vec3 gm = cyc(0.500 - ph + 0.150*v); { float Lp = dot(cyc(0.500 - ph + 0.150*0.82), vec3(.2126,.7152,.0722)); gm *= mix(1., clamp(0.500/max(Lp, .08), .6, 3.0), 1.000); gm *= mix(1., 0.400, smoothstep(.0, .30, sdm)); gm = mix(gm, cyc(0.500 + .5 - ph + 0.150*v)*0.55, 0.350*smoothstep(.08, .32, sdm)); }   /* phase-brightness compression (ref in-disc luma swings 70-140) + dark cell centres */', "    float cc = smoothstep(.03, .30, sdm);   /* v4q: cell profile 0 at the line -> 1 at the cell centre */\n    vec3 gl = cyc(%.3f - ph + 0.150*v);                                   /* line colour = the frame's palette step (ref order/phase kept) */\n    float par = gPRa/max(gSDn, 1.); vec3 gc = cyc(%.3f + %.3f - ph + %.3f*step(.5, par) + %.3f*cc + 0.10*clamp(lm, 0., 1.));   /* v4q (X Scour recipe): cell colour = palette phase + per-cell offset; the two cell sets are half a cycle (3 frames) apart, so each frame shows two palette colours that swap every 3 frames */\\n    { float wl = smoothstep(.40, .70, dot(cyc(%.3f + %.3f - ph), vec3(.2126,.7152,.0722))); gl = mix(gl, vec3(1., .93, .70), %.3f*wl); }   /* white/yellow line accents on the bright phases */\n    vec3 gm = mix(gl, mix(gc, vec3(.04,.02,.12), (1. - %.3f)*cc*cc), smoothstep(.02, .07, sdm));   /* sphere-like cells: dark centre, coloured rim */\n    { float Lp = 0.40*dot(gl, vec3(.2126,.7152,.0722)) + 0.60*%.3f*dot(cyc(%.3f + %.3f - ph + %.3f*.5), vec3(.2126,.7152,.0722)); gm *= mix(1., clamp(%.3f/max(Lp, .06), .6, 3.0), %.3f); }   /* per-phase brightness compression (native flicker fix kept) */"%(g('P0'),g('P0'),g('C2'),g('POF'),g('S2'),g('P0'),g('C2'),g('WHT'),g('CSD'),g('CSDm'),g('P0'),g('C2'),g('S2'),g('LPT'),g('CMP')))
rep("gFN = mix(1., 0.800, gLate)","gFN = mix(1., %.3f, gLate)"%g('FNL'))
rep("cv = 0.045*gLD*gLate","cv = %.3f*gLD*gLate"%g('CRV'))
rep("1. - smoothstep(0., 0.400, sSweep.y)","1. - smoothstep(0., %.3f, sSweep.y)"%g('TLW'))   # v4q: longer carry-over (f20-22)
rep("smoothstep(0.220, 0.700, vD)","smoothstep(0.220, %.3f, vD)"%g('DKV1'))   # v4q: 1-2 s dark share
rep("float yz = sSweep.y < 0. ? sSweep.y*0.400 : sSweep.y*0.600;","float yz = sSweep.y < 0. ? 0.400*sSweep.y + %.3f*(max(sSweep.y + 1.0, 0.) - 1.) : sSweep.y*0.600;   /* v4q: a little more drift in 1-2 s only (0-1 s native match kept) */"%g('EX'))
rep("float gCY = 0., gPH = 0., gCVa = 0., gBF = 0., gSDa = 0., gSDn = 0., gTL = 0., gWV = 0.;","float gCY = 0., gPH = 0., gCVa = 0., gBF = 0., gSDa = 0., gSDn = 0., gTL = 0., gWV = 0., gPRa = 0.;")
rep("gSDa += sd; gSDn += 1.;","gSDa += sd; gSDn += 1.; gPRa += mod(id.x + id.y, 2.);")
rep("  gSDa = 0.; gSDn = 0.;\n  vec3 m = petalsSN(","  gSDa = 0.; gSDn = 0.; gPRa = 0.;\n  vec3 m = petalsSN(")
rep("float zz = 1.000 + tR*1.600 + -1.200*max(tR - 0.120, 0.);","float zz = 1.000 + tR*1.600 + %.3f*max(tR - 0.120, 0.);   /* v4q: more lattice drift (native pixel step 38 -> ~50-55) */"%g('ZRL'))
rep("    m = mix(m, gm, 0.850*gLate*(1. - smoothstep(.88, .93, r/D))); }","    gm *= mix(%.3f, %.3f, smoothstep(.15, .65, dot(cyc(%.3f - ph), vec3(.2126,.7152,.0722))));   /* v4q: per-phase luma envelope (the parity offset averages the frame, so restore the native bright/dark swing) */\n    m = mix(m, gm, 0.850*gLate*(1. - smoothstep(.88, .93, r/D))); }"%(g('ENL'),g('ENH'),g('P0')))
#@@END@@
s=s.replace("v4p","v4q")
open(A+'visual.v4q.js','w').write(s); print('ok v4q')
