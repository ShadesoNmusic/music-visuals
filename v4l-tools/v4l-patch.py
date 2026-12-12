# v4l: built on the frozen v4k (9ee328a), read from git.
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4l-tools/v4l-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','9ee328a:visual.v4k.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
# 1-2 s
rep("0.300*lt*smoothstep(.05, .3, col.r - col.b)*(1. - smoothstep(.2, .45, col.g))); }","0.300*lt*smoothstep(.05, .3, col.r - col.b)*(1. - smoothstep(.2, .45, col.g)));\n    col = mix(col, vec3(.85,.30,.05)*(.3 + 1.0*dot(col, vec3(.2126,.7152,.0722))), %.3f*lt*smoothstep(.02, .2, col.r - col.b)*(1. - smoothstep(.12, .32, col.g))); }"%g('R2O'))
rep("(0.900 + 3.000*(1. - eE))","(0.900 + %.3f*(1. - eE))"%g('SATLL'))
rep("col *= 1. - 0.900*ltD*(1. - smoothstep(0.220, 0.450, vD));","col *= 1. - %.3f*ltD*(1. - smoothstep(0.220, %.3f, vD));"%(g('DKGL'),g('DKGBL')))
# hub
rep("  float g = .50 + .06*sin(r*400.);\n  vec3 c = mix(vec3(.62,.58,.66), vec3(.42,.38,.48), smoothstep(.0,.022,r)) * (g/.5);","  float g = .50 + .06*sin(r*400.);\n  vec3 c = mix(vec3(.62,.58,.66), vec3(.42,.38,.48), smoothstep(.0,.022,r)) * (g/.5);\n  c = mix(c, vec3(%s)*(0.55 + 0.45*smoothstep(.0, .03, r)), %.3f*gEA*(1. - gLD));   /* v4l: darker hub core early */"%(g('HUBC'),g('HUBD')))
# 0-1 red -> orange slightly
rep("(gEA > 0. ? min(1., pow(gEA, 0.450)*2.000) : 0.)*(1. - gLD)*0.360*","(gEA > 0. ? min(1., pow(gEA, 0.450)*%.3f) : 0.)*(1. - gLD)*%.3f*"%(g('RGML'),g('RGL')))
# late cells rounded
rep("  float sd = hw - (abs(lu) + abs(lv));","  float sd = hw - mix(abs(lu) + abs(lv), pow(pow(abs(lu), %.3f) + pow(abs(lv), %.3f), 1./%.3f)*%.3f, gLD*gLate);   /* v4l: rounded cells in the 7-10 s discs */"%(g('RNDP'),g('RNDP'),g('RNDP'),g('RNDS')))
# late saturation / cyan / orange
rep("m, 1. + %.3f*gLate*smoothstep(.1, .4, m.b - m.r));"%0 if False else "m, 1. + 0.900*gLate*smoothstep(.1, .4, m.b - m.r));","m, 1. + %.3f*gLate*smoothstep(.1, .4, m.b - m.r));"%g('BSATL'))
rep("m = mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, mix(1.150, 1.350, gLate));","m = mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, mix(1.150, %.3f, gLate));"%g('SATL2L'))
rep("0.850*gLate*yl); }","%.3f*gLate*yl); }"%g('YPWL'))
rep("  { float rm = smoothstep(D*0.930, D*0.975, r); m = mix(m,","  m.g = max(m.g, m.b*%.3f*gLate*smoothstep(.1, .4, m.b - m.r)*smoothstep(.2, .5, m.b));   /* v4l: blue -> cyan tint */\n  { float rm = smoothstep(D*0.930, D*0.975, r); m = mix(m,"%g('CYL'))

rep("0.000*lt*smoothstep(.02, .2, col.r - col.b)*(1. - smoothstep(.12, .32, col.g))); }","0.000*lt*smoothstep(.02, .2, col.r - col.b)*(1. - smoothstep(.12, .32, col.g)));\n    col = mix(col, vec3(.02,.08,.62)*(.3 + 1.0*dot(col, vec3(.2126,.7152,.0722))), %.3f*lt*smoothstep(.02, .2, col.r - col.b)*(1. - smoothstep(.12, .32, col.g))); }"%g('R2B'))
rep("  { float rm = smoothstep(D*0.930, D*0.975, r); m = mix(m,","  m = mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, 1. + %.3f*gLate); m *= 1. + %.3f*gLate;   /* v4l: overall saturation + lift */\n  { float rm = smoothstep(D*0.930, D*0.975, r); m = mix(m,"%(g('SATALL'),g('LUML')))

s=s.replace("v4k","v4l")
open(A+'visual.v4l.js','w').write(s); print('ok v4l')
