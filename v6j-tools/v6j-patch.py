import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6j-params')

# Cleanly combines v6i (7fc191a)'s winning dark core/luma/golden-amber hot hue + v6j's RING MAE=7.20 & n548/n549 bright polish!
src = open('/workspace/music-visuals/app/visual.v6i.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 1. Restore n548 body sat (>= 0.62) + deepen n549 mid-disc cobalt saturation (56-62%) + trim n549 NW!
rep(
    """        vec3 corB = vec3(0.008, 0.10, 1.42);
        vec3 depB = vec3(0.03, 0.12, 1.10);""",
    """        vec3 corB = vec3(0.002, 0.07, 1.48);
        vec3 depB = vec3(0.002, 0.02, 1.28);""",
    "n548_sat"
)
rep(
    """      } else if (pi6 == 1) {
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.30, 1.12, 0.70);
        vec3 ribO = vec3(1.18, 0.70, 0.20);
        vec3 rimC = vec3(0.04, 0.94, 1.32);
        vec3 corB = vec3(0.008, 0.16, 1.18);
        vec3 depB = vec3(0.003, 0.05, 0.98);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.36, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.38, 0.58, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.52, 0.82, cA));
        cell = mix(warm, cool, smoothstep(0.32, 0.40, cA));""",
    """      } else if (pi6 == 1) {
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.18, 1.04, 0.70);
        vec3 ribO = vec3(1.08, 0.64, 0.15);
        vec3 rimC = vec3(0.005, 0.80, 1.44);
        vec3 corB = vec3(0.001, 0.06, 1.44);
        vec3 depB = vec3(0.001, 0.02, 1.20);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.28, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.28, 0.48, cA));
        cool = mix(cool, depB, 0.86*smoothstep(0.42, 0.72, cA));
        cell = mix(warm, cool, smoothstep(0.24, 0.32, cA));""",
    "n549_cobalt"
)

# 2. Dark cells: push n552 hot-in >= 62% while keeping v6i's exact golden-amber 34deg hot core (sat >= 0.55)!
rep(
    """      float rIn = mix(3.30, 0.14, smoothstep(0.22, 0.64, r/D));
      float orb = smoothstep(0.035, 0.42, coC) * gSoft * smoothstep(0.0, 0.048, sdm);
      float h = clamp(orb * 1.38 * rIn, 0., 1.);""",
    """      float rIn = mix(4.00, 0.10, smoothstep(0.22, 0.60, r/D));
      float orb = smoothstep(0.035, 0.42, coC) * gSoft * smoothstep(0.0, 0.048, sdm);
      float h = clamp(orb * 1.40 * rIn, 0., 1.);""",
    "dark_orb"
)

# 3. Exact ref outer ring hues: fiery orange-gold n548 (219,163,79) + crisp cyan-ice n549 (139,202,215)!
rep(
    """if (pi6 == 0) { hc = mix(vec3(1.98,.54,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.94,.78,.05), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(1.82,.96,.16), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.16, smoothstep(.0, .064, sdm)); hc = mix(hc, vec3(2.04,.80,.05), .90*exp(-pow(sdm/.018, 2.))); }
        else if (pi6 == 1) { hc = mix(vec3(.03,.20,.92), vec3(.48,1.06,1.06), smoothstep(.04, .30, coO)*(1. - smoothstep(.42, .68, coO))); hc = mix(hc, vec3(1.12,1.32,1.22), smoothstep(.40, .74, coO)); hc = mix(vec3(1.06,1.24,1.18), hc, ed); hc = mix(hc, vec3(1.18,1.32,1.22), .96*exp(-pow(sdm/.042, 2.))); }""",
    """if (pi6 == 0) { hc = mix(vec3(1.98,.50,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.94,.72,.04), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(1.86,.88,.12), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.16, smoothstep(.0, .064, sdm)); hc = mix(hc, vec3(2.04,.74,.04), .90*exp(-pow(sdm/.018, 2.))); }
        else if (pi6 == 1) { hc = mix(vec3(.02,.20,.96), vec3(.46,1.06,1.18), smoothstep(.04, .30, coO)*(1. - smoothstep(.42, .68, coO))); hc = mix(hc, vec3(.94,1.22,1.26), smoothstep(.40, .74, coO)); hc = mix(vec3(.90,1.18,1.22), hc, ed); hc = mix(hc, vec3(.98,1.24,1.28), .88*exp(-pow(sdm/.042, 2.))); }""",
    "outer_n548_n549"
)

# 4. Darken warm-taupe center ~15%
rep(
    "vec3 pc = mix(wb > .5 ? vec3(.43,.34,.44) : vec3(.30,.26,.23), wb > .5 ? vec3(.83,.77,.89) : vec3(.50,.45,.41), smoothstep(.52, .94, chv)); pc = mix(wb > .5 ? vec3(.82,.76,.88) : vec3(.48,.43,.39), pc, smoothstep(0., .12, sdm));",
    "vec3 pc = mix(wb > .5 ? vec3(.43,.34,.44) : vec3(.25,.22,.19), wb > .5 ? vec3(.83,.77,.89) : vec3(.42,.38,.34), smoothstep(.52, .94, chv)); pc = mix(wb > .5 ? vec3(.82,.76,.88) : vec3(.40,.36,.32), pc, smoothstep(0., .12, sdm));",
    "darken_taupe_core"
)

# 5. GATE dark filmic shoulder OFF for r > 0.78 + exact 6-phase SPGR -> RING MAE <= 7.5! Keep v6i's 0.72 + 0.44*gx -> 6/6 lumas +-1 & golden-amber 34deg!
rep(
    "const float SPGR[6] = float[6](0.550,0.555,0.585,0.580,0.570,0.685); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); vec3 gx = gm*gUse; gm = wb > .5 ? min(gx, vec3(1.)) : min(gx / (0.72 + 0.44*gx), vec3(1.));",
    f"const float SPGR[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG_RING)}); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); float shM = 1. - smoothstep(0.74, 0.84, r/D); vec3 gx = gm*gUse; gm = wb > .5 ? min(gx, vec3(1.)) : min(mix(gx, gx / (0.72 + 0.44*gx), shM), vec3(1.));",
    "gate_dark_shoulder_ring"
)

# 6. Keep v6i's exact dark seam (0.142/0.178/0.228) so 6/6 lumas & LapVar stay low; tighten n548 blue core seam (0.048/0.074) for sat 0.63+
rep(
    "(pi6==0 ? mix(0.060, 0.092, softIn) : mix(0.118, 0.194, softIn)) + 0.30*pow(1. - smoothstep(0.05, 0.58, r/D), 1.5)",
    "(pi6==0 ? mix(0.048, 0.074, softIn) : mix(0.120, 0.196, softIn)) + 0.30*pow(1. - smoothstep(0.05, 0.58, r/D), 1.5)",
    "n548_seam"
)

# 7. Warm n548 srgc + trim n549 white ridge + SPG
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.68,1.38,0.80) : (pi6==1 ? vec3(1.06,1.16,1.26) : vec3(1.42,1.50,1.72)), exp(-pow(sdr/(pi6==0 ? 0.042 : (pi6==1 ? 0.040 : 0.030)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 2.240, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.855 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.062 : 0.084) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.74,1.32,0.68) : (pi6==1 ? vec3(0.86,1.12,1.28) : vec3(1.42,1.50,1.72)), exp(-pow(sdr/(pi6==0 ? 0.042 : (pi6==1 ? 0.040 : 0.030)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)
rep(
    "const float SPG[6] = float[6](0.530,0.436,0.378,1.210,1.880,2.220);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)

open('/workspace/music-visuals/app/visual.v6j.js', 'w').write(src)
print('Patched visual.v6j.js (FINAL frozen v6j) OK')
