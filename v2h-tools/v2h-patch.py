import re
p='app/visual.v2h.js'; s=open(p).read()
i0=s.index('vec3 petals(vec2 uv'); i1=s.index('float hoff(float k)')
NEW=r'''/* v2h petals: flame/arrowhead petals whose POINT AIMS AT THE CENTRE, spaced out on a bright royal-blue field.
   Bands are nested shells of the flame from the hot point outward: white/pale-cyan -> yellow -> orange -> red -> dark-red rim.
   Soft edges (wide smoothstep) plus an analytic glow on the hot point. */
uniform float uPW;
vec3 petals(vec2 uv, float zoom, float rot, float pal, float NP){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*1.9 - zoom;
  float v = (a + rot)/TAU*NP;
  float ring = floor(u);
  float q = 9., cov = 0., glow = 0.;
  for (int j=1; j>=0; j--){
    float ii = ring - float(j);
    float y = (u - ii - .08)/.92;            /* 0 = point (inner), 1 = rounded outer end */
    float x0 = fract(v + .5*mod(ii,2.)) - .5;
    float yc = clamp(y,0.,1.);
    float w = .62*pow(yc,.85)*sqrt(max(1.-yc*yc,0.));   /* max half-width ~.30 of the cell -> blue gaps */
    for (int dx=-1; dx<=1; dx++){
      float x = x0 - float(dx);
      float e = 1. - abs(x)/max(w,1e-3);       /* 1 on axis, 0 on edge */
      float inside = (y>0. && y<1.) ? e : -1.;
      float fwp = fwidth(u)*2.2 + .02;
      float c = smoothstep(-fwp*2., fwp*4., inside*w);     /* soft edge */
      if (c > cov*.5 && inside > -.6) { float qq = .62*yc + .38*(1.-clamp(e,0.,1.)); if (c >= cov) q = qq; cov = max(cov, c); }
      float dp = length(vec2(x*2.6, (y-.10)*1.3));
      glow += exp(-dp*dp*9.);
    }
  }
  /* band colours along q (0 hot point -> 1 rim) */
  vec3 B[5] = vec3[5](vec3(.92,1.,1.), vec3(1.,.92,.15), vec3(1.,.52,.02), vec3(.92,.08,.02), vec3(.38,0.,.02));
  float E[5] = float[5](0., .16, .32, .52, .78);
  vec3 pc = B[0];
  for (int i=1;i<5;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));
  vec3 blue = vec3(.05,.16,.95);
  if (pal != 0.) { pc = mix(pc, cyc(.40 + .5*q + pal), .55); blue = cyc(.14 + pal)*.9 + .03; }
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += vec3(1.,.85,.55) * .55*min(glow,1.5) * (.35 + .65*cov);   /* bloom on the hot points */
  return col;
}
'''
s=s[:i0]+NEW+s[i1:]
# build: centre = small beat core in blue field; halo ring grows early (present by f390)
a="if (sSwell.x > 0.) R = mix(.0, .14, sqrt(prog));"
assert a in s
s=s.replace(a,"if (sSwell.x > 0.) R = max(mix(.0, .14, sqrt(prog)), .075*smoothstep(.15, 1.0, sSweep.y));")
a="float wgt = fade*smoothstep(R*2.0, R*3.2 + .001, r);"
assert a in s
s=s.replace(a,"float wgt = fade*smoothstep(max(R*2.0, core*1.9), max(R*3.2, core*2.3) + .001, r);")
a="m = pow(m, vec3(1.6))*.66;"
assert a in s
s=s.replace(a,"m *= .80;")
s=s.replace("float L = dot(m, vec3(.3,.5,.2)) / .86;","float L = dot(m, vec3(.3,.5,.2)) / .80;")
open(p,'w').write(s); print('ok')
