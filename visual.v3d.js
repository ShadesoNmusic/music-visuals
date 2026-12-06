// visual.v2g.js — v2f + new log-polar teardrop PETAL field (bold pointed petals, ~24-28/ring, ~6 rings, half-offset rings,
// hard fwidth-antialiased colour bands) used for build, mid, idle disc and dark/restart discs (10101).
// v2f notes: v2e + dark-weighted strobe palette, ref-shaped build (bright mandala -> halo grows, mandala sinks under red),
// one colour family per frame on the dark/restart disc (10101). Same state/driver API as v2e.
// v2e notes: Look = named states, each with its own intensity (0..1) and local time:
//   idle (mandala disc), mid (full mandala + beat kick halos), sweep (slow monotonic palette sweep), swell (halo white band
//   swells), strobe (per-frame palette steps, white radius jitters), dark (mandala disc whose palette cycles, field fading to
//   starfield), restart (softer blended sweep), flash (flat white/black/white).
// A driver(t) maps time -> {state: [intensity, localTime], beat: [k, ageFrames]}. DEFAULT_DRIVER is the 10 s loop retimed to
// punch3.mp4 (kick f431 <-> 4.3 s). Swap it with window.__drive(fn) / setDriver(fn) (e.g. audio later). __setTime(t), __frame(n).
export const BPM = 120, FPS = 60, T0 = 1.0;
const VS = `#version 300 es
in vec2 p; void main(){ gl_Position = vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float;
uniform vec2 res; uniform float t; uniform float fr; out vec4 o;
uniform float uT2; uniform int uPass; uniform sampler2D uTex; uniform vec2 uDir; uniform float uSig, uChr;   /* v3d: 1 field(half-res) 2 blur 3 composite 0 single-pass */
uniform vec2 sIdle, sMid, sSweep, sSwell, sStrobe, sDark, sRestart, sFlash, uBeat; // (intensity, local time); uBeat=(k, age frames)
float gBK = 1., gIK = 0.;   /* v2m: build blue brightness, inner-flame dimming */
float gPal = 0.; float gDiscSat = 0.; float gFull = 0.; float gWarp = 0.;
// strobe palette warp: ~40% of the cycle spent in black / navy / deep red, white squeezed to <=1 frame per cycle
float warpX(float x){ float q = fract(x); return q < .5 ? .88 + q/.5*.24 : .12 + (q-.5)/.5*.76; }   // global palette offset (dark state cycles the disc palette)
#define TAU 6.2831853
// cyclic fire/ice palette (period 1): black blue cyan white yellow orange red darkred black
vec3 cyc(float x){
  x = fract(x);
  vec3 c[9] = vec3[9](vec3(0.),vec3(0.,.1,1.),vec3(0.,.9,1.),vec3(1.),vec3(1.,.95,0.),vec3(1.,.5,0.),vec3(1.,0.,0.),vec3(.45,0.,0.),vec3(0.));
  float s[9] = float[9](0.,.14,.28,.40,.52,.64,.76,.90,1.);
  for(int i=0;i<8;i++){ if(x<=s[i+1]){ return mix(c[i],c[i+1],(x-s[i])/(s[i+1]-s[i])); } }
  return vec3(0.);
}
vec3 cycH(float x){ // halo-only palette: thinner blue ring, ~1.3x wider white band
  x = fract(x);
  vec3 c[10] = vec3[10](vec3(0.),vec3(0.,.1,1.),vec3(0.,.85,1.),vec3(1.),vec3(1.),vec3(1.,.95,0.),vec3(1.,.5,0.),vec3(1.,0.,0.),vec3(.45,0.,0.),vec3(0.));
  float s[10] = float[10](0.,.14,.27,.34,.47,.56,.66,.78,.90,1.); // v2b-width blue ring, wide white kept
  for(int i=0;i<9;i++){ if(x<=s[i+1]){ return mix(c[i],c[i+1],(x-s[i])/(s[i+1]-s[i])); } }
  return vec3(0.);
}
float h21(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
// beat-dependent palette offset & petal count (palette swap per beat)
float boff(float k){ int i=int(mod(k,4.)); return gPal + (i==0?0.:i==1?.43:i==2?.66:.21); }
vec3 mandala(vec2 uv, float tt, float k, float age, float zoomJ, float idle){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float N = idle>.5 ? 20. : (int(mod(k,2.))==0) ? 24. : 20.;
  float K = N/TAU;
  float L = (log(r) - log(zoomJ))*K - tt*0.9;    // ring coordinate (conformal), petals stream outward
  // two interleaved petal layers (second offset half a ring + half a petal) -> overlapping petals, no gaps
  float g = 9.;
  for (int layer=0; layer<2; layer++){
    float Ll = L + .5*float(layer);
    float ring = floor(Ll);
    float rot = tt*0.35*(mod(k,2.)<1.?1.:-1.)*(mod(ring,2.)<1.?1.:-.6); // alternate rings counter-rotate
    float A = (a + rot)/TAU*N + .5*float(layer);
    float fl = fract(Ll), fa = fract(A) - .5;     // fl: 0 inner base -> 1 outer tip
    float w = .62*pow(max(1.-fl,0.), .6) + .02;    // curved sides narrowing to a pointed tip
    float d = abs(fa)/w;
    float gl = max(d, fl*.95 + d*.2);              // nested arch contours
    if (gl < g) g = gl;                            // nearest-petal wins where they overlap
  }
  float ph = fract(tt*1.9);
  float sat = idle>.5 ? smoothstep(.26,.36,r) : smoothstep(.06,.30,r); // idle r is in disc units (uv*2.1), rim ~.41 // saturated only on outer rings / rim
  vec3 bc = cyc(.155 + boff(k)), rc = cyc(.74 + boff(k)), yc = cyc(.58 + boff(k)), cc = cyc(.27 + boff(k));
  if (idle>.5){ rc = vec3(.6,.03,.1); yc = vec3(.95,.7,.15); bc = vec3(.15,.08,.6); cc = bc; }
  float centreLift = 1.-smoothstep(.0,.30,r);       // interior gets lighter toward the centre
  vec3 lite = mix(vec3(.62,.50,.62), vec3(.70,.60,.70), centreLift);   // measured: ref interior luma ~92, sd ~50
  vec3 dark = mix(vec3(.16,.10,.16), vec3(.24,.18,.24), centreLift);   // low-contrast mauve
  float st = fract(g*(idle>.5?3.:6.) - ph);
  vec3 col = st < .5 ? lite : dark;               // pale nested stripes inside each petal
  // saturated rings: nested arch bands step hard through the full fire/ice palette (like punch3_300)
  float gb = floor(g*7. - ph*7.)/7.;
  vec3 edge = cyc(gb*.85 + boff(k) + .30);
  if (idle>.5) edge = mix(edge, vec3(.35,.05,.25), .35);     // idle rim: darker purple / maroon
  vec3 paleEdge = col;
  col = mix(paleEdge, edge, sat);
  // soft mauve core
  float cr = .028*zoomJ;
  col = mix(col, mix(vec3(.58,.48,.60), vec3(.44,.35,.46), r/cr), 1.-smoothstep(cr*.8, cr, r));
  return col;
}
vec3 mandalaMid(vec2 uv, float tt, float k, float age, float zoomJ, float idle){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float N = idle>.5 ? 24. : (int(mod(k,2.))==0) ? 20. : 16.;
  float K = N/TAU;
  float L = log(r) - log(zoomJ) - tt*0.9;      // continuous inward zoom + beat scale jump (faster than v2c: never reads frozen)
  float A = a + tt*0.6*(mod(k,2.)<1.?1.:-1.);   // rotation flips direction per beat
  float u = L*K + A*N/TAU, v = L*K - A*N/TAU;    // crossing log spirals (conformal lattice)
  vec2 f = fract(vec2(u,v));
  // curved chevrons: nested V petals whose arms bow like circle arcs (pointed petal tips outward)
  float mn = min(f.x,f.y), mx = max(f.x,f.y);
  float d = mx - .30*mn*mn;                      // arms bow inward -> pointed, curved petal tips
  float ph = fract(tt*1.9);
  vec3 bc = cyc(.155 + boff(k));                  // deep blue (palette-swapped per beat)
  vec3 cc = cyc(.27 + boff(k)), rc = cyc(.74 + boff(k)), yc = cyc(.58 + boff(k));
  vec3 lite = idle>.5 ? vec3(.80,.74,.88) : vec3(1.);
  vec3 dark = idle>.5 ? vec3(.16,.04,.16) : vec3(.06,.02,.14);
  float outer = smoothstep(.05,.45,r);            // further out: thicker warm edges, like the refs
  float e1 = mix(.58,.40,outer), e2 = e1+.12, e3 = e2+.08, e4 = e3+mix(.05,.12,outer);
  float st = fract(d*7. - ph);                    // nested stripes, marching every frame
  vec3 col;
  if (d < e1) col = st < .5 ? lite : dark;
  else if (d < e1+.05) col = cc;
  else if (d < e2) col = bc;
  else if (d < e3) col = vec3(0.);
  else if (d < e4) col = rc;
  else if (d < e4+.07) col = yc;
  else col = st < .5 ? lite : cc;
  float sat = idle>.5 ? mix(smoothstep(.16,.36,r), smoothstep(.06,.22,r), gDiscSat) : max(gFull, smoothstep(.03,.13,r)); // idle: striping runs in over the outer ~60%, fading inward
  float lift = 1.-smoothstep(0.,.12,r);
  float sti = fract(d*5. - ph);
  vec3 pale = idle>.5 ? ((sti<.45) ? vec3(.93,.89,1.) : vec3(.36,.26,.40))   // bold light lavender/white strokes on mauve
                      : ((st<.5) ? mix(vec3(.66,.54,.66),vec3(.74,.64,.74),lift) : mix(vec3(.18,.12,.18),vec3(.26,.20,.26),lift));
  if (idle>.5 && d < e1) col = (sti<.45) ? vec3(.95,.92,1.) : vec3(.30,.18,.34);
  col = mix(pale, col, sat*(idle>.5 ? mix((d>e2 && d<e4+.07 ? .75 : .30), 1., gDiscSat) : 1.)); // idle: only thin edge lines carry colour   // idle: light strokes stay visible through the coloured edge striping
  // rosette of large overlapping circles through the centre (flower-of-life arcs)
  float NC = N*.5, rho = .30*zoomJ*(idle>.5?.55:1.);
  float q = r/(2.*rho);
  if (q < 1.){
    float off = acos(q), sp = TAU/NC, best = 1e9;
    for (int s=-1; s<=1; s+=2){
      float th = a + float(s)*off - tt*.2;
      float thn = floor(th/sp+.5)*sp;
      best = min(best, abs(th-thn)*r);            // arc-length distance to nearest circle
    }
    float w = (.004 + .004*q)*smoothstep(.3,.5,q);
    vec3 c1 = idle>.5 ? vec3(.10,.05,.10) : yc, c2 = idle>.5 ? vec3(.10,.05,.10) : rc*.9; // idle: faint dark arcs only
    col = mix(col, c1, step(best, w*(idle>.5?.3:1.)));
    col = mix(col, c2, step(best, w*.45));
  }
  if (idle>.5){ // ring of dark dots near the centre
    float dn = 18., ang = fract((a + tt*.5)/TAU*dn) - .5;
    vec2 q2 = vec2(r - .075, ang*r*TAU/dn);
    col = mix(col, vec3(.05,.02,.06), 1.-smoothstep(.007,.010,length(q2)));
    col = mix(col, mix(vec3(.62,.52,.64),vec3(.50,.40,.52),r/.06), (1.-smoothstep(.055,.062,r))); // pale mauve inner core
  }
  float cr = .028*zoomJ;  // soft mauve core
  col = mix(col, mix(vec3(.58,.48,.60), vec3(.44,.35,.46), r/cr), 1.-smoothstep(cr*.8, cr, r));
  return col;
}
vec3 mandalaSS(vec2 uv, float tt, float k, float age, float zoomJ, float idle, float sc){
  vec2 px = vec2(1./res.y)*sc; vec3 c = vec3(0.);
  c += mandalaMid(uv + px*vec2(-.25,-.25), tt,k,age,zoomJ,idle);
  c += mandalaMid(uv + px*vec2( .25,-.25), tt,k,age,zoomJ,idle);
  c += mandalaMid(uv + px*vec2(-.25, .25), tt,k,age,zoomJ,idle);
  c += mandalaMid(uv + px*vec2( .25, .25), tt,k,age,zoomJ,idle);
  return c*.25;                                    // 4x rotated-grid supersample: crisp strokes, no aliasing grain
}

// ---- PETALS: log-polar tiling, alternate rings offset by half a petal, teardrop SDF per cell, hard bands edge->spine
float bandAA(float d, float e, float w){ return smoothstep(e-w, e+w, d); }
/* v2h petals: flame/arrowhead petals whose POINT AIMS AT THE CENTRE, spaced out on a bright royal-blue field.
   Bands are nested shells of the flame from the hot point outward: white/pale-cyan -> yellow -> orange -> red -> dark-red rim.
   Soft edges (wide smoothstep) plus an analytic glow on the hot point. */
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
    float w = .88*pow(yc,.80)*sqrt(max(1.-yc*yc,0.));   /* max half-width ~.30 of the cell -> blue gaps */
    for (int dx=-1; dx<=1; dx++){
      float x = x0 - float(dx);
      float e = 1. - abs(x)/max(w,1e-3);       /* 1 on axis, 0 on edge */
      float inside = (y>0. && y<1.) ? e : -1.;
      float fwp = fwidth(u)*2.2 + .02;
      float c = smoothstep(-fwp*1.5, fwp*2.5, inside*w);     /* soft edge */
      if (c > cov*.5 && inside > -.6) { float qq = .62*yc + .38*(1.-clamp(e,0.,1.)); if (c >= cov) q = qq; cov = max(cov, c); }
      float dp = length(vec2(x*2.6, (y-.10)*1.3));
      glow += exp(-dp*dp*9.);
    }
  }
  /* band colours along q (0 hot point -> 1 rim) */
  vec3 B[5] = vec3[5](vec3(.92,1.,1.), vec3(1.,.92,.15), vec3(1.,.52,.02), vec3(.92,.08,.02), vec3(.38,0.,.02));
  float E[5] = float[5](0., .22, .38, .56, .80);
  vec3 pc = B[0];
  for (int i=1;i<5;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));
  vec3 blue = vec3(.05,.16,.95);
  if (pal != 0.) { pc = mix(pc, cyc(.40 + .5*q + pal), .55); blue = cyc(.14 + pal)*.9 + .03; }
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += vec3(1.,.95,.85) * .45*min(glow,1.5) * (.35 + .65*cov);   /* bloom on the hot points */
  return col;
}
/* v2i build petals: half-size flames, ~36/ring, tighter log-polar rings (denser near the centre), navy near the core,
   white/pale-cyan hot point -> yellow, heavier blur + glow, cyan chromatic fringe on one side of each petal edge. */
vec3 petalsI(vec2 uv, float zoom, float rot, float NP){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*2.5 - zoom;
  float v = (a + rot)/TAU*NP;
  float ring = floor(u);
  float q = 9., cov = 0., glow = 0., fr = 0.;
  float fwp = fwidth(u)*3.2 + .035;
  for (int j=1; j>=0; j--){
    float ii = ring - float(j);
    float y = (u - ii - .08)/.92;
    float x0 = fract(v + .5*mod(ii,2.)) - .5;
    float yc = clamp(y,0.,1.);
    float w = .88*pow(yc,.80)*sqrt(max(1.-yc*yc,0.));
    for (int dx=-1; dx<=1; dx++){
      float x = x0 - float(dx);
      float e = 1. - abs(x)/max(w,1e-3);
      float inside = (y>0. && y<1.) ? e : -1.;
      float sd = inside*w;
      float c = smoothstep(-fwp*2.2, fwp*3.0, sd);
      if (c > cov*.5 && inside > -.6) { float qq = .62*yc + .38*(1.-clamp(e,0.,1.)); if (c >= cov) q = qq; cov = max(cov, c); }
      float dp = length(vec2(x*3.2, (y-.14)*1.6));
      glow += exp(-dp*dp*16.);
      if (y>0. && y<1.) fr += step(0., x) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.5));   /* fringe only on the +x side */
    }
  }
  vec3 B[5] = vec3[5](vec3(.94,1.,1.), vec3(1.,.93,.2), vec3(1.,.52,.02), vec3(.92,.08,.02), vec3(.38,0.,.02));
  float E[5] = float[5](0., .26, .40, .57, .80);
  vec3 pc = B[0];
  for (int i=1;i<5;i++) pc = mix(pc, B[i], smoothstep(E[i]-.08, E[i]+.08, q));
  vec3 blue = mix(vec3(.02,.03,.30), vec3(.05,.16,.95), smoothstep(.05, .26, r));   /* darker navy near the core */
  vec3 col = mix(blue*.85, pc*.62, clamp(cov,0.,1.));               /* dim the body; hot points/fringe stay white */
  col += vec3(.80,.95,1.) * .85*min(glow,1.2);   /* white/pale-cyan bloom on the hot points */
  col += vec3(.20,.70,1.) * .45*min(fr,1.);                         /* chromatic fringe */
  return col;
}
/* v2j petals (build + idle only): ~28/ring, bigger, on crossing spiral arcs (alternate rings sheared opposite ways),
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
      glow += exp(-dp*dp*11.) * (.6 + .6*h3v);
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
    pc *= 1.25*bri;
    blue = mix(vec3(.01,.02,.22), vec3(.05,.17,.98), smoothstep(.06, .30, r));
    blue *= .75 + .25*h21(floor(vec2(a*6., u*2.)));
  } else {                                                  /* idle: nested white / black-purple V stripes */
    float st = smoothstep(.40, .60, abs(fract(q*4.2) - .5)*2.);
    pc = mix(vec3(.10,.03,.16), vec3(.95,.92,1.), st) * (.75 + .3*bri);
    blue = vec3(.06,.02,.10);
  }
  blue *= 1. - .60*dk;                                       /* deep darks hugging each petal */
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += (mode < .5 ? vec3(.80,.95,1.) : vec3(.9,.9,1.)) * 1.25*min(glow,1.2);
  col += vec3(.20,.70,1.) * .45*min(fr,1.);
  col += vec3(.45,.85,1.) * .55*stk*(1.-cov);                /* cyan/white streaks in the gaps */
  return col;
}
#define PCL 1.27
#define IDS 5.5
#define DIPB .24
#define PEX 3.6
#define LGAIN .18
#define LPK 2.24
#define LDEL .12
#define HTR .38
#define GLL .70
vec3 petalsL(vec2 uv, float zoom, float rot, float NP, float mode){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*2.55 - zoom;               /* shorter flames: length ~1.5x width */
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
      float sc = .66 + .62*h1v;                 /* irregular sizes -> irregular blue gaps */
      float x = x0 - float(dx) - (h2v-.5)*.22;
      float w = .64*sc*pow(yc,.55)*sqrt(max(1.-yc*yc,0.));   /* rounded teardrop, blunter point */
      float e = 1. - abs(x)/max(w,1e-3);
      float inside = (y>0. && y<1.) ? e : -1.;
      float sd = inside*w;
      float c = smoothstep(-fwp*2.8, fwp*3.2, sd);       /* blurred edges */
      if (c > cov*.5 && inside > -.6) { float qq = .85*yc + .55*(1.-clamp(e,0.,1.)); if (c >= cov) { q = qq; bri = .72 + .5*h3v; } cov = max(cov, c); }
      float dp = length(vec2(x*2.4/sc, (y-.14)*1.9));
      glow += exp(-dp*dp*16.) * (.6 + .5*h3v);
      if (y>0. && y<1.) { fr += step(0., x) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.5));
                          dk = max(dk, exp(-pow(min(sd,0.)/.05,2.)) * step(sd, 0.)); }
    }
  }
  vec3 pc, blue;
  if (mode < .5){
    vec3 B[6] = vec3[6](vec3(.92,1.,1.), vec3(.70,.95,1.), vec3(1.,.88,.28), vec3(1.,.40,.02), vec3(.80,.07,.02), vec3(.32,0.,.02));
    float E[6] = float[6](0., .22, .32, .42, .68, .88);
    pc = B[0];
    for (int i=1;i<6;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));
    pc *= PCL*bri;
    blue = mix(vec3(.03,.07,.42), vec3(.03,.11,.74), smoothstep(.05, .14, r));
  } else {                                                  /* idle: nested white / black-purple V stripes */
    float st = smoothstep(.40, .60, abs(fract(q*4.2) - .5)*2.);
    pc = mix(vec3(.10,.03,.16), vec3(.95,.92,1.), st) * (.75 + .3*bri);
    blue = vec3(.06,.02,.10);
  }
  blue *= 1. - .12*dk;                                       /* deep darks hugging each petal */
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += vec3(.85,.97,1.) * GLL*min(glow,1.2)*(.3+.7*cov);
  col += vec3(.20,.70,1.) * .30*min(fr,1.);
  col += vec3(.45,.85,1.) * .40*stk*(1.-cov);                /* cyan/white streaks in the gaps */
  return col;
}
#define KSM 3.0
#define KWM .62
vec3 petalsM(vec2 uv, float zoom, float rot, float NP, float mode){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*KSM - zoom;               /* v2m: shorter, wider arrowheads */
  float ring = floor(u);
  float q = 9., cov = 0., glow = 0., fr = 0., dk = 0., bri = 1., stk = 0.;
  float fwp = fwidth(u)*3.0 + .03;
  for (int j=1; j>=0; j--){
    float ii = ring - float(j);
    float sh = mod(ii,2.) < 1. ? .14 : -.14;
    float vv = (a + rot)/TAU*NP + .5*mod(ii,2.) + sh*(u - ii);
    float cx = floor(vv), x0 = fract(vv) - .5;
    if (j==0) stk = exp(-pow((.5-abs(x0))/.035,2.)) * step(.50, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31))) * smoothstep(.0,.35,u-ii)*(1.-smoothstep(.55,1.,u-ii));
    for (int dx=-1; dx<=1; dx++){
      vec2 id = vec2(cx + float(dx), ii);
      float h1v = h21(id), h2v = h21(id+17.3), h3v = h21(id+41.9);
      float sc = .80 + .40*h1v;
      float x = x0 - float(dx) - (h2v-.5)*.30;
      float y = (u - ii - .04 - (h21(id+63.1)-.5)*.16)/.96;   /* radial jitter breaks tidy spirals */
      float yc = clamp(y,0.,1.);
      float w = KWM*sc*pow(yc,.80)*sqrt(max(1.-pow(yc,6.),0.));   /* arrowhead: point at centre, wide base, blunt back */
      float e = 1. - abs(x)/max(w,1e-3);
      float inside = (y>0. && y<1.) ? e : -1.;
      float sd = inside*w;
      float c = smoothstep(-fwp*2.8, fwp*3.2, sd);       /* blurred edges */
      if (c > cov*.5 && inside > -.6) { float qq = .85*yc + .55*(1.-clamp(e,0.,1.)); if (c >= cov) { q = qq; bri = .72 + .5*h3v; } cov = max(cov, c); }
      float dp = length(vec2(x*2.0/sc, (y-.15)*1.9));
      glow += exp(-dp*dp*7.) * (.6 + .5*h3v);
      if (y>0. && y<1.) { fr += step(0., x) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.5));
                          dk = max(dk, exp(-pow(min(sd,0.)/.05,2.)) * step(sd, 0.)); }
    }
  }
  vec3 pc, blue;
  if (mode < .5){
    vec3 B[6] = vec3[6](vec3(.92,1.,1.), vec3(.70,.95,1.), vec3(1.,.88,.28), vec3(1.,.40,.02), vec3(.80,.07,.02), vec3(.32,0.,.02));
    float E[6] = float[6](0., .22, .32, .42, .68, .88);
    pc = B[0];
    for (int i=1;i<6;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));
    pc *= PCL*bri;
    blue = mix(vec3(.03,.06,.36), vec3(.03,.09,.63), smoothstep(.05, .14, r));   /* ~15% darker */
    vec2 nq = vec2(a*3.2, u*1.3); vec2 ni = floor(nq), nf = fract(nq); nf = nf*nf*(3.-2.*nf);
    float vn = mix(mix(h21(ni), h21(ni+vec2(1,0)), nf.x), mix(h21(ni+vec2(0,1)), h21(ni+vec2(1,1)), nf.x), nf.y);
    blue *= (.72 + .56*vn) * gBK;                              /* mottling + f380-395 darkening */
    pc *= mix(1., .35 + .65*smoothstep(.10, .34, r), gIK);     /* only outer flames stay bright when dark */
  } else {                                                  /* idle: nested white / black-purple V stripes */
    float st = smoothstep(.40, .60, abs(fract(q*4.2) - .5)*2.);
    pc = mix(vec3(.10,.03,.16), vec3(.95,.92,1.), st) * (.75 + .3*bri);
    blue = vec3(.06,.02,.10);
  }
  blue *= 1. - .45*dk;                                       /* deep darks hugging each petal */
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += vec3(.85,.97,1.) * GLL*min(glow,1.2)*(.3+.7*cov) * mix(1., .25 + .75*smoothstep(.10, .34, r), gIK);
  col += vec3(.20,.70,1.) * .30*min(fr,1.);
  col += vec3(.45,.85,1.) * .40*stk*(1.-cov) * (.4 + .6*gBK);                /* cyan/white streaks in the gaps */
  return col;
}
#define KWN 0.660
#define KSO 2.40
#define NPO 26.
#define NDN 0.380
float gCY = 0., gPH = 0., gCVa = 0.;
vec3 cycT(float ph){
  vec3 P[8] = vec3[8](vec3(.05,.17,.55), vec3(.09,0.,.14), vec3(.45,.04,.04), vec3(.80,.19,.03), vec3(.93,.49,.16), vec3(.83,.78,.50), vec3(.41,.67,.83), vec3(.05,.17,.55));   /* v2r: palette sampled from the ref corner cycle */
  float f = fract(ph)*7.; int i = int(floor(f)); float k = smoothstep(0.,1.,fract(f));
  return mix(P[i], P[i+1], k);
}
vec3 petalsN(vec2 uv, float zoom, float rot, float NP, float mode){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*KSO - zoom;                /* v2o: ~half the ring density */               /* v2m: shorter, wider arrowheads */
  float ring = floor(u);
  float q = 9., cov = 0., glow = 0., fr = 0., frR = 0., dk = 0., bri = 1., stk = 0., sdB = -9., sdS = -9.;
  float fwp = fwidth(u)*3.0 + .03;
  for (int j=1; j>=-1; j--){                   /* v2n: 3 rings so soft edges/glow never cut at ring seams */
    float ii = ring - float(j);
    float sh = mod(ii,2.) < 1. ? 0.140 : -0.140;   /* v3d: staggered mosaic (half-cell offset kept) */
    float vv = (a + rot)/TAU*NP + .5*mod(ii,2.) + sh*(u - ii);
    float cx = floor(vv), x0 = fract(vv) - .5;
    if (j==0) stk = exp(-pow((.5-abs(x0))/.018,2.)) * step(.70, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31))) * smoothstep(.0,.35,u-ii)*(1.-smoothstep(.55,1.,u-ii));
    for (int dx=-1; dx<=1; dx++){
      vec2 id = vec2(cx + float(dx), ii);
      float h1v = h21(id), h2v = h21(id+17.3), h3v = h21(id+41.9);
      float sc = .80 + .40*h1v;
      float x = x0 - float(dx) - (h2v-.5)*.30;
      float y = (u - ii - .03 - (h21(id+63.1)-.5)*.08)/1.100;   /* v2r: shorter petals -> fat blobs */   /* v2o: petals reach into the next ring -> no radial pockets */   /* stays inside its ring cell: no seams */   /* radial jitter breaks tidy spirals */
      float yc = clamp(y,0.,1.);
      /* v2n SDF: notched chevron = teardrop d1 minus an offset teardrop d2 cut into its back: max(d1,-d2) */
      float w1 = KWN*sc*pow(yc,.80)*sqrt(max(1.-pow(yc,6.),0.));
      float sd1 = min(w1 - abs(x), min(y*.55, (1.-y)*.40));
      float y2 = (y - (1. - NDN))/NDN;                       /* notch apex at ~62% of the length */
      float w2 = KWN*sc*.92*pow(max(y2,0.), .85);
      float sd2 = min(w2 - abs(x), y2*.30);
      float sd = min(sd1, -sd2);                             /* = -max(d1,-d2) in outside-positive terms */
      float e = clamp(sd/max(w1*.6, 1e-3), 0., 1.);
      float c = smoothstep(-fwp*3.00, fwp*4.00, sd);   /* v2r: v2o-like edge, blur comes from round taps */
      if (sd > sdB) { sdS = sdB; sdB = sd; } else if (sd > sdS) sdS = sd;
      if (c > cov*.5 && sd > -.3) { float qq = max(1.10*yc + 0.10*(1.-e) + -0.05, 0.70*(1. - smoothstep(0., 0.30, e)));   /* v2r: hot white/yellow at the inner point, red rim at the edges */ if (c >= cov) { q = qq; bri = .72 + .5*h3v; } cov = max(cov, c); }
      float dp = length(vec2(x*2.0/sc, (y-.15)*1.9));
      glow += exp(-dp*dp*7.) * (.6 + .5*h3v);
      if (y>0. && y<1.) { fr += step(0., x) * exp(-(sd+.004)*(sd+.004)/(fwp*fwp*1.6)); frR += step(x, 0.) * exp(-(sd+.004)*(sd+.004)/(fwp*fwp*1.6));
                          dk = max(dk, exp(-pow(min(sd,0.)/.05,2.)) * step(sd, 0.)); }
    }
  }
  vec3 pc, blue;
  if (mode < .5){
    vec3 B[6] = vec3[6](vec3(1.,1.,.95), vec3(1.,.97,.82), vec3(1.,.82,.05), vec3(1.,.42,0.), vec3(.86,.05,0.), vec3(.34,0.,0.));   /* v2o: fully saturated */
    float E[6] = float[6](0., .09, .26, .44, .72, .92);   /* v2r: v2o ramp */
    pc = B[0];
    for (int i=1;i<6;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));
    pc *= PCL*bri; pc = clamp(mix(vec3(dot(pc,vec3(.299,.587,.114))), pc, 2.20), 0., 1.);   /* v3d: saturation hold vs v2r */
    blue = mix(vec3(.02,.04,.30), vec3(.01,.06,.62), smoothstep(.05, .14, r));   /* deeper royal blue */   /* ~15% darker */
    vec2 nq = vec2(a*3.2, u*1.3); vec2 ni = floor(nq), nf = fract(nq); nf = nf*nf*(3.-2.*nf);
    float vn = mix(mix(h21(ni), h21(ni+vec2(1,0)), nf.x), mix(h21(ni+vec2(0,1)), h21(ni+vec2(1,1)), nf.x), nf.y);
    blue *= (.64 + .74*vn) * gBK; blue = min(blue*mix(vec3(1.), vec3(1.,1.48,1.80), 1. - smoothstep(.70, 1.0, sSweep.y)), vec3(1.));   /* v3d: royal-blue lift (early build only) */                              /* mottling + f380-395 darkening */
    pc *= mix(1., .35 + .65*smoothstep(.10, .34, r), gIK);     /* only outer flames stay bright when dark */
  } else {                                                  /* idle: nested white / black-purple V stripes */
    float st = smoothstep(.40, .60, abs(fract(q*4.2) - .5)*2.);
    pc = mix(vec3(.10,.03,.16), vec3(.95,.92,1.), st) * (.75 + .3*bri);
    blue = vec3(.06,.02,.10);
  }
  blue *= 1. - 0.45*dk;   /* v3d: blurred petal edges fall off through dark, not violet */                                       /* deep darks hugging each petal */
  pc = mix(pc, vec3(.50,.95,1.), 0.00*min(fr,1.));   /* v3d: chromatic cyan edge on one side of each petal (ref) */
  vec3 col = mix(blue*(1. - 1.00*smoothstep(0., 0.30, cov)), pc, clamp(cov,0.,1.));   /* v3d: soft edge falls off through dark */
  col += vec3(1.,.97,.85) * 0.20*min(glow,1.2)*(.3+.7*cov) * mix(1., .25 + .75*smoothstep(.10, .34, r), gIK);   /* v2p: bigger white hot tips */
  col += vec3(.10,.80,1.) * 0.12*min(fr,1.)*(1.-.8*cov) + vec3(1.,.08,.02)*0.00*min(frR,1.)*(1.-.8*cov);   /* thin edge-only fringe */   /* light chromatic smear: cyan one side, red the other */
  float sep = exp(-pow((sdB - sdS)/(fwp*3.2), 2.)) * smoothstep(-fwp*4., fwp, sdS);   /* thin dark streak where neighbours overlap */
  col = mix(col, vec3(.03,.05,.22), .22*sep);   /* v2p: no hard outline strokes */
  col += vec3(.55,.95,1.) * 0.45*stk*(1.-cov) * (.4 + .6*gBK);                /* cyan/white streaks in the gaps */
  gCVa += clamp(cov,0.,1.);
  return col;
}
vec3 petalsSN(vec2 uv, float zoom, float rot, float NP){      /* v3d: v2p smear/softness kept exactly */
  gCVa = 0.;
  vec3 c0 = petalsN(uv, zoom, rot, NP, 0.);
  float cv0 = gCVa; gCVa = 0.;
  vec3 c1 = petalsN(uv, zoom - .06, rot - .02, NP, 0.);
  vec3 c2 = petalsN(uv*.985, zoom, rot, NP, 0.);
  gCVa = cv0*.5 + gCVa*.25;
  return vec3(.72*c0.r + .28*c1.r, .76*c0.g + .14*c1.g + .10*c2.g, .72*c0.b + .28*c2.b);
}
vec3 petalsSM(vec2 uv, float zoom, float rot, float NP){
  vec3 c0 = petalsM(uv, zoom, rot, NP, 0.);
  vec3 c1 = petalsM(uv, zoom - .06, rot - .02, NP, 0.);
  vec3 c2 = petalsM(uv*.985, zoom, rot, NP, 0.);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
vec3 petalsSL(vec2 uv, float zoom, float rot, float NP){
  vec3 c0 = petalsL(uv, zoom, rot, NP, 0.);
  vec3 c1 = petalsL(uv, zoom - .06, rot - .02, NP, 0.);
  vec3 c2 = petalsL(uv*.985, zoom, rot, NP, 0.);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
/* in-shader smear: 3 taps (now, an earlier zoom/rot step, a radial offset) split across channels = motion smear + chromatic offset */
vec3 petalsS(vec2 uv, float zoom, float rot, float NP, float mode){
  vec3 c0 = petalsJ(uv, zoom, rot, NP, mode);
  vec3 c1 = petalsJ(uv, zoom - .07, rot - .025, NP, mode);
  vec3 c2 = petalsJ(uv*.982, zoom, rot, NP, mode);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
/* v2k build petals: short V-chevrons (arrowheads, apex at the centre, V-notched back), length ~1.3x width,
   bright white/cyan apex -> yellow -> orange body, dark red only on the rim; royal-blue gaps with cyan/white streaks. */
#define KS 3.0
#define KW .84
vec3 petalsK(vec2 uv, float zoom, float rot, float NP){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*KS - zoom;
  float ring = floor(u);
  float q = 9., cov = 0., glow = 0., fr = 0., dk = 0., bri = 1., stk = 0., rim = 0.;
  float fwp = fwidth(u)*1.5 + .012;
  for (int j=1; j>=0; j--){
    float ii = ring - float(j);
    float sh = mod(ii,2.) < 1. ? .18 : -.18;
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
      float s2 = (1. - .15*(1.-ax)) - y;                /* inside the V notch at the back when > 0 */
      float sd = min(s1, s2)*.5;                  /* approx signed distance (cell units) */
      sd = (y > -.2 && y < 1.2) ? sd : -1.;
      float c = smoothstep(-fwp*1.6, fwp*2.2, sd);
      if (c > cov*.5 && sd > -.3) {
        float e = clamp(sd/.07, 0., 1.);
        float qq = .80*clamp(y,0.,1.);
        if (c >= cov) { q = qq; rim = 1.-e; bri = .85 + .3*h3v; }
        cov = max(cov, c); }
      float dp = length(vec2(x*3.0/W*.3, (y-.10)*2.6));
      glow += exp(-dp*dp*10.) * (.6 + .5*h3v);
      fr += step(0., x) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.5));
      dk = max(dk, exp(-pow(min(sd,0.)/.035,2.)) * step(sd, 0.));
    }
  }
  vec3 B[5] = vec3[5](vec3(.95,1.,1.), vec3(.70,.96,1.), vec3(1.,.92,.35), vec3(1.,.56,.06), vec3(.95,.27,.03));
  float E[5] = float[5](0., .025, .06, .20, .44);
  vec3 pc = B[0];
  for (int i=1;i<5;i++) pc = mix(pc, B[i], smoothstep(E[i]-.06, E[i]+.06, q));
  pc = mix(pc, vec3(.62,.03,.02), smoothstep(.35, .85, rim));     /* dark red only on the rim */
  pc *= bri*.68;
  vec3 blue = mix(vec3(.01,.02,.22), vec3(.03,.08,.70), smoothstep(.05, .11, r));   /* navy only around the core zone */
  blue *= 1. - .30*dk;
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += vec3(.80,.95,1.) * .85*min(glow,1.2) * (.4 + .6*cov);
  col += vec3(.20,.75,1.) * .30*min(fr,1.);
  col += mix(vec3(.25,.85,1.), vec3(1.), step(.75, h21(vec2(floor(u*3.), floor(a*NP/TAU*1.)+.5)))) * .65*stk*(1.-cov);
  return col;
}
vec3 petalsSK(vec2 uv, float zoom, float rot, float NP){
  vec3 c0 = petalsK(uv, zoom, rot, NP);
  vec3 c1 = petalsK(uv, zoom - .035, rot - .012, NP);
  vec3 c2 = petalsK(uv*.991, zoom, rot, NP);
  return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);
}
/* v2k idle: one continuous op-art lattice of overlapping scale petals (zero gaps), each 7 nested V stripes white/lilac vs
   dark purple; chromatic fringe only toward the outer rim. */
float idleStripe(vec2 q, float zoom, float rot){
  float r = length(q)+1e-5, a = atan(q.y,q.x);
  float u = log(r)*3.2 - zoom;
  float v = (a + rot)/TAU*20.;
  float ring = floor(u);
  float d = -1., st = 0., ca = 1.;
  for (int j=1; j>=0; j--){                       /* painter: outer ring's arches over the inner ring's */
    float ii = ring - float(j);
    float y = (u - ii)/1.45;                      /* v2n: more overlap -> crossing scale lattice */
    float x0 = fract(v + .5*mod(ii,2.)) - .5;
    for (int dx=-1; dx<=1; dx++){
      float x = x0 - float(dx);
      float sa = length(vec2(x*1.30, y));          /* arch: nested arcs around the scale's base */
      float dd = (y>0.) ? 1. - sa : -1.;
      if (dd > d) { d = dd; st = mix(1.25*y + 1.1*abs(x), sa, .5); ca = sa; }   /* curved chevron arches */
    }
  }
  float s = abs(fract(st*IDS) - .5)*2.;
  s *= smoothstep(.025, .06, ca);                 /* dark arch centres (no cyan specks) */          /* v2m: 7-8 curved nested stripes per arch */
  return smoothstep(.30, .70, s) * step(0., d);
}
vec3 idleLattice(vec2 q, float zoom, float rot){
  float rr = length(q);
  float k = .5*(.35 + .65*smoothstep(.20, .30, rr));   /* v2m: half the fringe */    /* chromatic split on all stripe edges, strongest at the rim */
  float sR = idleStripe(q*(1. + .022*k), zoom, rot);
  float sG = idleStripe(q, zoom, rot);
  float sB = idleStripe(q*(1. - .022*k), zoom, rot);
  vec3 lo = vec3(.15,.05,.19), hi = vec3(.82,.77,.85);   /* lilac / grey-white vs dark purple */
  vec3 c = vec3(mix(lo.r,hi.r,sR), mix(lo.g,hi.g,sG), mix(lo.b,hi.b,sB));
  c += k*vec3(.35*(sR-sG), .25*(sG-sB)*0., .45*(sB-sG));   /* red / blue fringing at the rim */
  float y2 = (sR + sB)*.5 - sG; c += k*.25*vec3(1.,.9,.1)*max(y2,0.);
  return clamp(c, 0., 1.);
}
/* v2i build core: soft grey disc + 3 thin blurred hairlines (white, blue, white); outer radius ~.033 (half of v2h's .0665) */
vec4 buildCore(float r){
  float g = .50 + .06*sin(r*400.);
  vec3 c = mix(vec3(.62,.58,.66), vec3(.42,.38,.48), smoothstep(.0,.022,r)) * (g/.5);
  float RR[3] = float[3](.0245, .0280, .0315); vec3 RC[3] = vec3[3](vec3(1.), vec3(.15,.35,1.), vec3(1.));
  for (int i=0;i<3;i++) c = mix(c, RC[i], exp(-pow((r-RR[i])/.0011,2.)));
  return vec4(c, 1. - smoothstep(.0325, .0350, r));
}
/* v2i early build ring (until ~f416): thin cyan, white, orange fading to red, outer ~.056 (1.7x core diameter) */
vec4 buildRing(float r){                 /* v2o: bigger, red outside, cyan/white inner band */
  float d = r - .034;
  vec3 c = mix(vec3(.05,.80,1.), vec3(.90,1.,1.), smoothstep(-.0005, .0030, d));
  c = mix(c, vec3(1.,.55,.06), smoothstep(0.0050, 0.0080, d));   /* v3d: white band ~half */
  c = mix(c, vec3(.92,.10,.02), smoothstep(0.0080, 0.0120, d));
  c = mix(c, vec3(.40,.02,.03), smoothstep(.0160, .0300, d));
  float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(0.0120, 0.0220, d));
  return vec4(c, a);
}
float hoff(float k){ int i=int(mod(k,4.)); return i==0?0.:i==1?.90:i==2?.80:.70; } // halo palette swap chosen so outer fields never land on the white plateau
vec3 halo(vec2 uv, float R, float x0, float span, float core, float tt, float k){
  float r = length(uv);
  if (r < core){ // grey/purple core disc with thin rings
    float rr = r/core;
    vec3 g = mix(vec3(.55,.5,.6), vec3(.25,.2,.32), step(.5,fract(rr*9.+tt*3.)));
    return mix(g, vec3(0.), step(.88,rr));
  }
  if (r < core*1.9){ // 3 thin rings around the grey disc: orange, white, blue, dark
    int ri = int(floor((r-core)/(core*.9)*4.));
    return ri==0 ? vec3(1.,.5,0.) : ri==1 ? vec3(1.) : ri==2 ? vec3(0.,.2,1.) : vec3(.02,0.,.06);
  }
  core *= 1.9;
  float dd = r-core;
  float x = x0 + 1.0*(1.-exp(-dd/(.22*R))) + span*(1.-exp(-dd/R)); // extra compressed cycle hugging the core
  float xq = floor(x*24.+.5)/24.;                     // hard steps only for the thin rings hugging the core
  x = mix(xq, x, smoothstep(.15*R, .3*R, dd));       // outer field: smooth gradient (no posterised contours)
  vec3 c = cycH(gWarp > 0. ? warpX(x + hoff(k)) : x + hoff(k));
  return c;
}
float bayer4(vec2 p){ ivec2 q = ivec2(mod(p,4.)); int m[16] = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[q.y*4+q.x])+.5)/16.; }
vec3 stars(){ vec2 g = floor(gl_FragCoord.xy/2.); return vec3(step(.985, h21(g)) * (.5+.5*sin(t*6.+h21(g+3.)*40.))); }
vec3 disc(vec2 uv, float D, float tt){ // idle-style mandala disc (supersampled) with purple rim line
  float r = length(uv);
  vec2 q = uv*(.30/D);                            // disc rim at r=.30 in petal space
  float rr = length(q);
  vec3 c;
  if (gDiscSat >= .5) c = petals(q, tt*.35, tt*.25, gPal, 24.);   /* dark/restart: unchanged v2i */
  else {
    c = idleLattice(q, tt*.35, tt*.25);                             /* idle: continuous op-art lattice */
    float aq = atan(q.y,q.x);
    vec3 g = vec3(.47,.41,.50) * (.92 + .16*h21(floor(q*260.)));    /* pale mauve centre, ~35% of disc diameter */
    float di = floor(aq/TAU*18. + .25), dh = h21(vec2(di, 3.1)), dh2 = h21(vec2(di, 7.7));
    float ad = (fract(aq/TAU*18. + .25) - .5 - (dh2-.5)*.25)*TAU/18.*rr;   /* 18 dots, jittered size / position */
    float dsz = .0045*(.7 + .6*dh);
    g = mix(g, vec3(.03,.0,.05), 1. - smoothstep(dsz*.6, dsz*1.3, length(vec2(ad, rr-.090-(dh-.5)*.006))*1.5));
    float ad2 = (fract(aq/TAU*56.) - .5)*TAU/56.*rr;                 /* faint dotted circle inside, r ~.050 */
    g = mix(g, vec3(.80,.76,.86), .55*(1. - smoothstep(.0012, .0024, length(vec2(ad2, rr-.050)))));
    float tc = fract((aq + tt*.25)/TAU*20.) - .5, th = h21(vec2(floor((aq + tt*.25)/TAU*20.), 5.));
    float thr = .109 - .013*(1. - abs(tc)*2.)*(.4 + .6*th);           /* innermost arch tips bite into the centre */
    c = mix(g, c, smoothstep(thr - .004, thr + .004, rr));
  }
  if (false){                             // idle: pale lavender interior, saturated petals only toward the rim
    float lum = max(c.r,max(c.g,c.b));
    vec3 pale = mix(vec3(.30,.22,.36), vec3(.92,.88,1.), lum*lum);
    c = mix(pale, c, smoothstep(.12, .26, rr));
  }
  return mix(c, vec3(.35,.1,.6), smoothstep(.006,0.,abs(r-D)));
}
float h1(float n){ return fract(sin(n*91.7+3.1)*43758.5453); }
vec3 buildField(vec2 uv){      /* v3d: petal field + red mix + palette sweep (pass 1, half res) */
  float r = length(uv);
  gCY = smoothstep(.10, .34, sSweep.y); gPH = sSweep.y*1.3 + -0.290;
  float dkr = smoothstep(.70, 1.0, sSweep.y);
  gBK = 1. + -0.030*(1. - smoothstep(.25,.55,sSweep.y)) - 0.030*smoothstep(.45,.7,sSweep.y) - 0.350*dkr; gIK = .20*dkr;
  vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, NPO);
  float L = dot(m, vec3(.3,.5,.2)) / .74;
  vec3 red = vec3(min(1., L*1.45), L*L*.38, L*L*L*.17);
  float rc = mix(1.2, -.1, smoothstep(.4, 1.9, sSweep.y));
  m = mix(m, red, smoothstep(rc-.12, rc+.12, r));
  { vec3 T = cycT(gPH); const vec3 W7 = vec3(.2126,.7152,.0722);
    float lm = dot(m, W7); lm = mix(lm, max(lm, 0.00), gCY*smoothstep(.42, .55, r)); float lT = max(dot(T, W7), .05);
    vec3 rs = T*min(lm/lT, 1./max(T.r, max(T.g, T.b)));
    rs += (lm - dot(rs, W7))*.62;
    rs = mix(rs, T, smoothstep(.42, .55, r));
    float keep = smoothstep(.70, .92, min(m.r, min(m.g, m.b)));
    vec3 fld = mix(m, clamp(rs, 0., 1.), gCY*(.04 + .96*smoothstep(.40, .54, r))*(1.-keep));
    m = mix(fld, m, smoothstep(0.65, 0.97, gCVa)); }
  return m;
}
void main(){
  if (uPass == 1){   /* v3: one 30fps feedback step: zoom-in + rotate + kaleidoscope fold, colour ageing, seed injection */
    vec2 q = (gl_FragCoord.xy*1.0 - .5*res)/res.y; float rq = length(q) + 1e-6, aq = atan(q.y, q.x);
    const float W = TAU/13.0;
    float af = mod(aq - 0.0080, W); af = abs(af - .5*W);            /* fold into one half-wedge (mirror) */
    vec2 ps = (rq/1.0250)*vec2(cos(1.5708 - .5*W + af), sin(1.5708 - .5*W + af));   /* canonical wedge on the long (vertical) axis */
    vec2 tc = (ps*res.y + .5*res)/res;
    vec3 c = texture(uTex, tc).rgb;
    c *= mix(vec3(.993,.955,.915), vec3(1.), 0.85*smoothstep(0.80, 2.50, min(c.g, c.b))) * 0.9930;   /* v3d: white-hot cores age slower */
    float aw = mod(aq, W); aw = abs(aw - .5*W)/(.5*W);                    /* 0..1 across the half-wedge */
    float ph = fract(uT2*2.100);
    float pl = smoothstep(0., .08, ph) * (1. - smoothstep(0.160 - .08, 0.160, ph));
    float pk = floor(uT2*2.100); float zz = mod(pk, 2.) < 1. ? min(aw, 1. - aw) : abs(aw - .5);   /* v3d: alternate pulses offset half a chevron -> staggered rows */                                          /* zigzag ring: V apex at every mirror line -> 26 chevrons */
    float bl = exp(-pow((rq - 0.0750*(1. + 0.800*zz))/0.0080, 2.)) * (0.000 + (1.-0.000)*exp(-pow(zz/0.300, 2.)));
    c += vec3(1., .97, .90) * 1.900 * pl * bl;
    c += vec3(1., .98, .94) * 5.000 * pl * exp(-pow((rq - 0.0750)/(0.900*0.0080), 2.)) * exp(-pow(zz/0.100, 2.));   /* v3d: white-hot tip at each V apex */
    c += vec3(.20, .80, 1.) * 0.250 * pl * exp(-pow((rq - 0.0750*(1. + 0.800*zz) - 1.6*0.0080)/(.6*0.0080), 2.));
    o = vec4(c, 1.); return; }
  if (uPass == 2){ vec2 px = 1./vec2(textureSize(uTex,0)); vec3 acc = vec3(0.); float ws = 0.;   /* v3d: separable gaussian */
    for (int i=-8;i<=8;i++){ float w = exp(-.5*float(i*i)/(uSig*uSig)); acc += w*texture(uTex, (gl_FragCoord.xy + uDir*float(i))*px).rgb; ws += w; }
    o = vec4(acc/ws,1.); return; }
  vec2 uv = (gl_FragCoord.xy - .5*res)/res.y;   // height units; frame is 9:16
  float tt = t, r = length(uv);
  vec3 col;
  float k = uBeat.x, age = uBeat.y;
  float core = .035;
  if (sFlash.x > 0.){                               // FLASH: flat frames, +0 white, +1 black, +2 white
    col = (floor(sFlash.y*60.+.5)==1.) ? vec3(0.) : vec3(.886,.941,.976); o=vec4(col,1.); return;
  }
  if (sIdle.x > 0.){                                // IDLE: disc on starfield
    float D = .195 + .008*sin(tt*4.);
    col = r < D+.008 ? disc(uv, D, tt) : stars();
  } else if (sMid.x > 0.){                          // MID: v2c beat kicks over the moving mandala
    float zoomJ = 1. + 1.4*exp(-age/5.);
    float Rs[4] = float[4](.11,.145,.21,.09);
    float sp[4] = float[4](1.10,.95,.80,1.29);
    if (age < 4.){
      int i = int(age);
      col = halo(uv, Rs[i], .0, sp[i], core, tt, k);
      float ed = mod(k,4.)!=0. ? 0. : i==1 ? .85 : i==2 ? .45 : 0.;
      col *= 1. - ed*smoothstep(.22,.5,abs(uv.y));
    } else {
      float R = .145*exp(-(age-4.)/6.);
      vec3 h = halo(uv, R, .0, 1.0, core*exp(-(age-4.)/10.), tt, k);
      float w = smoothstep(4.,10.,age);
      float inHalo = (1.-smoothstep(R*2.2, R*3.2, r)) * (1.-smoothstep(12.,17.,age));
      vec3 m = petals(uv/zoomJ, tt*.9, tt*.3*(mod(k,2.)<1.?1.:-1.), boff(k), mod(k,2.)<1. ? 24. : 20.);
      col = max(mix(m*w, h, inHalo*(1.-.6*w)), h*inHalo);
    }
  } else {
    // FIELD: one radial field whose palette scrolls inward; each state adds its own phase so the sum is continuous
    float n30s = floor(sStrobe.y*30. + .5);                      // strobe steps on 30 Hz frames ...
    float sub  = fract(sStrobe.y*30. + .5);                      // ... plus a half-step at 60 Hz: no held/duplicated frames
    float ySw = sSweep.y - (sSweep.x > 0. ? LDEL*smoothstep(1.55, 2.0, sSweep.y) : 0.);   /* v2m: late-halo curve delayed (dip ~f420, punch to f430) */
    float prog = pow(clamp((ySw - 1.0)/1.367, 0., 1.), PEX); // ref: red field ~f420, white ~f428, cyan at the kick
    float ph = (sSweep.y > 0. ? -.14 + .80*prog : 0.)         // sweep: ONE ordered pass blue>purple>red>orange>yellow>white>cyan
             + 5.45*(n30s + .5*step(.5,sub))/30.                 // strobe: ~5.5 frames per cycle at 30 fps
             + 5.45*floor(sDark.y*30.+.5)/30.                    // dark: palette keeps stepping (on the disc)
             + 4.0*floor(sRestart.y*30.+.5)/30.;                  // restart: softer stepping (~4 cycles/s)
    float R = .03, gain = 1.;
    if (sSwell.x > 0.) R = max(mix(.0, .14, sqrt(prog)), .065*smoothstep(.15, 1.0, sSweep.y));              // swell: halo grows out of nothing after ~30 bright frames
    if (sStrobe.x > 0.){                                         // strobe: white radius jumps per frame, sometimes gone
      float j = h1(n30s*2. + step(.5,sub));
      R = j < .18 ? .015 : .075*mix(.35, 1.6, j);               // some frames: white band collapses to the core (whiteR -> 0)
      gWarp = 1.;
    }
    if (sDark.x > 0. || sRestart.x > 0.){                        // DARK / RESTART: disc whose palette cycles (restart: smoother), field fades to starfield
      gPal = ph; gDiscSat = 1.;
      float D = .24 + .008*sin(tt*5.) + .012*sRestart.x*sin(tt*23.);  // restart: extra pulse for motion   // matches the ref disc's on-screen size
      float fieldW = sRestart.x > 0. ? 0. : 1. - smoothstep(.05, .2, sDark.y);          // ref f516-521: coloured field + black ring, then stars
      vec3 bg = mix(stars(), halo(uv, .12, -ph, 1., core, tt, 0.), fieldW);
      bg *= smoothstep(D*1.15, D*1.35, r);                       // black ring around the disc
      vec3 dc = disc(uv, D, tt);
      float fam = mod(floor((sDark.y + sRestart.y)*30. + .5), 3.);  // one colour family per 30 Hz frame
      float lum = max(dc.r, max(dc.g, dc.b));
      vec3 fc = fam < .5 ? mix(vec3(0.,.15,1.), vec3(1.), lum*lum) : fam < 1.5 ? mix(vec3(.7,.12,0.), vec3(1.,.92,.45), lum*lum) : mix(vec3(.12,0.,.04), vec3(1.,.25,.05), lum);
      dc = mix(dc, fc, smoothstep(.30*D, .50*D, r));               // pale mauve centre stays
      col = r < D+.008 ? dc : bg;
    } else {
      bool isBuild = sSweep.x > 0. && sStrobe.x <= 0. && sRestart.x <= 0.;
      if (!isBuild) col = halo(uv, R, -ph, 1.0, core, tt, 0.) * gain;   /* strobe/other: unchanged v2h path */
      else {                                                         /* v2i build path only */
        float cB = .0175;                                            /* halved core -> halo field starts at .033 */
        float tw = smoothstep(1.80, 1.95, sSweep.y);                 /* ~f414-f418: halo takes over as before */
        vec3 hl = halo(uv, R, -ph, 1.0, cB, tt, 0.) * gain * (1. - LGAIN*exp(-pow((sSweep.y - LPK)/.07, 2.)) - .20*exp(-pow((sSweep.y - 2.33)/.045, 2.)));   /* late-halo brightness trim around f425 */
        float fade = 1. - smoothstep(1.55, 2.05, sSweep.y);
        float wLate = fade*smoothstep(max(R*2.0, .036), max(R*3.2, .044) + .001, r);
        float ringA = smoothstep(.60, .80, sSweep.y);           /* ring only from ~f380 */
        gCY = smoothstep(.10, .34, sSweep.y); gPH = sSweep.y*1.3 + -0.290;   /* v2r: f370/f390 field lands on blue/purple (ref corners dark purple there) */   /* v2p: ~1.3 cycles/s from ~f372 */
        float zr = mix(r, pow(pow(abs(uv.x),4.) + pow(abs(uv.y),4.), .25)*1.02, .92*ringA);   /* v2p: squarer (L4) dark zone */
        float wEarly0 = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr);   /* petals pushed out to ~2x core radius+ */   /* dark gap before the petals */   /* clear dark-navy zone round the core */
        float wgt = 0.;
        float dkr = smoothstep(.70, 1.0, sSweep.y);   /* v2o: darkening starts earlier (f380 ~17% blue) */                 /* f380 -> f390 darkening ... */
        gBK = 1. + -0.030*(1. - smoothstep(.25,.55,sSweep.y)) - 0.030*smoothstep(.45,.7,sSweep.y) - 0.350*dkr; gIK = .20*dkr;   /* v2p: navy floor darkens earlier -> blue ~25/17/9 */   /* v2n: lifted navy floor */
        vec2 tcf = gl_FragCoord.xy/res, dro = normalize(uv + 1e-6)*2.5/res;   /* v3: feedback flame over royal blue */
        vec3 F = 1. - exp(-texture(uTex, tcf).rgb*1.600);
        float al = smoothstep(0.450, 0.700, max(F.r, max(F.g, F.b)));   /* v3d: alpha from peak channel so red outer flames stay solid */
        float alI = smoothstep(0.450, 0.700, max(max(1. - exp(-texture(uTex, tcf - dro).r*1.600), 1. - exp(-texture(uTex, tcf - dro).g*1.600)), 1. - exp(-texture(uTex, tcf - dro).b*1.600)));
        vec3 bl0 = vec3(.06,.08,.60); vec2 nq = vec2(atan(uv.y,uv.x)*3.2, log(r+1e-4)*3.); vec2 ni = floor(nq), nf = fract(nq); nf = nf*nf*(3.-2.*nf);
        float vn = mix(mix(h21(ni), h21(ni+vec2(1,0)), nf.x), mix(h21(ni+vec2(0,1)), h21(ni+vec2(1,1)), nf.x), nf.y);
        float lF = dot(F, vec3(.3,.5,.2)); vec3 Fs = clamp(mix(vec3(lF), F, 1.50), 0., 1.);   /* v3d: flame saturation hold (white tips stay cream) */
        float alS = smoothstep(.5*0.450, 0.450, lF);
        vec3 m = mix(bl0*(.80 + .40*vn)*gBK*(1. - 0.20*alS), Fs, al);   /* v3d: flame edges fall off through dark, gaps stay royal blue */
        m += vec3(.45, .90, 1.)*0.350*max(alI - al, 0.)*(1. - al);
        float wEarly = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr + .05*ringA*(dot(m, vec3(.3,.5,.2)) - .30));
        wgt = mix(wEarly, wLate, tw);
        vec4 rg = buildRing(r);
        rg.a *= ringA;
        vec3 early = mix((vec3(.03,.09,.44) + 0.30*m)*mix(1., .44, ringA), m, wEarly);   /* v3d: dim petal ghosts in the navy zone */   /* v2p: bluer navy, not black */   /* dark navy zone at f390 */   /* dim royal-blue zone, faint petal ghosts, soft edge */
        early = mix(early, rg.rgb, rg.a*(1.-wEarly));
        vec3 late = mix(hl, m, wLate);
        col = mix(early, late, tw);
        { float yy = sSweep.y;        /* v2p: luma shaping through the sweep (f370 .33 .. f416 1.87) */
          float lg = yy < .67 ? mix(0.11, 0.05, smoothstep(.33,.67,yy)) : yy < 1.0 ? mix(0.05, 0.34, smoothstep(.67,1.,yy)) : yy < 1.33 ? mix(0.34, 0.2, smoothstep(1.,1.33,yy)) : yy < 1.53 ? mix(0.2, 0.12, smoothstep(1.33,1.53,yy)) : yy < 1.8 ? mix(0.12, 0.07, smoothstep(1.53,1.8,yy)) : 0.07*(1. - smoothstep(1.83,1.97,yy));
          col *= 1. + lg*(1.-tw); }
        col *= 1. + DIPB*exp(-pow((sSweep.y - 1.97)/.075, 2.)) + .58*exp(-pow((sSweep.y - 2.083)/.033, 2.)) + .22*exp(-pow((sSweep.y - 1.48)/.15, 2.)) - .03*exp(-pow((sSweep.y - 1.83)/.07, 2.)) + 0.160*exp(-pow((sSweep.y - 2.0)/.035, 2.)) + -0.220*exp(-pow((sSweep.y - 1.740)/0.100, 2.));   /* v3d: f411-417 lift */   /* v2p: trim f413-416 */   /* v2o: lift f422-f423 */   /* v2n: shallower f417-f421 dip */
        vec4 bc = buildCore(r);
        col = mix(col, bc.rgb, bc.a);
      }
    }
  }
  col += (bayer4(gl_FragCoord.xy) - .5)/255.;
  o = vec4(clamp(col,0.,1.),1.);
}`;
// ---- drivers -------------------------------------------------------------------------------------------------------
const ST = ['idle','mid','sweep','swell','strobe','dark','restart','flash'];
// 10 s loop retimed to punch3.mp4: build f360-430, strobe f431-517, dark f518-535, restart f536+ (kick f431 <-> 4.3 s)
export function DEFAULT_DRIVER(t){
  const L=10, tl=((t%L)+L)%L, S={}; for(const k of ST) S[k]=[0,0];
  const TB=1.9333, TK=4.3, TH=7.2, TD=7.8, FL=9.5;
  const beatT=tl-1.0, k=Math.floor(beatT/0.5), age=Math.round((beatT-k*0.5)*60);
  if (tl<1.0) S.idle=[1,tl];
  else if (tl<TB) S.mid=[1,tl-1.0];
  else if (tl<TK){ const b=(tl-TB)/(TK-TB); S.sweep=[1,tl-TB]; S.swell=[b*b,tl-TB]; }
  else { S.sweep=[0,TK-TB];                                       // finished states hold their local time so phases stay continuous
    if (tl<TH) S.strobe=[1,tl-TK];
    else { S.strobe=[0,TH-TK];
      if (tl<TD) S.dark=[1,tl-TH];
      else { S.dark=[0,TD-TH]; S.restart=[Math.min(1,(tl-TD)/0.8),tl-TD]; } } }
  if (tl>=FL && tl<FL+3/60) S.flash=[1,tl-FL];                    // flat flash only at the end of restart (outside ref window)
  return {...S, beat:[k,age]};
}
let DRIVER = DEFAULT_DRIVER;
export function setDriver(fn){ DRIVER = fn || DEFAULT_DRIVER; }
export function start(canvas){
  const gl = canvas.getContext('webgl2',{preserveDrawingBuffer:true, antialias:false});
  const sh=(ty,src)=>{const s=gl.createShader(ty);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;};
  const pr=gl.createProgram(); gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS)); gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS)); gl.linkProgram(pr);
  if(!gl.getProgramParameter(pr,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr));
  gl.useProgram(pr);
  const b=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,b); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const loc=gl.getAttribLocation(pr,'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
  const U={res:gl.getUniformLocation(pr,'res'),t:gl.getUniformLocation(pr,'t'),fr:gl.getUniformLocation(pr,'fr'),beat:gl.getUniformLocation(pr,'uBeat')};
  const SU={}; for(const k of ST) SU[k]=gl.getUniformLocation(pr,'s'+k[0].toUpperCase()+k.slice(1));
  const UP={pass:gl.getUniformLocation(pr,'uPass'),tex:gl.getUniformLocation(pr,'uTex'),dir:gl.getUniformLocation(pr,'uDir'),sig:gl.getUniformLocation(pr,'uSig'),chr:gl.getUniformLocation(pr,'uChr'),t2:gl.getUniformLocation(pr,'uT2')};
  const NST=90; const FLT=!!gl.getExtension('EXT_color_buffer_float');
  const SIG=5.000, CHR=2.000;   // px at 1080-wide output scale
  let FB=null, FW=0, FH=0;
  function mkFB(w,h){ const tx=gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D,tx); if(FLT) gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,w,h,0,gl.RGBA,gl.HALF_FLOAT,null); else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    const f=gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER,f); gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tx,0); return {tx,f}; }
  function ensureFB(){ const w=Math.max(1,Math.round(canvas.width/1.0)), h=Math.max(1,Math.round(canvas.height/1.0)); if(FB&&FW===w&&FH===h) return; FW=w; FH=h; FB=[mkFB(w,h),mkFB(w,h)]; gl.bindFramebuffer(gl.FRAMEBUFFER,null); }
  gl.uniform1i(UP.tex,0); gl.activeTexture(gl.TEXTURE0);
  function render(t){
    const fr=Math.round(t*FPS); const tq=fr/FPS;   // quantise to frames: fully deterministic
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.uniform2f(U.res,canvas.width,canvas.height); gl.uniform1f(U.t,tq); gl.uniform1f(U.fr,fr);
    const D=DRIVER(tq); for(const k of ST){ const v=D[k]||[0,0]; gl.uniform2f(SU[k],v[0],v[1]); } gl.uniform2f(U.beat,(D.beat||[0,0])[0],(D.beat||[0,0])[1]);
    window.__state=D;
    const on=k=>(D[k]||[0,0])[0]>0;
    const isBuild=!on('flash')&&!on('idle')&&!on('mid')&&!on('dark')&&!on('restart')&&on('sweep')&&!on('strobe');
    if(isBuild){   // v3: deterministic feedback pre-roll: NST steps at 30fps ending at tq, from a cleared buffer
      ensureFB(); gl.viewport(0,0,FW,FH);
      gl.bindTexture(gl.TEXTURE_2D,null); gl.bindFramebuffer(gl.FRAMEBUFFER,FB[0].f); gl.clearColor(0,0,0,1); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform1i(UP.pass,1); let src=0;
      for(let k=NST-1;k>=0;k--){ const dst=1-src; gl.bindTexture(gl.TEXTURE_2D,null); gl.bindFramebuffer(gl.FRAMEBUFFER,FB[dst].f); gl.bindTexture(gl.TEXTURE_2D,FB[src].tx); gl.uniform1f(UP.t2,tq-k/30); gl.drawArrays(gl.TRIANGLES,0,3); src=dst; }
      gl.bindFramebuffer(gl.FRAMEBUFFER,null); gl.viewport(0,0,canvas.width,canvas.height); gl.bindTexture(gl.TEXTURE_2D,FB[src].tx);
      gl.uniform1i(UP.pass,3);
    } else gl.uniform1i(UP.pass,0);
    gl.drawArrays(gl.TRIANGLES,0,3); gl.finish();
    return fr;
  }
  let manual=false, t0=null;
  window.__drive=(fn)=>setDriver(fn); window.__setDriver=window.__drive;
  window.__setTime=(t)=>{manual=true; return render(t);};
  window.__frame=(n)=>{manual=true; return render(n/FPS);};
  const now=()=> (window.__vt!=null&&window.__vt>0)?window.__vt:performance.now();
  (function loop(){ if(!manual){ if(t0==null)t0=now(); render((now()-t0)/1000); } requestAnimationFrame(loop); })();
  window.__ready=true;
  return {render};
}
