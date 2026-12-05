p='app/visual.v2n.js'; s=open(p).read()
i=s.index('vec3 petalsM('); j=s.index('vec3 petalsSM(')
pn=s[i:j].replace('vec3 petalsM(','vec3 petalsN(')
for a,b in [("float q = 9., cov = 0., glow = 0., fr = 0., dk = 0., bri = 1., stk = 0.;","float q = 9., cov = 0., glow = 0., fr = 0., frR = 0., dk = 0., bri = 1., stk = 0., sdB = -9., sdS = -9.;"),
 ("""      float w = KWM*sc*pow(yc,.80)*sqrt(max(1.-pow(yc,6.),0.));   /* arrowhead: point at centre, wide base, blunt back */
      float e = 1. - abs(x)/max(w,1e-3);
      float inside = (y>0. && y<1.) ? e : -1.;
      float sd = inside*w;
      float c = smoothstep(-fwp*2.8, fwp*3.2, sd);       /* blurred edges */
      if (c > cov*.5 && inside > -.6) { float qq = .85*yc + .55*(1.-clamp(e,0.,1.)); if (c >= cov) { q = qq; bri = .72 + .5*h3v; } cov = max(cov, c); }""",
  """      /* v2n SDF: notched chevron = teardrop d1 minus an offset teardrop d2 cut into its back: max(d1,-d2) */
      float w1 = KWN*sc*pow(yc,.80)*sqrt(max(1.-pow(yc,6.),0.));
      float sd1 = min(w1 - abs(x), min(y*.55, (1.-y)*.40));
      float y2 = (y - (1. - NDN))/NDN;                       /* notch apex at ~62% of the length */
      float w2 = KWN*sc*.92*pow(max(y2,0.), .85);
      float sd2 = min(w2 - abs(x), y2*.30);
      float sd = min(sd1, -sd2);                             /* = -max(d1,-d2) in outside-positive terms */
      float e = clamp(sd/max(w1*.6, 1e-3), 0., 1.);
      float c = smoothstep(-fwp*4.2, fwp*4.8, sd);           /* edges ~1.5x softer */
      if (sd > sdB) { sdS = sdB; sdB = sd; } else if (sd > sdS) sdS = sd;
      if (c > cov*.5 && sd > -.3) { float qq = .85*yc + .55*(1.-e); if (c >= cov) { q = qq; bri = .72 + .5*h3v; } cov = max(cov, c); }"""),
 ("""      if (y>0. && y<1.) { fr += step(0., x) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.5));""",
  """      if (y>0. && y<1.) { fr += step(0., x) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.8)); frR += step(x, 0.) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.8));"""),
 ("  col += vec3(.20,.70,1.) * .30*min(fr,1.);","  col += vec3(.20,.70,1.) * .32*min(fr,1.) + vec3(1.,.15,.05)*.22*min(frR,1.);   /* light chromatic smear: cyan one side, red the other */\n  float sep = exp(-pow((sdB - sdS)/(fwp*1.4), 2.)) * smoothstep(-fwp*2., fwp, sdS);   /* thin dark streak where neighbours overlap */\n  col = mix(col, vec3(.02,.03,.16), .70*sep);")]:
  assert a in pn, a[:70]; pn=pn.replace(a,b)
SN='''vec3 petalsSN(vec2 uv, float zoom, float rot, float NP){
  vec3 c0 = petalsN(uv, zoom, rot, NP, 0.);
  vec3 c1 = petalsN(uv, zoom - .06, rot - .02, NP, 0.);
  vec3 c2 = petalsN(uv*.985, zoom, rot, NP, 0.);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
'''
s=s[:j]+"#define KWN .70\n#define NDN .38\n"+pn+SN+s[j:]
a=s[s.index('vec4 buildRing(float r){'):]; a=a[:a.index('\n}\n')+3]
s=s.replace(a,'''vec4 buildRing(float r){                 /* v2n: wider soft glow (~v2l radius), blurred bands, no crisp outer line */
  float d = r - .034;
  vec3 c = mix(vec3(.05,.80,1.), vec3(.85,1.,1.), smoothstep(-.0005, .0030, d));
  c = mix(c, vec3(1.,.70,.18), smoothstep(.0055, .0105, d));
  c = mix(c, vec3(.95,.30,.03), smoothstep(.0100, .0170, d));
  c = mix(c, vec3(.45,.04,.03), smoothstep(.0170, .0280, d));
  float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(.012, .032, d));
  return vec4(c, a);
}
''')
for a,b in [("vec3 m = petalsSM(uv, .92*sSweep.y + .4, .35*sSweep.y, 28.);","vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, 28.);"),
 ("float wEarly = smoothstep(.038 + .016*ringA, .070 + .010*ringA, r);","float wEarly = smoothstep(.040 + .020*ringA, .072 + .016*ringA, r);"),
 ("gBK = 1. - .36*dkr; gIK = .20*dkr;","gBK = 1. - .26*dkr; gIK = .20*dkr;   /* v2n: lifted navy floor */"),
 ("col = mix(early, late, tw);","col = mix(early, late, tw);\n        col *= 1. + DIPB*exp(-pow((sSweep.y - 1.97)/.075, 2.));   /* v2n: shallower f417-f421 dip */")]:
  assert a in s, a[:60]; s=s.replace(a,b)
i=s.index('vec3 petalsN('); j=s.index('vec3 petalsSN(')
b=s[i:j]; x="blue *= (.72 + .56*vn) * gBK;"; assert x in b; b=b.replace(x,"blue *= (.64 + .74*vn) * gBK;"); s=s[:i]+b+s[j:]
s=s.replace("#define IDS 4.6","#define IDS 5.5\n#define DIPB .16",1)
# idle: more overlap, irregular finer stripes, dark arch centres
for a,b in [("    float y = (u - ii)/1.45;\n","    float y = (u - ii)/1.70;                      /* v2n: more overlap -> crossing scale lattice */\n"),
 ("if (dd > d) { d = dd; st = mix(1.25*y + 1.1*abs(x), sa, .5); }","if (dd > d) { d = dd; st = mix(1.25*y + 1.1*abs(x), sa, .5) + .035*sin(sa*23. + h21(vec2(floor(v)-float(dx), ii))*6.28); ca = sa; }"),
 ("  float s = abs(fract(st*IDS) - .5)*2.;","  float s = abs(fract(st*IDS) - .5)*2.;\n  s *= smoothstep(.06, .14, ca);                 /* dark arch centres (no cyan specks) */")]:
  assert a in s, a[:60]; s=s.replace(a,b)
s=s.replace("  float d = -1., st = 0.;\n  for (int j=1; j>=0; j--){                       /* painter: outer ring's arches","  float d = -1., st = 0., ca = 1.;\n  for (int j=1; j>=0; j--){                       /* painter: outer ring's arches",1)
assert "ca = 1." in s
open(p,'w').write(s); print('ok')
