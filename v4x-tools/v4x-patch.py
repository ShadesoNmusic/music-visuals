# v4x: built on the frozen v4w (5d215b1).
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4x-tools/v4x-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','5d215b1:visual.v4w.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
# glowing dark bodies: less texture/shadow/parity dim on dark phases
rep("cell *= mix(0.600, 1., core);","cell *= mix(wb > .5 ? 0.600 : %.3f, 1., core);"%g('TXD'))
rep("cell, smoothstep(0., 0.500, cpro));   /* purple","cell, smoothstep(0., wb > .5 ? 0.500 : %.3f, cpro));   /* v4x: narrow dark shadow; purple"%g('SHD'))
rep("cell *= mix(wb > .5 ? 0.800 : 0.750, 1., hotc);","if (wb > .5) cell *= mix(0.800, 1., hotc); else cell = mix(SDL[pi6]*1.4, cell, mix(%.3f, 1., hotc));   /* v4x: off-parity dark-phase cells fall to the dark lattice colour (not brown) */"%g('HBD'))
rep("gm = min(gm*SPG[pi6],","if (wb < .5) gm *= mix(%.3f, 1., smoothstep(.08, .32, r/D));   /* v4x: darker centre on dark phases (half-cycle inversion, lag-3) */\n    gm = min(gm*SPG[pi6],"%g('CDK'))
# ridge rings moved off the bodies onto the lattice edge
rep("float sdr = wb > .5 ? sdm : abs(sdm - 0.140);","float sdr = wb > .5 ? sdm : abs(sdm - %.3f*SLW[pi6]);   /* v4x: dark-phase cream ridge at the lattice edge, off the cell body */"%g('RRF'))
s=re.sub(r"const float SRW\[6\] = float\[6\]\([^,]*,[^,]*,[^,]*,",lambda m:"const float SRW[6] = float[6](%.3f,%.3f,%.3f,"%(g('SRWB'),g('SRWB'),g('SRWB')*.9),s,1)
s=re.sub(r"const float SLW\[6\] = float\[6\]\([^)]*\);","const float SLW[6] = float[6](0.050,0.050,0.050,%s);"%F(g('SLWD')),s,1)
s=re.sub(r"const float SPG\[6\] = float\[6\]\(([^,]*),([^,]*),([^,]*),[^)]*\);",lambda m:"const float SPG[6] = float[6](%s,%s);"%(F(g('SPGB')),F(g('SPGD'))),s,1)
# n548 orange cells: weighted per-circle hash -> a real cell id
rep("cnt += step(dc, aR); }","cnt += step(dc, aR); cw += step(dc, aR)*fract(sin(float(k)*12.9898 + 4.1)*43758.5453); }")
rep("{ float aR = 0.500*D, dmin = 1e3, cnt = 0.;","float cw = 0.; { float aR = 0.500*D, dmin = 1e3, cnt = 0.;")
rep("(1. - step(0.170, fract(cid*.618 + .1))));","%.3f*(1. - step(%.3f, fract(sin(cw*78.233 + 1.7)*43758.5453))));"%(g('ORM'),g('OFR')))
# outer density
rep("k < 11; k++) { float th = tR*0.250 + 6.2831853*float(k)/11.;","k < %d; k++) { float th = tR*0.250 + 6.2831853*float(k)/%d.;"%(g('NA'),g('NA')))
# cream ridges, peak ~248
rep("SRG[pi6]*mix(1., 1.200,","SRG[pi6]*mix(1., %.3f,"%g('RGK'))
rep("gm = min(gm*SPG[pi6], vec3(1.));","gm = min(gm*SPG[pi6], vec3(%.3f));   /* v4x: cap at the ref ridge peak (248) */"%g('CAP'))
# continuous phase: blend adjacent table entries by the fractional cycle position
rep("float ph = fract(tR*5. + 0.070);","float ph = fract(tR*5. + %.3f);"%g('PHA'))
rep("    int pi6 = int(floor(fract(ph)*6.)) % 6;","    int pi6 = int(floor(fract(ph)*6.)) %% 6; int pn6 = (pi6 + 1) %% 6; float pw = %.3f;   /* v4x: sub-frame phase blend toward the next palette entry */"%g('PBW'))
for T in ['SDL','SRG','SCB','SHC','SRM']:
    i=s.index("const vec3 %s[6]"%T); j=s.index(";",i)+1
    s=s[:j]+" vec3 %s_ = mix(%s[pi6], %s[pn6], pw);"%(T,T,T)+s[j:]
k0=s.index("float par = 0.; float cpro = 0.;"); k1=s.index("gm = min(gm*SPG[pi6]")
blk=s[k0:k1]
for T in ['SDL','SRG','SCB','SHC','SRM']: blk=blk.replace("%s[pi6]"%T,"%s_"%T)
s=s[:k0]+blk+s[k1:]
# --- v4x stage B (X Scour v4w verdict 01:51): density first, dark centre ice mesh, blue bright cores
rep("float cw = 0.; {","float cw = 0.; float sdi = 1e3; {")
rep("par = mod(cnt + cI, 2.); cid = cnt + cI; }","par = mod(cnt + cI, 2.); cid = cnt + cI; sdi = dI/D*5.500*sc0; }")
rep("    gm = min(gm*SPG[pi6],","    if (wb < .5) gm = mix(gm, vec3(.86,.93,1.), %.3f*exp(-pow(sdi/%.3f, 2.))*(1. - smoothstep(.20, .32, r/D)));   /* v4x: dense white/ice centre mesh on dark phases */\n    gm = min(gm*SPG[pi6],"%(g('MWA'),g('MWW')))
rep("float core = pow(smoothstep(.02, 0.400, sdm), 1.500);","float core = pow(smoothstep(.02, %.3f, sdm), 1.500);"%g('CPR'))
i=s.index("const vec3 SHC[6]"); j=s.index(";",i)
s=s[:i]+"const vec3 SHC[6] = vec3[6](vec3(%.3f,%.3f,%.3f),vec3(0.420,0.624,0.816),vec3(%.3f,%.3f,%.3f),vec3(0.925,0.596,0.247),vec3(0.945,0.671,0.278),vec3(0.957,0.718,0.314))"%(150/255.,180/255.,230/255.,110/255.,150/255.,225/255.)+s[j:]
rep("dmin = min(dmin, abs(dc - aR)); cnt += step(dc, aR);","float om = mod(float(k), 2.)*(wb > .5 ? smoothstep(%.3f, %.3f, r/D) : smoothstep(%.3f, %.3f, r/D)); dmin = min(dmin, abs(dc - aR) + 9.*om); cnt += step(dc, aR)*(1. - om);   /* v4x: alternate circles fade out beyond r~.6 D -> cells grow outward like the ref */"%(g("OMB0"),g("OMB1"),g("OM0"),g("OM1")))
s=s.replace("v4w","v4x")
open(A+'visual.v4x.js','w').write(s); print('ok v4x')
