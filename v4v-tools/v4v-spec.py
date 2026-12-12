# v4v spec stage (BossKin 00:46): per-phase colour table from X Scour's v4u verdict, gradient cells, thin dark lines + thin cream/ice ridge
def V(c): return "vec3(%.3f,%.3f,%.3f)"%tuple(x/255. for x in c)
DLc=[(94,65,71),(65,50,91),(49,39,94),(51,11,68),(70,17,49),(81,19,35)]
RGc=[(216,217,193),(190,211,216),(172,206,230),(193,182,179),(202,189,175),(216,202,179)]
CBc=[(81,98,164),(27,79,203),(8,49,189),(153,37,20),(181,66,10),(199,79,13)]
HCc=[(194,189,131),(101,163,224),(119,129,153),(234,137,50),(243,162,61),(249,177,69)]
RMc=[(219,173,93),(117,195,227),(37,136,226),(25,3,105),(106,7,17),(177,18,9)]
def A6(n,L): return "    const vec3 %s[6] = vec3[6](%s);\n"%(n,",".join(V(c) for c in L))
PG=[g('PG0'),g('PG1'),g('PG2'),g('PG3'),g('PG4'),g('PG5')]
i0=s.index("    vec3 RBL = "); j0=s.index("    gm *= wb > .5 ? 1. : "); j0=s.index("\n",j0)+1
blk=A6('SDL',DLc)+A6('SRG',RGc)+A6('SCB',CBc)+A6('SHC',HCc)+A6('SRM',RMc)
blk+="    const float SPG[6] = float[6](%s);\n"%",".join("%.3f"%x for x in PG)
blk+="""    int pi6 = int(floor(fract(ph)*6.)) %% 6;   /* v4v spec: hard per-frame phase index (n548..n553 order) */
    float hotc = mix(1., %.3f, abs(par - wb));   /* half-cycle swap: hot cores move to the other cell parity (lag-3 inversion) */
    vec3 cell = mix(SCB[pi6], SHC[pi6], pow(core, %.3f)*hotc);   /* saturated in-phase gradient: body -> hot core */
    cell = mix(wb > .5 ? vec3(.212,.106,.349) : SDL[pi6]*1.3, cell, smoothstep(0., %.3f, cpro));   /* purple / dark-red shadow side toward the lattice */
    cell *= mix(%.3f, 1., hotc);
    vec3 gm = mix(SDL[pi6], cell, smoothstep(.02, wb > .5 ? %.3f : %.3f, sdm));   /* thin dark structural lines (wider on dark phases) */
    gm = mix(gm, SRG[pi6], %.3f*exp(-pow(sdm/%.3f, 2.)));   /* thin cream/ice highlight ridge (190-216, never 255) */
    gm = mix(gm, SRM[pi6]*mix(.8, 1.1, smoothstep(%.3f, .97, r/D)), smoothstep(%.3f, %.3f, r/D));   /* rim */
    gm *= SPG[pi6];
"""%(g('HOTD'),g('HCP'),g('SHW'),g("HOTB"),g("LW"),g("LWD"),g('RGA'),g('RGW'),g('RMR'),g('RMR'),g('RMR')+.02)
s=s[:i0]+blk+s[j0:]
s=s.replace("1.000*gLate*(1. - smoothstep(.88, .93, r/D))); }","1.000*gLate*(1. - smoothstep(.985, .995, r/D))); }",1)
assert "rm*0.850" in s; s=s.replace("rm*0.850","rm*0.000",1)
