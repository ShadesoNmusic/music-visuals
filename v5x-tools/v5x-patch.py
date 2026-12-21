import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v5x-params')

# Branch strictly from approved base visual.v5v.js (37319f0)
src = open('/workspace/music-visuals/app/visual.v5v.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 1. Deep saturated crimson-scarlet dark bodies (sat >= 0.88, controlled R for dark any255 13.5-14.8%)
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.800,0.160,0.001),vec3(0.775,0.200,0.001));",
    "const vec3 DBD[6] = vec3[6](vec3(0.625,0.090,0.001),vec3(0.625,0.090,0.001),vec3(0.625,0.090,0.001),vec3(0.625,0.090,0.001),vec3(0.650,0.175,0.001),vec3(0.630,0.215,0.001));",
    "DBD"
)

# 2. Hue-preserving cyan-teal transition ring on n548 (body hue 231, sat 0.88 — ZERO lavender wash!) + crisp cobalt cores + warm amber inner glow on n550
rep(
    "{ vec3 e0 = pi6==0 ? vec3(1.26,.54,.06) : (pi6==1 ? vec3(.26,.76,1.18) : vec3(.18,.68,1.16)); vec3 midC = pi6==0 ? vec3(.04,.64,1.20) : (pi6==1 ? vec3(.003,.15,1.32) : vec3(.001,.09,1.32)); vec3 deepC = pi6==0 ? vec3(.003,.09,1.16) : vec3(.001,.006,1.38); cell = mix(e0, midC, smoothstep(0., 0.24, c)); cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==0 ? 0.40 : 0.38)); cell = mix(cell, deepC, 0.78*pow(clamp(c, 0., 1.), 1.25)); float mr = smoothstep(.20, .34, r/D)*(1. - smoothstep(.66, .78, r/D)); cell = mix(cell, pi6==0 ? vec3(1.06,.88,.30) : (pi6==1 ? vec3(.74,.96,1.) : vec3(.20,.74,1.08)), (pi6==0 ? 0.20 : 0.20)*mr*smoothstep(-.05, .82, -gdir)*4.*c*(1. - c)*(1. - .6*c)); }",
    "{ vec3 e0 = pi6==0 ? vec3(.08,.92,1.18) : (pi6==1 ? vec3(.28,.80,1.20) : vec3(.18,.70,1.16)); vec3 midC = pi6==0 ? vec3(.02,.68,1.24) : (pi6==1 ? vec3(.003,.16,1.34) : vec3(.001,.09,1.34)); vec3 deepC = pi6==0 ? vec3(.002,.09,1.22) : vec3(.001,.006,1.40); cell = mix(e0, midC, smoothstep(0., pi6==0 ? 0.32 : 0.24, c)); cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==0 ? 0.48 : 0.38)); cell = mix(cell, deepC, 0.80*pow(clamp(c, 0., 1.), 1.25)); float mr = smoothstep(.18, .32, r/D)*(1. - smoothstep(.68, .80, r/D)); cell = mix(cell, pi6==0 ? vec3(1.18,.88,.22) : (pi6==1 ? vec3(.74,.96,1.) : vec3(1.34,.82,.26)), (pi6==0 ? 0.22 : (pi6==1 ? 0.20 : 0.48))*mr*smoothstep(-.05, .82, -gdir)*4.*c*(1. - c)*(1. - .5*c)); }",
    "bright_cell"
)

# 3. Tight, round, high-saturation inward-biased golden-white radial bulb on n551-n553 + calmer royal-blue outer wrap (cherry-picked from v5w)
rep(
    """      float gSm = smoothstep(.00, .74, gdir);
      float h = clamp(pow(clamp(mix(coC, coF, 0.30)*1.56, 0., 1.), 0.78)*gSm*smoothstep(.0, .10, sdm), 0., 1.);   /* v5v: inward-corner L-glow (lifts hot-inward >=55%, zero diagonal wedge) */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .54 : .46, pi6==3 ? .74 : .66, coF));
      cell = mix(vec3(.42,.03,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.44)); cell = mix(cell, pi6==5 ? vec3(.79,.34,.003) : vec3(.82,.36,.003), 0.24*pow(clamp(coF, 0., 1.), 1.30));
      cell = mix(cell, vec3(0.87,.70,.03), 0.86*pow(clamp(h, 0., 1.), 1.06));
      cell = mix(cell, pi6==5 ? vec3(1.01,0.97,0.87) : vec3(1.17,1.13,1.03), 0.98*pow(clamp(h, 0., 1.), 1.40));
      vec3 cacc = pi6==3 ? mix(vec3(.02,.14,1.30), vec3(.18,.92,1.30), smoothstep(.10, .68, -gdir)) : mix(vec3(.04,.20,1.30), vec3(.20,.94,1.30), smoothstep(.12, .70, -gdir));""",
    """      float gSm = smoothstep(.08, .80, gdir);
      float bulb = smoothstep(.04, .42, coC)*(1. - 0.30*smoothstep(.58, .92, coF));
      float h = clamp(pow(clamp(bulb*1.68, 0., 1.), 0.78)*gSm*smoothstep(.0, .08, sdm), 0., 1.);   /* v5x: tight round inward-biased high-sat radial bulb */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .58 : .42, pi6==3 ? .78 : .60, coF));
      cell = mix(vec3(.30,.012,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.42)); cell = mix(cell, pi6==5 ? vec3(.70,.32,.001) : vec3(.72,.34,.001), 0.22*pow(clamp(coF, 0., 1.), 1.32));
      cell = mix(cell, vec3(0.86,.62,.01), 0.92*pow(clamp(h, 0., 1.), 1.06));
      cell = mix(cell, pi6==5 ? vec3(0.76,0.74,0.67) : vec3(0.86,0.84,0.76), 0.98*pow(clamp(h, 0., 1.), 1.18));
      vec3 cacc = pi6==3 ? mix(vec3(.01,.10,1.26), vec3(.10,.64,1.28), smoothstep(.14, .74, -gdir)) : mix(vec3(.02,.14,1.26), vec3(.12,.68,1.28), smoothstep(.16, .76, -gdir));""",
    "dark_cell"
)

# 4. Calmer royal-blue dark chevron + crisp dark lag-3 seam (cherry-picked from v5w) + clean bright rib edge
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.180,0.500,0.060) : (pi6==1 ? vec3(0.240,0.800,1.120) : vec3(0.180,0.720,1.080))) : mix(SDL[pi6]*(pi6==3 ? 0.48 : 0.70), vec3(0.040,0.280,1.260), smoothstep(.00, .40, -gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? mix(0.076, 0.152, softIn) : mix(0.076, pi6==3 ? 0.128 : 0.138, softIn)), sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.280,0.600,0.060) : (pi6==1 ? vec3(0.250,0.810,1.130) : vec3(0.185,0.730,1.090))) : mix(SDL[pi6]*(pi6==3 ? 0.28 : 0.46), vec3(0.030,0.220,1.240), smoothstep(.00, .42, -gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? (pi6==0 ? mix(0.092, 0.172, softIn) : mix(0.078, 0.154, softIn)) : mix(0.076, pi6==3 ? 0.128 : 0.138, softIn)), sdm));",
    "lcol_gm"
)

# 5. Warm orange-yellow-white bright rib pillow + n550 NW 6-8% + bright any255 15.0-16.2%
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.30,1.00,0.73) : (pi6==1 ? vec3(0.84,1.02,1.22) : vec3(0.94,1.08,1.22)), exp(-pow(sdr/(pi6==0 ? 0.054 : 0.052), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.620, exp(-pow(sdr/0.080, 2.))), (wb > .5 ? 0.790 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.090 : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.38,1.06,0.76) : (pi6==1 ? vec3(0.88,1.04,1.24) : vec3(0.94,1.06,1.18)), exp(-pow(sdr/(pi6==0 ? 0.056 : 0.052), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.084, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)

# 6. Outer-ring LapVar easing on pi6==0 (cherry-picked from v5w) + ring MAE <= 13.5 + r=.90 >= 32.5
rep(
    "if (pi6 == 0) { hc = mix(vec3(1.98,.58,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.92,.86,.08), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(1.80,1.08,.22), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.04, smoothstep(.0, .090, sdm)); hc = mix(hc, vec3(1.84,.80,.08), .88*exp(-pow(sdm/.022, 2.))); }",
    "if (pi6 == 0) { hc = mix(vec3(1.98,.58,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.92,.86,.08), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(1.80,1.08,.22), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.03, smoothstep(.0, .086, sdm)); hc = mix(hc, vec3(1.84,.80,.08), .84*exp(-pow(sdm/.025, 2.))); }",
    "hc0"
)

# 7. SPG & APF
rep(
    "const float SPG[6] = float[6](0.798,0.668,0.580,0.850,1.050,1.190);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](2.020,1.600,1.220,0.460,0.850,1.140);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v5x.js', 'w').write(src)
print('Patched visual.v5x.js (v7) OK')
