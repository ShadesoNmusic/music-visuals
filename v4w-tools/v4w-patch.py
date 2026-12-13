# v4w: built on the frozen v4v (84f5a51).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4w-tools/v4w-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','84f5a51:visual.v4v.js']).decode()
F=lambda L:",".join("%.3f"%x for x in L)
i0=s.index("    float par = 0.; float cpro = 0.;"); j0=s.index("    gm *= SPG[pi6];\n")+len("    gm *= SPG[pi6];\n")
old=s[i0:j0]
keep=[l for l in old.split("\n") if l.strip().startswith("const vec3 S")]
assert len(keep)==5
NA=g('NA'); NI=g('NI')
blk="    int pi6 = int(floor(fract(ph)*6.)) %% 6;   /* v4w: hard per-frame phase index (n548..n553) */\n"%()
blk+="\n".join(l for l in keep if "SRM" not in l or True)+"\n"
blk+="    const float SLW[6] = float[6](%s); const float SHP[6] = float[6](%s); const float SRW[6] = float[6](%s); const float SPG[6] = float[6](%s);   /* v4w per-phase line width / hot-core reach / ridge width / gain */\n"%(F(g('SLW')),F(g('SHP')),F(g('SRW')),F(g('SPG')))
blk+="""    float par = 0.; float cpro = 0.;
    { float aR = 0.500*D, dmin = 1e3, cnt = 0.; for (int k = 0; k < %d; k++) { float th = tR*0.250 + 6.2831853*float(k)/%d.; vec2 c = aR*vec2(cos(th), sin(th)); float dc = length(uv - c); dmin = min(dmin, abs(dc - aR)); cnt += step(dc, aR); }
      float sc0 = 1./clamp(r/D/0.350, 0.120, 1.);
      sdm = dmin/D*5.500*sc0;
      float aI = %.3f*D, dI = 1e3, cI = 0.; for (int k = 0; k < %d; k++) { float th = -tR*0.250 + 6.2831853*(float(k) + .5)/%d.; vec2 c = aI*vec2(cos(th), sin(th)); float dc = length(uv - c); dI = min(dI, abs(dc - aI)); cI += step(dc, aI); }
      sdm = min(sdm, dI/D*%.3f*sc0 + smoothstep(%.3f, %.3f, r/D));   /* v4w: fine inner mesh at r < .3 D (counter-rotating small circles) */
      par = mod(cnt + cI, 2.); }
    cpro = smoothstep(.02, 0.100, sdm);
    float core = pow(smoothstep(.02, @CPR@, sdm), 1.500);   /* v4w: hot-core profile spans the whole (bigger) cell */
    float hotc = mix(1., %.3f, abs(par - wb));   /* half-cycle swap: hot cores on the other cell parity (lag-3) */
    vec3 cell = mix(SCB[pi6], SHC[pi6], pow(core, SHP[pi6])*hotc);   /* in-phase gradient body -> hot core; n548 short reach so the blue-purple body shows */
    cell *= mix(%.3f, 1., core);   /* v4w: in-hue brightness gradient across each cell (in-cell std) */
    cell = mix(wb > .5 ? vec3(.212,.106,.349) : SDL[pi6]*1.3, cell, smoothstep(0., %.3f, cpro));   /* purple / dark-red shadow side */
    cell *= mix(wb > .5 ? @HBB@ : %.3f, 1., hotc);   /* parity dim (lighter on bright phases) */
    vec3 gm = mix(SDL[pi6], cell, smoothstep(.02, SLW[pi6], sdm));   /* dark structural lattice; dark phases get their darkness from wider lattice, not gain */
    gm = mix(gm, SRG[pi6], %.3f*exp(-pow(sdm/SRW[pi6], 2.)));   /* cream/ice ridge (<= 216) */
    gm = mix(gm, SRM[pi6]*mix(.8, 1.1, smoothstep(0.880, .97, r/D)), smoothstep(0.880, 0.900, r/D));   /* rim */
    gm = min(gm*SPG[pi6], vec3(.847,.851,.902));   /* v4w: per-phase gain capped at the ref ridge level (never 255) */
"""%(NA,NA,g('AIR'),NI,NI,g('SDI'),g('IR0'),g('IR1'),g('HOTD'),g('TXL'),g('SHW'),g('HOTB'),g('RGA'))
blk=blk.replace('@CPR@','%.3f'%g('CPR')).replace('@HBB@','%.3f'%g('HBB'))
exec(open(A+'v4w-tools/v4w-p2.py').read())
s=s[:i0]+blk+s[j0:]
old_pi=s.count("int pi6"); assert old_pi==1, old_pi
s=s.replace("v4v","v4w")
open(A+'visual.v4w.js','w').write(s); print('ok v4w')
