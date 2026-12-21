import runpy, sys
P = runpy.run_path('v5q-tools/v5q-params.py')
g = lambda k: P[k]
F = lambda a: ','.join('%.3f'%x for x in a)

s = open('visual.v5p.js').read()
def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:140], file=sys.stderr); sys.exit(1)
    s = s.replace(a, b, 1)

s = s.replace('v5p:', 'v5q:')

# 1. Deeper pure electric royal-blue BBD for n549/n550 (n549 L~72 sat~.86, disc sat>.6 ~58-60%, n550 L~55) + rich scarlet DBD
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.100,0.420,0.980),vec3(0.015,0.160,1.000),vec3(0.012,0.120,0.940),vec3(0.100,0.420,0.980),vec3(0.015,0.160,1.000),vec3(0.012,0.120,0.940)); const vec3 DBD[6] = vec3[6](vec3(0.950,0.220,0.010),vec3(0.950,0.220,0.010),vec3(0.950,0.220,0.010),vec3(0.950,0.220,0.010),vec3(1.000,0.310,0.010),vec3(1.000,0.380,0.015));",
    "const vec3 BBD[6] = vec3[6](vec3(0.080,0.380,1.020),vec3(0.002,0.095,1.220),vec3(0.002,0.075,1.120),vec3(0.080,0.380,1.020),vec3(0.002,0.095,1.220),vec3(0.002,0.075,1.120)); const vec3 DBD[6] = vec3[6](vec3(0.980,0.230,0.010),vec3(0.980,0.230,0.010),vec3(0.980,0.230,0.010),vec3(0.980,0.230,0.010),vec3(1.040,0.330,0.010),vec3(1.050,0.400,0.015));"
)

# 2. Remove harsh dead-black squares & specks inside bright cells -> soft glowing electric cyan/cobalt domes
rep(
    "cell = mix(cell, mix(vec3(.04,.02,.03), vec3(.36,.05,.06), h3), 1.000*mr*on*mix(.6, 1., h3)*smoothstep(sz, sz + .20, c));",
    "cell = mix(cell, mix(vec3(.01,.04,.46), vec3(.12,.05,.24), h3), 0.240*mr*on*mix(.6, 1., h3)*smoothstep(sz, sz + .26, c));"
)
rep(
    "cell = mix(cell, vec3(.05,.02,.05), 0.850*mr*step(.35, h2)*spk);",
    "cell = mix(cell, vec3(.02,.06,.38), 0.140*mr*step(.35, h2)*spk);"
)

# 3. Pillowy glowing bright cells (deep royal-blue cores on n549/n550, vivid cyan/cobalt + warm gold on n548)
rep(
    "{ vec3 e0 = pi6==0 ? vec3(1.08,.48,.06) : (pi6==1 ? vec3(.66,.96,1.06) : vec3(.26,.82,1.06)); vec3 e1 = pi6==0 ? vec3(1.08,.82,.24) : (pi6==1 ? vec3(.14,.76,1.00) : vec3(.06,.54,1.00)); vec3 e2 = pi6==0 ? vec3(.06,.82,1.00) : (pi6==1 ? vec3(.02,.26,1.00) : vec3(.02,.16,.96)); cell = mix(e0, e1, smoothstep(0., .13, c)); cell = mix(cell, e2, smoothstep(.12, .25, c)); cell = mix(cell, BBD[pi6], smoothstep(.23, .39, c)); cell = mix(cell, pi6==0 ? vec3(.06,.22,.92) : vec3(.01,.08,.82), 0.680*smoothstep(.42, .76, c)); }",
    "{ vec3 e0 = pi6==0 ? vec3(1.12,.52,.08) : (pi6==1 ? vec3(.62,.95,1.08) : vec3(.26,.80,1.08)); vec3 e1 = pi6==0 ? vec3(1.08,.82,.26) : (pi6==1 ? vec3(.05,.52,1.08) : vec3(.03,.34,1.04)); vec3 e2 = pi6==0 ? vec3(.04,.78,1.02) : (pi6==1 ? vec3(.004,.12,1.10) : vec3(.003,.08,1.04)); cell = mix(e0, e1, smoothstep(0., .15, c)); cell = mix(cell, e2, smoothstep(.13, .28, c)); cell = mix(cell, BBD[pi6], smoothstep(.23, .40, c)); cell = mix(cell, pi6==0 ? vec3(.04,.16,.94) : vec3(.001,.030,1.06), 0.760*smoothstep(.40, .78, c)); }"
)

# 4. Dark phases: pillowy scarlet fire domes (sat .83-.88) + warmer yellow-white hotspots (L 155-188, dark any==255 ~14%) + wider localized cool-blue/cyan outer crescent (~29/23/23%)
j0 = s.index("      float h = exp(-pow")
j1 = s.index("\n    /* v5q: no gap outline", j0)
s = s[:j0] + (
    "      float h = exp(-pow((coF - .45)/.38, 2.))*smoothstep(-.04, .58, gdir)*smoothstep(.02, .14, sdm);   /* v5q: pillowy golden-yellow-white dome */\n"
    "      float tail = smoothstep(.12, .50, -gdir)*smoothstep(.00, .10, coF)*(1. - smoothstep(.28, .50, coF));   /* v5q: wider localized cool blue-violet/cyan outer crescent */\n"
    "      cell = mix(vec3(.44,.07,.03), DBD[pi6], smoothstep(0., .28, coF)); cell = mix(cell, vec3(1.,.46,.06), 0.36*smoothstep(.50, .94, coF));\n"
    "      cell = mix(cell, vec3(1.,.72,.22), smoothstep(.04, .30, h)); cell = mix(cell, vec3(1.14,.94,.48), smoothstep(.20, .54, h)); cell = mix(cell, vec3(1.52,1.34,.92), smoothstep(.44, .82, h));\n"
    "      vec3 cacc = pi6==3 ? mix(vec3(.02,.12,1.12), vec3(.14,.80,1.12), smoothstep(.28, .72, -gdir)) : mix(vec3(.04,.18,1.12), vec3(.16,.84,1.12), smoothstep(.30, .74, -gdir));\n"
    "      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.98)*tail);\n"
    "      { float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(0.400, h1), sz = mix(.44, .72, h2); cell = mix(cell, vec3(1.,.76,.28), 0.450*mr*on*smoothstep(-.20, .48, gdir)*smoothstep(sz, sz + .26, coF)); } }"
) + s[j1:]

# 5. Soft pillowy procedural glow (LapVar ~2600, in-cell std ~40) + cream-white bright ridge spines (NW ~10%, n550 NW ~5%, any==255 ~15%)
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.000,0.520,0.060) : (pi6==1 ? vec3(0.550,0.940,1.000) : vec3(0.220,0.760,1.000))) : mix(SDL[pi6]*.68, vec3(0.050,0.220,1.020), smoothstep(.12, .56, -gdir)); vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.068 : 0.098, sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.080,0.580,0.100) : (pi6==1 ? vec3(0.560,0.950,1.040) : vec3(0.240,0.780,1.060))) : mix(SDL[pi6]*(pi6==3 ? 0.50 : 0.72), vec3(0.040,0.220,1.040), smoothstep(.10, .52, -gdir)); vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.096 : (pi6==3 ? 0.110 : 0.128), sdm));"
)
rep(
    "const vec3 SRB[3] = vec3[3](vec3(1.140,0.760,0.360),vec3(0.760,0.990,1.080),vec3(0.460,0.900,1.080));",
    "const vec3 SRB[3] = vec3[3](vec3(1.160,0.840,0.440),vec3(0.780,0.990,1.080),vec3(0.560,0.940,1.120));"
)
rep(
    "gm = mix(gm, srg*mix(1.15, 2.220, exp(-pow(sdr/0.042, 2.))), (wb > .5 ? 0.950 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.060 : SRW[pi6]), 2.)));",
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.16,1.08,0.88) : (pi6==1 ? vec3(1.04,1.10,1.16) : vec3(0.88,1.06,1.18)), exp(-pow(sdr/0.020, 2.))) : srg; gm = mix(gm, srgc*mix(1.06, %.3f, exp(-pow(sdr/0.050, 2.))), (wb > .5 ? %.3f : 0.000)*exp(-pow(sdr/(wb > .5 ? %.3f : SRW[pi6]), 2.)));" % (g('RPK_B'), g('RS_B'), g('RW_B'))
)

# 6. Outer ring: warm n548 R ~212 (ring MAE ~14-15) + crisp r=.90 (>=33) + n551 royal-blue rim (24,15,116)
rep(
    "if (pi6 == 0) { hc = mix(vec3(.98,.44,.04), mix(vec3(.12,.64,.96), vec3(.26,.84,.96), smoothstep(.08, .42, coF)), .65*smoothstep(.04, .18, coF)*(1. - smoothstep(.34, .60, coF))*(1. - .82*smoothstep(.84, .94, rr))); hc = mix(hc, mix(vec3(1.,.82,.14), vec3(.20,.82,.96), smoothstep(-.05, .60, gdir)*(1. - .88*smoothstep(.84, .94, rr))), smoothstep(.30, .58, coF)); hc = mix(hc, vec3(1.,.96,.72), smoothstep(.78, .96, coF)); hc = mix(vec3(.12,.01,.00), hc, smoothstep(.0, .078, sdm)); hc = mix(hc, vec3(1.,.84,.24), .78*exp(-pow(sdm/.028, 2.))); }",
    "if (pi6 == 0) { hc = mix(vec3(1.42,.66,.06), mix(vec3(.08,.56,.96), vec3(.22,.80,.96), smoothstep(.08, .42, coF)), .64*smoothstep(.04, .18, coF)*(1. - smoothstep(.34, .60, coF))*(1. - .82*smoothstep(.85, .94, rr))); hc = mix(hc, mix(vec3(1.44,1.02,.24), vec3(.16,.76,.96), smoothstep(-.05, .60, gdir)*(1. - .86*smoothstep(.85, .94, rr))), smoothstep(.30, .58, coF)); hc = mix(hc, vec3(1.46,1.24,.74), smoothstep(.74, .94, coF)); hc = mix(vec3(.05,.01,.00), hc, smoothstep(.0, .094, sdm)); hc = mix(hc, vec3(1.38,1.02,.28), .82*exp(-pow(sdm/.030, 2.))); }"
)
rep(
    "else if (pi6 == 1) { hc = mix(vec3(.06,.22,.86), vec3(.48,.92,1.), smoothstep(.04, .30, coF)*(1. - smoothstep(.42, .68, coF))); hc = mix(hc, vec3(.98,1.,1.), smoothstep(.40, .74, coF)); hc = mix(vec3(.94,.99,1.), hc, ed); hc = mix(hc, vec3(1.,1.,1.), .96*exp(-pow(sdm/.042, 2.))); }",
    "else if (pi6 == 1) { hc = mix(vec3(.04,.18,.92), vec3(.48,.92,1.04), smoothstep(.04, .30, coF)*(1. - smoothstep(.42, .68, coF))); hc = mix(hc, vec3(1.06,1.12,1.16), smoothstep(.40, .74, coF)); hc = mix(vec3(1.02,1.08,1.14), hc, ed); hc = mix(hc, vec3(1.14,1.16,1.18), .96*exp(-pow(sdm/.042, 2.))); }"
)
rep(
    "else { hc = mix(vec3(.03,.14,.78), vec3(.28,.76,1.), smoothstep(.04, .34, coF)*(1. - smoothstep(.44, .74, coF))); hc = mix(hc, vec3(.78,.98,1.), smoothstep(.44, .78, coF)); hc = mix(vec3(.48,.88,1.), hc, ed); hc = mix(hc, vec3(.76,.98,1.), .92*exp(-pow(sdm/.042, 2.))); }",
    "else { hc = mix(vec3(.02,.12,.86), vec3(.28,.78,1.08), smoothstep(.04, .34, coF)*(1. - smoothstep(.44, .74, coF))); hc = mix(hc, vec3(.84,1.04,1.14), smoothstep(.44, .78, coF)); hc = mix(vec3(.50,.90,1.10), hc, ed); hc = mix(hc, vec3(.82,1.06,1.16), .92*exp(-pow(sdm/.042, 2.))); }"
)
rep(
    "vec3 dbody = pi6==3 ? vec3(.06,.03,1.52) : (pi6==4 ? vec3(.42,.01,.07) : vec3(.66,.06,.02));\n        vec3 dhot  = pi6==3 ? vec3(.22,.16,1.92) : (pi6==4 ? vec3(.96,.07,.12) : vec3(1.,.24,.04));",
    "vec3 dbody = pi6==3 ? vec3(.03,.01,1.72) : (pi6==4 ? vec3(.44,.01,.07) : vec3(.68,.06,.02));\n        vec3 dhot  = pi6==3 ? vec3(.14,.08,2.14) : (pi6==4 ? vec3(1.00,.08,.12) : vec3(1.04,.26,.04));"
)

# 7. APF & SPG
rep(
    "{ const float APF[6] = float[6](1.920,1.620,1.200,0.400,0.780,0.980);",
    "{ const float APF[6] = float[6](%s);" % F(g('APF'))
)
rep(
    "const float SPG[6] = float[6](0.715,0.604,0.604,0.752,0.908,1.005);",
    "const float SPG[6] = float[6](%s);" % F(g('SPG'))
)

open('visual.v5q.js', 'w').write(s)
print('ok v5q')
