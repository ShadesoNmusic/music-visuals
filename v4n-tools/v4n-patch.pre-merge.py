# v4n: built on the frozen v4m (ab61bfa).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4n-tools/v4n-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','ab61bfa:visual.v4m.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("gBF = (isBuild && gEA <= 0.) ? 1. : 0.;","gBF = (isBuild && sSweep.y >= 0.) ? 1. : 0.;")   # v4n: fix v4m gate (gEA is set later, so 0-2 s wrongly took the build geometry)
rep("vec3(.02,.08,.62)*(.3 + 1.0*dot(col, vec3(.2126,.7152,.0722))), 0.500*lt*","vec3(.02,.08,.62)*(.3 + 1.0*dot(col, vec3(.2126,.7152,.0722))), %.3f*lt*"%g('R2B'))
rep("(0.900 + 4.800*(1. - eE))","(0.900 + %.3f*(1. - eE))"%g('SATLL'))
rep("col *= 1. - 0.950*ltD*(1. - smoothstep(0.220, 0.550, vD));","col *= 1. - 0.950*ltD*(1. - smoothstep(0.220, %.3f, vD));"%g('DKGBL'))
rep("*mix(2.360, 1.650, gBF)*(1. - 0.090*gIK/.05)*gFN - zoom;","*mix(2.360, 1.650, gBF)*(1. - 0.090*gIK/.05)*gFN*(1. + %.3f*gEA*(1. - gLD)*(1. - smoothstep(.04, .22, r))) - zoom;   /* v4n: finer centre weave 0-2 s */"%g('FW'))
rep("   /* v4m: darken low-value gaps toward 1-2 s */\n","   /* v4m: darken low-value gaps toward 1-2 s */\n  if (gEA > 0.) { float l2 = (1. - pow(gEA, 0.450))*(1. - gLD); col = clamp(mix(vec3(dot(col, vec3(.2126,.7152,.0722))), col, 1. + %.3f*l2*(1. - smoothstep(.45, .75, col.g))), 0., 1.); }   /* v4n: 1-2 s saturation */\n"%g('SAT2'))
rep("col *= 1. + 0.200*(1. - eK)*(1. - gLD); }","col *= 1. + %.3f*(1. - eK)*(1. - gLD); }"%g('LIFT2'))
rep("*mix(2.360, 1.650, gBF)*","*mix(2.360, %.3f, gBF)*"%g('KUB'))
rep("mix(26.00, 22.000, gBF)","mix(26.00, %.3f, gBF)"%g('NPB'))
rep("        vec4 bc = buildCore(r);\n        col = mix(col, bc.rgb, bc.a);\n","        { float ra = %.3f*smoothstep(1.22, 1.45, sSweep.y)*(1. - tw);   /* v4n: ref bright orange ring round the hub ~3.3-3.6 s */\n          col = mix(col, vec3(.05,.15,.80), ra*0.800*exp(-pow((r - .045)/.008, 2.)));\n          col = mix(col, vec3(1.,.95,.85), ra*0.850*exp(-pow((r - .058)/.008, 2.)));\n          col = mix(col, vec3(1.,.55,.08), ra*exp(-pow((r - .088)/.018, 2.))); }\n        vec4 bc = buildCore(r);\n        col = mix(col, bc.rgb, bc.a);\n"%g('ORA'))
rep("vec3(.0,.62,.80), mix(0.600, 1.000, rw)*","vec3(.0,.62,.80), mix(mix(0.600, %.3f, gLate), mix(1.000, %.3f, gLate), rw)*"%(g('CYW0'),g('CYW1')))
rep("col *= mix(1., 0.550, gLD*smoothstep(","col *= mix(1., mix(0.550, %.3f, gLate), gLD*smoothstep("%g('CDK'))
rep("  float zz = 1.000 + tR*1.600;","  float zz = 1.000 + tR*1.600 + %.3f*max(tR - 0.120, 0.);   /* v4n: more late motion */"%g('MOT'))
rep("m *= 1. + 0.060*gLate;","m *= 1. + %.3f*gLate;"%g('LLIFT'))
rep("   /* v4m: blue -> cyan tint */\n","   /* v4m: blue -> cyan tint */\n  m = mix(m, vec3(.95,.30,.06)*(.25 + 1.1*dot(m, vec3(.2126,.7152,.0722))), %.3f*gLate*smoothstep(.1, .4, m.b - m.r)*(1. - smoothstep(.85, .93, r/D)));   /* v4n: warm the late cell interiors (ref: red/orange spheres) */\n"%g('WARM'))
rep("m = mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, 1. + 0.250*gLate);","m = clamp(mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, 1. + %.3f*gLate), 0., 4.);"%g('LSAT'))
rep("m.g = max(m.g, m.b*0.300*gLate*","m.g = max(m.g, m.b*%.3f*gLate*"%g('CYT'))
#@@EDIT@@
s=s.replace("v4m","v4n")
open(A+'visual.v4n.js','w').write(s); print('ok v4n')
