import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6i-params')

# Branch cleanly from promoted base v6h (a0d386e) — keep K=2.38, C=0.84, r~0.30 feathered core INTACT!
src = open('/workspace/music-visuals/app/visual.v6h.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 0. ESC 0.815 for LapVar 2480-2600 (zero post-blur!)
rep("float eSc = (6.2831853*max(r, 0.10*D))/20.0*0.840;", f"float eSc = (6.2831853*max(r, 0.10*D))/20.0*{P.ESC:.3f};", "esc")

# 1. X Scour fix: KILL r<0.25 magenta/pinkish-white center glow -> quiet muted warm-taupe mesh (L~120-140, zero white clip, zero magenta!)
rep(
    "vec3 pc = mix(wb > .5 ? vec3(.43,.34,.44) : vec3(.47,.36,.45), wb > .5 ? vec3(.83,.77,.89) : vec3(.82,.74,.88), smoothstep(.52, .94, chv)); pc = mix(vec3(.82,.76,.88)*(wb > .5 ? 1. : .8), pc, smoothstep(0., .10, sdm));",
    "vec3 pc = mix(wb > .5 ? vec3(.43,.34,.44) : vec3(.30,.26,.23), wb > .5 ? vec3(.83,.77,.89) : vec3(.50,.45,.41), smoothstep(.52, .94, chv)); pc = mix(wb > .5 ? vec3(.82,.76,.88) : vec3(.48,.43,.39), pc, smoothstep(0., .12, sdm));",
    "mute_dark_core_taupe"
)

# 2. Keep n548 body sat in 0.62-0.78 (zero lavender, zero brownish dot!)
rep(
    """        vec3 corB = vec3(0.015, 0.14, 1.38);""",
    """        vec3 corB = vec3(0.008, 0.10, 1.42);""",
    "n548_sat"
)

# 3. Dark cells: inward >=58%, golden-amber hot cores (hue 30-37deg, sat >=0.55!), body sat >=0.80, dark NW ~6%, darkRidge ~18%+
rep(
    """      float rIn = mix(2.90, 0.18, smoothstep(0.22, 0.64, r/D));
      float orb = smoothstep(0.040, 0.44, coC) * gSoft * smoothstep(0.0, 0.050, sdm);
      float h = clamp(orb * 1.24 * rIn, 0., 1.);""",
    """      float rIn = mix(3.30, 0.14, smoothstep(0.22, 0.64, r/D));
      float orb = smoothstep(0.035, 0.42, coC) * gSoft * smoothstep(0.0, 0.048, sdm);
      float h = clamp(orb * 1.38 * rIn, 0., 1.);""",
    "dark_orb"
)
rep(
    """      cell = mix(cell, vec3(1.06,.64,.01), 0.94*pow(clamp(h, 0., 1.), 0.75));
      cell = mix(cell, pi6==5 ? vec3(0.68,0.59,0.44) : vec3(0.76,0.66,0.49), 0.92*pow(clamp(h, 0., 1.), 0.97));""",
    """      cell = mix(cell, vec3(1.04,.68,.01), 0.94*pow(clamp(h, 0., 1.), 0.74));
      cell = mix(cell, pi6==5 ? vec3(0.86,0.62,0.18) : vec3(0.94,0.70,0.22), 0.93*pow(clamp(h, 0., 1.), 0.96));""",
    "dark_hot_hue"
)

# 4. Warm n548 outer rim toward ref's fiery orange-gold (219,163,79) while keeping RING MAE <= 9.0!
rep(
    """if (pi6 == 0) { hc = mix(vec3(1.98,.58,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.92,.86,.08), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(1.80,1.08,.22), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.16, smoothstep(.0, .064, sdm)); hc = mix(hc, vec3(2.04,.88,.08), .90*exp(-pow(sdm/.018, 2.))); }""",
    """if (pi6 == 0) { hc = mix(vec3(1.98,.54,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.94,.78,.05), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(1.82,.96,.16), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.16, smoothstep(.0, .064, sdm)); hc = mix(hc, vec3(2.04,.80,.05), .90*exp(-pow(sdm/.018, 2.))); }""",
    "n548_outer_amber"
)

# 5. Dark filmic shoulder (0.72 + 0.44*gx): lifts dark midtones (meanL -> 74.2) while keeping dark any255 in 13.5-15.0% & dark sat>.6 64-70%!
rep(
    "const float SPGR[6] = float[6](0.545,0.555,0.585,0.610,0.600,0.720); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); gm = min(gm*gUse, vec3(1.));",
    f"const float SPGR[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG_RING)}); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); vec3 gx = gm*gUse; gm = wb > .5 ? min(gx, vec3(1.)) : min(gx / (0.72 + 0.44*gx), vec3(1.));",
    "dark_filmic_shoulder"
)

# 6. Calibrate seam softness for LapVar 2480-2600 AND n548 body sat >= 0.64 (zero post-blur!)
rep(
    "mix(0.130, pi6==3 ? 0.165 : 0.212, softIn) + 0.26*pow(1. - smoothstep(0.05, 0.56, r/D), 1.5)",
    "mix(0.142, pi6==3 ? 0.178 : 0.228, softIn) + 0.30*pow(1. - smoothstep(0.05, 0.58, r/D), 1.5)",
    "lapvar_d"
)
rep(
    "(pi6==0 ? mix(0.062, 0.096, softIn) : mix(0.112, 0.184, softIn)) + 0.26*pow(1. - smoothstep(0.05, 0.56, r/D), 1.5)",
    "(pi6==0 ? mix(0.060, 0.092, softIn) : mix(0.118, 0.194, softIn)) + 0.30*pow(1. - smoothstep(0.05, 0.58, r/D), 1.5)",
    "lapvar_b"
)

# 7. SPG + srgc
rep(
    "const float SPG[6] = float[6](0.568,0.480,0.420,1.145,1.635,1.885);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "gm = mix(gm, srgc*mix(1.04, 2.060, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.835 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.064 : 0.086) : SRW[pi6]), 2.)));",
    f"gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)

open('/workspace/music-visuals/app/visual.v6i.js', 'w').write(src)
print('Patched visual.v6i.js (FINAL pr_nat) OK')
