p='app/visual.v2i.js'; s=open(p).read()
# 1) new build-only petal function (v2h petals() stays for mid/idle/dark/restart discs)
i1=s.index('float hoff(float k)')
NEW=r'''/* v2i build petals: half-size flames, ~36/ring, tighter log-polar rings (denser near the centre), navy near the core,
   white/pale-cyan hot point -> yellow, heavier blur + glow, cyan chromatic fringe on one side of each petal edge. */
vec3 petalsI(vec2 uv, float zoom, float rot, float NP){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float u = log(r)*3.0 - zoom;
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
      float dp = length(vec2(x*2.6, (y-.08)*1.3));
      glow += exp(-dp*dp*7.);
      if (y>0. && y<1.) fr += step(0., x) * exp(-(sd+.01)*(sd+.01)/(fwp*fwp*1.2));   /* fringe only on the +x side */
    }
  }
  vec3 B[5] = vec3[5](vec3(.94,1.,1.), vec3(1.,.93,.2), vec3(1.,.52,.02), vec3(.92,.08,.02), vec3(.38,0.,.02));
  float E[5] = float[5](0., .26, .40, .57, .80);
  vec3 pc = B[0];
  for (int i=1;i<5;i++) pc = mix(pc, B[i], smoothstep(E[i]-.08, E[i]+.08, q));
  vec3 blue = mix(vec3(.02,.03,.30), vec3(.05,.16,.95), smoothstep(.05, .26, r));   /* darker navy near the core */
  vec3 col = mix(blue, pc, clamp(cov,0.,1.));
  col += vec3(.80,.95,1.) * .50*min(glow,1.5) * (.30 + .70*cov);   /* white/pale-cyan bloom on the hot points */
  col += vec3(.25,.75,1.) * .55*min(fr,1.);                         /* chromatic fringe */
  return col;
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
vec4 buildRing(float r){
  float d = r - .033;
  vec3 c = d < .004 ? mix(vec3(.1,.85,1.), vec3(.8,1.,1.), d/.004)
         : d < .012 ? vec3(1.)
         : d < .018 ? mix(vec3(1.,.95,.5), vec3(1.,.5,.02), (d-.012)/.006)
         : mix(vec3(1.,.5,.02), vec3(.8,.05,.02), clamp((d-.018)/.008,0.,1.));
  float a = smoothstep(.000, .002, d+.002) * (1. - smoothstep(.022, .032, d));
  c = mix(c, vec3(1.), .0); return vec4(c, a);
}
'''
s=s[:i1]+NEW+s[i1:]
old=s[s.index("      col = halo(uv, R, -ph, 1.0, core, tt, 0.) * gain;\n      if (sSweep.x > 0. && sStrobe.x <= 0. && sRestart.x <= 0.){"):]
old=old[:old.index("          col = mix(col, m, wgt); }\n      }\n")+len("          col = mix(col, m, wgt); }\n      }\n")]
NB=r'''      bool isBuild = sSweep.x > 0. && sStrobe.x <= 0. && sRestart.x <= 0.;
      if (!isBuild) col = halo(uv, R, -ph, 1.0, core, tt, 0.) * gain;   /* strobe/other: unchanged v2h path */
      else {                                                         /* v2i build path only */
        float cB = .0175;                                            /* halved core -> halo field starts at .033 */
        float tw = smoothstep(1.80, 1.95, sSweep.y);                 /* ~f414-f418: halo takes over as before */
        vec3 hl = halo(uv, R, -ph, 1.0, cB, tt, 0.) * gain;
        float fade = 1. - smoothstep(1.55, 2.05, sSweep.y);
        float wLate = fade*smoothstep(max(R*2.0, .036), max(R*3.2, .044) + .001, r);
        float wEarly = smoothstep(.052, .064, r);
        float wgt = mix(wEarly, wLate, tw);
        vec3 m = petalsI(uv, 1.05*sSweep.y + .4, .40*sSweep.y, 36.); m *= .66;
        float L = dot(m, vec3(.3,.5,.2)) / .74;
        vec3 red = vec3(min(1., L*1.7), L*L*.45, L*L*L*.2);
        float rc = mix(1.2, -.1, smoothstep(.4, 1.9, sSweep.y));
        m = mix(m, red, smoothstep(rc-.12, rc+.12, r));
        vec4 rg = buildRing(r);
        vec3 early = mix(m, rg.rgb, rg.a * (1.-wEarly*.0));
        early = mix(early, m, wEarly);
        early = mix(early, rg.rgb, rg.a*(1.-wEarly));
        vec3 late = mix(hl, m, wLate);
        col = mix(early, late, tw);
        vec4 bc = buildCore(r);
        col = mix(col, bc.rgb, bc.a);
      }
'''
s=s.replace(old,NB)
open(p,'w').write(s); print('ok')
