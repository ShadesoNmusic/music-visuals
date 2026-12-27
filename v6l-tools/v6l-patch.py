import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6l-params')

src = open('/workspace/music-visuals/app/visual.v6k.js').read()
def rep(a, b, tag=''):
    global src
    if src.count(a) != 1:
        raise RuntimeError(f'MISSING/AMBIG [{tag}] count={src.count(a)}: {a[:120]}')
    src = src.replace(a, b, 1)

# SPG (disc gains) left as v6k unless params say otherwise
if list(P.SPG) != [0.564,0.504,0.388,1.258,1.948,2.315]:
    rep("const float SPG[6] = float[6](0.564,0.504,0.388,1.258,1.948,2.315);",
        f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});", "SPG")

# hot-inward
if P.RIN != 4.00:
    rep("float rIn = mix(4.00, 0.10, smoothstep(0.22, 0.60, r/D));",
        f"float rIn = mix({P.RIN:.2f}, 0.10, smoothstep(0.22, 0.60, r/D));", "rIn")

# dark outer violet rim for pi6 4/5
if P.RIM:
    rep("mix(vec3(0.080,0.002,0.001), pi6==3 ? vec3(0.008,0.140,1.280) : vec3(0.006,0.055,0.860), smoothstep(.14, .60, gdir))",
        f"mix(vec3(0.080,0.002,0.001), pi6==3 ? vec3(0.008,0.140,1.280) : mix(vec3(0.006,0.055,0.860), vec3({P.RIM}), smoothstep(0.45, 0.72, r/D)), smoothstep(.14, .60, gdir))", "rim")

# shoulder + SPGR + post-clamp n548 G cap
old = "const float SPGR[6] = float[6](0.650,0.625,0.668,0.435,0.358,0.455); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); float shM = 1. - smoothstep(0.74, 0.84, r/D); vec3 gx = gm*gUse; if (pi6 == 0) { float oG = smoothstep(0.88, 0.96, r/D); gx.g = mix(gx.g, gx.g / (0.92 + 0.28*gx.g), oG); } gm = wb > .5 ? min(gx, vec3(1.)) : min(mix(gx, gx / (0.69 + 0.50*gx), shM), vec3(1.));"
new = (f"const float SPGR[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG_RING)}); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); float shM = 1. - smoothstep(0.74, 0.84, r/D); vec3 gx = gm*gUse; if (pi6 == 0) {{ float oG = smoothstep(0.88, 0.96, r/D); gx.g = mix(gx.g, gx.g / (0.92 + 0.28*gx.g), oG); }} gm = wb > .5 ? min(gx, vec3(1.)) : min(mix(gx, gx / ({P.DSH_A:.3f} + {P.DSH_B:.3f}*gx), shM), vec3(1.));"
       f" if (pi6 == 0) {{ float oG2 = smoothstep({P.GCAP_R0:.3f}, {P.GCAP_R1:.3f}, r/D); float yel = smoothstep({P.YEL0:.3f}, {P.YEL1:.3f}, gm.g/max(gm.r, 0.001))*smoothstep({P.HI0:.3f}, {P.HI1:.3f}, gm.g); gm.g = mix(gm.g, min(gm.g, gm.r*{P.GCAP_K:.3f} + {P.GCAP_ADD:.3f}), oG2*yel); gm.g = mix(gm.g, min(gm.g*{P.GBOOST:.3f}, 1.0), oG2*(1.0-smoothstep(0.62, 0.80, gm.g/max(gm.r, 0.001)))); gm.g = mix(gm.g, min(gm.g + {P.GADD:.3f}, min(1.0, gm.r*0.84)), oG2); }}")
rep(old, new, "shoulder")

# outside-disc per-phase gain, only in the late dark section (tR>=0 => >=7.2 s)
if any(abs(v-1) > 1e-6 for v in P.OUTG):
    rep("col = mix(bg, m, 1. - smoothstep(D*1.0, D*1.01, r));",
        "col = mix(bg, m, 1. - smoothstep(D*1.0, D*1.01, r)); { const float OUTG[6] = float[6](%s); int op6 = int(floor(fract(tR*5. + 0.070)*6.)) %% 6; col = mix(col, clamp(col*OUTG[op6], 0., 1.), (1. - smoothstep(D*1.0, D*1.02, r))*step(0.0, tR)*(sDark.x > 0. ? 1. : 0.)); }" % ','.join(f'{x:.3f}' for x in P.OUTG),
        "outg")

if getattr(P, "SEAM", None):
    rep("(pi6==0 ? mix(0.054, 0.082, softIn) : mix(0.128, 0.208, softIn))",
        "(pi6==0 ? mix(%.3f, %.3f, softIn) : mix(0.128, 0.208, softIn))" % (P.SEAM[0], P.SEAM[1]), "seam")

rep("mix(1.04, pi6==0 ? 2.360 : 2.135", "mix(1.04, pi6==0 ? 2.000 : 2.135", "ridge")

rep("sdr/(pi6==0 ? 0.044 : (pi6==1 ? 0.043 : 0.036))", "sdr/(pi6==0 ? 0.044 : (pi6==1 ? 0.043 : 0.036))", "ridgew")

open('/workspace/music-visuals/app/visual.v6l.js', 'w').write(src)
print('Patched visual.v6l.js OK')
