import runpy, sys
P = runpy.run_path('v5s-tools/v5s-params.py')
g = lambda k: P[k]
F = lambda a: ','.join('%.3f'%x for x in a)

s = open('visual.v5r.js').read()
def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:140], file=sys.stderr); sys.exit(1)
    s = s.replace(a, b, 1)

s = s.replace('v5r:', 'v5s:')

# 1. Deeper n549 BBD[1] (sat>.6 ~57%) & balanced DBD[5].r (dark any==255 ~14.0%, n553 disc luma 110)
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.060,0.360,1.040),vec3(0.001,0.075,1.280),vec3(0.001,0.060,1.180),vec3(0.060,0.360,1.040),vec3(0.001,0.075,1.280),vec3(0.001,0.060,1.180)); const vec3 DBD[6] = vec3[6](vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.080,0.320,0.008),vec3(1.080,0.380,0.010));",
    "const vec3 BBD[6] = vec3[6](vec3(0.060,0.360,1.040),vec3(0.001,0.050,1.340),vec3(0.001,0.055,1.200),vec3(0.060,0.360,1.040),vec3(0.001,0.050,1.340),vec3(0.001,0.055,1.200)); const vec3 DBD[6] = vec3[6](vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.060,0.320,0.008),vec3(1.000,0.360,0.010));"
)

# 2. Deepen n549 royal-blue interior while keeping bright dome glow soft (LapVar ~2680)
rep(
    "{ vec3 e0 = pi6==0 ? vec3(1.22,.46,.04) : (pi6==1 ? vec3(.58,.92,1.08) : vec3(.24,.78,1.08)); vec3 e1 = pi6==0 ? vec3(1.12,.72,.16) : (pi6==1 ? vec3(.02,.40,1.12) : vec3(.015,.26,1.08)); vec3 e2 = pi6==0 ? vec3(.04,.76,1.02) : (pi6==1 ? vec3(.001,.08,1.16) : vec3(.001,.05,1.10)); cell = mix(e0, e1, smoothstep(0., .19, c)); cell = mix(cell, e2, smoothstep(.14, .34, c)); cell = mix(cell, BBD[pi6], smoothstep(.25, .48, c)); cell = mix(cell, pi6==0 ? vec3(.04,.16,.96) : vec3(.001,.020,1.10), 0.780*smoothstep(.44, .84, c)); }",
    "{ vec3 e0 = pi6==0 ? vec3(1.22,.46,.04) : (pi6==1 ? vec3(.16,.70,1.16) : vec3(.16,.70,1.12)); vec3 e1 = pi6==0 ? vec3(1.12,.72,.16) : (pi6==1 ? vec3(.006,.22,1.22) : vec3(.008,.20,1.12)); vec3 e2 = pi6==0 ? vec3(.04,.76,1.02) : (pi6==1 ? vec3(.001,.045,1.24) : vec3(.001,.04,1.14)); cell = mix(e0, e1, smoothstep(0., .20, c)); cell = mix(cell, e2, smoothstep(.15, .35, c)); cell = mix(cell, BBD[pi6], smoothstep(.26, .50, c)); cell = mix(cell, pi6==0 ? vec3(.04,.16,.96) : vec3(.001,.014,1.18), 0.820*smoothstep(.44, .86, c)); }"
)

# 3. Dark phases: dark any==255 ~14.0%, scarlet body sat .80-.84, bv_cyan ~27/22/22%, hot cores ~140/170/186
rep(
    "float tail = smoothstep(.12, .48, -gdir)*smoothstep(.00, .08, coF)*(1. - smoothstep(.18, .33, coF));   /* v5s: outer-crescent blue-violet/cyan preserving scarlet body sat */\n"
    "      cell = mix(vec3(.46,.07,.02), DBD[pi6], smoothstep(0., .32, coF)); cell = mix(cell, vec3(1.,.46,.05), 0.34*smoothstep(.52, .96, coF));\n"
    "      cell = mix(cell, vec3(1.,.70,.20), smoothstep(.04, .34, h)); cell = mix(cell, vec3(1.12,.92,.46), smoothstep(.22, .58, h)); cell = mix(cell, vec3(1.42,1.26,.86), smoothstep(.46, .84, h));\n"
    "      vec3 cacc = pi6==3 ? mix(vec3(.02,.12,1.18), vec3(.14,.82,1.18), smoothstep(.26, .70, -gdir)) : mix(vec3(.04,.18,1.18), vec3(.16,.86,1.18), smoothstep(.28, .72, -gdir));",
    "float tail = smoothstep(.10, .44, -gdir)*smoothstep(.00, .08, coF)*(1. - smoothstep(pi6==3 ? .18 : .15, pi6==3 ? .33 : .28, coF));   /* v5s: tight outer-crescent blue-violet/cyan preserving scarlet sat */\n"
    "      cell = mix(vec3(.46,.07,.02), DBD[pi6], smoothstep(0., .32, coF)); cell = mix(cell, pi6==5 ? vec3(.96,.45,.05) : vec3(1.,.46,.05), 0.34*smoothstep(.52, .96, coF));\n"
    "      cell = mix(cell, vec3(1.,.70,.20), smoothstep(.04, .34, h)); cell = mix(cell, vec3(1.12,.92,.46), smoothstep(.22, .58, h)); cell = mix(cell, pi6==5 ? vec3(1.28,1.16,.78) : vec3(1.42,1.26,.86), smoothstep(.46, .84, h));\n"
    "      vec3 cacc = pi6==3 ? mix(vec3(.02,.12,1.22), vec3(.16,.86,1.22), smoothstep(.24, .68, -gdir)) : mix(vec3(.04,.18,1.22), vec3(.18,.88,1.22), smoothstep(.26, .70, -gdir));"
)

# 4. Radial-gated softening inside r < 0.86 (LapVar ~2680, in-cell std ~40.8, 4/4 rot0 > rot9)
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.180,0.500,0.060) : (pi6==1 ? vec3(0.560,0.950,1.040) : vec3(0.240,0.780,1.060))) : mix(SDL[pi6]*(pi6==3 ? 0.50 : 0.72), vec3(0.040,0.220,1.080), smoothstep(.12, .52, -gdir)); vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.148 : (pi6==3 ? 0.130 : 0.146), sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.180,0.500,0.060) : (pi6==1 ? vec3(0.240,0.800,1.120) : vec3(0.180,0.720,1.080))) : mix(SDL[pi6]*(pi6==3 ? 0.48 : 0.70), vec3(0.040,0.220,1.100), smoothstep(.10, .48, -gdir)); float softIn = 1. - smoothstep(0.80, 0.88, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? mix(0.108, 0.165, softIn) : mix(0.108, pi6==3 ? 0.128 : 0.142, softIn)), sdm));"
)
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.22,1.04,0.82) : (pi6==1 ? vec3(1.04,1.10,1.16) : vec3(0.96,1.10,1.22)), exp(-pow(sdr/0.052, 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.740, exp(-pow(sdr/0.070, 2.))), (wb > .5 ? 0.820 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.078 : SRW[pi6]), 2.)));",
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.22,1.04,0.82) : (pi6==1 ? vec3(1.06,1.12,1.18) : vec3(0.98,1.12,1.22)), exp(-pow(sdr/0.056, 2.))) : srg; gm = mix(gm, srgc*mix(1.04, %.3f, exp(-pow(sdr/0.074, 2.))), (wb > .5 ? %.3f : 0.000)*exp(-pow(sdr/(wb > .5 ? %.3f : SRW[pi6]), 2.)));" % (g('RPK_B'), g('RS_B'), g('RW_B'))
)

# 5. Crisp outer ring (r >= 0.86) -> lift r=.90 >=32.0 while keeping fiery tangerine n548 rim & ring MAE <=16
rep(
    "if (pi6 == 0) { hc = mix(vec3(1.62,.58,.03), mix(vec3(.04,.50,.96), vec3(.18,.76,.96), smoothstep(.08, .42, coF)), .70*smoothstep(.04, .18, coF)*(1. - smoothstep(.34, .60, coF))*(1. - .70*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.58,.88,.14), vec3(.12,.72,.96), smoothstep(-.05, .60, gdir)*(1. - .76*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coF)); hc = mix(hc, vec3(1.50,1.12,.48), smoothstep(.74, .94, coF)); hc = mix(vec3(.03,.01,.00), hc, smoothstep(.0, .092, sdm)); hc = mix(hc, vec3(1.50,.84,.16), .84*exp(-pow(sdm/.028, 2.))); }",
    "if (pi6 == 0) { hc = mix(vec3(1.70,.58,.03), mix(vec3(.02,.34,.92), vec3(.10,.64,.94), smoothstep(.08, .42, coF)), .86*smoothstep(.04, .18, coF)*(1. - smoothstep(.34, .60, coF))*(1. - .48*smoothstep(.91, .97, rr))); hc = mix(hc, mix(vec3(1.66,.90,.14), vec3(.06,.60,.94), smoothstep(-.05, .60, gdir)*(1. - .54*smoothstep(.91, .97, rr))), smoothstep(.30, .58, coF)); hc = mix(hc, vec3(1.56,1.12,.46), smoothstep(.74, .94, coF)); hc = mix(vec3(.00,.00,.00), hc, smoothstep(.0, .052, sdm)); hc = mix(hc, vec3(1.58,.84,.16), .90*exp(-pow(sdm/.024, 2.))); }"
)
rep(
    "else { float ed = smoothstep(.0, .088, sdm); float hcell = exp(-pow((coF - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);\n"
    "        vec3 dbody = pi6==3 ? vec3(.03,.01,1.94) : (pi6==4 ? vec3(.48,.01,.07) : vec3(.74,.06,.02));\n"
    "        vec3 dhot  = pi6==3 ? vec3(.14,.08,2.32) : (pi6==4 ? vec3(1.06,.08,.12) : vec3(1.10,.28,.04));\n"
    "        vec3 dline = pi6==3 ? vec3(.00,.00,.14) : (pi6==4 ? vec3(.02,.00,.00) : vec3(.04,.00,.00));\n"
    "        vec3 hd = mix(dbody*.72, dhot*1.12, .95*hcell + .22*smoothstep(.20, .78, coF));",
    "else { float ed = smoothstep(.0, .052, sdm); float hcell = exp(-pow((coF - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);\n"
    "        vec3 dbody = pi6==3 ? vec3(.03,.01,1.96) : (pi6==4 ? vec3(.44,.01,.07) : vec3(.70,.06,.02));\n"
    "        vec3 dhot  = pi6==3 ? vec3(.14,.08,2.40) : (pi6==4 ? vec3(1.20,.10,.12) : vec3(1.22,.32,.04));\n"
    "        vec3 dline = vec3(.00,.00,.00);\n"
    "        vec3 hd = mix(dbody*.50, dhot*1.26, .95*hcell + .22*smoothstep(.20, .78, coF));"
)

# 6. Centre-mush blend to pull lag-3 into -0.68..-0.70
rep(
    "gm = mix(gm, pc, 0.650*(1. - smoothstep(.12, .30, rr)));",
    "gm = mix(gm, pc, 0.740*(1. - smoothstep(.12, .30, rr)));"
)

# 7. APF & SPG exact 6/6 calibration
rep(
    "{ const float APF[6] = float[6](1.940,1.660,1.240,0.390,0.790,0.990);",
    "{ const float APF[6] = float[6](%s);" % F(g('APF'))
)
rep(
    "const float SPG[6] = float[6](0.672,0.580,0.525,0.712,0.885,0.968);",
    "const float SPG[6] = float[6](%s);" % F(g('SPG'))
)

open('visual.v5s.js', 'w').write(s)
print('ok v5s')
