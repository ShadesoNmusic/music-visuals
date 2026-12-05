// visual.v2a.js — from-scratch radial rainbow visual (10101). No audio. Fixed 120 bpm timer.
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
vec3 mandala(vec2 uv, float tt, float k, float age, float zoomJ){
  float r = length(uv)+1e-5, a = atan(uv.y,uv.x);
  float N = (int(mod(k,2.))==0) ? 36. : 28.;
  float K = N/TAU;
  float L = log(r) - log(zoomJ) - tt*0.55;     // continuous inward zoom + beat scale jump
  float A = a + tt*0.35*(mod(k,2.)<1.?1.:-1.);   // rotation flips direction per beat
  float u = L*K + A*N/TAU, v = L*K - A*N/TAU;    // crossing log spirals -> conformal petals
  vec2 f = fract(vec2(u,v));
  float d = max(f.x,f.y);                        // nested chevrons -> overlapping petal arcs
  float ph = fract(tt*1.7);
  float band = d + .12*floor(fract(d*3.+ph)*3.)/3.; // smooth petal gradient with hard steps
  float id = mod(floor(u)+floor(v),2.);
  vec3 col = cyc(0.72 - clamp(band*2.-1.,0.,1.2)*0.6 + id*0.04 + boff(k) + ph*.04); // orange->white->cyan->blue across each petal
  col *= step(0.035, 1.-d) * step(0.02, min(f.x,f.y)+.02); // black hairline at petal edges
  // white-hot core
  col += vec3(1.)*exp(-r*45.)*1.6 + cyc(boff(k)+.45)*exp(-r*9.)*.8;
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
    float r = length(uv), D = .26 + .01*sin(tt*4.);
    if (r < D) col = mandala(uv*1.6, tt, 4., 99., 1.) * .95;
    col = mix(col, vec3(.35,.1,.6), smoothstep(.006,0.,abs(r-D)));
  } else {
    float bf = fr - 60.; float k = floor(bf/30.); float age = bf - k*30.;
    float zoomJ = 1. + 1.4*exp(-age/5.);         // scale jump on beat, decays
    bool flashBeat = mod(k,4.)==3.;
    if (flashBeat && age < 3.){ col = (age==1.) ? vec3(0.) : vec3(1.); o=vec4(col,1.); return; }
    // per-frame halo configs (+0..+3), matching refs punch3_431..434
    float Rs[4] = float[4](.085,.11,.16,.07);
    float sp[4] = float[4](1.15,.95,.80,1.30);
    float core = .035;
    if (age < 4.){
      int i = int(age);
      col = halo(uv, Rs[i], .0, sp[i], core, tt, k);
    } else {
      float R = .11*exp(-(age-4.)/6.);
      float c2 = core*exp(-(age-4.)/10.);
      vec3 h = halo(uv, R, .0, 1.0, c2, tt, k);
      float w = smoothstep(4.,10.,age);
      float r = length(uv);
      float inHalo = 1.-smoothstep(R*2.2, R*3.2, r);
      vec3 m = mandala(uv, tt, k, age, zoomJ);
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
