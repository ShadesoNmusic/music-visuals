p='app/visual.v2m.js'; s=open(p).read()
s=s.replace("float gPal = 0.; float gDiscSat = 0.;","float gBK = 1., gIK = 0.;   /* v2m: build blue brightness, inner-flame dimming */\nfloat gPal = 0.; float gDiscSat = 0.;",1)
i=s.index('vec3 petalsL('); j=s.index('vec3 petalsSL(')
pm=s[i:j].replace('vec3 petalsL(','vec3 petalsM(')
for a,b in [("float u = log(r)*2.55 - zoom;               /* shorter flames: length ~1.5x width */","float u = log(r)*KSM - zoom;               /* v2m: shorter, wider arrowheads */"),
 ("float sh = mod(ii,2.) < 1. ? .32 : -.32;","float sh = mod(ii,2.) < 1. ? .14 : -.14;"),
 ("    float y = (u - ii - .08)/.92;\n    float yc = clamp(y,0.,1.);\n",""),
 ("* step(.55, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31))) * smoothstep(.0,.35,y)*(1.-smoothstep(.55,1.,y));",
  "* step(.50, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31))) * smoothstep(.0,.35,u-ii)*(1.-smoothstep(.55,1.,u-ii));"),
 ("float sc = .66 + .62*h1v;                 /* irregular sizes -> irregular blue gaps */\n      float x = x0 - float(dx) - (h2v-.5)*.22;\n      float w = .64*sc*pow(yc,.55)*sqrt(max(1.-yc*yc,0.));   /* rounded teardrop, blunter point */",
  "float sc = .80 + .40*h1v;\n      float x = x0 - float(dx) - (h2v-.5)*.30;\n      float y = (u - ii - .04 - (h21(id+63.1)-.5)*.16)/.96;   /* radial jitter breaks tidy spirals */\n      float yc = clamp(y,0.,1.);\n      float w = KWM*sc*pow(yc,.45)*sqrt(max(1.-pow(yc,6.),0.));   /* arrowhead: point at centre, wide base, blunt back */"),
 ("float dp = length(vec2(x*2.4/sc, (y-.14)*1.9));","float dp = length(vec2(x*2.0/sc, (y-.15)*1.9));"),
 ("    blue = mix(vec3(.03,.07,.42), vec3(.03,.11,.74), smoothstep(.05, .14, r));",
  "    blue = mix(vec3(.03,.06,.36), vec3(.03,.09,.63), smoothstep(.05, .14, r));   /* ~15% darker */\n    vec2 nq = vec2(a*3.2, u*1.3); vec2 ni = floor(nq), nf = fract(nq); nf = nf*nf*(3.-2.*nf);\n    float vn = mix(mix(h21(ni), h21(ni+vec2(1,0)), nf.x), mix(h21(ni+vec2(0,1)), h21(ni+vec2(1,1)), nf.x), nf.y);\n    blue *= (.72 + .56*vn) * gBK;                              /* mottling + f380-395 darkening */\n    pc *= mix(1., .20 + .80*smoothstep(.10, .34, r), gIK);     /* only outer flames stay bright when dark */"),
 ("col += vec3(.85,.97,1.) * GLL*min(glow,1.2)*(.3+.7*cov);","col += vec3(.85,.97,1.) * GLL*min(glow,1.2)*(.3+.7*cov) * mix(1., .25 + .75*smoothstep(.10, .34, r), gIK);"),
 ("col += vec3(.45,.85,1.) * .40*stk*(1.-cov);","col += vec3(.45,.85,1.) * .40*stk*(1.-cov) * (.4 + .6*gBK);")]:
  assert a in pm, a[:60]; pm=pm.replace(a,b)
SM='''vec3 petalsSM(vec2 uv, float zoom, float rot, float NP){
  vec3 c0 = petalsM(uv, zoom, rot, NP, 0.);
  vec3 c1 = petalsM(uv, zoom - .06, rot - .02, NP, 0.);
  vec3 c2 = petalsM(uv*.985, zoom, rot, NP, 0.);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
'''
s=s[:j]+"#define KSM 3.0\n#define KWM .52\n"+pm+SM+s[j:]
# halo ring: ~35% thinner, distinct white/cyan inner band, dark gap, softer falloff
a=s[s.index('vec4 buildRing(float r){'):]; a=a[:a.index('\n}\n')+3]
s=s.replace(a,'''vec4 buildRing(float r){
  float d = r - .034;
  vec3 c = d < .0020 ? mix(vec3(.05,.80,1.), vec3(.7,1.,1.), d/.002)
         : d < .0042 ? vec3(1.)
         : d < .0082 ? mix(vec3(1.,.62,.10), vec3(.95,.25,.02), (d-.0042)/.004)
         : mix(vec3(.95,.25,.02), vec3(.20,.02,.04), clamp((d-.0082)/.007,0.,1.));
  float a = smoothstep(-.001, .001, d) * (1. - smoothstep(.009, .019, d));    /* softer outer falloff */
  return vec4(c, a);
}
''')
for a,b in [("float prog = pow(clamp((sSweep.y - 1.0)/1.367, 0., 1.), 3.6);","float prog = pow(clamp((sSweep.y - 1.0)/1.367, 0., 1.), PEX);"),
 ("float wEarly = smoothstep(.038 + .012*ringA, .070 + .012*ringA, r);","float wEarly = smoothstep(.038 + .016*ringA, .070 + .010*ringA, r);   /* dark gap before the petals */"),
 ("vec3 early = mix(vec3(.03,.07,.40) + .22*m, m, wEarly);","vec3 early = mix((vec3(.03,.06,.34) + .22*m)*mix(1., .45, ringA*gIK), m, wEarly);"),
 ("vec3 m = petalsSL(uv, .92*sSweep.y + .4, .35*sSweep.y, 28.);",
  "float dkr = smoothstep(.60, 1.0, sSweep.y);                 /* f380 -> f390 darkening ... */\n        gBK = 1. - .78*dkr; gIK = dkr;\n        vec3 m = petalsSM(uv, .92*sSweep.y + .4, .35*sSweep.y, 28.);"),
 ("* (1. - HTR*exp(-pow((sSweep.y - 2.167)/.075, 2.)));","* LGAIN;")]:
  assert a in s, a[:60]; s=s.replace(a,b)
s=s.replace("#define PCL 1.0","#define PCL 1.0\n#define PEX 3.6\n#define LGAIN 1.",1)
# idle: lilac/grey-white + dark purple, 7-8 stripes, half fringe
for a,b in [("float s = abs(fract(st*3.6) - .5)*2.;          /* ~7 curved nested stripes per arch */","float s = abs(fract(st*IDS) - .5)*2.;          /* v2m: 7-8 curved nested stripes per arch */"),
 ("float k = .35 + .65*smoothstep(.20, .30, rr);","float k = .5*(.35 + .65*smoothstep(.20, .30, rr));   /* v2m: half the fringe */"),
 ("vec3 lo = vec3(.16,.05,.22), hi = vec3(.90,.84,.98);","vec3 lo = vec3(.15,.05,.19), hi = vec3(.82,.77,.85);   /* lilac / grey-white vs dark purple */")]:
  assert a in s, a[:60]; s=s.replace(a,b)
s=s.replace("#define PCL 1.0","#define PCL 1.0\n#define IDS 4.6",1)
open(p,'w').write(s); print('ok')
