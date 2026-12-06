import sys
A='/workspace/music-visuals/app/'; P={}
exec(open(sys.argv[1] if len(sys.argv)>1 else A+'v4e-tools/v4e-params.py').read(),P); g=lambda k,d=None:P.get(k,d); VER=g('VER')
s=open(A+'visual.v4a.js').read()
def rep(a,b):
    global s
    assert a in s, a[:90]; s=s.replace(a,b,1)
def repN(a,b):
    global s
    i=s.index("vec3 petalsN("); j=s.index(a,i); assert j<s.index("vec3 petalsSN(")
    s=s[:j]+b+s[j+len(a):]
i0=s.index("vec3 petalsN("); a=s.index("  for (int j=1; j>=-1; j--){",i0); b=s.index("  vec3 pc, blue;",i0)
s=s[:a]+'''  /* v4e: v4d cell; at f370 the warm part is an open one-sided V (outer edges only, tapering arms) cupping a royal-blue wedge; f390 = v4d */
  float uL = log(r + %(CORE0).4f)*%(KLB).3f - zoom;
  float vA = (a + rot)/TAU*%(NPL).2f;
  float pp = vA + %(SS).3f*uL, mm = vA - %(SS).3f*uL;
  vec2 id = vec2(floor(pp), floor(mm));
  float dp = fract(pp) - .5, dm = fract(mm) - .5;
  float lu = .5*(dp - dm), lv = .5*(dp + dm);
  float h1v = h21(id), h2v = h21(id+17.3), h3v = h21(id+41.9);
  float jk = gIK/.05;
  float hw = .5 - %(G).3f;
  float sd = hw - (abs(lu) + abs(lv));
  float fw = fwidth(uL)*%(SS).3f*%(CS).2f + .004;
  float cellC = smoothstep(-fw, fw, sd);
  float rcore = smoothstep(%(BR0).3f, %(BR1).3f, r);
  float cb = %(CB0).3f + %(CBO).3f*smoothstep(.15, .50, r) + %(CBJ).3f*jk + %(CBC).3f*(1. - rcore) + (h1v - .5)*%(JIT).3f*(1. + jk);
  float w370 = %(W0).3f*(1. - %(TP).3f*abs(lv)/hw) - %(CBC).3f*(1. - rcore) - (h1v - .5)*%(JIT).3f;   /* fat at the tip, tapering arms */
  float wW = mix(w370, hw - cb, jk);
  float cbE = hw - wW;
  float wv = lu + abs(lv) - cbE;                          /* = v4d split at f390 */
  cov = smoothstep(-fw*(1. + %(SOFT).2f*(1. - jk)), fw, wv) * cellC;
  bri = (.85 + .3*h3v)*(1. + (h2v - .5)*.30*jk) * mix(1., mix(%(CD).3f, 1., rcore), 1. - jk);   /* dimmer core cells at f370 */
  float da = wv / max(wW, .05);   /* depth across the chevron: 0 at the blue/warm split, 1 at the outer edge */
  float tipS = %(TIP).3f*(1. + (h2v - .5)*.30*jk + %(TJ).3f*jk + %(TW).3f*(1. - jk)) * mix(exp(-pow(lv/%(TL).3f, 2.)), 1., jk);   /* white only near the V tip at f370 */
  q = da < tipS ? .05*da/tipS : mix(%(Q1).3f, %(Q2).3f - %(QJ).3f*jk, pow(clamp((da - tipS)/max(1. - tipS, .05), 0., 1.), %(RP).2f));
  { float od = hw - (lu + abs(lv));                     /* f370: colour runs along the arm from the outer tip */
    float ta = abs(lv)/hw;
    float q370 = ta < %(TT).3f ? .05*ta/%(TT).3f : mix(%(QA1).3f, %(QA2).3f, pow(clamp((ta - %(TT).3f)/(1. - %(TT).3f), 0., 1.), %(RA).2f));
    q370 = max(q370, %(QR).3f*(1. - smoothstep(0., %(RRW).3f, od))*smoothstep(%(TT).3f*.5, %(TT).3f*1.5, ta));   /* thin red rim on the outside of the arms */
    q370 += %(DQ).3f*smoothstep(%(DQ0).3f, 1., ta);                                    /* arm ends darken to deep red/purple */
    q = mix(q370, q, jk); }
  float rimd = min(sd, wv);
  q = max(q, %(RIM).3f*(1. - smoothstep(0., %(RW).3f, rimd))*smoothstep(tipS, tipS + .15, da));
  float dpg = length(vec2(lv*%(GX).2f, (lu - mix(hw - .10, cbE + .06, jk))*%(GY).2f));
  glow = exp(-dpg*dpg*%(GK).2f) * (.6 + .5*h3v) * cellC;
  stk = %(SK).3f*exp(-pow((wv + %(SO).4f)/%(SW).4f, 2.))*step(wv, 0.)*exp(-pow(lv/%(STL).3f, 2.))*cellC
      + %(CYE).3f*exp(-pow(abs(wv)/%(CYW).3f, 4.))*step(wv, 0.)*exp(-pow(lv/%(CYL).3f, 2.))*cellC;   /* cyan fringe only next to the white tip */
  dk = exp(-pow(sd/%(DKW).3f, 2.));
  sdB = 1.; sdS = -9.;
'''%P+s[b:]
repN("    for (int i=1;i<6;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));",
    "    for (int i=1;i<6;i++) { float Ei = E[i] + (i<=2 ? %.3f : i==3 ? %.3f : %.3f)*gIK/.05; pc = mix(pc, B[i], smoothstep(Ei-%.3f, Ei+%.3f, q)); }   /* v4e: stepped ramp */"%(g('EW'),g('EF'),g('ER'),g('SWR'),g('SWR')))
a=s.index("vec4 buildRing(float r){"); b=s.index("float hoff(")
s=s[:a]+'''vec4 buildRing(float r){                 /* v4e: v2t thin white band, orange ~half, thin cyan line */
  float d = r - .034;
  vec3 c = mix(vec3(.05,.80,1.), vec3(.90,1.,1.), smoothstep(-.0005, .0030, d));
  c = mix(c, vec3(1.,.55,.06), smoothstep(%(RO0).4f, %(RO1).4f, d));
  c = mix(c, vec3(.92,.10,.02), smoothstep(%(RR0).4f, %(RR1).4f, d));
  c = mix(c, vec3(.40,.02,.03), smoothstep(%(RD0).4f, %(RD1).4f, d));
  float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(%(RA0).4f, %(RA1).4f, d));
  return vec4(c, a);
}
'''%P+s[b:]
rep("/0.120, 2.));   /* v4a: f410-417 trim */","/0.120, 2.)) + %.3f*exp(-pow((sSweep.y - 2.200)/.025, 2.)) + %.3f*exp(-pow((sSweep.y - %.3f)/%.3f, 2.));   /* v4e: f426 lift, f380-406 trim */   /* v4a: f410-417 trim */"%(g('F426'),g('LF3A'),g('LF3C'),g('LF3W')))
repN("    pc *= PCL*bri;","    pc *= PCL*bri*mix(1., %.3f, smoothstep(.05, .25, q))*(1. - %.3f*gIK/.05);   /* v4e: cell brightness, white tips kept */"%(g("CB"),g("CBD")))
repN("col += vec3(1.,.97,.85) * 0.30*min(glow,1.2)","col += vec3(1.,.97,.85) * %.2f*min(glow,1.2)"%g("GLW2"))
rep("- 0.580*dkr;","- %.3f*dkr;"%g('BK2'))
rep("+ -0.150*exp(-pow((sSweep.y - 1.720)/0.120, 2.))","+ %.3f*exp(-pow((sSweep.y - 1.720)/0.120, 2.))"%g('LFA'))
rep("float wEarly = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr + .05*ringA*(dot(m, vec3(.3,.5,.2)) - .30));",
    "float wEarly = smoothstep(.040 + %.3f*ringA, .072 + %.3f*ringA, zr + %.3f*ringA*(dot(m, vec3(.3,.5,.2)) - .30) + %.3f*ringA*(h21(vec2(floor(atan(uv.y,uv.x)*%.1f), 3.)) - .5));   /* v4e: wider irregular navy zone at f390 */"%(g('NZ0'),g('NZ1'),g('NZJ'),g('NZH'),g('NZN')))
rep("*mix(1., .44, ringA), m, wEarly);","*mix(1., %.3f, ringA), m, wEarly);"%g('NVK'))
repN("  col += vec3(.55,.95,1.) * 0.45*stk*(1.-cov) * (.4 + .6*gBK);","  col = mix(col, vec3(.40,.92,1.)*(.55 + .45*gBK), clamp(stk, 0., 1.)*(1.-cov));   /* v4e: cyan band on the blue side of the chevron + tip streaks */")
repN("    blue *= (.64 + .74*vn) * gBK;","    blue *= (.64 + .74*vn) * gBK * %.3f;   /* v4e: deeper royal-blue halves */"%g('BLK'))
rep(");   /* v4e: f426 lift, f380-406 trim */",") + %.3f*exp(-pow((sSweep.y - %.3f)/%.3f, 2.));   /* v4e: f426 lift, f380-406 trim, f416 lift */"%(g('LF4A'),g('LF4C'),g('LF4W')))
repN("vec3(1.,.42,0.), vec3(.86,.05,0.)","vec3(1.,%.3f,0.), vec3(.86,.05,0.)"%g('B3G'))
repN("vec3(.86,.05,0.), vec3(.34,0.,0.));","vec3(.86,.05,0.), vec3(%s));   /* v4e: rim fades red -> purple into the blue */"%g('B5'))
rep("m = mix(fld, m, smoothstep(.20, .60, gCVa));","m = mix(fld, m, smoothstep(%.3f, %.3f, gCVa)*(1. - smoothstep(%.3f, %.3f, r)));   /* v4e: fuller cells -> later sweep gate (keeps corner cycle) */"%(g('GV0'),g('GV1'),g('GR0'),g('GR1')))
s=s.replace("v4a",VER)
open(A+'visual.%s.js'%VER,'w').write(s); print('ok',VER)
