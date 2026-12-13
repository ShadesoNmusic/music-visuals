# v5b: built on frozen v5a (905209e). Bright: earlier/larger deep-blue bodies, lightened + glowier toward r .7-.85 (no dark runs at the rim), soft glow band;
# dark: ice as bright cyan patches on the inner edge (not a rim), bolder soft white-yellow hotspots; narrow halo.
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5b-tools/v5b-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','905209e:visual.v5a.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
rep("cell = mix(vec3(.92,.30,.05), vec3(1.,.84,.18), smoothstep(0., .12, c)); cell = mix(cell, vec3(.25,.78,1.), smoothstep(.20, .30, c)); cell = mix(cell, BBD[pi6], smoothstep(.30, .46, c)); cell = mix(cell, vec3(.05,.12,.62), 0.550*smoothstep(.50, .80, c));",
 "float lt = %.3f*smoothstep(.55, .85, r/D);   /* v5b: outer cells lighter + glowier */\n      cell = mix(vec3(.95,.36,.06), vec3(1.,.80,.22), smoothstep(0., .08, c)); cell = mix(cell, mix(vec3(.25,.78,1.), vec3(.55,.88,1.), lt), smoothstep(.10, .20, c)); cell = mix(cell, mix(BBD[pi6], vec3(.30,.55,1.), lt), smoothstep(.18, .32, c)); cell = mix(cell, mix(vec3(.04,.10,.60), vec3(.28,.50,.98), lt), %.3f*smoothstep(.32, .62, c));"%(g('OLT'),g('DBL')))
rep("float ice = smoothstep(.05, .6, gdir)*(1. - smoothstep(.20, .65, coF));","float ice = smoothstep(.25, .85, gdir)*smoothstep(.04, .16, coF)*(1. - smoothstep(.30, .62, coF));   /* v5b: ice as a patch on the inner edge, off the line */")
rep("cell = mix(cell, vec3(.98,.42,.07), smoothstep(.35, .75, h)); cell = mix(cell, vec3(1.,.72,.18), smoothstep(.88, 1., h));",
 "cell = mix(cell, vec3(.98,.42,.07), smoothstep(.30, .70, h)); cell = mix(cell, vec3(1.,.76,.30), smoothstep(.65, .92, h)); cell = mix(cell, vec3(1.,.93,.70), .8*smoothstep(.90, 1., h));   /* v5b: bolder soft white-yellow hotspot */")
rep("cell = mix(cell, vec3(.25,.55,1.), 0.850*ice); }","cell = mix(cell, vec3(.30,.78,1.), %.3f*ice); }"%g('ICE'))
rep("exp(-(r - D)/(0.100*D))","exp(-(r - D)/(%.3f*D))"%g('HW'))
s=re.sub(r"const float HAL\[6\] = float\[6\]\([^)]*\);","const float HAL[6] = float[6](%s);"%F(g('HAL')),s,count=1)
s=re.sub(r"const float SPG\[6\] = float\[6\]\([^)]*\);","const float SPG[6] = float[6](%s);"%F(g('SPG')),s,count=1)
rep("    gm = min(gm*SPG[pi6], vec3(1.));","""    { float rr = r/D, gl = smoothstep(0., .035, sdm);   /* v5b: disc-wide RADIAL palette measured on the ref: hot outer ring, blue mid, purple-grey centre mush */
      if (wb > .5) { vec3 hc = mix(vec3(.96,.50,.10), vec3(1.,.85,.40), smoothstep(0., .35, coF)); hc = mix(hc, vec3(.92,.93,.80), smoothstep(.50, 1., coF)); hc = mix(hc, vec3(.97,.50,.07), .75*smoothstep(.88, .97, rr)); hc *= mix(.60, 1., gl);
        gm = mix(gm, hc, @RHB@*smoothstep(.68, .86, rr)); }
      else { vec3 hd = mix(vec3(.70,.18,.06), vec3(1.,.62,.20), smoothstep(.15, .90, coF))*mix(.35, 1., gl); gm = mix(gm, hd, @RHD@*smoothstep(.64, .74, rr)*(1. - smoothstep(.84, .92, rr))); }
      vec3 pc = (wb > .5 ? vec3(.52,.42,.49) : vec3(.44,.32,.40))*(.80 + .35*coF); pc = mix(vec3(.82,.76,.88)*(wb > .5 ? 1. : .8), pc, smoothstep(0., .06, sdm));
      gm = mix(gm, pc, @RCB@*(1. - smoothstep(.12, .30, rr))); }
    gm = min(gm*SPG[pi6], vec3(1.));""".replace('@RHB@','%.3f'%g('RHB')).replace('@RHD@','%.3f'%g('RHD')).replace('@RCB@','%.3f'%g('RCB')))
s=s.replace("v5a","v5b")
open(A+'visual.v5b.js','w').write(s); print('ok v5b')
