# v5l: built on frozen v5k (c3f91b5).
# 1) Full 6-phase palette cycle of lines, outer ring (r .88-.98) and cell edges:
#    n548 orange, n549 ice-white/cyan, n550 electric blue, n551 deep navy ring around red cells, n552 dark red, n553 red.
# 2) n548 outer cells: swap flat white fills for saturated cyan (inner) & yellow (outer), white only as tiny hotspot;
#    brighter royal-blue mid bodies (toward 100/72/54), cream-ice ridges, higher in-cell std (no flat mid-annulus wash).
# 3) Dark phases: yellow-white hot-inward tips (gdir>0), deep blue-violet outward tail (not bright cyan),
#    single dark-purple structural lines (no gap / no black-orange-black double outline).
import subprocess, os
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v5l-tools/v5l-params.py').read(),P)
g=lambda k: type(P[k])(os.environ[k]) if k in os.environ else P[k]
OUTV=os.environ.get('OUTV','v5l')
s=subprocess.check_output(['git','-C',A,'show','c3f91b5:visual.v5k.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, 'ANCHOR NOT UNIQUE: '+a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)

# 1) Bright & dark body colours (lift bright bodies toward 100/72/54; trim dark n552/553 toward 101/113)
rep("const vec3 BBD[6] = vec3[6](vec3(0.270,0.400,0.710),vec3(0.110,0.280,0.770),vec3(0.090,0.190,0.680),vec3(0.270,0.400,0.710),vec3(0.110,0.280,0.770),vec3(0.090,0.190,0.680)); const vec3 DBD[6] = vec3[6](vec3(0.640,0.180,0.070),vec3(0.640,0.180,0.070),vec3(0.640,0.180,0.070),vec3(0.640,0.180,0.070),vec3(0.730,0.290,0.070),vec3(0.780,0.340,0.100));",
    "const vec3 BBD[6] = vec3[6](vec3(0.320,0.470,0.820),vec3(0.100,0.280,0.860),vec3(0.090,0.230,0.820),vec3(0.320,0.470,0.820),vec3(0.100,0.280,0.860),vec3(0.090,0.230,0.820)); const vec3 DBD[6] = vec3[6](vec3(0.640,0.180,0.070),vec3(0.640,0.180,0.070),vec3(0.640,0.180,0.070),vec3(0.640,0.170,0.060),vec3(0.680,0.230,0.060),vec3(0.730,0.280,0.075));   /* v5l: brighter royal-blue bright bodies; deeper saturated dark bodies */")

# 2) Bright cell ramp: per-phase edge/band colours (n548 orange->yellow->cyan, n549 ice->cyan, n550 electric-blue->cyan)
rep("cell = mix(vec3(.95,.36,.06), vec3(1.,.80,.22), smoothstep(0., .08, c)); cell = mix(cell, mix(vec3(.25,.78,1.), vec3(.55,.88,1.), lt), smoothstep(.10, .20, c)); cell = mix(cell, mix(BBD[pi6], vec3(.30,.55,1.), lt), smoothstep(.18, .32, c)); cell = mix(cell, mix(vec3(.04,.10,.60), vec3(.28,.50,.98), lt), 0.850*smoothstep(.32, .62, c));",
    "{ vec3 e0 = pi6==0 ? vec3(.95,.36,.06) : (pi6==1 ? vec3(.72,.92,.98) : vec3(.24,.66,1.)); vec3 e1 = pi6==0 ? vec3(1.,.82,.22) : (pi6==1 ? vec3(.86,.97,1.) : vec3(.36,.78,1.)); vec3 e2 = pi6==0 ? vec3(.25,.78,1.) : (pi6==1 ? vec3(.38,.80,1.) : vec3(.16,.52,.98)); cell = mix(e0, e1, smoothstep(0., .07, c)); cell = mix(cell, e2, smoothstep(.07, .17, c)); cell = mix(cell, BBD[pi6], smoothstep(.16, .30, c)); cell = mix(cell, vec3(.04,.11,.66), 0.800*smoothstep(.35, .66, c)); }   /* v5l: per-phase bright cell edges (orange / ice-white / electric blue) */")

# Tiny hotspot only in bright mid cells; stronger yellow-white/ice outward side & specks
rep("cell = mix(cell, vec3(.80,.82,.66), 0.550*smoothstep(.90, 1., c));",
    "cell = mix(cell, vec3(.92,.95,.86), 0.500*smoothstep(.94, 1., c));")
rep("cell = mix(cell, vec3(1.,.90,.52), 0.600*mr*smoothstep(.10, .70, -gdir)*smoothstep(.12, .30, c)*(1. - smoothstep(.50, .70, c)));",
    "cell = mix(cell, pi6==0 ? vec3(1.,.90,.46) : (pi6==1 ? vec3(.86,.97,1.) : vec3(.45,.82,1.)), %.3f*mr*smoothstep(.05, .70, -gdir)*smoothstep(.10, .28, c)*(1. - smoothstep(.48, .68, c)));   /* v5l: per-phase bright side (yellow at n548, ice at n549, sky-blue at n550) */"%g('YS'))
rep("0.600*mr*step(.35, h2)*spk","%.3f*mr*step(.35, h2)*spk"%g('SP'))
s=s.replace("smoothstep(.86, .97, sin(sdF*41. + h2*6.28)","smoothstep(.80, .95, sin(sdF*41. + h2*6.28)")

# 3) Dark phases: yellow-white hot-inward tips (gdir > 0), deep blue-violet outward tail (gdir < 0), no bright cyan tip, no gap double-outline
rep("float h = smoothstep(.10, .40, coF)*(1. - smoothstep(.20, .60, coC));\n      cell = mix(vec3(.30,.04,.03), DBD[pi6], smoothstep(0., .25, coF)); cell = mix(cell, DBD[pi6]*.55, smoothstep(.55, 1., coF)*(1. - h));\n      cell = mix(cell, vec3(.98,.42,.07), smoothstep(.30, .70, h)); cell = mix(cell, vec3(1.,.76,.30), smoothstep(.65, .92, h)); cell = mix(cell, vec3(.945,.67,.28), smoothstep(.62, .85, h)); cell = mix(cell, vec3(.957,.718,.314), smoothstep(.85, 1., h));   /* v5k: X Scour hot cores (236,152,63)->(244,183,80), yellow, not white/ice */   /* v5k: whiter hotspot */   /* v5k: bolder soft hotspot */   /* v5k: bolder soft white-yellow hotspot */\n      cell = mix(cell, vec3(.15,.68,1.), ice);",
    "float h = smoothstep(.06, .34, coF)*(1. - smoothstep(.18, .58, coC))*smoothstep(-.20, .55, gdir);   /* v5l: hot-inward tip (gdir > 0 -> cool outward) */\n      float tail = smoothstep(.05, .75, -gdir)*smoothstep(.04, .22, coF)*(1. - smoothstep(.42, .76, coF));   /* v5l: blue-violet outward tail (darker than hot tip) */\n      cell = mix(vec3(.24,.03,.06), DBD[pi6], smoothstep(0., .24, coF)); cell = mix(cell, DBD[pi6]*.42, smoothstep(.48, .92, coF)*(1. - h));\n      cell = mix(cell, vec3(.98,.44,.08), smoothstep(.18, .55, h)); cell = mix(cell, vec3(.98,.72,.28), smoothstep(.35, .68, h)); cell = mix(cell, vec3(1.,.88,.48), smoothstep(.60, .92, h));   /* v5l: yellow-white hot tips (hue ~35, not cyan) */\n      cell = mix(cell, pi6==3 ? vec3(.14,.16,.76) : vec3(.22,.16,.62), (pi6==3 ? .85 : .55)*tail);")

rep("cell = mix(cell, vec3(1.,.72,.28), 0.350*mr*on*smoothstep(sz, sz + .20, coF));",
    "cell = mix(cell, vec3(1.,.74,.28), %.3f*mr*on*smoothstep(-.35, .40, gdir)*smoothstep(sz, sz + .20, coF));   /* v5l: dark paired bright core biased inward */"%g('BK'))

# Remove dark-phase gap (kills the black-orange-black double outline)
rep("cell *= wb > .5 ? 1. : gap;", "/* v5l: no gap outline on either side of lines (eliminates black-orange-black double outlines) */")

# 4) Structural lines: per-phase colour in bright (orange / ice-cyan / electric-blue), clean dark purple SDL[pi6] in dark
rep("vec3 gm = mix(wb > .5 ? vec3(0.800,0.280,0.050) : vec3(.02,.01,.02), cell, smoothstep(.0, wb > .5 ? 0.022 : 0.018, sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(0.850,0.340,0.060) : (pi6==1 ? vec3(0.450,0.780,0.880) : vec3(0.180,0.560,0.940))) : SDL[pi6]*.45; vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.024 : 0.032, sdm));   /* v5l: per-phase bright lines; single dark-purple lines in dark phases */")

# Cream-ice ridges in bright phases (stronger, brighter near-white crest); zero on dark line centre (prevents double-outline split)
rep("const vec3 SRB[3] = vec3[3](vec3(0.780,0.880,0.860),vec3(0.780,0.880,0.860),vec3(0.780,0.880,0.860));",
    "const vec3 SRB[3] = vec3[3](vec3(0.880,0.960,0.930),vec3(0.820,0.960,1.000),vec3(0.540,0.860,1.000));")
rep("(wb > .5 ? 0.450 : 0.250)*exp(-pow(sdr/SRW[pi6], 2.))",
    "(wb > .5 ? %.3f : %.3f)*exp(-pow(sdr/(wb > .5 ? 0.042 : SRW[pi6]), 2.))"% (g('RW'), g('RDK')))

# 5) Outer ring (rr > .72): full 6-phase palette cycle!
# Bright: n548 orange + cyan/yellow split + tiny white hotspot; n549 ice-white/cyan; n550 electric blue
rep("if (wb > .5) { vec3 hc = mix(vec3(.98,.52,.10), mix(mix(vec3(.12,.48,.92), vec3(.40,.80,1.), smoothstep(.10, .45, coF)), vec3(.98,.55,.12), smoothstep(.985, 1.02, rr)), .900*smoothstep(.04, .22, coF)*(1. - smoothstep(.30, .62, coF)));   /* v5k (from v5j): soft cyan smear */   /* v5k FD: wider between the hot-ring cores (ref) */ hc = mix(hc, vec3(1.,.80,.30), smoothstep(.44, .56, coF)); hc = mix(hc, vec3(1.,1.,.90), smoothstep(.46, .66, coF));   /* v5k: darker fills (yellow later), wider brighter cores to hold bright-phase luma */   /* v5k: ref outer cells: orange rim, cyan accent, yellow, distinct white-yellow core */   /* v5k: less cream */   /* v5k: cyan accent fades out at the disc edge; less cream */   /* v5k: crisp hot-ring cells: orange rim, cyan accent, yellow, white-yellow core */\n        hc = mix(vec3(0.900,0.300,0.060), hc, smoothstep(0., 0.070, sdm));",
    "if (wb > .5) { vec3 hc;\n        if (pi6 == 0) { hc = mix(vec3(.96,.48,.08), mix(vec3(.12,.52,.94), vec3(.36,.84,1.), smoothstep(.10, .45, coF)), .88*smoothstep(.04, .22, coF)*(1. - smoothstep(.34, .64, coF))); hc = mix(hc, mix(vec3(1.,.82,.24), vec3(.28,.82,1.), smoothstep(-.15, .55, gdir)), smoothstep(.38, .58, coF)); hc = mix(hc, vec3(1.,.98,.86), smoothstep(.80, .96, coF)); hc = mix(vec3(.90,.30,.06), hc, smoothstep(0., 0.065, sdm)); }   /* v5l n548: orange rim, cyan-inner / yellow-outer cells, tiny white hotspot */\n        else if (pi6 == 1) { hc = mix(vec3(.55,.84,.92), vec3(.14,.42,.88), .75*smoothstep(.08, .35, coF)*(1. - smoothstep(.48, .78, coF))); hc = mix(hc, vec3(.84,.97,1.), smoothstep(.44, .78, coF)); hc = mix(vec3(.48,.80,.88), hc, smoothstep(0., 0.065, sdm)); }   /* v5l n549: ice-white/cyan outer ring */\n        else { hc = mix(vec3(.24,.60,.94), vec3(.06,.24,.78), .75*smoothstep(.08, .35, coF)*(1. - smoothstep(.48, .78, coF))); hc = mix(hc, vec3(.48,.82,1.), smoothstep(.44, .78, coF)); hc = mix(vec3(.16,.50,.88), hc, smoothstep(0., 0.065, sdm)); }   /* v5l n550: bright electric blue outer ring */")

# Dark outer ring (r > .78): n551 deep navy (24,5,120), n552 dark red (103,14,25), n553 red (157,38,15)
rep("else { vec3 hd = mix(vec3(.70,.18,.06), vec3(1.,.62,.20), smoothstep(.15, .90, coF))*mix(.35, 1., gl); gm = mix(gm, hd, 0.600*smoothstep(.64, .74, rr)*(1. - smoothstep(.84, .92, rr))); gm = mix(gm, vec3(.42,.05,.07)*mix(1., .5, smoothstep(.90, 1., rr))*mix(.3, 1., gl), smoothstep(.84, .92, rr)); gm *= mix(1., 0.300, smoothstep(.88, 1., rr)); }",
    "else { vec3 hd = mix(vec3(.70,.16,.05), vec3(1.,.74,.26), smoothstep(.15, .85, coF)*smoothstep(-.2, .6, gdir))*mix(.40, 1., gl); gm = mix(gm, hd, 0.550*smoothstep(.64, .74, rr)*(1. - smoothstep(.82, .90, rr))); vec3 drc = pi6==3 ? vec3(.094,.020,.471) : (pi6==4 ? vec3(.404,.055,.098) : vec3(.616,.149,.059)); gm = mix(gm, drc*mix(.60, 1.30, gl*smoothstep(.1, .8, coF)), smoothstep(.76, .84, rr)); }   /* v5l: dark outer ring cycles deep navy -> dark red -> red */")

# 6) APF / SPG & textured per-phase outer ring finish (r/D .88..1.0)
rep("const float APF[6] = float[6](1.450,1.320,1.000,0.430,0.760,0.950)","const float APF[6] = float[6](%s)"%F(g('APF')))
rep("const float SPG[6] = float[6](0.990,0.840,0.733,1.032,1.224,1.321);","const float SPG[6] = float[6](%s);"%F(g('SPG')))
rep("if (wb > .5) gm = mix(gm, vec3(.97,.58,.16), 0.080*smoothstep(.90, .96, r/D)); if (wb > .5) gm = mix(gm, mix(vec3(.90,.30,.06), vec3(1.,.80,.30), smoothstep(.30, .80, coF)), 1.000*smoothstep(.94, .985, r/D));",
    "{ const vec3 RT[6] = vec3[6](vec3(1.120,.790,.300),vec3(.700,1.020,1.080),vec3(.420,.860,1.200),vec3(.070,.015,.840),vec3(.410,.045,.095),vec3(.590,.135,.050)); float celltex = mix(.78, 1.45, smoothstep(.05, .85, coF)); gm = mix(gm, min(RT[pi6]*celltex, vec3(1.)), %.3f*smoothstep(.83, .89, r/D)); }   /* v5l: textured per-phase outer ring to ref RGB (no flat wash, no orange override on blue/navy phases) */"%g('RTW'))

s=s.replace("v5k",OUTV)
open(A+'visual.%s.js'%OUTV,'w').write(s); print('ok',OUTV)
