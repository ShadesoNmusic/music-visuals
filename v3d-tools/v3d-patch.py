# v3a..: feedback kaleidoscope build field. Reads committed visual.v2u.js (v2 frozen), writes visual.<VER>.js
import sys
A='/workspace/music-visuals/app/'; P={}
pf=sys.argv[1] if len(sys.argv)>1 else A+'v3d-tools/v3d-params.py'
exec(open(pf).read(),P); g=lambda k,d=None:P.get(k,d); VER=g('VER')
s=open(A+'visual.v2u.js').read()
def rep(a,b):
    global s
    assert a in s, a[:90]; s=s.replace(a,b,1)
rep("uniform int uPass;","uniform float uT2; uniform int uPass;")
# pass 1 = feedback step
i=s.index("  if (uPass == 1){"); j=s.index("  if (uPass == 2){")
s=s[:i]+'''  if (uPass == 1){   /* v3: one 30fps feedback step: zoom-in + rotate + kaleidoscope fold, colour ageing, seed injection */
    vec2 q = (gl_FragCoord.xy*%(FBS).1f - .5*res)/res.y; float rq = length(q) + 1e-6, aq = atan(q.y, q.x);
    const float W = TAU/%(KW).1f;
    float af = mod(aq - %(KROT).4f, W); af = abs(af - .5*W);            /* fold into one half-wedge (mirror) */
    vec2 ps = (rq/%(KZ).4f)*vec2(cos(1.5708 - .5*W + af), sin(1.5708 - .5*W + af));   /* canonical wedge on the long (vertical) axis */
    vec2 tc = (ps*res.y + .5*res)/res;
    vec3 c = texture(uTex, tc).rgb;
    c *= mix(vec3(%(AG)s), vec3(1.), %(HOT).2f*smoothstep(%(HT0).2f, %(HT1).2f, min(c.g, c.b))) * %(DEC).4f;   /* v3d: white-hot cores age slower */
    float aw = mod(aq, W); aw = abs(aw - .5*W)/(.5*W);                    /* 0..1 across the half-wedge */
    float ph = fract(uT2*%(PF).3f);
    float pl = smoothstep(0., .08, ph) * (1. - smoothstep(%(PD).3f - .08, %(PD).3f, ph));
    float pk = floor(uT2*%(PF).3f); float zz = mod(pk, 2.) < 1. ? min(aw, 1. - aw) : abs(aw - .5);   /* v3d: alternate pulses offset half a chevron -> staggered rows */                                          /* zigzag ring: V apex at every mirror line -> 26 chevrons */
    float bl = exp(-pow((rq - %(RS).4f*(1. + %(VS).3f*zz))/%(SR).4f, 2.)) * (%(SW0).3f + (1.-%(SW0).3f)*exp(-pow(zz/%(SA).3f, 2.)));
    c += vec3(1., .97, .90) * %(SI).3f * pl * bl;
    c += vec3(1., .98, .94) * %(WT).3f * pl * exp(-pow((rq - %(RS).4f)/(%(WR).3f*%(SR).4f), 2.)) * exp(-pow(zz/%(WA).3f, 2.));   /* v3d: white-hot tip at each V apex */
    c += vec3(.20, .80, 1.) * %(SC).3f * pl * exp(-pow((rq - %(RS).4f*(1. + %(VS).3f*zz) - 1.6*%(SR).4f)/(.6*%(SR).4f), 2.));
    o = vec4(c, 1.); return; }
'''%P+s[j:]
# composite: flame over royal blue, cyan streak on gap side
rep("""        vec2 tcf = gl_FragCoord.xy/res, dch = normalize(uv + 1e-6)*uChr/res;   /* v2u: blurred half-res field, red outward / blue inward */
        vec3 m = vec3(texture(uTex, tcf + dch).r, texture(uTex, tcf).g, texture(uTex, tcf - dch).b);""",
'''        vec2 tcf = gl_FragCoord.xy/res, dro = normalize(uv + 1e-6)*2.5/res;   /* v3: feedback flame over royal blue */
        vec3 F = 1. - exp(-texture(uTex, tcf).rgb*%(KG).3f);
        float al = smoothstep(%(AL0).3f, %(AL1).3f, max(F.r, max(F.g, F.b)));   /* v3d: alpha from peak channel so red outer flames stay solid */
        float alI = smoothstep(%(AL0).3f, %(AL1).3f, max(max(1. - exp(-texture(uTex, tcf - dro).r*%(KG).3f), 1. - exp(-texture(uTex, tcf - dro).g*%(KG).3f)), 1. - exp(-texture(uTex, tcf - dro).b*%(KG).3f)));
        vec3 bl0 = vec3(%(BLUE)s); vec2 nq = vec2(atan(uv.y,uv.x)*3.2, log(r+1e-4)*3.); vec2 ni = floor(nq), nf = fract(nq); nf = nf*nf*(3.-2.*nf);
        float vn = mix(mix(h21(ni), h21(ni+vec2(1,0)), nf.x), mix(h21(ni+vec2(0,1)), h21(ni+vec2(1,1)), nf.x), nf.y);
        float lF = dot(F, vec3(.3,.5,.2)); vec3 Fs = clamp(mix(vec3(lF), F, %(SATF).2f), 0., 1.);   /* v3d: flame saturation hold (white tips stay cream) */
        float alS = smoothstep(.5*%(AL0).3f, %(AL0).3f, lF);
        vec3 m = mix(bl0*(.80 + .40*vn)*gBK*(1. - %(HDK).2f*alS), Fs, al);   /* v3d: flame edges fall off through dark, gaps stay royal blue */
        m += vec3(.45, .90, 1.)*%(CE).3f*max(alI - al, 0.)*(1. - al);'''%P)
# thin f390 ring
rep("c = mix(c, vec3(1.,.55,.06), smoothstep(0.0022, 0.0050, d));","c = mix(c, vec3(1.,.55,.06), smoothstep(%(RO0).4f, %(RO1).4f, d));"%P)
rep("c = mix(c, vec3(.92,.10,.02), smoothstep(.0090, .0150, d));","c = mix(c, vec3(.92,.10,.02), smoothstep(%(RR0).4f, %(RR1).4f, d));"%P)
rep("float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(.016, .036, d));","float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(%(RR1).4f, %(RA1).4f, d));"%P)
# JS: feedback pre-roll
i=s.index("    if(isBuild){   // v2u"); j=s.index("    } else gl.uniform1i(UP.pass,0);")
s=s[:i]+'''    if(isBuild){   // v3: deterministic feedback pre-roll: NST steps at 30fps ending at tq, from a cleared buffer
      ensureFB(); gl.viewport(0,0,FW,FH);
      gl.bindTexture(gl.TEXTURE_2D,null); gl.bindFramebuffer(gl.FRAMEBUFFER,FB[0].f); gl.clearColor(0,0,0,1); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform1i(UP.pass,1); let src=0;
      for(let k=NST-1;k>=0;k--){ const dst=1-src; gl.bindTexture(gl.TEXTURE_2D,null); gl.bindFramebuffer(gl.FRAMEBUFFER,FB[dst].f); gl.bindTexture(gl.TEXTURE_2D,FB[src].tx); gl.uniform1f(UP.t2,tq-k/30); gl.drawArrays(gl.TRIANGLES,0,3); src=dst; }
      gl.bindFramebuffer(gl.FRAMEBUFFER,null); gl.viewport(0,0,canvas.width,canvas.height); gl.bindTexture(gl.TEXTURE_2D,FB[src].tx);
      gl.uniform1i(UP.pass,3);
'''+s[j:]
rep("chr:gl.getUniformLocation(pr,'uChr')};","chr:gl.getUniformLocation(pr,'uChr'),t2:gl.getUniformLocation(pr,'uT2')};\n  const NST=%d; const FLT=!!gl.getExtension('EXT_color_buffer_float');"%g('NST'))
rep("function ensureFB(){ const w=Math.max(1,canvas.width>>1), h=Math.max(1,canvas.height>>1);","function ensureFB(){ const w=Math.max(1,Math.round(canvas.width/%(FBS).1f)), h=Math.max(1,Math.round(canvas.height/%(FBS).1f));"%P)
rep("gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);","if(FLT) gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,w,h,0,gl.RGBA,gl.HALF_FLOAT,null); else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);")
rep("+ 0.450*exp(-pow((sSweep.y - 1.820)/0.100, 2.))","+ %.3f*exp(-pow((sSweep.y - %.3f)/%.3f, 2.))"%(g('LFA',.45),g('LFC',1.82),g('LFW',.10)))
s=s.replace("v2u",VER)
open(A+'visual.%s.js'%VER,'w').write(s); print('ok',VER)
