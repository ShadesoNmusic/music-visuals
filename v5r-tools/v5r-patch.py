import runpy, sys
P = runpy.run_path('v5r-tools/v5r-params.py')
g = lambda k: P[k]
F = lambda a: ','.join('%.3f'%x for x in a)

s = open('visual.v5q.js').read()
def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:140], file=sys.stderr); sys.exit(1)
    s = s.replace(a, b, 1)

s = s.replace('v5q:', 'v5r:')

# 1. Deeper pure royal-blue BBD[1..2] + richer scarlet DBD
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.080,0.380,1.020),vec3(0.002,0.095,1.220),vec3(0.002,0.075,1.120),vec3(0.080,0.380,1.020),vec3(0.002,0.095,1.220),vec3(0.002,0.075,1.120)); const vec3 DBD[6] = vec3[6](vec3(0.980,0.230,0.010),vec3(0.980,0.230,0.010),vec3(0.980,0.230,0.010),vec3(0.980,0.230,0.010),vec3(1.040,0.330,0.010),vec3(1.050,0.400,0.015));",
    "const vec3 BBD[6] = vec3[6](vec3(0.060,0.360,1.040),vec3(0.001,0.075,1.280),vec3(0.001,0.060,1.180),vec3(0.060,0.360,1.040),vec3(0.001,0.075,1.280),vec3(0.001,0.060,1.180)); const vec3 DBD[6] = vec3[6](vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.080,0.320,0.008),vec3(1.080,0.380,0.010));"
)

# 2. Broader, pillowy bright cell dome-to-ridge gradient (LapVar ~2630, fiery tangerine n548 edge, deep royal-blue n549/550)
rep(
    "{ vec3 e0 = pi6==0 ? vec3(1.12,.52,.08) : (pi6==1 ? vec3(.62,.95,1.08) : vec3(.26,.80,1.08)); vec3 e1 = pi6==0 ? vec3(1.08,.82,.26) : (pi6==1 ? vec3(.05,.52,1.08) : vec3(.03,.34,1.04)); vec3 e2 = pi6==0 ? vec3(.04,.78,1.02) : (pi6==1 ? vec3(.004,.12,1.10) : vec3(.003,.08,1.04)); cell = mix(e0, e1, smoothstep(0., .15, c)); cell = mix(cell, e2, smoothstep(.13, .28, c)); cell = mix(cell, BBD[pi6], smoothstep(.23, .40, c)); cell = mix(cell, pi6==0 ? vec3(.04,.16,.94) : vec3(.001,.030,1.06), 0.760*smoothstep(.40, .78, c)); }",
    "{ vec3 e0 = pi6==0 ? vec3(1.22,.46,.04) : (pi6==1 ? vec3(.58,.92,1.08) : vec3(.24,.78,1.08)); vec3 e1 = pi6==0 ? vec3(1.12,.72,.16) : (pi6==1 ? vec3(.02,.40,1.12) : vec3(.015,.26,1.08)); vec3 e2 = pi6==0 ? vec3(.04,.76,1.02) : (pi6==1 ? vec3(.001,.08,1.16) : vec3(.001,.05,1.10)); cell = mix(e0, e1, smoothstep(0., .19, c)); cell = mix(cell, e2, smoothstep(.14, .34, c)); cell = mix(cell, BBD[pi6], smoothstep(.25, .48, c)); cell = mix(cell, pi6==0 ? vec3(.04,.16,.96) : vec3(.001,.020,1.10), 0.780*smoothstep(.44, .84, c)); }"
)

# 3. Dark phases: pillowy glow + outer-crescent tail (bv_cyan ~22-26% + scarlet sat ~.80) + hot cores ~145-182 + dark any==255 ~14%
rep(
    "float h = exp(-pow((coF - .45)/.38, 2.))*smoothstep(-.04, .58, gdir)*smoothstep(.02, .14, sdm);   /* v5r: pillowy golden-yellow-white dome */\n"
    "      float tail = smoothstep(.12, .50, -gdir)*smoothstep(.00, .10, coF)*(1. - smoothstep(.28, .50, coF));   /* v5r: wider localized cool blue-violet/cyan outer crescent */\n"
    "      cell = mix(vec3(.44,.07,.03), DBD[pi6], smoothstep(0., .28, coF)); cell = mix(cell, vec3(1.,.46,.06), 0.36*smoothstep(.50, .94, coF));\n"
    "      cell = mix(cell, vec3(1.,.72,.22), smoothstep(.04, .30, h)); cell = mix(cell, vec3(1.14,.94,.48), smoothstep(.20, .54, h)); cell = mix(cell, vec3(1.52,1.34,.92), smoothstep(.44, .82, h));\n"
    "      vec3 cacc = pi6==3 ? mix(vec3(.02,.12,1.12), vec3(.14,.80,1.12), smoothstep(.28, .72, -gdir)) : mix(vec3(.04,.18,1.12), vec3(.16,.84,1.12), smoothstep(.30, .74, -gdir));",
    "float h = exp(-pow((coF - .46)/.42, 2.))*smoothstep(-.06, .60, gdir)*smoothstep(.02, .17, sdm);   /* v5r: soft pillowy golden-white dome */\n"
    "      float tail = smoothstep(.12, .48, -gdir)*smoothstep(.00, .08, coF)*(1. - smoothstep(.18, .33, coF));   /* v5r: outer-crescent blue-violet/cyan preserving scarlet body sat */\n"
    "      cell = mix(vec3(.46,.07,.02), DBD[pi6], smoothstep(0., .32, coF)); cell = mix(cell, vec3(1.,.46,.05), 0.34*smoothstep(.52, .96, coF));\n"
    "      cell = mix(cell, vec3(1.,.70,.20), smoothstep(.04, .34, h)); cell = mix(cell, vec3(1.12,.92,.46), smoothstep(.22, .58, h)); cell = mix(cell, vec3(1.42,1.26,.86), smoothstep(.46, .84, h));\n"
    "      vec3 cacc = pi6==3 ? mix(vec3(.02,.12,1.18), vec3(.14,.82,1.18), smoothstep(.26, .70, -gdir)) : mix(vec3(.04,.18,1.18), vec3(.16,.86,1.18), smoothstep(.28, .72, -gdir));"
)

# 4. Wide pillowy procedural dome-to-ridge glow (LapVar ~2630, in-cell std ~40.5, bright NW ~11% incl n550 ~5%, fiery tangerine n548, crisp dark rot0)
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.080,0.580,0.100) : (pi6==1 ? vec3(0.560,0.950,1.040) : vec3(0.240,0.780,1.060))) : mix(SDL[pi6]*(pi6==3 ? 0.50 : 0.72), vec3(0.040,0.220,1.040), smoothstep(.10, .52, -gdir)); vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.096 : (pi6==3 ? 0.110 : 0.128), sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.180,0.500,0.060) : (pi6==1 ? vec3(0.560,0.950,1.040) : vec3(0.240,0.780,1.060))) : mix(SDL[pi6]*(pi6==3 ? 0.50 : 0.72), vec3(0.040,0.220,1.080), smoothstep(.12, .52, -gdir)); vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.148 : (pi6==3 ? 0.130 : 0.146), sdm));"
)
rep(
    "const vec3 SRB[3] = vec3[3](vec3(1.160,0.840,0.440),vec3(0.780,0.990,1.080),vec3(0.560,0.940,1.120));",
    "const vec3 SRB[3] = vec3[3](vec3(1.240,0.720,0.240),vec3(0.780,0.985,1.080),vec3(0.620,0.960,1.140));"
)
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.16,1.08,0.88) : (pi6==1 ? vec3(1.04,1.10,1.16) : vec3(0.88,1.06,1.18)), exp(-pow(sdr/0.020, 2.))) : srg; gm = mix(gm, srgc*mix(1.06, 1.920, exp(-pow(sdr/0.050, 2.))), (wb > .5 ? 0.880 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.068 : SRW[pi6]), 2.)));",
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.22,1.04,0.82) : (pi6==1 ? vec3(1.04,1.10,1.16) : vec3(0.96,1.10,1.22)), exp(-pow(sdr/0.052, 2.))) : srg; gm = mix(gm, srgc*mix(1.04, %.3f, exp(-pow(sdr/0.070, 2.))), (wb > .5 ? %.3f : 0.000)*exp(-pow(sdr/(wb > .5 ? %.3f : SRW[pi6]), 2.)));" % (g('RPK_B'), g('RS_B'), g('RW_B'))
)

# 5. Warm fiery tangerine n548 outer rim (ring MAE <=15) + crisp r=.90 (>=32.5) + deeper n551 royal-blue rim (B ~116)
rep(
    "if (pi6 == 0) { hc = mix(vec3(1.42,.66,.06), mix(vec3(.08,.56,.96), vec3(.22,.80,.96), smoothstep(.08, .42, coF)), .64*smoothstep(.04, .18, coF)*(1. - smoothstep(.34, .60, coF))*(1. - .82*smoothstep(.85, .94, rr))); hc = mix(hc, mix(vec3(1.44,1.02,.24), vec3(.16,.76,.96), smoothstep(-.05, .60, gdir)*(1. - .86*smoothstep(.85, .94, rr))), smoothstep(.30, .58, coF)); hc = mix(hc, vec3(1.46,1.24,.74), smoothstep(.74, .94, coF)); hc = mix(vec3(.05,.01,.00), hc, smoothstep(.0, .094, sdm)); hc = mix(hc, vec3(1.38,1.02,.28), .82*exp(-pow(sdm/.030, 2.))); }",
    "if (pi6 == 0) { hc = mix(vec3(1.62,.58,.03), mix(vec3(.04,.50,.96), vec3(.18,.76,.96), smoothstep(.08, .42, coF)), .70*smoothstep(.04, .18, coF)*(1. - smoothstep(.34, .60, coF))*(1. - .70*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.58,.88,.14), vec3(.12,.72,.96), smoothstep(-.05, .60, gdir)*(1. - .76*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coF)); hc = mix(hc, vec3(1.50,1.12,.48), smoothstep(.74, .94, coF)); hc = mix(vec3(.03,.01,.00), hc, smoothstep(.0, .092, sdm)); hc = mix(hc, vec3(1.50,.84,.16), .84*exp(-pow(sdm/.028, 2.))); }"
)
rep(
    "vec3 dbody = pi6==3 ? vec3(.03,.01,1.72) : (pi6==4 ? vec3(.44,.01,.07) : vec3(.68,.06,.02));\n        vec3 dhot  = pi6==3 ? vec3(.14,.08,2.14) : (pi6==4 ? vec3(1.00,.08,.12) : vec3(1.04,.26,.04));",
    "vec3 dbody = pi6==3 ? vec3(.03,.01,1.94) : (pi6==4 ? vec3(.48,.01,.07) : vec3(.74,.06,.02));\n        vec3 dhot  = pi6==3 ? vec3(.14,.08,2.32) : (pi6==4 ? vec3(1.06,.08,.12) : vec3(1.10,.28,.04));"
)

# 6. APF & SPG exact calibration
rep(
    "{ const float APF[6] = float[6](1.940,1.660,1.240,0.390,0.790,0.990);",
    "{ const float APF[6] = float[6](%s);" % F(g('APF'))
)
rep(
    "const float SPG[6] = float[6](0.665,0.610,0.560,0.725,0.895,0.985);",
    "const float SPG[6] = float[6](%s);" % F(g('SPG'))
)

open('visual.v5r.js', 'w').write(s)
print('ok v5r')
