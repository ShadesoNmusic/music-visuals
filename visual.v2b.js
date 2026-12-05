// visual.v2b.js — v2a + curved overlapping-circle mandala, dark core, hard-stepped wider halo (10101). No audio. Fixed 120 bpm timer.
// Deterministic from time: window.__setTime(t) renders exactly at t seconds (frame = round(t*60)).
// Also honours window.__vt (ms) as a performance.now override when free-running.
// Timeline: t<1.0 idle (mandala disc on starfield). Beat k at t = 1.0 + k*0.5 (30 frames @60fps).
// Each beat: +0..+3 full-frame halo frames (hard background flips), then halo shrinks & mandala returns.
// Flash: every beat with k%4==3 -> +0 white, +1 black, +2 white, then halo continues from +3.
export const BPM = 120, FPS = 60, T0 = 1.0;
const VS = `#version 300 es
in vec2 p; void main(){ gl_Position = vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float;
uniform vec2 res; uniform float t; uniform float fr; out vec4 o;
#define TAU 6.2831853
// cyclic fire/ice palette (period 1): black blue cyan white yellow orange red darkred black
vec3 cyc(float x){
  x = fract(x);
  vec3 c[9] = vec3[9](vec3(0.),vec3(0.,.1,1.),vec3(0.,.9,1.),vec3(1.),vec3(1.,.95,0.),vec3(1.,.5,0.),vec3(1.,0.,0.),vec3(.45,0.,0.),vec3(0.));
  float s[9] = float[9](0.,.14,.28,.40,.52,.64,.76,.90,1.);
  for(int i=0;i<8;i++){ if(x<=s[i+1]){ return mix(c[i],c[i+1],(x-s[i])/(s[i+1]-s[i])); } }
  return vec3(0.);
}
float h21(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
// beat-dependent palette offset & petal count (palette swap per beat)
float boff(float k){ int i=int(mod(k,4.)); return i==0?0.:i==1?.43:i==2?.66:.21; }
vec3 mandala(vec2 uv, float tt, float k, float age, float zoomJ, float idle){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float N = (int(mod(k,2.))==0) ? 20. : 16.;
  float K = N/TAU;
  float L = log(r) - log(zoomJ) - tt*0.55;     // continuous inward zoom + beat scale jump
  float A = a + tt*0.35*(mod(k,2.)<1.?1.:-1.);   // rotation flips direction per beat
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
  if (idle>.5){ rc = vec3(.5,.02,.08); yc = vec3(.85,.55,.1); bc = vec3(.12,.06,.55); }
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
    col = mix(col, yc, step(best, w));
    col = mix(col, rc*.9, step(best, w*.45));
  }
  // dark core: lattice fades into a dark grey-purple disc with a black outline
  float cr = .022*zoomJ;
  if (r < cr*1.25) col = vec3(0.);
  if (r < cr) col = mix(vec3(.30,.25,.33), vec3(.18,.14,.2), step(.5, fract(r/cr*4.+tt*2.)));
  return col;
}
vec3 halo(vec2 uv, float R, float x0, float span, float core, float tt, float k){
  float r = length(uv);
  if (r < core){ // grey/purple core disc with thin rings
    float rr = r/core;
    vec3 g = mix(vec3(.55,.5,.6), vec3(.25,.2,.32), step(.5,fract(rr*9.+tt*3.)));
    return mix(g, cyc(boff(k)+.1), step(.88,rr));
  }
  float dd = r-core;
  float x = x0 + 1.0*(1.-exp(-dd/(.22*R))) + span*(1.-exp(-dd/R)); // extra compressed cycle hugging the core
  float xq = floor(x*24.+.5)/24.;                     // hard posterised steps between bands near the core
  x = mix(xq, x, smoothstep(1.6*R, 3.2*R, dd));      // outer field stays a smooth gradient like the refs
  return cyc(x + boff(k)) * 1.0 + vec3(1.)*smoothstep(.36,.40,fract(x+boff(k)))*(1.-smoothstep(.44,.48,fract(x+boff(k))))*.4;
}
void main(){
  vec2 uv = (gl_FragCoord.xy - .5*res)/res.y;   // height units; frame is 9:16
  float tt = t;
  vec3 col;
  if (fr < 60.){ // IDLE: mandala disc on starfield
    vec2 g = floor(gl_FragCoord.xy/2.);
    float st = step(.985, h21(g)) * (.5+.5*sin(tt*6.+h21(g+3.)*40.));
    col = vec3(st);
    float r = length(uv), D = .195 + .008*sin(tt*4.);
    if (r < D) col = mandala(uv*2.1, tt, 4., 99., 1., 1.);
    col = mix(col, vec3(.35,.1,.6), smoothstep(.006,0.,abs(r-D)));
  } else {
    float bf = fr - 60.; float k = floor(bf/30.); float age = bf - k*30.;
    float zoomJ = 1. + 1.4*exp(-age/5.);         // scale jump on beat, decays
    bool flashBeat = mod(k,4.)==3.;
    if (flashBeat && age < 3.){ col = (age==1.) ? vec3(0.) : vec3(.886,.941,.976); /* pale blue-white like beatflash_434 */ o=vec4(col,1.); return; }
    // per-frame halo configs (+0..+3), matching refs punch3_431..434
    float Rs[4] = float[4](.11,.145,.21,.09);   // ~1.3x v2a
    float sp[4] = float[4](1.15,.95,.80,1.30);
    float core = .035;
    if (age < 4.){
      int i = int(age);
      col = halo(uv, Rs[i], .0, sp[i], core, tt, k);
      float ed = i==1 ? .85 : i==2 ? .45 : 0.;          // top/bottom darkening like punch3_432/433
      col *= 1. - ed*smoothstep(.22,.5,abs(uv.y));
    } else {
      float R = .145*exp(-(age-4.)/6.);
      float c2 = core*exp(-(age-4.)/10.);
      vec3 h = halo(uv, R, .0, 1.0, c2, tt, k);
      float w = smoothstep(4.,10.,age);
      float r = length(uv);
      float inHalo = (1.-smoothstep(R*2.2, R*3.2, r)) * (1.-smoothstep(12.,17.,age)); // halo gone by ~+17 -> dark mandala core
      vec3 m = mandala(uv, tt, k, age, zoomJ, 0.);
      col = mix(m*w, h, inHalo*(1.-.6*w)) ;
      col = max(col, h*inHalo);
    }
  }
  o = vec4(clamp(col,0.,1.),1.);
}`;
export function start(canvas){
  const gl = canvas.getContext('webgl2',{preserveDrawingBuffer:true, antialias:false});
  const sh=(ty,src)=>{const s=gl.createShader(ty);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;};
  const pr=gl.createProgram(); gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS)); gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS)); gl.linkProgram(pr);
  if(!gl.getProgramParameter(pr,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr));
  gl.useProgram(pr);
  const b=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,b); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const loc=gl.getAttribLocation(pr,'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
  const U={res:gl.getUniformLocation(pr,'res'),t:gl.getUniformLocation(pr,'t'),fr:gl.getUniformLocation(pr,'fr')};
  function render(t){
    const fr=Math.round(t*FPS); const tq=fr/FPS;   // quantise to frames: fully deterministic
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.uniform2f(U.res,canvas.width,canvas.height); gl.uniform1f(U.t,tq); gl.uniform1f(U.fr,fr);
    gl.drawArrays(gl.TRIANGLES,0,3); gl.finish();
    return fr;
  }
  let manual=false, t0=null;
  window.__setTime=(t)=>{manual=true; return render(t);};
  window.__frame=(n)=>{manual=true; return render(n/FPS);};
  const now=()=> (window.__vt!=null&&window.__vt>0)?window.__vt:performance.now();
  (function loop(){ if(!manual){ if(t0==null)t0=now(); render((now()-t0)/1000); } requestAnimationFrame(loop); })();
  window.__ready=true;
  return {render};
}
