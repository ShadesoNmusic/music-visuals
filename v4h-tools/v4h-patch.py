# v4h: built on the frozen v4f (1ca084d). 0-2 s -> lattice, 7-10 s -> lattice discs. f360-f540 build/strobe untouched.
import sys
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4h-tools/v4h-params.py').read(),P); g=lambda k:P[k]
s=open(A+'visual.v4f.js').read()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
# ---- driver: lattice from t=0 (build path with negative sweep time), no flat flash
rep("  if (tl<1.0) S.idle=[1,tl];\n  else if (tl<TB) S.mid=[1,tl-1.0];\n  else if (tl<TK){",
    "  if (tl<TB){ S.sweep=[1, tl-TB]; }                                 // v4h: 0-1.93 s is the same crossing lattice as the build, just earlier\n  else if (tl<TK){")
rep("  if (tl>=FL && tl<FL+3/60) S.flash=[1,tl-FL];","  /* v4h: no flat flash (ref has none) */")
# ---- 7-10 s: lattice disc replaces the daisy disc
a=s.index("    if (sDark.x > 0. || sRestart.x > 0.){"); b=s.index("    } else {\n      bool isBuild")
new='''    if (sDark.x > 0. || sRestart.x > 0.){                        // v4h DARK / RESTART: warm lattice disc on stars (ref 7.2-10 s), grows to fill the frame
      float tR = sDark.y + sRestart.y;                            // 0 at 7.2 s
      float D = %(D0).4f*exp(%(DK).3f*tR);
      D = mix(D, 1.6, smoothstep(%(DF0).3f, %(DF1).3f, tR));
      vec3 m = latDisc(uv, D, tR);
      float fieldW = sRestart.x > 0. ? 0. : 1. - smoothstep(.05, .2, sDark.y);
      vec3 bg = mix(stars(), halo(uv, .12, -ph, 1., core, tt, 0.), fieldW);
      bg *= smoothstep(D*1.04, D*1.12, r);
      col = mix(bg, m, 1. - smoothstep(D*1.0, D*1.01, r));
'''%P
s=s[:a]+new+s[b:]
# ---- grade function inserted before main()
grade='''vec3 latDisc(vec2 uv, float D, float tR){      // v4h: warm lattice disc (ref 7-10 s): fine crossing lattice, warm seams -> pale, thick warm rim, grey core
  float r = length(uv);
  gBK = 1.; gIK = 0.; gCVa = 0.; gEA = %(EAR).3f; gFN = %(FR).3f;
  float p = clamp((tR - %(P0).3f)/%(P1).3f, 0., 1.);
  float bw = 1. - smoothstep(%(BW0).3f, %(BW1).3f, tR);   /* ref 7.3-7.5: cool blue ring and dark cells first */
  float ph6s = mod(floor(tR*30. + .5), 6.);
  gSEC = max(cyc(%(PH0).3f - ph6s/6. + %(SPH).3f), vec3(%(SMIN)s)); gSEW = mix(%(SEWR).3f, %(SEWR2).3f, p);
  float sc = %(DS).3f/clamp(D, .1, %(DC).3f);
  float zz = %(ZB).3f + tR*%(ZS).3f;
  vec3 m = petalsSN(uv*sc, .92*zz + .4, .35*zz, NPO);
  { float v = clamp(dot(m, vec3(.2126,.7152,.0722))*%(VK).3f + %(VB).3f, 0., 1.);     /* ref 7.3-10 s: the lattice is a gradient map of one fire/ice palette stepping a full cycle every 6 frames (5/s) */
    float ph6 = mod(floor(tR*30. + .5), 6.);
    float wh = smoothstep(%(WH0).3f, %(WH1).3f, min(m.r, min(m.g, m.b)));
    vec3 gm = cyc(%(PH0).3f - ph6/6. + %(SPAN).3f*v); gm *= %(CB).3f + %(CV).3f*v; gm = mix(gm, vec3(1.), wh*%(WHA).3f); m = mix(m, gm, %(GMA).3f); }
  { vec4 bc = buildCore(r); m = mix(m, bc.rgb, bc.a); }
  m *= mix(1., %(DM).3f, bw);
  m = mix(m, mix(mix(vec3(%(RO)s), vec3(%(RY)s), p), vec3(%(RB)s), bw), smoothstep(%(RE0).3f, %(RE1).3f, r/D)*%(RA).3f);
  gEA = 0.; gFN = 1.;
  return m;
}
'''%P
rep("float h1(float n){ return fract(sin(n*91.7+3.1)*43758.5453); }","float h1(float n){ return fract(sin(n*91.7+3.1)*43758.5453); }\n"+grade.replace("%","%%") if False else "float h1(float n){ return fract(sin(n*91.7+3.1)*43758.5453); }\n"+grade)


rep("      if (!isBuild) col = halo(uv, R, -ph, 1.0, core, tt, 0.) * gain;   /* strobe/other: unchanged v2h path */",
"""      if (!isBuild){ col = halo(uv, R, -ph, 1.0, core, tt, 0.) * gain;   /* strobe/other: unchanged v2h path */
        if (sStrobe.x > 0. && sStrobe.y > %(OV0).3f){                 /* v4h: ref already shows the small lattice disc over the last strobe frames */
          float tq = sStrobe.y - 2.9;
          float Dv = mix(%(DV0).3f, %(D0).3f, smoothstep(%(OV0).3f - 2.9, 0., tq));
          col *= mix(1., smoothstep(Dv*1.04, Dv*1.35, r), smoothstep(-.12, 0., tq));
          col = mix(col, latDisc(uv, Dv, tq), 1. - smoothstep(Dv*1.0, Dv*1.01, r)); } }"""%P)
# ---- early-lattice look (fine cells, white/cyan seams, brighter field); inert (gEA=0, gFN=1) from f360 on
rep("float gBK = 1., gIK = 0.;","float gFN = 1., gEA = 0.;   /* v4h: lattice fineness / early-look amount */\nvec3 gSEC = vec3(%s); float gSEW = %.3f;\nfloat gBK = 1., gIK = 0.;"%(g('SEC'),g('SEW')))
def repR(a,b):
    global s
    i=s.index("vec3 petalsN("); j=s.index("vec3 petalsSN("); k=s.index(a,i); assert k<j, a[:60]; assert s.count(a,i,j)==1, a[:60]
    s=s[:k]+b+s[k+len(a):]
repR("*(1. - 0.090*gIK/.05) - zoom;","*(1. - 0.090*gIK/.05)*gFN - zoom;")
repR("float vA = (a + rot)/TAU*26.00;","float vA = (a + rot)/TAU*26.00*gFN;")
repR("  vec3 col = mix(blue, pc, clamp(cov,0.,1.));","  blue = mix(blue, clamp(blue*%s + vec3(%s), 0., 1.), gEA);   /* v4h: lighter blue field early */\n  vec3 col = mix(blue, pc, clamp(cov,0.,1.));"%(g('EB1'),g('EB2')))
repR("  gCVa += clamp(cov,0.,1.);","  col = mix(col, gSEC, gEA*exp(-pow(sd/gSEW, 2.))*%.3f);   /* v4h: white/cyan seams along the crossing bands */\n  col = mix(col, col*%.3f + vec3(%s), gEA*(1. - smoothstep(.03, .22, r))*%.3f);   /* v4h: pale lilac wash round the core */\n  col = mix(col, vec3(%s)*(.45 + .9*dot(col, vec3(.2126,.7152,.0722))), gEA*gEA*smoothstep(.28, .56, r)*%.3f);   /* v4h: warm corner plateau at t=0 */\n  col = mix(col, col*col*(3. - 2.*col), gEA*%.3f);   /* v4h: contrast */\n  gCVa += clamp(cov,0.,1.);"%(g('SEA'),g('PAK'),g('PAL'),g('PAA'),g('CWC'),g('CW'),g('CTR')))
rep("        vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, NPO);","        gEA = clamp(-sSweep.y/%.3f, 0., 1.); gEA = gEA*gEA*(3. - 2.*gEA); gFN = mix(1., %.3f, gEA);   /* v4h: 0-1.93 s */\n        vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, NPO);"%(g('EAT'),g('F0')))
s=s.replace("v4f","v4h")
open(A+'visual.v4h.js','w').write(s); print('ok v4h')
