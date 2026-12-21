import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
P = importlib.import_module('v6b-params')

# Branch cleanly from v6a (dcc389f)
src = open('/workspace/music-visuals/app/visual.v6a.js').read()
def rep(a, b, tag=''):
    global src
    if a not in src:
        raise RuntimeError(f'MISSING [{tag}]: {a[:120]}')
    src = src.replace(a, b, 1)

# 0. Boost DBD R slightly for dark any==255 ~14.1% & rich crimson body
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.556,0.082,0.001),vec3(0.556,0.082,0.001),vec3(0.556,0.082,0.001),vec3(0.556,0.082,0.001),vec3(0.582,0.164,0.001),vec3(0.562,0.204,0.001));",
    "const vec3 DBD[6] = vec3[6](vec3(0.580,0.080,0.001),vec3(0.580,0.080,0.001),vec3(0.580,0.080,0.001),vec3(0.580,0.080,0.001),vec3(0.606,0.162,0.001),vec3(0.586,0.202,0.001));",
    "DBD"
)

# 1. Bright cells: widen n548 outer orange-gold pillow + broad turquoise-cyan halo (zero lavender!) + deepen n550 cobalt sat (0.82+)
rep(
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
    """{ if (pi6 == 0) {
        float cA = clamp(c + 0.13*gdir, 0., 1.);   /* v6b: wide outer orange-gold pillow + broad turquoise-cyan halo + compact cobalt core */
        vec3 ribW = vec3(1.56, 1.30, 0.74);
        vec3 ribO = vec3(1.50, 0.56, 0.02);
        vec3 rimC = vec3(0.03, 1.06, 1.46);
        vec3 corB = vec3(0.003, 0.20, 1.56);
        vec3 depB = vec3(0.002, 0.06, 1.44);
        vec3 warm = mix(ribW, ribO, smoothstep(0.10, 0.39, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.44, 0.64, cA));
        cool = mix(cool, depB, 0.78*smoothstep(0.56, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.38, 0.44, cA));
      } else {
        vec3 e0 = pi6==1 ? vec3(.32,.84,1.22) : vec3(.08,.54,1.20);
        vec3 midC = pi6==1 ? vec3(.006,.18,1.40) : vec3(.001,.05,1.46);
        vec3 deepC = vec3(.001,.004,1.48);
        cell = mix(e0, midC, smoothstep(0.03, pi6==1 ? 0.24 : 0.18, c));
        cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==1 ? 0.38 : 0.32));
        cell = mix(cell, deepC, 0.84*pow(clamp(c, 0., 1.), 1.22));
        float mr = smoothstep(.18, .32, r/D)*(1. - smoothstep(.68, .80, r/D));
        cell = mix(cell, pi6==1 ? vec3(.74,.96,1.04) : vec3(1.66,.86,.12), (pi6==1 ? 0.18 : 0.88)*mr*smoothstep(-.10, .78, -gdir)*4.*c*(1. - c)*(1. - .35*c));
      } }""",
    "bright_cell"
)

# 1b. Lift darkRidge 15.9% -> ~17.5%
rep(
    "float h = clamp(orb * 1.32, 0., 1.);",
    "float h = clamp(orb * 1.38, 0., 1.);",
    "h_boost"
)

# 2. Dark cells: velvet crimson-maroon outer shadow (sat=0.99!) + electric royal-blue/cyan inner crescent (sat>0.95!) + golden-white 33deg core
rep(
    """      cell = mix(cell, vec3(.015,.003,.002), 0.48*vShad);
      cell = mix(cell, vec3(0.94,.58,.01), 0.94*pow(clamp(h, 0., 1.), 0.80));
      cell = mix(cell, pi6==5 ? vec3(0.70,0.62,0.47) : vec3(0.78,0.69,0.52), 0.98*pow(clamp(h, 0., 1.), 1.02));
      vec3 cacc = pi6==3 ? mix(vec3(.01,.10,1.26), vec3(.10,.64,1.28), smoothstep(.14, .74, -gdir)) : mix(vec3(.02,.14,1.26), vec3(.12,.68,1.28), smoothstep(.16, .76, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 0.56 : 0.34)*tail);
      cell = mix(cell, mix(vec3(.02,.28,1.34), vec3(.14,.78,1.36), smoothstep(.20, .75, gdir)), (pi6==3 ? 0.74 : 0.66)*inRim);""",
    """      cell = mix(cell, vec3(.095,.002,.001), 0.46*vShad);   /* v6b: deep velvet crimson-maroon shadow (keeps 3D framing + sat > 0.6!) */
      cell = mix(cell, vec3(0.96,.56,.01), 0.94*pow(clamp(h, 0., 1.), 0.78));
      cell = mix(cell, pi6==5 ? vec3(0.72,0.61,0.49) : vec3(0.80,0.68,0.55), 0.98*pow(clamp(h, 0., 1.), 1.02));
      vec3 cacc = pi6==3 ? mix(vec3(.004,.08,1.32), vec3(.02,.52,1.36), smoothstep(.14, .74, -gdir)) : mix(vec3(.006,.10,1.32), vec3(.03,.56,1.36), smoothstep(.16, .76, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 0.68 : 0.36)*tail);
      cell = mix(cell, mix(vec3(.004,.18,1.38), vec3(.01,.58,1.44), smoothstep(.20, .75, gdir)), (pi6==3 ? 0.84 : 0.72)*inRim);""",
    "dark_cell"
)

# 3. Velvet crimson-maroon outer lattice seam + electric royal-blue inner seam (preserves rot0>rot9 >1.50 & lifts dark sat>.6 -> 70%+)
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.540,1.220,0.640) : (pi6==1 ? vec3(0.360,0.860,1.160) : vec3(0.220,0.760,1.120))) : mix(vec3(0.012,0.005,0.008), vec3(0.020,0.160,1.180), smoothstep(.16, .62, gdir));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.540,1.220,0.640) : (pi6==1 ? vec3(0.360,0.860,1.160) : vec3(0.220,0.760,1.120))) : mix(vec3(0.080,0.002,0.001), vec3(0.008,0.140,1.280), smoothstep(.14, .60, gdir));",
    "lcol"
)

# 4. srgc: restore n550 specular punch (max>=250 -> 10-15%!) + trim n549 >=200 NW!
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.54,1.26,0.72) : (pi6==1 ? vec3(0.84,0.99,1.20) : vec3(1.00,1.09,1.19)), exp(-pow(sdr/(pi6==0 ? 0.038 : 0.052), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.735, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.812 : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.064 : 0.087) : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.48,1.24,0.72) : (pi6==1 ? vec3(0.72,0.88,1.12) : vec3(1.16,1.24,1.42)), exp(-pow(sdr/(pi6==0 ? 0.038 : (pi6==1 ? 0.044 : 0.028)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "srgc"
)

# 5. SPG & APF (pulls phase 0.31 -> 0.24, step max 56.3 -> 53.3, 6/6 9-cycle disc lumas exact +-1!)
rep(
    "const float SPG[6] = float[6](0.646,0.638,0.512,1.080,1.390,1.570);",
    f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});",
    "SPG"
)
rep(
    "const float APF[6] = float[6](1.960,1.580,1.200,0.400,0.800,1.060);",
    f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});",
    "APF"
)

open('/workspace/music-visuals/app/visual.v6b.js', 'w').write(src)
print('Patched visual.v6b.js (v3-FROZEN) OK')
