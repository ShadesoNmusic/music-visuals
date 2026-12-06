import sys
A='/workspace/music-visuals/app/'; P={}
exec(open(sys.argv[1] if len(sys.argv)>1 else A+'v4b-tools/v4b-params.py').read(),P); g=lambda k,d=None:P.get(k,d); VER=g('VER')
s=open(A+'visual.v4a.js').read()
def rep(a,b):
    global s
    assert a in s, a[:90]; s=s.replace(a,b,1)
def repN(a,b):
    global s
    i=s.index("vec3 petalsN("); j=s.index(a,i); assert j<s.index("vec3 petalsSN(")
    s=s[:j]+b+s[j+len(a):]
i0=s.index("vec3 petalsN("); a=s.index("  for (int j=1; j>=-1; j--){",i0); b=s.index("  vec3 pc, blue;",i0)
s=s[:a]+'''  /* v4b: crossing diamond lattice = intersection of two spiral band sets; cells meet along both spiral lines */
  float uL = log(r + %(CORE0).4f)*%(KLB).3f - zoom;
  float vA = (a + rot)/TAU*%(NPL).2f;
  float pp = vA + %(SS).3f*uL, mm = vA - %(SS).3f*uL;
  vec2 id = vec2(floor(pp), floor(mm));
  float dp = fract(pp) - .5, dm = fract(mm) - .5;
  float lu = .5*(dp - dm), lv = .5*(dp + dm);            /* lu>0 outward, lv angular */
  float hw = .5 - %(G).3f + %(GD).3f*gIK/.05;   /* v4b: thinner seams at f390 */
  float sd = hw - (abs(lu) + abs(lv));
  if (%(NW).3f >= 0.) sd = min(sd, (abs(lu + %(NO).3f) + abs(lv)) - %(NW).3f);   /* V-chevron notch */
  float fw = fwidth(uL)*%(SS).3f*%(CS).2f + .004;
  cov = smoothstep(-fw, fw, sd);
  float h1v = h21(id), h3v = h21(id+41.9);
  bri = .72 + .5*h3v;
  float yc = clamp((lu + hw)/(2.*hw), 0., 1.);
  float e = clamp(sd/(%(ET).3f*hw), 0., 1.);
  q = max(%(QY).3f*yc + %(QB).3f, %(QR).3f*(1. - smoothstep(0., 1., e))*smoothstep(.0, .30, yc));
  float dpg = length(vec2(lv*%(GX).2f, (lu - %(GL).3f)*%(GY).2f));
  glow = exp(-dpg*dpg*%(GK).2f) * (.6 + .5*h3v);
  float seam = exp(-pow((sd + %(SO).4f)/%(SW).4f, 2.)) * step(sd, 0.);
  stk = %(SK).3f*seam*(1. + %(SKD).3f*gIK/.05);
  dk = exp(-pow(min(sd,0.)/%(DKW).3f, 2.)) * step(sd, 0.);
  sdB = 1.; sdS = -9.;
'''%P+s[b:]
repN("    for (int i=1;i<6;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));",
    "    for (int i=1;i<6;i++) { float Ei = E[i] + (i<=2 ? %.3f : i==3 ? %.3f : %.3f)*gIK/.05; pc = mix(pc, B[i], smoothstep(Ei-.06, Ei+.06, q)); }   /* v4b: f390 ramp toward white, less orange */"%(g('EW'),g('EF'),g('ER')))
a=s.index("vec4 buildRing(float r){"); b=s.index("float hoff(")
s=s[:a]+'''vec4 buildRing(float r){                 /* v4b: v2t thin white band, orange ~half, thin cyan line */
  float d = r - .034;
  vec3 c = mix(vec3(.05,.80,1.), vec3(.90,1.,1.), smoothstep(-.0005, .0030, d));
  c = mix(c, vec3(1.,.55,.06), smoothstep(%(RO0).4f, %(RO1).4f, d));
  c = mix(c, vec3(.92,.10,.02), smoothstep(%(RR0).4f, %(RR1).4f, d));
  c = mix(c, vec3(.40,.02,.03), smoothstep(%(RD0).4f, %(RD1).4f, d));
  float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(%(RA0).4f, %(RA1).4f, d));
  return vec4(c, a);
}
'''%P+s[b:]
rep("/0.120, 2.));   /* v4a: f410-417 trim */","/0.120, 2.)) + %.3f*exp(-pow((sSweep.y - 2.200)/.025, 2.)) + %.3f*exp(-pow((sSweep.y - %.3f)/%.3f, 2.));   /* v4b: f426 lift, f380-406 trim */   /* v4a: f410-417 trim */"%(g('F426'),g('LF3A'),g('LF3C'),g('LF3W')))
repN("    pc *= PCL*bri;","    pc *= PCL*bri*mix(1., %.3f, smoothstep(.05, .25, q))*(1. - %.3f*gIK/.05);   /* v4b: cell brightness, white tips kept */"%(g("CB"),g("CBD")))
repN("col += vec3(1.,.97,.85) * 0.30*min(glow,1.2)","col += vec3(1.,.97,.85) * %.2f*min(glow,1.2)"%g("GLW2"))
rep("- 0.580*dkr;","- %.3f*dkr;"%g('BK2'))
rep("+ -0.150*exp(-pow((sSweep.y - 1.720)/0.120, 2.))","+ %.3f*exp(-pow((sSweep.y - 1.720)/0.120, 2.))"%g('LFA'))
s=s.replace("v4a",VER)
open(A+'visual.%s.js'%VER,'w').write(s); print('ok',VER)
