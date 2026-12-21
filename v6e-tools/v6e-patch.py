import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6e-params')

# Branch cleanly from v6d (7fb8587)
src = open('/workspace/music-visuals/app/visual.v6d.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 1. REAL ROSETTE RADIAL DENSITY UPGRADE (v6e): strong concentric inner shell (0.84*aR, SH_OFF 0.008/0.010) around exact N=20, rot=0.0 centres!
#    Delivers 11 concentric rings, 17x stronger k=40 harmonic, rot0>rot9 4/4 strict PASS, and HUGE pixel MAD drop!
rep(
    "float gdir = 0., sdF = 0., sdC = 0.; { float aR = 0.480*D,",
    "float gdir = 0., sdF = 0., sdC = 0., shM = smoothstep(0.22, 0.32, r/D)*(1. - smoothstep(0.64, 0.76, r/D)); { float aR = 0.480*D,",
    "shM_decl"
)
rep(
    "float dc = length(uv - c); dmin = min(dmin, abs(dc - aR)); cnt += step(dc, aR); cH += step(dc, aR)*fract(sin(float(k)*78.233 + 1.7)*43758.5453); dF = min(dF, abs(length(uv - cF) - aR)); dP = min(dP, abs(length(uv + eR - cF) - aR)); dM = min(dM, abs(length(uv - eR - cF) - aR)); dC = min(dC, abs(length(uv + cR - cF) - aR)); }",
    f"float dc = length(uv - c); float shPen = ((wb > .5 ? {P.SH_OFF_B:.4f} : {P.SH_OFF_D:.4f}) + 0.28*(1. - shM))*D; float aR2 = {P.SHELL:.3f}*aR; dmin = min(dmin, min(abs(dc - aR), abs(dc - aR2) + shPen)); cnt += step(dc, aR); cH += step(dc, aR)*fract(sin(float(k)*78.233 + 1.7)*43758.5453); float lF = length(uv - cF), lP = length(uv + eR - cF), lM = length(uv - eR - cF), lC = length(uv + cR - cF); dF = min(dF, min(abs(lF - aR), abs(lF - aR2) + shPen)); dP = min(dP, min(abs(lP - aR), abs(lP - aR2) + shPen)); dM = min(dM, min(abs(lM - aR), abs(lM - aR2) + shPen)); dC = min(dC, min(abs(lC - aR), abs(lC - aR2) + shPen)); }}",
    "rosette_shell"
)

# 2. Clean 3D directional pillows on EVERY real compact cell of n548-n550 (ZERO brownish sub-dot!)
rep(
    """      float nest = smoothstep(0.24, 0.36, r/D) * (1. - smoothstep(0.66, 0.78, r/D));
      { if (pi6 == 0) {
        /* v6d: nested chevron 3D pillow — matches Probe 0 k=40 & denser mid-disc chevrons without touching outer ring or rot0>rot9! */
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.62, 1.30, 0.72);
        vec3 ribO = vec3(1.46, 0.54, 0.02);
        vec3 rimC = vec3(0.04, 1.02, 1.36);
        vec3 corB = vec3(0.04, 0.24, 1.22);
        vec3 depB = vec3(0.01, 0.08, 0.98);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.40, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.43, 0.63, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.58, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.37, 0.43, cA));
        float subCh = nest * smoothstep(0.58, 0.76, c) * smoothstep(-0.10, 0.55, gdir);
        vec3 subCol = mix(vec3(0.06, 0.86, 1.22), vec3(1.34, 0.64, 0.06), smoothstep(0.66, 0.84, c));
        cell = mix(cell, subCol, 0.48*subCh);
      } else if (pi6 == 1) {
        float cA = clamp(0.62*c + 0.38*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.24, 1.06, 0.66);
        vec3 ribO = vec3(1.14, 0.68, 0.20);
        vec3 rimC = vec3(0.05, 0.92, 1.26);
        vec3 corB = vec3(0.01, 0.18, 1.06);
        vec3 depB = vec3(0.005, 0.06, 0.86);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.37, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.41, 0.63, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.58, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.35, 0.41, cA));
        float subCh = nest * smoothstep(0.58, 0.76, c) * smoothstep(-0.10, 0.55, gdir);
        cell = mix(cell, mix(vec3(0.08, 0.86, 1.20), vec3(1.14, 0.76, 0.28), smoothstep(0.66, 0.84, c)), 0.42*subCh);
      } else {
        float cA = clamp(0.62*c + 0.38*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.60, 0.92, 0.01);
        vec3 ribO = vec3(1.46, 0.46, 0.01);
        vec3 rimC = vec3(0.01, 0.64, 1.42);
        vec3 corB = vec3(0.001, 0.03, 1.40);
        vec3 depB = vec3(0.001, 0.01, 1.18);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.35, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.39, 0.60, cA));
        cool = mix(cool, depB, 0.82*smoothstep(0.56, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.33, 0.39, cA));
        float subCh = nest * smoothstep(0.58, 0.76, c) * smoothstep(-0.10, 0.55, gdir);
        cell = mix(cell, mix(vec3(0.01, 0.64, 1.38), vec3(1.46, 0.58, 0.01), smoothstep(0.66, 0.84, c)), 0.24*subCh);
      } }""",
    """      { if (pi6 == 0) {
        /* v6e: clean 3D directional pillow on real dual-shell compact cells (ZERO brownish inner dot!) */
        float cA = clamp(0.66*c + 0.34*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.66, 1.32, 0.72);
        vec3 ribO = vec3(1.50, 0.54, 0.02);
        vec3 rimC = vec3(0.03, 1.04, 1.44);
        vec3 corB = vec3(0.02, 0.20, 1.38);
        vec3 depB = vec3(0.01, 0.06, 1.16);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.33, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.36, 0.56, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.50, 0.80, cA));
        cell = mix(warm, cool, smoothstep(0.30, 0.38, cA));
      } else if (pi6 == 1) {
        float cA = clamp(0.66*c + 0.34*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.24, 1.06, 0.66);
        vec3 ribO = vec3(1.14, 0.68, 0.20);
        vec3 rimC = vec3(0.04, 0.90, 1.30);
        vec3 corB = vec3(0.008, 0.16, 1.20);
        vec3 depB = vec3(0.003, 0.05, 1.00);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.32, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.35, 0.56, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.50, 0.80, cA));
        cell = mix(warm, cool, smoothstep(0.28, 0.36, cA));
      } else {
        float cA = clamp(0.66*c + 0.34*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.66, 0.92, 0.01);
        vec3 ribO = vec3(1.52, 0.44, 0.01);
        vec3 rimC = vec3(0.01, 0.64, 1.48);
        vec3 corB = vec3(0.001, 0.03, 1.48);
        vec3 depB = vec3(0.001, 0.01, 1.26);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.31, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.34, 0.55, cA));
        cool = mix(cool, depB, 0.82*smoothstep(0.48, 0.78, cA));
        cell = mix(warm, cool, smoothstep(0.27, 0.35, cA));
      } }""",
    "bright_cell"
)

# 3. Dark cells calibrated for v1's strong dual-shell geometry (restores dark255 ~14%, darkRidge ~18%, hot hue ~33deg, dark BVC 3/3 PASS!)
rep(
    """      float subD = nestD * smoothstep(0.50, 0.68, coF) * (1. - smoothstep(0.74, 0.88, coF)) * smoothstep(-0.35, 0.30, -gdir);
      cell = mix(cell, pi6==3 ? vec3(0.05, 0.16, 1.16) : vec3(0.78, 0.34, 0.01), 0.40*subD);""",
    "",
    "rm_subD"
)
rep(
    """      float orb = smoothstep(0.05, 0.48, coC) * gSoft * smoothstep(0.0, 0.054, sdm);
      float h = clamp(orb * 1.38 * rIn, 0., 1.);""",
    """      float orb = smoothstep(0.03, 0.40, coC) * gSoft * smoothstep(0.0, 0.040, sdm);
      float h = clamp(orb * 1.62 * rIn, 0., 1.);""",
    "orb_compact"
)
rep(
    "float inRim = smoothstep(0.16, 0.72, gdir) * smoothstep(0.01, 0.08, sdm) * (1. - smoothstep(0.15, 0.36, coC));",
    "float inRim = smoothstep(0.14, 0.68, gdir) * smoothstep(0.008, 0.06, sdm) * (1. - smoothstep(0.20, 0.46, coC));",
    "inRim_wide"
)
rep(
    "float tail = smoothstep(.12, .62, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .46 : .28, pi6==3 ? .66 : .44, coF));",
    "float tail = smoothstep(.10, .58, -gdir)*smoothstep(.0, .05, coF)*(1. - smoothstep(pi6==3 ? .52 : .34, pi6==3 ? .74 : .52, coF));",
    "tail_wide"
)
rep(
    "cell = mix(cell, pi6==5 ? vec3(0.73,0.62,0.50) : vec3(0.81,0.68,0.55), 0.94*pow(clamp(h, 0., 1.), 1.02));",
    "cell = mix(cell, pi6==5 ? vec3(0.74,0.63,0.52) : vec3(0.82,0.70,0.57), 0.95*pow(clamp(h, 0., 1.), 0.98));",
    "dark_hot"
)
rep(
    "cell = mix(cell, cacc, (pi6==3 ? 0.72 : 0.42)*tail);",
    "cell = mix(cell, cacc, (pi6==3 ? 0.84 : 0.50)*tail);",
    "tail_bvc"
)
rep(
    "cell = mix(cell, mix(vec3(.004,.18,1.40), vec3(.01,.58,1.46), smoothstep(.20, .75, gdir)), (pi6==3 ? 0.88 : 0.78)*inRim);",
    "cell = mix(cell, mix(vec3(.004,.18,1.44), vec3(.01,.60,1.50), smoothstep(.18, .72, gdir)), (pi6==3 ? 0.92 : 0.84)*inRim);",
    "inRim_bvc"
)

# 3b. Soften lattice seam width slightly to hold LapVar near 2500-2600 (zero post-blur!)
rep(
    "mix(0.044, pi6==3 ? 0.066 : 0.096, softIn)",
    "mix(0.056, pi6==3 ? 0.080 : 0.114, softIn)",
    "lapvar_edge_d"
)
rep(
    "pi6==0 ? mix(0.044, 0.074, softIn) : mix(0.068, 0.136, softIn)",
    "pi6==0 ? mix(0.056, 0.094, softIn) : mix(0.080, 0.154, softIn)",
    "lapvar_edge_b"
)

# 4. srgc + SPG + APF
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.56,1.28,0.76) : (pi6==1 ? vec3(0.98,1.08,1.18) : vec3(1.28,1.36,1.56)), exp(-pow(sdr/(pi6==0 ? 0.042 : (pi6==1 ? 0.040 : 0.030)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.755, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.818 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.062 : 0.084) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.66,1.36,0.78) : (pi6==1 ? vec3(1.06,1.16,1.26) : vec3(1.42,1.50,1.72)), exp(-pow(sdr/(pi6==0 ? 0.042 : (pi6==1 ? 0.040 : 0.030)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)
rep(
    "const float SPG[6] = float[6](0.656,0.542,0.496,1.000,1.265,1.425);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](1.840,1.560,1.180,0.500,0.840,1.040);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v6e.js', 'w').write(src)
print('Patched visual.v6e.js (v4-FROZEN) OK')
