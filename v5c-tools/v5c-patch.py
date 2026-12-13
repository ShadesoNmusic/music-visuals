# v5c: built on frozen v5b (137c23d). Hot outer ring = crisp lens cells re-coloured by radius (orange rim, cyan accent, yellow, white-yellow core) with
# orange-red glow lines (ref colour); fine purple-white chevrons at the centre; dark: dark-red falloff past r .85, larger vivid cyan patches, bolder hotspots.
# The outer ring (bright hot / dark falloff) carries the whole-frame step amplitude.
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5c-tools/v5c-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','137c23d:visual.v5b.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
rep("""if (wb > .5) { vec3 hc = mix(vec3(.96,.50,.10), vec3(1.,.85,.40), smoothstep(0., .35, coF)); hc = mix(hc, vec3(.92,.93,.80), smoothstep(.50, 1., coF)); hc = mix(hc, vec3(.97,.50,.07), .75*smoothstep(.88, .97, rr)); hc *= mix(.60, 1., gl);
        gm = mix(gm, hc, 0.700*smoothstep(.68, .86, rr)); }""",
"""if (wb > .5) { vec3 hc = mix(vec3(.97,.42,.07), vec3(.30,.82,1.), smoothstep(.10, .18, coF)); hc = mix(hc, vec3(1.,.80,.26), smoothstep(.36, .50, coF)); hc = mix(hc, vec3(1.,.95,.75), smoothstep(.72, .92, coF));   /* v5c: crisp hot-ring cells: orange rim, cyan accent, yellow, white-yellow core */
        hc = mix(vec3(.92,.30,.07), hc, gl);   /* v5c: orange-red glow lines (ref colour) */
        gm = mix(gm, hc, %.3f*smoothstep(.66, .74, rr)); }"""%g('RHB'))
rep("gm = mix(gm, hd, 0.600*smoothstep(.64, .74, rr)*(1. - smoothstep(.84, .92, rr))); }",
    "gm = mix(gm, hd, 0.600*smoothstep(.64, .74, rr)*(1. - smoothstep(.84, .92, rr))); gm = mix(gm, vec3(.42,.05,.07)*mix(1., .5, smoothstep(.90, 1., rr))*mix(.3, 1., gl), smoothstep(.84, .92, rr)); gm *= mix(1., %.3f, smoothstep(.88, 1., rr)); }   /* v5c: dark-red falloff past r .85 */"%g('DFO'))
rep("vec3 pc = (wb > .5 ? vec3(.52,.42,.49) : vec3(.44,.32,.40))*(.80 + .35*coF);",
    "float chv = abs(fract(atan(uv.y, uv.x)*6.3662 + abs(fract(rr*26.) - .5)*2.) - .5)*2.;   /* v5c: fine purple-white chevrons (40 per turn) */\n      vec3 pc = mix(wb > .5 ? vec3(.46,.36,.46) : vec3(.38,.27,.36), wb > .5 ? vec3(.86,.80,.92) : vec3(.70,.62,.78), smoothstep(.62, .90, chv));")
rep("float ice = smoothstep(.25, .85, gdir)*smoothstep(.04, .16, coF)*(1. - smoothstep(.30, .62, coF));","float ice = smoothstep(.10, .70, gdir)*smoothstep(.04, .14, coF)*(1. - smoothstep(.45, .80, coF));   /* v5c: larger inner-edge patch */")
rep("cell = mix(cell, vec3(.30,.78,1.), 1.000*ice); }","cell = mix(cell, vec3(.15,.68,1.), ice); }")
rep("cell = mix(cell, vec3(1.,.93,.70), .8*smoothstep(.90, 1., h));","cell = mix(cell, vec3(1.,.93,.66), smoothstep(.78, 1., h));   /* v5c: bolder soft hotspot */")
s=re.sub(r"const float SPG\[6\] = float\[6\]\([^)]*\);","const float SPG[6] = float[6](%s);"%F(g('SPG')),s,count=1)
s=s.replace("v5b","v5c")
open(A+'visual.v5c.js','w').write(s); print('ok v5c')
