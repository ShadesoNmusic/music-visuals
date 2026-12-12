# v4t: built on the frozen v4s (7958e2c).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4t-tools/v4t-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','7958e2c:visual.v4s.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("exp(-pow(sd/(gSEW*1.000), 2.))*1.000);","exp(-pow(sd/(gSEW*mix(%.3f, 1.000, smoothstep(%.3f, %.3f, gEA))), 2.))*1.000);   /* v4t: v4p outline width in 0-1 s, v4r's wider one in 1-2 s */"%(g('SW2'),g('SWA'),g('SWB')))
rep("dmin/D*6.000","dmin/D*%.3f"%g('AK'))
rep("k < 40","k < %d"%g('NA')); rep("float(k)/40.","float(k)/%d."%g('NA'))
rep("gm *= mix(0.780, 1.050, wb);","gm *= mix(%.3f, %.3f, wb);"%(g('ENL'),g('ENH')))
i=s.index("    vec3 gc = pal6(ph + 0.250*par)"); j=s.index("\n", s.index("thin white arc cores"))
s=s[:i]+("""    float core = pow(cpro, %(CPW).3f);   /* v4t: radial profile toward each cell centre */
    vec3 cB = mix(pal6(ph + %(NOF).3f*par)*mix(.80, 1., core), mix(vec3(.03,.06,.42), vec3(.25,.45,.95), core*.7), %(CBN).3f);   /* bright phases: deep-blue cells inside a bright lattice (the ref inverts lattice/cells every 3 frames) */
    vec3 cW = mix(vec3(.90,.12,.04), vec3(.85,.36,.10), core)*mix(%(WLO).3f, %(WHI).3f, smoothstep(.0, .6, dot(pal6(ph), vec3(.2126,.7152,.0722))*1.6 + .3*par));   /* dark phases: glowing orange/red spheres */
    vec3 gc = mix(cW, cB, wb);
    gc = mix(gc, vec3(1., .96, .85), %(HOT).3f*pow(core, 4.));   /* bright sphere centres */
    gc *= mix(1., mix(1. - %(FKD).3f, 1. + %(FKU).3f, 1. - wb), par);   /* alternate cells flip light/dark with the phase */
    gc *= %(SP0).3f + %(SP1).3f*sqrt(cpro);   /* sphere edge shading */
    vec3 glB = pal6(ph + %(LOF).3f)*%(LDK).3f;   /* bright phases: bright lattice in the frame's ref colour */
    vec3 glD = vec3(.04,.10,.75);   /* dark phases: deep-blue lattice */
    vec3 gl = mix(glD, glB, wb);
    { float tb = clamp(1. - sdm/%(TBW).3f, 0., 1.); gl *= %(TB0).3f + %(TB1).3f*tb*tb; gl = mix(gl, vec3(.75,.88,1.), %(GLS).3f*pow(tb, 6.)); }   /* glossy tube across the arc */
    vec3 gm = mix(gl, gc, smoothstep(.02, mix(%(LW).3f, %(LWB).3f, wb), sdm));   /* lattice thicker on the bright phases */""")%P+s[j:]
rep("float th = tR*0.250 + ","float th = tR*%.3f + %.3f*6.2831853/%d.*(tR*5. + 0.070) + "%(g('ARS'),g('PLR'),g('NA')))   # v4t: lattice advances one circle spacing per 6-frame cycle (half a spacing per 3 frames -> arcs land where cells were: the ref's lag-3 inversion)
rep("float ph = fract(tR*5. + 0.070);","float ph = fract(tR*5. + %.3f);"%g('PHA'))   # v4t: phase re-trimmed for the new luma balance
rep("const vec3 P[6] = vec3[6](vec3(1.,.50,.06), vec3(1.,.98,.95), vec3(.55,.80,1.), vec3(.03,.06,.42), vec3(.42,.02,.04), vec3(.95,.12,.05));","const vec3 P[6] = vec3[6](vec3(.80,.33,.12), vec3(1.,1.,1.), vec3(.67,.88,1.), vec3(.02,.016,.63), vec3(.43,.0,.06), vec3(.90,.12,.04));   /* v4t: the ref's measured colours (orange 204,85,31; royal blue 5,4,161) */")
rep("float f = smoothstep(0., 1., fract(u));","float f = smoothstep(%.3f, %.3f, fract(u));   /* v4t: short transitions, pure palette colours most of the time */"%(g('PT0'),g('PT1')))
rep("    gc *= %.3f + %.3f*sqrt(cpro);   /* sphere edge shading */"%(g('SP0'),g('SP1')),"    gc = mix(vec3(.02,.016,.30)*%.3f, gc*(%.3f + %.3f*core), smoothstep(0., %.3f, cpro));   /* v4t: dark navy rim -> bright core (doubled in-cell gradient) */"%(g('RIM'),g('SP0'),g('SP1'),g('RMW')))
rep("    vec3 gm = mix(gl, gc, smoothstep(.02, mix(%.3f, %.3f, wb), sdm));   /* lattice thicker on the bright phases */"%(g('LW'),g('LWB')),"    vec3 gm = mix(gl, gc, smoothstep(.02, mix(%.3f, %.3f, wb), sdm));   /* lattice thicker on the bright phases */\n    gm = mix(gm, vec3(1.), %.3f*exp(-pow(sdm/%.3f, 2.)));   /* v4t: thin white arc cores */"%(g('LW'),g('LWB'),g('WAR'),g('WAW')))
rep("0.850*gLate*(1. - smoothstep(.88, .93, r/D))","%.3f*gLate*(1. - smoothstep(.88, .93, r/D))"%g('MIXL'))   # v4t: no residual of the old grade under the lattice (purer colours)
#@@END@@
s=s.replace("v4s","v4t")
open(A+'visual.v4t.js','w').write(s); print('ok v4t')
