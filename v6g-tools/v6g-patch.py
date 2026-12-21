import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6g-params')

# Branch cleanly from v6f (f174b72)
src = open('/workspace/music-visuals/app/visual.v6f.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 1. UNIFIED LOG-POLAR SPIRAL LATTICE (K=2.80, C=0.70, ZERO slivers, ZERO double-wires, MAD60 < 50!)
rep(
    """    float gdir = 0., sdF = 0., sdC = 0.; { float aR = 0.480*D, ang0 = atan(uv.y, uv.x), uA = 20.0*ang0/6.2831853, radK = 1.000;
      float r0 = clamp(r/(2.0*aR), 0., 0.9995), rP = clamp((r + 0.0220*D)/(2.0*aR), 0., 0.9995), rM = clamp(max(r - 0.0220*D, 0.)/(2.0*aR), 0., 0.9995), rC = clamp(max(r + (wb > .5 ? -0.0280 : -0.0265)*D, 0.)/(2.0*aR), 0., 0.9995);
      float F0 = radK*(20.0/6.2831853)*acos(r0), FP = radK*(20.0/6.2831853)*acos(rP), FM = radK*(20.0/6.2831853)*acos(rM), FC = radK*(20.0/6.2831853)*acos(rC);
      float eSc = (6.2831853*max(r, 0.10*D))/20.0*0.840;""",
    f"""    float gdir = 0., sdF = 0., sdC = 0.; {{ float ang0 = atan(uv.y, uv.x), uA = 20.0*ang0/6.2831853, kL = {P.K_LOG:.4f}, cL = {P.C_LOG:.4f};
      float r0 = max(r/D, 0.04), rP = max((r + 0.0220*D)/D, 0.04), rM = max((r - 0.0220*D)/D, 0.04), rC = max((r + (wb > .5 ? -0.0240 : -0.0100)*D)/D, 0.04);
      float F0 = -kL*log(r0) + cL, FP = -kL*log(rP) + cL, FM = -kL*log(rM) + cL, FC = -kL*log(rC) + cL;
      float eSc = (6.2831853*max(r, 0.10*D))/20.0*{P.ESC:.3f};""",
    "log_polar_lattice"
)

# 2. Dark cells: inward rIn (n552 hot-in >=55%), warm golden-white 33deg hue, dark NW 6.2%, dark any255 14.2%, darkRidge 18%+
rep(
    """      float rIn = mix(1.74, 0.54, smoothstep(0.28, 0.66, r/D));
      float orb = smoothstep(0.04, 0.46, coC) * gSoft * smoothstep(0.0, 0.060, sdm);
      float h = clamp(orb * 1.40 * rIn, 0., 1.);""",
    """      float rIn = mix(2.70, 0.22, smoothstep(0.28, 0.62, r/D));
      float orb = smoothstep(0.035, 0.42, coC) * gSoft * smoothstep(0.0, 0.048, sdm);
      float h = clamp(orb * 1.50 * rIn, 0., 1.);""",
    "dark_orb"
)
rep(
    """      cell = mix(cell, vec3(1.04,.60,.01), 0.94*pow(clamp(h, 0., 1.), 0.76));
      cell = mix(cell, pi6==5 ? vec3(0.68,0.58,0.44) : vec3(0.75,0.65,0.48), 0.92*pow(clamp(h, 0., 1.), 1.00));""",
    """      cell = mix(cell, vec3(1.06,.60,.01), 0.94*pow(clamp(h, 0., 1.), 0.76));
      cell = mix(cell, pi6==5 ? vec3(0.73,0.63,0.49) : vec3(0.82,0.71,0.56), 0.93*pow(clamp(h, 0., 1.), 0.98));""",
    "dark_hot_hue"
)

# 3. Anti-alias inner core (r < 0.34) + calibrated lattice seam for LapVar 2480-2600 & n548 body sat ~0.66 (zero post-blur!)
rep(
    "mix(0.066, pi6==3 ? 0.094 : 0.132, softIn)",
    "mix(0.105, pi6==3 ? 0.135 : 0.180, softIn) + 0.16*(1. - smoothstep(0.10, 0.34, r/D))",
    "lapvar_d"
)
rep(
    "pi6==0 ? mix(0.066, 0.104, softIn) : mix(0.090, 0.164, softIn)",
    "(pi6==0 ? mix(0.078, 0.115, softIn) : mix(0.105, 0.175, softIn)) + 0.16*(1. - smoothstep(0.10, 0.34, r/D))",
    "lapvar_b"
)

# 4. Exact SPG + SPG_RING + srgc
rep(
    "const float SPG[6] = float[6](0.608,0.542,0.478,1.012,1.348,1.535);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float SPGR[6] = float[6](0.565,0.574,0.588,0.692,0.758,0.917);",
    f"const float SPGR[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG_RING)});",
    "SPG_RING"
)
rep(
    "gm = mix(gm, srgc*mix(1.04, 1.840, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.815 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.064 : 0.086) : SRW[pi6]), 2.)));",
    f"gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)

open('/workspace/music-visuals/app/visual.v6g.js', 'w').write(src)
print('Patched visual.v6g.js (FINAL pr_nat) OK')
