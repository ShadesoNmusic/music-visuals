import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6c-params')

# Branch cleanly from v6b (2a0afe4)
src = open('/workspace/music-visuals/app/visual.v6b.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 0. Boost DBD R slightly (+0.032) for dark any==255 ~14.0% & rich crimson sat>.6 74/70/68%
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.580,0.080,0.001),vec3(0.580,0.080,0.001),vec3(0.580,0.080,0.001),vec3(0.580,0.080,0.001),vec3(0.606,0.162,0.001),vec3(0.586,0.202,0.001));",
    "const vec3 DBD[6] = vec3[6](vec3(0.612,0.078,0.001),vec3(0.612,0.078,0.001),vec3(0.612,0.078,0.001),vec3(0.612,0.078,0.001),vec3(0.638,0.158,0.001),vec3(0.618,0.198,0.001));",
    "DBD"
)

# 1. TRUE directional 3D cell pillows on n548-n550 (crisp transition for LapVar 2480+, n548 body sat 0.74, n550 sat>.6 >=64%)
rep(
    """      { if (pi6 == 0) {
        float cA = clamp(c + 0.13*gdir, 0., 1.);   /* v6b: wide outer orange-gold pillow + broad turquoise-cyan halo + compact cobalt core */
        vec3 ribW = vec3(1.56, 1.30, 0.74);
        vec3 ribO = vec3(1.50, 0.56, 0.02);
        vec3 rimC = vec3(0.03, 1.06, 1.46);
        vec3 corB = vec3(0.003, 0.20, 1.56);
        vec3 depB = vec3(0.002, 0.06, 1.44);
        vec3 warm = mix(ribW, ribO, smoothstep(0.10, 0.39, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.44, 0.64, cA));
        cool = mix(cool, depB, 0.78*smoothstep(0.56, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.38, 0.44, cA));
      } else {
        vec3 e0 = pi6==1 ? vec3(.32,.84,1.22) : vec3(.08,.54,1.20);
        vec3 midC = pi6==1 ? vec3(.006,.18,1.40) : vec3(.001,.05,1.46);
        vec3 deepC = vec3(.001,.004,1.48);
        cell = mix(e0, midC, smoothstep(0.03, pi6==1 ? 0.24 : 0.18, c));
        cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==1 ? 0.38 : 0.32));
        cell = mix(cell, deepC, 0.84*pow(clamp(c, 0., 1.), 1.22));
        float mr = smoothstep(.18, .32, r/D)*(1. - smoothstep(.68, .80, r/D));
        cell = mix(cell, pi6==1 ? vec3(.74,.96,1.04) : vec3(1.66,.86,.12), (pi6==1 ? 0.18 : 0.88)*mr*smoothstep(-.10, .78, -gdir)*4.*c*(1. - c)*(1. - .35*c));
      } }""",
    """      { if (pi6 == 0) {
        /* v6c: true directional 3D pillow — broad outer glowing orange-gold cushion + wide turquoise-cyan shoulder + compact deep-cobalt inner pocket */
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.58, 1.32, 0.72);
        vec3 ribO = vec3(1.52, 0.56, 0.02);
        vec3 rimC = vec3(0.04, 1.08, 1.44);
        vec3 corB = vec3(0.05, 0.24, 1.34);
        vec3 depB = vec3(0.02, 0.08, 1.18);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.40, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.43, 0.63, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.58, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.37, 0.43, cA));
      } else if (pi6 == 1) {
        /* v6c n549: warm golden-cream outer pillow + wide turquoise-cyan shoulder + compact deep-navy pocket (kills B=244 wash!) */
        float cA = clamp(0.62*c + 0.38*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.24, 1.06, 0.66);
        vec3 ribO = vec3(1.16, 0.70, 0.20);
        vec3 rimC = vec3(0.05, 0.94, 1.30);
        vec3 corB = vec3(0.004, 0.15, 1.18);
        vec3 depB = vec3(0.002, 0.04, 0.98);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.37, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.41, 0.63, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.58, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.35, 0.41, cA));
      } else {
        /* v6c n550: warm amber-gold outer pillow + electric cyan shoulder + compact deep-cobalt pocket (sat>.6 >= 64%) */
        float cA = clamp(0.62*c + 0.38*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.50, 0.94, 0.10);
        vec3 ribO = vec3(1.36, 0.50, 0.01);
        vec3 rimC = vec3(0.01, 0.70, 1.36);
        vec3 corB = vec3(0.001, 0.04, 1.36);
        vec3 depB = vec3(0.001, 0.01, 1.16);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.35, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.39, 0.60, cA));
        cool = mix(cool, depB, 0.82*smoothstep(0.56, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.33, 0.39, cA));
      } }""",
    "bright_cell"
)

# 2. Round out n551-n553 inner glow + radial hot-inward gradient (dark NW 6.8%, darkRidge 18%, dark any255 14%, dark BVC 3/3 PASS)
rep(
    """      float gSoft = smoothstep(-0.10, 0.62, gdir);
      float orb = smoothstep(0.06, 0.54, coC) * gSoft * smoothstep(0.0, 0.064, sdm);
      float h = clamp(orb * 1.38, 0., 1.);""",
    """      float gSoft = smoothstep(-0.14, 0.56, gdir);
      float rIn = mix(1.36, 0.76, smoothstep(0.34, 0.72, r/D));
      float orb = smoothstep(0.05, 0.48, coC) * gSoft * smoothstep(0.0, 0.054, sdm);
      float h = clamp(orb * 1.40 * rIn, 0., 1.);""",
    "dark_orb"
)
rep(
    """      cell = mix(cell, vec3(0.96,.56,.01), 0.94*pow(clamp(h, 0., 1.), 0.78));
      cell = mix(cell, pi6==5 ? vec3(0.72,0.61,0.49) : vec3(0.80,0.68,0.55), 0.98*pow(clamp(h, 0., 1.), 1.02));
      vec3 cacc = pi6==3 ? mix(vec3(.004,.08,1.32), vec3(.02,.52,1.36), smoothstep(.14, .74, -gdir)) : mix(vec3(.006,.10,1.32), vec3(.03,.56,1.36), smoothstep(.16, .76, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 0.68 : 0.36)*tail);
      cell = mix(cell, mix(vec3(.004,.18,1.38), vec3(.01,.58,1.44), smoothstep(.20, .75, gdir)), (pi6==3 ? 0.84 : 0.72)*inRim);""",
    """      cell = mix(cell, vec3(1.04,.56,.01), 0.94*pow(clamp(h, 0., 1.), 0.76));
      cell = mix(cell, pi6==5 ? vec3(0.71,0.60,0.47) : vec3(0.79,0.66,0.52), 0.95*pow(clamp(h, 0., 1.), 1.02));
      vec3 cacc = pi6==3 ? mix(vec3(.004,.08,1.34), vec3(.02,.52,1.38), smoothstep(.14, .74, -gdir)) : mix(vec3(.006,.10,1.34), vec3(.03,.56,1.38), smoothstep(.16, .76, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 0.72 : 0.42)*tail);
      cell = mix(cell, mix(vec3(.004,.18,1.40), vec3(.01,.58,1.46), smoothstep(.20, .75, gdir)), (pi6==3 ? 0.88 : 0.78)*inRim);""",
    "dark_hot_and_bvc"
)

# 2b. Slightly crisper lattice edge for LapVar 2480-2600 (zero post-blur!)
rep(
    "mix(0.046, pi6==3 ? 0.070 : 0.104, softIn)",
    "mix(0.038, pi6==3 ? 0.058 : 0.086, softIn)",
    "lapvar_edge"
)

# 3. srgc + SPG + APF
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.48,1.24,0.72) : (pi6==1 ? vec3(0.72,0.88,1.12) : vec3(1.16,1.24,1.42)), exp(-pow(sdr/(pi6==0 ? 0.038 : (pi6==1 ? 0.044 : 0.028)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.735, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.812 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.064 : 0.086) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.48,1.26,0.74) : (pi6==1 ? vec3(0.96,1.06,1.16) : vec3(1.24,1.32,1.52)), exp(-pow(sdr/(pi6==0 ? 0.038 : (pi6==1 ? 0.040 : 0.028)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)
rep(
    "const float SPG[6] = float[6](0.646,0.664,0.506,1.080,1.385,1.560);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](1.960,1.600,1.160,0.400,0.800,1.060);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v6c.js', 'w').write(src)
print('Patched visual.v6c.js (v4-FROZEN) OK')
