p='/workspace/music-visuals/app/visual.v2g.js'; s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a[:80]; s=s.replace(a,b,1)
rep("// visual.v2f.js — v2e +","// visual.v2g.js — v2f + new log-polar teardrop PETAL field (bold pointed petals, ~24-28/ring, ~6 rings, half-offset rings,\n// hard fwidth-antialiased colour bands) used for build, mid, idle disc and dark/restart discs (10101).\n// v2f notes: v2e +")
petal=r'''
// ---- PETALS: log-polar tiling, alternate rings offset by half a petal, teardrop SDF per cell, hard bands edge->spine
float bandAA(float d, float e, float w){ return smoothstep(e-w, e+w, d); }
vec3 petals(vec2 uv, float zoom, float rot, float pal, float NP){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*2.0 - zoom;                   // ring log-height 0.5 -> ~6 rings across the frame, bigger toward the edge
  float v = (a + rot)/TAU*NP;
  float ring = floor(u);
  float best = -1.;
  for (int j=0; j<2; j++){                       // petal from this ring and the one below (petals overlap 1.6 rings)
    float ii = ring - float(j);
    float y = (u - ii)/1.6;                      // 0 base -> 1 tip
    float x = fract(v + .5*mod(ii,2.)) - .5;     // half-petal offset on alternate rings
    float w = .62*pow(sin(3.14159*clamp(y,0.,1.)), .75)*(1.-.55*y); // teardrop: round base, pointed tip
    float d = (y>0. && y<1.) ? 1. - abs(x)/max(w,1e-3) : -1.;     // 1 at spine, 0 at edge
    best = max(best, d);
  }
  float d = best;
  float fw = fwidth(d) + 1e-4;
  // bands from edge to spine: blue outline, black gap, red, orange, yellow, white, cyan core
  float E[7] = float[7](0., .10, .20, .36, .52, .66, .82);
  float X[7] = float[7](.14, .0, .76, .64, .55, .40, .27);
  vec3 col = vec3(.03,.04,.42);                  // navy between petals
  for (int i=0;i<7;i++){ col = mix(col, cyc(X[i] + pal), bandAA(d, E[i], fw)); }
  col = mix(vec3(.02,.02,.20), col, smoothstep(.030, .036, r));   // dark navy core
  return col;
}
'''
rep("float hoff(float k)", petal+"float hoff(float k)")
rep("""  vec3 c = mandalaSS(uv*(.195/D)*2.1, tt, 4., 99., 1., 1., 2.1*(.195/D));""",
"""  vec2 q = uv*(.30/D);                            // disc rim at r=.30 in petal space
  vec3 c = petals(q, tt*.35, tt*.25, gPal, 24.);
  float rr = length(q);
  if (gDiscSat < .5){                             // idle: pale lavender interior, saturated petals only toward the rim
    float lum = max(c.r,max(c.g,c.b));
    vec3 pale = mix(vec3(.30,.22,.36), vec3(.92,.88,1.), lum*lum);
    c = mix(pale, c, smoothstep(.12, .26, rr));
  }""")
rep("      vec3 m = mandalaSS(uv, tt, k, age, zoomJ, 0., 1.);\n      col = max(",
    "      vec3 m = petals(uv/zoomJ, tt*.9, tt*.3*(mod(k,2.)<1.?1.:-1.), boff(k), mod(k,2.)<1. ? 28. : 24.);\n      col = max(")
rep("""          gPal = .5; gFull = 1.; vec3 m = mandalaSS(uv, tt*.35, 0., 99., 1., 0., 1.); gPal = 0.; gFull = 0.;  // slower, dense to the core   // palette-shifted: blue/white petals, orange edges
          float mx = max(m.r, max(m.g, m.b));
          vec3 red = mix(vec3(.25,0.,0.), vec3(1.,.22,.03), mx*mx) * mx;  // red/orange/black version of the petals
          m = mix(m, red, smoothstep(.5, 1.6, sSweep.y));""",
"""          vec3 m = petals(uv, .12*sSweep.y + .4, .05*sSweep.y, 0., 28.) * .86;   // slow zoom only, slightly dimmed
          float mx = max(m.r, max(m.g, m.b));
          vec3 red = vec3(mx, mx*mx*.55, mx*mx*mx*.15);          // fire version: petals stay readable under the red
          float rc = mix(1.2, -.1, smoothstep(.4, 1.9, sSweep.y));  // red creeps in from the outside
          m = mix(m, red, smoothstep(rc-.12, rc+.12, r));""")
s=s.replace("./visual.v2f.js","./visual.v2g.js")
open(p,'w').write(s)
h=open('/workspace/music-visuals/app/v2f.html').read().replace('v2f','v2g'); open('/workspace/music-visuals/app/v2g.html','w').write(h)
print('patched')
