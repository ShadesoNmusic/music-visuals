p='app/visual.v2l.js'; s=open(p).read()
# ---- build petals L: soft rounded teardrop flames (point at centre), length ~1.5x width
i=s.index('/* in-shader smear: 3 taps')
j=s.index('vec3 petalsJ(')
pj=s[j:i]
pl=pj.replace('vec3 petalsJ(vec2 uv, float zoom, float rot, float NP, float mode){','vec3 petalsL(vec2 uv, float zoom, float rot, float NP, float mode){')
for a,b in [("float u = log(r)*1.92 - zoom;","float u = log(r)*2.55 - zoom;               /* shorter flames: length ~1.5x width */"),
 ("float sc = .80 + .38*h1v;","float sc = .66 + .62*h1v;                 /* irregular sizes -> irregular blue gaps */"),
 ("float x = x0 - float(dx) - (h2v-.5)*.16;","float x = x0 - float(dx) - (h2v-.5)*.22;"),
 ("float w = .86*sc*pow(yc,.80)*sqrt(max(1.-yc*yc,0.));","float w = .74*sc*pow(yc,.55)*sqrt(max(1.-yc*yc,0.));   /* rounded teardrop, blunter point */"),
 ("float c = smoothstep(-fwp*2., fwp*2.6, sd);","float c = smoothstep(-fwp*2.8, fwp*3.2, sd);       /* blurred edges */"),
 ("float dp = length(vec2(x*3.4/sc, (y-.05)*2.4));\n      glow += exp(-dp*dp*11.) * (.6 + .6*h3v);","float dp = length(vec2(x*2.4/sc, (y-.14)*1.9));\n      glow += exp(-dp*dp*7.) * (.6 + .5*h3v);"),
 ("    vec3 B[5] = vec3[5](vec3(.88,1.,1.), vec3(1.,.86,.18), vec3(1.,.42,.02), vec3(.82,.05,.02), vec3(.26,0.,.02));\n    float E[5] = float[5](0., .10, .22, .46, .76);",
  "    vec3 B[6] = vec3[6](vec3(.92,1.,1.), vec3(.70,.95,1.), vec3(1.,.90,.30), vec3(1.,.50,.04), vec3(.85,.12,.02), vec3(.35,0.,.02));\n    float E[6] = float[6](0., .17, .27, .36, .62, .80);"),
 ("    for (int i=1;i<5;i++) pc = mix(pc, B[i], smoothstep(E[i]-.07, E[i]+.07, q));\n    pc *= 1.25*bri;","    for (int i=1;i<6;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));\n    pc *= PCL*bri;"),
 ("    blue = mix(vec3(.01,.02,.22), vec3(.05,.17,.98), smoothstep(.06, .30, r));\n    blue *= .75 + .25*h21(floor(vec2(a*6., u*2.)));",
  "    blue = mix(vec3(.03,.07,.45), vec3(.04,.14,.85), smoothstep(.05, .14, r));"),
 ("blue *= 1. - .60*dk;","blue *= 1. - .45*dk;"),
 ("col += (mode < .5 ? vec3(.80,.95,1.) : vec3(.9,.9,1.)) * 1.25*min(glow,1.2);","col += vec3(.85,.97,1.) * GLL*min(glow,1.2)*(.3+.7*cov);")]:
  assert a in pl, a[:60]; pl=pl.replace(a,b)
SL='''vec3 petalsSL(vec2 uv, float zoom, float rot, float NP){
  vec3 c0 = petalsL(uv, zoom, rot, NP, 0.);
  vec3 c1 = petalsL(uv, zoom - .06, rot - .02, NP, 0.);
  vec3 c2 = petalsL(uv*.985, zoom, rot, NP, 0.);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
'''
s=s[:i]+"#define PCL 1.0\n#define GLL 1.0\n"+pl+SL+s[i:]
# ---- idle: curved arches, blur + chromatic everywhere, irregular centre edge, irregular dots
a=s[s.index('float idleStripe(vec2 q'):s.index('vec3 idleLattice(')]
s=s.replace(a,'''float idleStripe(vec2 q, float zoom, float rot){
  float r = length(q)+1e-5, a = atan(q.y,q.x);
  float u = log(r)*3.2 - zoom;
  float v = (a + rot)/TAU*20.;
  float ring = floor(u);
  float d = -1., st = 0.;
  for (int j=1; j>=0; j--){                       /* painter: outer ring's arches over the inner ring's */
    float ii = ring - float(j);
    float y = (u - ii)/1.45;
    float x0 = fract(v + .5*mod(ii,2.)) - .5;
    for (int dx=-1; dx<=1; dx++){
      float x = x0 - float(dx);
      float sa = length(vec2(x*1.30, y));          /* arch: nested arcs around the scale's base */
      float dd = (y>0.) ? 1. - sa : -1.;
      if (dd > d) { d = dd; st = sa; }
    }
  }
  float s = abs(fract(st*3.6) - .5)*2.;          /* ~7 curved nested stripes per arch */
  return smoothstep(.30, .70, s) * step(0., d);
}
''')
for a,b in [("float k = smoothstep(.20, .30, rr);              /* chromatic split only toward the rim */","float k = .35 + .65*smoothstep(.20, .30, rr);    /* chromatic split on all stripe edges, strongest at the rim */"),
 ("""    float ad = (fract(aq/TAU*18. + .25) - .5)*TAU/18.*rr;            /* 18 small black dots at r ~.090 */
    g = mix(g, vec3(.03,.0,.05), 1. - smoothstep(.0045, .0065, length(vec2(ad, rr-.090))*1.5));""",
  """    float di = floor(aq/TAU*18. + .25), dh = h21(vec2(di, 3.1)), dh2 = h21(vec2(di, 7.7));
    float ad = (fract(aq/TAU*18. + .25) - .5 - (dh2-.5)*.25)*TAU/18.*rr;   /* 18 dots, jittered size / position */
    float dsz = .0045*(.7 + .6*dh);
    g = mix(g, vec3(.03,.0,.05), 1. - smoothstep(dsz*.6, dsz*1.3, length(vec2(ad, rr-.090-(dh-.5)*.006))*1.5));"""),
 ("    c = mix(g, c, smoothstep(.100, .110, rr));","""    float tc = fract((aq + tt*.25)/TAU*20.) - .5, th = h21(vec2(floor((aq + tt*.25)/TAU*20.), 5.));
    float thr = .109 - .013*(1. - abs(tc)*2.)*(.4 + .6*th);           /* innermost arch tips bite into the centre */
    c = mix(g, c, smoothstep(thr - .004, thr + .004, rr));""")]:
  assert a in s, a[:60]; s=s.replace(a,b)
# ---- build: use L petals, soft dim-blue core zone with petal ghosts
for a,b in [("vec3 m = petalsSK(uv, .92*sSweep.y + .4, .35*sSweep.y, 28.);","vec3 m = petalsSL(uv, .92*sSweep.y + .4, .35*sSweep.y, 28.);"),
 ("float wEarly = smoothstep(.048 + .012*ringA, .055 + .012*ringA, r);","float wEarly = smoothstep(.038 + .012*ringA, .070 + .012*ringA, r);"),
 ("vec3 early = mix(vec3(.01,.02,.18), m, wEarly);","vec3 early = mix(vec3(.03,.07,.40) + .22*m, m, wEarly);   /* dim royal-blue zone, faint petal ghosts, soft edge */"),
 ("vec3 hl = halo(uv, R, -ph, 1.0, cB, tt, 0.) * gain;","vec3 hl = halo(uv, R, -ph, 1.0, cB, tt, 0.) * gain * (1. - HTR*exp(-pow((sSweep.y - 2.167)/.075, 2.)));   /* late-halo brightness trim around f425 */")]:
  assert a in s, a[:60]; s=s.replace(a,b)
s=s.replace("#define PCL 1.0","#define PCL 1.0\n#define HTR .38",1)
open(p,'w').write(s); print('ok')
