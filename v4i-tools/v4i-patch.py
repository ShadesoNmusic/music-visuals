# v4i: built on the frozen v4h (5859127), read from git. Unlocked: 0-2 s, 6.3-7.0 s, 7-10 s. 4.3-6.3 s and the build (f360-f430) are untouched.
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4h-tools/v4h-params.py').read(),P); exec(open(A+'v4i-tools/v4i-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','5859127:visual.v4h.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
# ---- step 1: 6.3-7.0 s small lattice disc growing continuously into the 7.2 s disc
a=s.index("        if (sStrobe.x > 0. && sStrobe.y > 2.700){"); b=s.index("1. - smoothstep(Dv*1.0, Dv*1.01, r)); } }",a)+len("1. - smoothstep(Dv*1.0, Dv*1.01, r)); } }")
new='''        if (sStrobe.x > 0.){ int ni = clamp(int(floor(sStrobe.y*30. + .25)), 0, 90);      /* v4i: strobe rebuilt frame-by-frame from ref n431-n521 */
          float Dv = SDD[ni];
          float tq = sStrobe.y - 2.9;
          float uu = clamp(sStrobe.y - %(OVT).3f, 0., 2.9 - %(OVT).3f);
          col = washT(r, ni >= 87 ? Dv*1.14 : Dv, ni);
          col *= mix(1., smoothstep(Dv*1.04, Dv*1.35, r), smoothstep(-%(DIMW).3f, 0., tq));
          vec3 mm = mix(vec3(.56,.51,.60), vec3(.40,.36,.46), smoothstep(0., Dv, r));   /* grey disc (ref n431-490: small grey disc growing slowly) */
          if (ni >= 60) mm = mix(mm, latDisc(uv, Dv, tq)*mix(%(HD).3f, 1., smoothstep(-.7, 0., tq)), smoothstep(%(GT0).3f, %(GT1).3f, uu));   /* grey -> lattice from 6.3 s */
          col = mix(col, mm, 1. - smoothstep(Dv*0.97, Dv*1.02, r)); } }'''%P
s=s[:a]+new+s[b:]
rep("float sc = 0.300/clamp(D, .1, 0.620);","float sc = 0.300/clamp(D, .05, 0.620);")
TBL=open(A+"v4i-tools/strobe-table.glsl").read()
rep("void main(){\n  vec2 uv = (gl_FragCoord.xy",TBL+"vec2 shw(vec2 uv, float sh){ float rr = length(uv); return uv*max(rr - sh, 0.)/max(rr, 1e-4); }   /* v4i: shift radial origin outwards */\nvoid main(){\n  vec2 uv = (gl_FragCoord.xy")
rep("vec3 bg = mix(stars(), halo(uv, .12, -ph, 1., core, tt, 0.), fieldW);","float Rb = D*1.12 + .15*smoothstep(0., .04, sDark.y); vec3 bg = mix(stars(), washT(r, D*1.14, clamp(87 + int(floor(sDark.y*30. + .25)), 87, 90)), fieldW*smoothstep(Rb, Rb + .04, r));")
rep("  for (int i=0;i<3;i++) c = mix(c, RC[i], exp(-pow((r-RR[i])/.0011,2.)));","  for (int i=0;i<3;i++) c = mix(c, RC[i], exp(-pow((r-RR[i])/.0011,2.))*(1. - %(HUBR).3f*gEA));   /* v4i: soft hub (ring contrast -70%% early) */"%P)
rep("  const float RB = 0.0020, RB2 = 0.0026;   /* v4h: 6-tap field soften (+~1.2px at 1080) */","  const float RB = 0.0020, RB2 = 0.0026; float RBe = 0.0020*(1. - %(SOFT).3f*gEA), RB2e = 0.0026*(1. - %(SOFT).3f*gEA);   /* v4i: crisper early seams (const path kept for the build: bit-identical) */"%P)
import re
a=s.index("vec3 petalsSN("); b=s.index("vec3 cc =",a)
seg=re.sub(r"uv \+ (RB2?)\*vec2\(([^)]*)\)", lambda m: "uv + (gEA > 0. ? %se*vec2(%s) : %s*vec2(%s))"%(m.group(1),m.group(2),m.group(1),m.group(2)), s[a:b])
s=s[:a]+seg+s[b:]
rep("  gCVa += clamp(cov,0.,1.);","  if (gEA > 0.) col.g = min(1., col.g + pow(gEA, %(EP).3f)*(1. - gLD)*%(RG).3f*max(col.r - col.g - .15, 0.)*(1. - col.b));   /* v4i: red cells -> orange (ref has more orange/yellow, less red) */\n  if (gEA > 0.) col = mix(col, vec3(dot(col, vec3(.2126,.7152,.0722)))*vec3(.82,1.,1.12), gEA*(1. - gLD)*%(WK).3f*smoothstep(.1, .5, col.r - col.b));   /* v4i: warm cells -> pale cyan-white (ref 0-2 s is cyan/blue/white) */\n  col *= 1. - %(LM).3f*pow(gEA, %(EP).3f)*(1. - gLD);   /* v4i: ref 0-1 s luma ~115 */\n  gCVa += clamp(cov,0.,1.);"%P)
rep("gFN = mix(1., 1.250, gEA);","{ float tq0 = sSweep.y + 1.9333; float fk[8] = float[8](%(FK)s); float ft[8] = float[8](0.,.3,.6,.9,1.2,1.5,1.8,1.9333); gFN = fk[7]; for (int i=0;i<7;i++) if (tq0 <= ft[i+1]) { gFN = mix(fk[i], fk[i+1], clamp((tq0 - ft[i])/(ft[i+1]-ft[i]), 0., 1.)); break; } }   /* v4i: fineness schedule fitted to the ref radial frequency */"%P)
rep("blue = mix(blue, clamp(blue*1.25 + vec3(.0,.03,.12), 0., 1.), gEA);","blue = mix(blue, clamp(blue*mix(%(EB1)s, 1.25, gLD) + mix(vec3(%(EB2)s), vec3(.0,.03,.12), gLD), 0., 1.), gEA);\n  blue = mix(blue, vec3(.16,.0,.03)*(.5 + h2v), pow(gEA, %(EP).3f)*(1. - gLD)*%(DKC).3f*smoothstep(%(DK0).3f, %(DK0).3f + .06, h1v));   /* v4i: a few black-red cells in the blue gaps */"%P)
rep("col = mix(col, col*col*(3. - 2.*col), gEA*1.000);","col = mix(col, col*col*(3. - 2.*col), gEA*mix(%(CTR).3f, 1.000, gLD));"%P)
rep("vec3 gSEC = vec3(.8,.97,1.); float gSEW = 0.085;","vec3 gSEC = vec3(%(SEC)s); float gSEW = %(SEW).3f;"%P)
rep("gEA*exp(-pow(sd/gSEW, 2.))*1.000)","gEA*exp(-pow(sd/gSEW, 2.))*%(SEA).3f)"%P)
rep("  col = mix(col, gSEC, gEA*exp(-pow(sd/gSEW, 2.))*%.3f);"%g('SEA'),"  col = mix(col, gSEC, gEA*exp(-pow(sd/gSEW, 2.))*%.3f);\n  col = mix(col, vec3(1.), gEA*exp(-pow(sd/(gSEW*%.3f), 2.))*gWCa);   /* v4i: white core on the cyan outline */"%(g('SEA'),g('WCW')))
s=s.replace("gEA*exp(-pow(sd/gSEW, 2.))","pow(gEA, %.3f)*exp(-pow(sd/gSEW, 2.))"%g("SEP")).replace("gEA*exp(-pow(sd/(gSEW*","pow(gEA, %.3f)*exp(-pow(sd/(gSEW*"%g("SEP"))
rep("        vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, NPO);","        float yz = sSweep.y < 0. ? sSweep.y*%(MS).3f : sSweep.y;   /* v4i: slower drift before 1.93 s (ref 0-2 s motion is gentler) */\n        vec3 m = petalsSN(uv, .92*yz + .4, .35*yz, NPO);"%P)
rep("vec3 gSEC = vec3(%s); float gSEW = %.3f;"%(g('SEC'),g('SEW')),"vec3 gSEC = vec3(%s); float gSEW = %.3f; vec3 gINT = vec3(0.); float gITa = 0., gWCa = %.3f, gLD = 0.;   /* v4i: interior tint / white-core amount */"%(g('SEC'),g('SEW'),g('WC')))
a="  col = mix(col, gSEC, pow(gEA, %.3f)*exp(-pow(sd/gSEW, 2.))*%.3f);"%(g('SEP'),g('SEA'))
rep(a,"  col = mix(col, gINT*(.30 + .95*dot(col, vec3(.2126,.7152,.0722))), gITa*gEA);   /* v4i: cell interiors take the complement of the seam colour */\n"+a)
rep("float sc = 0.300/clamp(D, .05, 0.620);","float sc = %(SCM).3f/clamp(D, .05, 0.620);"%P)
rep("  vec3 m = petalsSN(uv*sc, .92*zz + .4, .35*zz, NPO);","  gLD = 1.; gITa = %(IT).3f; gINT = mix(mix(cyc(0.560 - ph6s/6. + %(IPH).3f), vec3(.75,.08,.06), %(IMX).3f), vec3(.0,.62,.80), mix(%(ICY).3f, %(ICY2).3f, rw)*smoothstep(.45, .85, dot(gSEC, vec3(.2126,.7152,.0722))))*%(INB).3f; gWCa = %(LWC).3f;\n  vec3 m = petalsSN(uv*sc, .92*zz + .4, .35*zz, NPO);"%P)
rep("  gEA = 0.; gFN = 1.;\n  return m;","  gITa = 0.; gWCa = %(WC).3f; gLD = 0.;\n  m.g *= mix(1., %(GG).3f, smoothstep(.0, .35, m.r - m.b)); m *= %(LB).3f; m *= mix(%(PL0).3f, %(PL1).3f, clamp(dot(gSEC, vec3(.2126,.7152,.0722))*1.2, 0., 1.)); m = mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, %(SATB).3f);   /* v4i: warm cells -> deeper red, darker overall (ref 7-10 s) */\n  { float rm = smoothstep(D*%(RM0).3f, D*%(RM1).3f, r); m = mix(m, mix(vec3(%(RMN)s), gSEC, smoothstep(.02, .2, dot(gSEC, vec3(.2126,.7152,.0722))))*%(RMB).3f, rm*%(RMA).3f); }   /* v4i: coloured rim ring like the ref disc edge */\n  gEA = 0.; gFN = 1.;\n  return m;"%P)
rep("gSEW = mix(0.110, 0.110, p);","gSEW = mix(%(LSW).3f, %(LSW).3f, p);"%P)
rep("gSEC = max(cyc(0.560 - ph6s/6. + 0.000), vec3(.12,.12,.2));","float rw = smoothstep(%(RW0).3f, %(RW1).3f, tR); gSEC = max(cyc(%(PH0).3f - ph6s/6. - (ph6s < .5 ? %(PHS).3f*rw : 0.)), vec3(%(SMN)s)); gSEC *= 1. - %(BD).3f*smoothstep(.25, .70, gSEC.b - max(gSEC.r, gSEC.g));   /* v4i: blue phases -> dark lattice (blue stays on the rim) */"%P)
rep("m = mix(m, mix(vec3(%(RMN)s), gSEC, smoothstep(.02, .2, dot(gSEC, vec3(.2126,.7152,.0722))))*%(RMB).3f, rm*%(RMA).3f);"%P,"m = mix(m, mix(vec3(%(RMN)s), gSEC, smoothstep(.02, .2, dot(gSEC, vec3(.2126,.7152,.0722))))*%(RMB).3f, rm*%(RMA).3f);"%P) if False else None
rep("float zz = 1.000 + tR*0.600;","float zz = 1.000 + tR*%(ZZ).3f;"%P)
#@@STEP2@@
import re
s=re.sub(r"pow\(gEA, (0\.\d+)\)", lambda m:"(gEA > 0. ? pow(gEA, %s) : 0.)"%m.group(1), s)   # pow(0,y) is not exactly 0 on swiftshader: keep the build bit-identical
s=s.replace("v4h","v4i")
open(A+'visual.v4i.js','w').write(s); print('ok v4i')
