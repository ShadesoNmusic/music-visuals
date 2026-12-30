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
uniform vec2 sIdle, sMid, sSweep, sSwell, sStrobe, sDark, sRestart, sFlash, uBeat; // (intensity, local time); uBeat=(k, age frames)
uniform vec4 uBsA, uBsB, uBsC, uBsD, uBsE, uBsF;   /* burning-sky-v1 audio driver */
uniform float uBsOn;
uniform float uBsG;   /* burning-sky-v4: cumulative forward travel depth (log-radius units) */
uniform vec4 uBsH;    /* stage 2: drop palette weights (blue-gold, crimson-ember, cyan-violet, orange-indigo) */
uniform float uBsI;   /* stage 2: beat-stepped lotus rotation (radians, +20 deg per beat) */
uniform vec2 uBsJ;    /* stage 2b: bend offset of the vanishing point (short-side units; +x right, +y up) */
uniform float uBsK;   /* stage 2b: verse CCW spin angle (radians, screen CCW) */
uniform float uBsL;   /* stage 2d: camera roll / banking into turns (radians) */
uniform int uBsIters;  /* adaptive tube-solve iteration limit */
uniform vec4 uBsKey;   /* key light and half vector, computed once per frame */
uniform vec4 uBsP0;    /* stage 2g2: aperture (active, radius, dimIn, nextTension) */
uniform vec4 uBsP1;    /* stage 2g2: rim colour (r,g,b) and next wIO */
uniform vec4 uBsP2;    /* stage 2g2: next scene weights (wV, wB, wD, wK) */
uniform vec4 uBsP3;    /* stage 2g2: next drop palette weights (p0, p1, p2, p3) */
uniform vec4 uBsM;
uniform vec4 uYt0P0, uYt0P1, uYt0C0, uYt0C1, uYt0C2;
uniform vec4 uYt1P0, uYt1P1, uYt1C0, uYt1C1, uYt1C2;     /* stage 3a: (chrome, nextChrome, gateU, chromeTravel) */
uniform vec4 uLight13;   /* pass 13b: fast lighting envelopes (kick 75 ms, snare 50 ms, hat 50 ms), enabled */
uniform vec4 uBsN;     /* stage 3a pass 7: (chromeVar, nextChromeVar, lookStyle, nextStyle) */
float gTravel = 0.;
float gChromeTravel = 0.;   // pass 5: chrome-only travel, floored at the reference speed
float gFN = 1., gEA = 0.; float gLate = 0.; float gHB = 0.;   /* v5s: per-phase halo/background (+ glow on bright phases, - darkening on dark phases), 7.2 s on only */   /* v5s: lattice fineness / early-look amount */
vec3 gSEC = vec3(.62,.96,1.); float gSEW = 0.070; vec3 gINT = vec3(0.); float gITa = 0., gWCa = 0.550, gLD = 0.;   /* v5s: interior tint / white-core amount */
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
    float sh = mod(ii,2.) < 1. ? 0.140 : -0.140;
    float vv = (a + rot*(mod(ii,2.) < 1. ? 1. : -1.) + 0.000*sSweep.y*(mod(ii,2.) < 1. ? 1. : -1.))/TAU*NP + .5*mod(ii,2.) + sh*(u - ii);   /* v5s: two counter-rotating crossing spiral families */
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
#define KWN 0.760
#define KSO 2.400
#define NPO 26.
#define NDN 0.300
float gCY = 0., gPH = 0., gCVa = 0., gBF = 0., gSDa = 0., gSDn = 0., gTL = 0., gWV = 0., gPRa = 0.;
vec3 cycT(float ph){
  vec3 P[8] = vec3[8](vec3(.05,.17,.55), vec3(.09,0.,.14), vec3(.45,.04,.04), vec3(.80,.19,.03), vec3(.93,.49,.16), vec3(.83,.78,.50), vec3(.41,.67,.83), vec3(.05,.17,.55));   /* v5s: palette sampled from the ref corner cycle */
  float f = fract(ph)*7.; int i = int(floor(f)); float k = smoothstep(0.,1.,fract(f));
  return mix(P[i], P[i+1], k);
}
vec3 petalsN(vec2 uv, float zoom, float rot, float NP, float mode){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*KSO - zoom;                /* v2o: ~half the ring density */               /* v2m: shorter, wider arrowheads */
  float ring = floor(u);
  float q = 9., cov = 0., glow = 0., fr = 0., frR = 0., dk = 0., bri = 1., stk = 0., sdB = -9., sdS = -9.;
  float fwp = fwidth(u)*3.0 + .03;
  /* v5s: v4d cell; at f370 the warm part is an open one-sided V (outer edges only, tapering arms) cupping a royal-blue wedge; f390 = v4d */
  float uL = (0.400 > .001 ? (pow((r + 0.0000)/0.250, 0.400) - 1.)/0.400 + log(0.250) : log(r + 0.0000))*mix(2.360, mix(2.000, 1.400, smoothstep(0.300, 1.400, sSweep.y)), gBF)*(1. - 0.090*gIK/.05)*gFN*(1. + 0.300*gWV*(1. - gLD)*(1. - smoothstep(.15, .45, r))) - zoom;   /* v5s: finer centre weave 0-2 s */   /* v5s: flatter radial growth */
  float vA = (a + rot)/TAU*mix(26.00, mix(32.000, 24.000, smoothstep(0.300, 1.400, sSweep.y)), gBF)*gFN*(1. + 0.300*gWV*(1. - gLD));   /* v5s: weave factor held constant through 0-2 s (a gEA-ramped factor slid the cells -> extra MAD) */   /* v5s: finer centre weave 0-2 s */   /* v5s: fewer, longer build petals */
  float pp = vA + 0.860*uL, mm = vA - 0.860*uL;
  { float cv = 0.070*gLD*gLate; float pp0 = pp; pp += cv*sin(mm*6.2832); mm += cv*sin(pp0*6.2832); }   /* v5s: curved (scale-like) late cells */
  vec2 id = vec2(floor(pp), floor(mm));
  float dp = fract(pp) - .5, dm = fract(mm) - .5;
  float lu = .5*(dp - dm), lv = .5*(dp + dm);
  float h1v = h21(id), h2v = h21(id+17.3), h3v = h21(id+41.9);
  float jk = mix(gIK/.05*(1. - 1.000), 0.450, gBF);   /* v5s: f390 uses the open one-sided V too */
  float hw = .5 - 0.000;
  float sd = hw - (abs(lu) + abs(lv));
  gSDa += sd; gSDn += 1.; gPRa += mod(id.x + id.y, 2.);
  float fw = fwidth(uL)*0.860*2.00 + .004;
  float cellC = smoothstep(-fw, fw, sd);
  float rcore = smoothstep(0.050, 0.150, r);
  float cb = 0.160 + 0.000*smoothstep(.15, .50, r) + -0.100*jk + 0.100*(1. - rcore) + (h1v - .5)*0.080*(1. + jk);
  float w370 = 0.375*(1. + 0.38*gIK/.05)*(1. - 0.550*pow(abs(lv)/hw, 1.40)) - 0.100*(1. - rcore) - (h1v - .5)*0.080;   /* fat at the tip, tapering arms */
  float wW = mix(w370, hw - cb, jk);
  float cbE = hw - wW;
  float wv = lu + abs(lv) - cbE;                          /* = v4d split at f390 */
  cov = smoothstep(-fw*(1. + 1.50*(1. - jk)), fw, wv) * cellC;
  bri = (1. - 0.900*(1. - smoothstep(0., 0.160*(1. + 0.50*gIK/.05), sd))*(1. - jk))*(.85 + .3*h3v)*(1. + (h2v - .5)*.30*jk) * mix(1., mix(0.550, 1., rcore), 1. - gIK/.05);   /* dimmer core cells at f370 */
  float da = wv / max(wW, .05);   /* depth across the chevron: 0 at the blue/warm split, 1 at the outer edge */
  float tipS = 0.080*(1. + (h2v - .5)*.30*jk + 0.200*jk + 0.000*(1. - jk)) * mix(exp(-pow(lv/0.200, 2.)), 1., jk);   /* white only near the V tip at f370 */
  q = da < tipS ? .05*da/tipS : mix(0.250, 1.150 - 0.100*jk, pow(clamp((da - tipS)/max(1. - tipS, .05), 0., 1.), 1.80));
  { float od = hw - (lu + abs(lv));                     /* f370: colour runs along the arm from the outer tip */
    float ta = abs(lv)/hw;
    float tw0 = 0.115*(1. - 0.90*gIK/.05)*exp(-pow(ta/0.200, 2.)) + 0.000;   /* v5s: colour runs ACROSS the arm (ref): white/yellow on the inner edge near the vertex, orange, red, dark at the outer edge */
    float q370 = da < tw0 ? .05*da/tw0 : mix(0.185, 0.950, pow(clamp((da - tw0)/max(1. - tw0, .05), 0., 1.), 1.00));
    float tb = ta; q370 -= 0.000 + 0.045*gIK/.05;   /* v5s: ramp shift (f390 toward yellow) */
    q370 = max(q370, 0.000*(1. - smoothstep(0., 0.050, od))*smoothstep(0.130*.5, 0.130*1.5, ta));   /* thin red rim on the outside of the arms */
    q370 += 0.300*smoothstep(0.550, 1., tb);                                    /* arm ends darken to deep red/purple */
    q = mix(q370, q, jk); }
  float rimd = min(sd, wv);
  q = max(q, 0.000*(1. - smoothstep(0., 0.030, rimd))*smoothstep(tipS, tipS + .15, da));
  float dpg = length(vec2(lv*4.00, (lu - mix(cbE + 0.050, cbE + .06, jk))*4.00));
  glow = exp(-dpg*dpg*20.00*1.50) * (.6 + .5*h3v) * cellC * mix(0.800, 0.000, gIK/.05);   /* v5s: softer smaller white blob */
  stk = 0.800*exp(-pow((wv + 0.0100)/0.0300, 2.))*step(wv, 0.)*exp(-pow(lv/0.120, 2.))*cellC
      + 1.800*exp(-pow(abs(wv)/(0.040*mix(2.30, 1.20, gIK/.05)), 2.))*step(wv, 0.)*exp(-pow(lv/(0.100*2.60), 2.))*cellC;   /* v5s: wider soft cyan halo on the blue side of the tip */   /* cyan fringe only next to the white tip */
  dk = exp(-pow(sd/0.030, 2.));
  sdB = 1.; sdS = -9.;
  vec3 pc, blue;
  if (mode < .5){
    vec3 B[6] = vec3[6](vec3(1.,1.,.95), vec3(1.,.97,.82), vec3(1.,.82,.05), vec3(1.,0.340,0.), vec3(.86,.05,0.), vec3(.50,.04,.42));   /* v5s: rim fades red -> purple into the blue */   /* v2o: fully saturated */
    float E[6] = float[6](0., .09, .22, .335, .545, .87);   /* v5s: v2o ramp */
    pc = B[0];
    for (int i=1;i<6;i++) { float Ei = E[i] + (i<=2 ? 0.000 : i==3 ? -0.055 : -0.010)*gIK/.05; pc = mix(pc, B[i], smoothstep(Ei-0.015, Ei+0.015, q)); }   /* v5s: stepped ramp */
    pc = mix(vec3(dot(pc, vec3(.2126,.7152,.0722))), pc, 1.070);   /* v5s: sat pre-lift */
    pc *= PCL*bri*mix(1., 0.580, smoothstep(.05, .25, q))*(1. - 0.150*gIK/.05);   /* v5s: cell brightness, white tips kept */
    blue = mix(vec3(.02,.04,.30), vec3(.01,.06,.62), smoothstep(.05, .14, r));   /* deeper royal blue */   /* ~15% darker */
    vec2 nq = vec2(a*3.2, u*1.3); vec2 ni = floor(nq), nf = fract(nq); nf = nf*nf*(3.-2.*nf);
    float vn = mix(mix(h21(ni), h21(ni+vec2(1,0)), nf.x), mix(h21(ni+vec2(0,1)), h21(ni+vec2(1,1)), nf.x), nf.y);
    blue *= (.64 + .74*vn) * gBK * 0.800 * 1.000;   /* v5s: lighter blue field */   /* v5s: deeper royal-blue halves */                              /* mottling + f380-395 darkening */
    pc *= mix(1., .35 + .65*smoothstep(.10, .34, r), gIK);     /* only outer flames stay bright when dark */
  } else {                                                  /* idle: nested white / black-purple V stripes */
    float st = smoothstep(.40, .60, abs(fract(q*4.2) - .5)*2.);
    pc = mix(vec3(.10,.03,.16), vec3(.95,.92,1.), st) * (.75 + .3*bri);
    blue = vec3(.06,.02,.10);
  }
  blue *= 1. - .45*dk;                                       /* deep darks hugging each petal */
  blue = mix(blue, clamp(blue*mix(1.3, 1.25, gLD) + mix(vec3(.0,.04,.2), vec3(.0,.03,.12), gLD), 0., 1.), gEA);
  blue *= 1. - (gEA > 0. ? 0.200*(1. - pow(gEA, 0.450)) : 0.)*(1. - gLD);   /* v5s: darker blue gaps toward 1-2 s */
  blue = mix(blue, vec3(.02,.02,.16)*(.5 + h2v), (gEA > 0. ? min(1., pow(gEA, 0.450)*3.000) : 0.)*(1. - gLD)*1.000*smoothstep(0.550, 0.550 + .06, h1v));   /* v5s: a few black-red cells in the blue gaps */   /* v5s: lighter blue field early */
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += vec3(1.,.97,.85) * 0.50*min(glow,1.2)*(.3+.7*cov) * mix(1., .25 + .75*smoothstep(.10, .34, r), gIK);   /* v2p: bigger white hot tips */
  col += vec3(.10,.80,1.) * 0.12*min(fr,1.)*(1.-.8*cov) + vec3(1.,.08,.02)*0.00*min(frR,1.)*(1.-.8*cov);   /* thin edge-only fringe */   /* light chromatic smear: cyan one side, red the other */
  float sep = exp(-pow((sdB - sdS)/(fwp*3.2), 2.)) * smoothstep(-fwp*4., fwp, sdS);   /* thin dark streak where neighbours overlap */
  col = mix(col, vec3(.03,.05,.22), .22*sep);   /* v2p: no hard outline strokes */
  col = mix(col, vec3(.40,.92,1.)*(.55 + .45*gBK), clamp(stk, 0., 1.)*(1.-cov));   /* v5s: cyan band on the blue side of the chevron + tip streaks */                /* cyan/white streaks in the gaps */
  col *= mix(1., 0.550, gLD*smoothstep(gSEW*1.000, gSEW*3.000, sd));   /* v5s: dark cell centres (7-10 s) */
  col = mix(col, gINT*(.30 + .95*dot(col, vec3(.2126,.7152,.0722))), gITa*gEA*(gLD*gLate > .5 ? smoothstep(gSEW*1.000, gSEW*3.000, sd) : 1.));   /* v5s: cell interiors take the complement of the seam colour */
  col = mix(col, gSEC, (gEA > 0. ? pow(gEA, 0.400) : 0.)*exp(-pow(sd/(gSEW*mix(1.600, 1.000, smoothstep(0.450, 0.600, gEA))), 2.))*1.000);   /* v5s: v4p outline width in 0-1 s, v4r's wider one in 1-2 s */   /* v5s: wider early cyan outline */
  col = mix(col, vec3(1.), (gEA > 0. ? pow(gEA, 0.400) : 0.)*exp(-pow(sd/(gSEW*0.450), 2.))*gWCa);   /* v5s: white core on the cyan outline */   /* v5s: white/cyan seams along the crossing bands */
  col = mix(col, col*0.350 + vec3(.55,.52,.68), gEA*(1. - smoothstep(.03, .22, r))*0.000);   /* v5s: pale lilac wash round the core */
  col = mix(col, vec3(1.,.62,.12)*(.45 + .9*dot(col, vec3(.2126,.7152,.0722))), gEA*gEA*smoothstep(.28, .56, r)*0.120);   /* v5s: warm corner plateau at t=0 */
  col = mix(col, col*col*(3. - 2.*col), gEA*mix(1.300, 1.000, gLD));   /* v5s: contrast */
  if (gEA > 0.) col.g = min(1., col.g + (gEA > 0. ? min(1., pow(gEA, 0.450)*2.000) : 0.)*(1. - gLD)*0.360*max(col.r - col.g - 0.100, 0.)*(1. - col.b));   /* v5s: red cells -> orange (ref has more orange/yellow, less red) */
  if (gEA > 0.) col = mix(col, vec3(dot(col, vec3(.2126,.7152,.0722)))*vec3(.5,1.,1.15), (0.350*gEA + 0.360*(1. - gEA))*(1. - gLD)*smoothstep(.1, .5, col.r - col.b));   /* v5s: warm cells -> pale cyan-white (ref 0-2 s is cyan/blue/white) */
  if (gEA > 0.) col.g = mix(col.g, max(col.g, col.b*0.650), gEA*(1. - gLD)*0.000*smoothstep(0.550, .95, col.b)*(1. - col.r));   /* v5s: bright blue -> cyan */
  if (gEA > 0.) { float eE = pow(gEA, 0.450); col = mix(vec3(dot(col, vec3(.2126,.7152,.0722))), col, 1. + (0.900 + 3.000*(1. - eE))*eE*(1. - gLD)*(1. - smoothstep(.45, .75, col.g))); col *= 1. - 0.500*eE*(1. - eE)*(1. - gLD); col *= 1. - 0.600*gEA*(1. - gLD)*(1. - smoothstep(0.020, 0.090, r)); }   /* v5s: saturate, darken 1-2 s, dark hub core */
  if (gEA > 0. || gTL > 0.) { float lt = (gEA > 0. ? 1. - pow(gEA, 0.450) : gTL)*(1. - gLD);   /* v5s: 1-2 s grade carried into the build start and faded (f19/20 entry) */
    col = mix(col, vec3(.03,.16,.85)*(.35 + .9*dot(col, vec3(.2126,.7152,.0722))), 0.450*lt*smoothstep(.05, .35, col.r - col.b)*smoothstep(.2, .5, col.g));   /* v5s: 1-2 s orange cells -> blue, as the ref drifts blue */
    col.r = mix(col.r, col.r*0.600, lt*smoothstep(.1, .4, col.b - col.r)); col.g = mix(col.g, col.g*0.800, lt*smoothstep(.1, .4, col.b - col.r));
    col = mix(col, vec3(.03,.16,.85)*(.35 + .9*dot(col, vec3(.2126,.7152,.0722))), 0.300*lt*smoothstep(.05, .3, col.r - col.b)*(1. - smoothstep(.2, .45, col.g))); }   /* v5s: 1-2 s cyan -> blue */
  if (gEA > 0.) { float eK = pow(gEA, 0.450); col.g *= 1. - 0.070*eK*(1. - gLD)*smoothstep(.05, .3, col.b - col.r)*smoothstep(.5, .8, col.g); col *= 1. + 0.200*(1. - eK)*(1. - gLD); }   /* v5s: 0-1 s cyan -> blue; lift 1-2 s */
  if (gEA > 0. || gTL > 0.) { float ltD = (gEA > 0. ? 1. - pow(gEA, 0.450) : gTL)*(1. - gLD); float vD = max(col.r, max(col.g, col.b)); col *= 1. - 0.980*ltD*(1. - smoothstep(0.220, 0.780, vD)); }   /* v5s: darken low-value gaps toward 1-2 s */
  col *= 1. - 0.080*(gEA > 0. ? pow(gEA, 0.450) : 0.)*(1. - gLD);
  col = pow(max(col, 0.), vec3(1. - 0.150*(1. - gLD)*smoothstep(0., .30, sSweep.y)*(1. - smoothstep(1.20, 2.00, sSweep.y))));   /* v5s: 2-3 s luma lift (63 -> ~73) */   /* v5s: ref 0-1 s luma ~115 */
  gCVa += clamp(cov,0.,1.);
  return col;
}
vec3 petalsSN(vec2 uv, float zoom, float rot, float NP){      /* v5s: small round (isotropic) blur */
  const float RB = 0.0020, RB2 = 0.0026; float RBe = 0.0020*(1. - 0.800*gEA)*(1. + 2.200*gLD*gLate), RB2e = 0.0026*(1. - 0.800*gEA)*(1. + 2.200*gLD*gLate);   /* v5s: crisper early seams (const path kept for the build: bit-identical) */
  gCVa = 0.;
  vec3 c0 = petalsN(uv + (gEA > 0. ? RBe*vec2(1.,0.) : RB*vec2(1.,0.)), zoom, rot, NP, 0.);
  vec3 c1 = petalsN(uv + (gEA > 0. ? RBe*vec2(-.5,.866) : RB*vec2(-.5,.866)), zoom, rot, NP, 0.);
  vec3 c2 = petalsN(uv + (gEA > 0. ? RBe*vec2(-.5,-.866) : RB*vec2(-.5,-.866)), zoom, rot, NP, 0.);
  vec3 c3 = petalsN(uv + (gEA > 0. ? RB2e*vec2(-1.,0.) : RB2*vec2(-1.,0.)), zoom, rot, NP, 0.);
  vec3 c4 = petalsN(uv + (gEA > 0. ? RB2e*vec2(.5,.866) : RB2*vec2(.5,.866)), zoom, rot, NP, 0.);
  vec3 c5 = petalsN(uv + (gEA > 0. ? RB2e*vec2(.5,-.866) : RB2*vec2(.5,-.866)), zoom, rot, NP, 0.);
  gCVa *= .16667;
  vec3 cc = (c0 + c1 + c2 + c3 + c4 + c5)*.16667*(1. + 0.240*gIK/.05 + 0.100*exp(-pow((sSweep.y - 1.750)/0.100, 2.)));
  return cc/max(1., max(cc.r, max(cc.g, cc.b)));   /* hue-preserving */   /* v5s: keep f390-f417 luma with the open-V cells */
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
  c = mix(c, vec3(.16,.15,.20)*(0.55 + 0.45*smoothstep(.0, .03, r)), 0.800*gEA*(1. - gLD));   /* v5s: darker hub core early */
  float RR[3] = float[3](.0245, .0280, .0315); vec3 RC[3] = vec3[3](vec3(1.), vec3(.15,.35,1.), vec3(1.));
  for (int i=0;i<3;i++) c = mix(c, RC[i], exp(-pow((r-RR[i])/.0011,2.))*(1. - 0.700*gEA));   /* v5s: soft hub (ring contrast -70% early) */
  return vec4(c, 1. - smoothstep(.0325, .0350, r));
}
/* v2i early build ring (until ~f416): thin cyan, white, orange fading to red, outer ~.056 (1.7x core diameter) */
vec4 buildRing(float r){                 /* v5s: v2t thin white band, orange ~half, thin cyan line */
  float d = r - .034;
  vec3 c = mix(vec3(.05,.80,1.), vec3(.90,1.,1.), smoothstep(-.0005, .0030, d));
  c = mix(c, vec3(1.,.55,.06)*0.750, smoothstep(0.0022, 0.0050, d));
  c = mix(c, vec3(.92,.10,.02), smoothstep(0.0300, 0.0400, d));
  c = mix(c, vec3(.40,.02,.03), smoothstep(0.0400, 0.0500, d));
  float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(0.0030, 0.0120, d));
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
vec3 pal6(float x){ // v5s: the ref's 7-10 s palette only, in its time order (one unit = one 6-frame cycle)
  const vec3 P[6] = vec3[6](vec3(.80,.33,.12), vec3(1.,1.,1.), vec3(.67,.88,1.), vec3(.02,.016,.63), vec3(.43,.0,.06), vec3(.90,.12,.04));   /* v5s: the ref's measured colours (orange 204,85,31; royal blue 5,4,161) */
  float u = fract(x)*6.; int i = int(floor(u)); float f = smoothstep(0.450, 0.550, fract(u));   /* v5s: short transitions, pure palette colours most of the time */ return mix(P[i], P[(i + 1)%6], f); }
vec3 latDisc(vec2 uv, float D, float tR){      // v5s: warm lattice disc (ref 7-10 s): fine crossing lattice, warm seams -> pale, thick warm rim, grey core
  float r = length(uv);
  gBK = 1.; gIK = 0.; gCVa = 0.; gLate = step(0.12, tR); gEA = 1.000; gFN = mix(1., 0.900, gLate);
  float p = clamp((tR - 0.000)/2.400, 0., 1.);
  float bw = 1. - smoothstep(0.000, 0.010, tR);   /* ref 7.3-7.5: cool blue ring and dark cells first */
  float ph6s = mod(floor(tR*30. + .5), 6.);
  float rw = smoothstep(1.400, 2.400, tR); gSEC = max(cyc(0.620 - ph6s/6. - (ph6s < .5 ? 0.120*rw : 0.)), vec3(.09,.01,.05)); gSEC *= 1. - 0.850*smoothstep(.25, .70, gSEC.b - max(gSEC.r, gSEC.g)); gSEC = mix(gSEC, vec3(1.,.92,.55), 0.900*smoothstep(1.300, 1.900, tR)*smoothstep(.3, .7, gSEC.r - gSEC.g));   /* v5s: late red seams -> yellow-white */   /* v5s: blue phases -> dark lattice (blue stays on the rim) */ gSEW = mix(0.150, 0.150, p);
  float sc = 0.240/clamp(D, .05, 0.620);
  float zz = 1.000 + tR*1.600 + -0.500*max(tR - 0.120, 0.);   /* v5s: more lattice drift (native pixel step 38 -> ~50-55) */   /* v5s: near-static lattice (ref geometry barely moves per 0.1 s; the motion is the luma inversion) */   /* v5s: more late motion */
  gLD = 1.; gITa = mix(0.100, 0.600, gLate); gINT = mix(mix(cyc(0.560 - ph6s/6. + 0.500), vec3(.75,.08,.06), 0.850), vec3(.0,.62,.80), mix(0.600, 1.000, rw)*smoothstep(.45, .85, dot(gSEC, vec3(.2126,.7152,.0722))))*0.750; gWCa = 0.800;
  gSDa = 0.; gSDn = 0.; gPRa = 0.;
  vec3 m = petalsSN(uv*sc, .92*zz + .4, .35*zz, NPO);
  { float v = clamp(dot(m, vec3(.2126,.7152,.0722))*0.950 + 0.120, 0., 1.);     /* ref 7.3-10 s: the lattice is a gradient map of one fire/ice palette stepping a full cycle every 6 frames (5/s) */
    float ph6 = mod(floor(tR*30. + .5), 6.);
    float wh = smoothstep(0.780, 0.950, min(m.r, min(m.g, m.b)));
    vec3 gm = cyc(0.560 - ph6/6. + 0.420*v); gm *= 1.000 + 0.000*v; gm = mix(gm, vec3(1.), wh*0.600); m = mix(m, gm, 0.000); }
  { vec4 bc = buildCore(r); m = mix(m, bc.rgb, bc.a); }
  m *= mix(1., 1.000, bw);
  m = mix(m, mix(mix(vec3(.9,.9,1.), vec3(.9,.9,1.), p), vec3(.9,.9,1.), bw), smoothstep(0.900, 0.985, r/D)*0.000);
  gITa = 0.; gWCa = 0.750; gLD = 0.;
  m.g += mix(0.550, 0.150, gLate)*smoothstep(1.300, 1.900, tR)*max(m.r - m.g - .15, 0.)*(1. - m.b);   /* v5s: late red cell tongues -> orange/yellow */
  m.g *= mix(1., 1.000, smoothstep(.0, .35, m.r - m.b)); m *= 1.120; m *= mix(0.700, 1.200, clamp(dot(gSEC, vec3(.2126,.7152,.0722))*1.2, 0., 1.)); m = mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, mix(1.150, 1.500, gLate));   /* v5s: warm cells -> deeper red, darker overall (ref 7-10 s) */
  { float rd = r/D, rb = smoothstep(0.620, 0.975, rd);   /* v5s: sphere shading, cross-hatched rim, bright petal highlight */
    m *= 1. - 0.450*rb*rb;
    vec2 hq = uv/D*70.000; float hx = step(0., sin(hq.x + hq.y)*sin(hq.x - hq.y));
    m *= mix(1., 0.550 + 0.450*hx, smoothstep(0.80, 0.95, rd)*(1. - smoothstep(0.965, 0.985, rd))*0.800);
    vec2 lq = (uv - vec2(-.35, .35)*D)/D; m += vec3(1., .95, .75)*0.180*exp(-dot(lq, lq)*2.2)*(1. - rb); }
  m.g *= 1. - 0.220*gLate*smoothstep(.05, .3, m.r - m.b)*smoothstep(.15, .45, m.g - m.b);   /* v5s: orange -> red */
  m = mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, 1. + 1.400*gLate*smoothstep(.1, .4, m.b - m.r));   /* v5s: saturate blue cells */
  { float yl = smoothstep(.25, .5, m.g - m.b)*smoothstep(.55, .85, m.r)*smoothstep(.35, .7, m.g); m = mix(m, vec3(1., .97, .86)*(.75 + .25*dot(m, vec3(.2126,.7152,.0722))), 1.000*gLate*yl); }   /* v5s: yellow seams -> pale yellow-white */
  m.g = max(m.g, m.b*0.300*gLate*smoothstep(.1, .4, m.b - m.r)*smoothstep(.2, .5, m.b));   /* v5s: blue -> cyan tint */
  m = mix(vec3(dot(m, vec3(.2126,.7152,.0722))), m, 1. + 0.250*gLate); m *= 1. + -0.070*gLate;   /* v5s: overall saturation + lift */
  { float sdm = gSDa/max(gSDn, 1.); float st = smoothstep(0.000, 0.300, sdm); float lm = dot(m, vec3(.2126,.7152,.0722));   /* v5s: phase-stable value field from the lattice geometry */
    float v = mix(st, clamp(lm, 0., 1.), 0.300); float ph = fract(tR*5. + 0.070);   /* v5s: phase advanced ~0.4 cycle onto the ref */   /* ref (30 fps native): CONTINUOUS fire/ice palette cycle, period 6 native frames (5 Hz) */
    float cc = smoothstep(.03, .30, sdm);   /* v5s: cell profile 0 at the line -> 1 at the cell centre */
    vec3 pc = pal6(ph); float pl = dot(pc, vec3(.2126,.7152,.0722));
    float wb = step(0.350, pl);   /* v5s: bright/dark is a hard per-frame switch (the old smoothstep blended the two looks) */
    float dr = 1. - smoothstep(.05, .20, distance(pc, vec3(.43,.0,.06)));   /* dark-red phase weight */

    int pi6 = int(floor(fract(ph)*6.)) % 6; { const float HAL[6] = float[6](0.000,0.000,0.000,0.000,0.000,0.000); gHB = HAL[pi6]*gLate; }   /* v5s: hard per-frame phase index (n548..n553) */
    const vec3 SDL[6] = vec3[6](vec3(0.369,0.255,0.278),vec3(0.255,0.196,0.357),vec3(0.192,0.153,0.369),vec3(0.200,0.043,0.267),vec3(0.275,0.067,0.192),vec3(0.318,0.075,0.137));
    const vec3 SRG[6] = vec3[6](vec3(0.847,0.851,0.757),vec3(0.745,0.827,0.847),vec3(0.675,0.808,0.902),vec3(.765,.722,.639),vec3(.765,.722,.639),vec3(.765,.722,.639));
    const vec3 SCB[6] = vec3[6](vec3(0.271,0.396,0.706),vec3(0.106,0.278,0.773),vec3(0.086,0.188,0.678),vec3(0.643,0.184,0.075),vec3(0.733,0.294,0.075),vec3(0.780,0.341,0.098));
    const vec3 SHC[6] = vec3[6](vec3(0.667,0.749,0.635),vec3(0.420,0.624,0.816),vec3(0.467,0.506,0.600),vec3(0.925,0.596,0.247),vec3(0.945,0.671,0.278),vec3(0.957,0.718,0.314));
    const vec3 SRM[6] = vec3[6](vec3(0.859,0.678,0.365),vec3(0.459,0.765,0.890),vec3(0.145,0.533,0.886),vec3(0.098,0.012,0.412),vec3(0.416,0.027,0.067),vec3(0.694,0.071,0.035));
    const float SLW[6] = float[6](0.035,0.035,0.035,0.060,0.060,0.060); const float SHP[6] = float[6](6.000,2.500,2.500,1.500,1.500,1.500); const float SRW[6] = float[6](0.030,0.030,0.030,0.012,0.012,0.012); const float SPG[6] = float[6](0.564,0.504,0.388,1.258,1.948,2.315);   /* v5l per-phase line width / hot-core reach / ridge width / gain */
    float par = 0.; float cpro = 0.; float cid = 0.; float cH = 0.;
    float gdir = 0., sdF = 0., sdC = 0.; { float ang0 = atan(uv.y, uv.x), uA = 20.0*ang0/6.2831853, kL = 2.3800, cL = 0.8400;
      float r0 = max(r/D, 0.04), rP = max((r + 0.0220*D)/D, 0.04), rM = max((r - 0.0220*D)/D, 0.04), rC = max((r + (wb > .5 ? -0.0240 : 0.0000)*D)/D, 0.04);
      float F0 = -kL*log(r0) + cL, FP = -kL*log(rP) + cL, FM = -kL*log(rM) + cL, FC = -kL*log(rC) + cL;
      float eSc = (6.2831853*max(r, 0.10*D))/20.0*0.815;
      float dmin = min(abs(fract(uA + F0 + .5) - .5), abs(fract(uA - F0 + .5) - .5))*eSc;
      float dP   = min(abs(fract(uA + FP + .5) - .5), abs(fract(uA - FP + .5) - .5))*eSc;
      float dM   = min(abs(fract(uA + FM + .5) - .5), abs(fract(uA - FM + .5) - .5))*eSc;
      float dC   = min(abs(fract(uA + FC + .5) - .5), abs(fract(uA - FC + .5) - .5))*eSc;
      float dF = dmin, cnt = floor(uA + F0) + floor(uA - F0);
      float sc0 = 1./clamp(r/D/0.350, 0.120, 1.);
      sdm = dmin/D*5.500*sc0; gdir = clamp((dP - dM)/(2.*0.0220*D), -1., 1.); sdF = dF/D*5.500*sc0; sdC = dC/D*5.500*sc0;   /* v5s: fill fields: gdir +1 on the centre-facing side of a cell; sdC sampled outward so its core sits at the inner end of each lens */
      float aI = 0.160*D, dI = 1e3, cI = 0.; for (int k = 0; k < 34; k++) { float th = -tR*0.250 + 6.2831853*(float(k) + .5)/34.; vec2 c = aI*vec2(cos(th), sin(th)); float dc = length(uv - c); dI = min(dI, abs(dc - aI)); cI += step(dc, aI); }
      sdm = min(sdm, dI/D*5.500*sc0 + smoothstep(0.220, 0.320, r/D) + 9.);   /* v5s: inner mesh off (the rosette makes the centre star) */   /* v5s: fine inner mesh (dark phases only) at r < .3 D (counter-rotating small circles) */
      par = mod(cnt + cI, 2.); cid = cnt + cI; }
    cpro = smoothstep(.02, 0.100, sdm);
    float core = smoothstep(.02, 0.320, sdm);   /* v5s: lens-cell profile 0 edge -> 1 core */   /* v5s: hot-core profile spans the whole (bigger) cell */
    float hotc = mix(1., 0.350, abs(par - wb));   /* half-cycle swap: hot cores on the other cell parity (lag-3) */
    const float SBO[3] = float[3](0.000,0.000,0.000); vec3 cell;
    const vec3 BBD[6] = vec3[6](vec3(0.002,0.240,1.300),vec3(0.001,0.028,1.460),vec3(0.001,0.020,1.440),vec3(0.002,0.240,1.300),vec3(0.001,0.028,1.460),vec3(0.001,0.020,1.440)); const vec3 DBD[6] = vec3[6](vec3(0.636,0.076,0.001),vec3(0.636,0.076,0.001),vec3(0.636,0.076,0.001),vec3(0.636,0.076,0.001),vec3(0.662,0.154,0.001),vec3(0.642,0.192,0.001));   /* v5s: brighter royal-blue bright bodies; deeper saturated dark bodies */
    float coO = smoothstep(.02, 0.300, sdF); float coF = 1. - exp(-max(sdF - .010, 0.)/0.165), coC = 1. - exp(-max(sdC - .010, 0.)/0.165);
    float gap = smoothstep(.02, wb > .5 ? 0.050 : 0.090, sdm);   /* v5s: near-black gaps on the rot-0 lines, not drawn outlines */
    float ice = smoothstep(.10, .70, gdir)*smoothstep(.04, .14, coF)*(1. - smoothstep(.45, .80, coF));   /* v5s: larger inner-edge patch */   /* v5s: ice as a patch on the inner edge, off the line */   /* v5s: stronger ice streak */   /* v5s: small ice streak on the centre-facing edge */
    if (wb > .5) {   /* v5l bright: v4y ramp: orange edge -> wide glowing yellow band -> cyan -> measured blue body -> deep royal blue, small centred cream core */
      float c = coF;
      float lt = 0.000*smoothstep(.55, .85, r/D);   /* v5s: outer cells lighter + glowier */
      { if (pi6 == 0) {
        /* v6f: clean 3D directional pillow on unified sliver-free N=20 rot=0.0 lattice */
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.84, 1.52, 0.88);
        vec3 ribO = vec3(1.62, 0.58, 0.02);
        vec3 rimC = vec3(0.04, 1.10, 1.46);
        vec3 corB = vec3(0.002, 0.07, 1.48);
        vec3 depB = vec3(0.002, 0.02, 1.28);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.40, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.42, 0.62, cA));
        cool = mix(cool, depB, 0.80*smoothstep(0.56, 0.86, cA));
        cell = mix(warm, cool, smoothstep(0.36, 0.44, cA));
      } else if (pi6 == 1) {
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.18, 1.04, 0.70);
        vec3 ribO = vec3(1.08, 0.64, 0.15);
        vec3 rimC = vec3(0.005, 0.80, 1.44);
        vec3 corB = vec3(0.001, 0.06, 1.44);
        vec3 depB = vec3(0.001, 0.02, 1.20);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.28, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.28, 0.48, cA));
        cool = mix(cool, depB, 0.86*smoothstep(0.42, 0.72, cA));
        cell = mix(warm, cool, smoothstep(0.24, 0.32, cA));
      } else {
        float cA = clamp(0.64*c + 0.36*(0.5 + 0.5*gdir), 0., 1.);
        vec3 ribW = vec3(1.70, 0.94, 0.01);
        vec3 ribO = vec3(1.54, 0.44, 0.01);
        vec3 rimC = vec3(0.01, 0.64, 1.52);
        vec3 corB = vec3(0.001, 0.02, 1.54);
        vec3 depB = vec3(0.001, 0.01, 1.30);
        vec3 warm = mix(ribW, ribO, smoothstep(0.06, 0.33, cA));
        vec3 cool = mix(rimC, corB, smoothstep(0.36, 0.56, cA));
        cool = mix(cool, depB, 0.82*smoothstep(0.50, 0.80, cA));
        cell = mix(warm, cool, smoothstep(0.30, 0.38, cA));
      } } }   /* v5t: single-dome cobalt bright cells (zero inner-diamond sticker) */
    else {   /* v5l dark: polarity inverted vs bright (cell centre dark, hot crescent at the inner end of each lens), small saturated yellow-orange tips, ice streak */
      float nestD = smoothstep(0.24, 0.36, r/D) * (1. - smoothstep(0.66, 0.78, r/D));
      float gSoft = smoothstep(-0.14, 0.56, gdir);
      float rIn = mix(4.45, 0.10, smoothstep(0.22, 0.60, r/D));
      float orb = smoothstep(0.035, 0.42, coC) * gSoft * smoothstep(0.0, 0.048, sdm);
      float h = clamp(orb * 1.40 * rIn, 0., 1.);   /* v6a: directional 3D inward pillow (rot0>rot9 4/4 >1.45, darkRidge 18-20%, dark any255 ~14.1%) */
      float vShad = smoothstep(-0.06, 0.68, -gdir) * (1. - smoothstep(0.18, 0.62, coF));   /* velvet-black outer/lower-right shadow */
      float inRim = smoothstep(0.14, 0.68, gdir) * smoothstep(0.008, 0.06, sdm) * (1. - smoothstep(0.20, 0.46, coC));   /* inner chromatic cyan-blue rim */
      float tail = smoothstep(.10, .58, -gdir)*smoothstep(.0, .05, coF)*(1. - smoothstep(pi6==3 ? .52 : .34, pi6==3 ? .74 : .52, coF));
      cell = mix(vec3(.18,.006,.001), DBD[pi6], pow(clamp(coF, 0., 1.), 0.40));
      cell = mix(cell, pi6==5 ? vec3(.72,.30,.001) : vec3(.74,.32,.001), 0.30*pow(clamp(coF, 0., 1.), 1.18)*smoothstep(-0.25, 0.45, gdir));
      cell = mix(cell, vec3(.145,.008,.006), 0.38*vShad);   /* v6d: rich velvet crimson shadow -> lowers excess std & slashes MAD */

      cell = mix(cell, vec3(1.04,.84,.01), 0.94*pow(clamp(h, 0., 1.), 0.74));
      cell = mix(cell, pi6==5 ? vec3(0.88,0.76,0.18) : vec3(0.96,0.82,0.20), 0.93*pow(clamp(h, 0., 1.), 0.96));
      vec3 cacc = pi6==3 ? mix(vec3(.004,.08,1.34), vec3(.02,.52,1.38), smoothstep(.14, .74, -gdir)) : mix(vec3(.006,.10,1.34), vec3(.03,.56,1.38), smoothstep(.16, .76, -gdir));
      cell = mix(cell, cacc, (pi6==3 ? 0.84 : 0.50)*tail);
      cell = mix(cell, mix(vec3(.004,.18,1.44), vec3(.01,.60,1.50), smoothstep(.18, .72, gdir)), (pi6==3 ? 0.92 : 0.84)*inRim); }
    /* v5s: no gap outline on either side of lines (eliminates black-orange-black double outlines) */   /* v5s: no dark outline on either side of the bright (orange) lines -> one run per line */
    { float ob = smoothstep(2.*0.480 - .01, 2.*0.480 + .025, r/D); cell = mix(cell, mix(vec3(.05,.02,.03), vec3(.80,.28,.06)*(.45 + .55*wb), exp(-pow((r/D - 2.*0.480 - .012)/.018, 2.))), ob); }   /* v5s: outside the rosette: dark with a soft orange glow, no hairline */
       /* v5s: in-hue brightness gradient across each cell (in-cell std) */
       /* purple / dark-red shadow side */
   /* parity dim (lighter on bright phases) */
    float sdr = sdm;   /* v5s: ridges on the lattice in all phases (no in-cell rings) */   /* v5s: dark phases: cream ridge rings inside the cells (sphere rims), lattice stays dark -> half-cycle inversion */
    vec3 lcol = wb > .5 ? (pi6==0 ? vec3(1.540,1.220,0.640) : (pi6==1 ? vec3(0.360,0.860,1.160) : vec3(0.220,0.760,1.120))) : mix(vec3(0.080,0.002,0.001), pi6==3 ? vec3(0.008,0.140,1.280) : vec3(0.006,0.055,0.860), smoothstep(.14, .60, gdir)); float softIn = 1. - smoothstep(0.78, 0.86, r/D); vec3 gm = mix(lcol, cell, smoothstep(.0, (wb > .5 ? ((pi6==0 ? mix(0.070, 0.082, softIn) : mix(0.128, 0.208, softIn)) + 0.31*pow(1. - smoothstep(0.05, 0.58, r/D), 1.5)) : mix(0.142, pi6==3 ? 0.178 : 0.228, softIn) + 0.30*pow(1. - smoothstep(0.05, 0.58, r/D), 1.5)), sdm));   /* v5s: per-phase bright lines; single dark-purple lines in dark phases */   /* v5s: near-black thin gaps */   /* dark structural lattice; dark phases get their darkness from wider lattice, not gain */
    const vec3 SRB[3] = vec3[3](vec3(1.260,0.700,0.160),vec3(0.740,0.980,1.100),vec3(0.420,0.900,1.200));   /* v5s: glowing cream-ice / near-white / sky-cyan ridges */ vec3 srg = wb > .5 ? SRB[min(pi6, 2)] : SRG[pi6];
    vec3 srgc = wb > .5 ? mix(srg, pi6==0 ? vec3(1.80,1.34,0.66) : (pi6==1 ? vec3(0.85,1.11,1.27) : vec3(1.37,1.47,1.69)), exp(-pow(sdr/(pi6==0 ? 0.044 : (pi6==1 ? 0.043 : 0.036)), 2.))) : srg; gm = mix(gm, srgc*mix(1.04, pi6==0 ? 2.000 : 2.135, exp(-pow(sdr/(pi6==0 ? 0.078 : 0.089), 2.))), (wb > .5 ? (pi6==0 ? 0.855 : 0.826) : 0.000)*exp(-pow(sdr/(wb > .5 ? (pi6==0 ? 0.054 : (pi6==1 ? 0.072 : 0.083)) : SRW[pi6]), 2.)));   /* v5s: soft ridges */   /* cream/ice ridge (<= 216) */
    gm = mix(gm, vec3(.95,.36,.08)*mix(1., .6, smoothstep(.93, .99, r/D)), 0.000*smoothstep(0.880, .985, r/D));
    if (wb < .5) gm *= mix(1., 0.800, smoothstep(.65, .98, r/D));   /* v5s: dark phases darken toward the disc edge like the ref */   /* v5s: soft glowing orange/red rim, no border ring */
    { float rr = r/D, gl = smoothstep(0., .035, sdm);   /* v5s: disc-wide RADIAL palette measured on the ref: hot outer ring, blue mid, purple-grey centre mush */
      if (wb > .5) { vec3 hc;
        float ed = smoothstep(.0, .104, sdm);
        if (pi6 == 0) { hc = mix(vec3(2.06,.45,.02), mix(vec3(.02,.28,.86), vec3(.08,.56,.88), smoothstep(.08, .42, coO)), .68*smoothstep(.04, .18, coO)*(1. - smoothstep(.34, .60, coO))*(1. - .64*smoothstep(.88, .96, rr))); hc = mix(hc, mix(vec3(2.04,.66,.03), vec3(.04,.52,.88), smoothstep(-.05, .60, gdir)*(1. - .66*smoothstep(.88, .96, rr))), smoothstep(.30, .58, coO)); hc = mix(hc, vec3(2.00,.76,.08), smoothstep(.70, .94, coO)); hc = mix(vec3(.00,.00,.00), hc*1.16, smoothstep(.0, .072, sdm)); hc = mix(hc, vec3(2.10,.66,.03), .88*exp(-pow(sdm/.020, 2.))); }
        else if (pi6 == 1) { hc = mix(vec3(.02,.20,.96), vec3(.46,1.06,1.18), smoothstep(.04, .30, coO)*(1. - smoothstep(.42, .68, coO))); hc = mix(hc, vec3(.94,1.22,1.26), smoothstep(.40, .74, coO)); hc = mix(vec3(.90,1.18,1.22), hc, ed); hc = mix(hc, vec3(.98,1.24,1.28), .88*exp(-pow(sdm/.042, 2.))); }
        else { hc = mix(vec3(.02,.15,1.06), vec3(.31,1.02,1.36), smoothstep(.04, .34, coO)*(1. - smoothstep(.44, .74, coO))); hc = mix(hc, vec3(.94,1.30,1.42), smoothstep(.44, .78, coO)); hc = mix(vec3(.54,1.14,1.40), hc, ed); hc = mix(hc, vec3(.91,1.32,1.44), .92*exp(-pow(sdm/.042, 2.))); }
        gm = mix(gm, hc, smoothstep(0.740, 0.840, rr)); }
      else { float ed = smoothstep(.0, .076, sdm); float hcell = exp(-pow((coO - .32)/.32, 2.))*smoothstep(-.32, .55, gdir);
        vec3 dbody = pi6==3 ? vec3(.03,.01,2.08) : (pi6==4 ? vec3(.46,.01,.06) : vec3(.72,.05,.02));
        vec3 dhot  = pi6==3 ? vec3(.14,.04,2.40) : (pi6==4 ? vec3(1.20,.08,.06) : vec3(1.42,.20,.01));
        vec3 dline = vec3(.00,.00,.00);
        vec3 hd = mix(dbody*.28, dhot*1.54, 1.10*hcell + .18*smoothstep(.20, .78, coO));
        if (pi6 == 3) hd = mix(hd, vec3(.10,.04,.90), .35*smoothstep(.08, .65, -gdir)*smoothstep(.05, .28, coO));
        hd = mix(dline, hd*1.07, smoothstep(.0, .100, sdm));
        gm = mix(gm, hd, smoothstep(.76, .85, rr)); }
      float an = atan(uv.y, uv.x); float chv = abs(fract(an*6.3662 + abs(fract(rr*26. + .45*sin(an*7. + rr*41.) + .25*sin(an*13. - rr*23.)) - .5)*2. + .30*sin(an*3. + rr*17.)) - .5)*2.; chv = mix(chv, .5 + .5*sin(an*29. + rr*57. + 3.*sin(an*5.)), .35);   /* v5s: irregular, mushy chevrons */   /* v5s: fine purple-white chevrons (40 per turn) */
      vec3 pc = mix(wb > .5 ? vec3(.43,.34,.44) : vec3(.25,.22,.19), wb > .5 ? vec3(.83,.77,.89) : vec3(.42,.38,.34), smoothstep(.52, .94, chv)); pc = mix(wb > .5 ? vec3(.82,.76,.88) : vec3(.40,.36,.32), pc, smoothstep(0., .12, sdm));
      gm = mix(gm, pc, 0.780*pow(1. - smoothstep(.05, .40, rr), 1.4)); }
    { const float DKF[3] = float[3](1.000,1.000,1.000); if (wb < .5) gm *= mix(1., DKF[max(pi6 - 3, 0)], smoothstep(0.700, 1., r/D)); }   /* v5s: dark-phase edge falloff matched to the ref annuli (r .88-1.25R) */
    { const float APF[6] = float[6](1.880,1.540,1.140,0.440,0.800,1.020); gm *= mix(1., APF[pi6], smoothstep(.248, .262, r)*(wb > .5 ? smoothstep(.30, .70, dot(gm, vec3(.299,.587,.114))) : 1.));   /* v5l (from v5j): bright-phase edge gain on the cores only */ }   /* v5s: per-phase edge-band gain beyond r .9R (fixed frame radius), matched to the ref annuli r .88-1.25R */
    const float SPGR[6] = float[6](0.650,0.625,0.668,0.435,0.358,0.455); float gUse = mix(SPG[pi6], SPGR[pi6], smoothstep(0.78, 0.88, r/D)); float shM = 1. - smoothstep(0.74, 0.84, r/D); vec3 gx = gm*gUse; if (pi6 == 0) { float oG = smoothstep(0.88, 0.96, r/D); gx.g = mix(gx.g, gx.g / (0.92 + 0.28*gx.g), oG); } gm = wb > .5 ? min(gx, vec3(1.)) : min(mix(gx, gx / (0.680 + 0.490*gx), shM), vec3(1.)); if (pi6 == 0) { float oG2 = smoothstep(0.800, 0.860, r/D); float yel = smoothstep(0.880, 0.970, gm.g/max(gm.r, 0.001))*smoothstep(0.820, 0.940, gm.g); gm.g = mix(gm.g, min(gm.g, gm.r*0.760 + 0.000), oG2*yel); gm.g = mix(gm.g, min(gm.g*1.220, 1.0), oG2*(1.0-smoothstep(0.62, 0.80, gm.g/max(gm.r, 0.001)))); gm.g = mix(gm.g, min(gm.g + 0.055, min(1.0, gm.r*0.84)), oG2); }   /* v5s: flat RT overlay removed — scalloped outer cells carry the 6-frame RGB cycle */   /* v5s: textured per-phase outer ring to ref RGB (no flat wash, no orange override on blue/navy phases) */   /* v5s: lighter rim mix; last ~.05R orange-red with yellow cores (ref) */   /* v5s: lighter rim mix, crisp hot-ring cells show */   /* v5s: outer band = hot orange (ref r .91-1), no clipping to cream */   /* v5s: bright outer band (ref r .9-1 hot orange) carries the step amplitude */   /* v5s: per-phase gain capped at the ref ridge level (never 255) */
    m = mix(m, gm, 1.000*gLate*(1. - smoothstep(.996, 1.004, r/D))); }   /* v5s: gradient-mapped lattice; replaces v5l's hard alternate-frame stretch+invert */
  { float rm = smoothstep(D*0.930, D*0.975, r); m = mix(m, mix(vec3(.03,.06,.45), gSEC, smoothstep(.02, .2, dot(gSEC, vec3(.2126,.7152,.0722))))*1.000, rm*0.000); }   /* v5s: coloured rim ring like the ref disc edge */
  gEA = 0.; gFN = 1.; gLate = 0.;
  return m;
}

// v5s: strobe wash rebuilt from ref n431-n521: palette phase x at 24 radial knots per frame (monotone, fitted to the ref's radial profile), disc radius per frame
const float DKN[24] = float[24](0.0000,0.0040,0.0080,0.0120,0.0160,0.0200,0.0250,0.0300,0.0360,0.0430,0.0500,0.0600,0.0700,0.0850,0.1000,0.1200,0.1400,0.1700,0.2000,0.2400,0.2900,0.3500,0.4200,0.5000);
const float SXK[2184] = float[2184](0.06,0.06,0.30,0.69,1.04,1.18,1.32,1.64,1.85,1.96,2.10,2.19,2.30,2.50,2.62,2.72,2.81,2.90,2.98,3.02,3.06,3.10,3.13,3.14,0.06,0.06,0.08,0.50,0.85,1.04,1.17,1.31,1.53,1.73,1.90,2.04,2.11,2.20,2.29,2.34,2.53,2.62,2.69,2.76,2.80,2.87,2.93,2.96,0.06,0.06,0.06,0.31,0.69,0.93,1.08,1.22,1.49,1.63,1.75,1.92,2.04,2.11,2.19,2.26,2.33,2.47,2.55,2.62,2.68,2.75,2.78,2.78,0.06,0.31,0.88,1.07,1.30,1.52,1.84,1.94,2.09,2.20,2.30,2.51,2.66,2.80,2.89,2.98,3.06,3.11,3.14,3.18,3.22,3.26,3.27,3.29,0.05,0.08,0.52,0.92,1.09,1.30,1.52,1.71,1.90,2.04,2.12,2.22,2.31,2.51,2.63,2.72,2.80,2.89,2.97,3.01,3.05,3.08,3.11,3.13,0.05,0.07,0.51,0.88,1.06,1.20,1.32,1.63,1.82,1.94,2.06,2.13,2.22,2.31,2.49,2.60,2.68,2.75,2.81,2.88,2.95,3.00,3.00,3.01,0.90,1.04,1.09,1.51,1.83,1.93,2.09,2.21,2.32,2.53,2.70,2.84,2.96,3.06,3.12,3.18,3.24,3.28,3.35,3.35,3.53,3.59,3.63,3.66,0.07,0.67,1.05,1.22,1.51,1.72,1.91,2.07,2.17,2.29,2.33,2.61,2.71,2.83,2.93,3.02,3.07,3.13,3.14,3.19,3.23,3.26,3.27,3.29,0.07,0.52,1.04,1.18,1.32,1.65,1.86,1.96,2.09,2.18,2.29,2.48,2.60,2.70,2.81,2.89,2.97,3.03,3.08,3.12,3.14,3.14,3.17,3.19,0.06,0.21,0.65,0.92,1.09,1.23,1.49,1.64,1.81,1.93,2.04,2.11,2.18,2.26,2.33,2.49,2.59,2.65,2.72,2.77,2.81,2.88,2.93,2.95,0.05,0.08,0.32,0.70,0.93,1.08,1.19,1.31,1.52,1.68,1.82,1.92,2.03,2.10,2.15,2.22,2.27,2.33,2.35,2.50,2.57,2.62,2.66,2.69,0.05,0.06,0.31,0.65,0.88,1.04,1.11,1.23,1.32,1.53,1.69,1.82,1.92,2.03,2.08,2.13,2.18,2.24,2.27,2.32,2.35,2.35,2.49,2.56,0.88,0.92,1.07,1.29,1.51,1.69,1.88,2.03,2.09,2.17,2.28,2.33,2.53,2.66,2.74,2.82,2.90,2.97,3.02,3.06,3.10,3.13,3.14,3.14,0.21,0.52,0.91,1.08,1.22,1.49,1.63,1.81,1.92,2.04,2.10,2.17,2.25,2.32,2.49,2.59,2.65,2.72,2.77,2.82,2.88,2.94,2.99,3.00,0.08,0.51,0.87,1.05,1.11,1.30,1.51,1.67,1.83,1.93,2.04,2.10,2.16,2.24,2.30,2.47,2.52,2.60,2.66,2.71,2.77,2.78,2.83,2.86,0.05,0.09,0.32,0.70,0.91,1.06,1.12,1.28,1.33,1.54,1.69,1.81,1.91,2.02,2.06,2.12,2.15,2.20,2.24,2.27,2.31,2.34,2.34,2.34,0.06,0.06,0.22,0.51,0.70,0.90,1.04,1.10,1.18,1.28,1.33,1.53,1.66,1.75,1.84,1.92,2.01,2.04,2.08,2.12,2.14,2.14,2.16,2.18,0.90,1.04,1.10,1.31,1.53,1.82,1.91,2.04,2.11,2.19,2.28,2.33,2.53,2.64,2.72,2.80,2.87,2.94,2.99,3.03,3.06,3.09,3.11,3.13,0.68,0.68,0.94,1.06,1.21,1.32,1.53,1.70,1.84,1.93,2.04,2.10,2.16,2.23,2.29,2.35,2.49,2.58,2.63,2.68,2.73,2.78,2.78,2.80,0.07,0.50,0.71,0.93,1.07,1.17,1.29,1.49,1.61,1.71,1.82,1.92,2.02,2.08,2.13,2.18,2.23,2.27,2.31,2.35,2.35,2.48,2.56,2.57,0.07,0.31,0.64,0.87,1.03,1.08,1.20,1.30,1.50,1.62,1.71,1.82,1.91,2.02,2.06,2.11,2.14,2.18,2.23,2.26,2.27,2.32,2.34,2.34,0.05,0.07,0.29,0.50,0.68,0.86,0.95,1.07,1.12,1.21,1.29,1.34,1.54,1.65,1.73,1.80,1.87,1.94,1.99,2.02,2.05,2.07,2.09,2.11,0.90,1.05,1.07,1.29,1.49,1.64,1.74,1.89,2.02,2.07,2.12,2.19,2.26,2.33,2.48,2.55,2.63,2.69,2.75,2.78,2.82,2.87,2.92,2.94,0.88,1.05,1.06,1.10,1.30,1.50,1.66,1.81,1.90,2.02,2.07,2.12,2.18,2.24,2.30,2.35,2.49,2.58,2.62,2.67,2.72,2.77,2.78,2.78,0.07,0.52,0.71,0.92,1.07,1.17,1.24,1.32,1.52,1.66,1.74,1.85,1.94,2.03,2.07,2.12,2.15,2.19,2.23,2.27,2.27,2.32,2.34,2.34,0.07,0.30,0.52,0.72,0.91,1.04,1.10,1.18,1.28,1.33,1.51,1.62,1.71,1.81,1.87,1.95,2.01,2.05,2.08,2.12,2.14,2.14,2.14,2.16,0.07,0.21,0.50,0.65,0.85,0.93,1.06,1.11,1.19,1.26,1.32,1.50,1.61,1.68,1.75,1.82,1.89,1.95,2.00,2.03,2.06,2.08,2.10,2.11,0.07,0.07,0.09,0.30,0.50,0.63,0.73,0.88,0.96,1.05,1.10,1.15,1.21,1.28,1.33,1.34,1.54,1.60,1.65,1.69,1.74,1.78,1.78,1.80,0.88,0.91,1.06,1.09,1.22,1.31,1.52,1.65,1.73,1.85,1.93,2.02,2.07,2.12,2.17,2.22,2.26,2.29,2.35,2.35,2.35,2.53,2.57,2.59,0.87,0.88,0.94,1.07,1.17,1.24,1.32,1.52,1.65,1.73,1.83,1.91,1.98,2.05,2.10,2.14,2.18,2.22,2.25,2.27,2.31,2.34,2.34,2.34,0.07,0.31,0.64,0.84,0.92,1.05,1.10,1.18,1.25,1.32,1.49,1.59,1.66,1.73,1.81,1.87,1.93,1.99,2.02,2.05,2.08,2.10,2.12,2.13,0.07,0.21,0.32,0.62,0.73,0.87,0.95,1.05,1.10,1.17,1.23,1.29,1.33,1.50,1.59,1.65,1.70,1.76,1.79,1.84,1.89,1.94,1.98,2.00,0.07,0.09,0.30,0.51,0.65,0.81,0.89,0.97,1.05,1.10,1.15,1.21,1.27,1.33,1.34,1.53,1.60,1.64,1.69,1.74,1.78,1.79,1.83,1.85,0.08,0.08,0.08,0.18,0.29,0.32,0.52,0.66,0.74,0.84,0.92,1.01,1.05,1.10,1.13,1.18,1.22,1.26,1.27,1.32,1.34,1.34,1.34,1.34,0.87,0.89,1.03,1.06,1.10,1.20,1.29,1.33,1.52,1.63,1.70,1.80,1.85,1.93,2.01,2.04,2.08,2.12,2.14,2.14,2.17,2.19,2.21,2.22,0.88,0.88,0.91,1.04,1.07,1.11,1.20,1.29,1.33,1.50,1.61,1.68,1.74,1.82,1.88,1.95,1.99,2.04,2.07,2.09,2.12,2.14,2.14,2.14,0.07,0.31,0.52,0.69,0.84,0.91,1.03,1.06,1.11,1.17,1.22,1.28,1.33,1.48,1.54,1.61,1.66,1.71,1.76,1.78,1.82,1.86,1.91,1.92,0.07,0.20,0.31,0.50,0.63,0.71,0.84,0.91,0.97,1.05,1.09,1.12,1.17,1.23,1.27,1.32,1.34,1.34,1.53,1.57,1.61,1.65,1.68,1.70,0.07,0.09,0.23,0.32,0.51,0.64,0.71,0.83,0.88,0.95,1.03,1.07,1.12,1.15,1.19,1.24,1.27,1.30,1.34,1.34,1.34,1.50,1.56,1.57,0.06,0.06,0.08,0.10,0.19,0.28,0.31,0.49,0.53,0.64,0.71,0.76,0.84,0.91,0.98,1.02,1.06,1.09,1.12,1.14,1.14,1.15,1.17,1.18,0.88,0.88,0.91,1.03,1.07,1.11,1.17,1.23,1.29,1.33,1.49,1.55,1.63,1.70,1.76,1.80,1.85,1.90,1.95,1.99,2.00,2.02,2.03,2.04,0.87,0.87,0.87,0.91,1.03,1.07,1.11,1.16,1.21,1.26,1.31,1.34,1.51,1.60,1.65,1.70,1.75,1.78,1.83,1.87,1.91,1.96,1.99,2.00,0.07,0.30,0.50,0.61,0.70,0.81,0.88,0.95,1.02,1.06,1.10,1.13,1.18,1.22,1.27,1.30,1.34,1.34,1.34,1.55,1.57,1.61,1.64,1.65,0.07,0.20,0.29,0.32,0.51,0.62,0.68,0.73,0.83,0.88,0.94,1.02,1.05,1.09,1.13,1.15,1.18,1.21,1.24,1.27,1.27,1.30,1.34,1.34,0.07,0.09,0.21,0.30,0.33,0.50,0.54,0.66,0.72,0.80,0.85,0.91,0.97,1.02,1.06,1.09,1.12,1.14,1.16,1.18,1.20,1.22,1.24,1.25,0.88,0.91,1.04,1.08,1.12,1.18,1.23,1.28,1.32,1.34,1.53,1.60,1.65,1.71,1.76,1.80,1.84,1.89,1.94,1.98,2.00,2.00,2.01,2.02,0.87,0.87,0.89,0.94,1.03,1.06,1.10,1.13,1.18,1.22,1.26,1.31,1.34,1.34,1.54,1.60,1.63,1.67,1.72,1.76,1.78,1.79,1.83,1.84,0.69,0.72,0.82,0.87,0.94,1.02,1.05,1.09,1.12,1.15,1.19,1.23,1.27,1.32,1.34,1.34,1.52,1.57,1.61,1.64,1.68,1.72,1.75,1.76,0.08,0.31,0.51,0.54,0.65,0.71,0.75,0.84,0.89,0.95,1.01,1.03,1.07,1.11,1.13,1.15,1.18,1.21,1.24,1.27,1.27,1.28,1.32,1.34,0.08,0.21,0.28,0.31,0.48,0.51,0.54,0.63,0.68,0.73,0.80,0.84,0.89,0.95,0.99,1.03,1.05,1.08,1.11,1.13,1.14,1.14,1.14,1.14,0.07,0.09,0.20,0.24,0.30,0.33,0.48,0.52,0.60,0.64,0.69,0.74,0.80,0.83,0.89,0.93,0.97,1.01,1.03,1.05,1.06,1.08,1.10,1.10,0.89,0.93,1.03,1.06,1.09,1.12,1.16,1.19,1.23,1.27,1.30,1.34,1.34,1.50,1.57,1.61,1.65,1.68,1.72,1.76,1.78,1.79,1.82,1.84,0.70,0.83,0.85,0.90,0.95,1.02,1.05,1.07,1.10,1.12,1.15,1.19,1.22,1.26,1.28,1.33,1.34,1.34,1.34,1.53,1.56,1.59,1.62,1.63,0.68,0.70,0.74,0.82,0.87,0.92,0.96,1.02,1.04,1.07,1.10,1.13,1.15,1.18,1.22,1.25,1.27,1.28,1.34,1.34,1.34,1.34,1.34,1.34,0.07,0.32,0.48,0.50,0.54,0.62,0.66,0.71,0.74,0.80,0.84,0.88,0.93,0.98,1.02,1.04,1.06,1.09,1.12,1.13,1.14,1.14,1.14,1.15,0.08,0.19,0.22,0.26,0.30,0.33,0.47,0.50,0.55,0.60,0.64,0.68,0.72,0.76,0.80,0.83,0.88,0.91,0.96,0.99,1.00,1.00,1.01,1.03,0.08,0.10,0.17,0.20,0.22,0.26,0.30,0.33,0.47,0.49,0.53,0.59,0.63,0.67,0.70,0.74,0.77,0.79,0.83,0.87,0.90,0.94,0.97,0.98,0.90,0.92,0.95,1.03,1.04,1.07,1.10,1.12,1.13,1.17,1.20,1.23,1.26,1.28,1.32,1.34,1.34,1.34,1.50,1.56,1.58,1.61,1.63,1.64,0.85,0.85,0.85,0.85,0.87,0.91,0.95,0.98,1.03,1.05,1.07,1.10,1.13,1.14,1.16,1.19,1.22,1.24,1.26,1.27,1.28,1.31,1.34,1.34,0.68,0.68,0.71,0.74,0.80,0.83,0.86,0.89,0.93,0.97,1.01,1.03,1.06,1.09,1.11,1.13,1.14,1.16,1.18,1.20,1.22,1.23,1.24,1.25,0.06,0.31,0.33,0.47,0.48,0.51,0.54,0.60,0.63,0.67,0.70,0.73,0.77,0.81,0.84,0.88,0.91,0.95,0.99,1.00,1.00,1.01,1.03,1.04,0.07,0.09,0.19,0.21,0.24,0.26,0.29,0.32,0.47,0.47,0.48,0.53,0.58,0.61,0.64,0.67,0.70,0.74,0.77,0.78,0.80,0.84,0.86,0.87,0.08,0.09,0.11,0.16,0.18,0.20,0.23,0.25,0.27,0.30,0.33,0.34,0.34,0.48,0.55,0.58,0.60,0.63,0.66,0.69,0.72,0.76,0.78,0.78,0.89,0.91,0.94,0.96,1.01,1.02,1.04,1.06,1.08,1.10,1.12,1.13,1.15,1.17,1.20,1.23,1.25,1.27,1.27,1.29,1.33,1.34,1.34,1.34,0.68,0.70,0.74,0.80,0.81,0.83,0.86,0.89,0.92,0.96,0.98,1.02,1.04,1.06,1.08,1.10,1.12,1.14,1.14,1.14,1.15,1.16,1.17,1.18,0.68,0.68,0.68,0.69,0.71,0.74,0.76,0.81,0.83,0.85,0.88,0.91,0.95,0.98,1.01,1.03,1.05,1.06,1.08,1.10,1.11,1.13,1.14,1.14,0.07,0.07,0.30,0.32,0.33,0.47,0.47,0.48,0.52,0.55,0.59,0.61,0.64,0.67,0.69,0.72,0.75,0.77,0.78,0.81,0.85,0.88,0.90,0.90,0.07,0.09,0.12,0.18,0.20,0.22,0.24,0.25,0.27,0.28,0.31,0.34,0.34,0.34,0.34,0.50,0.56,0.58,0.60,0.62,0.65,0.68,0.70,0.70,0.08,0.10,0.12,0.13,0.15,0.16,0.18,0.19,0.21,0.23,0.24,0.26,0.27,0.29,0.34,0.34,0.34,0.34,0.34,0.48,0.55,0.57,0.58,0.59,0.88,0.91,0.93,0.94,0.95,0.97,0.98,1.01,1.02,1.04,1.06,1.07,1.09,1.11,1.13,1.14,1.14,1.15,1.16,1.18,1.19,1.20,1.21,1.22,0.69,0.71,0.72,0.74,0.76,0.79,0.80,0.82,0.84,0.86,0.88,0.90,0.93,0.95,0.98,1.01,1.01,1.03,1.04,1.05,1.06,1.07,1.09,1.09,0.65,0.65,0.65,0.66,0.68,0.70,0.71,0.73,0.75,0.76,0.79,0.80,0.82,0.84,0.87,0.90,0.92,0.95,0.98,1.00,1.00,1.00,1.00,1.00,0.08,0.28,0.28,0.30,0.32,0.33,0.34,0.34,0.34,0.34,0.34,0.48,0.52,0.56,0.58,0.59,0.61,0.64,0.66,0.68,0.71,0.73,0.75,0.75,0.10,0.12,0.16,0.17,0.18,0.19,0.20,0.21,0.23,0.24,0.25,0.26,0.27,0.27,0.30,0.33,0.34,0.34,0.34,0.34,0.34,0.34,0.34,0.49,0.11,0.12,0.13,0.13,0.13,0.13,0.14,0.15,0.16,0.17,0.18,0.20,0.21,0.22,0.24,0.26,0.27,0.27,0.27,0.28,0.31,0.34,0.34,0.34,0.90,0.90,0.91,0.91,0.92,0.93,0.95,0.96,0.97,0.99,0.99,1.01,1.02,1.03,1.04,1.06,1.07,1.08,1.09,1.10,1.11,1.12,1.13,1.13,0.69,0.70,0.72,0.73,0.74,0.74,0.75,0.76,0.77,0.78,0.79,0.80,0.82,0.84,0.86,0.88,0.90,0.91,0.94,0.97,0.99,1.00,1.00,1.00,0.62,0.63,0.63,0.64,0.65,0.66,0.66,0.67,0.68,0.70,0.71,0.72,0.73,0.75,0.77,0.78,0.78,0.79,0.81,0.84,0.86,0.88,0.88,0.88,0.27,0.27,0.27,0.27,0.28,0.29,0.30,0.32,0.33,0.34,0.34,0.34,0.34,0.34,0.34,0.34,0.34,0.34,0.49,0.55,0.56,0.57,0.58,0.58,0.14,0.14,0.15,0.15,0.16,0.16,0.17,0.17,0.18,0.19,0.20,0.20,0.21,0.22,0.23,0.24,0.25,0.26,0.27,0.27,0.27,0.27,0.27,0.27,0.10,0.10,0.11,0.12,0.12,0.13,0.13,0.13,0.14,0.14,0.14,0.14,0.14,0.14,0.15,0.16,0.17,0.18,0.18,0.19,0.20,0.21,0.21,0.21,0.85,0.86,0.86,0.87,0.87,0.87,0.88,0.89,0.90,0.91,0.91,0.92,0.94,0.96,0.97,0.98,0.99,1.00,1.00,1.00,1.00,1.00,1.01,1.01,0.66,0.67,0.67,0.68,0.68,0.69,0.69,0.70,0.71,0.71,0.72,0.73,0.74,0.75,0.76,0.78,0.78,0.78,0.78,0.80,0.82,0.83,0.83,0.83,0.58,0.58,0.59,0.59,0.60,0.60,0.61,0.61,0.61,0.62,0.63,0.63,0.64,0.65,0.66,0.67,0.69,0.70,0.72,0.74,0.75,0.76,0.76,0.76,0.09,0.10,0.22,0.25,0.26,0.26,0.26,0.27,0.27,0.27,0.27,0.27,0.27,0.27,0.27,0.28,0.30,0.32,0.34,0.34,0.34,0.34,0.34,0.34,0.04,0.06,0.07,0.09,0.11,0.13,0.14,0.14,0.14,0.14,0.14,0.14,0.14,0.14,0.14,0.14,0.15,0.15,0.16,0.16,0.17,0.17,0.17,0.17,0.02,0.03,0.03,0.04,0.05,0.06,0.07,0.08,0.08,0.09,0.09,0.09,0.10,0.10,0.10,0.11,0.12,0.12,0.13,0.13,0.14,0.14,0.14,0.14,0.98,0.98,0.98,0.98,1.01,1.71,1.82,1.82,1.82,1.82,1.83,1.83,1.84,1.85,1.86,1.87,1.88,1.89,1.91,1.91,1.92,1.92,1.92,1.92,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.65,0.65,0.66,0.67,0.68,0.69,0.70,0.71,0.71,0.72,0.72,0.72,0.72,0.99,0.99,0.99,0.99,0.99,0.99,0.99,0.99,0.99,0.99,0.99,0.99,1.01,1.55,1.56,1.57,1.58,1.59,1.59,1.60,1.60,1.60,1.60,1.60,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.08,0.23,0.23,0.24,0.24,0.24,0.24);
const float SDD[91] = float[91](0.0220,0.0223,0.0227,0.0230,0.0233,0.0237,0.0240,0.0243,0.0247,0.0250,0.0253,0.0257,0.0260,0.0262,0.0263,0.0265,0.0267,0.0268,0.0270,0.0272,0.0273,0.0275,0.0277,0.0278,0.0280,0.0283,0.0287,0.0290,0.0293,0.0297,0.0300,0.0305,0.0310,0.0315,0.0320,0.0325,0.0330,0.0337,0.0343,0.0350,0.0357,0.0363,0.0370,0.0382,0.0393,0.0405,0.0417,0.0428,0.0440,0.0452,0.0463,0.0475,0.0487,0.0498,0.0510,0.0523,0.0537,0.0550,0.0563,0.0577,0.0590,0.0610,0.0630,0.0650,0.0670,0.0690,0.0710,0.0750,0.0790,0.0830,0.0870,0.0910,0.0950,0.1020,0.1090,0.1160,0.1230,0.1300,0.1388,0.1475,0.1562,0.1650,0.1750,0.1850,0.1950,0.2057,0.2163,0.2270,0.2293,0.2317,0.2340);
vec3 washT(float r, float edge, int ni){
  float d = max(r - edge, 0.);
  int k = 0;
  for (int i = 1; i < 23; i++) { if (d >= DKN[i]) k = i; }
  float f = clamp((d - DKN[k])/(DKN[k+1] - DKN[k]), 0., 1.);
  float x = mix(SXK[ni*24 + k], SXK[ni*24 + k + 1], f);
  float tv = clamp((r - .05)/.35, 0., 1.);
  return cycH(x)*(1. - .2*tv*tv*(3. - 2.*tv));
}
vec2 shw(vec2 uv, float sh){ float rr = length(uv); return uv*max(rr - sh, 0.)/max(rr, 1e-4); }   /* v5s: shift radial origin outwards */

// ---- burning-sky-v2: per-section geometric morphs + v6l-grade palettes, pre-drop inhale, distinct hit effects ----
// conformal log-polar spiral lattice (v6g/v6l family). Returns: x = distance to nearest line (height units),
// y = cell parity, z = directional side (-1..1), w = cell width estimate
vec4 bsLat2(vec2 p, float N, float kL, float cL){
  float r = length(p);
  float ang = atan(p.y, p.x);
  float uA = N*ang/TAU;
  float rr = max(r, 0.012);
  float F0 = -kL*(log(rr) - gTravel) + cL;   /* v4: -travel => cells spawn at the centre and rush outward (forward flight) */
  float eSc = (TAU*max(r, 0.022))/N*0.815;
  float dA = abs(fract(uA + F0 + .5) - .5);
  float dB = abs(fract(uA - F0 + .5) - .5);
  float dmin = min(dA, dB)*eSc;
  float cnt = floor(uA + F0) + floor(uA - F0);
  float gdir = clamp((dA - dB)*eSc*N/max(TAU*max(r,0.05), 1e-3)*1.2, -1., 1.);
  float cellW = (TAU*max(r, 0.03))/N*0.5;
  return vec4(dmin, mod(cnt, 2.), gdir, cellW);
}

vec3 renderBsTunnel(vec2 uvBase, vec2 tubeP, float tubeZ, float lzE, vec2 scrP, float shortSide,
                    float bendL, float bendMag, vec2 bendDir,
                    float wI, float wV, float wB, float wD, float wK, float wO,
                    float outroFade, float outroHold, float tension, float inhale, float explode,
                    vec4 palW, float dimScale, float isApertureOut, float lookStyle) {
  float sub = uBsA.x, low = uBsA.y, high = uBsA.w;
  float kick = uBsB.x, snare = uBsB.y, hat = uBsB.z, barPos = uBsB.w;
  float barPh = uBsC.x, secE = uBsC.y, dbp = uBsE.z;
  float wIO = clamp(wI + wO*(1. - outroHold), 0., 1.);
  wD = clamp(wD + wO*outroHold, 0., 1.);

  vec2 uv = uvBase;
  { // stage 2: beat-stepped lotus (intro/outro) — eased +20 deg ratchet per beat
    float lw = clamp(wI + wO*(1. - outroHold), 0., 1.);
    float la = uBsI * lw, lc = cos(la), ls = sin(la);
    uv = mat2(lc, -ls, ls, lc)*uv;
  }

  // ---- geometry transforms per section -------------------------------------------------------------------
  float zoom = 1.0 + 0.16*tension + 0.30*inhale + 0.035*kick*wD + 0.02*kick - 0.10*explode;
  uv /= zoom;
  float r = length(uv);
  float ang = atan(uv.y, uv.x);
  uv *= 1.0 + 0.22*inhale*smoothstep(0.0, 0.7, r);
  float rip = wD*(0.020 + 0.012*sub);
  uv *= 1.0 + rip*sin(6.0*ang + 9.0*r - barPos*TAU*0.5) * smoothstep(0.08, 0.35, r);
  uv += wD*0.010*vec2(sin(14.0*uv.y + barPos*TAU), sin(14.0*uv.x - barPos*TAU))*smoothstep(0.1, 0.5, r);
  float tw = (0.9*tension + 0.6*inhale);
  float at = atan(uv.y, uv.x) + tw*log(max(length(uv), 0.03))*0.9;
  uv = length(uv)*vec2(cos(at), sin(at));
  r = length(uv);
  {
    float bph = fract(barPh*4.0);
    float beatPulse = exp(-bph*4.5);
    float bw = wK*clamp(0.70*beatPulse + 0.45*kick + 0.55*sub, 0., 1.3);
    float aw = atan(uv.y, uv.x) + wK*(0.20*beatPulse + 0.10*kick + 0.08*sub)*sin(3.0*r*6.0 + 1.3*sin(ang*2.0) + 2.0*bph);
    float rw = length(uv)*(1.0 + 0.11*bw*sin(ang*5.0 + 10.0*length(uv) + 3.0*bph) + 0.05*wK*beatPulse*sin(16.0*length(uv) - 3.0));
    uv = rw*vec2(cos(aw), sin(aw));
    r = length(uv);
  }

  // ---- lattice parameters per section ----------------------------------------------------------------------
  float N  = 10.0*wIO + 18.0*wV + 22.0*wB + 20.0*wD + 14.0*wK;
  float kL = 1.45*wIO + 2.10*wV + (2.45 + 0.9*tension)*wB + 2.38*wD + 1.25*wK;
  float cL = 0.84;
  vec4 L = bsLat2(uv, max(N, 4.0), kL, cL);
  float dmin = L.x, par = L.y, gdir = L.z, cellW = L.w;
  float prof = smoothstep(0.0, 0.55, dmin/cellW);
  float line = 1. - smoothstep(0.0, 0.20, dmin/cellW);
  float ridge = smoothstep(0.0, 0.10, dmin/cellW)*(1. - smoothstep(0.16, 0.34, dmin/cellW));

  float ringF = abs(fract((log(max(r, 0.02)) - gTravel)*4.2 + 0.15*sin(ang*3.0 + t*0.2)) - .5)*2.;
  float rings = 1. - smoothstep(0.0, 0.07, ringF);
  float filF = abs(fract(ang/TAU*12.0 + 0.35*(log(max(r,0.02)) - gTravel) + 0.1) - .5)*2.;
  float fil = 1. - smoothstep(0.0, 0.045, filF);
  float latW = 1. - 0.55*wK;
  float ghost = max(rings*0.9, fil*0.55);

  float ribF = abs(fract(ang/TAU*18.0 + 0.5) - .5)*2.;
  float ribs = (1. - smoothstep(0.0, 0.08, ribF))*smoothstep(0.18, 0.45, r)*(1. - smoothstep(0.75, 1.0, r));

  // ---- palettes ---------------------------------------------------------------------------------------------
  vec3 ioA = vec3(0.020, 0.025, 0.085), ioB = vec3(0.10, 0.14, 0.30), ioSeam = vec3(0.16, 0.20, 0.38);
  vec3 vA = vec3(0.015, 0.06, 0.32), vB = vec3(0.05, 0.22, 0.70), vAlt = vec3(0.02, 0.30, 0.48), vCyan = vec3(0.25, 0.85, 1.00);
  vec3 bA = vec3(0.10, 0.03, 0.20), bB = vec3(0.30, 0.08, 0.42), bCop = vec3(0.80, 0.38, 0.16), bMag = vec3(0.75, 0.12, 0.55);
  vec3 dBlueA = vec3(0.01, 0.05, 0.40), dBlueB = vec3(0.02, 0.25, 1.00);
  vec3 dOrg = vec3(1.00, 0.42, 0.04), dAmb = vec3(1.00, 0.66, 0.12), dCrim = vec3(0.85, 0.04, 0.08);
  vec3 kBg = vec3(0.012, 0.010, 0.030), kInd = vec3(0.22, 0.16, 0.42), kTau = vec3(0.42, 0.34, 0.28);

  float energy = clamp(0.25 + 0.75*secE, 0., 1.);
  float swap = clamp(uBsF.z, 0., 1.);
  float cpar = mix(par, 1.0 - par, swap);

  // intro/outro cell (pass 7: brightened luminous checker where emissive glow alternates on each swap, crisp no haze)
  vec3 cIO;
  {
    float altL = smoothstep(0.25, 0.75, lookStyle);
    // Two distinct checker colours: A = electric sapphire-cyan, B = luminous violet-indigo (shifted on alt look)
    vec3 colA_dim = mix(vec3(0.025, 0.075, 0.22), vec3(0.06, 0.04, 0.24), altL);
    vec3 colA_lit = mix(vec3(0.14, 0.62, 1.00), vec3(0.55, 0.28, 1.00), altL);
    vec3 colB_dim = mix(vec3(0.055, 0.030, 0.20), vec3(0.025, 0.11, 0.22), altL);
    vec3 colB_lit = mix(vec3(0.62, 0.24, 1.00), vec3(0.10, 0.80, 0.96), altL);
    float coreG = smoothstep(0.18, 0.88, prof);
    float rimG = ridge * 0.85;
    float pulseG = 0.92 + 0.18 * kick;
    // swap=0 -> parity 0 (colA) glows emissively; swap=1 -> glow moves to parity 1 (colB)
    float litA = (1.0 - swap);
    float litB = swap;
    vec3 cellA = mix(colA_dim * (0.35 + 0.65 * prof), colA_lit * (0.42 + 0.78 * coreG) * pulseG + colA_lit * rimG * 0.45, litA);
    vec3 cellB = mix(colB_dim * (0.35 + 0.65 * prof), colB_lit * (0.42 + 0.78 * coreG) * pulseG + colB_lit * rimG * 0.45, litB);
    cIO = mix(cellA, cellB, par);
    vec3 seamLit = mix(colA_lit, colB_lit, swap);
    cIO = mix(cIO, mix(ioSeam, seamLit * 0.85, 0.65), line * 0.65);
    float tz = lzE + gTravel;
    float ta = atan(tubeP.y, tubeP.x);
    vec2 tc = vec2(ta*7.0, tz*5.0);
    vec2 cellE = floor(tc);
    float emb = step(0.985, h21(cellE));
    vec2 cfE = fract(tc) - 0.5;
    float dotE = 1. - smoothstep(0.08, 0.32, length(cfE));
    cIO += vec3(0.95, 0.46, 0.14)*emb*dotE*0.95*smoothstep(0.18, 0.7, r);
  }

  // verse cell (pass 7: brightened checker where emissive glow alternates between the two colours on each swap)
  vec3 cV;
  {
    float altV = smoothstep(0.25, 0.75, lookStyle);
    vec3 vColA_dim = mix(vec3(0.02, 0.08, 0.32), vec3(0.04, 0.14, 0.36), altV);
    vec3 vColA_lit = mix(vec3(0.14, 0.52, 1.00), vec3(0.32, 0.38, 1.00), altV);
    vec3 vColB_dim = mix(vec3(0.02, 0.18, 0.30), vec3(0.02, 0.22, 0.26), altV);
    vec3 vColB_lit = mix(vec3(0.08, 0.88, 0.98), vec3(0.12, 0.94, 0.78), altV);
    float coreV = smoothstep(0.16, 0.88, prof);
    float rimV = ridge * 0.80;
    float pulseV = 0.94 + 0.18 * kick + 0.10 * snare;
    float litA = (1.0 - swap);
    float litB = swap;
    vec3 cellA = mix(vColA_dim * (0.38 + 0.62 * prof), vColA_lit * (0.45 + 0.75 * coreV) * pulseV + vColA_lit * rimV * 0.42, litA);
    vec3 cellB = mix(vColB_dim * (0.38 + 0.62 * prof), vColB_lit * (0.45 + 0.75 * coreV) * pulseV + vColB_lit * rimV * 0.42, litB);
    cV = mix(cellA, cellB, par);
    vec3 seamV = mix(vColA_lit, vColB_lit, swap);
    cV = mix(cV, mix(vCyan * 0.78, seamV, 0.55), line * 0.75);
    cV += mix(vCyan, seamV, 0.45) * ribs * 0.22;
  }

  // buildup cell
  float coreT = tension*(1. - smoothstep(0.05, 0.55, r));
  vec3 cB = mix(bA, bB, prof);
  cB = mix(cB, mix(bCop*0.55, bCop, prof), (1. - cpar)*(0.35 + 0.55*tension));
  cB = mix(cB, bMag, coreT*0.55*prof);
  cB = mix(cB, mix(bCop, bMag, 0.5), line*0.7);

  // drop cell
  float hueCyc = 0.5 + 0.5*sin(barPos*TAU*0.25);
  vec3 warm = mix(dCrim, dOrg, prof);
  warm = mix(warm, dAmb, prof*prof*0.7);
  warm = mix(warm, mix(dOrg, dCrim, 0.6), hueCyc*0.55*(1. - prof*0.5));
  vec3 blue = mix(dBlueA, dBlueB, prof);
  float warmPar = mix(1. - par, par, swap);
  vec3 cD = mix(blue, warm, warmPar);
  vec3 ridgeHi = mix(dAmb, vec3(1.0, 0.85, 0.55), 0.3);
  {
    float p1 = palW.y, p2 = palW.z, p3 = palW.w;
    vec3 crCool = mix(vec3(0.16, 0.01, 0.05), vec3(0.55, 0.03, 0.10), prof);
    vec3 crWarm = mix(mix(vec3(0.75, 0.05, 0.06), vec3(1.00, 0.30, 0.06), prof), vec3(1.00, 0.55, 0.18), prof*prof*0.6);
    vec3 c1 = mix(crCool, crWarm, warmPar);
    vec3 cyCool = mix(vec3(0.10, 0.02, 0.32), vec3(0.42, 0.10, 0.85), prof);
    vec3 cyWarm = mix(vec3(0.00, 0.45, 0.60), vec3(0.20, 0.95, 1.00), prof);
    vec3 c2 = mix(cyCool, cyWarm, warmPar);
    vec3 oiCool = mix(vec3(0.04, 0.02, 0.28), vec3(0.16, 0.08, 0.70), prof);
    vec3 oiWarm = mix(mix(vec3(0.95, 0.32, 0.02), vec3(1.00, 0.52, 0.05), prof), vec3(1.00, 0.72, 0.20), prof*prof*0.6);
    vec3 c3 = mix(oiCool, oiWarm, warmPar);
    float ps = max(p1 + p2 + p3, 1e-4);
    vec3 alt = (c1*p1 + c2*p2 + c3*p3)/ps;
    cD = mix(cD, alt, clamp(p1 + p2 + p3, 0., 1.));
    vec3 altRidge = (mix(vec3(1.0, 0.55, 0.25), vec3(1.0, 0.75, 0.45), 0.3)*p1 + vec3(0.70, 0.95, 1.0)*p2 + vec3(1.0, 0.70, 0.30)*p3)/ps;
    ridgeHi = mix(ridgeHi, altRidge, clamp(p1 + p2 + p3, 0., 1.));
  }
  float dir = 0.82 + 0.30*gdir;
  cD *= (0.14 + 0.86*prof)*dir;
  cD *= 1. - line*0.92;
  cD += ridgeHi*ridge*warmPar*0.35;

  // breakdown
  float kPair = 0.5 + 0.5*sin(ang*2.0 + r*4.0);
  float kSw = mix(swap, 1.0 - swap, smoothstep(0.25, 0.75, lookStyle));
  vec3 kIndUse = mix(kInd, vec3(0.16, 0.40, 0.55), smoothstep(0.25, 0.75, lookStyle));
  vec3 kTauUse = mix(kTau, vec3(0.68, 0.44, 0.20), smoothstep(0.25, 0.75, lookStyle));
  vec3 cK = kBg + mix(kIndUse, kTauUse, mix(kPair, 1.0 - kPair, kSw))*ghost*0.85;
  cK += mix(kInd, kTau, cpar)*prof*0.10*latW;
  cK = mix(cK, cK + kInd*0.15, line*latW);

  vec3 col = cIO*wIO + cV*wV + cB*wB + cD*wD + cK*wK;
  float wsum = max(wIO + wV + wB + wD + wK, 1e-3);
  float mood = 0.86*wIO + 0.94*wV + (0.68 + 0.25*tension)*wB + 0.98*wD + 1.05*wK;
  col *= mood/wsum * (0.75 + 0.35*energy);
  col = mix(col, col*col*1.25, 0.35*wD/wsum);
  col *= mix(1.0, 0.50, smoothstep(0.62, 1.08, r));

  // ---- centre hub & inhale (outer tunnel only; no fixed-orange haze when aperture is open) ----
  vec3 hub = vec3(0.02, 0.02, 0.05);
  hub = mix(hub, vec3(0.10, 0.05, 0.03), wD + 0.5*wB);
  col = mix(hub, col, smoothstep(0.028, 0.100, r));
  col *= 1.0 - 0.82*inhale*smoothstep(0.08, 0.50, r);
  if (isApertureOut < 0.5) {
    float pin = exp(-pow(r/(0.045 - 0.018*inhale), 2.0));
    col += vec3(1.0, 0.48, 0.12)*pin*inhale*1.4;
    col += vec3(0.9, 0.30, 0.08)*exp(-pow(r/0.13, 2.0))*inhale*0.25;
  }

  // ---- drop explosion ----
  float exR = 0.05 + 0.95*(1. - explode);
  float exRingThin = exp(-pow((r - exR)/0.035, 2.0))*explode;
  col += mix(vec3(1.0, 0.55, 0.12), vec3(1.0, 0.25, 0.08), 0.5)*exRingThin*0.55*(0.25 + 0.75*smoothstep(0.0, 0.5, dot(col, vec3(0.3,0.5,0.2))));
  col *= 1.0 + 0.45*explode;
  col += vec3(1.0, 0.45, 0.10)*exp(-pow(r/0.22, 2.0))*explode*0.12*smoothstep(0.0, 0.4, dot(col, vec3(0.3,0.5,0.2)));

  // ---- HIT: kick ----
  float kAmp = kick*(1. - 0.6*inhale);
  float inhQuiet = 1. - 0.92*smoothstep(0.0, 0.25, inhale);
  float ringR = 0.08 + 0.70*(1. - kick);
  float shock = exp(-pow((r - ringR)/0.045, 2.0))*kAmp;
  float shock2 = exp(-pow((r - ringR*0.82)/0.025, 2.0))*kAmp;
  float kOpen = 1. - 0.80*explode;
  col += vec3(1.0, 0.50, 0.10)*shock*mix(0.55, 0.85, kOpen)*(0.35 + 0.65*smoothstep(0.0, 0.45, dot(col, vec3(0.3,0.5,0.2))));
  col += vec3(1.0, 0.20, 0.06)*shock2*0.45;
  float bloom = exp(-pow(r/0.22, 2.0))*kAmp;
  col += mix(vec3(0.95, 0.22, 0.05), vec3(1.0, 0.55, 0.10), 0.5)*bloom*mix(0.30, 0.75, kOpen)*smoothstep(0.0, 0.30, dot(col, vec3(0.3,0.5,0.2)));
  col *= 1.0 + mix(0.46, 0.30, kOpen)*kAmp*exp(-pow(r/0.30, 2.0));
  col *= 1.0 + 0.17*kAmp*smoothstep(0.15, 0.7, r);

  // ---- HIT: snare ----
  float rim = smoothstep(0.50, 0.70, r)*(1. - smoothstep(0.88, 1.05, r));
  vec3 ice = vec3(0.75, 0.95, 1.00);
  float snr = snare*inhQuiet*(1. - 0.5*kick)*(0.30 + 0.70*clamp(wD + 0.6*wB + 0.5*wV, 0., 1.));
  col += ice*ridge*snr*0.70;
  col += vec3(0.90, 0.98, 1.00)*rim*snr*(0.15 + 0.85*ridge)*0.55;
  col = mix(col, col*vec3(0.78, 0.94, 1.18), 0.30*snr);

  // ---- HIT: hat ----
  float outer = smoothstep(0.55, 0.85, r);
  vec2 gp = gl_FragCoord.xy;
  float tipBand = smoothstep(0.30, 0.42, r);
  float hatIso = hat*(1. - 0.55*kick)*(1. - 0.45*snare)*inhQuiet;
  vec2 cellP = floor(gp/7.0);
  float ghP = h21(cellP + floor(t*30.0)*0.917);
  vec2 cfP = fract(gp/7.0) - 0.5;
  float pinDot = step(0.86, ghP)*(1. - smoothstep(0.06, 0.24, length(cfP)));
  float edgeMask = max(ridge, line);
  col += vec3(1.0, 0.98, 0.92)*pinDot*edgeMask*tipBand*hatIso*5.5;
  float star = step(0.93, ghP)*(1. - smoothstep(0.02, 0.16, length(cfP)));
  col += vec3(1.0, 1.0, 0.95)*star*edgeMask*tipBand*hatIso*3.0;
  float micro = 0.5 + 0.5*sin(ang*90.0 + r*160.0 + t*20.0);
  col += vec3(0.85, 0.92, 1.0)*micro*ridge*outer*hatIso*0.20;

  col *= 1.0 + 0.04*dbp*wD;
  col *= 1.0 + 0.06*low;
  col *= 1.0 - 0.88*outroFade;
  col *= 1.0 + 0.18*wI + 0.55*wK + 1.10*wO*smoothstep(0.15, 0.6, outroFade);

  // ---- stage 2e: polished metallic cells; pulses make the metal shine ----
  {
    float dn = dmin/max(cellW, 1e-4);
    vec2 gdm = vec2(dFdx(dmin), dFdy(dmin));
    float gln = length(gdm);
    vec2 inward = gln > 1e-7 ? gdm/gln : vec2(0.0);
    float slope = (1.0 - smoothstep(0.10, 0.50, dn))*1.6;
    vec3 Nm = normalize(vec3(-inward*slope, 1.0));
    vec3 Hk = uBsKey.xyz;
    float nh = max(Nm.z, 0.0), nh2 = nh*nh;
    float nh4 = nh2*nh2, nh8 = nh4*nh4, nh16 = nh8*nh8;
    float spH = nh16*nh16*nh4;
    float spK = pow(max(dot(Nm, Hk), 0.0), 22.0);
    vec3 Rm = vec3(2.0*Nm.z*Nm.xy, 2.0*Nm.z*Nm.z - 1.0);
    float tzE = lzE + gTravel;
    float taE = atan(tubeP.y, tubeP.x);
    float env = 0.5 + 0.5*sin(5.0*Rm.x + 3.0*Rm.y + 2.0*taE + 1.7*tzE);
    float st = 0.5 + 0.5*sin(11.0*Rm.y + 4.0*tzE + 1.3*Rm.x);
    st *= st; st *= st;
    float streak = st*st;
    float fr1 = 1.0 - max(Nm.z, 0.0);
    float fres = fr1*fr1*fr1;
    float mx = max(max(col.r, col.g), max(col.b, 1e-3));
    vec3 tint = mix(vec3(1.0), col/mx, 0.80);
    float kShine = kick*(1.0 + 1.3*wD) + 0.8*explode;
    float specGain = 0.30 + 1.25*kShine;
    float sw = 0.5 + 0.5*cos(taE*2.0 + tzE*2.5 - t*3.0);
    float snGlint = snare*pow(sw, 6.0);
    float hcell = h21(floor(vec2(taE*14.0, tzE*9.0)) + floor(t*24.0)*0.37);
    float hatSp = hat*ridge*step(0.80, hcell);
    float metal = (spH*0.55 + spK*0.45)*specGain + (env*0.10 + streak*0.22)*(0.7 + 0.9*kShine) + fres*0.18;
    metal += snGlint*(0.35 + spK + spH)*1.1;
    float body = smoothstep(0.0, 0.16, dn);
    vec3 spec = tint*metal*body;
    spec += vec3(1.0, 0.98, 0.92)*hatSp*0.9*body;
    col = col*(0.78 + 0.22*prof) + spec*0.85;
    col = mix(col, col*0.12, line*0.6);
  }
  // ---- stage 2d: bend shading ----
  if (bendL > 1e-5) {
    vec2 nwall = length(tubeP) > 1e-4 ? tubeP/length(tubeP) : vec2(0.);
    float side = dot(nwall, bendDir);
    float inner = smoothstep(-0.15, 0.75, side);
    float outerS = smoothstep(0.15, 0.85, -side);
    float radial = smoothstep(0.03, 0.28, length(tubeP));
    float shade = 1.0 - 0.34*bendMag*inner*radial + 0.18*bendMag*outerS*radial;
    shade += 0.08*bendMag*outerS*smoothstep(0.28, 0.55, length(scrP));
    col *= shade;
  }
  // ---- stage 2e: sharp infinitely deep centre ----
  {
    float rp = length(tubeP);
    float dim = exp(-0.78*max(lzE - 0.7, 0.0));
    float pinR = 0.025*shortSide;
    float pin = smoothstep(pinR*0.40, pinR, rp);
    float cellPx = cellW*res.y/max(zoom, 0.1);
    float detail = smoothstep(0.6, 1.6, cellPx);
    float lum = dot(col, vec3(0.333));
    col = mix(vec3(lum), col, 0.35 + 0.65*detail);
    col *= mix(1.0, detail, 0.35);
    col *= dim*pin;
  }
  return col * dimScale;
}

// ---- Stage 3a pass 7: 5 chrome variants on pass 5 full-frame tunnel (no eye/lens mask, no 3.5m layer) ----
float cbHash(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}
// Depth-biased light threshold: balanced near-camera floor so outer edges stay richly lit (no black side voids)
float cbLitThr(float lz, int vIdx) {
  float d = smoothstep(0.15, 2.5, lz);
  if (vIdx == 1) return mix(0.968, 0.935, d);      // blue/white fine + spirals
  if (vIdx == 2) return mix(0.962, 0.930, d);      // magenta/teal chunky + kick rings
  if (vIdx == 3) return mix(0.958, 0.932, d);      // amber/white slabs + deep relief + slow roll
  if (vIdx == 4) return mix(0.966, 0.934, d);      // green/cyan tiles + spirals
  return mix(0.965, 0.936, d);                     // 0: red/cyan classic
}

vec3 cbVariantTint(int vIdx, float hc) {
  if (vIdx == 1) { // blue / white
    if (hc < 0.52) return vec3(0.10, 0.48, 1.00);
    if (hc < 0.86) return vec3(0.86, 0.94, 1.00);
    return vec3(0.06, 0.82, 1.00);
  }
  if (vIdx == 2) { // magenta / teal
    if (hc < 0.50) return vec3(1.00, 0.12, 0.68);
    if (hc < 0.88) return vec3(0.04, 0.90, 0.78);
    return vec3(0.92, 0.86, 1.00);
  }
  if (vIdx == 3) { // amber / white
    if (hc < 0.58) return vec3(1.00, 0.58, 0.08);
    if (hc < 0.90) return vec3(1.00, 0.95, 0.86);
    return vec3(1.00, 0.34, 0.05);
  }
  if (vIdx == 4) { // green / cyan
    if (hc < 0.50) return vec3(0.10, 0.96, 0.42);
    if (hc < 0.88) return vec3(0.04, 0.86, 1.00);
    return vec3(0.84, 1.00, 0.92);
  }
  // 0: red / cyan classic
  if (hc < 0.38) return vec3(1.00, 0.06, 0.10);
  if (hc < 0.72) return vec3(0.02, 0.84, 1.00);
  if (hc < 0.86) return vec3(0.90, 0.94, 1.00);
  if (hc < 0.96) return vec3(0.12, 0.34, 1.00);
  return vec3(1.00, 0.46, 0.06);
}

bool cbIsPatternLit(vec2 id, float cbThr, int vIdx, float kick) {
  float hl = cbHash(id + vec2(19.31, 7.13));
  if (hl > cbThr) return true;
  if (vIdx == 1) { // spiral strips
    float s1 = mod(id.x + id.y * 2.0, 9.0);
    float s2 = mod(id.x - id.y * 2.0 + 90.0, 9.0);
    if ((s1 < 0.5 || s2 < 0.5) && hl > cbThr - 0.16) return true;
  } else if (vIdx == 2) { // rings that pulse on kicks
    if (mod(id.y, 5.0) < 0.5 && hl > 0.60 - 0.22 * kick) return true;
  } else if (vIdx == 4) { // double spiral strips + scatter
    float sp = mod(id.x - id.y * 1.0 + 80.0, 7.0);
    if (sp < 0.5 && hl > cbThr - 0.14) return true;
  }
  return false;
}

vec3 cbLightCol(vec2 id, float kick, float snare, float hat, float tt, float cbThr, int vIdx) {
  if (cbIsPatternLit(id, cbThr, vIdx, kick)) {
    float hc = cbHash(id * 2.17 + vec2(41.7, 13.9));
    vec3 lc = cbVariantTint(vIdx, hc);
    float swap = clamp(uBsF.z, 0.0, 1.0);
    float isSec = step(0.50, hc);
    float swapGlow = mix(mix(1.34, 0.66, isSec), mix(0.66, 1.34, isSec), swap);
    float pulse = (hc < 0.50 ? (1.00 + 0.45 * kick) : (1.00 + 0.45 * snare + 0.20 * kick)) * swapGlow;
    if (vIdx == 2 && mod(id.y, 5.0) < 0.5) pulse = (0.88 + 0.95 * kick) * (0.80 + 0.40 * swapGlow);
    return lc * pulse;
  }
  if (hat > 0.18) {
    float tf = floor(tt * 16.0);
    float hf = cbHash(id + vec2(tf * 3.7, tf * 7.1));
    if (hf > 0.975) return vec3(0.92, 0.95, 1.00) * (0.80 * hat);
  }
  return vec3(0.0);
}

vec3 renderChromeBlocks(vec2 uvBase, vec2 tubeP, float tubeZ, float lzE, vec2 scrP, float shortSide,
                        float bendL, float bendMag, vec2 bendDir,
                        float tension, float inhale, float explode, float dimScale, float varF) {
  int vIdx = int(floor(varF + 0.5));
  float kick = uBsB.x, snare = uBsB.y, hat = uBsB.z;

  // Variant geometry: keep same family, distinct block proportions & relief
  float NCOL = 30.0;
  float ZSCALE = 5.2;
  vec2 cellHalf = vec2(0.41, 0.37);
  float reliefK = 1.16;
  float rollExtra = 0.0;
  if (vIdx == 1) { NCOL = 40.0; ZSCALE = 6.8; cellHalf = vec2(0.40, 0.36); reliefK = 1.06; }       // fine small blocks
  else if (vIdx == 2) { NCOL = 20.0; ZSCALE = 3.8; cellHalf = vec2(0.42, 0.38); reliefK = 1.28; }  // chunky tall blocks
  else if (vIdx == 3) { NCOL = 16.0; ZSCALE = 6.2; cellHalf = vec2(0.44, 0.34); reliefK = 1.34; rollExtra = t * 0.16; } // horizontal slabs + deeper relief + slow roll
  else if (vIdx == 4) { NCOL = 32.0; ZSCALE = 5.4; cellHalf = vec2(0.41, 0.39); reliefK = 1.18; }  // square tiles

  float ta = atan(uvBase.y, uvBase.x) + rollExtra;
  float aCoord = mod((ta / TAU + 0.5) * NCOL, NCOL);
  float travelLog = gChromeTravel * (2.45 / 5.2);
  float zCoord = (lzE + travelLog) * ZSCALE;
  float litThr = cbLitThr(lzE, vIdx);

  // 8-step front-to-back 2.5D extrusion
  bool hit = false;
  vec2 hitId = vec2(0.0);
  float hitH = 0.0;

  for (int s = 0; s < 8; s++) {
    float fs = float(s);
    float hTest = 0.97 - fs * 0.125;
    float zOff = -reliefK * hTest;
    vec2 gPos = vec2(aCoord, zCoord + zOff);
    vec2 cid = floor(gPos);
    cid.x = mod(cid.x, NCOL);
    vec2 cf = fract(gPos) - 0.5;
    float h = cbHash(cid + vec2(3.17, 11.41));
    float isLit = cbIsPatternLit(cid, litThr, vIdx, kick) ? 1.0 : 0.0;
    float hh = clamp((h - 0.18) / 0.82, 0.0, 1.0);
    hh = 0.12 + 0.88 * hh * hh * (3.0 - 2.0 * hh) * (0.55 + 0.45 * hh);
    if (h < 0.18 && isLit < 0.5) hh = 0.02;
    hh = max(hh, 0.58 * isLit);
    float hEff = clamp(hh + 0.04 * kick * hh, 0.02, 0.99);
    if (hEff >= hTest && abs(cf.x) < cellHalf.x && abs(cf.y) < cellHalf.y) {
      hit = true;
      hitId = cid;
      hitH = hEff;
      break;
    }
  }

  vec3 col = vec3(0.002, 0.0025, 0.0035);
  if (hit) {
    // 100% analytic top/side classification & continuous local coords (zero terrace/step banding)
    vec2 topPos = vec2(aCoord, zCoord - reliefK * hitH);
    float dxA = topPos.x - hitId.x;
    dxA -= NCOL * floor(dxA / NCOL + 0.5);
    vec2 fTop = vec2(dxA, topPos.y - hitId.y) - 0.5;
    float ox = abs(fTop.x) - cellHalf.x;
    float oy = abs(fTop.y) - cellHalf.y;
    bool onTop = (ox < 0.0 && oy < 0.0);
    bool isSide = !onTop;
    float outside = max(max(ox, oy), 0.0);

    vec2 hitF = clamp(fTop, -cellHalf, cellHalf);
    float bx = cellHalf.x - abs(hitF.x);
    float by = cellHalf.y - abs(hitF.y);
    float edgeDist = min(bx, by);

    vec3 selfLight = cbLightCol(hitId, kick, snare, hat, t, litThr, vIdx);
    vec2 nxy = vec2(sign(hitF.x) * smoothstep(cellHalf.x * 0.65, cellHalf.x, abs(hitF.x)),
                    sign(hitF.y) * smoothstep(cellHalf.y * 0.62, cellHalf.y, abs(hitF.y)));
    if (isSide) {
      vec2 nSide = ox > oy ? vec2(sign(fTop.x), 0.0) : vec2(0.0, sign(fTop.y));
      nxy = nSide * 0.85;
    }
    float bev = (1.0 - smoothstep(0.012, 0.060, edgeDist)) * (isSide ? 0.14 : 1.0);
    vec3 Nm = normalize(vec3(nxy * 0.85, isSide ? 0.40 : 1.0));

    float hShade = 0.55 + 0.45 * hitH;
    vec3 albedo = (isSide ? vec3(0.032, 0.036, 0.044) : vec3(0.060, 0.066, 0.080)) * hShade;

    // Sleek gunmetal base + crisp specular catch so blocks read edge-to-edge across full 9:16 frame
    vec3 Hk = uBsKey.xyz;
    float keySpec = pow(max(dot(Nm, Hk), 0.0), 34.0) * (isSide ? 0.14 : 0.30);
    vec3 varAmb = mix(cbVariantTint(vIdx, 0.25), cbVariantTint(vIdx, 0.75), 0.5);
    col = albedo * 0.28 + mix(vec3(0.62, 0.70, 0.82), varAmb, 0.35) * (keySpec * 0.55 + bev * 0.09);

    vec3 irr = vec3(0.0);
    vec3 specC = vec3(0.0);
    float bevelLit = 0.0;
    for (int dy = -3; dy <= 3; dy++) {
      for (int dx = -4; dx <= 4; dx++) {
        vec2 nid = vec2(mod(hitId.x + float(dx) + NCOL, NCOL), hitId.y + float(dy));
        bool cand = cbIsPatternLit(nid, litThr, vIdx, kick);
        if (!cand && hat > 0.18) {
          float tf = floor(t * 16.0);
          cand = cbHash(nid + vec2(tf * 3.7, tf * 7.1)) > 0.975;
        }
        if (!cand) continue;
        vec3 lc = cbLightCol(nid, kick, snare, hat, t, litThr, vIdx);
        if (dot(lc, vec3(1.0)) < 0.01) continue;
        vec2 off = vec2(float(dx), float(dy)) - hitF;
        float d2 = dot(off * vec2(1.0, 1.05), off * vec2(1.0, 1.05));
        float fall = 1.0 / (1.0 + 0.30 * d2);
        fall *= 1.0 - smoothstep(15.0, 24.0, d2);
        vec3 Ldir = normalize(vec3(off, 0.55 + 0.35 * (1.0 - hitH)));
        float ndl = max(dot(Nm, Ldir), 0.0);
        vec3 Hn = normalize(Ldir + vec3(0.0, 0.0, 1.0));
        float sp = pow(max(dot(Nm, Hn), 0.0), 24.0);
        float sideK = isSide ? 0.55 : 1.0;
        float wht = smoothstep(0.55, 0.85, min(lc.r, min(lc.g, lc.b)) / max(max(lc.r, max(lc.g, lc.b)), 1e-3));
        float diffK = mix(1.0, 0.30, wht);
        irr += lc * fall * (0.24 + 0.76 * ndl) * sideK * diffK;
        specC += lc * fall * sp * (isSide ? 1.1 : 2.2);
        bevelLit += dot(lc, vec3(0.333)) * fall;
      }
    }
    float flare = 1.0 + 1.6 * kick + 0.5 * snare;
    col += albedo * irr * 24.0;
    col += irr * 0.095 * (isSide ? 0.55 : 1.0);
    col += specC * 0.85 * flare;
    vec3 bevTint = irr / max(dot(irr, vec3(0.333)) * 3.0, 1e-3);
    col += mix(vec3(0.55, 0.60, 0.70), bevTint, 0.75) * bev * min(bevelLit * 1.6, 1.2) * (0.55 + 0.45 * flare * 0.5) * (isSide ? 0.55 : 1.0);

    if (dot(selfLight, vec3(1.0)) > 0.01 && !isSide) {
      vec2 q = hitF / cellHalf;
      float dc = length(q);
      float big = step(0.72, cbHash(hitId + vec2(5.7, 2.3))) * (1.0 - smoothstep(0.2, 1.1, lzE));
      float cs = mix(0.62, 1.15, big);
      float core = 1.0 - smoothstep(0.13 * cs, 0.24 * cs, dc);
      float halo = 1.0 - smoothstep(0.20 * cs, 0.60 * cs, dc);
      vec3 lamp = mix(selfLight * 1.7, vec3(1.0, 0.99, 0.98) * 2.1, core);
      vec3 body = col + selfLight * (0.28 + 0.35 * halo);
      col = mix(body, lamp, max(core, halo * 0.85));
      col += selfLight * bev * 0.25;
    }
    if (!isSide) col *= smoothstep(0.0, 0.012, edgeDist);
    else {
      float bevelU = smoothstep(0.0, 0.22, outside);
      bevelU = bevelU * bevelU * (3.0 - 2.0 * bevelU);
      col *= mix(0.58, 0.32, bevelU);
    }
  }

  if (bendMag > 0.02) {
    float side = dot(tubeP, bendDir) / max(length(tubeP), 1e-4);
    float innerWall = smoothstep(-0.2, 0.8, side);
    col *= 1.0 + bendMag * (0.14 * innerWall - 0.10 * (1.0 - innerWall));
  }

  col *= 1.0 - 0.55 * inhale;
  {
    float lum = dot(col, vec3(0.2126, 0.7152, 0.0722));
    float knee = 1.0 / (1.0 + 1.35 * max(lum - 0.16, 0.0));
    knee = mix(knee, 1.0, smoothstep(0.50, 0.78, lum));
    col *= knee;
  }

  // Pass 5 background: faint warm orange point light off-axis, upper-left, for depth
  {
    vec2 op = scrP - vec2(-0.34, 0.40) * shortSide;
    float og = exp(-dot(op, op) * 9.0);
    col += vec3(1.00, 0.46, 0.10) * og * 0.055;
  }

  // Pass 5 star-field layer at R_outer = 1.667 R — full-frame edge-to-edge (NO elliptical/corner eye mask!)
  {
    float gapMask = hit ? (1.0 - smoothstep(0.03, 0.14, hitH)) : 1.0;
    if (gapMask > 0.002) {
      const float R_OUT = 1.667;
      float zOut = tubeZ * R_OUT;
      float lzOut = log(max(zOut, 1e-3));
      float taO = atan(uvBase.y, uvBase.x) + rollExtra;
      const float SA = 46.0;
      const float SZ = 7.5;
      vec2 sp = vec2(mod((taO / TAU + 0.5) * SA, SA), (lzOut + travelLog) * SZ);
      vec2 sid = floor(sp);
      sid.x = mod(sid.x, SA);
      float hs = cbHash(sid + vec2(11.3, 27.9));
      float midD = smoothstep(0.15, 1.1, lzOut) * (1.0 - smoothstep(1.8, 3.2, lzOut));
      float dens = mix(0.62, 0.30, smoothstep(0.2, 3.0, lzOut)) - 0.16 * midD;
      if (hs > dens) {
        vec2 jit = vec2(cbHash(sid + vec2(3.7, 8.1)), cbHash(sid + vec2(9.2, 1.4))) * 0.7 + 0.15;
        vec2 d = fract(sp) - jit;
        vec2 fw = vec2(length(vec2(dFdx(sp.x), dFdy(sp.x))), length(vec2(dFdx(sp.y), dFdy(sp.y))));
        vec2 dpx = d / max(fw, vec2(1e-5));
        float rpx = length(dpx);
        float core = 1.0 - smoothstep(0.55, 1.45, rpx);
        float halo = (1.0 - smoothstep(1.2, 3.0, rpx)) * 0.22;
        float hc = cbHash(sid + vec2(17.1, 5.5));
        vec3 tint = mix(vec3(1.0), cbVariantTint(vIdx, hc), 0.28);
        float tw = 1.0 + 0.35 * hat * (cbHash(sid + vec2(floor(t * 12.0) * 0.37, 4.2)) - 0.5) * 2.0;
        float bri = (3.15 + 0.90 * kick) * tw;
        float rpS = length(tubeP);
        float starFade = smoothstep(0.045 * shortSide, 0.13 * shortSide, rpS) * exp(-0.55 * max(lzE - 1.3, 0.0));
        col += tint * (core + halo) * bri * gapMask * starFade;
      }
    }
  }

  float rp = length(tubeP);
  float dim = exp(-0.30 * max(lzE - 1.55, 0.0));
  float pinR = 0.036 * shortSide;
  float pin = smoothstep(pinR * 0.40, pinR, rp);
  return col * dim * pin * dimScale;
}

// ---- Stage 3a pass 9: Three YT-inspired chrome-tube looks (A=5, B=6, C=7) + 1.667R dots layer ----
// Pass 11: metallic palette transfer; preserves each original colour's brightness and highlight
vec3 ytTint(vec3 c, vec3 baseTint) {
  float hi = max(c.r, max(c.g, c.b));
  float lo = min(c.r, min(c.g, c.b));
  float white = clamp(lo / max(hi, 1e-4), 0.0, 1.0);
  return mix(baseTint, vec3(1.0), white) * hi;
}

uniform vec4 uYtPal0[20];
uniform vec4 uYtPal1[20];


vec3 renderYtLook(vec2 uvBase, vec2 tubeP, float tubeZ, float lzE, vec2 scrP, float shortSide,
                  float bendL, float bendMag, vec2 bendDir,
                  float tension, float inhale, float explode, float dimScale, float varF,
                  vec4 yP0, vec4 yP1, vec4 yC0, vec4 yC1, vec4 yC2, int ySlot) {
  int vIdx = int(yP0.y + 0.5);
  float kick = uBsB.x, snare = uBsB.y, hat = uBsB.z, barPos = uBsB.w;
  float downbeat = uBsE.z;
  float swap = clamp(uBsF.z, 0.0, 1.0);
  float rp = length(tubeP);
  float px = 1.0 / res.y;
  float travelLog = gChromeTravel * (2.45 / 5.2);
  vec3 col = vec3(0.002, 0.0025, 0.004);
  vec3 dotTint = vec3(1.0);
  float gapMask = 1.0;

  if (vIdx == 5) {
    // ---- Look A (YT 2:14:35): Kaleidoscope-mirrored black tunnel, red neon rays, 3-beat dot/ring/arc cycle ----
    vec3 ypA0;
    vec3 ypA1;
    vec3 ypA2;
    vec3 ypA3;
    vec3 ypA4;
    vec3 ypA5;
    vec3 ypA6;
    vec3 ypA7;
    vec3 ypA8;
    vec3 ypA9;
    vec3 ypA10;
    vec3 ypA11;
    vec3 ypA12;
    vec3 ypA13;
    vec3 ypA14;
    vec3 ypA15;
    vec3 ypA16;
    vec3 ypA17;
    vec3 ypA18;
    vec3 ypA19;
    if (ySlot == 0) {
      ypA0 = uYtPal0[0].xyz;
      ypA1 = uYtPal0[1].xyz;
      ypA2 = uYtPal0[2].xyz;
      ypA3 = uYtPal0[3].xyz;
      ypA4 = uYtPal0[4].xyz;
      ypA5 = uYtPal0[5].xyz;
      ypA6 = uYtPal0[6].xyz;
      ypA7 = uYtPal0[7].xyz;
      ypA8 = uYtPal0[8].xyz;
      ypA9 = uYtPal0[9].xyz;
      ypA10 = uYtPal0[10].xyz;
      ypA11 = uYtPal0[11].xyz;
      ypA12 = uYtPal0[12].xyz;
      ypA13 = uYtPal0[13].xyz;
      ypA14 = uYtPal0[14].xyz;
      ypA15 = uYtPal0[15].xyz;
      ypA16 = uYtPal0[16].xyz;
      ypA17 = uYtPal0[17].xyz;
      ypA18 = uYtPal0[18].xyz;
      ypA19 = uYtPal0[19].xyz;
    } else {
      ypA0 = uYtPal1[0].xyz;
      ypA1 = uYtPal1[1].xyz;
      ypA2 = uYtPal1[2].xyz;
      ypA3 = uYtPal1[3].xyz;
      ypA4 = uYtPal1[4].xyz;
      ypA5 = uYtPal1[5].xyz;
      ypA6 = uYtPal1[6].xyz;
      ypA7 = uYtPal1[7].xyz;
      ypA8 = uYtPal1[8].xyz;
      ypA9 = uYtPal1[9].xyz;
      ypA10 = uYtPal1[10].xyz;
      ypA11 = uYtPal1[11].xyz;
      ypA12 = uYtPal1[12].xyz;
      ypA13 = uYtPal1[13].xyz;
      ypA14 = uYtPal1[14].xyz;
      ypA15 = uYtPal1[15].xyz;
      ypA16 = uYtPal1[16].xyz;
      ypA17 = uYtPal1[17].xyz;
      ypA18 = uYtPal1[18].xyz;
      ypA19 = uYtPal1[19].xyz;
    }
    float ta = atan(uvBase.y, uvBase.x);
    float secA = TAU / yP0.x;
    float aM = abs(mod(ta + TAU, secA) - 0.5 * secA) / (0.5 * secA); // [0,1] mirrored in 8 sectors
    float zA = lzE + travelLog;

    // Dark metallic ribbed tube base so edges read cleanly
    float rib = smoothstep(0.06, 0.0, abs(fract(aM * yP1.y) - 0.5));
    float seam = smoothstep(0.08, 0.0, abs(fract(zA * 3.0) - 0.5));
    col += ypA0 * (rib * 0.7 + seam * 0.5 + 0.30);

    // Long thin red neon rays shooting outward along mirrored spokes
    float dRay1 = abs(aM - 0.22);
    float dRay2 = abs(aM - 0.72);
    float rayW = (0.020 + 0.018 * smoothstep(2.0, 0.4, lzE)) * yP0.w;
    float r1 = exp(-((dRay1 / rayW)*(dRay1 / rayW)));
    float r2 = exp(-((dRay2 / (rayW * 1.15))*(dRay2 / (rayW * 1.15))));
    float rayPulse = 0.55 + 0.45 * sin(zA * 5.0 - aM * 3.0);
    float raySeg = smoothstep(0.10, 0.45, fract(zA * 0.55 + 0.25));
    float rayMask = max(r1 * (0.65 + 0.35 * raySeg), r2 * 0.75 * rayPulse);
    vec3 neonRed = ypA1;
    vec3 hotPink = ypA2;
    col += mix(neonRed, hotPink, smoothstep(0.65, 0.98, rayMask)) * rayMask * (1.05 + 0.55 * kick) * mix(1.15, 0.88, swap);

    // 3-beat cycle at fixed tube depths rushing outward: 0 = white dot ring, 1 = thin red ticked ring, 2 = thick red arc blocks
    float wCoord = zA * 0.82 * yP1.x + floor(barPos) * 0.0;
    float wid = floor(wCoord);
    float wf = fract(wCoord);
    float phase = mod(wid, 3.0);
    if (yP1.w > 0.5) {
      // Variant burst rhythms: alternate or repeat the three metallic ring types
      if (yP1.w < 1.5) { float q = mod(wid, 2.0); phase = q < 0.5 ? 0.0 : 2.0; }
      else if (yP1.w < 2.5) { float q = mod(wid, 3.0); phase = q < 0.5 ? 1.0 : 2.0; }
      else if (yP1.w < 3.5) { float q = mod(wid, 4.0); phase = q < 1.5 ? 0.0 : (q < 2.5 ? 1.0 : 2.0); }
      else if (yP1.w < 4.5) { float q = mod(wid, 4.0); phase = q < 0.5 ? 2.0 : (q < 2.5 ? 0.0 : 1.0); }
      else { float q = mod(wid, 2.0); phase = q < 0.5 ? 1.0 : 2.0; }
    }
    float dRing = abs(wf - 0.5);
    if (phase < 0.5) {
      // Beat 1: burst ring of bright white-pink dots around the centre
      float dAng = fract(aM * yP1.z) - 0.5;
      float dotR = length(vec2(dAng * 1.35, (wf - 0.5) * 4.2));
      float dCore = 1.0 - smoothstep(0.10, 0.24, dotR);
      float dGlow = exp(-dotR * dotR * 6.5);
      // Pass 10b: metallic beads - sphere normal, specular, bevel rim, dark lower edge (thickness), dark-to-bright gradient
      float amp = (0.90 + 0.55 * kick + 0.35 * snare) * mix(0.90, 1.25, swap);
      float bead = 1.0 - smoothstep(0.20, 0.27, dotR);
      if (dotR < 0.27) {
      vec2 dq = vec2(dAng * 1.35, (wf - 0.5) * 4.2);
      // pass 10c: bead shading only where the bead is drawn (dotR < 0.27); outside, bead = 0 so these terms are unused
      float diff = 0.0, specB = 0.0, nz = 0.0;
      vec2 nxy = vec2(0.0);
      if (dotR < 0.30) {
        float rr = clamp(dotR / 0.24, 0.0, 1.0);
        nxy = dq / max(dotR, 1e-3) * rr;
        nz = sqrt(max(0.0, 1.0 - dot(nxy, nxy)));
        vec3 nrm = vec3(nxy, nz);
        diff = clamp(dot(nrm, vec3(-0.45113, 0.55138, 0.70176)), 0.0, 1.0);
        specB = pow(clamp(dot(nrm, vec3(-0.35046, 0.45059, 0.82107)), 0.0, 1.0), 18.0);
      }
      float bevelB = smoothstep(0.13, 0.20, dotR) * bead;                 // raised rim
      float thickB = bevelB * clamp(0.5 + 0.5 * (nxy.y) * -1.0, 0.0, 1.0); // lower side face darker
      float grad = 0.08 + 0.92 * diff;                                     // dark-to-bright across the bead
      vec3 base = mix(ypA3, ypA4, dCore);
      vec3 metalB = base * grad * (0.55 + 0.75 * nz);
      metalB *= 1.0 - 0.70 * thickB;
      metalB += ypA5 * bevelB * (0.35 + 0.65 * diff) * 0.9;
      metalB += ypA6 * specB * 2.6;
      col += metalB * bead * 1.75 * amp;
      }
      col += mix(ypA7, ypA8, dCore) * dGlow * (1.0 - bead) * 0.95 * amp;
      gapMask *= 1.0 - 0.6 * dCore;
    } else if (phase < 1.5) {
      // Beat 2: thin red concentric ring with radial tick marks
      float ringCore = exp(-((dRing / 0.032)*(dRing / 0.032)));
      float tickAng = smoothstep(0.16, 0.04, abs(fract(aM * yP1.y) - 0.5));
      float tickRad = smoothstep(0.16, 0.03, dRing);
      float ticks = tickAng * tickRad;
      // Pass 10b: metallic ticked ring - bevelled band edges, specular line, dark side face, gradient across the band
      float sgnT = (wf - 0.5) < 0.0 ? -1.0 : 1.0;
      float band = 1.0 - smoothstep(0.030, 0.060, dRing);
      float uT = clamp((wf - 0.5) / 0.060, -1.0, 1.0);          // -1..1 across the band
      float bevT = smoothstep(0.028, 0.052, dRing) * band;       // bevel at band edges
      float sideT = bevT * step(sgnT, 0.0);                      // far edge = dark thickness
      float litT = bevT * step(0.0, sgnT);                       // near edge = bright lip
      float specT = pow(max(0.0, 1.0 - abs(uT + 0.25) * 2.2), 8.0) * band;
      float gradT = 0.10 + 0.90 * clamp(0.5 + 0.5 * uT, 0.0, 1.0);
      float tickBev = smoothstep(0.10, 0.16, abs(fract(aM * yP1.y) - 0.5)) * ticks; // tick side edges
      vec3 metalT = neonRed * gradT * (0.75 + 0.6 * ringCore);
      metalT *= 1.0 - 0.90 * sideT;
      metalT += ypA9 * (specT * 2.0 + litT * 1.4);
      metalT += hotPink * ringCore * 0.25;
      float tickShade = 0.45 + 0.55 * clamp(0.5 + (wf - 0.5) * 8.0, 0.0, 1.0);
      vec3 tickM = neonRed * ticks * tickShade * 1.05;
      tickM *= 1.0 - 0.55 * tickBev;
      col += (metalT * band * 1.35 + tickM) * (0.90 + 0.45 * kick);
    } else {
      // Beat 3: thick segmented red arc blocks sweeping outward to the edges
      float arcRad = 1.0 - smoothstep(0.13, 0.19, dRing);
      float arcSeg = smoothstep(yC2.y, yC2.z, abs(fract(aM * yC2.x) - 0.5));
      float arcMask = arcRad * arcSeg;
      if (arcMask > 0.0) {
      // Pass 10: metallic red arc blocks with bevels, side faces (thickness) and depth falloff
      float sgnR = (wf - 0.5) < 0.0 ? -1.0 : 1.0;          // -1 / +1 = the two radial edges of the band
      float eAng = abs(fract(aM * yC2.x) - 0.5);             // 0.5 at segment centre, ~0.145 at segment gap
      float dEdgeR = 0.19 - dRing;                         // distance to radial edge of the block
      float dEdgeA = eAng - yC1.w;                         // distance to angular edge of the segment
      float bevR = 1.0 - smoothstep(0.0, 0.035, dEdgeR);
      float bevA = 1.0 - smoothstep(0.0, 0.030, dEdgeA);
      float bevel = max(bevR, bevA) * arcSeg;
      float sideInner = bevR * step(sgnR, 0.0);             // far side face (thickness)
      float sideOuter = bevR * step(0.0, sgnR);             // near lip, catches light
      float faceU = clamp(dRing / 0.19, 0.0, 1.0);
      float spec = pow(max(0.0, 1.0 - abs(faceU - 0.42) * 2.6), 6.0);
      float streak = pow(max(0.0, 1.0 - abs(eAng - 0.36) * 5.0), 3.0);
      float rimLit = bevel * (0.55 + 0.45 * step(0.0, sgnR)) + sideOuter * 0.6;
      float depthA = exp(-0.16 * max(lzE - 0.25, 0.0));     // darker red-to-black with depth (kept readable on inner ring)
      vec3 metalBase = mix(ypA11, ypA12, 0.35 + 0.65 * depthA);
      vec3 metal = metalBase * (0.55 + 0.45 * (1.0 - faceU * 0.5));
      metal *= 1.0 - 0.88 * sideInner - 0.70 * bevA;        // shaded side faces
      float gradA = 0.10 + 0.90 * clamp(sgnR * (faceU - 0.15) * 1.2 + 0.45, 0.0, 1.0); // dark-to-bright across the face
      metal *= gradA;
      float innerBoost = smoothstep(0.9, 1.8, lzE);          // inner ring: stronger local contrast
      metal += ypA13 * spec * (0.75 + 0.45 * streak + 1.6 * innerBoost) * depthA;
      metal += mix(ypA14, ypA15, 0.45) * rimLit * 1.15 * (0.4 + 0.6 * depthA);
      metal = mix(metal, metal * ypA16, 1.0 - depthA);
      col += metal * arcMask * (0.95 + 0.50 * kick) * mix(1.05, 0.92, swap);
      }
      gapMask *= 1.0 - 0.75 * arcMask;
    }

    // Scattered small red & white sparks streaming outward
    vec2 spA = vec2(aM * 12.0, zA * 8.5);
    vec2 idA = floor(spA);
    float hA = cbHash(idA + vec2(13.7, 29.1));
    if (hA > yC0.w) {
      vec2 jA = vec2(cbHash(idA + vec2(4.1, 9.2)), cbHash(idA + vec2(8.3, 2.7))) * 0.6 + 0.2;
      float dsA = length(fract(spA) - jA);
      float pt = 1.0 - smoothstep(0.05, 0.18, dsA);
      vec3 spCol = hA > 0.90 ? ypA17 : ypA18;
      col += spCol * pt * (1.15 + 0.50 * hat);
    }

    // Crisp hot pink-white pinpoint rim just outside the black centre (keeps inner 3% hole dark!)
    float pinR_A = 0.036 * shortSide;
    float rimCore = exp(-(((rp - pinR_A * 1.38) / (0.011 * shortSide))*((rp - pinR_A * 1.38) / (0.011 * shortSide))));
    col += mix(neonRed, hotPink, 0.72) * rimCore * (0.75 + 0.40 * kick);
    dotTint = ypA19;

  } else if (vIdx == 6) {
    // ---- Look B (YT 2:15:21): Octagonal dark panelled tube, magenta speaker-cone discs + cyan-white LED rows, NO rotation, mirrored ----
    vec3 ypB0;
    vec3 ypB1;
    vec3 ypB2;
    vec3 ypB3;
    vec3 ypB4;
    vec3 ypB5;
    vec3 ypB6;
    vec3 ypB7;
    vec3 ypB8;
    vec3 ypB9;
    vec3 ypB10;
    vec3 ypB11;
    if (ySlot == 0) {
      ypB0 = uYtPal0[0].xyz;
      ypB1 = uYtPal0[1].xyz;
      ypB2 = uYtPal0[2].xyz;
      ypB3 = uYtPal0[3].xyz;
      ypB4 = uYtPal0[4].xyz;
      ypB5 = uYtPal0[5].xyz;
      ypB6 = uYtPal0[6].xyz;
      ypB7 = uYtPal0[7].xyz;
      ypB8 = uYtPal0[8].xyz;
      ypB9 = uYtPal0[9].xyz;
      ypB10 = uYtPal0[10].xyz;
      ypB11 = uYtPal0[11].xyz;
    } else {
      ypB0 = uYtPal1[0].xyz;
      ypB1 = uYtPal1[1].xyz;
      ypB2 = uYtPal1[2].xyz;
      ypB3 = uYtPal1[3].xyz;
      ypB4 = uYtPal1[4].xyz;
      ypB5 = uYtPal1[5].xyz;
      ypB6 = uYtPal1[6].xyz;
      ypB7 = uYtPal1[7].xyz;
      ypB8 = uYtPal1[8].xyz;
      ypB9 = uYtPal1[9].xyz;
      ypB10 = uYtPal1[10].xyz;
      ypB11 = uYtPal1[11].xyz;
    }
    float taB = atan(tubeP.y, tubeP.x);
    float secB = TAU / yP0.x;
    float octOff = mod(taB + TAU + 0.5 * secB, secB) - 0.5 * secB;  // [-pi/8, pi/8]
    // Pass 11: cylindrical depth removes the heart-shaped pinch at mirror seams
    float lzB = log(max(1.0 / max(rp, 1e-4), 1e-3));
    float zB = lzB + travelLog;
    float uAng = octOff / (0.5 * secB); // [-1, 1] across each octagonal panel

    // Dark gunmetal octagonal wall panels + metallic bevel frames
    float pFrame = smoothstep(0.06, 0.0, abs(abs(uAng) - 0.76)) + smoothstep(0.07, 0.0, abs(fract(zB * 3.1 * yP1.x) - 0.5));
    // Pass 10: depth cues. lzE grows toward the centre (far); near = outer edges.
    float farB = smoothstep(0.10, 2.30, lzE);
    float fogB = exp(-0.30 * max(lzE - 0.15, 0.0));
    float nearB = 1.0 - farB;
    col += (ypB0 + ypB1 * pFrame * 0.55) * mix(1.0, 0.30, farB);
    // soft magenta volumetric haze between the discs and the walls, stronger mid-depth, gone at the core
    float hazeBand = smoothstep(0.0, 0.9, lzE) * (1.0 - smoothstep(1.6, 3.0, lzE));
    float hazeMod = 0.70 + 0.30 * sin(zB * 3.1 * yP1.x + uAng * 2.0);
    float hazeGap = smoothstep(0.55, 0.95, abs(uAng)) * 0.5 + 0.5;
    col += ypB2 * (0.30 * hazeBand * hazeMod * hazeGap + 0.07 * nearB);

    // Glowing magenta/purple speaker-cone discs along the centre of each of the 8 facets
    vec2 discCell = vec2(uAng * 1.35, fract(zB * 2.8 * yP1.x) - 0.5);
    float rDisc = length(vec2(discCell.x, discCell.y * 1.85));
    // Pass 10: shrink discs toward the centre
    float dScale = mix(1.0, 0.80, farB);
    rDisc /= dScale;
    rDisc *= yC2.w;
    // recess shadow ring in the wall around each disc (set-in look)
    float recess = exp(-(((rDisc - 0.80) / 0.07)*((rDisc - 0.80) / 0.07)));
    col *= 1.0 - 0.55 * recess * (1.0 - 0.5 * farB);
    // magenta glow bleeding from the disc onto the surrounding wall, depth-faded
    float discBleed = exp(-(((rDisc - 0.86) / 0.22)*((rDisc - 0.86) / 0.22))) * (1.0 - smoothstep(0.74, 0.84, rDisc));
    col += ypB3 * discBleed * 0.38 * fogB * (0.8 + 0.6 * kick);
    if (rDisc < 0.78) {
      float outerRing = exp(-(((rDisc - 0.62) / 0.085)*((rDisc - 0.62) / 0.085)));
      float midRing   = exp(-(((rDisc - 0.38) / 0.070)*((rDisc - 0.38) / 0.070)));
      float coneFill  = (1.0 - smoothstep(0.15, 0.66, rDisc)) * 0.42;
      float lensDot   = 1.0 - smoothstep(0.05, 0.14, rDisc);
      float discPulse = (0.78 + 0.92 * kick) * mix(1.22, 0.85, swap);
      if (yP1.w > 0.5) {
        discPulse *= 0.82 + 0.18 * sin(floor(zB * 2.8 * yP1.x) * yP1.y - barPos * TAU * yP1.w);
      }
      vec3 magCol = ypB4;
      vec3 purpCol = ypB5;
      // relief: cone lit from upper-left, shadowed lower-right; rim light on the outer lip
      vec2 dn = vec2(discCell.x, discCell.y * 1.85) / max(rDisc, 1e-3);
      float lit = dot(dn, vec2(-0.55238, 0.83359));
      float slope = smoothstep(0.12, 0.66, rDisc);
      float relief = 1.0 + 0.55 * lit * slope;
      float rimLip = exp(-(((rDisc - 0.72) / 0.035)*((rDisc - 0.72) / 0.035)));
      float rimSide = 0.35 + 0.65 * clamp(0.5 + 0.5 * lit, 0.0, 1.0);
      float coneShade = 1.0 - 0.45 * smoothstep(0.20, 0.60, rDisc) * clamp(-lit, 0.0, 1.0);
      vec3 disc = (magCol * (outerRing * 1.10 + midRing * 0.85 + coneFill * coneShade) + purpCol * outerRing * 0.45 + ypB6 * lensDot * 1.25) * relief;
      disc += mix(purpCol, ypB7, 0.5) * rimLip * rimSide * 0.9;
      float distFade = fogB * mix(1.0, 0.72, farB);
      col += disc * discPulse * distFade;
      gapMask *= 1.0 - 0.80 * (1.0 - smoothstep(0.50, 0.68, rDisc));
    }

    // Intense cyan-white square LED lights in concentric rows between the disc columns (at |uAng| near 1.0)
    float seamX = 1.0 - abs(uAng); // 0 right on the octagonal rib between facets
    vec2 ledP = vec2(seamX * 3.8, fract(zB * 5.6 * yP1.x) - 0.5);
    float ledBox = max(abs(ledP.x - 0.42) * 1.45, abs(ledP.y) * 2.25) * yC0.w;
    float ledCore = 1.0 - smoothstep(0.24, 0.40, ledBox);
    float ledHalo = exp(-ledBox * ledBox * 3.2) * (1.0 - smoothstep(0.85, 1.25, ledBox));
    float ledPulse = (0.85 + 0.50 * snare + 0.25 * kick) * mix(0.88, 1.25, swap);
    vec3 cyanLED = ypB8;
    float ledDist = fogB * mix(1.0, 0.62, farB);
    float ledShrink = mix(1.0, 1.35, farB);
    ledCore = 1.0 - smoothstep(0.24, 0.40, ledBox * ledShrink);
    col += (cyanLED * ledHalo * 0.95 + mix(cyanLED, ypB9, 0.72) * ledCore * 1.20) * ledPulse * ledDist;
    col += cyanLED * exp(-ledBox * ledBox * 0.9) * 0.10 * hazeBand;
    gapMask *= 1.0 - 0.70 * ledCore;

    // Sharp purple-violet pinpoint rim just outside the black centre (hole stays dark!)
    float pinR_B = 0.036 * shortSide;
    float rimB = exp(-(((rp - pinR_B * 1.40) / (0.012 * shortSide))*((rp - pinR_B * 1.40) / (0.012 * shortSide))));
    col += ypB10 * rimB * (0.34 + 0.20 * kick);   // pass 10b: subtler purple pinpoint ring
    dotTint = ypB11;

  } else {
    // ---- Look C (YT 2:18:20): Near-black mirrored gold/amber particle stream + radial edge streaks + downbeat/snare burst clusters ----
    vec3 ypC0;
    vec3 ypC1;
    vec3 ypC2;
    vec3 ypC3;
    vec3 ypC4;
    if (ySlot == 0) {
      ypC0 = uYtPal0[0].xyz;
      ypC1 = uYtPal0[1].xyz;
      ypC2 = uYtPal0[2].xyz;
      ypC3 = uYtPal0[3].xyz;
      ypC4 = uYtPal0[4].xyz;
    } else {
      ypC0 = uYtPal1[0].xyz;
      ypC1 = uYtPal1[1].xyz;
      ypC2 = uYtPal1[2].xyz;
      ypC3 = uYtPal1[3].xyz;
      ypC4 = uYtPal1[4].xyz;
    }
    float taC = atan(uvBase.y, uvBase.x);
    float secC = TAU / yP0.x;
    float aM = abs(mod(taC + TAU, secC) - 0.5 * secC) / (0.5 * secC); // 8-fold mirrored
    float zC = lzE + travelLog;
    float edgeStreak = smoothstep(1.30, 0.35, lzE); // particles elongate into short radial streaks near edges

    // Subtle dark warm-bronze chrome tube ribs for structural depth
    float ribC = smoothstep(0.08, 0.0, abs(fract(aM * 3.0) - 0.5));
    col += ypC0 * (0.35 + 0.65 * ribC);

    // ~4s pulse synced to downbeats / snares / bars
    float barWave = ((0.5 + 0.5 * cos(barPos * TAU * 0.5 * yP1.w))*(0.5 + 0.5 * cos(barPos * TAU * 0.5 * yP1.w)));
    float burst = clamp(0.42 + 0.58 * barWave + 0.85 * downbeat + 0.60 * snare + 0.25 * kick, 0.35, 1.85);
    vec3 goldC  = ypC1;
    vec3 amberC = ypC2;
    vec3 warmW  = ypC3;

    // Layer 1: dense streaming gold/amber particles turning into radial streaks at outer edges
    vec2 p1 = vec2(aM * 14.0 * yP1.x, zC * 9.0 * yP1.x);
    vec2 id1 = floor(p1);
    float h1 = cbHash(id1 + vec2(17.3, 41.9));
    if (h1 > yC0.w) {
      vec2 j1 = vec2(cbHash(id1 + vec2(3.1, 7.7)), cbHash(id1 + vec2(9.4, 2.3))) * 0.64 + 0.18;
      vec2 d1 = fract(p1) - j1;
      d1.y *= mix(1.0, 0.26 * yP0.w, edgeStreak); // elongate radially into streaks near edges!
      float r1 = length(d1);
      float c1 = 1.0 - smoothstep(0.04, 0.15, r1);
      float g1 = exp(-r1 * r1 * 18.0);
      vec3 pc1 = mix(amberC, mix(goldC, warmW, step(0.80, h1)), smoothstep(0.40, 0.82, h1));
      col += pc1 * (c1 * 1.15 + g1 * 0.55) * (0.72 + 0.45 * burst) * mix(1.15, 0.92, swap);
    }

    vec3 yC2layer = ySlot == 0 ? uYtPal0[5].xyz : uYtPal1[5].xyz;
    // Layer 2: mid-scale golden sparks & edge speed-streaks
    vec2 p2 = vec2(aM * 8.0 * yP1.x, zC * 5.2 * yP1.x);
    vec2 id2 = floor(p2);
    float h2 = cbHash(id2 + vec2(53.1, 11.7));
    if (h2 > yC1.w) {
      vec2 j2 = vec2(cbHash(id2 + vec2(6.7, 14.1)), cbHash(id2 + vec2(2.9, 19.3))) * 0.56 + 0.22;
      vec2 d2 = fract(p2) - j2;
      d2.y *= mix(1.0, 0.22 * yP0.w, edgeStreak);
      float r2 = length(d2);
      float c2 = 1.0 - smoothstep(0.05, 0.18, r2);
      float g2 = exp(-r2 * r2 * 10.0);
      col += mix(yC2layer, warmW, 0.45) * (c2 * 1.25 + g2 * 0.65) * (0.65 + 0.55 * burst) * mix(0.92, 1.20, swap);
    }

    // Layer 3: mirrored glowing golden cluster blooms & round arrangements on downbeats/snares
    vec2 p3 = vec2(aM * 3.0 * yP1.z, zC * 2.2 * yP1.z);
    vec2 id3 = floor(p3);
    float h3 = cbHash(id3 + vec2(71.3, 23.7));
    if (h3 > yC2.x) {
      vec2 j3 = vec2(cbHash(id3 + vec2(11.1, 5.3)), cbHash(id3 + vec2(15.7, 8.9))) * 0.44 + 0.28;
      float r3 = length(fract(p3) - j3);
      float cr3 = r3 / yP1.y;
      float clCore = 1.0 - smoothstep(0.06, 0.20, cr3);
      float clRing = exp(-(((cr3 - 0.24) / 0.075)*((cr3 - 0.24) / 0.075)));
      float clGlow = exp(-r3 * r3 * 9.5);
      col += (goldC * (clGlow * 0.72 + clRing * 0.55) + warmW * clCore * 0.95) * burst * 0.95;
      gapMask *= 1.0 - 0.5 * clCore;
    }

    // Crisp gold-white pinpoint rim just outside the black centre
    float pinR_C = 0.042 * shortSide;
    float rimC = exp(-(((rp - pinR_C * 1.65) / (0.011 * shortSide))*((rp - pinR_C * 1.65) / (0.011 * shortSide))));
    col += mix(goldC, warmW, 0.65) * rimC * (0.70 + 0.40 * burst);
    dotTint = ypC4;
  }

  // Bend shading
  if (bendMag > 0.02) {
    float side = dot(tubeP, bendDir) / max(rp, 1e-4);
    float innerWall = smoothstep(-0.2, 0.8, side);
    col *= 1.0 + bendMag * (0.12 * innerWall - 0.08 * (1.0 - innerWall));
  }
  col *= 1.0 - 0.50 * inhale;

  // Same 1.667R bright outer dots layer (1m outside the 1.5m tunnel wall)
  {
    const float R_OUT = 1.667;
    float zOut = tubeZ * R_OUT;
    float lzOut = log(max(zOut, 1e-3));
    float taO = (vIdx == 6) ? atan(tubeP.y, tubeP.x) : atan(uvBase.y, uvBase.x);
    const float SA = 46.0;
    const float SZ = 7.5;
    vec2 sp = vec2(mod((taO / TAU + 0.5) * SA, SA), (lzOut + travelLog) * SZ);
    vec2 sid = floor(sp);
    sid.x = mod(sid.x, SA);
    float hs = cbHash(sid + vec2(11.3, 27.9));
    float midD = smoothstep(0.15, 1.1, lzOut) * (1.0 - smoothstep(1.8, 3.2, lzOut));
    float dens = mix(0.64, 0.34, smoothstep(0.2, 3.0, lzOut)) - 0.14 * midD;
    if (hs > dens) {
      vec2 jit = vec2(cbHash(sid + vec2(3.7, 8.1)), cbHash(sid + vec2(9.2, 1.4))) * 0.7 + 0.15;
      vec2 d = fract(sp) - jit;
      vec2 fw = vec2(length(vec2(dFdx(sp.x), dFdy(sp.x))), length(vec2(dFdx(sp.y), dFdy(sp.y))));
      vec2 dpx = d / max(fw, vec2(1e-5));
      float rpx = length(dpx);
      float core = 1.0 - smoothstep(0.55, 1.45, rpx);
      float halo = (1.0 - smoothstep(1.2, 3.0, rpx)) * 0.22;
      float tw = 1.0 + 0.35 * hat * (cbHash(sid + vec2(floor(t * 12.0) * 0.37, 4.2)) - 0.5) * 2.0;
      float bri = (2.60 + 0.75 * kick) * tw;
      float starFade = smoothstep(0.045 * shortSide, 0.13 * shortSide, rp) * exp(-0.55 * max(lzE - 1.3, 0.0));
      col += mix(vec3(1.0), dotTint, 0.35) * (core + halo) * bri * gapMask * starFade;
    }
  }

  float dim = exp(-0.28 * max(lzE - 1.60, 0.0));
  float pinR = 0.042 * shortSide;
  float pin = smoothstep(pinR * 0.45, pinR, rp);
  return col * dim * pin * dimScale;
}


// ---- pass 14: analytic log-polar helix families (23 neon helix, 24 chrome helix) ----
float h14Hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec3 renderHelix14(vec2 tubeP, float chromeHelix) {
  // pass 14b: tubeP is relative to the tunnel vanishing point, so the spiral centre stays on it
  float r = length(tubeP);
  float lr = log(max(r, 1e-3));
  float ang = atan(tubeP.y, tubeP.x);
  float travel = gChromeTravel;
  float px = 1.0 / res.y;
  float aa = max(px / max(r, 0.02), 0.0012);

  vec3 hits = uLight13.w > 0.5 ? uLight13.xyz : uBsB.xyz;
  float bass = clamp(max(uBsA.x, hits.x), 0.0, 1.0);
  float mids = clamp(uBsA.z, 0.0, 1.0);
  float highs = clamp(max(uBsA.w, hits.z), 0.0, 1.0);
  float centre = smoothstep(0.022, 0.08, r);

  vec3 col;
  if (chromeHelix < 0.5) {
    // ---- NEON HELIX: colour groups of thin glowing filaments on dark navy ----
    float ph = ang + 3.55 * lr - 0.62 * travel;
    float G = 8.0;
    float cell = TAU / G;
    float x = ph / cell;
    float gid = floor(x + 0.5);
    float dx = (x - gid) * cell;
    float spacing = 0.050;
    float fi = clamp(floor(dx / spacing + 0.5), -1.0, 1.0);   // pass 18: 3 filaments per group so gaps stay dark
    float d = dx - fi * spacing;
    float wpx = aa * 0.7;
    float w = 0.0017 * (1.0 + 0.35 * bass) + wpx;
    float ad = abs(d);
    float core = 1.0 - smoothstep(w * 0.35, w + wpx * 0.8, ad);
    float glow = exp(-ad / 0.010);
    float bloom = exp(-ad / 0.048);   // pass 18: wide low-amplitude bloom, no post-blur
    float gwrap = mod(gid, G);
    float k = mod(gwrap, 3.0);   // pass 18: periodic across the atan branch cut
    vec3 c = k < 0.5 ? vec3(0.10, 0.55, 1.00) : (k < 1.5 ? vec3(1.00, 0.15, 0.62) : vec3(1.00, 0.70, 0.14));
    { const vec3 kk = vec3(0.5773503); float h = (mids - 0.5) * 0.7; float cs = cos(h), sn = sin(h);
      c = max(c * cs + cross(kk, c) * sn + kk * dot(kk, c) * (1.0 - cs), 0.0); }
    float bright = 2.05 + 0.8 * bass;
    col = vec3(0.008, 0.012, 0.038);
    col += c * glow * 0.55 * bright;
    col += c * bloom * 0.12 * bright;
    col += c * core * 1.05 * bright;
    col += mix(c, vec3(1.0), 0.8) * core * (1.0 - smoothstep(0.0, w * 0.5, ad)) * 0.9 * bright;

    float grpHalf = 2.0 * spacing + 0.012;
    float near = 1.0 - smoothstep(grpHalf, grpHalf + 0.07, abs(dx));
    vec2 sc = gl_FragCoord.xy / res.y * vec2(150.0, 150.0) + vec2(travel * 3.0, -travel * 9.0);
    vec2 sid = floor(sc);
    float sp = h14Hash(sid);
    vec2 sf = fract(sc) - 0.5;
    float dot_ = 1.0 - smoothstep(0.06, 0.28, length(sf));
    float tw = 0.35 + 0.65 * sin(t * 8.0 + sp * 60.0);
    float dust = step(0.48, sp) * dot_ * tw * (0.55 + 0.45 * near);
    col += mix(c, vec3(1.0), 0.65) * dust * (4.2 + 2.6 * highs);

    float grpOuter = 2.0 * spacing;
    float outside = step(grpOuter, abs(dx));
    // pass 18: bars counted per turn (264), ids wrapped, so fract/hash stay continuous across the atan branch cut
    float along = ph / TAU * 264.0;
    float barId = mod(floor(along), 264.0);
    float bar = abs(fract(along) - 0.5) * 2.0;
    float bh = h14Hash(vec2(barId, mod(gid, G) * 7.0 + 31.0));
    float spikeLen = (0.070 + 0.16 * highs) * (0.40 + 0.60 * bh);
    float distOut = max(abs(dx) - grpOuter, 0.0) * r;
    float spike = outside * (1.0 - smoothstep(spikeLen * 0.45, spikeLen, distOut)) * (1.0 - smoothstep(0.16, 0.42, bar));
    spike *= smoothstep(0.16, 0.30, r);
    col += mix(c, vec3(1.0), 0.35) * spike * (3.0 + 1.8 * highs);
    col *= centre;
  } else {
    // ---- CHROME HELIX: glossy liquid-chrome streaks of varying width on black ----
    float warp = 0.62 * sin(ang * 2.0 + lr * 1.5 - travel * 0.35) + 0.30 * sin(lr * 2.8 + ang - travel * 0.22);
    float ph = ang + 2.05 * lr - 0.62 * travel + warp;
    float arms = 4.0;
    float cell = TAU / arms;
    float x = ph / cell;
    float id0 = floor(x + 0.5);
    float d = (x - id0) * cell;
    float id = mod(id0, arms);   // pass 18: seamless arm id
    float wv = 0.5 + 0.5 * sin(lr * 1.8 - ang + id * 2.1 - travel * 0.4);
    float wv2 = 0.5 + 0.5 * sin(lr * 3.9 + ang * 2.0 + id * 1.3);
    float hw = (0.20 + 0.34 * wv * wv + 0.12 * wv2) * (1.0 + 0.25 * bass);
    float q = d / max(hw, 1e-3);
    float inS = 1.0 - smoothstep(1.0 - aa / hw * 1.6, 1.0 + aa / hw * 1.6, abs(q));
    float qc = clamp(q, -1.0, 1.0);
    float nz = sqrt(max(1.0 - qc * qc, 0.0));
    vec3 n = normalize(vec3(qc, 0.0, nz));
    float la = -0.25 + (mids - 0.5) * 1.8;
    vec3 L = normalize(vec3(sin(la), 0.12, cos(la)));
    vec3 Hv = normalize(L + vec3(0.0, 0.0, 1.0));
    float ndh = max(dot(n, Hv), 0.0);
    float spec = pow(ndh, 70.0);
    float spec2 = pow(ndh, 18.0);
    float diff = max(dot(n, L), 0.0);
    float edge = pow(nz, 0.65);                 // 1 at tube crown, 0 at the silhouette
    float brush = 0.5 + 0.5 * sin(qc * 28.0 + lr * 26.0 + id * 2.0);
    float brush2 = 0.5 + 0.5 * sin(qc * 9.0 - lr * 11.0 + id);
    float env = 0.75 + 0.25 * sin(lr * 2.2 + id * 1.6 - travel * 0.6);
    // dark shoulders, mid-grey body, narrow white specular
    float streak = pow(0.5 + 0.5 * sin(lr * 34.0 + qc * 3.0 + id * 4.0), 3.0);
    float v = 0.10 + 0.28 * diff * edge + 0.20 * brush * edge + 0.10 * brush2 * edge + 0.46 * streak * edge;
    v *= mix(0.28, 1.0, pow(edge, 1.1));
    v += 7.5 * spec;
    v += 0.45 * spec2 * edge;
    v *= env * (1.05 + 0.35 * bass);
    float fil = exp(-pow((abs(q) - 1.38) * 18.0, 2.0)) * step(0.35, h14Hash(vec2(id, 5.0)));
    v = v * inS + fil * 0.85;
    v *= centre;
    col = vec3(v) * vec3(0.97, 0.985, 1.0);
  }
  return col;
}


// ---- pass 15: neon wireframe polyhedra tunnel (25) ----
float w15Seg(vec2 p, vec2 a, vec2 b) {
  vec2 pa = p - a, ba = b - a;
  float h = clamp(dot(pa, ba) / max(dot(ba, ba), 1e-6), 0.0, 1.0);
  return length(pa - ba * h);
}
vec3 w15Col(float k) {
  float m = mod(k, 4.0);
  if (m < 0.5) return vec3(0.62, 0.22, 1.00);      // purple
  if (m < 1.5) return vec3(0.15, 0.45, 1.00);      // blue
  if (m < 2.5) return vec3(0.15, 1.00, 0.45);      // green
  return vec3(1.00, 0.48, 0.10);                    // orange
}
vec3 renderWire15(vec2 tubeP) {
  float r = length(tubeP);
  float lr = log(max(r, 1e-3));
  float travel = gChromeTravel * (2.45 / 5.2);
  vec3 hits = uLight13.w > 0.5 ? uLight13.xyz : uBsB.xyz;
  float bass = clamp(max(uBsA.x, hits.x), 0.0, 1.0);
  float kick = clamp(hits.x, 0.0, 1.0);             // 75 ms decay, inside the 60-90 ms window
  float mids = clamp(uBsA.z, 0.0, 1.0);
  float highs = clamp(max(uBsA.w, hits.z), 0.0, 1.0);
  float hat = clamp(hits.z, 0.0, 1.0);

  // brief line jitter on highs
  float jit = (0.004 + 0.010 * hat) * highs;
  vec2 p = tubeP + jit * vec2(sin(t * 47.0 + lr * 9.0), cos(t * 41.0 - lr * 7.0));
  r = length(p);

  const float N = 6.0;
  const float S = 0.58;                            // log spacing between rings
  float phase = -log(max(r, 1e-3)) + travel;
  float k0 = floor(phase / S);
  float px = 1.0 / res.y;
  float lw = max(px * 1.15, 0.0016);

  vec3 col = vec3(0.004, 0.005, 0.016);
  float nodeFlash = 0.55 + 2.4 * kick + 0.7 * bass;

  for (int i = 0; i < 4; i++) {
    float k = k0 + float(i) - 1.0;
    float R = exp(travel - k * S);
    float R2 = exp(travel - (k + 1.0) * S);
    float rot = 0.20 * k + 0.10 * sin(k * 1.7);
    float rot2 = 0.20 * (k + 1.0) + 0.10 * sin((k + 1.0) * 1.7);
    // fade rings that are tiny (far) or huge (behind camera)
    float vis = smoothstep(0.012, 0.05, R) * (1.0 - smoothstep(1.35, 2.1, R));
    vec3 c = w15Col(k);
    { const vec3 kk = vec3(0.5773503); float h = (mids - 0.5) * 0.9; float cs = cos(h), sn = sin(h);
      c = max(c * cs + cross(kk, c) * sn + kk * dot(kk, c) * (1.0 - cs), 0.0); }

    float dRing = 1e3;
    float dStrut = 1e3;
    float dNode = 1e3;
    for (int j = 0; j < 6; j++) {
      float a0 = rot + float(j) * TAU / N;
      float a1 = rot + float(j + 1) * TAU / N;
      vec2 v0 = R * vec2(cos(a0), sin(a0));
      vec2 v1 = R * vec2(cos(a1), sin(a1));
      dRing = min(dRing, w15Seg(p, v0, v1));
      float b0 = rot2 + float(j) * TAU / N;
      vec2 w0 = R2 * vec2(cos(b0), sin(b0));
      dStrut = min(dStrut, w15Seg(p, v0, w0));
      dNode = min(dNode, length(p - v0));
    }
    float line = 1.0 - smoothstep(lw, lw * 2.4, dRing);
    float glow = exp(-dRing / (lw * 5.5));
    float strut = 1.0 - smoothstep(lw * 0.85, lw * 2.1, dStrut);
    float strutGlow = exp(-dStrut / (lw * 4.5));
    float node = exp(-dNode / (lw * 3.2));
    float nodeCore = exp(-dNode / (lw * 1.3));
    col += c * (line * 1.15 + glow * 0.55) * vis;
    col += c * (strut * 0.85 + strutGlow * 0.35) * vis;
    col += mix(c, vec3(1.0), 0.55) * (node * 0.9 + nodeCore * 1.3) * nodeFlash * vis;
  }

  // pass 16: visible glitch specks on highs. The old sin-hash never crossed 0.99 here,
  // so use an integer hash. Short 2-6 px coloured flecks, about 10-40 per frame when highs are strong.
  vec2 cellPx = vec2(78.0, 96.0);
  vec2 gid = floor(gl_FragCoord.xy / cellPx);
  float tick = floor(t * 14.0);
  uint hs = uint(gid.x) * 1973u + uint(gid.y) * 9277u + uint(tick) * 26699u + 17u;
  hs ^= hs >> 13; hs *= 1274126177u; hs ^= hs >> 16;
  float gh = float(hs & 1023u) / 1023.0;
  uint hs2 = hs * 747796405u + 2891336453u;
  hs2 ^= hs2 >> 15;
  float gh2 = float(hs2 & 1023u) / 1023.0;
  uint hs3 = hs2 * 747796405u + 2891336453u;
  hs3 ^= hs3 >> 16;
  float gh3 = float(hs3 & 1023u) / 1023.0;
  float keep = 0.18 + 0.16 * highs;                 // ~22-34 of ~126 cells when highs are strong
  float on = step(1.0 - keep, gh) * smoothstep(0.12, 0.38, highs);
  float horiz = step(0.45, gh2);
  float lenPx = 2.0 + 4.0 * gh3;                    // 2-6 px
  float thick = 1.6 + 1.2 * gh2;
  vec2 local = gl_FragCoord.xy - gid * cellPx;
  vec2 origin = vec2(8.0 + gh2 * (cellPx.x - 22.0), 8.0 + gh3 * (cellPx.y - 22.0));
  vec2 dlt = local - origin;
  vec2 halfs = mix(vec2(thick, lenPx) * 0.5, vec2(lenPx, thick) * 0.5, horiz);
  float fleck = on * (1.0 - smoothstep(0.65, 1.15, max(abs(dlt.x) / max(halfs.x, 0.5), abs(dlt.y) / max(halfs.y, 0.5))));
  vec3 sc = w15Col(floor(gh2 * 4.0));
  col += mix(sc, vec3(1.0), 0.25) * fleck * (1.15 + 0.9 * highs);

  float centre = smoothstep(0.018, 0.075, length(tubeP));
  col *= centre;
  return col;
}


// ---- pass 16: liquid glass swirl (26) ----
float g16Hash(vec2 c) {
  uint h = uint(int(c.x) + 4096) * 374761393u + uint(int(c.y) + 4096) * 668265263u;
  h = (h ^ (h >> 13)) * 1274126177u;
  h ^= h >> 16;
  return float(h & 1023u) / 1023.0;
}
vec3 renderGlass16(vec2 tubeP) {
  float r = length(tubeP);
  float lr = log(max(r, 1e-3));
  float ang = atan(tubeP.y, tubeP.x);
  float travel = gChromeTravel * (2.45 / 5.2);
  vec3 hits = uLight13.w > 0.5 ? uLight13.xyz : uBsB.xyz;
  float bass = clamp(max(uBsA.x, hits.x), 0.0, 1.0);
  float kick = clamp(hits.x, 0.0, 1.0);          // 75 ms decay
  float mids = clamp(uBsA.z, 0.0, 1.0);
  float highs = clamp(max(uBsA.w, hits.z), 0.0, 1.0);

  float swell = 1.0 + 0.42 * kick + 0.16 * bass;
  // log-polar swirl, twist carried by the existing travel curve
  float ph = ang + 2.35 * lr - 1.15 * travel;
  const float ARMS = 4.0;
  float x = ph * ARMS / TAU;
  float id0 = floor(x);
  float f = fract(x);
  float id = mod(id0, ARMS);   // pass 18: seamless arm id
  float d = (f - 0.5) * 2.0;                     // -1..1 across the band cell

  // cheap fake refraction: offset the band lookup by a pseudo-normal
  float q0 = clamp(d / max(0.62 * swell, 0.2), -1.0, 1.0);
  float nz0 = sqrt(max(1.0 - q0 * q0, 0.0));
  float dR = d + 0.34 * q0 * nz0;
  float halfW = 0.40 * swell;
  float q = dR / max(halfW, 0.15);
  float aq = abs(q);
  float inside = 1.0 - smoothstep(0.92, 1.06, aq);
  float qc = clamp(q, -1.0, 1.0);
  float nz = sqrt(max(1.0 - qc * qc, 0.0));

  // glass shading: dark body, bright specular streak, fresnel-like rim
  vec3 n = normalize(vec3(qc * 0.95, 0.15 * sin(lr * 3.0 + id), nz));
  vec3 L = normalize(vec3(-0.35, 0.55, 0.75));
  vec3 H = normalize(L + vec3(0.0, 0.0, 1.0));
  float spec = pow(max(dot(n, H), 0.0), 48.0);
  float spec2 = pow(max(dot(n, H), 0.0), 12.0);
  float fres = pow(1.0 - nz, 2.2);
  float rim = smoothstep(0.62, 0.98, aq) * inside;

  // liquid variation along the swirl
  float flow = 0.5 + 0.5 * sin(lr * 2.4 - ang * 2.0 + id * 1.7 - travel * 0.8);
  float flow2 = 0.5 + 0.5 * sin(lr * 5.1 + ang * 2.0 - travel * 1.3);

  vec3 deep = vec3(0.04, 0.06, 0.28);
  vec3 blue = vec3(0.06, 0.46, 1.00);
  vec3 purp = vec3(0.55, 0.18, 0.95);
  vec3 glass = mix(blue, purp, clamp(0.02 + 0.22 * mids + 0.08 * flow, 0.0, 1.0));
  glass = mix(deep, glass, 0.55 + 0.35 * flow2);

  float body = (0.035 + 0.16 * nz * nz + 0.08 * flow) * inside;
  vec3 col = vec3(0.003, 0.004, 0.012);
  col += glass * body * (0.95 + 1.15 * kick + 0.40 * bass);
  col += mix(glass, vec3(0.75, 0.85, 1.0), 0.45) * (fres * 0.55 + rim * 0.85) * inside;
  col += vec3(0.92, 0.96, 1.0) * spec * 2.1 * inside * (0.80 + 0.7 * kick);
  col += glass * spec2 * 0.35 * inside;
  // thin bright edge so the ribbon reads as a glass tube, not a painted band
  float edgeLine = exp(-pow((aq - 0.90) * 14.0, 2.0)) * inside;
  col += mix(vec3(0.55, 0.75, 1.0), vec3(0.85, 0.65, 1.0), mids) * edgeLine * (0.55 + 0.45 * kick);

  // bubbles: one log-polar cell evaluation per pixel
  float drift = travel * 1.6;
  vec2 lp = vec2(ang / TAU * 14.0 + lr * 1.7, lr * 3.4 - drift);
  vec2 cid = floor(lp);
  vec2 cf = fract(lp);
  // pass 18: bubble ids repeat every 14 angular cells, so the atan branch cut stays seamless
  vec2 cidp = vec2(mod(cid.x, 14.0), cid.y);
  float bh = g16Hash(cidp);
  float bh2 = g16Hash(cidp + vec2(19.0, 7.0));
  float bh3 = g16Hash(cidp + vec2(3.0, 41.0));
  vec2 bc = vec2(0.28 + 0.44 * bh2, 0.28 + 0.44 * bh3);
  float bd = length((cf - bc) * vec2(1.55, 1.05));
  float present = step(0.62, bh);
  float rad = 0.20 + 0.10 * bh2;
  float ring = exp(-pow((bd - rad) * 22.0, 2.0));
  float dotS = exp(-pow(length(cf - bc - vec2(-0.035, 0.04)) / (rad * 0.38), 2.0));
  float bub = present * (ring * 0.85 + dotS * 1.15) * smoothstep(0.06, 0.16, r);
  float sparkle = 1.0 + 1.6 * highs;
  col += mix(vec3(0.55, 0.75, 1.0), vec3(0.9, 0.75, 1.0), mids) * bub * 0.85 * sparkle;
  col += vec3(1.0) * present * dotS * (0.35 + 0.9 * highs);

  float centre = smoothstep(0.020, 0.085, r);
  col *= centre;
  return col;
}


// ---- pass 17: cosmic vortex (27) ----
float v17Hash(vec2 c) {
  uint h = uint(int(c.x) + 4096) * 374761393u + uint(int(c.y) + 4096) * 668265263u + 1442695041u;
  h = (h ^ (h >> 13)) * 1274126177u;
  h ^= h >> 16;
  return float(h & 1023u) / 1023.0;
}
float v17Noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = v17Hash(i);
  float b = v17Hash(i + vec2(1.0, 0.0));
  float c = v17Hash(i + vec2(0.0, 1.0));
  float d = v17Hash(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
vec3 gVortexHue18b = vec3(0.0);
float gVortexKick18b = 0.0;
vec3 renderVortex17(vec2 tubeP) {
  float r = length(tubeP);
  float lr = log(max(r, 1e-3));
  float ang = atan(tubeP.y, tubeP.x);
  float travel = gChromeTravel * (2.45 / 5.2);
  vec3 hits = uLight13.w > 0.5 ? uLight13.xyz : uBsB.xyz;
  float kick = clamp(hits.x, 0.0, 1.0);          // 75 ms decay
  float bass = clamp(max(uBsA.x, hits.x), 0.0, 1.0);
  float mids = clamp(uBsA.z, 0.0, 1.0);
  float highs = clamp(max(uBsA.w, hits.z), 0.0, 1.0);

  float ph = ang + 3.40 * lr - 1.85 * travel;   // pass 18: stronger swirl
  // 3 octaves of value noise, warped by the swirl phase
  // cos/sin of the swirl phase keeps the noise continuous across the atan branch cut
  vec2 q = vec2(cos(ph), sin(ph)) * 1.55 + vec2(lr * 0.55, -lr * 0.85 + travel * 0.15);
  float n1 = v17Noise(q);
  float n2 = v17Noise(q * 2.05 + vec2(n1 * 1.4, -n1 * 0.8) + 3.1);
  float n3 = v17Noise(q * 4.10 + vec2(-n2, n2) * 1.2 + 7.7);
  float neb = n1 * 0.55 + n2 * 0.30 + n3 * 0.15;
  float arms = 0.5 + 0.5 * sin(ph * 4.0 + neb * 3.2);   // twice the arms
  float dens = smoothstep(0.30, 0.76, neb * 0.74 + arms * 0.38);
  dens *= 0.55 + 0.45 * arms;

  // purple, teal, orange; mids drift the hue among them
  float hue = fract(neb * 0.85 + arms * 0.25 + mids * 0.66 + lr * 0.04);
  vec3 purp = vec3(0.55, 0.16, 0.95);
  vec3 teal = vec3(0.10, 0.85, 0.78);
  vec3 oran = vec3(1.00, 0.46, 0.12);
  vec3 cA = mix(purp, teal, smoothstep(0.00, 0.38, hue));
  vec3 cB = mix(teal, oran, smoothstep(0.38, 0.72, hue));
  vec3 nebCol = mix(cA, cB, smoothstep(0.34, 0.70, hue));
  nebCol = mix(nebCol, oran, 0.28 + 0.55 * smoothstep(0.30, 0.85, hue));
  nebCol = mix(nebCol, purp, smoothstep(0.90, 1.00, hue) * 0.35);

  vec3 col = vec3(0.012, 0.008, 0.022);
  float bright = 1.05 + 0.25 * kick + 0.28 * bass;
  col += nebCol * (0.055 + 0.06 * dens);
  col += nebCol * dens * bright * (0.55 + 0.55 * smoothstep(0.04, 0.35, r));
  // faint swirl filaments
  float fil = pow(arms, 6.0) * dens;
  col += mix(nebCol, vec3(1.0), 0.25 * (1.0 - kick)) * fil * 0.35 * bright;

  // sparse star field, twinkle on highs
  vec2 suv = gl_FragCoord.xy / res.y;
  vec2 sid = floor(suv * 42.0);
  vec2 sf = fract(suv * 42.0) - 0.5;
  float sh = v17Hash(sid);
  float sh2 = v17Hash(sid + vec2(13.0, 5.0));
  vec2 soff = (vec2(sh, sh2) - 0.5) * 0.55;
  float sd = length(sf - soff);
  float star = step(0.90, sh) * exp(-sd * sd * 180.0);
  float tw = 0.45 + 0.55 * sin(t * 9.0 + sh * 40.0);
  tw = mix(0.55, tw, 0.35 + 0.65 * highs);
  vec3 starCol = mix(vec3(0.85, 0.90, 1.0), nebCol, 0.25);
  col += starCol * star * tw * (0.7 + 1.5 * highs);

  // pass 18b: offset the global kick flash and limit the bright fog to the denser arms.
  // Off-kick (kick = 0) keeps the pass 18 floor.
  float vHi = max(col.r, max(col.g, col.b));
  float vHue = 0.55 + neb * 2.2 + cos(ph) * 0.22 + mids * 0.30;
  vec3 vW = max(cos(TAU * (vec3(vHue) - vec3(0.0, 0.333333, 0.666667))), 0.0);
  vW = vW * vW; vW = vW * vW;
  vec3 vNeb = (vec3(1.00, 0.46, 0.10) * vW.x + vec3(0.62, 0.18, 1.00) * vW.y
             + vec3(0.08, 0.88, 0.80) * vW.z) / max(vW.x + vW.y + vW.z, 1e-4);
  float litArm = smoothstep(0.22, 0.68, dens);
  float vLevel = vHi * mix(0.30, 1.0, litArm);
  vLevel = 0.78 * (1.0 - exp(-vLevel / 0.78)) * 0.95;
  col = mix(col, vNeb * vLevel, kick);
  gVortexHue18b = vNeb;
  gVortexKick18b = kick;

  float centre = smoothstep(0.018, 0.080, r);
  col *= centre;
  return col;
}

vec3 renderChromeScene(vec2 uvBase, vec2 tubeP, float tubeZ, float lzE, vec2 scrP, float shortSide,
                       float bendL, float bendMag, vec2 bendDir,
                       float tension, float inhale, float explode, float dimScale, float varF, int slot) {
  if (varF > 26.5) return renderVortex17(tubeP); // pass 17 cosmic vortex
  if (varF > 25.5) return renderGlass16(tubeP);  // pass 16 liquid glass swirl
  if (varF > 24.5) return renderWire15(tubeP);   // pass 15 neon wireframe polyhedra tunnel
  if (varF > 22.5) return renderHelix14(tubeP, varF > 23.5 ? 1.0 : 0.0);   // pass 14 helix families
  if (varF > 4.5) {
    if (slot == 0) {
      return renderYtLook(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, tension, inhale, explode, dimScale,
                          float(uYt0P0.y), uYt0P0, uYt0P1, uYt0C0, uYt0C1, uYt0C2, 0);
    }
    return renderYtLook(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, tension, inhale, explode, dimScale,
                        float(uYt1P0.y), uYt1P0, uYt1P1, uYt1C0, uYt1C1, uYt1C2, 1);
  }
  return renderChromeBlocks(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, tension, inhale, explode, dimScale, varF);
}

// ---- Stage 3a: Segmented concentric ring gate rushing toward camera ----
vec3 renderRingGate(vec2 uvBase, vec2 tubeP, float shortSide, float uGate, vec3 cOut, vec3 cIn) {
  float kick = uBsB.x, snare = uBsB.y;
  float rp = length(tubeP);
  float ta = atan(uvBase.y, uvBase.x);
  float px = 1.0 / res.y;

  // Brief dim of outgoing scene (u: 0 -> 0.22) into near-black void (ref 1:06:17)
  float outVis = 1.0 - smoothstep(0.0, 0.22, uGate);
  // Final big dark ring (k=0) inner radius clears > 1.08 right at u=1.0 (downbeat!)
  float bigOuter = 0.022 * pow(1.42 / 0.022, pow(clamp((uGate - 0.12) / 0.88, 0.0, 1.0), 1.55));
  float bigInner = bigOuter * 0.76; // at u=1.0: 1.42 * 0.76 = 1.08 (> 9:16 corner!)
  float inMask = smoothstep(bigInner + 2.0 * px, bigInner - 2.0 * px, rp) * smoothstep(0.22, 0.48, uGate);
  vec3 col = mix(cOut * outVis, cIn, inMask);

  // 5 concentric segmented rings: k=4..1 fly past the camera first (ref 1:06:18-19),
  // leaving ONLY the big thick dark segmented ring (k=0) framing the pass-through at 1:06:19.5!
  const float NSEG = 32.0;
  for (int k = 4; k >= 0; k--) {
    float fk = float(k);
    float rOuter;
    if (k == 0) {
      rOuter = bigOuter;
    } else {
      // Earlier rings arrive and fly past the screen before u=0.92
      float uEnd = 0.94 - fk * 0.075;
      float uStart = max(0.02, 0.10 - fk * 0.02);
      if (uGate < uStart || uGate > uEnd + 0.02) continue;
      float uk = clamp((uGate - uStart) / max(uEnd - uStart, 0.05), 0.0, 1.0);
      rOuter = 0.024 * pow(1.45 / 0.024, pow(uk, 1.55));
    }
    if (rOuter < 0.018 || rOuter > 1.42) continue;
    float thick = rOuter * (k == 0 ? 0.24 : 0.155);
    float rInner = max(0.008, rOuter - thick);
    if (rp < rInner - 2.0 * px || rp > rOuter + 2.0 * px) continue;

    float aRing = ta + (mod(fk, 2.0) < 0.5 ? 1.0 : -1.0) * (0.16 * uGate + fk * 0.13);
    float segCoord = (aRing / TAU + 0.5) * NSEG;
    float segId = mod(floor(segCoord), NSEG);
    float sf = fract(segCoord) - 0.5;
    float rf = (rp - rInner) / max(thick, 1e-4);

    float segCov = smoothstep(0.455, 0.415, abs(sf));
    float radCov = smoothstep(rInner - 1.5 * px, rInner + 1.5 * px, rp)
                 * smoothstep(rOuter + 1.5 * px, rOuter - 1.5 * px, rp);
    float mask = radCov * segCov;
    if (mask < 0.005) continue;

    float rimBev = 1.0 - smoothstep(0.0, 0.14, min(rf, 1.0 - rf));
    float sideBev = smoothstep(0.32, 0.42, abs(sf));
    vec3 Nm = normalize(vec3(sign(sf) * sideBev * 0.55, (rf - 0.5) * 0.75, 1.0));
    float spK = pow(max(dot(Nm, uBsKey.xyz), 0.0), 22.0);
    float spH = pow(max(Nm.z, 0.0), 28.0);

    vec3 segCol = (k == 0 ? vec3(0.070, 0.078, 0.092) : vec3(0.088, 0.098, 0.116));
    segCol *= (0.72 + 0.42 * smoothstep(0.0, 0.5, rf) * (1.0 - 0.32 * smoothstep(0.5, 1.0, rf)));
    segCol += vec3(0.78, 0.85, 0.94) * (spK * 0.42 + spH * 0.26) * (0.75 + 0.5 * kick);
    segCol += vec3(0.40, 0.45, 0.54) * rimBev * 0.36;

    float hs = h21(vec2(segId * 1.73 + fk * 13.1, fk * 7.3 + 2.9));
    if (hs > 0.88 && k > 0) {
      float hc = h21(vec2(segId * 4.1, fk * 11.7 + 5.3));
      vec3 lit = hc < 0.42 ? vec3(1.00, 0.09, 0.14) * (0.95 + 0.45 * kick)
               : (hc < 0.80 ? vec3(0.04, 0.72, 1.00) * (0.95 + 0.45 * snare)
                            : vec3(0.93, 0.96, 1.00) * (0.90 + 0.35 * kick));
      float core = smoothstep(0.06, 0.22, min(rf, 1.0 - rf)) * smoothstep(0.41, 0.28, abs(sf));
      segCol = mix(segCol, min(lit, vec3(0.95)), 0.92 * core + 0.40 * (1.0 - core));
    } else if (k > 0) {
      for (int ds = -1; ds <= 1; ds += 2) {
        float nid = mod(segId + float(ds) + NSEG, NSEG);
        float nhs = h21(vec2(nid * 1.73 + fk * 13.1, fk * 7.3 + 2.9));
        if (nhs > 0.88) {
          float nhc = h21(vec2(nid * 4.1, fk * 11.7 + 5.3));
          vec3 nlc = nhc < 0.42 ? vec3(1.00, 0.09, 0.14) : (nhc < 0.80 ? vec3(0.04, 0.72, 1.00) : vec3(0.93, 0.96, 1.00));
          segCol += nlc * 0.32 * (0.6 + 0.6 * spK);
        }
      }
    }

    float ringVis = smoothstep(0.018, 0.055, rOuter);
    col = mix(col, min(segCol, vec3(0.95)), mask * ringVis);
  }

  // pass 8: radial streaks removed; tube-locked rim rings are drawn in burningSky()

  float pinR = 0.025 * shortSide;
  col *= smoothstep(pinR * 0.40, pinR, rp);
  return col;
}

// ---- Stage 3a pass 8: concentric metal rings hugging the outside of the transition rim ----
// Rings sit at fixed depths in tube space: log-radius = travel + k*spacing, so they move outward
// exactly with the wall pattern (never faster) and stay round in the bent tube's own coordinates.
vec3 applyRimRings(vec3 col, vec2 tubeP, float rimR, float travelLog, float vis) {
  float rp = length(tubeP);
  float px = 1.0 / res.y;
  if (vis <= 0.001 || rimR < 0.010) return col;
  if (rp < rimR - 3.0 * px || rp > rimR * 1.62 + 10.0 * px) return col;
  float kick = uBsB.x;
  float ta = atan(tubeP.y, tubeP.x);
  const float SP = 0.1045;                 // log-radius spacing -> ~4-5 rings inside [rim, 1.6 rim]
  float lr = log(max(rp, 1e-5));
  float u = (lr - travelLog) / SP;
  float k0 = floor(u);
  // band mask: nothing inside the rim; quick fade-in just outside it; fade out toward 1.6x rim
  float bandIn = smoothstep(rimR - 0.5 * px, rimR + 2.5 * px, rp);
  float bandOut = 1.0 - smoothstep(rimR * 1.46, rimR * 1.60, rp);
  float band = bandIn * bandOut * vis;
  if (band <= 0.001) return col;
  float bgL = dot(col, vec3(0.2126, 0.7152, 0.0722));
  float bright = smoothstep(0.16, 0.40, bgL);
  float lift = 1.0 + 0.45 * kick;
  float darkA = 0.0;
  vec3 haloSum = vec3(0.0);
  vec3 coreC = vec3(0.0);
  float coreA = 0.0;
  for (int i = -6; i <= 7; i++) {
    float k = k0 + float(i);
    float rk = exp(travelLog + k * SP);
    if (rk < rimR * 0.995 || rk > rimR * 1.61) continue;
    float dpx = abs(rp - rk) / px;
    if (dpx > 11.0) continue;
    float isGold = mod(k, 2.0);
    // metal colours (linear-ish display values): gold (255,200,90), silver (215,225,240)
    vec3 cCore = mix(vec3(0.700, 0.800, 0.980), vec3(1.000, 0.720, 0.240), isGold);
    vec3 cHalo = mix(vec3(0.50, 0.64, 0.95), vec3(1.000, 0.52, 0.12), isGold);   // cool chrome vs warm amber
    // silver: sharp specular glint travelling around the ring (kept cool, never pure white)
    float gl = pow(max(cos(ta * 2.0 - t * 1.6 + k * 1.3), 0.0), 22.0);
    cCore = mix(cCore, vec3(0.90, 0.95, 1.00), gl * (1.0 - isGold) * 0.45);
    cCore = mix(cCore, vec3(1.00, 0.86, 0.45), gl * isGold * 0.30);
    float core = 1.0 - smoothstep(0.55, 1.30, dpx);          // crisp ~2 px core
    float halo = exp(-dpx * dpx / (2.0 * 3.2 * 3.2)) * (1.0 - smoothstep(6.0, 10.0, dpx));
    float outline = smoothstep(0.9, 1.6, dpx) * (1.0 - smoothstep(2.2, 3.0, dpx));
    darkA = max(darkA, outline);
    haloSum += cHalo * halo * 0.55;
    if (core > coreA) { coreA = core; coreC = cCore; }
  }
  // dark ~1 px outline under the rings on bright scenes so gold/silver read against stained glass
  col *= 1.0 - 0.78 * darkA * bright * band;
  // halo: additive in the ring's own colour, capped
  col += min(haloSum, vec3(0.85)) * band * lift * mix(1.0, 1.15, bright);
  // core: opaque metal colour (reads as metal, not a white add), slightly lifted on kicks
  vec3 coreOut = coreC * (1.0 + 0.12 * kick);
  coreOut /= max(1.0, max(coreOut.r, max(coreOut.g, coreOut.b)));   // kick lift keeps the metal hue
  col = mix(col, coreOut, coreA * band);
  return col;
}

vec3 burningSky(){
  gTravel = uBsG;
  gChromeTravel = uBsM.w > 0.0 ? uBsM.w : uBsG;
  float rot = uBsC.z, tension = uBsC.w;
  float wI = uBsD.x, wV = uBsD.y, wB = uBsD.z, wD = uBsD.w;
  float wK = uBsE.x, wO = uBsE.y, outroFade = uBsE.w;
  float inhale = uBsF.x, explode = uBsF.y, outroHold = uBsF.w;

  vec2 uv0 = (gl_FragCoord.xy - .5*res)/res.y;
  // ---- stage 2d: true perspective bent tube ----
  float shortSide = min(res.x, res.y)/res.y;
  vec2 bendB = uBsJ*shortSide;
  float bendL = length(bendB);
  float bendMag = clamp(bendL/shortSide/0.26, 0., 1.);
  vec2 bendDir = bendL > 1e-5 ? bendB/bendL : vec2(1., 0.);
  vec2 scrP = uv0;
  { // camera roll / banking into turns
    float ra = uBsL, rc = cos(ra), rs = sin(ra);
    uv0 = mat2(rc, -rs, rs, rc)*uv0;
  }
  float tubeZ = 1.0;
  vec2 tubeP = uv0;
  {
    const float Rtube = 1.0;
    float z = Rtube/max(length(uv0), 1e-4);
    vec2 p = uv0;
    vec2 bUse = bendB;
    float bMax = 0.30*shortSide;
    if (length(bUse) > bMax) bUse *= bMax/length(bUse);
    for (int it = 0; it < uBsIters; it++) {
      float g = (z*z)/(z*z + 36.0);
      p = uv0 - bUse*g;
      float zn = Rtube/max(length(p), 1e-4);
      if (abs(zn - z) <= 0.0015*max(z, 1e-4)) break;
      z = sqrt(max(z, 1e-4)*max(zn, 1e-4));
    }
    {
      float g = (z*z)/(z*z + 36.0);
      p = uv0 - bUse*g;
      z = Rtube/max(length(p), 1e-4);
    }
    tubeP = p;
    tubeZ = z;
    uv0 = p;
  }
  float lzE = log(max(tubeZ, 1e-3));
  float cs = cos(rot), sn = sin(rot);
  vec2 uvBase = mat2(cs, -sn, sn, cs)*uv0;
  { // stage 2b/2e/2f: CCW verse spin
    float va = uBsK, vc = cos(va), vs = sin(va);
    uvBase = mat2(vc, -vs, vs, vc)*uvBase;
  }

  vec3 col;
  bool outChrome = uBsM.x > 0.5;
  bool inChrome  = uBsM.y > 0.5;
  // ---- stage 2g2 + 3a: expanding-hole aperture (1) or segmented ring gate (2) ----
  if (uBsP0.x > 1.5) {
    float pDimIn = uBsP0.z;
    float pNextT = uBsP0.w;
    float uGate = uBsM.z;
    float nwIO = uBsP1.w;
    float nwV = uBsP2.x, nwB = uBsP2.y, nwD = uBsP2.z, nwK = uBsP2.w;
    vec3 cOut = vec3(0.0);
    if (uGate < 0.28) {
      cOut = outChrome
        ? renderChromeScene(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, tension, inhale, explode, 1.0, uBsN.x, 0)
        : renderBsTunnel(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir,
                         wI, wV, wB, wD, wK, wO, outroFade, outroHold, tension, inhale, explode, uBsH, 1.0, 1.0, uBsN.z);
    }
    vec3 cIn = vec3(0.0);
    float bigInner = 0.76 * 0.022 * pow(1.42 / 0.022, pow(clamp((uGate - 0.12) / 0.88, 0.0, 1.0), 1.55));
    if (uGate > 0.20 && length(tubeP) < bigInner + 0.015) {
      cIn = inChrome
        ? renderChromeScene(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, pNextT, 0.0, 0.0, pDimIn, uBsN.y, 1)
        : renderBsTunnel(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir,
                         nwIO, nwV, nwB, nwD, nwK, 0.0, 0.0, 0.0, pNextT, 0.0, 0.0, uBsP3, pDimIn, 0.0, uBsN.w);
    }
    col = renderRingGate(uvBase, tubeP, shortSide, uGate, cOut, cIn);
  } else if (uBsP0.x > 0.5) {
    float pRad = uBsP0.y;
    float pDimIn = uBsP0.z;
    float pNextT = uBsP0.w;
    float rp = length(tubeP);
    float px = 1.0 / res.y;
    float band = max(2.5 * px, max(pRad * 0.20, 14.0 * px)); // wide enough for the radial streaks
    float nwIO = uBsP1.w;
    float nwV = uBsP2.x, nwB = uBsP2.y, nwD = uBsP2.z, nwK = uBsP2.w;

    if (rp < pRad - band) {
      col = inChrome
        ? renderChromeScene(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, pNextT, 0.0, 0.0, pDimIn, uBsN.y, 1)
        : renderBsTunnel(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir,
                         nwIO, nwV, nwB, nwD, nwK, 0.0, 0.0, 0.0, pNextT, 0.0, 0.0, uBsP3, pDimIn, 0.0, uBsN.w);
    } else if (rp > pRad + band) {
      col = outChrome
        ? renderChromeScene(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, tension, inhale, explode, 1.0, uBsN.x, 0)
        : renderBsTunnel(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir,
                         wI, wV, wB, wD, wK, wO, outroFade, outroHold, tension, inhale, explode, uBsH, 1.0, 1.0, uBsN.z);
    } else {
      vec3 cOut = outChrome
        ? renderChromeScene(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, tension, inhale, explode, 1.0, uBsN.x, 0)
        : renderBsTunnel(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir,
                         wI, wV, wB, wD, wK, wO, outroFade, outroHold, tension, inhale, explode, uBsH, 1.0, 1.0, uBsN.z);
      vec3 cIn = inChrome
        ? renderChromeScene(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, pNextT, 0.0, 0.0, pDimIn, uBsN.y, 1)
        : renderBsTunnel(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir,
                         nwIO, nwV, nwB, nwD, nwK, 0.0, 0.0, 0.0, pNextT, 0.0, 0.0, uBsP3, pDimIn, 0.0, uBsN.w);
      float edge = smoothstep(-1.2*px, 1.2*px, pRad - rp);
      col = mix(cOut, cIn, edge);
    }
  } else {
    col = outChrome
      ? renderChromeScene(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir, tension, inhale, explode, 1.0, uBsN.x, 0)
      : renderBsTunnel(uvBase, tubeP, tubeZ, lzE, scrP, shortSide, bendL, bendMag, bendDir,
                       wI, wV, wB, wD, wK, wO, outroFade, outroHold, tension, inhale, explode, uBsH, 1.0, 0.0, uBsN.z);
  }

  // pass 8: tube-locked concentric gold/silver rings in the band [rim, 1.6 rim] outside the transition edge
  if (uBsP0.x > 1.5) {
    float uG8 = uBsM.z;
    float bigIn8 = 0.76 * 0.022 * pow(1.42 / 0.022, pow(clamp((uG8 - 0.12) / 0.88, 0.0, 1.0), 1.55));
    float rim8 = bigIn8 + 0.24 * bigIn8 / 0.76;   // outer edge of the final big ring
    float vis8 = smoothstep(0.22, 0.40, uG8) * (1.0 - smoothstep(0.90, 1.0, uG8));
    float trv8 = outChrome ? gChromeTravel * (2.45 / 5.2) : gTravel;
    col = applyRimRings(col, tubeP, rim8, trv8, vis8);
  } else if (uBsP0.x > 0.5) {
    float vis8 = smoothstep(0.010, 0.026, uBsP0.y);
    float trv8 = outChrome ? gChromeTravel * (2.45 / 5.2) : gTravel;
    col = applyRimRings(col, tubeP, uBsP0.y, trv8, vis8);
  }

  // ---- pass 13: music-reactive lights/colours (uniforms only; envelopes come from the precomputed analysis) ----
  {
    vec3 rHits = uLight13.w > 0.5 ? uLight13.xyz : uBsB.xyz;
    float rK = clamp(rHits.x, 0.0, 1.0);         // kick light: instant attack, 75 ms decay
    float rS = clamp(rHits.y, 0.0, 1.0);         // snare/clap light: 50 ms decay
    float rH = clamp(rHits.z, 0.0, 1.0);         // hat light: 50 ms decay
    float rSub = clamp(uBsA.x, 0.0, 1.0);        // sub/bass band
    float rMid = clamp(uBsA.z, 0.0, 1.0);        // mids (vocals)
    float rE = clamp(uBsC.y, 0.0, 1.0);          // section energy
    float rL = dot(col, vec3(0.2126, 0.7152, 0.0722));
    float rMx = max(col.r, max(col.g, col.b)), rMn = min(col.r, min(col.g, col.b));
    float rSat = (rMx - rMn) / max(rMx, 1e-3);
    float rHole = smoothstep(0.035, 0.11, length(tubeP));          // keep the central hole dark
    float rLit = smoothstep(0.02, 0.12, rL);                        // only lit pixels react
    float rEmit = smoothstep(0.10, 0.55, rL);                       // main emitters
    // energy: brightness ceiling rises in drops, dims in breakdowns
    float rGain = mix(0.86, 1.08, smoothstep(0.15, 0.85, rE));
    // sub/bass: glow + saturation breathe
    float rBass = rSub - 0.40;
    rGain *= 1.0 + 0.16 * rBass;
    // pass 13b: which part of the frame is a chrome look (variants 0-4); chrome gets a stronger kick pulse
    float rChrome = (uBsM.x > 0.5 && uBsN.x < 4.5) ? 1.0 : 0.0;
    if (uBsP0.x > 0.5) {
      float rInnerChrome = (uBsM.y > 0.5 && uBsN.y < 4.5) ? 1.0 : 0.0;
      float rInnerR = uBsP0.x > 1.5
        ? 0.76 * 0.022 * pow(1.42 / 0.022, pow(clamp((uBsM.z - 0.12) / 0.88, 0.0, 1.0), 1.55))
        : uBsP0.y;
      rChrome = mix(rChrome, rInnerChrome, 1.0 - smoothstep(rInnerR - 0.004, rInnerR + 0.004, length(tubeP)));
    }
    float rChromeEmit = smoothstep(0.04, 0.30, max(rL, 0.65 * rMx));
    float rPeak = mix(1.0 + 1.60 * (0.25 + 0.75 * rEmit), 2.2 + 1.3 * rChromeEmit, rChrome);
    // darker between beats, with a small floor; instant return on the kick
    float rBase = 0.45;
    rGain *= mix(rBase, rPeak, rK);
    float rMask = smoothstep(0.004, 0.025, rMx);
    // wider protection around the central hole when the lights flash
    float rFlashHole = smoothstep(0.08, 0.22, length(tubeP));
    col *= mix(1.0, rGain, (rGain > 1.0 ? min(rHole, rFlashHole) : rHole) * rMask);
    float rSatK = clamp(1.0 + 0.30 * rBass + 0.20 * rK * rEmit, 0.75, 1.35);
    col = mix(vec3(dot(col, vec3(0.2126, 0.7152, 0.0722))), col, mix(1.0, rSatK, rHole));
    // secondary colour = saturated mid-bright pixels
    float rSec = smoothstep(0.25, 0.60, rSat) * smoothstep(0.05, 0.25, rL) * (1.0 - smoothstep(0.70, 0.95, rL));
    // mids/vocals: slight hue drift of the secondary colour (+/- ~12 deg)
    float rAng = (rMid - 0.5) * 0.42 * rSec * rHole;
    { const vec3 k = vec3(0.5773503); float c = cos(rAng), sn = sin(rAng);
      col = max(col * c + cross(k, col) * sn + k * dot(k, col) * (1.0 - c), 0.0); }
    // snare/clap: white-metal glint on the secondary colour
    col = mix(col, vec3(0.93, 0.95, 1.0) * max(rMx, 0.35), 0.50 * rS * rSec * rHole);
    // hats: tiny sparkles on the outer bright dots
    float rOuter = smoothstep(0.22, 0.42, length(scrP));
    float rDot = smoothstep(0.45, 0.80, rL);
    vec2 rCell = floor(gl_FragCoord.xy / 2.0);
    float rRnd = fract(sin(dot(rCell, vec2(12.9898, 78.233)) + floor(t * 30.0) * 0.37) * 43758.5453);
    float rSpk = step(0.86, rRnd) * rDot * rOuter * rH * rHole;
    col += vec3(1.0, 0.98, 0.93) * rSpk * 0.45;
    col = max(col, 0.0);
    // keep white clip <= 1%: soft rolloff of reactive highlights above 0.80
    float rHi = max(col.r, max(col.g, col.b));
    float rLo = min(col.r, min(col.g, col.b));
    // saturated highlights may go higher; near-white highlights keep the earlier rolloff
    float rKnee = mix(1.60, 0.80, smoothstep(0.35, 0.75, rLo / max(rHi, 1e-4)));
    float rSpan = mix(0.60, 0.18, smoothstep(0.35, 0.75, rLo / max(rHi, 1e-4)));
    if (rHi > rKnee) col *= (rKnee + rSpan * (1.0 - exp(-(rHi - rKnee) / rSpan))) / rHi;
  }
  // filmic shoulder: no flat clip
  col = col / (1.0 + 0.95*max(col - 0.62, 0.0));
  // pass 18b: vortex kicks scale saturated colour; preserve hue after the filmic shoulder
  if (gVortexKick18b > 0.0) {
    float vOuter = (outChrome && uBsN.x > 26.5) ? 1.0 : 0.0;
    float vMask = vOuter;
    if (uBsP0.x > 0.5) {
      float vInner = (inChrome && uBsN.y > 26.5) ? 1.0 : 0.0;
      float vR = uBsP0.x > 1.5
        ? 0.76 * 0.022 * pow(1.42 / 0.022, clamp((uBsM.z - 0.12) / 0.88, 0.0, 1.0))
        : uBsP0.y;
      vMask = mix(vInner, vOuter, smoothstep(vR - 0.004, vR + 0.004, length(tubeP)));
    }
    float vMax = max(col.r, max(col.g, col.b));
    col = mix(col, gVortexHue18b * min(vMax * 1.75, 0.96), vMask * gVortexKick18b);
  }
  col += (bayer4(gl_FragCoord.xy) - .5)/255.;
  return clamp(col, 0., 1.);
}

void main(){
  if (uBsOn > 0.5){ o = vec4(burningSky(), 1.); return; }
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
    if (sDark.x > 0. || sRestart.x > 0.){                        // v5l DARK / RESTART: warm lattice disc on stars (ref 7.2-10 s), grows to fill the frame
      float tR = sDark.y + sRestart.y;                            // 0 at 7.2 s
      float D = 0.2270*exp(0.285*tR)*(1. + 0.110*pow(clamp((tR - 1.9)/.7, 0., 1.), 1.3));   /* v5s: disc growth after 9.1 s matched to the ref's measured edge radius */   /* v5s: disc size matched to the ref (7.2 s on only) */
      D = mix(D, 1.6, smoothstep(9.000, 10.000, tR));
      vec3 m = latDisc(uv, D, tR);
      float fieldW = sRestart.x > 0. ? 0. : 1. - smoothstep(.05, .2, sDark.y);
      float Rb = D*1.12 + .15*smoothstep(0., .04, sDark.y); vec3 bg = mix(stars(), washT(r, D*1.14, clamp(87 + int(floor(sDark.y*30. + .25)), 87, 90)), fieldW*smoothstep(Rb, Rb + .04, r));
      bg *= smoothstep(D*1.04, D*1.12, r);
      col = mix(bg, m, 1. - smoothstep(D*1.0, D*1.01, r));
      { float ho = smoothstep(D*.99, D*1.01, r); col = gHB > 0. ? col + vec3(1.,.46,.12)*gHB*exp(-(r - D)/(0.045*D))*ho : col*(1. + gHB*ho); gHB = 0.; }   /* v5s: per-phase halo outside the disc (whole-frame vs disc luma) */
    } else {
      bool isBuild = sSweep.x > 0. && sStrobe.x <= 0. && sRestart.x <= 0.;
      gBF = isBuild ? smoothstep(0., 0.150, sSweep.y) : 0.; gWV = isBuild ? 1. - smoothstep(0., 0.300, sSweep.y) : 0.; gTL = (isBuild && sSweep.y >= 0.) ? 1. - smoothstep(0., 0.400, sSweep.y) : 0.;   /* v5s: ramp into the build (soften the f19/20 jump) */   /* v5s: build-section petal star gate */
      if (!isBuild){ col = halo(uv, R, -ph, 1.0, core, tt, 0.) * gain;   /* strobe/other: unchanged v2h path */
        if (sStrobe.x > 0.){ int ni = clamp(int(floor(sStrobe.y*30. + .25)), 0, 90);      /* v5s: strobe rebuilt frame-by-frame from ref n431-n521 */
          float Dv = SDD[ni];
          float tq = sStrobe.y - 2.9;
          float uu = clamp(sStrobe.y - 2.000, 0., 2.9 - 2.000);
          col = washT(r, ni >= 87 ? Dv*1.14 : Dv, ni);
          col *= mix(1., smoothstep(Dv*1.04, Dv*1.35, r), smoothstep(-0.040, 0., tq));
          vec3 mm = mix(vec3(.56,.51,.60), vec3(.40,.36,.46), smoothstep(0., Dv, r));   /* grey disc (ref n431-490: small grey disc growing slowly) */
          if (ni >= 60) mm = mix(mm, latDisc(uv, Dv, tq)*mix(0.400, 1., smoothstep(-.7, 0., tq)), smoothstep(0.100, 0.500, uu));   /* grey -> lattice from 6.3 s */
          col = mix(col, mm, 1. - smoothstep(Dv*0.97, Dv*1.02, r)); } }
      else {                                                         /* v2i build path only */
        float cB = .0175;                                            /* halved core -> halo field starts at .033 */
        float tw = smoothstep(1.80, 1.95, sSweep.y);                 /* ~f414-f418: halo takes over as before */
        vec3 hl = halo(uv, R, -ph, 1.0, cB, tt, 0.) * gain * (1. - LGAIN*exp(-pow((sSweep.y - LPK)/.07, 2.)) - .20*exp(-pow((sSweep.y - 2.33)/.045, 2.)));   /* late-halo brightness trim around f425 */
        float fade = 1. - smoothstep(1.55, 2.05, sSweep.y);
        float wLate = fade*smoothstep(max(R*2.0, .036), max(R*3.2, .044) + .001, r);
        float ringA = smoothstep(.60, .80, sSweep.y);           /* ring only from ~f380 */
        gCY = smoothstep(.10, .34, sSweep.y); gPH = sSweep.y*0.900 + (1.010 - 0.900);   /* v5s: slower palette sweep, same phase at f390 */   /* v5s: f370/f390 field lands on blue/purple (ref corners dark purple there) */   /* v2p: ~1.3 cycles/s from ~f372 */
        float zr = mix(r, pow(pow(abs(uv.x),4.) + pow(abs(uv.y),4.), .25)*1.02, .92*ringA);   /* v2p: squarer (L4) dark zone */
        float wEarly0 = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr);   /* petals pushed out to ~2x core radius+ */   /* dark gap before the petals */   /* clear dark-navy zone round the core */
        float wgt = 0.;
        float dkr = smoothstep(.70, 1.0, sSweep.y);   /* v2o: darkening starts earlier (f380 ~17% blue) */                 /* f380 -> f390 darkening ... */
        gBK = 1. + -0.030*(1. - smoothstep(.25,.55,sSweep.y)) - 0.030*smoothstep(.45,.7,sSweep.y) - 0.550*dkr; gIK = 0.050*dkr;   /* v2p: navy floor darkens earlier -> blue ~25/17/9 */   /* v2n: lifted navy floor */
        gEA = clamp(-sSweep.y/1.930, 0., 1.); gEA = gEA*gEA*(3. - 2.*gEA); { float tq0 = sSweep.y + 1.9333; float fk[8] = float[8](1.35,1.25,1.12,1.02,.96,.92,.92,1.); float ft[8] = float[8](0.,.3,.6,.9,1.2,1.5,1.8,1.9333); gFN = fk[7]; for (int i=0;i<7;i++) if (tq0 <= ft[i+1]) { gFN = mix(fk[i], fk[i+1], clamp((tq0 - ft[i])/(ft[i+1]-ft[i]), 0., 1.)); break; } gFN = mix(gFN, 1.095, 1.000); }   /* v5s: fineness schedule fitted to the ref radial frequency */   /* v5s: flattened (its slope drove most of the 0-2 s native motion: lag-1 MAD 58 vs ref 22) */   /* v5s: 0-1.93 s */
        float yz = sSweep.y < 0. ? 0.400*sSweep.y + 0.300*(max(sSweep.y + 1.0, 0.) - 1.) : sSweep.y*0.600;   /* v5s: a little more drift in 1-2 s only (0-1 s native match kept) */   /* v5s: slower build drift (2-3 s MAD toward ref 55); slower 0-2 s drift (native lag-1 MAD 58 vs ref 22) */   /* v5s: gentler 0-2 s drift (MAD toward ref 63/58) */   /* v5s: slower drift before 1.93 s (ref 0-2 s motion is gentler) */
        vec3 m = petalsSN(uv, .92*yz + .4, .35*yz, NPO);
        float wEarly = smoothstep(.040 + 0.020*ringA, .072 + 0.012*ringA, zr + 0.080*ringA*(dot(m, vec3(.3,.5,.2)) - .30) + 0.030*ringA*(h21(vec2(floor(atan(uv.y,uv.x)*4.0), 3.)) - .5));   /* v5s: wider irregular navy zone at f390 */   /* v2p: petal silhouettes poke into the dark zone -> irregular */
        wgt = mix(wEarly, wLate, tw);
        float L = dot(m, vec3(.3,.5,.2)) / .74;
        vec3 red = vec3(min(1., L*1.45), L*L*.38, L*L*L*.17);
        float rc = mix(1.2, -.1, smoothstep(.4, 1.9, sSweep.y));
        m = mix(m, red, smoothstep(rc-.12, rc+.12, r));
        { vec3 T = cycT(gPH); const vec3 W7 = vec3(.2126,.7152,.0722);      /* v2p: whole-field palette sweep, Rec.709 luma kept (grey fill on dark hues), white tips protected */
          float lm = dot(m, W7); lm = mix(lm, max(lm, 0.00), gCY*smoothstep(.42, .55, r)); float lT = max(dot(T, W7), .05);
          vec3 rs = T*min(lm/lT, 1./max(T.r, max(T.g, T.b)));
          rs += (lm - dot(rs, W7))*.62;
          rs = mix(rs, T, smoothstep(.42, .55, r));   /* v5s: outer field takes the palette colour itself (dark purple stays dark) */
          float keep = smoothstep(.70, .92, min(m.r, min(m.g, m.b)));
          vec3 fld = mix(m, clamp(rs, 0., 1.), gCY*(.04 + .96*smoothstep(.40, .54, r))*(1.-keep));
          m = mix(fld, m, smoothstep(0.550, 1.100, gCVa)*(1. - smoothstep(0.480, 0.600, r)));   /* v5s: fuller cells -> later sweep gate (keeps corner cycle) */ }                  /* v5s: sweep on field + gaps only, petal bodies unswept */
        vec4 rg = buildRing(r);
        rg.a *= ringA;
        vec3 early = mix((vec3(.03,.09,.44) + .22*m)*mix(1., 0.190, ringA), m, wEarly);   /* v2p: bluer navy, not black */   /* dark navy zone at f390 */   /* dim royal-blue zone, faint petal ghosts, soft edge */
        early = mix(early, rg.rgb, rg.a*(1.-wEarly));
        vec3 late = mix(hl, m, wLate);
        col = mix(early, late, tw);
        { float yy = sSweep.y;        /* v2p: luma shaping through the sweep (f370 .33 .. f416 1.87) */
          float lg = yy < .67 ? mix(0.11, 0.05, smoothstep(.33,.67,yy)) : yy < 1.0 ? mix(0.05, 0.34, smoothstep(.67,1.,yy)) : yy < 1.33 ? mix(0.34, 0.2, smoothstep(1.,1.33,yy)) : yy < 1.53 ? mix(0.2, 0.12, smoothstep(1.33,1.53,yy)) : yy < 1.8 ? mix(0.12, 0.07, smoothstep(1.53,1.8,yy)) : 0.07*(1. - smoothstep(1.83,1.97,yy));
          col *= 1. + lg*(1.-tw); }
        col *= 1. + DIPB*exp(-pow((sSweep.y - 1.97)/.075, 2.)) + .58*exp(-pow((sSweep.y - 2.083)/.033, 2.)) + .22*exp(-pow((sSweep.y - 1.48)/.15, 2.)) - .03*exp(-pow((sSweep.y - 1.83)/.07, 2.)) + 0.160*exp(-pow((sSweep.y - 2.0)/.035, 2.)) + 0.080*exp(-pow((sSweep.y - 1.720)/0.120, 2.)) + 0.045*exp(-pow((sSweep.y - 2.200)/.025, 2.)) + 0.080*exp(-pow((sSweep.y - 1.450)/0.250, 2.)) + 0.180*exp(-pow((sSweep.y - 1.860)/0.070, 2.));   /* v5s: f426 lift, f380-406 trim, f416 lift */   /* v5s: f410-417 trim */   /* v2p: trim f413-416 */   /* v2o: lift f422-f423 */   /* v2n: shallower f417-f421 dip */
        col *= 1. - 0.450*smoothstep(.030, .034, r)*(1. - smoothstep(.037, .042, r))*(1. - smoothstep(.5, .9, sSweep.y))*(1. - tw);   /* v5s: dark core round the hub at f20-25 (ref darkcore .14) */
        col *= mix(1., 0.870*(1. - 0.800*(1. - smoothstep(.12, 0.400, max(col.r, max(col.g, col.b))))), (1. - tw)*smoothstep(0.0, 0.25, sSweep.y));   /* v5s: 2-4 s darker, dark gaps back */
        { float ra = smoothstep(1.000, 1.200, sSweep.y)*(1. - tw); float q = r/(0.78*(1. + 1.600*max(sSweep.y - 1.27, 0.)));   /* v5s: crisp ref hub ring (n400-412): dark gap, blue, white-cyan, yellow, orange, red, expanding */
          col = mix(col, col*0.550, ra*(1. - smoothstep(.095, .13, q)));   /* v5s: lighter surround (f35 core .34 vs ref .11) */
          col = mix(col, vec3(.55,.03,.02), ra*exp(-pow((q - .092)/.018, 2.)));
          col = mix(col, vec3(1.,.45,.04), ra*exp(-pow((q - .078)/.008, 2.)));
          col = mix(col, vec3(1.,.85,.25), ra*exp(-pow((q - .069)/.004, 2.)));
          col = mix(col, vec3(.85,1.,1.), ra*exp(-pow((q - .062)/.004, 2.)));
          col = mix(col, vec3(.05,.20,.95), ra*max(exp(-pow((q - .053)/.006, 2.)), smoothstep(.040, .046, q)*(1. - smoothstep(.052, .058, q))));
          col = mix(col, vec3(.04,.0,.02), ra*exp(-pow((q - .042)/.003, 2.))); }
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
  if (tl<TB){ S.sweep=[1, tl-TB]; }                                 // v5s: 0-1.93 s is the same crossing lattice as the build, just earlier
  else if (tl<TK){ const b=(tl-TB)/(TK-TB); S.sweep=[1,tl-TB]; S.swell=[b*b,tl-TB]; }
  else { S.sweep=[0,TK-TB];                                       // finished states hold their local time so phases stay continuous
    if (tl<TH) S.strobe=[1,tl-TK];
    else { S.strobe=[0,TH-TK];
      if (tl<TD) S.dark=[1,tl-TH];
      else { S.dark=[0,TD-TH]; S.restart=[Math.min(1,(tl-TD)/0.8),tl-TD]; } } }
  /* v5s: no flat flash (ref has none) */                    // flat flash only at the end of restart (outside ref window)
  return {...S, beat:[k,age]};
}
let DRIVER = DEFAULT_DRIVER;
// ---- pass 5: visual sub-scenes <= 10 s, and chrome travel floored at the reference speed ----
// Stage 1 analysis is untouched. This wraps the driver and only changes which visual look is shown.
const REF_LOGR_MIN = 1.33;          // reference chrome min d(log radius)/dt, clip t=20-21.6
const CHROME_LOG_PER_TRAVEL = 2.45 / 5.2;
// ---- pass 13: musical speed curve ----
// multiplier on the existing travel velocity: energy 1x (breakdown) .. ~2.6x (drop), onset density up to +35%,
// strong-kick surge up to +40% (~150 ms), pre-drop ramp over the last bar; never below 1x (current floor); smoothed ~0.4 s.
function buildMusicSpeed(fn, plan) {
  try {
    const st = (typeof window !== 'undefined') ? window.__stage1 : null;
    const data = st && st.data; if (!data || !data.frames) return null;
    const F = data.frames, AFPS = plan.AFPS, N = plan.N;
    const dfps = data.fps || 30;
    const at = (arr, t) => { if (!arr) return 0; const x = Math.max(0, Math.min(arr.length - 1, t * dfps)); const i = Math.floor(x), j = Math.min(arr.length - 1, i + 1); return arr[i] + (arr[j] - arr[i]) * (x - i); };
    const bar = 4 * (data.beatPeriod || 0.4);
    const kicks = data.kicks || [], hats = data.hats || [];
    const dens = new Float64Array(N);
    for (let i = 0; i < N; i++) { const t = i / AFPS; let c = 0; for (const k of kicks) if (k > t - bar && k <= t) c++; for (const h of hats) if (h > t - bar && h <= t) c += 0.5; dens[i] = c; }
    const ds = Array.from(dens).sort((a, b) => a - b); const dRef = Math.max(1, ds[Math.floor(ds.length * 0.9)]);
    const drops = (data.sections || []).filter(s => s.label === 'drop').map(s => (s.start != null ? s.start : s.t0 != null ? s.t0 : s.f0 / dfps));
    const raw = new Float64Array(N), base = new Float64Array(N), travel0 = new Float64Array(N), chrome0 = new Float64Array(N);
    for (let i = 0; i < N; i++) {
      const t = i / AFPS, b = fn(t).bs || {};
      travel0[i] = b.travel || 0; chrome0[i] = plan.chromeDepth[Math.max(0, Math.min(plan.N - 1, Math.round(t * AFPS)))];
      const E = at(F.sectionEnergy, t);
      const e = Math.max(0, Math.min(1, (E - 0.15) / 0.6)), es = e * e * (3 - 2 * e);
      let m = 1.0 + 1.6 * es;
      m *= 1.0 + 0.35 * Math.max(0, Math.min(1, dens[i] / dRef));
      const k = b.kick || 0;
      m *= 1.0 + 0.40 * Math.max(0, Math.min(1, (k - 0.35) / 0.5));
      for (const d of drops) if (t >= d - bar && t < d) { const u = (t - (d - bar)) / bar; m *= 1.0 + 0.6 * u * u * (3 - 2 * u); }
      raw[i] = m; base[i] = 1.0 + 1.6 * es;
    }
    // smooth ~0.4 s (zero-phase: forward + backward one-pole)
    const a = 1 - Math.exp(-1 / (0.22 * AFPS));
    const sm = Float64Array.from(raw);
    for (let i = 1; i < N; i++) sm[i] = sm[i - 1] + (sm[i] - sm[i - 1]) * a;
    for (let i = N - 2; i >= 0; i--) sm[i] = sm[i + 1] + (sm[i] - sm[i + 1]) * a;
    // pass 13b: soft knee above 2.3x into a 3.0x ceiling; lower speeds unchanged
    const mult = new Float64Array(N);
    for (let i = 0; i < N; i++) {
      let m = Math.max(1, sm[i]);
      if (m > 2.3) {
        const d = m - 2.3;
        m = 2.3 + 0.7 * (1 - Math.exp(-d / 0.7));
      }
      mult[i] = Math.min(3.0, m);
    }
    const travel = new Float64Array(N), chrome = new Float64Array(N);
    travel[0] = travel0[0]; chrome[0] = chrome0[0];
    for (let i = 1; i < N; i++) {
      const mm = 0.5 * (mult[i] + mult[i - 1]);
      travel[i] = travel[i - 1] + Math.max(0, travel0[i] - travel0[i - 1]) * mm;
      chrome[i] = chrome[i - 1] + Math.max(0, chrome0[i] - chrome0[i - 1]) * mm;
    }
    const out = { N, AFPS, mult, travel, chrome, travel0, chrome0, drops };
    if (typeof window !== 'undefined') window.__musicSpeed = { t: Array.from({ length: N }, (_, i) => i / AFPS), mult: Array.from(mult), drops, base: Array.from(base) };
    return out;
  } catch (e) { console.warn('music speed failed', e); return null; }
}

// pass 13b: fast, deterministic lighting-only envelopes from the precomputed onsets; motion envelopes unchanged
const lightEnvCache = new WeakMap();
function lightEnvelopes(data) {
  if (lightEnvCache.has(data)) return lightEnvCache.get(data);
  const F = data.frames, fps = data.fps || 30, N = F.kick.length;
  const make = (times, src, decay) => {
    const out = new Float64Array(N), len = Math.ceil(decay * fps * 7) + 1;
    for (const tm of (times || [])) {
      const i = Math.round(tm * fps); if (i < 0 || i >= N) continue;
      let strength = Number(src[i]) || 0;
      // the onset list is rounded to 1 ms; allow a neighbouring frame if rounding moved it
      if (strength < 0.05) strength = Math.max(strength, Number(src[Math.min(N - 1, i + 1)]) || 0, Number(src[Math.max(0, i - 1)]) || 0);
      for (let d = 0; d < len && i + d < N; d++) {
        const v = strength * Math.exp(-d / (decay * fps));
        if (v > out[i + d]) out[i + d] = v;
      }
    }
    for (let i = 0; i < N; i++) out[i] = Math.min(1, out[i]);
    return out;
  };
  const env = { fps, N, kick: make(data.kicks, F.kick, 0.075), snare: make(data.snares, F.snare, 0.050), hat: make(data.hats, F.hat, 0.050) };
  lightEnvCache.set(data, env);
  return env;
}

function wrapVisualDriver(fn) {
  if (!fn || fn.__pass9) return fn;
  const REF_LOGR_MIN = 0.72;
  const CHROME_LOG_PER_TRAVEL = 2.45 / 5.2;
  const MAX_SCENE_LEN = 15.0;
  const CHROME_VAR_NAMES = ['red-cyan', 'blue-white', 'magenta-teal', 'amber-white', 'green-cyan'];
  const PAL_NAMES = ['blue-gold', 'crimson-ember', 'cyan-violet', 'orange-indigo'];
  let plan = null;
  const weightsFor = (label) => ({
    wIntro: label === 'intro' ? 1 : 0,
    wVerse: label === 'verse' ? 1 : 0,
    wBuild: label === 'buildup' ? 1 : 0,
    wDrop: label === 'drop' ? 1 : 0,
    wBreak: label === 'breakdown' ? 1 : 0,
    wOutro: label === 'outro' ? 1 : 0,
  });
  function build() {
    const st = (typeof window !== 'undefined') ? window.__stage1 : null;
    const data = st && (st.data || st.analysis);
    if (!data || !data.sections || !data.duration) return null;
    const AFPS = data.fps || 30;
    const N = data.frameCount || Math.round(data.duration * AFPS);
    const bpm = data.bpm || 150;
    const barDur = 4 * (60 / bpm);
    const sections = data.sections;
    const bars = [];
    for (let i = 0; i < N; i++) {
      const q = fn(i / AFPS);
      const bs = q && q.bs;
      if (!bs) return null;
      if (bs.isDownbeat) bars.push(i / AFPS);
    }

    // Pass 11: Chrome-only + 18 YT looks (5 chrome tiles + 3 YT originals + 15 YT variants)
    const pools = {
      intro: [
        { look: 'chrome:yt-C1-ice-silver',      chrome: 1, chromeVar: 18, pal: 0, style: 0, w: weightsFor('intro') },
        { look: 'chrome:yt-C-gold-particles',   chrome: 1, chromeVar:  7, pal: 0, style: 0, w: weightsFor('intro') },
        { look: 'chrome:yt-B1-cobalt-gold',     chrome: 1, chromeVar: 13, pal: 0, style: 0, w: weightsFor('intro') },
        { look: 'chrome:blue-white',            chrome: 1, chromeVar:  1, pal: 0, style: 0, w: weightsFor('intro') },
        { look: 'chrome:yt-C3-emerald-jade',    chrome: 1, chromeVar: 20, pal: 0, style: 0, w: weightsFor('intro') },
      ],
      outro: [
        { look: 'chrome:yt-C5-cyan-gold',       chrome: 1, chromeVar: 22, pal: 0, style: 0, w: weightsFor('outro') },
        { look: 'chrome:yt-B4-violet-ice',      chrome: 1, chromeVar: 16, pal: 0, style: 0, w: weightsFor('outro') },
        { look: 'chrome:yt-C3-emerald-jade',    chrome: 1, chromeVar: 20, pal: 0, style: 0, w: weightsFor('outro') },
        { look: 'chrome:blue-white',            chrome: 1, chromeVar:  1, pal: 0, style: 0, w: weightsFor('outro') },
        { look: 'chrome:amber-white',           chrome: 1, chromeVar:  3, pal: 0, style: 0, w: weightsFor('outro') },
        { look: 'chrome:green-cyan',            chrome: 1, chromeVar:  4, pal: 0, style: 0, w: weightsFor('outro') },
      ],
      verse: [
        { look: 'chrome:yt-B1-cobalt-gold',     chrome: 1, chromeVar: 13, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:yt-A1-ice-chrome',      chrome: 1, chromeVar:  8, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:red-cyan',              chrome: 1, chromeVar:  0, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:yt-B2-emerald-silver',  chrome: 1, chromeVar: 14, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:yt-A3-violet-silver',   chrome: 1, chromeVar: 10, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:yt-C4-violet-magenta',  chrome: 1, chromeVar: 21, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:yt-B-magenta-cyan',     chrome: 1, chromeVar:  6, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:blue-white',            chrome: 1, chromeVar:  1, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:yt-A-red-neon',         chrome: 1, chromeVar:  5, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:magenta-teal',          chrome: 1, chromeVar:  2, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:yt-B5-teal-coral',      chrome: 1, chromeVar: 17, pal: 0, style: 0, w: weightsFor('verse') },
        { look: 'chrome:yt-C-gold-particles',   chrome: 1, chromeVar:  7, pal: 0, style: 0, w: weightsFor('verse') },
      ],
      buildup: [
        { look: 'chrome:yt-A2-emerald-gold',    chrome: 1, chromeVar:  9, pal: 0, style: 0, w: weightsFor('buildup') },
        { look: 'chrome:yt-C2-crimson-ember',   chrome: 1, chromeVar: 19, pal: 0, style: 0, w: weightsFor('buildup') },
        { look: 'chrome:yt-A4-amber-crimson',   chrome: 1, chromeVar: 11, pal: 0, style: 0, w: weightsFor('buildup') },
        { look: 'chrome:green-cyan',            chrome: 1, chromeVar:  4, pal: 0, style: 0, w: weightsFor('buildup') },
        { look: 'chrome:yt-B3-crimson-amber',   chrome: 1, chromeVar: 15, pal: 0, style: 0, w: weightsFor('buildup') },
        { look: 'chrome:amber-white',           chrome: 1, chromeVar:  3, pal: 0, style: 0, w: weightsFor('buildup') },
        { look: 'chrome:yt-C-gold-particles',   chrome: 1, chromeVar:  7, pal: 0, style: 0, w: weightsFor('buildup') },
      ],
      drop: [
        { look: 'chrome:yt-A5-cyan-magenta',    chrome: 1, chromeVar: 12, pal: 1, style: 0, w: weightsFor('drop') },
        { look: 'chrome:yt-B3-crimson-amber',   chrome: 1, chromeVar: 15, pal: 2, style: 0, w: weightsFor('drop') },
        { look: 'chrome:yt-C2-crimson-ember',   chrome: 1, chromeVar: 19, pal: 1, style: 0, w: weightsFor('drop') },
        { look: 'chrome:yt-A-red-neon',         chrome: 1, chromeVar:  5, pal: 1, style: 0, w: weightsFor('drop') },
        { look: 'chrome:yt-B-magenta-cyan',     chrome: 1, chromeVar:  6, pal: 2, style: 0, w: weightsFor('drop') },
        { look: 'chrome:yt-A4-amber-crimson',   chrome: 1, chromeVar: 11, pal: 0, style: 0, w: weightsFor('drop') },
        { look: 'chrome:yt-B5-teal-coral',      chrome: 1, chromeVar: 17, pal: 3, style: 0, w: weightsFor('drop') },
        { look: 'chrome:yt-C4-violet-magenta',  chrome: 1, chromeVar: 21, pal: 2, style: 0, w: weightsFor('drop') },
        { look: 'chrome:magenta-teal',          chrome: 1, chromeVar:  2, pal: 3, style: 0, w: weightsFor('drop') },
        { look: 'chrome:red-cyan',              chrome: 1, chromeVar:  0, pal: 0, style: 0, w: weightsFor('drop') },
      ],
      breakdown: [
        { look: 'chrome:yt-C3-emerald-jade',    chrome: 1, chromeVar: 20, pal: 0, style: 0, w: weightsFor('breakdown') },
        { look: 'chrome:yt-B4-violet-ice',      chrome: 1, chromeVar: 16, pal: 0, style: 0, w: weightsFor('breakdown') },
        { look: 'chrome:yt-C1-ice-silver',      chrome: 1, chromeVar: 18, pal: 0, style: 0, w: weightsFor('breakdown') },
        { look: 'chrome:yt-C-gold-particles',   chrome: 1, chromeVar:  7, pal: 0, style: 0, w: weightsFor('breakdown') },
        { look: 'chrome:amber-white',           chrome: 1, chromeVar:  3, pal: 0, style: 0, w: weightsFor('breakdown') },
      ],
    };
    const cursors = { intro: 0, outro: 0, verse: 0, buildup: 0, drop: 0, breakdown: 0 };
    let prevLook = null;
    let prevPrevLook = null;
    let lastChromeVar = -1;

    const pickLook = (label, preferChrome) => {
      const pool = pools[label] || pools.verse;
      const cur = cursors[label] || 0;
      const n = pool.length;
      // Search deterministically from cursor; forbid prevLook, prevPrevLook (no ping-pong), and back-to-back same chromeVar
      for (let pass = 0; pass < 2; pass++) {
        for (let step = 0; step < n; step++) {
          const idx = (cur + step) % n;
          const cand = pool[idx];
          if (cand.look === prevLook || cand.look === prevPrevLook) continue;
          if (cand.chrome && cand.chromeVar === lastChromeVar) continue;
          if (pass === 0 && preferChrome && !cand.chrome) continue;
          cursors[label] = (idx + 1) % n;
          prevPrevLook = prevLook;
          prevLook = cand.look;
          if (cand.chrome) lastChromeVar = cand.chromeVar;
          return cand;
        }
      }
      const cand = pool[cur % n];
      cursors[label] = (cur + 1) % n;
      prevPrevLook = prevLook;
      prevLook = cand.look;
      if (cand.chrome) lastChromeVar = cand.chromeVar;
      return cand;
    };

    const scenes = [];
    for (let si = 0; si < sections.length; si++) {
      const sec = sections[si];
      const t0 = sec.start, t1 = sec.end;
      const len = t1 - t0;
      const cuts = [t0];
      if (len > MAX_SCENE_LEN + 1e-6) {
        // Cut on 8-bar boundaries when <= 15s (at 150 BPM, 8 bars = 12.8s), else 4-bar boundaries
        let chunkBars = (8 * barDur <= MAX_SCENE_LEN) ? 8 : 4;
        const target = chunkBars * barDur;
        let cursor = t0;
        while (t1 - cursor > MAX_SCENE_LEN + 1e-6) {
          const want = cursor + target;
          let best = null;
          for (const b of bars) {
            if (b <= cursor + 1.5 || b >= t1 - 1.2) continue;
            if (b - cursor > MAX_SCENE_LEN) continue;
            const d = Math.abs(b - want);
            if (best === null || d < Math.abs(best - want)) best = b;
          }
          if (best === null) best = Math.min(cursor + Math.min(target, MAX_SCENE_LEN - 0.5), t1);
          if (best <= cursor + 0.5) break;
          cuts.push(best);
          cursor = best;
        }
      }
      cuts.push(t1);
      for (let k = 0; k < cuts.length - 1; k++) {
        const a = cuts[k], b = cuts[k + 1];
        const mid = fn((a + b) * 0.5).bs;
        const label = sec.label;
        const wantChrome = true;
        const picked = pickLook(label, wantChrome);
        scenes.push({
          start: a, end: b, len: b - a, label,
          look: picked.look,
          chrome: picked.chrome,
          chromeVar: picked.chromeVar,
          pal: picked.pal,
          style: picked.style,
          w: picked.w,
          sectionChrome: mid.chrome > 0.5 ? 1 : 0,
        });
      }
    }

    const sceneAt = (t) => {
      for (let i = 0; i < scenes.length; i++) if (t >= scenes[i].start - 1e-6 && t < scenes[i].end - 1e-6) return i;
      return scenes.length - 1;
    };

    // pass 14: guarantee both helix families appear at least once
    {
      const helixLooks = [
        { look: 'chrome:helix-neon',   chrome: 1, chromeVar: 23 },
        { look: 'chrome:helix-chrome', chrome: 1, chromeVar: 24 },
      ];
      const okAt = (i, look) => {
        for (let j = Math.max(0, i - 2); j <= Math.min(scenes.length - 1, i + 2); j++) if (j !== i && scenes[j].look === look) return false;
        return true;
      };
      for (const h of helixLooks) {
        if (scenes.some(s => s.look === h.look)) continue;
        let placed = false;
        for (let i = 1; i < scenes.length - 1 && !placed; i++) {
          if (scenes[i].look.startsWith('chrome:helix-')) continue;
          if (!okAt(i, h.look)) continue;
          scenes[i].look = h.look; scenes[i].chrome = 1; scenes[i].chromeVar = h.chromeVar;
          placed = true;
        }
      }
    }

    // pass 15: guarantee the neon wireframe tunnel appears at least once
    {
      const wLook = 'chrome:wire-neon';
      const okW = (i) => {
        for (let j = Math.max(0, i - 2); j <= Math.min(scenes.length - 1, i + 2); j++) {
          if (j !== i && scenes[j].look === wLook) return false;
        }
        // replacing this scene must not make a neighbour equal to a look within 2 of that neighbour
        return true;
      };
      if (!scenes.some(sc => sc.look === wLook)) {
        let placed = false;
        for (let i = 1; i < scenes.length - 1 && !placed; i++) {
          if (scenes[i].look.startsWith('chrome:helix-')) continue;
          if (!okW(i)) continue;
          const prev1 = scenes[i - 1].look, prev2 = i >= 2 ? scenes[i - 2].look : null;
          const next1 = scenes[i + 1].look, next2 = i + 2 < scenes.length ? scenes[i + 2].look : null;
          if (wLook === prev1 || wLook === prev2 || wLook === next1 || wLook === next2) continue;
          // do not create a ping-pong: prev2 == current neighbour pattern after replacement
          if (prev2 && prev2 === next1) { /* unchanged by replacement */ }
          scenes[i].look = wLook; scenes[i].chrome = 1; scenes[i].chromeVar = 25;
          placed = true;
        }
      }
    }


    // pass 16: guarantee the liquid glass swirl appears at least once
    {
      const gLook = 'chrome:glass-swirl';
      if (!scenes.some(sc => sc.look === gLook)) {
        let placed = false;
        for (let i = 1; i < scenes.length - 1 && !placed; i++) {
          const cur = scenes[i].look;
          if (cur.startsWith('chrome:helix-') || cur === 'chrome:wire-neon') continue;
          const prev1 = scenes[i - 1].look, prev2 = i >= 2 ? scenes[i - 2].look : null;
          const next1 = scenes[i + 1].look, next2 = i + 2 < scenes.length ? scenes[i + 2].look : null;
          if (gLook === prev1 || gLook === prev2 || gLook === next1 || gLook === next2) continue;
          // don't replace a scene if that would drop a look that appears only once
          const count = scenes.filter(sc => sc.look === cur).length;
          if (count < 2) continue;
          scenes[i].look = gLook; scenes[i].chrome = 1; scenes[i].chromeVar = 26;
          placed = true;
        }
      }
    }


    // pass 17: guarantee the cosmic vortex appears at least once.
    // Every existing look now occurs once, so split a long scene instead of replacing one.
    {
      const vLook = 'chrome:cosmic-vortex';
      if (!scenes.some(sc => sc.look === vLook)) {
        let placed = false;
        for (let i = 1; i < scenes.length - 1 && !placed; i++) {
          const cur = scenes[i];
          if (cur.look.startsWith('chrome:helix-') || cur.look === 'chrome:wire-neon' || cur.look === 'chrome:glass-swirl') continue;
          const len = cur.end - cur.start;
          if (len < 6.0) continue;
          const mid = cur.start + len * 0.5;
          if (mid - cur.start < 2.4 || cur.end - mid < 2.4) continue;
          const prev1 = scenes[i - 1].look;
          const next1 = scenes[i + 1].look, next2 = i + 2 < scenes.length ? scenes[i + 2].look : null;
          if (vLook === cur.look || vLook === prev1 || vLook === next1 || vLook === next2) continue;
          const second = Object.assign({}, cur, {
            start: mid, len: cur.end - mid, look: vLook, chrome: 1, chromeVar: 27,
          });
          cur.end = mid;
          cur.len = mid - cur.start;
          scenes.splice(i + 1, 0, second);
          placed = true;
        }
      }
    }

    // Build portals for EVERY scene boundary (sync existing section portals + add internal cut portals)
    const srcPortals = (st.scene && st.scene.portals) ? st.scene.portals : [];
    const portals = [];
    for (let i = 1; i < scenes.length; i++) {
      const prev = scenes[i - 1], next = scenes[i];
      const existing = srcPortals.find(p => Math.abs(p.t - next.start) < 0.08);
      const lead = existing ? existing.lead : Math.min(1.5 * barDur, Math.max(0.7, prev.len - 0.35));
      const pType = existing ? existing.portalType : 'aperture';
      portals.push({
        t: next.start,
        lead,
        portalType: pType,
        nextChrome: next.chrome,
        nextChromeVar: next.chromeVar,
        nextW: next.w,
        nextPal: next.pal,
        nextStyle: next.style,
        nextTension: next.label === 'buildup' ? 0.25 : 0,
        dimIn: existing ? existing.dimIn : 1.0,
        rimCol: existing ? existing.rimCol : [0.8, 0.8, 0.85],
        fromLook: prev.look,
        toLook: next.look,
      });
    }
    portals.sort((a, b) => a.t - b.t);

    // Chrome travel: floor at reference minimum speed, scale with music energy
    const chromeDepth = new Float64Array(N);
    let depth = 0;
    const floorV = REF_LOGR_MIN / CHROME_LOG_PER_TRAVEL;
    let kickAcc = 0;
    for (let i = 0; i < N; i++) {
      const bs = fn(i / AFPS).bs;
      kickAcc += ((bs.kick || 0) - kickAcc) * (1 - Math.exp(-1 / (0.45 * AFPS)));
      const bpmK = Math.max(1, bpm / 150);
      let energy = 1.0 + 0.35 * kickAcc + 0.18 * (bpmK - 1);
      const lab = bs.section;
      if (lab === 'buildup') energy += 0.22;
      if (lab === 'drop') energy += 0.38;
      energy += 0.25 * (bs.portal && bs.portal.active ? 1 : 0);
      const v = floorV * energy;
      depth += v / AFPS;
      chromeDepth[i] = depth;
    }

    const timeline = scenes.map(s => ({
      start: +s.start.toFixed(3), end: +s.end.toFixed(3), length: +s.len.toFixed(3),
      section: s.label, look: s.look, chrome: s.chrome, chromeVar: s.chromeVar, palette: s.pal, style: s.style,
    }));
    const maxLen = Math.max(...timeline.map(s => s.length));
    let repeatFound = false;
    let pingPongFound = false;
    for (let i = 1; i < timeline.length; i++) {
      if (timeline[i].look === timeline[i - 1].look) repeatFound = true;
      if (i >= 2 && timeline[i].look === timeline[i - 2].look) pingPongFound = true;
    }
    const poolSizes = {};
    for (const k of Object.keys(pools)) poolSizes[k] = pools[k].length;
    const sameLookPortal = portals.some(p => p.fromLook === p.toLook);
    const nonChromeCount = timeline.filter(s => !s.chrome || !s.look.startsWith('chrome:')).length;
    const hasA = timeline.some(s => s.look.startsWith('chrome:yt-A'));
    const hasB = timeline.some(s => s.look.startsWith('chrome:yt-B'));
    const hasC = timeline.some(s => s.look.startsWith('chrome:yt-C'));
    const variantsUsed = Array.from(new Set(timeline.map(s => s.look)));
    const ok = (maxLen <= MAX_SCENE_LEN + 1e-6) && !repeatFound && !pingPongFound && !sameLookPortal && (nonChromeCount === 0) && hasA && hasB && hasC;
    if (typeof window !== 'undefined') {
      window.__visualScenes = { timeline, portals: portals.map(p => ({ t: +p.t.toFixed(3), type: p.portalType, from: p.fromLook, to: p.toLook })), maxLen, repeatFound, pingPongFound, sameLookPortal, nonChromeCount, hasA, hasB, hasC, variantsUsed, poolSizes, ok, bpm, barDur };
    }
    return { scenes, portals, chromeDepth, AFPS, N, sceneAt };
  }

  const wrapped = function driver(t) {
    const out = fn(t);
    if (!out || !out.bs) return out;
    if (!plan) plan = build();
    if (!plan) return out;
    const bs = { ...out.bs };
    const i = plan.sceneAt(t);
    const sc = plan.scenes[i];
    bs.wIntro = sc.w.wIntro; bs.wVerse = sc.w.wVerse; bs.wBuild = sc.w.wBuild;
    bs.wDrop = sc.w.wDrop; bs.wBreak = sc.w.wBreak; bs.wOutro = sc.w.wOutro;
    bs.chrome = sc.chrome;
    bs.chromeVar = sc.chromeVar;
    bs.lookStyle = sc.style;
    if (sc.label === 'drop' || sc.look.startsWith('drop:')) {
      bs.palette = sc.pal;
      bs.palW = [0, 1, 2, 3].map(k => k === (sc.pal | 0) ? 1 : 0);
    }
    if (typeof window !== 'undefined') {
      if (window.__forceChromeVar !== undefined && window.__forceChromeVar !== null) {
        bs.chrome = 1;
        bs.chromeVar = window.__forceChromeVar | 0;
      }
      if (window.__forceSwap !== undefined && window.__forceSwap !== null) {
        bs.swap = Number(window.__forceSwap);
      }
    }
    const ci = Math.max(0, Math.min(plan.N - 1, Math.round(t * plan.AFPS)));
    bs.chromeTravel = plan.chromeDepth[ci];

    // ---- pass 13: musical travel speed (precomputed multiplier, integrated so position is continuous and deterministic) ----
    if (!plan.spd) plan.spd = buildMusicSpeed(fn, plan);
    if (plan.spd) {
      const S = plan.spd, x = Math.max(0, Math.min(S.N - 1, t * S.AFPS)), i0 = Math.floor(x), i1 = Math.min(S.N - 1, i0 + 1), fr = x - i0;
      bs.travel = S.travel[i0] + (S.travel[i1] - S.travel[i0]) * fr;
      bs.chromeTravel = S.chrome[i0] + (S.chrome[i1] - S.chrome[i0]) * fr;
    }

    let active = null;
    for (const p of plan.portals) {
      if (t >= p.t - p.lead && t < p.t - 1e-6) {
        const u = Math.min(1, Math.max(0, (t - (p.t - p.lead)) / p.lead));
        const rad = 0.014 + 1.016 * Math.pow(u, 4.20);
        const dimIn = p.dimIn < 0.99 ? (0.72 + 0.14 * u * u) : 1.0;
        const nextPalW = [0, 0, 0, 0]; nextPalW[p.nextPal | 0] = 1;
        const pType = p.portalType === 'ring-gate' ? 2 : 1;
        active = {
          active: pType, u, rad, dimIn,
          nextTension: p.nextTension || 0, rimCol: p.rimCol,
          nextW: p.nextW, nextPalW,
          nextChrome: p.nextChrome ? 1 : 0,
          nextChromeVar: p.nextChromeVar || 0,
          nextStyle: p.nextStyle || 0,
          t: p.t,
        };
        break;
      }
    }
    bs.portal = active;
    return { ...out, bs };
  };
  wrapped.__pass9 = true;
  return wrapped;
}

export function setDriver(fn){ DRIVER = wrapVisualDriver(fn) || DEFAULT_DRIVER; }

// Pass 11: uniform parameters for the single shared renderYtLook (original 10c shading)
const YT_LOOK_PARAMS = {
  5: [[8, 5, 1, 1], [1, 4, 2, 0], [1, 0.05, 0.08, 0.76], [1, 0.05, 0.08, 0.145], [2, 0.12, 0.17, 0]],
  6: [[8, 6, 1, 1], [1, 1, 1, 0], [1, 0.1, 0.9, 0], [0, 0.84, 1, 0], [0, 0, 0, 0]],
  7: [[8, 7, 1, 1], [1, 1, 1, 1], [1, 0.74, 0.16, 0.38], [1, 0.46, 0.06, 0.56], [0.48, 0, 0, 0]],
  8: [[12, 5, 0, 0.62], [1.45, 6, 3, 0], [0.2, 0.68, 1.0, 0.7], [0.88, 0.94, 1.0, 0.2], [3, 0.175, 0.225, 0]],
  9: [[6, 5, 0, 2.25], [0.65, 2, 1, 2], [0.0, 0.9, 0.42, 0.64], [1.0, 0.72, 0.16, 0.1], [1, 0.075, 0.125, 0]],
  10: [[10, 5, 0, 1.0], [1.15, 8, 3, 1], [0.62, 0.2, 1.0, 0.82], [0.78, 0.82, 0.92, 0.18], [3, 0.155, 0.205, 0]],
  11: [[8, 5, 0, 1.65], [0.8, 3, 2, 3], [1.0, 0.58, 0.04, 0.58], [0.95, 0.04, 0.25, 0.12], [2, 0.095, 0.145, 0]],
  12: [[12, 5, 0, 1.25], [1.7, 4, 4, 4], [0.0, 0.92, 0.95, 0.6], [0.95, 0.08, 0.72, 0.24], [2, 0.215, 0.265, 0]],
  13: [[6, 6, 0, 1.12], [0.68, 1.4, 1.25, 0.5], [0.1, 0.38, 1.0, 0], [1.0, 0.72, 0.18, 0], [0, 0, 0, 0]],
  14: [[10, 6, 0, 0.72], [1.45, 1, 0.72, 0], [0.0, 0.88, 0.46, 0], [0.8, 0.86, 0.94, 0], [0, 0, 0, 0]],
  15: [[8, 6, 0, 0.9], [1.2, 2.1, 1.55, 1.0], [1.0, 0.5, 0.05, 0], [0.9, 0.08, 0.35, 0], [0, 0, 0, 0]],
  16: [[12, 6, 0, 0.62], [1.85, 1.0, 0.65, 1.5], [0.62, 0.22, 1.0, 0], [0.35, 0.9, 1.0, 0], [0, 0, 0, 0]],
  17: [[6, 6, 0, 0.8], [1.05, 2.7, 1.9, 0.75], [0.0, 0.85, 0.75, 0], [1.0, 0.32, 0.26, 0], [0, 0, 0, 0]],
  18: [[12, 7, 0, 0.48], [1.35, 0.65, 1.5, 1.5], [0.32, 0.76, 1.0, 0.3], [0.88, 0.93, 1.0, 0.48], [0.55, 0, 0, 0]],
  19: [[6, 7, 0, 1.35], [0.62, 1.3, 1.0, 2.0], [1.0, 0.46, 0.06, 0.52], [0.96, 0.1, 0.18, 0.4], [0.25, 0, 0, 0]],
  20: [[10, 7, 0, 1.8], [0.85, 1.15, 1.35, 0.5], [0.02, 0.88, 0.48, 0.58], [0.95, 0.78, 0.25, 0.66], [0.32, 0, 0, 0]],
  21: [[8, 7, 0, 1.0], [1.65, 0.9, 1.8, 1.25], [0.68, 0.18, 1.0, 0.22], [1.0, 0.3, 0.8, 0.36], [0.38, 0, 0, 0]],
  22: [[12, 7, 0, 0.65], [0.78, 1.45, 0.67, 0.75], [0.0, 0.9, 1.0, 0.46], [1.0, 0.76, 0.2, 0.5], [0.3, 0, 0, 0]],
};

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
  const BU={}; for(const k of ['uBsA','uBsB','uBsC','uBsD','uBsE','uBsF','uBsG','uBsH','uBsI','uBsJ','uBsK','uBsL','uBsIters','uBsKey','uBsP0','uBsP1','uBsP2','uBsP3','uBsM','uBsN','uBsOn','uLight13']) BU[k]=gl.getUniformLocation(pr,k);
  const YU = [0, 1].map(s => ['P0','P1','C0','C1','C2'].map(n => gl.getUniformLocation(pr, 'uYt' + s + n)));
  const YPalDefs = {"A":[[[0.045,0.012,0.016],0],[[1.0,0.05,0.08],0],[[1.0,0.62,0.7],0],[[0.3,0.02,0.05],0],[[0.95,0.62,0.68],0],[[1.0,0.55,0.58],0],[[1.0,0.98,0.99],0],[[1.0,0.22,0.3],0],[[1.0,0.94,0.96],0],[[1.0,0.78,0.76],1],[[1.0,0.75,0.72],1],[[0.42,0.015,0.025],1],[[1.0,0.1,0.1],1],[[1.0,0.62,0.58],1],[[1.0,0.3,0.3],1],[[1.0,0.86,0.84],1],[[0.55,0.3,0.32],1],[[1.0,0.93,0.95],0],[[1.0,0.14,0.18],0],[[1.0,0.45,0.5],0]],"B":[[[0.032,0.022,0.055],0],[[0.14,0.08,0.24],0],[[0.62,0.1,0.7],0],[[0.7,0.08,0.72],0],[[0.98,0.1,0.92],0],[[0.56,0.12,1.0],0],[[1.0,0.85,1.0],0],[[1.0,0.75,1.0],0],[[0.05,0.84,1.0],1],[[0.92,0.98,1.0],1],[[0.75,0.35,1.0],0],[[0.78,0.55,1.0],0]],"C":[[[0.032,0.022,0.008],0],[[1.0,0.74,0.16],0],[[1.0,0.46,0.06],0],[[1.0,0.94,0.76],0],[[1.0,0.86,0.48],0],[[1.0,0.74,0.16],1]]};
  const YPalLoc = [gl.getUniformLocation(pr, 'uYtPal0[0]'), gl.getUniformLocation(pr, 'uYtPal1[0]')];
  const YPalCache = {};
  function uploadYtPalette(slot, key, row) {
    if (!YPalCache[key]) {
      const fam = row[0][1] === 5 ? 'A' : row[0][1] === 6 ? 'B' : 'C';
      const data = new Float32Array(80);
      YPalDefs[fam].forEach(([c, which], i) => {
        let out = c;
        if (row[0][2] < 0.5 && !(fam === 'C' && i === 5 && row[0][2] > 0.5)) {
          const hi = Math.max(c[0], c[1], c[2]), lo = Math.min(c[0], c[1], c[2]);
          const white = Math.min(1, Math.max(0, lo / Math.max(hi, 1e-4)));
          const base = row[2 + which];
          out = [0,1,2].map(k => (base[k] + (1 - base[k]) * white) * hi);
        }
        data[i*4] = out[0]; data[i*4+1] = out[1]; data[i*4+2] = out[2];
      });
      const params = row.map(v => v.slice());
      if (fam === 'B') { params[4][3] = 1 / row[0][3]; params[2][3] = 1 / row[1][2]; }
      YPalCache[key] = { data, params };
    }
    gl.uniform4fv(YPalLoc[slot], YPalCache[key].data);
    return YPalCache[key].params;
  }
  function uploadYt(slot, v) {
    let row = YT_LOOK_PARAMS[Math.round(v)];
    if (!row) return;
    row = uploadYtPalette(slot, Math.round(v), row);
    const locs = YU[slot];
    for (let i = 0; i < locs.length; i++) gl.uniform4f(locs[i], row[i][0], row[i][1], row[i][2], row[i][3]);
  }
  function render(t){
    const fr=Math.round(t*FPS); const tq=fr/FPS;   // quantise to frames: fully deterministic
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.uniform2f(U.res,canvas.width,canvas.height); gl.uniform1f(U.t,tq); gl.uniform1f(U.fr,fr);
    const D=DRIVER(tq); for(const k of ST){ const v=D[k]||[0,0]; gl.uniform2f(SU[k],v[0],v[1]); } gl.uniform2f(U.beat,(D.beat||[0,0])[0],(D.beat||[0,0])[1]);
    const bs = D && D.bs;
    gl.uniform1f(BU.uBsOn, (bs || window.__bsMode) ? 1 : 0);
    {
      const bendAmt = bs ? Math.min(0.30, Math.hypot(bs.bendX||0, bs.bendY||0)) : 0;
      const iters = bendAmt < 0.06 ? 3 : bendAmt < 0.12 ? 4 : bendAmt < 0.18 ? 6 : 8;
      gl.uniform1i(BU.uBsIters, iters);
      const keyA = tq*0.35;
      const lx = Math.cos(keyA), ly = Math.sin(keyA), lz = 0.60;
      const ln = Math.hypot(lx, ly, lz);
      const hx = lx/ln, hy = ly/ln, hz = lz/ln + 1;
      const hn = Math.hypot(hx, hy, hz);
      gl.uniform4f(BU.uBsKey, hx/hn, hy/hn, hz/hn, 0);
    }
    if (bs){
      gl.uniform4f(BU.uBsA, bs.sub||0, bs.lowMid||0, bs.mid||0, bs.high||0);
      gl.uniform4f(BU.uBsB, bs.kick||0, bs.snare||0, bs.hat||0, bs.barPos||0);
      {
        const ld = window.__stage1 && window.__stage1.data;
        if (ld && ld.frames && ld.frames.kick && ld.kicks) {
          const le = lightEnvelopes(ld), li = Math.max(0, Math.min(le.N - 1, Math.round(tq * le.fps)));
          gl.uniform4f(BU.uLight13, le.kick[li], le.snare[li], le.hat[li], 1);
        } else gl.uniform4f(BU.uLight13, 0, 0, 0, 0);
      }
      gl.uniform4f(BU.uBsC, bs.barPhase||0, bs.sectionEnergy||0, bs.rot||0, bs.tension||0);
      gl.uniform4f(BU.uBsD, bs.wIntro||0, bs.wVerse||0, bs.wBuild||0, bs.wDrop||0);
      gl.uniform4f(BU.uBsE, bs.wBreak||0, bs.wOutro||0, bs.downbeat||0, bs.outroFade||0);
      gl.uniform4f(BU.uBsF, bs.inhale||0, bs.explode||0, bs.swap||0, bs.outroHold||0);
      gl.uniform1f(BU.uBsG, bs.travel||0);
      const pw = bs.palW || [1,0,0,0]; gl.uniform4f(BU.uBsH, pw[0], pw[1], pw[2], pw[3]);
      gl.uniform1f(BU.uBsI, bs.lotusRot||0);
      gl.uniform2f(BU.uBsJ, bs.bendX||0, bs.bendY||0);
      gl.uniform1f(BU.uBsK, bs.verseSpin||0);
      const ap = bs.portal;
      if (ap && ap.active) {
        gl.uniform4f(BU.uBsP0, ap.active, ap.rad, ap.dimIn, ap.nextTension||0);
        const rc = ap.rimCol || [1,1,1];
        const nw = ap.nextW || {};
        const nwIO = (nw.wIntro||0) + (nw.wOutro||0);
        gl.uniform4f(BU.uBsP1, rc[0], rc[1], rc[2], nwIO);
        gl.uniform4f(BU.uBsP2, nw.wVerse||0, nw.wBuild||0, nw.wDrop||0, nw.wBreak||0);
        const npw = ap.nextPalW || [1,0,0,0];
        gl.uniform4f(BU.uBsP3, npw[0], npw[1], npw[2], npw[3]);
        gl.uniform4f(BU.uBsM, bs.chrome||0, ap.nextChrome||0, ap.u||0, bs.chromeTravel||0);
        gl.uniform4f(BU.uBsN, bs.chromeVar||0, ap.nextChromeVar||0, bs.lookStyle||0, ap.nextStyle||0);
        uploadYt(0, bs.chromeVar||0);
        uploadYt(1, ap.nextChromeVar||0);
      } else {
        gl.uniform4f(BU.uBsP0, 0, 0, 1, 0);
        gl.uniform4f(BU.uBsM, bs.chrome||0, 0, 0, bs.chromeTravel||0);
        gl.uniform4f(BU.uBsN, bs.chromeVar||0, 0, bs.lookStyle||0, 0);
        uploadYt(0, bs.chromeVar||0);
      }
      { // stage 2d: eased camera roll from bend velocity
        const smp = (tt) => { const q = DRIVER(Math.max(0, tt)); const b = q && q.bs; return b ? [b.bendX||0, b.bendY||0] : [0,0]; };
        let acc = 0, wsum = 0;
        const dt = 1/30;
        let Bprev = smp(tq - 4*dt);
        for (let k = -4; k <= 4; k++) {
          const w = 1 - Math.abs(k)/5;
          const tB = tq + k*dt + dt;
          const A = Bprev, B = smp(tB);
          Bprev = B;
          const vx = (B[0]-A[0])/dt, vy = (B[1]-A[1])/dt;
          const cross = A[0]*vy - A[1]*vx;
          const signed = cross*2.2 + vx*1.3 + vy*1.1;
          acc += w*signed; wsum += w;
        }
        let roll = (acc/Math.max(wsum,1e-6)) * 1.2;
        const lim = 11*Math.PI/180;
        roll = Math.max(-lim, Math.min(lim, roll));
        gl.uniform1f(BU.uBsL, roll);
      }
    }
    window.__state=D;
    gl.drawArrays(gl.TRIANGLES,0,3); gl.finish();
    return fr;
  }
  // ---- render resolution and fps governor ----
  const baseW = canvas.width, baseH = canvas.height;
  let renderScale = 1, govLast = 0, govSlow = 0, govFast = 0, scaleLocked = false;
  function applyScale(scale){
    // The canvas is already a fixed-size buffer (540x960 by default), independent of devicePixelRatio.
    // If a display-sized buffer is used, cap its pixel ratio at 2.
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    renderScale = scale;
    const w = Math.max(2, Math.round(baseW*scale/2)*2);
    const h = Math.max(2, Math.round(baseH*scale/2)*2);
    canvas.dataset.dprCap = String(dpr);
    if (canvas.width !== w || canvas.height !== h){ canvas.width = w; canvas.height = h; }
  }
  window.__governor = (nowMs) => {
    if (scaleLocked || document.hidden){ govLast = nowMs; govSlow = 0; govFast = 0; return; }
    const dt = govLast ? nowMs - govLast : 0;
    govLast = nowMs;
    if (dt <= 0 || dt > 5000){ govSlow = 0; govFast = 0; return; }
    if (dt > 20){
      govSlow += dt; govFast = 0;
      if (govSlow >= 1000 && renderScale > 0.8){ applyScale(0.8); govSlow = 0; }
    } else {
      govSlow = 0;
      if (dt <= 18){
        govFast += dt;
        if (govFast >= 2000 && renderScale < 1){ applyScale(1); govFast = 0; }
      } else govFast = 0;
    }
  };
  window.__renderScale = {
    lock(on){ scaleLocked = !!on; govLast = 0; govSlow = 0; govFast = 0; },
    state(){ return { scale: renderScale, width: canvas.width, height: canvas.height, locked: scaleLocked, dprCap: Math.min(window.devicePixelRatio || 1, 2) }; }
  };
  applyScale(1);

  let manual=false, t0=null;
  window.__drive=(fn)=>setDriver(fn); window.__setDriver=window.__drive;
  window.__setTime=(t)=>{manual=true; return render(t);};
  window.__frame=(n)=>{manual=true; return render(n/FPS);};
  const now=()=> (window.__vt!=null&&window.__vt>0)?window.__vt:performance.now();
  (function loop(){ if(!manual){ window.__governor(performance.now()); if(t0==null)t0=now(); render((now()-t0)/1000); } requestAnimationFrame(loop); })();
  window.__ready=true;
  return {render};
}
