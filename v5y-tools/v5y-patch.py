import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v5y-params')

# Branch from v5x (bbd7c73)
src = open('/workspace/music-visuals/app/visual.v5x.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 0. Shift inward orb offset cR slightly further inward (-0.030 -> -0.038*D) for clear inward-biased radial orb on dark cells
rep(
    "vec2 nR = normalize(uv + 1e-6), eR = nR*0.0220*D, cR = nR*-0.0300*D;",
    "vec2 nR = normalize(uv + 1e-6), eR = nR*0.0220*D, cR = nR*(wb > .5 ? -0.0300 : -0.0380)*D;",
    "cR"
)

# 1. Deep saturated crimson-scarlet dark bodies (sat >= 0.85, controlled R for dark any255 13.5-14.8%)
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.625,0.090,0.001),vec3(0.625,0.090,0.001),vec3(0.625,0.090,0.001),vec3(0.625,0.090,0.001),vec3(0.650,0.175,0.001),vec3(0.630,0.215,0.001));",
    "const vec3 DBD[6] = vec3[6](vec3(0.520,0.084,0.001),vec3(0.520,0.084,0.001),vec3(0.520,0.084,0.001),vec3(0.520,0.084,0.001),vec3(0.545,0.168,0.001),vec3(0.525,0.208,0.001));",
    "DBD"
)

# 2. HUE-STEPPED ~45-50% WIDE RIB PILLOWS on n548 (white-gold -> fiery tangerine -> crisp cyan-teal rim -> electric cobalt core, ZERO lavender!)
#    + crisp saturated cobalt cores on n549/n550 + warm amber-gold inner glow on n550
rep(
    "{ vec3 e0 = pi6==0 ? vec3(.08,.92,1.18) : (pi6==1 ? vec3(.28,.80,1.20) : vec3(.18,.70,1.16)); vec3 midC = pi6==0 ? vec3(.02,.68,1.24) : (pi6==1 ? vec3(.003,.16,1.34) : vec3(.001,.09,1.34)); vec3 deepC = pi6==0 ? vec3(.002,.09,1.22) : vec3(.001,.006,1.40); cell = mix(e0, midC, smoothstep(0., pi6==0 ? 0.32 : 0.24, c)); cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==0 ? 0.48 : 0.38)); cell = mix(cell, deepC, 0.80*pow(clamp(c, 0., 1.), 1.25)); float mr = smoothstep(.18, .32, r/D)*(1. - smoothstep(.68, .80, r/D)); cell = mix(cell, pi6==0 ? vec3(1.18,.88,.22) : (pi6==1 ? vec3(.74,.96,1.) : vec3(1.34,.82,.26)), (pi6==0 ? 0.22 : (pi6==1 ? 0.20 : 0.48))*mr*smoothstep(-.05, .82, -gdir)*4.*c*(1. - c)*(1. - .5*c)); }",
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
    "bright_cell"
)

# 3. TRUE ROUND INWARD-BIASED RADIAL ORB on n551-n553 (replaces vertex triangle!) + calmer royal-blue outer wrap + deep crimson body
rep(
    """      float gSm = smoothstep(.08, .80, gdir);
      float bulb = smoothstep(.04, .42, coC)*(1. - 0.30*smoothstep(.58, .92, coF));
      float h = clamp(pow(clamp(bulb*1.68, 0., 1.), 0.78)*gSm*smoothstep(.0, .08, sdm), 0., 1.);   /* v5x: tight round inward-biased high-sat radial bulb */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .58 : .42, pi6==3 ? .78 : .60, coF));
      cell = mix(vec3(.30,.012,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.42)); cell = mix(cell, pi6==5 ? vec3(.70,.32,.001) : vec3(.72,.34,.001), 0.22*pow(clamp(coF, 0., 1.), 1.32));
      cell = mix(cell, vec3(0.86,.62,.01), 0.92*pow(clamp(h, 0., 1.), 1.06));
      cell = mix(cell, pi6==5 ? vec3(0.76,0.74,0.67) : vec3(0.86,0.84,0.76), 0.98*pow(clamp(h, 0., 1.), 1.18));""",
    """      float gSoft = smoothstep(-0.32, 0.52, gdir);
      float orb = smoothstep(0.14, 0.70, coC) * gSoft * smoothstep(0.0, 0.11, sdm);
      float h = clamp(orb * 1.26, 0., 1.);   /* v5y: true round inward-biased radial orb (zero triangle chord!) */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .58 : .42, pi6==3 ? .78 : .60, coF));
      cell = mix(vec3(.22,.008,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.42)); cell = mix(cell, pi6==5 ? vec3(.62,.28,.001) : vec3(.64,.30,.001), 0.20*pow(clamp(coF, 0., 1.), 1.35));
      cell = mix(cell, vec3(0.86,.58,.01), 0.92*pow(clamp(h, 0., 1.), 0.86));
      cell = mix(cell, pi6==5 ? vec3(0.66,0.64,0.60) : vec3(0.74,0.71,0.66), 0.98*pow(clamp(h, 0., 1.), 1.06));""",
    "dark_cell"
)

# 4. Tight rib-spine blend on n548 (cell carries the hue-stepped orange pillow -> ZERO orange+blue RGB lerp!)
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.280,0.600,0.060) : (pi6==1 ? vec3(0.250,0.810,1.130) : vec3(0.185,0.730,1.090))) : mix(SDL[pi6]*(pi6==3 ? 0.28 : 0.46), vec3(0.030,0.220,1.240), smoothstep(.00, .42, -gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? (pi6==0 ? mix(0.092, 0.172, softIn) : mix(0.078, 0.154, softIn)) : mix(0.076, pi6==3 ? 0.128 : 0.138, softIn)), sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.560,1.260,0.760) : (pi6==1 ? vec3(0.360,0.860,1.160) : vec3(0.220,0.760,1.120))) : mix(SDL[pi6]*(pi6==3 ? 0.24 : 0.42), vec3(0.028,0.200,1.240), smoothstep(.00, .42, -gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? (pi6==0 ? mix(0.052, 0.088, softIn) : mix(0.080, 0.158, softIn)) : mix(0.076, pi6==3 ? 0.128 : 0.138, softIn)), sdm));",
    "lcol_gm"
)

# 5. Tight white-gold spine highlight on n548 (stays inside the orange pillow -> zero blue overlap!)
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.38,1.06,0.76) : (pi6==1 ? vec3(0.88,1.04,1.24) : vec3(0.94,1.06,1.18)), exp(-pow(sdr/(pi6==0 ? 0.056 : 0.052), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.680, exp(-pow(sdr/0.084, 2.))), (wb > .5 ? 0.805 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.098 : 0.092) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.60,1.34,0.96) : (pi6==1 ? vec3(0.90,1.05,1.24) : vec3(0.96,1.06,1.16)), exp(-pow(sdr/(pi6==0 ? 0.042 : 0.054), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.082, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)

# 6. Outer ring MAE <= 13.5 & r=.90 >= 32.5 on pi6==0
rep(
    "hc = mix(vec3(.00,.00,.00), hc*1.03, smoothstep(.0, .086, sdm)); hc = mix(hc, vec3(1.84,.80,.08), .84*exp(-pow(sdm/.025, 2.)));",
    "hc = mix(vec3(.00,.00,.00), hc*1.18, smoothstep(.0, .072, sdm)); hc = mix(hc, vec3(2.10,.90,.09), .90*exp(-pow(sdm/.020, 2.)));",
    "hc0"
)

# 7. SPG & APF
rep(
    "const float SPG[6] = float[6](0.734,0.636,0.548,1.045,1.275,1.435);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](1.980,1.600,1.240,0.440,0.850,1.140);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v5y.js', 'w').write(src)
print('Patched visual.v5y.js (v3) OK')
