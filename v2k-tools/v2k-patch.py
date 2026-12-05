p='app/visual.v2k.js'; s=open(p).read()
i1=s.index('/* v2i build core')
NEW=r'''/* v2k build petals: short V-chevrons (arrowheads, apex at the centre, V-notched back), length ~1.3x width,
   bright white/cyan apex -> yellow -> orange body, dark red only on the rim; royal-blue gaps with cyan/white streaks. */
vec3 petalsK(vec2 uv, float zoom, float rot, float NP){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*KS - zoom;
  float ring = floor(u);
  float q = 9., cov = 0., glow = 0., fr = 0., dk = 0., bri = 1., stk = 0., rim = 0.;
  float fwp = fwidth(u)*2.6 + .03;
  for (int j=1; j>=0; j--){
    float ii = ring - float(j);
    float sh = mod(ii,2.) < 1. ? .32 : -.32;
    float vv = (a + rot)/TAU*NP + .5*mod(ii,2.) + sh*(u - ii);
    float cx = floor(vv), x0 = fract(vv) - .5;
    float y = (u - ii - .06)/.94;                       /* 0 apex (inner) -> 1 back */
    if (j==0) stk = exp(-pow((.5-abs(x0))/.04,2.)) * step(.45, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31))) * smoothstep(.0,.3,y)*(1.-smoothstep(.6,1.,y));
    for (int dx=-1; dx<=1; dx++){
      vec2 id = vec2(cx + float(dx), ii);
      float h1v = h21(id), h2v = h21(id+17.3), h3v = h21(id+41.9);
      float W = KW*(.85 + .3*h1v);                      /* half-width at the back (cell units) */
      float x = x0 - float(dx) - (h2v-.5)*.12;
      float ax = abs(x)/W;                              /* 0 axis -> 1 outer corner */
      float s1 = (y - ax);                              /* inside the arrowhead sides when > 0 */
      float s2 = (1. - .42*(1.-ax)) - y;                /* inside the V notch at the back when > 0 */
      float sd = min(s1*W*.7, s2*W*.9);                  /* approx signed distance (cell units) */
      sd = (y > -.2 && y < 1.2) ? sd : -1.;
      float c = smoothstep(-fwp*1.6, fwp*2.2, sd);
      if (c > cov*.5 && sd > -.3) {
        float e = clamp(sd/(.16*W), 0., 1.);
        float qq = .80*clamp(y,0.,1.);
        if (c >= cov) { q = qq; rim = 1.-e; bri = .85 + .3*h3v; }
        cov = max(cov, c); }
      float dp = length(vec2(x*3.0/W*.3, (y-.10)*2.6));
      glow += exp(-dp*dp*10.) * (.6 + .5*h3v);
      fr += step(0., x) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.5));
      dk = max(dk, exp(-pow(min(sd,0.)/.035,2.)) * step(sd, 0.));
    }
  }
  vec3 B[5] = vec3[5](vec3(.86,1.,1.), vec3(.35,.92,1.), vec3(1.,.95,.35), vec3(1.,.72,.10), vec3(1.,.42,.03));
  float E[5] = float[5](0., .10, .20, .36, .58);
  vec3 pc = B[0];
  for (int i=1;i<5;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));
  pc = mix(pc, vec3(.62,.03,.02), smoothstep(.35, .85, rim));     /* dark red only on the rim */
  pc *= bri;
  vec3 blue = mix(vec3(.01,.02,.22), vec3(.05,.18,1.), smoothstep(.05, .11, r));   /* navy only around the core zone */
  blue *= .88 + .12*h21(floor(vec2(a*6., u*2.)));
  blue *= 1. - .35*dk;
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += vec3(.80,.95,1.) * .8*min(glow,1.2) * (.4 + .6*cov);
  col += vec3(.20,.75,1.) * .45*min(fr,1.);
  col += mix(vec3(.25,.85,1.), vec3(1.), step(.75, h21(vec2(floor(u*3.), floor(a*NP/TAU*1.)+.5)))) * .65*stk*(1.-cov);
  return col;
}
vec3 petalsSK(vec2 uv, float zoom, float rot, float NP){
  vec3 c0 = petalsK(uv, zoom, rot, NP);
  vec3 c1 = petalsK(uv, zoom - .07, rot - .025, NP);
  vec3 c2 = petalsK(uv*.982, zoom, rot, NP);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
/* v2k idle: one continuous op-art lattice of overlapping scale petals (zero gaps), each 7 nested V stripes white/lilac vs
   dark purple; chromatic fringe only toward the outer rim. */
float idleStripe(vec2 q, float zoom, float rot){
  float r = length(q)+1e-5, a = atan(q.y,q.x);
  float u = log(r)*3.2 - zoom;
  float v = (a + rot)/TAU*20.;
  float ring = floor(u);
  float d = -1., st = 0.;
  for (int j=1; j>=0; j--){                       /* painter: outer ring's scales over the inner ring's */
    float ii = ring - float(j);
    float y = (u - ii)/1.45;                      /* scales overlap the next ring by ~45% -> no gaps */
    float x0 = fract(v + .5*mod(ii,2.)) - .5;
    float yc = clamp(y,0.,1.);
    float w = 1.45*(1.-yc)*pow(yc,.35);           /* wide scale with pointed outward tip, overlaps neighbours */
    for (int dx=-1; dx<=1; dx++){
      float x = x0 - float(dx);
      float dd = (y>0. && y<1.) ? min(1. - abs(x)/max(w,1e-3), 6.*(1.-y)) : -1.;
      if (dd > d) d = dd;
    }
    if (d > 0.) st = d;
  }
  float s = abs(fract(st*3.6) - .5)*2.;          /* ~7 nested V stripes per scale */
  return smoothstep(.38, .62, s) * step(0., d) + (d < 0. ? 0. : 0.);
}
vec3 idleLattice(vec2 q, float zoom, float rot){
  float rr = length(q);
  float k = smoothstep(.20, .30, rr);              /* chromatic split only toward the rim */
  float sR = idleStripe(q*(1. + .022*k), zoom, rot);
  float sG = idleStripe(q, zoom, rot);
  float sB = idleStripe(q*(1. - .022*k), zoom, rot);
  vec3 lo = vec3(.16,.05,.22), hi = vec3(.90,.84,.98);
  vec3 c = vec3(mix(lo.r,hi.r,sR), mix(lo.g,hi.g,sG), mix(lo.b,hi.b,sB));
  c += k*vec3(.35*(sR-sG), .25*(sG-sB)*0., .45*(sB-sG));   /* red / blue fringing at the rim */
  float y2 = (sR + sB)*.5 - sG; c += k*.25*vec3(1.,.9,.1)*max(y2,0.);
  return clamp(c, 0., 1.);
}
'''
s=s[:i1]+NEW+s[i1:]
s=s.replace("vec3 petalsK(", "#define KS 3.0\n#define KW .34\nvec3 petalsK(",1)
for a,b in [("vec3 m = petalsS(uv, .68*sSweep.y + .4, .26*sSweep.y, 28., 0.);","vec3 m = petalsSK(uv, .68*sSweep.y + .4, .26*sSweep.y, 28.);"),
 ("""    c = petalsS(q, tt*.35, tt*.25, 28., 1.);                       /* idle: v2j petals, striped */
    vec3 g = vec3(.40,.36,.44) * (.9 + .2*h21(floor(q*260.)));
    g *= 1. - .7*smoothstep(.006,.0,abs(fract(atan(q.y,q.x)/TAU*18.)-.5)*rr*6.) * smoothstep(.06,.08,rr)*(1.-smoothstep(.10,.12,rr));
    c = mix(g, c, smoothstep(.10, .15, rr));""",
 """    c = idleLattice(q, tt*.35, tt*.25);                             /* idle: continuous op-art lattice */
    float aq = atan(q.y,q.x);
    vec3 g = vec3(.47,.41,.50) * (.92 + .16*h21(floor(q*260.)));    /* pale mauve centre, ~35% of disc diameter */
    float ad = (fract(aq/TAU*18. + .25) - .5)*TAU/18.*rr;            /* 18 small black dots at r ~.090 */
    g = mix(g, vec3(.03,.0,.05), 1. - smoothstep(.0045, .0065, length(vec2(ad, rr-.090))));
    float ad2 = (fract(aq/TAU*56.) - .5)*TAU/56.*rr;                 /* faint dotted circle inside, r ~.050 */
    g = mix(g, vec3(.80,.76,.86), .55*(1. - smoothstep(.0012, .0024, length(vec2(ad2, rr-.050)))));
    c = mix(g, c, smoothstep(.100, .110, rr));""")]:
  assert a in s, a[:50]; s=s.replace(a,b)
open(p,'w').write(s); print('ok')
