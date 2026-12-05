p='app/visual.v2j.js'; s=open(p).read()
i1=s.index('/* v2i build core')
NEW=r'''/* v2j petals (build + idle only): ~28/ring, bigger, on crossing spiral arcs (alternate rings sheared opposite ways),
   hashed size/angle/brightness per petal, hot blob/V at the inner point only, orange-red body, dark-red outer end,
   cyan/white streaks in the gaps, deep darks hugging each petal, one-side cyan fringe. mode 0 = fire (build), 1 = idle stripes. */
vec3 petalsJ(vec2 uv, float zoom, float rot, float NP, float mode){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*1.92 - zoom;
  float ring = floor(u);
  float q = 9., cov = 0., glow = 0., fr = 0., dk = 0., bri = 1., stk = 0.;
  float fwp = fwidth(u)*3.0 + .03;
  for (int j=1; j>=0; j--){
    float ii = ring - float(j);
    float sh = mod(ii,2.) < 1. ? .32 : -.32;
    float vv = (a + rot)/TAU*NP + .5*mod(ii,2.) + sh*(u - ii);
    float cx = floor(vv), x0 = fract(vv) - .5;
    float y = (u - ii - .08)/.92;
    float yc = clamp(y,0.,1.);
    if (j==0) stk = exp(-pow((.5-abs(x0))/.035,2.)) * step(.55, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31))) * smoothstep(.0,.35,y)*(1.-smoothstep(.55,1.,y));
    for (int dx=-1; dx<=1; dx++){
      vec2 id = vec2(cx + float(dx), ii);
      float h1v = h21(id), h2v = h21(id+17.3), h3v = h21(id+41.9);
      float sc = .80 + .38*h1v;
      float x = x0 - float(dx) - (h2v-.5)*.16;
      float w = .86*sc*pow(yc,.80)*sqrt(max(1.-yc*yc,0.));
      float e = 1. - abs(x)/max(w,1e-3);
      float inside = (y>0. && y<1.) ? e : -1.;
      float sd = inside*w;
      float c = smoothstep(-fwp*2., fwp*2.6, sd);
      if (c > cov*.5 && inside > -.6) { float qq = .85*yc + .55*(1.-clamp(e,0.,1.)); if (c >= cov) { q = qq; bri = .72 + .5*h3v; } cov = max(cov, c); }
      float dp = length(vec2(x*3.4/sc, (y-.05)*2.4));
      glow += exp(-dp*dp*18.) * (.6 + .6*h3v);
      if (y>0. && y<1.) { fr += step(0., x) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.5));
                          dk = max(dk, exp(-pow(min(sd,0.)/.05,2.)) * step(sd, 0.)); }
    }
  }
  vec3 pc, blue;
  if (mode < .5){
    vec3 B[5] = vec3[5](vec3(.88,1.,1.), vec3(1.,.86,.18), vec3(1.,.42,.02), vec3(.82,.05,.02), vec3(.26,0.,.02));
    float E[5] = float[5](0., .10, .22, .46, .76);
    pc = B[0];
    for (int i=1;i<5;i++) pc = mix(pc, B[i], smoothstep(E[i]-.07, E[i]+.07, q));
    pc *= .62*bri;
    blue = mix(vec3(.01,.02,.22), vec3(.04,.14,.85), smoothstep(.06, .30, r));
    blue *= .75 + .25*h21(floor(vec2(a*6., u*2.)));
  } else {                                                  /* idle: nested white / black-purple V stripes */
    float st = smoothstep(.40, .60, abs(fract(q*4.2) - .5)*2.);
    pc = mix(vec3(.10,.03,.16), vec3(.95,.92,1.), st) * (.75 + .3*bri);
    blue = vec3(.06,.02,.10);
  }
  blue *= 1. - .85*dk;                                       /* deep darks hugging each petal */
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += (mode < .5 ? vec3(.80,.95,1.) : vec3(.9,.9,1.)) * .70*min(glow,1.2);
  col += vec3(.20,.70,1.) * .45*min(fr,1.);
  col += vec3(.45,.85,1.) * .55*stk*(1.-cov);                /* cyan/white streaks in the gaps */
  return col;
}
/* in-shader smear: 3 taps (now, an earlier zoom/rot step, a radial offset) split across channels = motion smear + chromatic offset */
vec3 petalsS(vec2 uv, float zoom, float rot, float NP, float mode){
  vec3 c0 = petalsJ(uv, zoom, rot, NP, mode);
  vec3 c1 = petalsJ(uv, zoom - .07, rot - .025, NP, mode);
  vec3 c2 = petalsJ(uv*.982, zoom, rot, NP, mode);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
'''
s=s[:i1]+NEW+s[i1:]
# build ring: starts ~f380, thinner white, cyan inner edge
a=s[s.index('vec4 buildRing(float r){'):]; a=a[:a.index('\n}\n')+3]
s=s.replace(a,r'''vec4 buildRing(float r){
  float d = r - .034;
  vec3 c = d < .003 ? mix(vec3(.05,.75,1.), vec3(.6,1.,1.), d/.003)
         : d < .0065 ? vec3(1.)
         : d < .0125 ? mix(vec3(1.,.9,.4), vec3(1.,.45,.02), (d-.0065)/.006)
         : mix(vec3(1.,.45,.02), vec3(.7,.04,.02), clamp((d-.0125)/.008,0.,1.));
  float a = smoothstep(-.001, .001, d) * (1. - smoothstep(.016, .024, d));
  return vec4(c, a);
}
''')
for a,b in [("float wEarly = smoothstep(.052, .064, r);",
             "float ringA = smoothstep(.60, .80, sSweep.y);           /* ring only from ~f380 */\n        float wEarly = smoothstep(.048 + .012*ringA, .055 + .012*ringA, r);   /* clear dark-navy zone round the core */"),
            ("vec3 m = petalsI(uv, .68*sSweep.y + .4, .26*sSweep.y, 36.);","vec3 m = petalsS(uv, .68*sSweep.y + .4, .26*sSweep.y, 28., 0.);"),
            ("        vec3 early = mix(m, rg.rgb, rg.a * (1.-wEarly*.0));\n        early = mix(early, m, wEarly);\n        early = mix(early, rg.rgb, rg.a*(1.-wEarly));",
             "        rg.a *= ringA;\n        vec3 early = mix(vec3(.01,.02,.18), m, wEarly);\n        early = mix(early, rg.rgb, rg.a*(1.-wEarly));"),
            ("  vec3 c = petals(q, tt*.35, tt*.25, gPal, 24.);\n  float rr = length(q);\n  if (gDiscSat < .5){",
             "  float rr = length(q);\n  vec3 c;\n  if (gDiscSat >= .5) c = petals(q, tt*.35, tt*.25, gPal, 24.);   /* dark/restart: unchanged v2i */\n  else {\n    c = petalsS(q, tt*.35, tt*.25, 28., 1.);                       /* idle: v2j petals, striped */\n    vec3 g = vec3(.40,.36,.44) * (.9 + .2*h21(floor(q*260.)));\n    g *= 1. - .7*smoothstep(.006,.0,abs(fract(atan(q.y,q.x)/TAU*18.)-.5)*rr*6.) * smoothstep(.06,.08,rr)*(1.-smoothstep(.10,.12,rr));\n    c = mix(g, c, smoothstep(.10, .15, rr));\n  }\n  if (false){")]:
  assert a in s, a[:50]; s=s.replace(a,b)
open(p,'w').write(s); print('ok')
