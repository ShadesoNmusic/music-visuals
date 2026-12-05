# v2u: multi-pass. Reads committed visual.v2t.js, writes visual.v2u.js
A='/workspace/music-visuals/app/'
s=open(A+'visual.v2t.js').read(); P={}
exec(open(A+'v2u-tools/v2u-params.py').read(),P); g=lambda k,d:P.get(k,d)
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1, a[:80]; s=s.replace(a,b,n)
rep("uniform vec2 res; uniform float t; uniform float fr; out vec4 o;",
    "uniform vec2 res; uniform float t; uniform float fr; out vec4 o;\nuniform int uPass; uniform sampler2D uTex; uniform vec2 uDir; uniform float uSig, uChr;   /* v2u: 1 field(half-res) 2 blur 3 composite 0 single-pass */")
rep("float c = smoothstep(-fwp*6.00, fwp*6.00, sd);","float c = smoothstep(-fwp*%.2f, fwp*%.2f, sd);"%(g('C0',6.),g('C1',6.)))
rep("float E[6] = float[6](0., .08, .25, .40, .62, .89);","float E[6] = float[6](%s);"%g('E','0., .08, .25, .40, .62, .89'))
rep("pc = clamp(mix(vec3(dot(pc,vec3(.299,.587,.114))), pc, 1.50), 0., 1.);","pc = clamp(mix(vec3(dot(pc,vec3(.299,.587,.114))), pc, %.2f), 0., 1.);"%g('SATB',1.5))
rep("blue *= (.64 + .74*vn) * gBK;","blue *= (.64 + .74*vn) * gBK; blue = min(blue*mix(vec3(1.), vec3(1.,%.2f,%.2f), 1. - smoothstep(.70, 1.0, sSweep.y)), vec3(1.));   /* v2u: royal-blue lift (early build only) */"%(1.+.6*(g('BLU',1.)-1.),g('BLU',1.)))
rep("vec3(.10,.80,1.) * 0.12","vec3(.10,.80,1.) * %.2f"%g('FRC',.12))
rep("0.60*smoothstep(0., .45, cov)","%.2f*smoothstep(0., %.2f, cov)"%(g('HD',.6),g('HDW',.45)))
rep("0.95*(1. - smoothstep(0., 0.35, e))","%.2f*(1. - smoothstep(0., %.2f, e))"%(g('QR',.95),g('QW',.35)))
# field function: everything the build path did to m
main_i=s.index("void main(){\n  vec2 uv")
fld='''vec3 buildField(vec2 uv){      /* v2u: petal field + red mix + palette sweep (pass 1, half res) */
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
'''
s=s[:main_i]+fld+s[main_i:]
rep("""void main(){
  vec2 uv = (gl_FragCoord.xy - .5*res)/res.y;   // height units; frame is 9:16""","""void main(){
  if (uPass == 1){ vec2 uvh = (gl_FragCoord.xy*2. - .5*res)/res.y; o = vec4(clamp(buildField(uvh),0.,1.),1.); return; }
  if (uPass == 2){ vec2 px = 1./vec2(textureSize(uTex,0)); vec3 acc = vec3(0.); float ws = 0.;   /* v2u: separable gaussian */
    for (int i=-8;i<=8;i++){ float w = exp(-.5*float(i*i)/(uSig*uSig)); acc += w*texture(uTex, (gl_FragCoord.xy + uDir*float(i))*px).rgb; ws += w; }
    o = vec4(acc/ws,1.); return; }
  vec2 uv = (gl_FragCoord.xy - .5*res)/res.y;   // height units; frame is 9:16""")
a=s.index("        vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, NPO);")
b=s.index("        vec4 rg = buildRing(r);")
s=s[:a]+'''        vec2 tcf = gl_FragCoord.xy/res, dch = normalize(uv + 1e-6)*uChr/res;   /* v2u: blurred half-res field, red outward / blue inward */
        vec3 m = vec3(texture(uTex, tcf + dch).r, texture(uTex, tcf).g, texture(uTex, tcf - dch).b);
        float wEarly = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr + .05*ringA*(dot(m, vec3(.3,.5,.2)) - .30));
        wgt = mix(wEarly, wLate, tw);
'''+s[b:]
rep("+ 0.160*exp(-pow((sSweep.y - 2.0)/.035, 2.));","+ 0.160*exp(-pow((sSweep.y - 2.0)/.035, 2.)) + %.3f*exp(-pow((sSweep.y - %.3f)/%.3f, 2.));   /* v2u: f411-417 lift */"%(g('LFA',0.),g('LFC',1.85),g('LFW',.1)))
# JS
rep("""  const SU={}; for(const k of ST) SU[k]=gl.getUniformLocation(pr,'s'+k[0].toUpperCase()+k.slice(1));""","""  const SU={}; for(const k of ST) SU[k]=gl.getUniformLocation(pr,'s'+k[0].toUpperCase()+k.slice(1));
  const UP={pass:gl.getUniformLocation(pr,'uPass'),tex:gl.getUniformLocation(pr,'uTex'),dir:gl.getUniformLocation(pr,'uDir'),sig:gl.getUniformLocation(pr,'uSig'),chr:gl.getUniformLocation(pr,'uChr')};
  const SIG=%.3f, CHR=%.3f;   // px at 1080-wide output scale
  let FB=null, FW=0, FH=0;
  function mkFB(w,h){ const tx=gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D,tx); gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    const f=gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER,f); gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tx,0); return {tx,f}; }
  function ensureFB(){ const w=Math.max(1,canvas.width>>1), h=Math.max(1,canvas.height>>1); if(FB&&FW===w&&FH===h) return; FW=w; FH=h; FB=[mkFB(w,h),mkFB(w,h)]; gl.bindFramebuffer(gl.FRAMEBUFFER,null); }
  gl.uniform1i(UP.tex,0); gl.activeTexture(gl.TEXTURE0);"""%(g('SIG',5.),g('CHR',1.5)))
rep("""    window.__state=D;
    gl.drawArrays(gl.TRIANGLES,0,3); gl.finish();""","""    window.__state=D;
    const on=k=>(D[k]||[0,0])[0]>0;
    const isBuild=!on('flash')&&!on('idle')&&!on('mid')&&!on('dark')&&!on('restart')&&on('sweep')&&!on('strobe');
    if(isBuild){   // v2u: field (half res) -> blur H -> blur V -> composite
      ensureFB(); const k=canvas.width/1080, sg=Math.max(.3,SIG*k*.5);   // half-res texels
      gl.viewport(0,0,FW,FH);
      gl.bindTexture(gl.TEXTURE_2D,null); gl.bindFramebuffer(gl.FRAMEBUFFER,FB[0].f); gl.uniform1i(UP.pass,1); gl.drawArrays(gl.TRIANGLES,0,3);
      gl.bindFramebuffer(gl.FRAMEBUFFER,FB[1].f); gl.bindTexture(gl.TEXTURE_2D,FB[0].tx); gl.uniform1i(UP.pass,2); gl.uniform2f(UP.dir,1,0); gl.uniform1f(UP.sig,sg); gl.drawArrays(gl.TRIANGLES,0,3);
      gl.bindTexture(gl.TEXTURE_2D,null); gl.bindFramebuffer(gl.FRAMEBUFFER,FB[0].f); gl.bindTexture(gl.TEXTURE_2D,FB[1].tx); gl.uniform2f(UP.dir,0,1); gl.drawArrays(gl.TRIANGLES,0,3);
      gl.bindFramebuffer(gl.FRAMEBUFFER,null); gl.viewport(0,0,canvas.width,canvas.height); gl.bindTexture(gl.TEXTURE_2D,FB[0].tx);
      gl.uniform1i(UP.pass,3); gl.uniform1f(UP.chr,CHR*k);
    } else gl.uniform1i(UP.pass,0);
    gl.drawArrays(gl.TRIANGLES,0,3); gl.finish();""")
s=s.replace("v2t","v2u")
open(A+'visual.v2u.js','w').write(s); print('ok')
