import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6k-params')

src = open('/workspace/music-visuals/app/visual.v6j.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 1. Exact 6/6 9-cycle luma centering -> 129/107/90 · 79/99/110 +-1, meanL ~74.0!
rep(
    "const float SPG[6] = float[6](0.556,0.474,0.386,1.220,1.890,2.240);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)

# 2. Warm n552/n553 hot core hue -> 33deg (sat 0.58, hot-in 67.6%)
rep(
    """      cell = mix(cell, vec3(1.04,.68,.01), 0.94*pow(clamp(h, 0., 1.), 0.74));
      cell = mix(cell, pi6==5 ? vec3(0.86,0.62,0.18) : vec3(0.94,0.70,0.22), 0.93*pow(clamp(h, 0., 1.), 0.96));""",
    """      cell = mix(cell, vec3(1.04,.84,.01), 0.94*pow(clamp(h, 0., 1.), 0.74));
      cell = mix(cell, pi6==5 ? vec3(0.88,0.76,0.18) : vec3(0.96,0.82,0.20), 0.93*pow(clamp(h, 0., 1.), 0.96));""",
    "dark_hot_hue"
)

# 3. Trim residual cool blue-white inner-edge bleed inside r .30-.80 on n552/553 + dial LapVar ~2600 + n549_NW ~10.3% + bright any==255 ~15.1%!
rep(
    "mix(vec3(0.080,0.002,0.001), vec3(0.008,0.140,1.280), smoothstep(.14, .60, gdir))",
    "mix(vec3(0.080,0.002,0.001), pi6==3 ? vec3(0.008,0.140,1.280) : vec3(0.006,0.055,0.860), smoothstep(.14, .60, gdir))",
    "trim_n552_cool_bleed"
)
rep(
    "(pi6==0 ? mix(0.048, 0.074, softIn) : mix(0.120, 0.196, softIn)) + 0.30*pow(1. - smoothstep(0.05, 0.58, r/D), 1.5)",
    "(pi6==0 ? mix(0.054, 0.082, softIn) : mix(0.128, 0.208, softIn)) + 0.31*pow(1. - smoothstep(0.05, 0.58, r/D), 1.5)",
    "lapvar_seam_b"
)
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.74,1.32,0.68) : (pi6==1 ? vec3(0.86,1.12,1.28) : vec3(1.42,1.50,1.72)), exp(-pow(sdr/(pi6==0 ? 0.042 : (pi6==1 ? 0.040 : 0.030)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 2.280, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.855 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.052 : 0.074) : SRW[pi6]), 2.)));",
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.80,1.34,0.66) : (pi6==1 ? vec3(0.85,1.11,1.27) : vec3(1.37,1.47,1.69)), exp(-pow(sdr/(pi6==0 ? 0.044 : (pi6==1 ? 0.043 : 0.036)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, pi6==0 ? 2.360 : 2.135, exp(-pow(sdr/(pi6==0 ? 0.078 : 0.089), 2.))), (wb > .5 ? (pi6==0 ? 0.855 : 0.826) : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.054 : (pi6==1 ? 0.072 : 0.083)) : SRW[pi6]), 2.)));",
    "lapvar_ridge_b"
)

# 4. Fiery red-orange n548 outer rim (zero flat lemon-yellow clip!) + RING MAE <= 7.3!
rep(
    "float ed = smoothstep(.0, .084, sdm);",
    "float ed = smoothstep(.0, .104, sdm);",
    "outer_ed"
)
rep(
    "if (pi6 == 0) { hc = mix(vec3(1.98,.50,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.94,.72,.04), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(1.86,.88,.12), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.16, smoothstep(.0, .064, sdm)); hc = mix(hc, vec3(2.04,.74,.04), .90*exp(-pow(sdm/.018, 2.))); }",
    "if (pi6 == 0) { hc = mix(vec3(2.06,.45,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(2.04,.66,.03), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(2.00,.76,.08), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.16, smoothstep(.0, .072, sdm)); hc = mix(hc, vec3(2.10,.66,.03), .88*exp(-pow(sdm/.020, 2.))); }",
    "n548_fiery_outer"
)

# 5. SPGR + fiery red-orange apex G-shoulder on n548 (r>0.88) + dark shoulder 0.69 + 0.50*gx (RING MAE <= 7.4, dark any==255 = 14.3%!)
rep(
    "const float SPGR[6] = float[6](0.620,0.638,0.674,0.455,0.386,0.488); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); float shM = 1. - smoothstep(0.74, 0.84, r/D); vec3 gx = gm*gUse; gm = wb > .5 ? min(gx, vec3(1.)) : min(mix(gx, gx / (0.72 + 0.44*gx), shM), vec3(1.));",
    f"const float SPGR[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG_RING)}); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); float shM = 1. - smoothstep(0.74, 0.84, r/D); vec3 gx = gm*gUse; if (pi6 == 0) {{ float oG = smoothstep(0.88, 0.96, r/D); gx.g = mix(gx.g, gx.g / (0.92 + 0.28*gx.g), oG); }} gm = wb > .5 ? min(gx, vec3(1.)) : min(mix(gx, gx / (0.69 + 0.50*gx), shM), vec3(1.));",
    "spgr_and_shoulders"
)

open('/workspace/music-visuals/app/visual.v6k.js', 'w').write(src)
print('Patched visual.v6k.js (FINAL frozen v6k) OK')
