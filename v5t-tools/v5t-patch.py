import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import importlib
P = importlib.import_module("v5t-params")

src = open("/workspace/music-visuals/app/visual.v5s.js").read()

def rep(old, new, label):
    global src
    assert old in src, f"MISSING: {label}\n{old[:140]}"
    assert src.count(old) == 1, f"MULTIPLE ({src.count(old)}): {label}"
    src = src.replace(old, new, 1)

# 1. Smooth gdir across cell equator (eliminates razor-sharp pyramid crease while keeping strong inward bias)
rep(
    "eR = nR*0.0120*D, cR = nR*-0.0300*D;",
    "eR = nR*0.0220*D, cR = nR*-0.0300*D;",
    "eR smooth gdir"
)
rep(
    "gdir = clamp((dP - dM)/(2.*0.0120*D), -1., 1.);",
    "gdir = clamp((dP - dM)/(2.*0.0220*D), -1., 1.);",
    "gdir divisor"
)

# 2. Continuous single-dome coF (inside cells) + crisp coO (for outer ring r>.74) + deep cobalt BBD / saturated scarlet DBD
rep(
    "const vec3 BBD[6] = vec3[6](vec3(0.060,0.360,1.040),vec3(0.001,0.050,1.340),vec3(0.001,0.055,1.200),vec3(0.060,0.360,1.040),vec3(0.001,0.050,1.340),vec3(0.001,0.055,1.200)); const vec3 DBD[6] = vec3[6](vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.020,0.220,0.008),vec3(1.060,0.320,0.008),vec3(1.000,0.360,0.010));",
    "const vec3 BBD[6] = vec3[6](vec3(0.035,0.240,1.120),vec3(0.001,0.035,1.420),vec3(0.001,0.040,1.280),vec3(0.035,0.240,1.120),vec3(0.001,0.035,1.420),vec3(0.001,0.040,1.280)); const vec3 DBD[6] = vec3[6](vec3(1.080,0.210,0.006),vec3(1.080,0.210,0.006),vec3(1.080,0.210,0.006),vec3(1.080,0.210,0.006),vec3(1.100,0.310,0.006),vec3(1.040,0.350,0.008));",
    "BBD/DBD"
)
rep(
    "float coF = smoothstep(.02, 0.320, sdF), coC = smoothstep(.02, 0.320, sdC);",
    "float coO = smoothstep(.02, 0.300, sdF); float coF = 1. - exp(-max(sdF - .010, 0.)/0.165), coC = 1. - exp(-max(sdC - .010, 0.)/0.165);",
    "coF smooth dome + coO outer"
)

# 3. Bright cell: single continuous glowing dome (deep cobalt body on n548/549/550, ZERO inner-diamond sticker, ZERO sharp dot)
rep(
    """      { vec3 e0 = pi6==0 ? vec3(1.22,.46,.04) : (pi6==1 ? vec3(.16,.70,1.16) : vec3(.16,.70,1.12)); vec3 e1 = pi6==0 ? vec3(1.12,.72,.16) : (pi6==1 ? vec3(.006,.22,1.22) : vec3(.008,.20,1.12)); vec3 e2 = pi6==0 ? vec3(.04,.76,1.02) : (pi6==1 ? vec3(.001,.045,1.24) : vec3(.001,.04,1.14)); cell = mix(e0, e1, smoothstep(0., .20, c)); cell = mix(cell, e2, smoothstep(.15, .35, c)); cell = mix(cell, BBD[pi6], smoothstep(.26, .50, c)); cell = mix(cell, pi6==0 ? vec3(.04,.16,.96) : vec3(.001,.014,1.18), 0.820*smoothstep(.44, .86, c)); }   /* v5s: per-phase bright cell edges (orange / ice-white / electric blue) */
      cell = mix(cell, vec3(.92,.95,.86), 0.500*smoothstep(.94, 1., c));
      { float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(0.400, h1), sz = mix(.48, .76, h2);   /* v5s: per-cell hash, mid radius only */
        cell = mix(cell, pi6==0 ? vec3(1.,.90,.42) : (pi6==1 ? vec3(.82,.97,1.) : vec3(.38,.84,1.)), (pi6==0 ? 0.850 : 0.450)*mr*smoothstep(.18, .75, -gdir)*smoothstep(.08, .22, c)*(1. - smoothstep(.34, .54, c)));   /* v5s: per-phase bright side (yellow at n548, ice at n549, sky-blue at n550) */   /* v5s: yellow-white outward side */
        cell = mix(cell, mix(vec3(.01,.04,.46), vec3(.12,.05,.24), h3), 0.240*mr*on*mix(.6, 1., h3)*smoothstep(sz, sz + .26, c));   /* v5s: irregular near-black / dark-red cores */
        float spk = smoothstep(.80, .95, sin(sdF*41. + h2*6.28)*sin(sdC*37. + h3*6.28))*smoothstep(.28, .40, c)*(1. - smoothstep(.62, .74, c)); cell = mix(cell, vec3(.02,.06,.38), 0.140*mr*step(.35, h2)*spk); } }   /* v5s: small dark specks inside the blue */""",
    """      { vec3 e0 = pi6==0 ? vec3(1.26,.54,.06) : (pi6==1 ? vec3(.26,.76,1.18) : vec3(.18,.68,1.16)); vec3 midC = pi6==0 ? vec3(.38,.78,1.02) : (pi6==1 ? vec3(.004,.16,1.30) : vec3(.004,.14,1.22)); vec3 deepC = pi6==0 ? vec3(.02,.12,.98) : vec3(.001,.010,1.26); cell = mix(e0, midC, smoothstep(0., 0.30, c)); cell = mix(cell, BBD[pi6], pow(clamp(c, 0., 1.), pi6==0 ? 0.52 : 0.42)); cell = mix(cell, deepC, 0.78*pow(clamp(c, 0., 1.), 1.25)); float mr = smoothstep(.20, .34, r/D)*(1. - smoothstep(.66, .78, r/D)); cell = mix(cell, pi6==0 ? vec3(1.16,.96,.52) : (pi6==1 ? vec3(.74,.96,1.) : vec3(.34,.82,1.)), (pi6==0 ? 0.42 : 0.20)*mr*smoothstep(-.05, .82, -gdir)*4.*c*(1. - c)*(1. - .6*c)); } }   /* v5t: single-dome cobalt bright cells (zero inner-diamond sticker) */""",
    "bright single-dome cell"
)

# 4. Dark cell: smooth inward-biased hot dome (hot-inward >=56%, L 158/178/188) + expanded blue-violet/cyan outer crescent (30/24/24%) + scarlet body sat >=.82!
rep(
    """      float h = exp(-pow((coF - .46)/.42, 2.))*smoothstep(-.06, .60, gdir)*smoothstep(.02, .17, sdm);   /* v5s: soft pillowy golden-white dome */
      float tail = smoothstep(.10, .44, -gdir)*smoothstep(.00, .08, coF)*(1. - smoothstep(pi6==3 ? .18 : .15, pi6==3 ? .33 : .28, coF));   /* v5s: tight outer-crescent blue-violet/cyan preserving scarlet sat */
      cell = mix(vec3(.46,.07,.02), DBD[pi6], smoothstep(0., .32, coF)); cell = mix(cell, pi6==5 ? vec3(.96,.45,.05) : vec3(1.,.46,.05), 0.34*smoothstep(.52, .96, coF));
      cell = mix(cell, vec3(1.,.70,.20), smoothstep(.04, .34, h)); cell = mix(cell, vec3(1.12,.92,.46), smoothstep(.22, .58, h)); cell = mix(cell, pi6==5 ? vec3(1.28,1.16,.78) : vec3(1.42,1.26,.86), smoothstep(.46, .84, h));
      vec3 cacc = pi6==3 ? mix(vec3(.02,.12,1.22), vec3(.16,.86,1.22), smoothstep(.24, .68, -gdir)) : mix(vec3(.04,.18,1.22), vec3(.18,.88,1.22), smoothstep(.26, .70, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.98)*tail);
      { float h1 = fract(sin(cH*91.7 + 3.1)*43758.5453), h2 = fract(sin(cH*47.3 + 9.2)*24634.6345), h3 = fract(sin(cH*13.9 + 5.5)*35791.2), mr = smoothstep(.24, .34, r/D)*(1. - smoothstep(.64, .74, r/D)), on = step(0.400, h1), sz = mix(.44, .72, h2); cell = mix(cell, vec3(1.,.76,.28), 0.450*mr*on*smoothstep(-.20, .48, gdir)*smoothstep(sz, sz + .26, coF)); } }""",
    """      float gSm = smoothstep(-.26, .72, gdir);
      float h = pow(clamp(coF, 0., 1.), 0.62)*gSm*smoothstep(.0, .18, sdm);   /* v5t: smooth inward-biased hot dome (zero split-triangle bevel) */
      float tail = smoothstep(-.12, .46, -gdir)*smoothstep(.0, .06, coF)*(1. - smoothstep(pi6==3 ? .50 : .42, pi6==3 ? .72 : .64, coF));   /* v5t: expanded outer-crescent blue-violet/cyan */
      cell = mix(vec3(.44,.05,.01), DBD[pi6], pow(clamp(coF, 0., 1.), 0.55)); cell = mix(cell, pi6==5 ? vec3(1.00,.46,.04) : vec3(1.06,.48,.04), 0.38*pow(clamp(coF, 0., 1.), 1.25));
      cell = mix(cell, vec3(1.18,.80,.24), 0.92*pow(clamp(h, 0., 1.), 0.72));
      cell = mix(cell, pi6==5 ? vec3(1.30,1.16,.72) : vec3(1.44,1.28,.80), 0.96*pow(clamp(h, 0., 1.), 1.38));
      vec3 cacc = pi6==3 ? mix(vec3(.02,.14,1.28), vec3(.18,.90,1.28), smoothstep(.10, .68, -gdir)) : mix(vec3(.04,.20,1.28), vec3(.20,.92,1.28), smoothstep(.12, .70, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 1.00 : 0.98)*tail); }""",
    "dark single-dome cell"
)

# 5. Balanced dome-to-lattice blend inside r < 0.86 (LapVar ~2550-2650, bright any==255 ~15%, bright NW ~10.5%)
rep(
    "float softIn = 1. - smoothstep(0.80, 0.88, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? mix(0.108, 0.165, softIn) : mix(0.108, pi6==3 ? 0.128 : 0.142, softIn)), sdm));",
    "float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? mix(0.076, 0.152, softIn) : mix(0.076, pi6==3 ? 0.128 : 0.138, softIn)), sdm));",
    "softIn balanced dome blend"
)
rep(
    "vec3(0.040,0.220,1.100), smoothstep(.10, .48, -gdir)",
    "vec3(0.040,0.280,1.260), smoothstep(.00, .40, -gdir)",
    "dark lattice cyan-blue crescent"
)
rep(
    "vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.22,1.04,0.82) : (pi6==1 ? vec3(1.06,1.12,1.18) : vec3(0.98,1.12,1.22)), exp(-pow(sdr/0.056, 2.))) : srg; gm = mix(gm, srgc*mix(1.04, 1.690, exp(-pow(sdr/0.074, 2.))), (wb > .5 ? 0.808 : 0.000)*exp(-pow(sdr/(wb > .5 ? 0.080 : SRW[pi6]), 2.)));",
    f"vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.34,1.00,0.68) : (pi6==1 ? vec3(0.84,1.02,1.24) : vec3(0.86,1.06,1.26)), exp(-pow(sdr/0.054, 2.))) : srg; gm = mix(gm, srgc*mix(1.04, {P.RPK_B:.3f}, exp(-pow(sdr/0.072, 2.))), (wb > .5 ? {P.RS_B:.3f} : 0.000)*exp(-pow(sdr/(wb > .5 ? {P.RW_B:.3f} : SRW[pi6]), 2.)));",
    "srgc balanced glowing ridges"
)

# 6. Outer ring (r > 0.74): use crisp coO + fiery tangerine n548 rim (R ~210, ring MAE <=14) + r=.90 >= 33!
rep(
    """        float ed = smoothstep(.0, .064, sdm);
        if (pi6 == 0) { hc = mix(vec3(1.70,.58,.03), mix(vec3(.02,.34,.92), vec3(.10,.64,.94), smoothstep(.08, .42, coF)), .86*smoothstep(.04, .18, coF)*(1. - smoothstep(.34, .60, coF))*(1. - .48*smoothstep(.91, .97, rr))); hc = mix(hc, mix(vec3(1.66,.90,.14), vec3(.06,.60,.94), smoothstep(-.05, .60, gdir)*(1. - .54*smoothstep(.91, .97, rr))), smoothstep(.30, .58, coF)); hc = mix(hc, vec3(1.56,1.12,.46), smoothstep(.74, .94, coF)); hc = mix(vec3(.00,.00,.00), hc, smoothstep(.0, .052, sdm)); hc = mix(hc, vec3(1.58,.84,.16), .90*exp(-pow(sdm/.024, 2.))); }   /* v5m n548: crisp orange-gold scalloped outer cells (219,163,79) */
        else if (pi6 == 1) { hc = mix(vec3(.04,.18,.92), vec3(.48,.92,1.04), smoothstep(.04, .30, coF)*(1. - smoothstep(.42, .68, coF))); hc = mix(hc, vec3(1.06,1.12,1.16), smoothstep(.40, .74, coF)); hc = mix(vec3(1.02,1.08,1.14), hc, ed); hc = mix(hc, vec3(1.14,1.16,1.18), .96*exp(-pow(sdm/.042, 2.))); }   /* v5m n549: glowing ice-white ridges over deep royal-blue outer cells (139,202,215) */
        else { hc = mix(vec3(.02,.12,.86), vec3(.28,.78,1.08), smoothstep(.04, .34, coF)*(1. - smoothstep(.44, .74, coF))); hc = mix(hc, vec3(.84,1.04,1.14), smoothstep(.44, .78, coF)); hc = mix(vec3(.50,.90,1.10), hc, ed); hc = mix(hc, vec3(.82,1.06,1.16), .92*exp(-pow(sdm/.042, 2.))); }   /* v5m n550: glowing electric-blue ridges over deep cobalt outer cells (76,158,226) */
        gm = mix(gm, hc, smoothstep(0.740, 0.840, rr)); }
      else { float ed = smoothstep(.0, .052, sdm); float hcell = exp(-pow((coF - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);
        vec3 dbody = pi6==3 ? vec3(.03,.01,1.96) : (pi6==4 ? vec3(.44,.01,.07) : vec3(.70,.06,.02));
        vec3 dhot  = pi6==3 ? vec3(.14,.08,2.40) : (pi6==4 ? vec3(1.20,.10,.12) : vec3(1.22,.32,.04));
        vec3 dline = vec3(.00,.00,.00);
        vec3 hd = mix(dbody*.50, dhot*1.26, .95*hcell + .22*smoothstep(.20, .78, coF));
        if (pi6 == 3) hd = mix(hd, vec3(.10,.04,.94), .35*smoothstep(.08, .65, -gdir)*smoothstep(.05, .28, coF));""",
    """        float ed = smoothstep(.0, .084, sdm);
        if (pi6 == 0) { hc = mix(vec3(1.98,.58,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(1.92,.86,.08), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(1.80,1.08,.22), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc, smoothstep(.0, .082, sdm)); hc = mix(hc, vec3(1.84,.80,.08), .92*exp(-pow(sdm/.024, 2.))); }
        else if (pi6 == 1) { hc = mix(vec3(.03,.16,.92), vec3(.48,.92,1.06), smoothstep(.04, .30, coO)*(1. - smoothstep(.42, .68, coO))); hc = mix(hc, vec3(1.12,1.18,1.22), smoothstep(.40, .74, coO)); hc = mix(vec3(1.06,1.12,1.18), hc, ed); hc = mix(hc, vec3(1.18,1.20,1.22), .96*exp(-pow(sdm/.042, 2.))); }
        else { hc = mix(vec3(.02,.10,.86), vec3(.28,.78,1.10), smoothstep(.04, .34, coO)*(1. - smoothstep(.44, .74, coO))); hc = mix(hc, vec3(.88,1.08,1.18), smoothstep(.44, .78, coO)); hc = mix(vec3(.52,.92,1.14), hc, ed); hc = mix(hc, vec3(.86,1.10,1.20), .92*exp(-pow(sdm/.042, 2.))); }
        gm = mix(gm, hc, smoothstep(0.740, 0.840, rr)); }
      else { float ed = smoothstep(.0, .076, sdm); float hcell = exp(-pow((coO - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);
        vec3 dbody = pi6==3 ? vec3(.03,.01,2.08) : (pi6==4 ? vec3(.46,.01,.06) : vec3(.72,.05,.02));
        vec3 dhot  = pi6==3 ? vec3(.14,.08,2.50) : (pi6==4 ? vec3(1.24,.10,.10) : vec3(1.32,.30,.04));
        vec3 dline = vec3(.00,.00,.00);
        vec3 hd = mix(dbody*.46, dhot*1.26, .95*hcell + .22*smoothstep(.20, .78, coO));
        if (pi6 == 3) hd = mix(hd, vec3(.10,.04,.90), .35*smoothstep(.08, .65, -gdir)*smoothstep(.05, .28, coO));""",
    "outer ring coO + fiery tangerine n548 + r=.90 crispness"
)

# 7. pc lag-3 nudge + SPG & APF
rep("gm = mix(gm, pc, 0.740*(1. - smoothstep(.12, .30, rr)));", "gm = mix(gm, pc, 0.810*(1. - smoothstep(.12, .30, rr)));", "pc lag-3")
rep("const float SPG[6] = float[6](0.674,0.598,0.536,0.722,0.896,0.998);", f"const float SPG[6] = float[6]({','.join(f'{x:.3f}' for x in P.SPG)});", "SPG")
rep("const float APF[6] = float[6](1.940,1.660,1.240,0.390,0.790,0.990);", f"const float APF[6] = float[6]({','.join(f'{x:.3f}' for x in P.APF)});", "APF")

open("/workspace/music-visuals/app/visual.v5t.js", "w").write(src)
print("Patched visual.v5t.js (t2) OK")
