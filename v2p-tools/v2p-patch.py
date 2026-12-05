p='/workspace/music-visuals/app/visual.v2p.js'; s=open('/workspace/music-visuals/app/visual.v2o.js').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)>=1, a[:70]; s=s.replace(a,b,cnt)
rep("float wgt = mix(wEarly, wLate, tw);","float wgt = 0.;")
# --- petals: 26/ring, ~70% of v2o size (KS 1.70/.70), blur ~2x, softer outlines
rep("#define KSO 1.70\n#define NPO 18.","#define KSO 2.40\n#define NPO 26.")
rep("#define KWN .78","#define KWN .66")
rep("float c = smoothstep(-fwp*4.2, fwp*4.8, sd);           /* edges ~1.5x softer */","float c = smoothstep(-fwp*6.0, fwp*12.0, sd);           /* v2p: blur ~2x v2o */")
rep("float sep = exp(-pow((sdB - sdS)/(fwp*1.4), 2.)) * smoothstep(-fwp*2., fwp, sdS);","float sep = exp(-pow((sdB - sdS)/(fwp*3.2), 2.)) * smoothstep(-fwp*4., fwp, sdS);")
rep("col = mix(col, vec3(.02,.03,.16), .70*sep);","col = mix(col, vec3(.03,.05,.22), .22*sep);   /* v2p: no hard outline strokes */")
rep("col += vec3(1.,.97,.85) * .30*min(glow,1.2)*(.3+.7*cov) * mix(1., .25 + .75*smoothstep(.10, .34, r), gIK);","col += vec3(1.,.98,.90) * 1.0*min(glow,1.3)*(.10+.90*cov) * mix(1., .25 + .75*smoothstep(.10, .34, r), gIK);   /* v2p: bigger white hot tips */")
rep("glow += exp(-dp*dp*7.) * (.6 + .5*h3v);","glow += exp(-dp*dp*16.) * (.6 + .5*h3v);")
rep("blue *= 1. - .45*dk;","blue *= 1. - .12*dk;")
rep("(fwp*fwp*.35)); frR += step(x, 0.) * exp(-(sd+.004)*(sd+.004)/(fwp*fwp*.35));","(fwp*fwp*1.6)); frR += step(x, 0.) * exp(-(sd+.004)*(sd+.004)/(fwp*fwp*1.6));")
rep("vec3(.10,.80,1.) * .55*min(fr,1.)*(1.-.7*cov) + vec3(1.,.08,.02)*.40*min(frR,1.)*(1.-.7*cov);","vec3(.10,.80,1.) * .30*min(fr,1.)*(1.-.8*cov) + vec3(1.,.08,.02)*.22*min(frR,1.)*(1.-.8*cov);")
# --- bigger white/yellow hot tips
rep("float E[6] = float[6](0., .22, .32, .40, .63, .86);","float E[6] = float[6](0., .38, .50, .58, .74, .92);")
# --- whole-field palette cycle (blue,purple,red,orange,yellow,white,cyan) 1.3 cycles/s
rep("vec3 petalsN(vec2 uv, float zoom, float rot, float NP, float mode){","""float gCY = 0., gPH = 0.;
vec3 cycT(float ph){
  vec3 P[8] = vec3[8](vec3(.02,.12,1.), vec3(.55,.08,.95), vec3(.95,.03,.05), vec3(1.,.50,0.), vec3(1.,.92,.05), vec3(1.,1.,1.), vec3(0.,.90,1.), vec3(.02,.12,1.));
  float f = fract(ph)*7.; int i = int(floor(f)); float k = smoothstep(0.,1.,fract(f));
  return mix(P[i], P[i+1], k);
}
vec3 petalsN(vec2 uv, float zoom, float rot, float NP, float mode){""")
# --- build path: sweep amplitude/phase, squarer irregular dark zone, bluer navy, trim f413-416
rep("        float zr = mix(r, max(abs(uv.x), abs(uv.y))*1.08, .65*ringA);   /* roughly square dark zone */\n        float wEarly = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr);",
"""        gCY = .95*smoothstep(.10, .34, sSweep.y); gPH = sSweep.y*1.3 - .08;   /* v2p: ~1.3 cycles/s from ~f372 */
        float zr = mix(r, pow(pow(abs(uv.x),4.) + pow(abs(uv.y),4.), .25)*1.02, .92*ringA);   /* v2p: squarer (L4) dark zone */
        float wEarly0 = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr);""")
rep("        vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, NPO);\n","""        vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, NPO);
        float wEarly = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr + .05*ringA*(dot(m, vec3(.3,.5,.2)) - .30));   /* v2p: petal silhouettes poke into the dark zone -> irregular */
        wgt = mix(wEarly, wLate, tw);
""")
rep("vec3 early = mix((vec3(.03,.06,.34) + .22*m)*mix(1., .30, ringA), m, wEarly);","vec3 early = mix((vec3(.03,.09,.44) + .22*m)*mix(1., .44, ringA), m, wEarly);   /* v2p: bluer navy, not black */")
rep("+ .22*exp(-pow((sSweep.y - 1.48)/.15, 2.));","+ .22*exp(-pow((sSweep.y - 1.48)/.15, 2.)) - .03*exp(-pow((sSweep.y - 1.83)/.07, 2.));   /* v2p: trim f413-416 */")
rep("        vec4 rg = buildRing(r);","""        { vec3 T = cycT(gPH); const vec3 W7 = vec3(.2126,.7152,.0722);      /* v2p: whole-field palette sweep, Rec.709 luma kept (grey fill on dark hues), white tips protected */
          float lm = dot(m, W7); float lT = max(dot(T, W7), .05);
          vec3 rs = T*min(lm/lT, 1./max(T.r, max(T.g, T.b)));
          rs += (lm - dot(rs, W7))*.62;
          float keep = smoothstep(.70, .92, min(m.r, min(m.g, m.b)));
          m = mix(m, clamp(rs, 0., 1.), gCY*(.04 + .96*smoothstep(.40, .54, r))*(1.-keep)); }
        vec4 rg = buildRing(r);""")
rep("gBK = 1. - .20*dkr; gIK = .20*dkr;","gBK = 1. + .16*(1. - smoothstep(.25,.55,sSweep.y)) - .03*smoothstep(.45,.7,sSweep.y) - .15*dkr; gIK = .20*dkr;   /* v2p: navy floor darkens earlier -> blue ~25/17/9 */")
rep("        col *= 1. + DIPB*exp(","""        { float yy = sSweep.y;        /* v2p: luma shaping through the sweep (f370 .33 .. f416 1.87) */
          float lg = yy < .67 ? mix(-.07, -.02, smoothstep(.33,.67,yy)) : yy < 1.0 ? mix(-.02, .13, smoothstep(.67,1.,yy)) : yy < 1.33 ? mix(.13, .06, smoothstep(1.,1.33,yy)) : yy < 1.53 ? mix(.06, .03, smoothstep(1.33,1.53,yy)) : yy < 1.8 ? mix(.03, -.07, smoothstep(1.53,1.8,yy)) : -.07*(1. - smoothstep(1.83,1.97,yy));
          col *= 1. + lg*(1.-tw); }
        col *= 1. + DIPB*exp(""")
open(p,'w').write(s); print('ok')
