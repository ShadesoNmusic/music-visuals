import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import importlib
P = importlib.import_module("v5v-params")

src = open("/workspace/music-visuals/app/visual.v5u.js").read()

def rep(old, new, label):
    global src
    assert old in src, f"MISSING: {label}\n{old[:140]}"
    assert src.count(old) == 1, f"MULTIPLE ({src.count(old)}): {label}"
    src = src.replace(old, new, 1)

# 1. Deeper vibrant cobalt BBD + pure crimson-scarlet DBD
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.015,0.220,1.180),vec3(0.001,0.030,1.440),vec3(0.001,0.030,1.340),vec3(0.015,0.220,1.180),vec3(0.001,0.030,1.440),vec3(0.001,0.030,1.340)); const vec3 DBD[6] = vec3[6](vec3(0.880,0.100,0.004),vec3(0.880,0.100,0.004),vec3(0.880,0.100,0.004),vec3(0.880,0.100,0.004),vec3(0.920,0.165,0.004),vec3(0.900,0.205,0.005));",
    "const vec3 BBD[6] = vec3[6](vec3(0.002,0.240,1.300),vec3(0.001,0.028,1.460),vec3(0.001,0.020,1.440),vec3(0.002,0.240,1.300),vec3(0.001,0.028,1.460),vec3(0.001,0.020,1.440)); const vec3 DBD[6] = vec3[6](vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.775,0.088,0.001),vec3(0.800,0.160,0.001),vec3(0.775,0.200,0.001));",
    "BBD/DBD deeper cobalt & pure crimson"
)

# 2. Bright cell: lift n548 sat>.6 (~50%) and n550 sat>.6 (~67%)
rep(
    "vec3 midC = pi6==0 ? vec3(.38,.78,1.02) : (pi6==1 ? vec3(.004,.16,1.30) : vec3(.004,.14,1.22)); vec3 deepC = pi6==0 ? vec3(.01,.10,1.04) : vec3(.001,.008,1.30);",
    "vec3 midC = pi6==0 ? vec3(.04,.64,1.20) : (pi6==1 ? vec3(.003,.15,1.32) : vec3(.001,.09,1.32)); vec3 deepC = pi6==0 ? vec3(.003,.09,1.16) : vec3(.001,.006,1.38);",
    "midC/deepC vibrant cobalt"
)
rep(
    "cell = mix(cell, pi6==0 ? vec3(1.16,.96,.52) : (pi6==1 ? vec3(.74,.96,1.) : vec3(.34,.82,1.)), (pi6==0 ? 0.42 : 0.20)*mr*smoothstep(-.05, .82, -gdir)*4.*c*(1. - c)*(1. - .6*c));",
    "cell = mix(cell, pi6==0 ? vec3(1.06,.88,.30) : (pi6==1 ? vec3(.74,.96,1.) : vec3(.20,.74,1.08)), (pi6==0 ? 0.20 : 0.20)*mr*smoothstep(-.05, .82, -gdir)*4.*c*(1. - c)*(1. - .6*c));",
    "bright n548/n550 saturation restore"
)

# 3. Dark cell: tight golden-white inner-corner L-glow (hue 30-35, dark NW 5.0-5.8%, dark any255 13.8-14.6%, crimson body sat >= .83)
rep(
    """      float gSm = smoothstep(-.12, .80, gdir);
      float h = clamp(pow(clamp(mix(coC, coF, 0.45)*1.42, 0., 1.), 0.85)*gSm*smoothstep(.0, .14, sdm), 0., 1.);   /* v5u: smooth inward-biased orb gradient (coC + gdir, zero diagonal split) */
      float tail = smoothstep(-.12, .46, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .50 : .42, pi6==3 ? .72 : .64, coF));
      cell = mix(vec3(.34,.02,.01), DBD[pi6], pow(clamp(coF, 0., 1.), 0.52)); cell = mix(cell, pi6==5 ? vec3(.92,.32,.02) : vec3(.96,.34,.02), 0.22*pow(clamp(coF, 0., 1.), 1.35));
      cell = mix(cell, vec3(1.16,.70,.16), 0.82*pow(clamp(h, 0., 1.), 1.05));
      cell = mix(cell, pi6==5 ? vec3(1.22,1.20,1.14) : vec3(1.36,1.34,1.24), 0.98*pow(clamp(h, 0., 1.), 1.58));
      vec3 cacc = pi6==3 ? mix(vec3(.02,.14,1.28), vec3(.18,.90,1.28), smoothstep(.10, .68, -gdir)) : mix(vec3(.04,.20,1.28), vec3(.20,.92,1.28), smoothstep(.12, .70, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.98)*tail);""",
    """      float gSm = smoothstep(.00, .74, gdir);
      float h = clamp(pow(clamp(mix(coC, coF, 0.30)*1.56, 0., 1.), 0.78)*gSm*smoothstep(.0, .10, sdm), 0., 1.);   /* v5v: inward-corner L-glow (lifts hot-inward >=55%, zero diagonal wedge) */
      float tail = smoothstep(.04, .54, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .54 : .46, pi6==3 ? .74 : .66, coF));
      cell = mix(vec3(.42,.03,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.44)); cell = mix(cell, pi6==5 ? vec3(.79,.34,.003) : vec3(.82,.36,.003), 0.24*pow(clamp(coF, 0., 1.), 1.30));
      cell = mix(cell, vec3(0.87,.70,.03), 0.86*pow(clamp(h, 0., 1.), 1.06));
      cell = mix(cell, pi6==5 ? vec3(1.01,0.97,0.87) : vec3(1.17,1.13,1.03), 0.98*pow(clamp(h, 0., 1.), 1.40));
      vec3 cacc = pi6==3 ? mix(vec3(.02,.14,1.30), vec3(.18,.92,1.30), smoothstep(.10, .68, -gdir)) : mix(vec3(.04,.20,1.30), vec3(.20,.94,1.30), smoothstep(.12, .70, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.98)*tail);""",
    "dark crimson body sat + tight golden-white inner-corner L-glow"
)

# 4. Bright ridge skirt saturation (SRB) + smooth ridge peak (LapVar <= 2650, bright any255 15.0-16.2%, bright NW 10-11.5%)
rep(
    "const vec3 SRB[3] = vec3[3](vec3(1.240,0.720,0.240),vec3(0.780,0.985,1.080),vec3(0.620,0.960,1.140));",
    "const vec3 SRB[3] = vec3[3](vec3(1.260,0.700,0.160),vec3(0.740,0.980,1.100),vec3(0.420,0.900,1.200));",
    "SRB richer ridge skirt saturation for n548 & n550"
)
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.32,1.00,0.68) : (pi6==1 ? vec3(0.84,1.02,1.24) : vec3(0.84,1.04,1.26)), exp(-pow(sdr/0.058, 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.710, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? 0.815 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.087 : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.30,1.00,0.73) : (pi6==1 ? vec3(0.84,1.02,1.22) : vec3(0.94,1.08,1.22)), exp(-pow(sdr/(pi6==0 ? 0.054 : 0.052), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.080, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? {P.RW_B:.3f} : SRW[pi6]), 2.)));",
    "bright glowing ridge bloom + LapVar guard"
)

# 5. Balanced outer ring r=.90 >= 32.5 while holding ring MAE <= 13.0 and LapVar <= 2650
rep(
    "hc = mix(vec3(.00,.00,.00), hc, smoothstep(.0, .082, sdm)); hc = mix(hc, vec3(1.84,.80,.08), .92*exp(-pow(sdm/.024, 2.))); }",
    "hc = mix(vec3(.00,.00,.00), hc*1.04, smoothstep(.0, .090, sdm)); hc = mix(hc, vec3(1.84,.80,.08), .88*exp(-pow(sdm/.022, 2.))); }",
    "n548 outer r=.90 balanced contrast"
)
rep(
    "vec3 hd = mix(dbody*.32, dhot*1.52, 1.08*hcell + .18*smoothstep(.20, .78, coO));",
    "vec3 hd = mix(dbody*.28, dhot*1.54, 1.10*hcell + .18*smoothstep(.20, .78, coO));",
    "dark outer dbody/dhot balanced contrast"
)
rep(
    "hd = mix(dline, hd, ed);",
    "hd = mix(dline, hd*1.07, smoothstep(.0, .100, sdm));",
    "dark outer r=.90 balanced groove contrast"
)

# 6. SPG & APF
rep("const float SPG[6] = float[6](0.738,0.634,0.550,0.806,0.992,1.122);", f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});", "SPG")
rep("const float APF[6] = float[6](2.020,1.600,1.220,0.460,0.850,1.140);", f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});", "APF")

open("/workspace/music-visuals/app/visual.v5v.js", "w").write(src)
print("Patched visual.v5v.js (v7) OK")
