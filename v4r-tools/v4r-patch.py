# v4r: built on the frozen v4q (3a54c83).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4r-tools/v4r-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','3a54c83:visual.v4q.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("gITa = 0.; gWCa = 0.750; gLD = 0.;","gITa = 0.; gWCa = %.3f; gLD = 0.;"%g('WCE'))   # v4r: brighter white core on the early cyan outlines
rep("exp(-pow(sd/gSEW, 2.))*1.000);","exp(-pow(sd/(gSEW*%.3f), 2.))*1.000);   /* v4r: wider early cyan outline */"%g('SWE'))
rep("0.360*max(col.r - col.g - 0.100, 0.)","%.3f*max(col.r - col.g - 0.100, 0.)"%g('REDO'))   # v4r: more red -> orange/yellow early
rep("gEA*(1. - gLD)*0.350*smoothstep(.1, .5, col.r - col.b)","(%.3f*gEA + %.3f*(1. - gEA))*(1. - gLD)*smoothstep(.1, .5, col.r - col.b)"%(g('WC0'),g('WC1')))   # v4r: 1-2 s warm -> cyan-white (red ~25 -> ~19)
rep("col *= 1. - 0.080*(gEA > 0. ? pow(gEA, 0.450) : 0.)*(1. - gLD);","col *= 1. - 0.080*(gEA > 0. ? pow(gEA, 0.450) : 0.)*(1. - gLD);\n  col = pow(max(col, 0.), vec3(1. - %.3f*(1. - gLD)*smoothstep(0., .30, sSweep.y)*(1. - smoothstep(1.20, 2.00, sSweep.y))));   /* v4r: 2-3 s luma lift (63 -> ~73) */"%g('GAM'))
rep("1. - smoothstep(0., 0.600, sSweep.y)","1. - smoothstep(0., %.3f, sSweep.y)"%g('TLW2'))
i=s.index("    vec3 gl = cyc(0.860 - ph + 0.150*v);"); j=s.index("\n", s.index("    gm *= mix(0.330, 1.080, smoothstep(.15, .65, dot(cyc(0.860 - ph)")); W="vec3(.2126,.7152,.0722)"
s=s[:i]+("""    float wb = smoothstep(.15, .65, dot(cyc(%(P0).3f - ph), W));   /* v4r: bright-phase weight of the frame's palette step */
    float par = step(.5, gPRa/max(gSDn, 1.));
    { float aR = %(ARR).3f*D, dmin = 1e3, cnt = 0.; for (int k = 0; k < %(NA)d; k++) { float th = tR*%(ARS).3f + 6.2831853*float(k)/%(NA)d.; vec2 c = aR*vec2(cos(th), sin(th)); float dc = length(uv - c); dmin = min(dmin, abs(dc - aR)); cnt += step(dc, aR); }
      sdm = mix(sdm, dmin/D*%(AK).3f, %(AGM).3f); par = mix(par, mod(cnt, 2.), %(AGM).3f); }   /* v4r: crossing circular arcs (circles through the centre, slowly rotating) replace the petal lattice */
    vec3 gc = cyc(%(P0).3f - ph + %(NOF).3f*par + 0.040*v)*mix(%(CLO).3f, %(CHI).3f, wb);   /* v4r: ONE dominant palette colour per frame; alternate cells take the NEIGHBOURING palette step; dark phases stay deep red / navy (scaled, never greyed) */
    vec3 glB = cyc(%(P0).3f - ph + %(LOF).3f)*%(LDK).3f;   /* bright phases: deeper lines on bright cells */
    vec3 glD = mix(cyc(%(P0).3f - ph - %(LOF).3f), vec3(1., .95, .82), %(LWH).3f);   /* dark phases: bright lines on dark cells (the line/cell contrast flips every 3 frames like the ref) */
    vec3 gl = mix(glD, glB, wb);
    vec3 gm = mix(gl, gc, smoothstep(.02, .07, sdm));
    gm = mix(gm, vec3(1., .97, .90), %(WAR).3f*exp(-pow(sdm/%(WAW).3f, 2.)));   /* white crossing arcs */""".replace("ph), W)", "ph), "+W+")")%P)+s[j:]
#@@END@@
s=s.replace("v4q","v4r")
open(A+'visual.v4r.js','w').write(s); print('ok v4r')
