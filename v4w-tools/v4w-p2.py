# v4w stage 2 (X Scour v4v verdict 01:10): new body/core table, brighter wider ridges (cap lifted), dark-only centre mesh, n548 orange cells
import re
def V(c): return "vec3(%.3f,%.3f,%.3f)"%tuple(x/255. for x in c)
CB=[(69,101,180),(27,71,197),(22,48,173),(164,47,19),(187,75,19),(199,87,25)]
HC=[(170,191,162),(107,159,208),(119,129,153),(236,152,63),(241,171,71),(244,183,80)]
def R1(a,b):
    global blk
    assert blk.count(a)==1, a[:80]; blk=blk.replace(a,b)
blk=re.sub(r"const vec3 SCB\[6\] = vec3\[6\]\([^;]*\);","const vec3 SCB[6] = vec3[6](%s);"%",".join(V(c) for c in CB),blk)
blk=re.sub(r"const vec3 SHC\[6\] = vec3\[6\]\([^;]*\);","const vec3 SHC[6] = vec3[6](%s);"%",".join(V(c) for c in HC),blk)
R1("gm = mix(gm, SRG[pi6], ","gm = mix(gm, min(SRG[pi6]*mix(1., %.3f, exp(-pow(sdm/(.5*SRW[pi6]), 2.))), vec3(1.)), "%g('RGK'))
R1("vec3(.847,.851,.902));","vec3(1.));")
R1("r/D));   /* v4w: fine inner mesh","r/D) + 9.*wb);   /* v4w: fine inner mesh (dark phases only)")
R1("float par = 0.; float cpro = 0.;","float par = 0.; float cpro = 0.; float cid = 0.;")
R1("par = mod(cnt + cI, 2.); }","par = mod(cnt + cI, 2.); cid = cnt + cI; }")
R1("    vec3 gm = mix(SDL[pi6], cell,","    if (pi6 == 0) cell = mix(cell, mix(vec3(.831,.275,.039), vec3(.96,.62,.24), pow(core, 2.)), (1. - step(%.3f, fract(cid*.618 + .1))));   /* v4w: n548 orange cells (ref ~16%%) */\n    vec3 gm = mix(SDL[pi6], cell,"%g('OFR'))
R1("sdm/(.5*SRW[pi6])","sdr/(.5*SRW[pi6])"); R1("pow(sdm/SRW[pi6], 2.)","pow(sdr/SRW[pi6], 2.)")
R1("    vec3 gm = mix(SDL[pi6], cell,","    float sdr = wb > .5 ? sdm : abs(sdm - %.3f);   /* v4w: dark phases: cream ridge rings inside the cells (sphere rims), lattice stays dark -> half-cycle inversion */\n    vec3 gm = mix(SDL[pi6], cell,"%g('RDO'))
