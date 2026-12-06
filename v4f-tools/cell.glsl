  /* v4f: v4d cell; at f370 the warm part is an open one-sided V (outer edges only, tapering arms) cupping a royal-blue wedge; f390 = v4d */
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
