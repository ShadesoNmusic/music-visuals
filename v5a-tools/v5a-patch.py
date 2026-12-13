# v5a: built on frozen v4z (41b2bf1). Fills follow the rot-0 lines (no 9 deg fill offset); bright = v4y ramp (orange edge, wide glowing yellow band,
# deep royal blue) + small centred cream core, orange ridges; dark = inverted in-cell polarity (cell centres dark, hot crescent at the inner end), small saturated tips, stronger ice.
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5a-tools/v5a-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','41b2bf1:visual.v4z.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
V=lambda L:",".join("vec3(%.3f,%.3f,%.3f)"%tuple(x) for x in L)
rep("thF = th + (1. - wb)*3.14159265/20.;","thF = th;   /* v5a: fills follow the rot-0 lines in all phases (9 deg fill offset dropped) */")
rep("cR = nR*0.0300*D;","cR = nR*%.4f*D;"%g('CSH'))
i=s.index("    if (wb > .5) {   /* v4z bright"); j=s.index("\n", s.index("      cell = mix(cell, vec3(.55,.75,1.), 0.550*ice); }"))+1
blk='''    if (wb > .5) {   /* v5a bright: v4y ramp: orange edge -> wide glowing yellow band -> cyan -> measured blue body -> deep royal blue, small centred cream core */
      float c = coF;
      cell = mix(vec3(.92,.30,.05), vec3(1.,.84,.18), smoothstep(0., .12, c)); cell = mix(cell, vec3(.25,.78,1.), smoothstep(.20, .30, c)); cell = mix(cell, BBD[pi6], smoothstep(.30, .46, c)); cell = mix(cell, vec3(.05,.12,.62), @DBL@*smoothstep(.50, .80, c));
      cell = mix(cell, vec3(.80,.82,.66), @CRM@*smoothstep(.90, 1., c)); }
    else {   /* v5a dark: polarity inverted vs bright (cell centre dark, hot crescent at the inner end of each lens), small saturated yellow-orange tips, ice streak */
      float h = smoothstep(.10, .40, coF)*(1. - smoothstep(.20, .60, coC));
      cell = mix(vec3(.30,.04,.03), DBD[pi6], smoothstep(0., .25, coF)); cell = mix(cell, DBD[pi6]*.55, smoothstep(.55, 1., coF)*(1. - h));
      cell = mix(cell, vec3(.98,.42,.07), smoothstep(.35, .75, h)); cell = mix(cell, vec3(1.,.72,.18), smoothstep(.88, 1., h));
      cell = mix(cell, vec3(.25,.55,1.), @ICE@*ice); }
'''
blk=blk.replace('@DBL@','%.3f'%g('DBL')).replace('@CRM@','%.3f'%g('CRM')).replace('@ICE@','%.3f'%g('ICE'))
s=s[:i]+blk+s[j:]
s=re.sub(r"const vec3 BBD\[6\] = vec3\[6\]\([^;]*\);","const vec3 BBD[6] = vec3[6](%s);"%V(g('BBD')*2),s,count=1)
rep("vec3 gm = mix(vec3(.02,.01,.02), cell, smoothstep(.0, wb > .5 ? 0.030 :","vec3 gm = mix(wb > .5 ? vec3(%.3f,%.3f,%.3f) : vec3(.02,.01,.02), cell, smoothstep(.0, wb > .5 ? %.3f :"%(tuple(g("BLC"))+(g("SLWB"),)))   # v5a: bright lines glow orange (not dark), dark phases keep near-black gaps
rep("float gap = smoothstep(.02, wb > .5 ? 0.100 :","float gap = smoothstep(.02, wb > .5 ? %.3f :"%g('GW'))
rep("gm = mix(gm, min(SRG[pi6]*","const vec3 SRB[3] = vec3[3](%s); vec3 srg = wb > .5 ? SRB[min(pi6, 2)] : SRG[pi6];   /* v5a: orange bright ridges (no grey-brown lines) */\n    gm = mix(gm, min(srg*"%V(g('SRGB')))
rep("(wb > .5 ? 0.400 : 0.250)","(wb > .5 ? %.3f : 0.250)"%g('RGAB'))
s=re.sub(r"const float SPG\[6\] = float\[6\]\([^)]*\);","const float SPG[6] = float[6](%s);"%F(g('SPG')),s,count=1)
rep("float ice = smoothstep(.15, .9, gdir)*(1. - smoothstep(.10, .45, coF));","float ice = smoothstep(.05, .6, gdir)*(1. - smoothstep(.20, .65, coF));   /* v5a: stronger ice streak */")
rep("float gFN = 1., gEA = 0.; float gLate = 0.;","float gFN = 1., gEA = 0.; float gLate = 0.; float gHB = 0.;   /* v5a: per-phase halo/background (+ glow on bright phases, - darkening on dark phases), 7.2 s on only */")
rep("    int pi6 = int(floor(fract(ph)*6.)) % 6;","    int pi6 = int(floor(fract(ph)*6.)) %% 6; { const float HAL[6] = float[6](%s); gHB = HAL[pi6]*gLate; }"%F(g('HAL')))
rep("      col = mix(bg, m, 1. - smoothstep(D*1.0, D*1.01, r));","      col = mix(bg, m, 1. - smoothstep(D*1.0, D*1.01, r));\n      { float ho = smoothstep(D*.99, D*1.01, r); col = gHB > 0. ? col + vec3(1.,.46,.12)*gHB*exp(-(r - D)/(%.3f*D))*ho : col*(1. + gHB*ho); gHB = 0.; }   /* v5a: per-phase halo outside the disc (whole-frame vs disc luma) */"%g('HW'))
s=s.replace("v4z","v5a")
open(A+'visual.v5a.js','w').write(s); print('ok v5a')
