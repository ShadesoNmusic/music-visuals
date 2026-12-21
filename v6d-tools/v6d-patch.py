import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6d-params')

# Branch cleanly from v6c (d7f5ed5)
src = open('/workspace/music-visuals/app/visual.v6c.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 0. Boost DBD R slightly (+0.024) for dark any==255 ~14.2% & 3/3 dark sat>.6 PASS
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.612,0.078,0.001),vec3(0.612,0.078,0.001),vec3(0.612,0.078,0.001),vec3(0.612,0.078,0.001),vec3(0.638,0.158,0.001),vec3(0.618,0.198,0.001));",
    "const vec3 DBD[6] = vec3[6](vec3(0.636,0.076,0.001),vec3(0.636,0.076,0.001),vec3(0.636,0.076,0.001),vec3(0.636,0.076,0.001),vec3(0.662,0.154,0.001),vec3(0.642,0.192,0.001));",
    "DBD"
)

# 1. Bright cells (n548-n550): nested mid-disc chevron sub-cell + calibrated std (lowers MAD!) + n548 body sat 0.65-0.74 + n550 sat>.6 >=64%
rep(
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
    "bright_cell"
)

# 2. Dark cells (n551-n553): nested mid-disc chevron + strong hot-inward + dark NW 6.5% & darkRidge 18%
rep(
    """      float gSoft = smoothstep(-0.14, 0.56, gdir);
      float rIn = mix(1.36, 0.76, smoothstep(0.34, 0.72, r/D));
      float orb = smoothstep(0.05, 0.48, coC) * gSoft * smoothstep(0.0, 0.054, sdm);
      float h = clamp(orb * 1.40 * rIn, 0., 1.);""",
    """      float nestD = smoothstep(0.24, 0.36, r/D) * (1. - smoothstep(0.66, 0.78, r/D));
      float gSoft = smoothstep(-0.14, 0.56, gdir);
      float rIn = mix(1.50, 0.70, smoothstep(0.32, 0.72, r/D));
      float orb = smoothstep(0.05, 0.48, coC) * gSoft * smoothstep(0.0, 0.054, sdm);
      float h = clamp(orb * 1.38 * rIn, 0., 1.);""",
    "dark_orb"
)
rep(
    """      cell = mix(cell, vec3(.095,.002,.001), 0.46*vShad);   /* v6b: deep velvet crimson-maroon shadow (keeps 3D framing + sat > 0.6!) */
      cell = mix(cell, vec3(1.04,.56,.01), 0.94*pow(clamp(h, 0., 1.), 0.76));
      cell = mix(cell, pi6==5 ? vec3(0.71,0.60,0.47) : vec3(0.79,0.66,0.52), 0.95*pow(clamp(h, 0., 1.), 1.02));""",
    """      cell = mix(cell, vec3(.145,.008,.006), 0.38*vShad);   /* v6d: rich velvet crimson shadow -> lowers excess std & slashes MAD */
      float subD = nestD * smoothstep(0.50, 0.68, coF) * (1. - smoothstep(0.74, 0.88, coF)) * smoothstep(-0.35, 0.30, -gdir);
      cell = mix(cell, pi6==3 ? vec3(0.05, 0.16, 1.16) : vec3(0.78, 0.34, 0.01), 0.40*subD);
      cell = mix(cell, vec3(1.06,.56,.01), 0.94*pow(clamp(h, 0., 1.), 0.76));
      cell = mix(cell, pi6==5 ? vec3(0.73,0.62,0.50) : vec3(0.81,0.68,0.55), 0.94*pow(clamp(h, 0., 1.), 1.02));""",
    "dark_nest_and_hot"
)

# 2b. Dark lattice edge calibrated for LapVar 2520-2580
rep(
    "mix(0.038, pi6==3 ? 0.058 : 0.086, softIn)",
    "mix(0.044, pi6==3 ? 0.066 : 0.096, softIn)",
    "lapvar_edge"
)

# 3. srgc + SPG + APF
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.48,1.26,0.74) : (pi6==1 ? vec3(0.96,1.06,1.16) : vec3(1.24,1.32,1.52)), exp(-pow(sdr/(pi6==0 ? 0.038 : (pi6==1 ? 0.040 : 0.028)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.725, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.816 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.060 : 0.084) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.56,1.28,0.76) : (pi6==1 ? vec3(0.98,1.08,1.18) : vec3(1.28,1.36,1.56)), exp(-pow(sdr/(pi6==0 ? 0.042 : (pi6==1 ? 0.040 : 0.030)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)
rep(
    "const float SPG[6] = float[6](0.668,0.554,0.506,1.045,1.335,1.500);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](1.900,1.560,1.180,0.480,0.800,1.040);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v6d.js', 'w').write(src)
print('Patched visual.v6d.js (v4-FROZEN) OK')
