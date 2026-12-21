import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import importlib
P = importlib.import_module("v5u-params")

src = open("/workspace/music-visuals/app/visual.v5t.js").read()

def rep(old, new, label):
    global src
    assert old in src, f"MISSING: {label}\n{old[:140]}"
    assert src.count(old) == 1, f"MULTIPLE ({src.count(old)}): {label}"
    src = src.replace(old, new, 1)

# 1. Deeper vibrant cobalt BBD (n548 body sat -> .60, n550 disc sat>.6 -> 66-68%) + crimson-scarlet DBD (n551 hue 11-14 deg, sat >= .85)
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.035,0.240,1.120),vec3(0.001,0.035,1.420),vec3(0.001,0.040,1.280),vec3(0.035,0.240,1.120),vec3(0.001,0.035,1.420),vec3(0.001,0.040,1.280)); const vec3 DBD[6] = vec3[6](vec3(1.080,0.210,0.006),vec3(1.080,0.210,0.006),vec3(1.080,0.210,0.006),vec3(1.080,0.210,0.006),vec3(1.100,0.310,0.006),vec3(1.040,0.350,0.008));",
    "const vec3 BBD[6] = vec3[6](vec3(0.015,0.220,1.180),vec3(0.001,0.030,1.440),vec3(0.001,0.030,1.340),vec3(0.015,0.220,1.180),vec3(0.001,0.030,1.440),vec3(0.001,0.030,1.340)); const vec3 DBD[6] = vec3[6](vec3(0.880,0.100,0.004),vec3(0.880,0.100,0.004),vec3(0.880,0.100,0.004),vec3(0.880,0.100,0.004),vec3(0.920,0.165,0.004),vec3(0.900,0.205,0.005));",
    "BBD/DBD vibrant cobalt & crimson-scarlet"
)

# 2. Bright cell: keep single-dome cobalt, tighten orange bleed into n548 interior so n548 body sat rebounds 0.46 -> ~0.60
rep(
    "vec3 deepC = pi6==0 ? vec3(.02,.12,.98) : vec3(.001,.010,1.26); cell = mix(e0, midC, smoothstep(0., 0.30, c)); cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==0 ? 0.52 : 0.42));",
    "vec3 deepC = pi6==0 ? vec3(.01,.10,1.04) : vec3(.001,.008,1.30); cell = mix(e0, midC, smoothstep(0., 0.24, c)); cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==0 ? 0.40 : 0.38));",
    "bright n548/550 cobalt saturation"
)

# 3. Dark cell: truly radial inward-biased orb using coC (zero diagonal split! n552 hot-inward >= 56%, dark NW ~5.5-7.5%, dark any==255 ~13.8-14.5%, crimson bodies sat >= .85)
rep(
    """      float gSm = smoothstep(-.26, .72, gdir);
      float h = pow(clamp(coF, 0., 1.), 0.62)*gSm*smoothstep(.0, .18, sdm);   /* v5t: smooth inward-biased hot dome (zero split-triangle bevel) */
      float tail = smoothstep(-.12, .46, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .50 : .42, pi6==3 ? .72 : .64, coF));   /* v5t: expanded outer-crescent blue-violet/cyan */
      cell = mix(vec3(.44,.05,.01), DBD[pi6], pow(clamp(coF, 0., 1.), 0.55)); cell = mix(cell, pi6==5 ? vec3(1.00,.46,.04) : vec3(1.06,.48,.04), 0.38*pow(clamp(coF, 0., 1.), 1.25));
      cell = mix(cell, vec3(1.18,.80,.24), 0.92*pow(clamp(h, 0., 1.), 0.72));
      cell = mix(cell, pi6==5 ? vec3(1.30,1.16,.72) : vec3(1.44,1.28,.80), 0.96*pow(clamp(h, 0., 1.), 1.38));""",
    """      float gSm = smoothstep(-.12, .80, gdir);
      float h = clamp(pow(clamp(mix(coC, coF, 0.45)*1.42, 0., 1.), 0.85)*gSm*smoothstep(.0, .14, sdm), 0., 1.);   /* v5u: smooth inward-biased orb gradient (coC + gdir, zero diagonal split) */
      float tail = smoothstep(-.12, .46, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .50 : .42, pi6==3 ? .72 : .64, coF));
      cell = mix(vec3(.34,.02,.01), DBD[pi6], pow(clamp(coF, 0., 1.), 0.52)); cell = mix(cell, pi6==5 ? vec3(.92,.32,.02) : vec3(.96,.34,.02), 0.22*pow(clamp(coF, 0., 1.), 1.35));
      cell = mix(cell, vec3(1.16,.70,.16), 0.82*pow(clamp(h, 0., 1.), 1.05));
      cell = mix(cell, pi6==5 ? vec3(1.22,1.20,1.14) : vec3(1.36,1.34,1.24), 0.98*pow(clamp(h, 0., 1.), 1.58));""",
    "dark inward-biased coC orb + incandescent white-yellow spark + crimson body"
)

# 4. Bright ridges: slightly trim n550 white so n550 disc sat>.6 hits 66-68% and bright any==255 sits at 15.0-16.2%
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.34,1.00,0.68) : (pi6==1 ? vec3(0.84,1.02,1.24) : vec3(0.86,1.06,1.26)), exp(-pow(sdr/0.054, 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.760, exp(-pow(sdr/0.072, 2.))), (wb > .5 ? 0.830 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.086 : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.32,1.00,0.68) : (pi6==1 ? vec3(0.84,1.02,1.24) : vec3(0.84,1.04,1.26)), exp(-pow(sdr/0.058, 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.076, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? {P.RW_B:.3f} : SRW[pi6]), 2.)));",
    "bright ridge balance"
)

# 5. Outer ring r=.90 >= 32.5 + ring MAE <= 13.5
# keep t5 n548 outer groove 0.082
# keep t5 bright outer groove 0.084
# keep t5 dark outer groove 0.076
rep(
    "vec3 hd = mix(dbody*.46, dhot*1.26, .95*hcell + .22*smoothstep(.20, .78, coO));",
    "vec3 hd = mix(dbody*.32, dhot*1.52, 1.08*hcell + .18*smoothstep(.20, .78, coO));",
    "dark outer r=.90 angular contrast"
)

# 6. pc lag-3 balance (-0.68..-0.71) + SPG & APF
rep(
    "vec3 pc = mix(wb > .5 ? vec3(.46,.36,.46) : vec3(.38,.27,.36), wb > .5 ? vec3(.86,.80,.92) : vec3(.70,.62,.78), smoothstep(.62, .90, chv));",
    "vec3 pc = mix(wb > .5 ? vec3(.43,.34,.44) : vec3(.47,.36,.45), wb > .5 ? vec3(.83,.77,.89) : vec3(.82,.74,.88), smoothstep(.62, .90, chv));",
    "pc lag-3 balance"
)
rep("const float SPG[6] = float[6](0.736,0.628,0.544,0.676,0.838,0.968);", f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});", "SPG")
rep("const float APF[6] = float[6](1.940,1.620,1.240,0.440,0.840,1.060);", f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});", "APF")

open("/workspace/music-visuals/app/visual.v5u.js", "w").write(src)
print("Patched visual.v5u.js (u3) OK")
