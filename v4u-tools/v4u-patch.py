# v4u: built on the frozen v4t (b5d7343). BossKin 00:17 steer: pure royal-blue bright-phase cells with ice/cream lines, orange rim only; no blends.
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4u-tools/v4u-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','b5d7343:visual.v4t.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("float f = smoothstep(0.400, 0.600, fract(u));","float f = smoothstep(%.3f, %.3f, fract(u));"%(g('PT0'),g('PT1')))
rep("float ph = fract(tR*5. + 0.080);","float ph = fract(tR*5. + %.3f);"%g('PHA'))
rep("sdm = dmin/D*5.500; par = mod(cnt, 2.); }","sdm = dmin/D*5.500/clamp(r/D/%.3f, %.3f, 1.); par = mod(cnt, 2.); }   /* v4u: line width scales with the arc spacing near the centre -> fine mesh to the middle, no soft centre disc */"%(g('CR'),g('CRM')))
i=s.index("    float wb = smoothstep(.15, .65, dot(pal6(ph)"); j=s.index("\n", s.index("    gm *= mix(0.850, 0.880, wb);"))
blk_wb="""    vec3 pc = pal6(ph); float pl = dot(pc, vec3(.2126,.7152,.0722));
    float wb = step(%(WBT).3f, pl);   /* v4u: bright/dark is a hard per-frame switch (the old smoothstep blended the two looks) */
    float dr = 1. - smoothstep(.05, .20, distance(pc, vec3(.43,.0,.06)));   /* dark-red phase weight */
"""
s=s[:i]+(blk_wb%P)+s[i+len("    float wb = smoothstep(.15, .65, dot(pal6(ph), vec3(.2126,.7152,.0722)));   /* v4t: bright-phase weight */"):]
i=s.index("    vec3 cB = mix(pal6(ph + 0.167*par)"); j=s.index("\n", s.index("    gm *= mix(0.850, 0.880, wb);"))
s=s[:i]+("""    vec3 RBL = vec3(.075,.145,.584);   /* ref bright-phase cell royal blue (19,37,149) */
    vec3 cB = mix(RBL, vec3(.13,.15,.40), par*%(PB2).3f);   /* bright phases: FLAT royal-blue / navy cells, no gradient */
    vec3 lB = pl < .6 ? vec3(1., .96, .85) : pc;   /* bright-phase lines: cream (orange phase), white, ice */
    vec3 cS = mix(vec3(.90,.12,.04), vec3(.85,.36,.10), core); cS = mix(cS, vec3(1., .96, .85), %(HOT).3f*pow(core, 4.));
    cS = mix(vec3(.02,.016,.30), cS*(%(SP0).3f + %(SP1).3f*core), smoothstep(0., %(RMW).3f, cpro));   /* v4t dark-phase sphere shading */
    cS = mix(cS, mix(vec3(.43,.0,.06)*%(DR0).3f, vec3(.75,.30,.26)*%(DR1).3f, core), dr);   /* dark-red phase: dark red cells */
    vec3 cW = mix(mix(pc*%(DKB).3f, cS, %(SPA).3f), cS, max(par, dr));   /* dark phases: spheres fill the cells (SPA: share on the non-alternate cells) */   /* dark phases: spheres on alternate cells */
    vec3 lD = mix(vec3(.04,.10,.75), vec3(.30,.10,.10)*%(DRL).3f, dr);   /* dark-phase lattice: royal blue (black on the dark-red phase) */
    { float tb = clamp(1. - sdm/0.080, 0., 1.); lD *= 0.600 + 0.600*tb*tb; }   /* v4t tube shading, dark phases only */
    vec3 gc = wb > .5 ? cB : cW; vec3 gl = wb > .5 ? lB : lD;   /* half-cycle swap: dark cells + light lines <-> bright cells + dark lines */
    vec3 gm = mix(gl, gc, smoothstep(.02, wb > .5 ? (pl < .6 ? %(LWO).3f : %(LWB).3f) : %(LWE).3f, sdm));   /* bright phases: bolder light lattice */
    if (wb < .5) gm = mix(gm, vec3(1.), 0.300*exp(-pow(sdm/0.010, 2.)));   /* thin white arc cores on the dark phases only */
    if (wb > .5) gm = mix(gm, pc, step(%(RR).3f, r/D));   /* orange (frame-colour) rim only on the bright phases */
    gm *= wb > .5 ? 1. : %(ENL).3f;   /* v4t dark-phase envelope; bright phases unscaled (pure colours) */""")%P+s[j:]
#@@END@@
s=s.replace("v4t","v4u")
open(A+'visual.v4u.js','w').write(s); print('ok v4u')
