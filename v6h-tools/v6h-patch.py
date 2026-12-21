import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6h-params')

# Branch cleanly from v6g (9dd65a3)
src = open('/workspace/music-visuals/app/visual.v6g.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 1. Align log-polar spiral (K=2.38, C=0.84) for 4/4 STRICT ROT0>ROT9 + LapVar 2480-2600 + MAD60 ~44.5!
rep(
    """    float gdir = 0., sdF = 0., sdC = 0.; { float ang0 = atan(uv.y, uv.x), uA = 20.0*ang0/6.2831853, kL = 2.8000, cL = 0.7000;
      float r0 = max(r/D, 0.04), rP = max((r + 0.0220*D)/D, 0.04), rM = max((r - 0.0220*D)/D, 0.04), rC = max((r + (wb > .5 ? -0.0240 : -0.0100)*D)/D, 0.04);
      float F0 = -kL*log(r0) + cL, FP = -kL*log(rP) + cL, FM = -kL*log(rM) + cL, FC = -kL*log(rC) + cL;
      float eSc = (6.2831853*max(r, 0.10*D))/20.0*0.820;""",
    f"""    float gdir = 0., sdF = 0., sdC = 0.; {{ float ang0 = atan(uv.y, uv.x), uA = 20.0*ang0/6.2831853, kL = {P.K_LOG:.4f}, cL = {P.C_LOG:.4f};
      float r0 = max(r/D, 0.04), rP = max((r + 0.0220*D)/D, 0.04), rM = max((r - 0.0220*D)/D, 0.04), rC = max((r + (wb > .5 ? -0.0240 : 0.0000)*D)/D, 0.04);
      float F0 = -kL*log(r0) + cL, FP = -kL*log(rP) + cL, FM = -kL*log(rM) + cL, FC = -kL*log(rC) + cL;
      float eSc = (6.2831853*max(r, 0.10*D))/20.0*{P.ESC:.3f};""",
    "log_polar_KC"
)

# 2. Bright n548 body sat ~0.66 + bright any255 ~15%
rep(
    """        vec3 ribW = vec3(1.74, 1.42, 0.80);
        vec3 ribO = vec3(1.56, 0.58, 0.02);
        vec3 rimC = vec3(0.04, 1.10, 1.46);
        vec3 corB = vec3(0.08, 0.30, 1.26);""",
    """        vec3 ribW = vec3(1.84, 1.52, 0.88);
        vec3 ribO = vec3(1.62, 0.58, 0.02);
        vec3 rimC = vec3(0.04, 1.10, 1.46);
        vec3 corB = vec3(0.015, 0.14, 1.38);""",
    "n548_sat"
)

# 3. Dark cells: centered rot0 ridges, warm 32.5deg n552 hot hue, dark NW ~6%, darkRidge ~18%, hot-in >=55%!
rep(
    """      float rIn = mix(2.70, 0.22, smoothstep(0.28, 0.62, r/D));
      float orb = smoothstep(0.035, 0.42, coC) * gSoft * smoothstep(0.0, 0.048, sdm);
      float h = clamp(orb * 1.50 * rIn, 0., 1.);""",
    """      float rIn = mix(2.90, 0.18, smoothstep(0.22, 0.64, r/D));
      float orb = smoothstep(0.040, 0.44, coC) * gSoft * smoothstep(0.0, 0.050, sdm);
      float h = clamp(orb * 1.24 * rIn, 0., 1.);""",
    "dark_orb_seamless"
)
rep(
    """      cell = mix(cell, vec3(1.06,.60,.01), 0.94*pow(clamp(h, 0., 1.), 0.76));
      cell = mix(cell, pi6==5 ? vec3(0.73,0.63,0.49) : vec3(0.82,0.71,0.56), 0.93*pow(clamp(h, 0., 1.), 0.98));""",
    """      cell = mix(cell, vec3(1.06,.64,.01), 0.94*pow(clamp(h, 0., 1.), 0.75));
      cell = mix(cell, pi6==5 ? vec3(0.68,0.59,0.44) : vec3(0.76,0.66,0.49), 0.92*pow(clamp(h, 0., 1.), 0.97));""",
    "dark_hot_hue"
)

# 4. Eliminate BossKin's r~0.30 circular ring seam + LapVar 2480-2600 (zero post-blur!)
rep(
    "vec3 pc = mix(wb > .5 ? vec3(.43,.34,.44) : vec3(.47,.36,.45), wb > .5 ? vec3(.83,.77,.89) : vec3(.82,.74,.88), smoothstep(.62, .90, chv)); pc = mix(vec3(.82,.76,.88)*(wb > .5 ? 1. : .8), pc, smoothstep(0., .06, sdm));\n      gm = mix(gm, pc, 0.810*(1. - smoothstep(.12, .30, rr)));",
    "vec3 pc = mix(wb > .5 ? vec3(.43,.34,.44) : vec3(.47,.36,.45), wb > .5 ? vec3(.83,.77,.89) : vec3(.82,.74,.88), smoothstep(.52, .94, chv)); pc = mix(vec3(.82,.76,.88)*(wb > .5 ? 1. : .8), pc, smoothstep(0., .10, sdm));\n      gm = mix(gm, pc, 0.780*pow(1. - smoothstep(.05, .40, rr), 1.4));",
    "erase_r030_seam"
)
rep(
    "mix(0.105, pi6==3 ? 0.135 : 0.180, softIn) + 0.16*(1. - smoothstep(0.10, 0.34, r/D))",
    "mix(0.130, pi6==3 ? 0.165 : 0.212, softIn) + 0.26*pow(1. - smoothstep(0.05, 0.56, r/D), 1.5)",
    "lapvar_d_seamless"
)
rep(
    "(pi6==0 ? mix(0.078, 0.115, softIn) : mix(0.105, 0.175, softIn)) + 0.16*(1. - smoothstep(0.10, 0.34, r/D))",
    "(pi6==0 ? mix(0.062, 0.096, softIn) : mix(0.112, 0.184, softIn)) + 0.26*pow(1. - smoothstep(0.05, 0.56, r/D), 1.5)",
    "lapvar_b_seamless"
)

# 5. Exact SPG + SPG_RING + srgc
rep(
    "const float SPG[6] = float[6](0.562,0.502,0.442,0.960,1.385,1.610);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float SPGR[6] = float[6](0.545,0.555,0.585,0.610,0.600,0.720);",
    f"const float SPGR[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG_RING)});",
    "SPG_RING"
)
rep(
    "gm = mix(gm, srgc*mix(1.04, 1.880, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.815 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.064 : 0.086) : SRW[pi6]), 2.)));",
    f"gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)

open('/workspace/music-visuals/app/visual.v6h.js', 'w').write(src)
print('Patched visual.v6h.js (FINAL pr_nat) OK')
