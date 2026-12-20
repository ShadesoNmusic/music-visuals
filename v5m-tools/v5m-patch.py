import runpy, sys
P = runpy.run_path('v5m-tools/v5m-params.py')
g = lambda k: P[k]
F = lambda a: ','.join('%.3f'%x for x in a)

s = open('visual.v5l.js').read()
def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:120], file=sys.stderr); sys.exit(1)
    s = s.replace(a, b, 1)

s = s.replace('v5l:', 'v5m:')

# 1. Bright bodies (deep saturated royal blue for n549/n550) + vivid red-orange dark bodies (X Scour: 164/47/19, 187/75/19, 199/87/25)
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.320,0.470,0.820),vec3(0.100,0.280,0.860),vec3(0.090,0.230,0.820),vec3(0.320,0.470,0.820),vec3(0.100,0.280,0.860),vec3(0.090,0.230,0.820)); const vec3 DBD[6] = vec3[6](vec3(0.640,0.180,0.070),vec3(0.640,0.180,0.070),vec3(0.640,0.180,0.070),vec3(0.640,0.170,0.060),vec3(0.680,0.230,0.060),vec3(0.730,0.280,0.075));",
    "const vec3 BBD[6] = vec3[6](vec3(0.260,0.420,0.840),vec3(0.032,0.135,0.860),vec3(0.022,0.085,0.740),vec3(0.260,0.420,0.840),vec3(0.032,0.135,0.860),vec3(0.022,0.085,0.740)); const vec3 DBD[6] = vec3[6](vec3(0.860,0.240,0.060),vec3(0.860,0.240,0.060),vec3(0.860,0.240,0.060),vec3(0.880,0.240,0.055),vec3(0.950,0.360,0.065),vec3(1.000,0.440,0.085));"
)

# 2. Bright cell ramp: crisp glowing edges + deep saturated royal-blue interiors
rep(
    "{ vec3 e0 = pi6==0 ? vec3(.95,.36,.06) : (pi6==1 ? vec3(.72,.92,.98) : vec3(.24,.66,1.)); vec3 e1 = pi6==0 ? vec3(1.,.82,.22) : (pi6==1 ? vec3(.86,.97,1.) : vec3(.36,.78,1.)); vec3 e2 = pi6==0 ? vec3(.25,.78,1.) : (pi6==1 ? vec3(.38,.80,1.) : vec3(.16,.52,.98)); cell = mix(e0, e1, smoothstep(0., .07, c)); cell = mix(cell, e2, smoothstep(.07, .17, c)); cell = mix(cell, BBD[pi6], smoothstep(.16, .30, c)); cell = mix(cell, vec3(.04,.11,.66), 0.800*smoothstep(.35, .66, c)); }",
    "{ vec3 e0 = pi6==0 ? vec3(.98,.42,.08) : (pi6==1 ? vec3(.94,.99,1.) : vec3(.38,.84,1.)); vec3 e1 = pi6==0 ? vec3(1.,.86,.24) : (pi6==1 ? vec3(.62,.94,1.) : vec3(.20,.68,1.)); vec3 e2 = pi6==0 ? vec3(.14,.76,1.) : (pi6==1 ? vec3(.08,.36,.96) : vec3(.04,.20,.88)); cell = mix(e0, e1, smoothstep(0., .06, c)); cell = mix(cell, e2, smoothstep(.06, .15, c)); cell = mix(cell, BBD[pi6], smoothstep(.14, .27, c)); cell = mix(cell, pi6==0 ? vec3(.02,.08,.62) : vec3(.01,.04,.50), 0.900*smoothstep(.30, .62, c)); }"
)

# 3. Mid-radius bright side: keep n548 yellow-white side, crisp ice-cyan accent on n549/n550
rep(
    "cell = mix(cell, pi6==0 ? vec3(1.,.90,.46) : (pi6==1 ? vec3(.86,.97,1.) : vec3(.45,.82,1.)), 0.850*mr*smoothstep(.05, .70, -gdir)*smoothstep(.10, .28, c)*(1. - smoothstep(.48, .68, c)));",
    "cell = mix(cell, pi6==0 ? vec3(1.,.90,.42) : (pi6==1 ? vec3(.82,.97,1.) : vec3(.38,.84,1.)), (pi6==0 ? 0.850 : 0.450)*mr*smoothstep(.18, .75, -gdir)*smoothstep(.08, .22, c)*(1. - smoothstep(.34, .54, c)));"
)

# 4. Dark phases (n551-553): vivid glowing fire cells + bright yellow-white inward cores (L ~167/180/189, hue 31-37) + strong cool blue-violet/cyan outer tail accents (~25-38% share) + strong paired bright core for lag-3 <= -0.64
rep(
    "      float h = smoothstep(.06, .34, coF)*(1. - smoothstep(.18, .58, coC))*smoothstep(-.20, .55, gdir);   /* v5m: hot-inward tip (gdir > 0 -> cool outward) */\n      float tail = smoothstep(.05, .75, -gdir)*smoothstep(.04, .22, coF)*(1. - smoothstep(.42, .76, coF));   /* v5m: blue-violet outward tail (darker than hot tip) */\n      cell = mix(vec3(.24,.03,.06), DBD[pi6], smoothstep(0., .24, coF)); cell = mix(cell, DBD[pi6]*.42, smoothstep(.48, .92, coF)*(1. - h));\n      cell = mix(cell, vec3(.98,.44,.08), smoothstep(.18, .55, h)); cell = mix(cell, vec3(.98,.72,.28), smoothstep(.35, .68, h)); cell = mix(cell, vec3(1.,.88,.48), smoothstep(.60, .92, h));   /* v5m: yellow-white hot tips (hue ~35, not cyan) */\n      cell = mix(cell, pi6==3 ? vec3(.14,.16,.76) : vec3(.22,.16,.62), (pi6==3 ? .85 : .55)*tail);\n      { float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(0.400, h1), sz = mix(.48, .76, h2); cell = mix(cell, vec3(1.,.74,.28), 0.480*mr*on*smoothstep(-.35, .40, gdir)*smoothstep(sz, sz + .20, coF));   /* v5m: dark paired bright core biased inward */ }",
    "      float h = exp(-pow((coF - .32)/.36, 2.))*smoothstep(-.32, .52, gdir)*smoothstep(.00, .10, sdm);   /* v5m: soft glowing fire cell core (inward) */\n      float tail = smoothstep(-.12, .50, -gdir)*smoothstep(.01, .18, coF)*(1. - smoothstep(.52, .90, coF));   /* v5m: cool blue-violet/cyan outer tail accent */\n      cell = mix(vec3(.24,.03,.05), DBD[pi6], smoothstep(0., .22, coF)); cell = mix(cell, vec3(1.,.78,.32), 0.55*smoothstep(.50, .92, coF));\n      cell = mix(cell, vec3(1.,.50,.08), smoothstep(.10, .42, h)); cell = mix(cell, vec3(1.,.80,.26), smoothstep(.30, .64, h)); cell = mix(cell, vec3(1.,.98,.74), smoothstep(.56, .88, h));   /* v5m: glowing yellow-white fire core */\n      vec3 cacc = pi6==3 ? mix(vec3(.04,.10,.94), vec3(.16,.68,1.), smoothstep(.30, .78, -gdir)) : mix(vec3(.06,.16,.94), vec3(.20,.74,1.), smoothstep(.34, .80, -gdir));\n      cell = mix(cell, cacc, (pi6==3 ? 1.00 : %.3f)*tail);\n      { float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(0.400, h1), sz = mix(.44, .72, h2); cell = mix(cell, vec3(1.,.86,.44), 0.820*mr*on*smoothstep(-.40, .35, gdir)*smoothstep(sz, sz + .20, coF));   /* v5m: stronger paired bright core -> lag-3 <= -0.64 */ }" % g('CT_D')
)

# 5. Bright ridges: glowing cream-ice (177,201,196) on n548, near-white ice on n549, glowing sky-cyan on n550 (width ~3.6 px, peak L ~245, near-white ~10%)
rep(
    "    const vec3 SRB[3] = vec3[3](vec3(0.880,0.960,0.930),vec3(0.820,0.960,1.000),vec3(0.540,0.860,1.000));   /* v5m: cream-ice ridges (177,201,196) */ vec3 srg = wb > .5 ? SRB[min(pi6, 2)] : SRG[pi6];   /* v5m: orange bright ridges (no grey-brown lines) */\n    gm = mix(gm, min(srg*mix(1., 1.200, exp(-pow(sdr/(.5*SRW[pi6]), 2.))), vec3(1.)), (wb > .5 ? 0.620 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.042 : SRW[pi6]), 2.)));",
    "    const vec3 SRB[3] = vec3[3](vec3(0.920,0.960,0.880),vec3(0.960,0.995,1.000),vec3(0.580,0.920,1.000));   /* v5m: glowing cream-ice / near-white / sky-cyan ridges */ vec3 srg = wb > .5 ? SRB[min(pi6, 2)] : SRG[pi6];\n    gm = mix(gm, min(srg*mix(1., 1.320, exp(-pow(sdr/(.45*SRW[pi6]), 2.))), vec3(1.)), (wb > .5 ? %.3f : 0.000)*exp(-pow(sdr/(wb > .5 ? %.3f : SRW[pi6]), 2.)));" % (g('RS_B'), g('RW_B'))
)

# 6. Outer cells (rr .74..1.0): FULL SCALLOPED ROSETTE CELLS ALL THE WAY TO r=1.0, tuned to exact ref ring RGB (MAE < 15) + angular std >= 32/35/24!
i0 = s.index("      if (wb > .5) { vec3 hc;")
i1 = s.index("\n      float an = atan(uv.y, uv.x);", i0)
s = s[:i0] + (
    "      if (wb > .5) { vec3 hc;\n"
    "        float ed = smoothstep(.0, .048, sdm);\n"
    "        if (pi6 == 0) { hc = mix(vec3(.98,.44,.04), mix(vec3(.12,.64,.96), vec3(.26,.84,.96), smoothstep(.08, .42, coF)), .65*smoothstep(.04, .18, coF)*(1. - smoothstep(.34, .60, coF))*(1. - .82*smoothstep(.84, .94, rr))); hc = mix(hc, mix(vec3(1.,.82,.14), vec3(.20,.82,.96), smoothstep(-.05, .60, gdir)*(1. - .88*smoothstep(.84, .94, rr))), smoothstep(.30, .58, coF)); hc = mix(hc, vec3(1.,.96,.72), smoothstep(.78, .96, coF)); hc = mix(vec3(.96,.38,.03), hc, ed); hc = mix(hc, vec3(1.,.74,.16), .62*exp(-pow(sdm/.030, 2.))); }   /* v5m n548: crisp orange-gold scalloped outer cells (219,163,79) */\n"
    "        else if (pi6 == 1) { hc = mix(vec3(.06,.22,.86), vec3(.48,.92,1.), smoothstep(.04, .30, coF)*(1. - smoothstep(.42, .68, coF))); hc = mix(hc, vec3(.98,1.,1.), smoothstep(.40, .74, coF)); hc = mix(vec3(.94,.99,1.), hc, ed); hc = mix(hc, vec3(1.,1.,1.), .96*exp(-pow(sdm/.042, 2.))); }   /* v5m n549: glowing ice-white ridges over deep royal-blue outer cells (139,202,215) */\n"
    "        else { hc = mix(vec3(.03,.14,.78), vec3(.28,.76,1.), smoothstep(.04, .34, coF)*(1. - smoothstep(.44, .74, coF))); hc = mix(hc, vec3(.78,.98,1.), smoothstep(.44, .78, coF)); hc = mix(vec3(.48,.88,1.), hc, ed); hc = mix(hc, vec3(.76,.98,1.), .92*exp(-pow(sdm/.042, 2.))); }   /* v5m n550: glowing electric-blue ridges over deep cobalt outer cells (76,158,226) */\n"
    "        gm = mix(gm, hc, smoothstep(0.740, 0.840, rr)); }\n"
    "      else { float ed = smoothstep(.0, .048, sdm); float hcell = exp(-pow((coF - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);\n"
    "        vec3 dbody = pi6==3 ? vec3(.01,.00,.68) : (pi6==4 ? vec3(.42,.01,.07) : vec3(.66,.06,.02));\n"
    "        vec3 dhot  = pi6==3 ? vec3(.14,.02,1.00) : (pi6==4 ? vec3(.96,.07,.12) : vec3(1.,.24,.04));\n"
    "        vec3 dline = pi6==3 ? vec3(.00,.00,.16) : (pi6==4 ? vec3(.06,.00,.02) : vec3(.12,.01,.01));\n"
    "        vec3 hd = mix(dbody*.72, dhot*1.12, .95*hcell + .22*smoothstep(.20, .78, coF));\n"
    "        if (pi6 == 3) hd = mix(hd, vec3(.10,.04,.94), .35*smoothstep(.08, .65, -gdir)*smoothstep(.05, .28, coF));\n"
    "        hd = mix(dline, hd, ed);\n"
    "        gm = mix(gm, hd, smoothstep(.76, .85, rr)); }"
) + s[i1:]

# 7. APF + SPG + kill flat RT border overlay
rep(
    "{ const float APF[6] = float[6](1.580,1.120,0.800,0.430,0.760,0.950);",
    "{ const float APF[6] = float[6](%s);" % F(g('APF'))
)
rep(
    "gm = min(gm*SPG[pi6], vec3(1.)); { const vec3 RT[6] = vec3[6](vec3(1.120,.790,.300),vec3(.700,1.020,1.080),vec3(.420,.860,1.200),vec3(.070,.015,.840),vec3(.410,.045,.095),vec3(.590,.135,.050)); float celltex = mix(.78, 1.45, smoothstep(.05, .85, coF)); gm = mix(gm, min(RT[pi6]*celltex, vec3(1.)), 0.780*smoothstep(.83, .89, r/D)); }",
    "gm = min(gm*SPG[pi6], vec3(1.));   /* v5m: flat RT overlay removed — scalloped outer cells carry the 6-frame RGB cycle */"
)
rep(
    "const float SPG[6] = float[6](0.900,0.690,0.740,1.045,1.315,1.435);",
    "const float SPG[6] = float[6](%s);" % F(g('SPG'))
)

rep('SDL[pi6]*.45', 'SDL[pi6]*.28')
open('visual.v5m.js', 'w').write(s)
print('ok v5m')
