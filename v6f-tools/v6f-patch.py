import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6f-params')

# Branch cleanly from v6e (b9a50d2)
src = open('/workspace/music-visuals/app/visual.v6e.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 1. SINGLE UNIFIED SLIVER-FREE N=20, rot=0.0 ROSETTE (ZERO slivers, ZERO double-wires, 100% exact rot=0.0 lock at all radii!)
rep(
    """    float gdir = 0., sdF = 0., sdC = 0., shM = smoothstep(0.22, 0.32, r/D)*(1. - smoothstep(0.64, 0.76, r/D)); { float aR = 0.480*D, dmin = 1e3, cnt = 0., dP = 1e3, dM = 1e3, dF = 1e3, dC = 1e3; vec2 nR = normalize(uv + 1e-6), eR = nR*0.0220*D, cR = nR*(wb > .5 ? -0.0300 : -0.0285)*D; for (int k = 0; k < 20; k++) { float th = 6.2831853*float(k)/20., thF = th;   /* v5s: fills follow the rot-0 lines in all phases (9 deg fill offset dropped) */ vec2 cF = aR*vec2(cos(thF), sin(thF));   /* v5s: lines at rot 0 in all phases; the 9 deg dark offset moves only the cell fills */   /* v5s: N equal circles through the centre; static within a phase, dark phases offset half a period */ vec2 c = aR*vec2(cos(th), sin(th)); float dc = length(uv - c); float shPen = ((wb > .5 ? 0.0080 : 0.0100) + 0.28*(1. - shM))*D; float aR2 = 0.840*aR; dmin = min(dmin, min(abs(dc - aR), abs(dc - aR2) + shPen)); cnt += step(dc, aR); cH += step(dc, aR)*fract(sin(float(k)*78.233 + 1.7)*43758.5453); float lF = length(uv - cF), lP = length(uv + eR - cF), lM = length(uv - eR - cF), lC = length(uv + cR - cF); dF = min(dF, min(abs(lF - aR), abs(lF - aR2) + shPen)); dP = min(dP, min(abs(lP - aR), abs(lP - aR2) + shPen)); dM = min(dM, min(abs(lM - aR), abs(lM - aR2) + shPen)); dC = min(dC, min(abs(lC - aR), abs(lC - aR2) + shPen)); }
      float sc0 = 1./clamp(r/D/0.350, 0.120, 1.);
      sdm = dmin/D*5.500*sc0; gdir = clamp((dP - dM)/(2.*0.0220*D), -1., 1.); sdF = dF/D*5.500*sc0; sdC = dC/D*5.500*sc0;""",
    f"""    float gdir = 0., sdF = 0., sdC = 0.; {{ float aR = 0.480*D, ang0 = atan(uv.y, uv.x), uA = 20.0*ang0/6.2831853, radK = {P.RAD_K:.3f};
      float r0 = clamp(r/(2.0*aR), 0., 0.9995), rP = clamp((r + 0.0220*D)/(2.0*aR), 0., 0.9995), rM = clamp(max(r - 0.0220*D, 0.)/(2.0*aR), 0., 0.9995), rC = clamp(max(r + (wb > .5 ? -0.0280 : -0.0265)*D, 0.)/(2.0*aR), 0., 0.9995);
      float F0 = radK*(20.0/6.2831853)*acos(r0), FP = radK*(20.0/6.2831853)*acos(rP), FM = radK*(20.0/6.2831853)*acos(rM), FC = radK*(20.0/6.2831853)*acos(rC);
      float eSc = (6.2831853*max(r, 0.10*D))/20.0*{P.ESC:.3f};
      float dmin = min(abs(fract(uA + F0 + .5) - .5), abs(fract(uA - F0 + .5) - .5))*eSc;
      float dP   = min(abs(fract(uA + FP + .5) - .5), abs(fract(uA - FP + .5) - .5))*eSc;
      float dM   = min(abs(fract(uA + FM + .5) - .5), abs(fract(uA - FM + .5) - .5))*eSc;
      float dC   = min(abs(fract(uA + FC + .5) - .5), abs(fract(uA - FC + .5) - .5))*eSc;
      float dF = dmin, cnt = floor(uA + F0) + floor(uA - F0);
      float sc0 = 1./clamp(r/D/0.350, 0.120, 1.);
      sdm = dmin/D*5.500*sc0; gdir = clamp((dP - dM)/(2.*0.0220*D), -1., 1.); sdF = dF/D*5.500*sc0; sdC = dC/D*5.500*sc0;""",
    "unified_rosette"
)

# 2. Bright cells (n548-n550): clean 3D directional pillows (n548 body sat ~0.73, bright any255 ~15.5%, n550 sat>.6 >=64%)
rep(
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
    """      { if (pi6 == 0) {
        /* v6f: clean 3D directional pillow on unified sliver-free N=20 rot=0.0 lattice */
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.74, 1.42, 0.80);
        vec3 ribO = vec3(1.56, 0.58, 0.02);
        vec3 rimC = vec3(0.04, 1.10, 1.46);
        vec3 corB = vec3(0.08, 0.30, 1.26);
        vec3 depB = vec3(0.03, 0.12, 1.10);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.40, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.42, 0.62, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.56, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.36, 0.44, cA));
      } else if (pi6 == 1) {
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.30, 1.12, 0.70);
        vec3 ribO = vec3(1.18, 0.70, 0.20);
        vec3 rimC = vec3(0.04, 0.94, 1.32);
        vec3 corB = vec3(0.008, 0.16, 1.18);
        vec3 depB = vec3(0.003, 0.05, 0.98);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.36, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.38, 0.58, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.52, 0.82, cA));
        cell = mix(warm, cool, smoothstep(0.32, 0.40, cA));
      } else {
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.70, 0.94, 0.01);
        vec3 ribO = vec3(1.54, 0.44, 0.01);
        vec3 rimC = vec3(0.01, 0.64, 1.52);
        vec3 corB = vec3(0.001, 0.02, 1.54);
        vec3 depB = vec3(0.001, 0.01, 1.30);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.33, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.36, 0.56, cA));
        cool = mix(cool, depB, 0.82*smoothstep(0.50, 0.80, cA));
        cell = mix(warm, cool, smoothstep(0.30, 0.38, cA));
      } }""",
    "bright_cell"
)

# 3. Dark cells: warm golden-white n552 hot hue (33.5deg), darkRidge ~18%, dark255 ~14.2%, dark NW ~6.2%, hot-in >=55%!
rep(
    """      float rIn = mix(1.50, 0.70, smoothstep(0.32, 0.72, r/D));
      float orb = smoothstep(0.03, 0.40, coC) * gSoft * smoothstep(0.0, 0.040, sdm);
      float h = clamp(orb * 1.62 * rIn, 0., 1.);""",
    """      float rIn = mix(1.74, 0.54, smoothstep(0.28, 0.66, r/D));
      float orb = smoothstep(0.04, 0.46, coC) * gSoft * smoothstep(0.0, 0.060, sdm);
      float h = clamp(orb * 1.40 * rIn, 0., 1.);""",
    "dark_orb"
)
rep(
    """      cell = mix(cell, vec3(1.06,.56,.01), 0.94*pow(clamp(h, 0., 1.), 0.76));
      cell = mix(cell, pi6==5 ? vec3(0.74,0.63,0.52) : vec3(0.82,0.70,0.57), 0.95*pow(clamp(h, 0., 1.), 0.98));""",
    """      cell = mix(cell, vec3(1.04,.60,.01), 0.94*pow(clamp(h, 0., 1.), 0.76));
      cell = mix(cell, pi6==5 ? vec3(0.68,0.58,0.44) : vec3(0.75,0.65,0.48), 0.92*pow(clamp(h, 0., 1.), 1.00));""",
    "dark_hot_hue"
)

# 3b. Lattice seam softness calibrated for LapVar 2480-2600 (zero post-blur!)
rep(
    "mix(0.056, pi6==3 ? 0.080 : 0.114, softIn)",
    "mix(0.066, pi6==3 ? 0.094 : 0.132, softIn)",
    "lapvar_edge_d"
)
rep(
    "pi6==0 ? mix(0.056, 0.094, softIn) : mix(0.080, 0.154, softIn)",
    "pi6==0 ? mix(0.066, 0.104, softIn) : mix(0.090, 0.164, softIn)",
    "lapvar_edge_b"
)

# 4. DECOUPLE OUTER RING (r > 0.78) FROM MID-DISC SPG — exact ref outer ring RGB match!
rep(
    "gm = min(gm*SPG[pi6], vec3(1.));",
    f"const float SPGR[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG_RING)}); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); gm = min(gm*gUse, vec3(1.));",
    "decouple_outer_ring"
)

# 5. srgc + SPG + APF
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.66,1.36,0.78) : (pi6==1 ? vec3(1.06,1.16,1.26) : vec3(1.42,1.50,1.72)), exp(-pow(sdr/(pi6==0 ? 0.042 : (pi6==1 ? 0.040 : 0.030)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.720, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.770 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.068 : 0.088) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.68,1.38,0.80) : (pi6==1 ? vec3(1.06,1.16,1.26) : vec3(1.42,1.50,1.72)), exp(-pow(sdr/(pi6==0 ? 0.042 : (pi6==1 ? 0.040 : 0.030)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)
rep(
    "const float SPG[6] = float[6](0.618,0.514,0.474,1.095,1.420,1.585);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](2.040,1.660,1.240,0.420,0.780,0.980);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v6f.js', 'w').write(src)
print('Patched visual.v6f.js (FINAL pr_nat) OK')
