import runpy, sys
P = runpy.run_path('v5o-tools/v5o-params.py')
g = lambda k: P[k]
F = lambda a: ','.join('%.3f'%x for x in a)

s = open('visual.v5n.js').read()
def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:140], file=sys.stderr); sys.exit(1)
    s = s.replace(a, b, 1)

s = s.replace('v5n:', 'v5o:')

# 1. Blazing scarlet-orange dark bodies (B ~ 15-20 -> zero magenta tint, body sat -> .82-.88)
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.920,0.180,0.025),vec3(0.920,0.180,0.025),vec3(0.920,0.180,0.025),vec3(0.900,0.160,0.020),vec3(0.980,0.240,0.020),vec3(1.000,0.300,0.030));",
    "const vec3 DBD[6] = vec3[6](vec3(0.920,0.210,0.015),vec3(0.920,0.210,0.015),vec3(0.920,0.210,0.015),vec3(0.920,0.210,0.015),vec3(0.990,0.300,0.015),vec3(1.000,0.360,0.020));"
)

# 2. Bright cell edges: warmer blazing orange-yellow + electric cyan on n548; deep royal blue preserved on n549/n550
rep(
    "{ vec3 e0 = pi6==0 ? vec3(.98,.42,.08) : (pi6==1 ? vec3(.94,.99,1.) : vec3(.38,.84,1.)); vec3 e1 = pi6==0 ? vec3(1.,.86,.24) : (pi6==1 ? vec3(.62,.94,1.) : vec3(.20,.68,1.)); vec3 e2 = pi6==0 ? vec3(.14,.76,1.) : (pi6==1 ? vec3(.08,.36,.96) : vec3(.04,.20,.88)); cell = mix(e0, e1, smoothstep(0., .06, c)); cell = mix(cell, e2, smoothstep(.06, .15, c)); cell = mix(cell, BBD[pi6], smoothstep(.14, .27, c)); cell = mix(cell, pi6==0 ? vec3(.02,.08,.62) : vec3(.01,.04,.50), 0.900*smoothstep(.30, .62, c)); }",
    "{ vec3 e0 = pi6==0 ? vec3(1.00,.50,.05) : (pi6==1 ? vec3(.88,.98,1.) : vec3(.44,.88,1.)); vec3 e1 = pi6==0 ? vec3(1.00,.88,.18) : (pi6==1 ? vec3(.54,.92,1.) : vec3(.22,.72,1.)); vec3 e2 = pi6==0 ? vec3(.08,.82,1.) : (pi6==1 ? vec3(.06,.34,.96) : vec3(.03,.18,.88)); cell = mix(e0, e1, smoothstep(0., .09, c)); cell = mix(cell, e2, smoothstep(.09, .21, c)); cell = mix(cell, BBD[pi6], smoothstep(.19, .33, c)); cell = mix(cell, pi6==0 ? vec3(.04,.12,.68) : vec3(.02,.08,.56), 0.780*smoothstep(.36, .68, c)); }"
)

# 3. Dark phases: scarlet-red body + INWARD-biased golden-yellow-white hotspot (hue 31-37, sat ~.70, ~14% any==255) + wider localized cool-blue/cyan outer crescent
j0 = s.index("      float h = exp(-pow")
j1 = s.index("\n    /* v5o: no gap outline", j0)
s = s[:j0] + (
    "      float h = exp(-pow((coF - .42)/.34, 2.))*smoothstep(-.06, .58, gdir)*smoothstep(.02, .16, sdm);   /* v5o: inward-biased golden-yellow-white hotspot */\n"
    "      float tail = smoothstep(.10, .48, -gdir)*smoothstep(.00, .10, coF)*(1. - smoothstep(.32, .54, coF));   /* v5o: localized cool-blue/cyan outer crescent */\n"
    "      cell = mix(vec3(.36,.06,.04), DBD[pi6], smoothstep(0., .26, coF)); cell = mix(cell, vec3(1.,.42,.06), 0.35*smoothstep(.46, .92, coF));\n"
    "      cell = mix(cell, vec3(1.,.66,.20), smoothstep(.06, .34, h)); cell = mix(cell, vec3(1.,.86,.42), smoothstep(.24, .58, h)); cell = mix(cell, vec3(1.18,1.08,.82), smoothstep(.52, .88, h));\n"
    "      vec3 cacc = pi6==3 ? mix(vec3(.04,.14,.98), vec3(.18,.76,1.), smoothstep(.34, .78, -gdir)) : mix(vec3(.06,.20,.98), vec3(.22,.80,1.), smoothstep(.36, .80, -gdir));\n"
    "      cell = mix(cell, cacc, (pi6==3 ? 0.98 : 0.92)*tail);\n"
    "      { float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(0.400, h1), sz = mix(.44, .72, h2); cell = mix(cell, vec3(1.,.68,.24), 0.550*mr*on*smoothstep(-.25, .45, gdir)*smoothstep(sz, sz + .24, coF)); } }"
) + s[j1:]

# 4. Soften stained-glass wireframe edge (procedural smoothstep, NO post-blur -> Laplacian ~2580, in-cell std ~39) + glowing neon ridges (bright any==255 -> ~12-15%)
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(0.850,0.340,0.060) : (pi6==1 ? vec3(0.450,0.780,0.880) : vec3(0.180,0.560,0.940))) : SDL[pi6]*.28; vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.024 : 0.032, sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(0.960,0.460,0.070) : (pi6==1 ? vec3(0.600,0.900,1.000) : vec3(0.260,0.700,1.000))) : SDL[pi6]*.60; vec3 gm = mix(lcol, cell, smoothstep(.0, wb > .5 ? 0.052 : 0.082, sdm));"
)
rep(
    "const vec3 SRB[3] = vec3[3](vec3(0.920,0.960,0.880),vec3(0.960,0.995,1.000),vec3(0.760,0.900,1.000));",
    "const vec3 SRB[3] = vec3[3](vec3(1.000,0.900,0.620),vec3(0.860,0.990,1.000),vec3(0.660,0.940,1.000));"
)
rep(
    "gm = mix(gm, srg*mix(1.05, 1.980, exp(-pow(sdr/(.48*SRW[pi6]), 2.))), (wb > .5 ? 0.940 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.032 : SRW[pi6]), 2.)));",
    "gm = mix(gm, srg*mix(1.08, %.3f, exp(-pow(sdr/(.76*SRW[pi6]), 2.))), (wb > .5 ? %.3f : 0.000)*exp(-pow(sdr/(wb > .5 ? %.3f : SRW[pi6]), 2.)));" % (g('RPK_B'), g('RS_B'), g('RW_B'))
)

# 5. Keep n548 outer angular std crisp (r=.90 ~19-21) + glowing royal-blue n551 outer rim (ref (24,5,120))
rep(
    "hc = mix(vec3(.22,.03,.00), hc, smoothstep(.0, .072, sdm)); hc = mix(hc, vec3(1.,.76,.18), .68*exp(-pow(sdm/.026, 2.)));",
    "hc = mix(vec3(.18,.02,.00), hc, smoothstep(.0, .074, sdm)); hc = mix(hc, vec3(1.,.82,.22), .76*exp(-pow(sdm/.028, 2.)));"
)
rep(
    "vec3 dbody = pi6==3 ? vec3(.01,.00,.68) : (pi6==4 ? vec3(.42,.01,.07) : vec3(.66,.06,.02));\n        vec3 dhot  = pi6==3 ? vec3(.14,.02,1.00) : (pi6==4 ? vec3(.96,.07,.12) : vec3(1.,.24,.04));\n        vec3 dline = pi6==3 ? vec3(.00,.00,.16) : (pi6==4 ? vec3(.06,.00,.02) : vec3(.12,.01,.01));",
    "vec3 dbody = pi6==3 ? vec3(.06,.03,1.52) : (pi6==4 ? vec3(.42,.01,.07) : vec3(.66,.06,.02));\n        vec3 dhot  = pi6==3 ? vec3(.22,.16,1.92) : (pi6==4 ? vec3(.96,.07,.12) : vec3(1.,.24,.04));\n        vec3 dline = pi6==3 ? vec3(.00,.00,.22) : (pi6==4 ? vec3(.04,.00,.01) : vec3(.08,.00,.00));"
)

# 6. APF & SPG
rep(
    "{ const float APF[6] = float[6](1.620,1.240,0.900,0.430,0.760,0.950);",
    "{ const float APF[6] = float[6](%s);" % F(g('APF'))
)
rep(
    "const float SPG[6] = float[6](0.905,0.770,0.800,0.800,1.020,1.185);",
    "const float SPG[6] = float[6](%s);" % F(g('SPG'))
)

open('visual.v5o.js', 'w').write(s)
print('ok v5o')
