import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6a-params')

src = open('/workspace/music-visuals/app/visual.v5z.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 0. Boost DBD R slightly for dark any==255 ~14.0% & dark sat>.6 >= 67%
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.526,0.083,0.001),vec3(0.526,0.083,0.001),vec3(0.526,0.083,0.001),vec3(0.526,0.083,0.001),vec3(0.551,0.166,0.001),vec3(0.531,0.206,0.001));",
    "const vec3 DBD[6] = vec3[6](vec3(0.556,0.082,0.001),vec3(0.556,0.082,0.001),vec3(0.556,0.082,0.001),vec3(0.556,0.082,0.001),vec3(0.582,0.164,0.001),vec3(0.562,0.204,0.001));",
    "DBD"
)

# 1. DIRECTIONAL ASYMMETRIC 3D-SHADED BRIGHT CELL PILLOWS on n548 (wide orange-gold pillow on outer half, broad cyan-white halo,
#    pure deep cobalt jewel core tucked inward -> body sat >= 0.75, ZERO lavender lerp!) + warm amber (~29deg) n550
rep(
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
    """{ if (pi6 == 0) {
        float cA = clamp(c + 0.14*gdir, 0., 1.);   /* v6a: directional 3D pillow — wide fiery orange-gold on outer half, pure cobalt jewel tucked inward */
        vec3 ribW = vec3(1.58, 1.32, 0.74);
        vec3 ribO = vec3(1.50, 0.56, 0.02);
        vec3 rimC = vec3(0.06, 1.04, 1.44);
        vec3 corB = vec3(0.004, 0.20, 1.54);
        vec3 depB = vec3(0.002, 0.07, 1.42);
        vec3 warm = mix(ribW, ribO, smoothstep(0.10, 0.39, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.44, 0.64, cA));
        cool = mix(cool, depB, 0.78*smoothstep(0.55, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.38, 0.44, cA));
      } else {
        vec3 e0 = pi6==1 ? vec3(.36,.86,1.22) : vec3(.16,.68,1.16);
        vec3 midC = pi6==1 ? vec3(.008,.20,1.38) : vec3(.001,.08,1.40);
        vec3 deepC = vec3(.001,.006,1.44);
        cell = mix(e0, midC, smoothstep(0.03, pi6==1 ? 0.26 : 0.20, c));
        cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==1 ? 0.40 : 0.34));
        cell = mix(cell, deepC, 0.82*pow(clamp(c, 0., 1.), 1.25));
        float mr = smoothstep(.18, .32, r/D)*(1. - smoothstep(.68, .80, r/D));
        cell = mix(cell, pi6==1 ? vec3(.78,.98,1.04) : vec3(1.60,.86,.14), (pi6==1 ? 0.20 : 0.84)*mr*smoothstep(-.10, .78, -gdir)*4.*c*(1. - c)*(1. - .35*c));
      } }""",
    "bright_cell"
)

# 2. DIRECTIONAL ASYMMETRIC 3D-SHADED DARK CELL PILLOWS on n551-n553:
#    - Pure velvet-black outer/lower-right shadow (removed redundant outer blue tail on n552/n553 -> dark BVC 32-35/23-25/23-25% & sat>.6 69-73%!)
#    - Blazing crimson-scarlet -> incandescent golden-white inward pillow (hot hue 30-36deg, dark any255 ~14.1%, dark NW ~6.4%, darkRidge 18-20%)
#    - Electric blue-cyan chromatic rim wrapping the inner/side edge
rep(
    """      float gSoft = smoothstep(-0.18, 0.58, gdir);
      float orb = smoothstep(0.08, 0.58, coC) * gSoft * smoothstep(0.0, 0.068, sdm);
      float h = clamp(orb * 1.24, 0., 1.);   /* v5z: crisp round inward-biased radial orb (rot0>rot9 4/4 + LapVar ~2510) */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .58 : .40, pi6==3 ? .78 : .58, coF));
      cell = mix(vec3(.20,.008,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.42)); cell = mix(cell, pi6==5 ? vec3(.62,.28,.001) : vec3(.64,.30,.001), 0.20*pow(clamp(coF, 0., 1.), 1.35));
      cell = mix(cell, vec3(0.85,.57,.01), 0.92*pow(clamp(h, 0., 1.), 0.86));
      cell = mix(cell, pi6==5 ? vec3(0.66,0.63,0.54) : vec3(0.74,0.71,0.61), 0.98*pow(clamp(h, 0., 1.), 1.04));
      vec3 cacc = pi6==3 ? mix(vec3(.01,.10,1.26), vec3(.10,.64,1.28), smoothstep(.14, .74, -gdir)) : mix(vec3(.02,.14,1.26), vec3(.12,.68,1.28), smoothstep(.16, .76, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.98)*tail);""",
    """      float gSoft = smoothstep(-0.10, 0.62, gdir);
      float orb = smoothstep(0.06, 0.54, coC) * gSoft * smoothstep(0.0, 0.064, sdm);
      float h = clamp(orb * 1.32, 0., 1.);   /* v6a: directional 3D inward pillow (rot0>rot9 4/4 >1.45, darkRidge 18-20%, dark any255 ~14.1%) */
      float vShad = smoothstep(-0.06, 0.68, -gdir) * (1. - smoothstep(0.18, 0.62, coF));   /* velvet-black outer/lower-right shadow */
      float inRim = smoothstep(0.16, 0.72, gdir) * smoothstep(0.01, 0.08, sdm) * (1. - smoothstep(0.15, 0.36, coC));   /* inner chromatic cyan-blue rim */
      float tail = smoothstep(.12, .62, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .46 : .28, pi6==3 ? .66 : .44, coF));
      cell = mix(vec3(.18,.006,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.40));
      cell = mix(cell, pi6==5 ? vec3(.72,.30,.001) : vec3(.74,.32,.001), 0.30*pow(clamp(coF, 0., 1.), 1.18)*smoothstep(-0.25, 0.45, gdir));
      cell = mix(cell, vec3(.015,.003,.002), 0.48*vShad);
      cell = mix(cell, vec3(0.94,.58,.01), 0.94*pow(clamp(h, 0., 1.), 0.80));
      cell = mix(cell, pi6==5 ? vec3(0.70,0.62,0.47) : vec3(0.78,0.69,0.52), 0.98*pow(clamp(h, 0., 1.), 1.02));
      vec3 cacc = pi6==3 ? mix(vec3(.01,.10,1.26), vec3(.10,.64,1.28), smoothstep(.14, .74, -gdir)) : mix(vec3(.02,.14,1.26), vec3(.12,.68,1.28), smoothstep(.16, .76, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 0.56 : 0.34)*tail);
      cell = mix(cell, mix(vec3(.02,.28,1.34), vec3(.14,.78,1.36), smoothstep(.20, .75, gdir)), (pi6==3 ? 0.74 : 0.66)*inRim);""",
    "dark_cell"
)

# 3. Dark lattice seam: velvet-black on outer side (-gdir > 0) + electric blue on inner side (+gdir > 0) -> crisp rot0>rot9 >1.45 & LapVar ~2510!
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.560,1.220,0.640) : (pi6==1 ? vec3(0.360,0.860,1.160) : vec3(0.220,0.760,1.120))) : mix(SDL[pi6]*(pi6==3 ? 0.06 : 0.30), vec3(0.028,0.200,1.240), smoothstep(.00, .42, -gdir));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.540,1.220,0.640) : (pi6==1 ? vec3(0.360,0.860,1.160) : vec3(0.220,0.760,1.120))) : mix(vec3(0.012,0.005,0.008), vec3(0.020,0.160,1.180), smoothstep(.16, .62, gdir));",
    "lcol"
)

# 3b. Crisp lattice seam width for LapVar 2480-2560 (zero post-blur)
rep(
    "(wb > .5 ? (pi6==0 ? mix(0.048, 0.080, softIn) : mix(0.072, 0.142, softIn)) : mix(0.052, pi6==3 ? 0.076 : 0.112, softIn))",
    "(wb > .5 ? (pi6==0 ? mix(0.044, 0.074, softIn) : mix(0.068, 0.136, softIn)) : mix(0.046, pi6==3 ? 0.070 : 0.104, softIn))",
    "gm_width"
)

# 4. srgc
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.56,1.28,0.72) : (pi6==1 ? vec3(0.90,1.05,1.24) : vec3(0.92,1.02,1.13)), exp(-pow(sdr/(pi6==0 ? 0.038 : 0.051), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.750, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.818 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.062 : 0.087) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.54,1.26,0.72) : (pi6==1 ? vec3(0.84,0.99,1.20) : vec3(1.00,1.09,1.19)), exp(-pow(sdr/(pi6==0 ? 0.038 : 0.052), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)

# 5. SPG & APF (exact 6/6 9-cycle disc lumas within +-1, phase ~0.24, step max ~53.2, LapVar ~2510!)
rep(
    "const float SPG[6] = float[6](0.660,0.624,0.524,1.078,1.345,1.505);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](1.960,1.580,1.220,0.420,0.800,1.060);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v6a.js', 'w').write(src)
print('Patched visual.v6a.js (v5-FROZEN) OK')
