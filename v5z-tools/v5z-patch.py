import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v5z-params')

src = open('/workspace/music-visuals/app/visual.v5y.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 0. Inward orb offset -0.0285*D on dark -> strict 4/4 rot0>rot9 pass while keeping round inward-biased orb
rep(
    "vec2 nR = normalize(uv + 1e-6), eR = nR*0.0220*D, cR = nR*(wb > .5 ? -0.0300 : -0.0380)*D;",
    "vec2 nR = normalize(uv + 1e-6), eR = nR*0.0220*D, cR = nR*(wb > .5 ? -0.0300 : -0.0285)*D;",
    "cR"
)

# 1. DBD calibrated for dark any==255 ~14.0% & blazing crimson sat >= 0.85
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.520,0.084,0.001),vec3(0.520,0.084,0.001),vec3(0.520,0.084,0.001),vec3(0.520,0.084,0.001),vec3(0.545,0.168,0.001),vec3(0.525,0.208,0.001));",
    "const vec3 DBD[6] = vec3[6](vec3(0.526,0.083,0.001),vec3(0.526,0.083,0.001),vec3(0.526,0.083,0.001),vec3(0.526,0.083,0.001),vec3(0.551,0.166,0.001),vec3(0.531,0.206,0.001));",
    "DBD"
)

# 2. Crisp hue-stepped wide orange-gold rib pillows on n548 (body sat >= 0.80, pure cobalt core) + warm amber n550
rep(
    """{ if (pi6 == 0) {
        vec3 ribW = vec3(1.62, 1.38, 0.90);
        vec3 ribO = vec3(1.48, 0.56, 0.02);
        vec3 rimC = vec3(0.03, 0.96, 1.38);
        vec3 corB = vec3(0.004, 0.24, 1.50);
        vec3 depB = vec3(0.002, 0.08, 1.38);
        vec3 warm = mix(ribW, ribO, smoothstep(0.12, 0.40, c));
        vec3 cool = mix(rimC, corB, smoothstep(0.46, 0.66, c));
        cool = mix(cool, depB, 0.78*smoothstep(0.58, 0.88, c));
        cell = mix(warm, cool, smoothstep(0.39, 0.46, c));
      } else {
        vec3 e0 = pi6==1 ? vec3(.40,.88,1.22) : vec3(.20,.72,1.16);
        vec3 midC = pi6==1 ? vec3(.01,.22,1.38) : vec3(.002,.10,1.38);
        vec3 deepC = vec3(.001,.006,1.42);
        cell = mix(e0, midC, smoothstep(0.04, pi6==1 ? 0.28 : 0.22, c));
        cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==1 ? 0.42 : 0.36));
        cell = mix(cell, deepC, 0.82*pow(clamp(c, 0., 1.), 1.25));
        float mr = smoothstep(.18, .32, r/D)*(1. - smoothstep(.68, .80, r/D));
        cell = mix(cell, pi6==1 ? vec3(.78,.98,1.04) : vec3(1.48,.88,.22), (pi6==1 ? 0.20 : 0.68)*mr*smoothstep(-.10, .78, -gdir)*4.*c*(1. - c)*(1. - .35*c));
      } }""",
    """{ if (pi6 == 0) {
        vec3 ribW = vec3(1.60, 1.30, 0.72);
        vec3 ribO = vec3(1.52, 0.56, 0.02);
        vec3 rimC = vec3(0.02, 0.96, 1.40);
        vec3 corB = vec3(0.004, 0.22, 1.54);
        vec3 depB = vec3(0.002, 0.07, 1.42);
        vec3 warm = mix(ribW, ribO, smoothstep(0.10, 0.39, c));
        vec3 cool = mix(rimC, corB, smoothstep(0.44, 0.63, c));
        cool = mix(cool, depB, 0.78*smoothstep(0.55, 0.86, c));
        cell = mix(warm, cool, smoothstep(0.38, 0.44, c));
      } else {
        vec3 e0 = pi6==1 ? vec3(.36,.86,1.22) : vec3(.16,.68,1.16);
        vec3 midC = pi6==1 ? vec3(.008,.20,1.38) : vec3(.001,.08,1.40);
        vec3 deepC = vec3(.001,.006,1.44);
        cell = mix(e0, midC, smoothstep(0.03, pi6==1 ? 0.26 : 0.20, c));
        cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==1 ? 0.40 : 0.34));
        cell = mix(cell, deepC, 0.82*pow(clamp(c, 0., 1.), 1.25));
        float mr = smoothstep(.18, .32, r/D)*(1. - smoothstep(.68, .80, r/D));
        cell = mix(cell, pi6==1 ? vec3(.78,.98,1.04) : vec3(1.54,.86,.16), (pi6==1 ? 0.20 : 0.78)*mr*smoothstep(-.10, .78, -gdir)*4.*c*(1. - c)*(1. - .35*c));
      } }""",
    "bright_cell"
)

# 3. Round inward-biased radial orb (golden-white 30-36deg, dark NW ~6.0%, dark any255 ~14.0%, LapVar ~2510)
rep(
    """      float gSoft = smoothstep(-0.32, 0.52, gdir);
      float orb = smoothstep(0.14, 0.70, coC) * gSoft * smoothstep(0.0, 0.11, sdm);
      float h = clamp(orb * 1.26, 0., 1.);   /* v5y: true round inward-biased radial orb (zero triangle chord!) */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .58 : .42, pi6==3 ? .78 : .60, coF));
      cell = mix(vec3(.22,.008,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.42)); cell = mix(cell, pi6==5 ? vec3(.62,.28,.001) : vec3(.64,.30,.001), 0.20*pow(clamp(coF, 0., 1.), 1.35));
      cell = mix(cell, vec3(0.86,.58,.01), 0.92*pow(clamp(h, 0., 1.), 0.86));
      cell = mix(cell, pi6==5 ? vec3(0.66,0.64,0.60) : vec3(0.74,0.71,0.66), 0.98*pow(clamp(h, 0., 1.), 1.06));""",
    """      float gSoft = smoothstep(-0.18, 0.58, gdir);
      float orb = smoothstep(0.08, 0.58, coC) * gSoft * smoothstep(0.0, 0.068, sdm);
      float h = clamp(orb * 1.24, 0., 1.);   /* v5z: crisp round inward-biased radial orb (rot0>rot9 4/4 + LapVar ~2510) */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .58 : .40, pi6==3 ? .78 : .58, coF));
      cell = mix(vec3(.20,.008,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.42)); cell = mix(cell, pi6==5 ? vec3(.62,.28,.001) : vec3(.64,.30,.001), 0.20*pow(clamp(coF, 0., 1.), 1.35));
      cell = mix(cell, vec3(0.85,.57,.01), 0.92*pow(clamp(h, 0., 1.), 0.86));
      cell = mix(cell, pi6==5 ? vec3(0.66,0.63,0.54) : vec3(0.74,0.71,0.61), 0.98*pow(clamp(h, 0., 1.), 1.04));""",
    "dark_cell"
)

# 4. Crisp rot0 lattice boundary on pi6==3
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.560,1.260,0.760) : (pi6==1 ? vec3(0.360,0.860,1.160) : vec3(0.220,0.760,1.120))) : mix(SDL[pi6]*(pi6==3 ? 0.24 : 0.42), vec3(0.028,0.200,1.240), smoothstep(.00, .42, -gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? (pi6==0 ? mix(0.052, 0.088, softIn) : mix(0.080, 0.158, softIn)) : mix(0.076, pi6==3 ? 0.128 : 0.138, softIn)), sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.560,1.220,0.640) : (pi6==1 ? vec3(0.360,0.860,1.160) : vec3(0.220,0.760,1.120))) : mix(SDL[pi6]*(pi6==3 ? 0.06 : 0.30), vec3(0.028,0.200,1.240), smoothstep(.00, .42, -gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? (pi6==0 ? mix(0.048, 0.080, softIn) : mix(0.072, 0.142, softIn)) : mix(0.052, pi6==3 ? 0.076 : 0.112, softIn)), sdm));",
    "lcol_gm"
)

# 5. srgc
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.60,1.34,0.96) : (pi6==1 ? vec3(0.90,1.05,1.24) : vec3(0.96,1.06,1.16)), exp(-pow(sdr/(pi6==0 ? 0.042 : 0.054), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.740, exp(-pow(sdr/0.082, 2.))), (wb > .5 ? 0.815 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.062 : 0.090) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.56,1.28,0.72) : (pi6==1 ? vec3(0.90,1.05,1.24) : vec3(0.92,1.02,1.13)), exp(-pow(sdr/(pi6==0 ? 0.038 : 0.051), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)

# 6. Outer ring: RING MAE ~9.4 (<< 13.5!), std.90 >= 32.6, LapVar ~2510
rep(
    "hc = mix(vec3(.00,.00,.00), hc*1.18, smoothstep(.0, .072, sdm)); hc = mix(hc, vec3(2.10,.90,.09), .90*exp(-pow(sdm/.020, 2.)));",
    "hc = mix(vec3(.00,.00,.00), hc*1.16, smoothstep(.0, .064, sdm)); hc = mix(hc, vec3(2.04,.88,.08), .90*exp(-pow(sdm/.018, 2.)));",
    "hc0"
)
rep(
    "else if (pi6 == 1) { hc = mix(vec3(.03,.16,.92), vec3(.48,.92,1.06), smoothstep(.04, .30, coO)*(1. - smoothstep(.42, .68, coO))); hc = mix(hc, vec3(1.12,1.18,1.22), smoothstep(.40, .74, coO)); hc = mix(vec3(1.06,1.12,1.18), hc, ed); hc = mix(hc, vec3(1.18,1.20,1.22), .96*exp(-pow(sdm/.042, 2.))); }",
    "else if (pi6 == 1) { hc = mix(vec3(.03,.20,.92), vec3(.48,1.06,1.06), smoothstep(.04, .30, coO)*(1. - smoothstep(.42, .68, coO))); hc = mix(hc, vec3(1.12,1.32,1.22), smoothstep(.40, .74, coO)); hc = mix(vec3(1.06,1.24,1.18), hc, ed); hc = mix(hc, vec3(1.18,1.32,1.22), .96*exp(-pow(sdm/.042, 2.))); }",
    "hc1"
)
rep(
    "else { hc = mix(vec3(.02,.10,.86), vec3(.28,.78,1.10), smoothstep(.04, .34, coO)*(1. - smoothstep(.44, .74, coO))); hc = mix(hc, vec3(.88,1.08,1.18), smoothstep(.44, .78, coO)); hc = mix(vec3(.52,.92,1.14), hc, ed); hc = mix(hc, vec3(.86,1.10,1.20), .92*exp(-pow(sdm/.042, 2.))); }",
    "else { hc = mix(vec3(.02,.15,1.06), vec3(.31,1.02,1.36), smoothstep(.04, .34, coO)*(1. - smoothstep(.44, .74, coO))); hc = mix(hc, vec3(.94,1.30,1.42), smoothstep(.44, .78, coO)); hc = mix(vec3(.54,1.14,1.40), hc, ed); hc = mix(hc, vec3(.91,1.32,1.44), .92*exp(-pow(sdm/.042, 2.))); }",
    "hc2"
)
rep(
    "vec3 dhot  = pi6==3 ? vec3(.14,.08,2.50) : (pi6==4 ? vec3(1.24,.10,.10) : vec3(1.32,.30,.04));",
    "vec3 dhot  = pi6==3 ? vec3(.14,.04,2.40) : (pi6==4 ? vec3(1.20,.08,.06) : vec3(1.42,.20,.01));",
    "dhot"
)

# 7. SPG & APF
rep(
    "const float SPG[6] = float[6](0.622,0.610,0.522,1.150,1.415,1.575);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](2.000,1.580,1.240,0.440,0.850,1.140);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v5z.js', 'w').write(src)
print('Patched visual.v5z.js (FROZEN) OK')
