# v4z: built on the frozen v4y (5d4bfd7). Cell shading per X Scour's measured spec (supersedes the first directional-sphere try, kept in v4z-patch-dirsphere.py.bak):
#  lines at rot 0 in all phases, 9 deg dark offset on the fills only; bright = centred pale-cream core on a blue body;
#  dark = red-orange body, hot core offset to the inner end of each lens, small ice streak, near-black gaps; no rim hairline; disc size 7-10 s only.
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4z-tools/v4z-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','5d4bfd7:visual.v4y.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
V=lambda L:",".join("vec3(%.3f,%.3f,%.3f)"%tuple(x) for x in L)
rep("{ float aR = 0.520*D, dmin = 1e3, cnt = 0.;","float gdir = 0., sdF = 0., sdC = 0.; { float aR = %.3f*D, dmin = 1e3, cnt = 0., dP = 1e3, dM = 1e3, dF = 1e3, dC = 1e3; vec2 nR = normalize(uv + 1e-6), eR = nR*%.4f*D, cR = nR*%.4f*D;"%(g('AR'),g('EPS'),g('CSH')))
rep("float th = 0.000*tR + (1. - wb)*3.14159265/20. + 6.2831853*float(k)/20.;","float th = 6.2831853*float(k)/20., thF = th + (1. - wb)*3.14159265/20.; vec2 cF = aR*vec2(cos(thF), sin(thF));   /* v4z: lines at rot 0 in all phases; the 9 deg dark offset moves only the cell fills */")
rep("dmin = min(dmin, abs(dc - aR)); cnt += step(dc, aR);","dmin = min(dmin, abs(dc - aR)); cnt += step(dc, aR); dF = min(dF, abs(length(uv - cF) - aR)); dP = min(dP, abs(length(uv + eR - cF) - aR)); dM = min(dM, abs(length(uv - eR - cF) - aR)); dC = min(dC, abs(length(uv + cR - cF) - aR));")
rep("sdm = dmin/D*5.500*sc0;","sdm = dmin/D*5.500*sc0; gdir = clamp((dP - dM)/(2.*%.4f*D), -1., 1.); sdF = dF/D*5.500*sc0; sdC = dC/D*5.500*sc0;   /* v4z: fill fields: gdir +1 on the centre-facing side of a cell; sdC sampled outward so its core sits at the inner end of each lens */"%g('EPS'))
i=s.index("    if (wb > .5) { float c = clamp(core + SBO[min(pi6, 2)], 0., 1.);"); j=s.index("\n", s.index("    else { cell = mix(vec3(.30,.02,.03)", i))+1
blk='''    const vec3 BBD[6] = vec3[6](@BBD@); const vec3 DBD[6] = vec3[6](@DBD@);
    float coF = smoothstep(.02, 0.320, sdF), coC = smoothstep(.02, 0.320, sdC);
    float gap = smoothstep(.02, wb > .5 ? @GW@ : @GWD@, sdm);   /* v4z: near-black gaps on the rot-0 lines, not drawn outlines */
    float ice = smoothstep(.15, .9, gdir)*(1. - smoothstep(.10, .45, coF));   /* v4z: small ice streak on the centre-facing edge */
    if (wb > .5) {   /* v4z bright: centred core, no direction: thin orange edge -> blue body -> pale blue -> pale cream core */
      float c = clamp(coF + SBO[min(pi6, 2)], 0., 1.);
      cell = mix(vec3(.90,.28,.05), vec3(1.,.72,.18), smoothstep(0., .16, c)); cell = mix(cell, BBD[pi6], smoothstep(.22, .40, c)); cell = mix(cell, vec3(.40,.58,.86), smoothstep(.80, .90, c)); cell = mix(cell, vec3(.76,.80,.66), smoothstep(.90, 1., c)); }
    else {   /* v4z dark: red-orange body, hot core at the inner end of each lens, pale yellow tip; glow only there */
      float h = smoothstep(.20, .95, coC);
      cell = mix(vec3(.36,.06,.03), DBD[pi6], smoothstep(0., .30, coF)); cell = mix(cell, vec3(.96,.55,.18), smoothstep(.10, .55, h)); cell = mix(cell, vec3(1.,.76,.32), smoothstep(.55, 1., h));
      cell = mix(cell, vec3(.55,.75,1.), @ICE@*ice); }
    cell *= gap;
    { float ob = smoothstep(2.*@AR@ - .01, 2.*@AR@ + .025, r/D); cell = mix(cell, mix(vec3(.05,.02,.03), vec3(.80,.28,.06)*(.45 + .55*wb), exp(-pow((r/D - 2.*@AR@ - .012)/.018, 2.))), ob); }   /* v4z: outside the rosette: dark with a soft orange glow, no hairline */
'''
for k,v in [('@BBD@',V(g('BBD'))),('@DBD@',V(g('DBD'))),('@GW@','%.3f'%g('GW')),('@GWD@','%.3f'%g('GWD')),('@ICE@','%.3f'%g('ICE')),('@AR@','%.3f'%g('AR'))]: blk=blk.replace(k,v)
s=s[:i]+blk+s[j:]
rep("    if (wb < .5) cell *= mix(0.750, 1., hotc);","")
rep("vec3 gm = mix(SDL[pi6], cell, smoothstep(.02, SLW[pi6], sdm));","vec3 gm = mix(vec3(.02,.01,.02), cell, smoothstep(.0, wb > .5 ? %.3f : %.3f, sdm));   /* v4z: near-black thin gaps */"%(g('SLWB'),g('SLWD')))
rep("1.000*exp(-pow(sdr/SRW[pi6], 2.)));","(wb > .5 ? %.3f : %.3f)*exp(-pow(sdr/SRW[pi6], 2.)));   /* v4z: soft ridges */"%(g('RGAB'),g('RGAD')))
rep("0.700*smoothstep(0.880, .985, r/D));","%.3f*smoothstep(0.880, .985, r/D));\n    if (wb < .5) gm *= mix(1., %.3f, smoothstep(.65, .98, r/D));   /* v4z: dark phases darken toward the disc edge like the ref */"%(g('GLA'),g('EDK')))
rep("(1. - smoothstep(.985, .995, r/D))); }","(1. - smoothstep(.996, 1.004, r/D))); }")
rep("      float D = 0.2270*exp(0.285*tR);","      float D = 0.2270*exp(0.285*tR)*mix(1., %.3f, smoothstep(0., .3, tR));   /* v4z: disc size matched to the ref (7.2 s on only) */"%g('DSC'))
s=re.sub(r"const float SPG\[6\] = float\[6\]\([^)]*\);","const float SPG[6] = float[6](%s);"%F(g('SPG')),s,count=1)
rep("const float SBO[3] = float[3](0.000,0.120,0.250);","const float SBO[3] = float[3](%s);"%F(g('SBO')))
s=s.replace("v4y","v4z")
open(A+'visual.v4z.js','w').write(s); print('ok v4z')
