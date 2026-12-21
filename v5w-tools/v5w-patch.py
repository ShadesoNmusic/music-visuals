import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import importlib
P = importlib.import_module("v5w-params")

src = open("/workspace/music-visuals/app/visual.v5v.js").read()

def rep(old, new, label):
    global src
    assert old in src, f"MISSING: {label}\n{old[:140]}"
    assert src.count(old) == 1, f"MULTIPLE ({src.count(old)}): {label}"
    src = src.replace(old, new, 1)

# 1. Pure crimson DBD (controlled R holds dark any255 ~14.1%)
rep(
    "const vec3 DBD[6] = vec3[6](vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.800,0.160,0.001),vec3(0.775,0.200,0.001));",
    "const vec3 DBD[6] = vec3[6](vec3(0.715,0.095,0.001),vec3(0.715,0.095,0.001),vec3(0.715,0.095,0.001),vec3(0.715,0.095,0.001),vec3(0.740,0.172,0.001),vec3(0.715,0.214,0.001));",
    "DBD controlled R for dark any255 gate"
)

# 2. Bright cell: BossKin's pillowy orange-gold ribs + cyan-teal transition ring + electric cobalt jewel core on n548, AND X Scour's warm amber-gold inner glow on n550
rep(
    "{ vec3 e0 = pi6==0 ? vec3(1.26,.54,.06) : (pi6==1 ? vec3(.26,.76,1.18) : vec3(.18,.68,1.16)); vec3 midC = pi6==0 ? vec3(.04,.64,1.20) : (pi6==1 ? vec3(.003,.15,1.32) : vec3(.001,.09,1.32)); vec3 deepC = pi6==0 ? vec3(.003,.09,1.16) : vec3(.001,.006,1.38); cell = mix(e0, midC, smoothstep(0., 0.24, c)); cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==0 ? 0.40 : 0.38)); cell = mix(cell, deepC, 0.78*pow(clamp(c, 0., 1.), 1.25)); float mr = smoothstep(.20, .34, r/D)*(1. - smoothstep(.66, .78, r/D)); cell = mix(cell, pi6==0 ? vec3(1.06,.88,.30) : (pi6==1 ? vec3(.74,.96,1.) : vec3(.20,.74,1.08)), (pi6==0 ? 0.20 : 0.20)*mr*smoothstep(-.05, .82, -gdir)*4.*c*(1. - c)*(1. - .6*c)); }",
    "{ vec3 e0 = pi6==0 ? vec3(1.34,.66,.08) : (pi6==1 ? vec3(.26,.78,1.20) : vec3(.18,.70,1.18)); vec3 midC = pi6==0 ? vec3(.02,.76,1.22) : (pi6==1 ? vec3(.003,.16,1.34) : vec3(.001,.10,1.34)); vec3 deepC = pi6==0 ? vec3(.002,.10,1.22) : vec3(.001,.006,1.38); cell = mix(e0, midC, smoothstep(0., pi6==0 ? 0.30 : 0.24, c)); cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==0 ? 0.50 : 0.40)); cell = mix(cell, deepC, 0.78*pow(clamp(c, 0., 1.), 1.28)); float mr = smoothstep(.20, .34, r/D)*(1. - smoothstep(.66, .78, r/D)); cell = mix(cell, pi6==0 ? vec3(1.16,.92,.28) : (pi6==1 ? vec3(.74,.96,1.) : vec3(1.18,.86,.44)), (pi6==0 ? 0.22 : (pi6==1 ? 0.20 : 0.48))*mr*smoothstep(-.05, .82, -gdir)*4.*c*(1. - c)*(1. - .6*c)); }",
    "bright pillowy n548 cyan-teal + cobalt jewel core + n550 warm amber-gold inner glow"
)

# 3. Dark cell: tight rounder inner-corner L-hook (dark NW ~5.2%, golden hue 31-35, dark any255 ~14.1%, softer royal-blue outer wrap <=25.5%, lag-3 <= -0.68!)
rep(
    """      float gSm = smoothstep(.00, .74, gdir);
      float h = clamp(pow(clamp(mix(coC, coF, 0.30)*1.56, 0., 1.), 0.78)*gSm*smoothstep(.0, .10, sdm), 0., 1.);   /* v5v: inward-corner L-glow (lifts hot-inward >=55%, zero diagonal wedge) */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .54 : .46, pi6==3 ? .74 : .66, coF));
      cell = mix(vec3(.42,.03,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.44)); cell = mix(cell, pi6==5 ? vec3(.79,.34,.003) : vec3(.82,.36,.003), 0.24*pow(clamp(coF, 0., 1.), 1.30));
      cell = mix(cell, vec3(0.87,.70,.03), 0.86*pow(clamp(h, 0., 1.), 1.06));
      cell = mix(cell, pi6==5 ? vec3(1.01,0.97,0.87) : vec3(1.17,1.13,1.03), 0.98*pow(clamp(h, 0., 1.), 1.40));
      vec3 cacc = pi6==3 ? mix(vec3(.02,.14,1.30), vec3(.18,.92,1.30), smoothstep(.10, .68, -gdir)) : mix(vec3(.04,.20,1.30), vec3(.20,.94,1.30), smoothstep(.12, .70, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.98)*tail);""",
    """      float gSm = smoothstep(.00, .72, gdir);
      float lhook = clamp(1. - abs(coF - .40)*1.50, 0., 1.);
      float h = clamp(pow(clamp(mix(coC, lhook, 0.30)*1.64, 0., 1.), 0.78)*gSm*smoothstep(.0, .09, sdm), 0., 1.);   /* v5w: tight rounder inner-corner incandescent L-hook */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .56 : .46, pi6==3 ? .76 : .66, coF));
      cell = mix(vec3(.28,.015,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.48)); cell = mix(cell, pi6==5 ? vec3(.73,.34,.003) : vec3(.76,.36,.003), 0.24*pow(clamp(coF, 0., 1.), 1.30));
      cell = mix(cell, vec3(0.82,.68,.02), 0.86*pow(clamp(h, 0., 1.), 1.06));
      cell = mix(cell, pi6==5 ? vec3(0.95,0.92,0.88) : vec3(1.10,1.08,1.03), 0.98*pow(clamp(h, 0., 1.), 1.32));
      vec3 cacc = pi6==3 ? mix(vec3(.02,.10,1.28), vec3(.14,.70,1.28), smoothstep(.12, .72, -gdir)) : mix(vec3(.03,.14,1.28), vec3(.16,.72,1.28), smoothstep(.14, .74, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.84)*tail);""",
    "dark tight rounder L-hook golden-white spark + softer royal-blue wrap + lag-3 polarity"
)

# 4. Per-phase pillowy bright rib blend + crisper dark lag-3 seam
rep(
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.180,0.500,0.060) : (pi6==1 ? vec3(0.240,0.800,1.120) : vec3(0.180,0.720,1.080))) : mix(SDL[pi6]*(pi6==3 ? 0.48 : 0.70), vec3(0.040,0.280,1.260), smoothstep(.00, .40, -gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? mix(0.076, 0.152, softIn) : mix(0.076, pi6==3 ? 0.128 : 0.138, softIn)), sdm));",
    "vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.240,0.580,0.060) : (pi6==1 ? vec3(0.250,0.810,1.130) : vec3(0.185,0.730,1.090))) : mix(SDL[pi6]*(pi6==3 ? 0.28 : 0.46), vec3(0.030,0.220,1.240), smoothstep(.00, .42, -gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? (pi6==0 ? mix(0.098, 0.182, softIn) : mix(0.082, 0.160, softIn)) : mix(0.078, pi6==3 ? 0.130 : 0.140, softIn)), sdm));",
    "per-phase pillowy bright rib blend + crisper dark lag-3 seam"
)

# 5. Rich saturated orange-gold bright rib skirt (SRB) + per-phase pillowy ridge glow
rep(
    "const vec3 SRB[3] = vec3[3](vec3(1.260,0.700,0.160),vec3(0.740,0.980,1.100),vec3(0.420,0.900,1.200));",
    "const vec3 SRB[3] = vec3[3](vec3(1.280,0.660,0.080),vec3(0.740,0.980,1.100),vec3(0.400,0.900,1.220));",
    "SRB rich orange-gold n548 skirt"
)
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.30,1.00,0.73) : (pi6==1 ? vec3(0.84,1.02,1.22) : vec3(0.94,1.08,1.22)), exp(-pow(sdr/(pi6==0 ? 0.054 : 0.052), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.620, exp(-pow(sdr/0.080, 2.))), (wb > .5 ? 0.790 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.090 : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.36,1.06,0.78) : (pi6==1 ? vec3(0.86,1.04,1.24) : vec3(0.96,1.10,1.24)), exp(-pow(sdr/(pi6==0 ? 0.052 : 0.050), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.084, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? {P.RW_B0:.3f} : {P.RW_B1:.3f}) : SRW[pi6]), 2.)));",
    "per-phase pillowy bright rib bloom + tight NW core"
)

# 6. X Scour #1: ease over-sharpened n548 outer-ring transition (LapVar 2480-2580, holds r=.90 >= 32.5 & ring MAE <= 13.0)
rep(
    "hc = mix(vec3(.00,.00,.00), hc*1.04, smoothstep(.0, .090, sdm)); hc = mix(hc, vec3(1.84,.80,.08), .88*exp(-pow(sdm/.022, 2.))); }",
    "hc = mix(vec3(.00,.00,.00), hc*1.03, smoothstep(.0, .088, sdm)); hc = mix(hc, vec3(1.84,.80,.08), .82*exp(-pow(sdm/.026, 2.))); }",
    "ease n548 outer-ring sharpness for LapVar"
)

# 7. SPG & APF
rep("const float SPG[6] = float[6](0.798,0.668,0.580,0.850,1.050,1.190);", f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});", "SPG")
rep("const float APF[6] = float[6](2.020,1.600,1.220,0.460,0.850,1.140);", f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});", "APF")

open("/workspace/music-visuals/app/visual.v5w.js", "w").write(src)
print("Patched visual.v5w.js (v5) OK")
