# v4s: built on the frozen v4r (bd57c22).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4s-tools/v4s-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','bd57c22:visual.v4r.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("exp(-pow(sd/(gSEW*1.250), 2.))*1.000);","exp(-pow(sd/(gSEW*%.3f), 2.))*1.000);"%g('SWE'))
rep("{ float aR = 0.500*D, dmin = 1e3, cnt = 0.; for (int k = 0; k < 24; k++) { float th = tR*0.400 + 6.2831853*float(k)/24.;","{ float aR = 0.500*D*(1. + %.3f*sin(tR*%.3f)), dmin = 1e3, cnt = 0.; for (int k = 0; k < 24; k++) { float th = tR*%.3f*(1. + %.3f*(mod(float(k), 2.) - .5)) + %.3f*sin(tR*%.3f + float(k)) + 6.2831853*float(k)/24.;"%(g('ABR'),g('ABF'),g('ARS'),g('ACM'),g('APD'),g('APF')))
rep("dmin/D*6.000","dmin/D*%.3f"%g('AK'))
rep("    vec3 gc = cyc(0.860 - ph + 0.200*par + 0.040*v)*mix(0.300, 1.050, wb);","    vec3 gc = cyc(0.860 - ph + %.3f*par + 0.040*v)*mix(0.300, 1.050, wb);\n    { float mx = max(gc.r, max(gc.g, gc.b)), sa = 1. - min(gc.r, min(gc.g, gc.b))/max(mx, 1e-3); gc = mix(gc, vec3(.03,.05,.40)*(.6 + .8*mx), (1. - wb)*(1. - smoothstep(.25, .65, sa))*%.3f); }   /* v4s: grey cells in the dark/mid phases -> deep navy */\n    gc = mix(gc, vec3(1., .97, .90)*(.85 + .15*par), %.3f*wb*wb);   /* v4s: bright phases -> white/pale cells */\n    gc *= mix(1., mix(1. + %.3f, 1. - %.3f, wb), par);   /* v4s: alternate cells: darker on bright phases, brighter on dark phases (the checker inverts every 3 frames like the ref) */"%(g('NOF'),g('NVY'),g('PW'),g('FKU'),g('FKD')))
rep("    vec3 glB = cyc(0.860 - ph + 0.100)*0.300;","    vec3 glB = cyc(0.860 - ph + %.3f)*%.3f;"%(g('LOF'),g('LDK')))
rep("    vec3 gm = mix(gl, gc, smoothstep(.02, .07, sdm));\n    gm = mix(gm, vec3(1., .97, .90), 0.450*exp(-pow(sdm/0.012, 2.)));","    { float tb = clamp(1. - sdm/.07, 0., 1.); gl *= %.3f + %.3f*sqrt(tb); }   /* v4s: tube shading across the arc */\n    vec3 gm = mix(gl, gc, smoothstep(.02, .07, sdm));\n    gm = mix(gm, vec3(1., .97, .90), %.3f*(1. - %.3f*wb)*exp(-pow(sdm/%.3f, 2.)));   /* glossy bright arc core (mostly on the dark phases so the line/cell contrast still flips) */"%(g('TB0'),g('TB1'),g('WAR'),g('WBC'),g('WAW')))
# v4s (BossKin re-prioritised): ref six-colour palette, phase advance, finer arcs, sphere-shaded cells
rep("vec3 latDisc(vec2 uv, float D, float tR){","""vec3 pal6(float x){ // v4s: the ref's 7-10 s palette only, in its time order (one unit = one 6-frame cycle)
  const vec3 P[6] = vec3[6](vec3(1.,.50,.06), vec3(1.,.98,.95), vec3(.55,.80,1.), vec3(.03,.06,.42), vec3(.42,.02,.04), vec3(.95,.12,.05));
  float u = fract(x)*6.; int i = int(floor(u)); float f = smoothstep(0., 1., fract(u)); return mix(P[i], P[(i + 1)%6], f); }
vec3 latDisc(vec2 uv, float D, float tR){""")
rep("float ph = fract(tR*5.);","float ph = fract(tR*5. + %.3f);   /* v4s: phase advanced ~0.4 cycle onto the ref */"%g('PHA'))
i=s.index("    float wb = smoothstep(.15, .65, dot(cyc(0.860 - ph)"); j=s.index("\n", s.index("/* glossy bright arc core"))
W="vec3(.2126,.7152,.0722)"
s=s[:i]+("""    float wb = smoothstep(.15, .65, dot(pal6(ph), W));   /* v4s: bright-phase weight */
    float par = 0.; float cpro = 0.;
    { float aR = 0.500*D, dmin = 1e3, cnt = 0.; for (int k = 0; k < %(NA)d; k++) { float th = tR*%(ARS).3f + 6.2831853*float(k)/%(NA)d.; vec2 c = aR*vec2(cos(th), sin(th)); float dc = length(uv - c); dmin = min(dmin, abs(dc - aR)); cnt += step(dc, aR); }
      sdm = dmin/D*%(AK).3f; par = mod(cnt, 2.); }   /* v4s: finer crossing circular arcs (more circles through the centre) */
    cpro = smoothstep(.02, %(SPW).3f, sdm);   /* cell profile: 0 at the arc -> 1 inside */
    vec3 gc = pal6(ph + %(NOF).3f*par)*mix(%(CLO).3f, %(CHI).3f, wb);   /* ref palette only; alternate cells take the neighbouring ref colour */
    gc = mix(gc, vec3(1., .98, .95), %(PW).3f*wb*wb*(1. - par));
    gc *= mix(1., mix(1. - %(FKD).3f, 1. + %(FKU).3f, 1. - wb), par);   /* alternate cells darker on bright phases, brighter on dark ones */
    gc *= %(SP0).3f + %(SP1).3f*sqrt(cpro);   /* sphere-like shading inside each cell */
    vec3 glB = pal6(ph + %(LOF).3f)*%(LDK).3f;
    vec3 glD = mix(pal6(ph - %(LOF).3f), vec3(1., .98, .95), %(LWH).3f);
    vec3 gl = mix(glD, glB, wb);
    { float tb = clamp(1. - sdm/.07, 0., 1.); gl *= %(TB0).3f + %(TB1).3f*sqrt(tb); }   /* tube shading across the arc */
    vec3 gm = mix(gl, gc, smoothstep(.02, .07, sdm));
    gm = mix(gm, vec3(1., .98, .95), %(WAR).3f*(1. - %(WBC).3f*wb)*exp(-pow(sdm/%(WAW).3f, 2.)));   /* thin white arc cores */""".replace("W)", W+")", 1)%P)+s[j:]
s=s.replace("gm *= mix(0.330, 1.080, smoothstep(.15, .65, dot(cyc(0.860 - ph), vec3(.2126,.7152,.0722))));","gm *= mix(%.3f, %.3f, wb);"%(g('ENL'),g('ENH')))
rep("    m = mix(m, gm, 0.850*gLate*(1. - smoothstep(.88, .93, r/D))); }","    gm *= mix(%.3f, %.3f, wb);   /* v4s: per-phase luma envelope */\n    m = mix(m, gm, 0.850*gLate*(1. - smoothstep(.88, .93, r/D))); }"%(g('ENL'),g('ENH')))
#@@END@@
s=s.replace("v4r","v4s")
open(A+'visual.v4s.js','w').write(s); print('ok v4s')
