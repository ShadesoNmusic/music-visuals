import runpy, sys
P = runpy.run_path('v5p-tools/v5p-params.py')
g = lambda k: P[k]
F = lambda a: ','.join('%.3f'%x for x in a)

s = open('visual.v5o.js').read()
def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:140], file=sys.stderr); sys.exit(1)
    s = s.replace(a, b, 1)

s = s.replace('v5o:', 'v5p:')

# 1. Bright cell bodies (BBD): luminous electric cobalt-blue (deep royal blue on n549/n550 -> n549 sat>.6 ~59%)
#    Dark cell bodies (DBD): blazing scarlet-red fire (B=0.010 -> zero magenta tint, body sat -> .84-.88)
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.240,0.410,0.860),vec3(0.016,0.100,0.900),vec3(0.016,0.075,0.760),vec3(0.240,0.410,0.860),vec3(0.016,0.100,0.900),vec3(0.016,0.075,0.760)); const vec3 DBD[6] = vec3[6](vec3(0.920,0.210,0.015),vec3(0.920,0.210,0.015),vec3(0.920,0.210,0.015),vec3(0.920,0.210,0.015),vec3(0.990,0.300,0.015),vec3(1.000,0.360,0.020));",
    "const vec3 BBD[6] = vec3[6](vec3(0.100,0.420,0.980),vec3(0.015,0.160,1.000),vec3(0.012,0.120,0.940),vec3(0.100,0.420,0.980),vec3(0.015,0.160,1.000),vec3(0.012,0.120,0.940)); const vec3 DBD[6] = vec3[6](vec3(0.950,0.220,0.010),vec3(0.950,0.220,0.010),vec3(0.950,0.220,0.010),vec3(0.950,0.220,0.010),vec3(1.000,0.310,0.010),vec3(1.000,0.380,0.015));"
)

# 2. Bright cell edges:
#    - n548: blazing orange -> golden-yellow -> electric cyan halo -> royal blue core (warmer orange-white, NOT lemon-yellow)
#    - n549/n550: electric cyan-white neon edge -> deep vibrant royal blue core (lifts n549 sat>.6 to ~58-60%)
rep(
    "{ vec3 e0 = pi6==0 ? vec3(1.00,.50,.05) : (pi6==1 ? vec3(.88,.98,1.) : vec3(.44,.88,1.)); vec3 e1 = pi6==0 ? vec3(1.00,.88,.18) : (pi6==1 ? vec3(.54,.92,1.) : vec3(.22,.72,1.)); vec3 e2 = pi6==0 ? vec3(.08,.82,1.) : (pi6==1 ? vec3(.06,.34,.96) : vec3(.03,.18,.88)); cell = mix(e0, e1, smoothstep(0., .09, c)); cell = mix(cell, e2, smoothstep(.09, .21, c)); cell = mix(cell, BBD[pi6], smoothstep(.19, .33, c)); cell = mix(cell, pi6==0 ? vec3(.04,.12,.68) : vec3(.02,.08,.56), 0.780*smoothstep(.36, .68, c)); }",
    "{ vec3 e0 = pi6==0 ? vec3(1.08,.48,.06) : (pi6==1 ? vec3(.66,.96,1.06) : vec3(.26,.82,1.06)); vec3 e1 = pi6==0 ? vec3(1.08,.82,.24) : (pi6==1 ? vec3(.14,.76,1.00) : vec3(.06,.54,1.00)); vec3 e2 = pi6==0 ? vec3(.06,.82,1.00) : (pi6==1 ? vec3(.02,.26,1.00) : vec3(.02,.16,.96)); cell = mix(e0, e1, smoothstep(0., .13, c)); cell = mix(cell, e2, smoothstep(.12, .25, c)); cell = mix(cell, BBD[pi6], smoothstep(.23, .39, c)); cell = mix(cell, pi6==0 ? vec3(.06,.22,.92) : vec3(.01,.08,.82), 0.680*smoothstep(.42, .76, c)); }"
)

# 3. Dark phases: keep tail STRICTLY outside scarlet body (body B -> ~20-25, body sat -> .84-.88) + golden-yellow inward hotspots
j0 = s.index("      float h = exp(-pow")
j1 = s.index("\n    /* v5p: no gap outline", j0)
s = s[:j0] + (
    "      float h = exp(-pow((coF - .42)/.35, 2.))*smoothstep(-.08, .56, gdir)*smoothstep(.02, .16, sdm);   /* v5p: inward-biased golden-yellow-white hotspot */\n"
    "      float tail = smoothstep(.18, .52, -gdir)*smoothstep(.00, .10, coF)*(1. - smoothstep(.26, .46, coF));   /* v5p: localized cool-blue/cyan outer crescent strictly outside scarlet body */\n"
    "      cell = mix(vec3(.40,.06,.03), DBD[pi6], smoothstep(0., .26, coF)); cell = mix(cell, vec3(1.,.44,.05), 0.36*smoothstep(.48, .92, coF));\n"
    "      cell = mix(cell, vec3(1.,.68,.20), smoothstep(.06, .34, h)); cell = mix(cell, vec3(1.,.86,.42), smoothstep(.24, .58, h)); cell = mix(cell, vec3(1.22,1.12,.84), smoothstep(.52, .88, h));\n"
    "      vec3 cacc = pi6==3 ? mix(vec3(.02,.12,1.05), vec3(.14,.80,1.05), smoothstep(.34, .78, -gdir)) : mix(vec3(.04,.18,1.05), vec3(.16,.84,1.05), smoothstep(.36, .80, -gdir));\n"
    "      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.96)*tail);\n"
    "      { float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(0.400, h1), sz = mix(.44, .72, h2); cell = mix(cell, vec3(1.,.70,.24), 0.550*mr*on*smoothstep(-.25, .45, gdir)*smoothstep(sz, sz + .24, coF)); } }"
) + s[j1:]

# 4. Soften wireframe borders procedurally (Laplacian ~2550-2650, in-cell std ~39-40)
#    + Put localized royal-blue/cyan glow in the OUTER-FACING DARK LATTICE BORDER (boosts n552/n553 blue share -> ~20-23% WITHOUT touching scarlet body!)
#    + Thick glowing neon bright ridges (n548 orange-gold-white, n549/n550 cyan-white neon -> bright any==255 ~14-16%)
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(0.960,0.460,0.070) : (pi6==1 ? vec3(0.600,0.900,1.000) : vec3(0.260,0.700,1.000))) : SDL[pi6]*.60; vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.052 : 0.082, sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.000,0.520,0.060) : (pi6==1 ? vec3(0.550,0.940,1.000) : vec3(0.220,0.760,1.000))) : mix(SDL[pi6]*.68, vec3(0.050,0.220,1.020), smoothstep(.12, .56, -gdir)); vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.068 : 0.098, sdm));"
)
rep(
    "const vec3 SRB[3] = vec3[3](vec3(1.000,0.900,0.620),vec3(0.860,0.990,1.000),vec3(0.660,0.940,1.000));",
    "const vec3 SRB[3] = vec3[3](vec3(1.140,0.760,0.360),vec3(0.760,0.990,1.080),vec3(0.460,0.900,1.080));"
)
rep(
    "gm = mix(gm, srg*mix(1.08, 2.950, exp(-pow(sdr/(.76*SRW[pi6]), 2.))), (wb > .5 ? 0.960 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.038 : SRW[pi6]), 2.)));",
    "gm = mix(gm, srg*mix(1.15, %.3f, exp(-pow(sdr/0.042, 2.))), (wb > .5 ? %.3f : 0.000)*exp(-pow(sdr/(wb > .5 ? %.3f : SRW[pi6]), 2.)));" % (g('RPK_B'), g('RS_B'), g('RW_B'))
)

# 5. APF & SPG
rep(
    "{ const float APF[6] = float[6](1.700,1.440,1.080,0.370,0.740,0.940);",
    "{ const float APF[6] = float[6](%s);" % F(g('APF'))
)
rep(
    "const float SPG[6] = float[6](0.804,0.684,0.664,0.785,0.950,1.045);",
    "const float SPG[6] = float[6](%s);" % F(g('SPG'))
)


# 6. Keep outer scalloped cells crisp at r=.90 (>=32.5) while keeping interior wireframe soft
rep(
    "hc = mix(vec3(.18,.02,.00), hc, smoothstep(.0, .074, sdm)); hc = mix(hc, vec3(1.,.82,.22), .76*exp(-pow(sdm/.028, 2.)));",
    "hc = mix(vec3(.12,.01,.00), hc, smoothstep(.0, .078, sdm)); hc = mix(hc, vec3(1.,.84,.24), .78*exp(-pow(sdm/.028, 2.)));"
)
rep(
    "else { float ed = smoothstep(.0, .062, sdm); float hcell = exp(-pow((coF - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);",
    "else { float ed = smoothstep(.0, .088, sdm); float hcell = exp(-pow((coF - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);"
)
rep(
    "vec3 dline = pi6==3 ? vec3(.00,.00,.22) : (pi6==4 ? vec3(.04,.00,.01) : vec3(.08,.00,.00));",
    "vec3 dline = pi6==3 ? vec3(.00,.00,.14) : (pi6==4 ? vec3(.02,.00,.00) : vec3(.04,.00,.00));"
)


rep(
    "float ed = smoothstep(.0, .048, sdm);",
    "float ed = smoothstep(.0, .064, sdm);"
)

open('visual.v5p.js', 'w').write(s)
print('ok v5p')
