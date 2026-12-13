# v5d: built on frozen v5c (b5a098c). Bright gains x0.95; no cyan at the disc edge; hot-ring lines/cores blended into glow (thinner, lighter lines bleeding
# toward warm cores, less cream); irregular mushy centre chevrons; whiter dark hotspots.
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5d-tools/v5d-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','b5a098c:visual.v5c.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
rep("hc = mix(vec3(.97,.42,.07), vec3(.30,.82,1.), smoothstep(.10, .18, coF)); hc = mix(hc, vec3(1.,.80,.26), smoothstep(.36, .50, coF)); hc = mix(hc, vec3(1.,.95,.75), smoothstep(.72, .92, coF));",
    "hc = mix(vec3(.90,.30,.06), mix(vec3(.30,.78,1.), vec3(.98,.55,.12), smoothstep(.88, .95, rr)), .85*smoothstep(.10, .18, coF)*(1. - smoothstep(.24, .34, coF))); hc = mix(hc, vec3(1.,.76,.22), smoothstep(.26, .44, coF)); hc = mix(hc, vec3(1.,.94,.72), smoothstep(.52, .82, coF));   /* v5d: cyan accent fades out at the disc edge; less cream */")
rep("hc = mix(vec3(.92,.30,.07), hc, gl);","hc = mix(vec3(.98,.50,.12), hc, smoothstep(0., %.3f, sdm));   /* v5d: lighter orange glow lines bleeding toward the cores */"%g('LGW'))
rep("smoothstep(.66, .74, rr)); }","smoothstep(%.3f, %.3f, rr)); }"%(g('HRS'),g('HRS')+.08))
rep("float chv = abs(fract(atan(uv.y, uv.x)*6.3662 + abs(fract(rr*26.) - .5)*2.) - .5)*2.;",
    "float an = atan(uv.y, uv.x); float chv = abs(fract(an*6.3662 + abs(fract(rr*26. + .45*sin(an*7. + rr*41.) + .25*sin(an*13. - rr*23.)) - .5)*2. + .30*sin(an*3. + rr*17.)) - .5)*2.; chv = mix(chv, .5 + .5*sin(an*29. + rr*57. + 3.*sin(an*5.)), .35);   /* v5d: irregular, mushy chevrons */")
rep("cell = mix(cell, vec3(1.,.93,.66), smoothstep(.78, 1., h));","cell = mix(cell, vec3(1.,.96,.82), smoothstep(.70, 1., h));   /* v5d: whiter hotspot */")
s=re.sub(r"const float SPG\[6\] = float\[6\]\([^)]*\);","const float SPG[6] = float[6](%s);"%F(g('SPG')),s,count=1)
rep("    gm = min(gm*SPG[pi6], vec3(1.));","    gm = min(gm*SPG[pi6]*(wb > .5 ? mix(1., %.3f, smoothstep(.87, .93, r/D)) : 1.), vec3(1.));   /* v5d: bright outer band (ref r .9-1 hot orange) carries the step amplitude */"%g('OBB'))
rep("    cell *= gap;","    cell *= wb > .5 ? 1. : gap;   /* v5d: no dark outline on either side of the bright (orange) lines -> one run per line */")
rep("*mix(1., 0.970, smoothstep(0., .3, tR));","*mix(1., %.3f, smoothstep(0., .3, tR));"%g('DSC'))
s=s.replace("v5c","v5d")
open(A+'visual.v5d.js','w').write(s); print('ok v5d')
