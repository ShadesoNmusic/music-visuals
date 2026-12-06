  /* v4d: v4b diamond lattice; warm V is the cell body, small royal-blue inner wedge (~25-30%%), navy hairline between cells */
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
  float wv = lu + abs(lv) - cb;
  cov = smoothstep(-fw, fw, wv) * cellC;
  bri = (.85 + .3*h3v)*(1. + (h2v - .5)*.30*jk) * mix(1., mix(%(CD).3f, 1., rcore), 1. - jk);   /* dimmer core cells at f370 */
  float da = wv / max(hw - cb, .05);   /* depth across the chevron: 0 at the blue/warm split, 1 at the outer edge */
  float tipS = %(TIP).3f*(1. + (h2v - .5)*.30*jk + %(TJ).3f*jk);
  q = da < tipS ? .05*da/tipS : mix(%(Q1).3f, %(Q2).3f - %(QJ).3f*jk, pow(clamp((da - tipS)/max(1. - tipS, .05), 0., 1.), %(RP).2f));
  float rimd = min(sd, wv);
  q = max(q, %(RIM).3f*(1. - smoothstep(0., %(RW).3f, rimd))*smoothstep(tipS, tipS + .15, da));
  float dpg = length(vec2(lv*%(GX).2f, (lu - cb - .06)*%(GY).2f));
  glow = exp(-dpg*dpg*%(GK).2f) * (.6 + .5*h3v) * cellC;
  stk = %(SK).3f*exp(-pow((wv + %(SO).4f)/%(SW).4f, 2.))*step(wv, 0.)*exp(-pow(lv/%(STL).3f, 2.))*cellC
      + %(CYE).3f*exp(-pow(abs(wv)/%(CYW).3f, 4.))*step(wv, 0.)*exp(-pow(lv/%(CYL).3f, 2.))*cellC;   /* cyan fringe only next to the white tip */
  dk = exp(-pow(sd/%(DKW).3f, 2.));
