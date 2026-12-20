import runpy, sys
P = runpy.run_path('v5n-tools/v5n-params.py')
g = lambda k: P[k]
F = lambda a: ','.join('%.3f'%x for x in a)

s = open('visual.v5m.js').read()
def rep(a, b):
    global s
    if a not in s:
        print('MISS:', a[:120], file=sys.stderr); sys.exit(1)
    s = s.replace(a, b, 1)

s = s.replace('v5m:', 'v5n:')

# 1. Deeper vibrant royal blue on n549/n550 + BLAZING SCARLET-RED dark bodies (no tan/amber!)
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.260,0.420,0.840),vec3(0.032,0.135,0.860),vec3(0.022,0.085,0.740),vec3(0.260,0.420,0.840),vec3(0.032,0.135,0.860),vec3(0.022,0.085,0.740)); const vec3 DBD[6] = vec3[6](vec3(0.860,0.240,0.060),vec3(0.860,0.240,0.060),vec3(0.860,0.240,0.060),vec3(0.880,0.240,0.055),vec3(0.950,0.360,0.065),vec3(1.000,0.440,0.085));",
    "const vec3 BBD[6] = vec3[6](vec3(0.240,0.410,0.860),vec3(0.016,0.100,0.900),vec3(0.016,0.075,0.760),vec3(0.240,0.410,0.860),vec3(0.016,0.100,0.900),vec3(0.016,0.075,0.760)); const vec3 DBD[6] = vec3[6](vec3(0.920,0.180,0.025),vec3(0.920,0.180,0.025),vec3(0.920,0.180,0.025),vec3(0.900,0.160,0.020),vec3(0.980,0.240,0.020),vec3(1.000,0.300,0.030));"
)

# 2. Dark phases (n551-553): BLAZING SCARLET-RED fire + bright white-yellow inward hotspot + CRISP localized cool-blue/cyan outer crescent (NO lavender wash, NO tan/amber!)
j0 = s.index("      float h = exp(-pow")
j1 = s.index("\n    /* v5n: no gap outline", j0)
s = s[:j0] + (
    "      float h = exp(-pow((coF - .38)/.28, 2.))*smoothstep(-.16, .52, gdir)*smoothstep(.02, .12, sdm);   /* v5n: glowing white-yellow inward fire hotspot */\n"
    "      float tail = smoothstep(.14, .56, -gdir)*smoothstep(.01, .12, coF)*(1. - smoothstep(.42, .72, coF));   /* v5n: crisp localized cool-blue/cyan outer crescent (no lavender bleed into scarlet body) */\n"
    "      cell = mix(vec3(.22,.01,.02), DBD[pi6], smoothstep(0., .22, coF)); cell = mix(cell, vec3(1.,.34,.03), 0.72*smoothstep(.44, .90, coF));   /* v5n: blazing scarlet-orange interior inversion core (holds lag-3 <= -0.65 with ZERO tan wash!) */\n"
    "      cell = mix(cell, vec3(1.,.48,.05), smoothstep(.08, .36, h)); cell = mix(cell, vec3(1.,.84,.22), smoothstep(.26, .58, h)); cell = mix(cell, vec3(1.45,1.36,.96), smoothstep(.46, .84, h));   /* v5n: scarlet -> gold -> white-yellow hotspot */\n"
    "      vec3 cacc = pi6==3 ? mix(vec3(.02,.08,1.), vec3(.12,.72,1.), smoothstep(.46, .84, -gdir)) : mix(vec3(.03,.14,1.), vec3(.16,.78,1.), smoothstep(.48, .86, -gdir));\n"
    "      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.92)*tail);\n"
    "      { float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(0.400, h1), sz = mix(.44, .72, h2); cell = mix(cell, vec3(1.,.58,.12), 0.750*mr*on*smoothstep(-.40, .35, gdir)*smoothstep(sz, sz + .20, coF)); } }"
) + s[j1:]

# 3. Crisper brighter glowing ridges on bright phases (in-cell std -> ~40, n549 sat>.6 -> ~58%, 10fps blue -> ~18.5%)
rep(
    "gm = mix(gm, min(srg*mix(1., 1.320, exp(-pow(sdr/(.45*SRW[pi6]), 2.))), vec3(1.)), (wb > .5 ? 0.920 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.034 : SRW[pi6]), 2.)));",
    "gm = mix(gm, srg*mix(1.05, 1.980, exp(-pow(sdr/(.48*SRW[pi6]), 2.))), (wb > .5 ? %.3f : 0.000)*exp(-pow(sdr/(wb > .5 ? %.3f : SRW[pi6]), 2.)));" % (g('RS_B'), g('RW_B'))
)

# 4. Outer scalloped cells: lift r=.90/.94 angular luma std to >=34/>=37 (especially n548 & dark rims) while keeping ring MAE < 17!
rep(
    "hc = mix(vec3(.96,.38,.03), hc, ed); hc = mix(hc, vec3(1.,.74,.16), .62*exp(-pow(sdm/.030, 2.)));",
    "hc = mix(vec3(.22,.03,.00), hc, smoothstep(.0, .072, sdm)); hc = mix(hc, vec3(1.,.76,.18), .68*exp(-pow(sdm/.026, 2.)));"
)
rep(
    "else { float ed = smoothstep(.0, .048, sdm); float hcell = exp(-pow((coF - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);",
    "else { float ed = smoothstep(.0, .062, sdm); float hcell = exp(-pow((coF - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);"
)

# 5. APF & SPG
rep(
    "{ const float APF[6] = float[6](1.500,1.260,0.960,0.430,0.760,0.950);",
    "{ const float APF[6] = float[6](%s);" % F(g('APF'))
)
rep(
    "const float SPG[6] = float[6](0.938,0.815,0.865,0.715,0.855,0.935);",
    "const float SPG[6] = float[6](%s);" % F(g('SPG'))
)

rep('vec3(0.580,0.920,1.000)', 'vec3(0.760,0.900,1.000)')
open('visual.v5n.js', 'w').write(s)
print('ok v5n')
