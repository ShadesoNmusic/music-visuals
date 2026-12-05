p='/workspace/music-visuals/app/visual.v2t.js'; s=open('/workspace/music-visuals/app/visual.v2p.js').read()
P={}
exec(open('/workspace/music-visuals/app/v2t-tools/v2t-params.py').read(), P)
g=lambda k,d: P.get(k,d)
def rep(a,b,scope=None):
    global s
    if scope:
        i=s.index(scope[0]); j=s.index(scope[1],i)
        blk=s[i:j]; assert a in blk, a[:70]; s=s[:i]+blk.replace(a,b,1)+s[j:]
    else:
        assert a in s, a[:70]; s=s.replace(a,b,1)
PN=("vec3 petalsN(","vec3 petalsSN(")
# --- fat petals: wider, shorter (length:width ~1.4), v2o-like crisp-ish edge + small round blur taps
rep("#define KWN .66","#define KWN %.3f"%g('KWN',.82))
rep("float y = (u - ii - .03 - (h21(id+63.1)-.5)*.08)/1.10;","float y = (u - ii - .03 - (h21(id+63.1)-.5)*.08)/%.3f;   /* v2r: shorter petals -> fat blobs */"%g('YS',.80),PN)
rep("float c = smoothstep(-fwp*6.0, fwp*12.0, sd);           /* v2p: blur ~2x v2o */","float c = smoothstep(-fwp*%.2f, fwp*%.2f, sd);   /* v2r: v2o-like edge, blur comes from round taps */"%(g('C0',4.2),g('C1',4.8)),PN)
rep("#define NDN .38","#define NDN %.3f"%g('NDN',.38))
# --- v2o unswept colour ramp + v2o glow
rep("float E[6] = float[6](0., .38, .50, .58, .74, .92);","float E[6] = float[6](%s);   /* v2r: v2o ramp */"%g('E',"0., .22, .32, .40, .63, .86"),PN)
rep("col += vec3(1.,.98,.90) * 1.0*min(glow,1.3)*(.10+.90*cov)","col += vec3(1.,.97,.85) * %.2f*min(glow,1.2)*(.3+.7*cov)"%g('GL',.30),PN)
rep("col += vec3(.10,.80,1.) * .30*min(fr,1.)*(1.-.8*cov) + vec3(1.,.08,.02)*.22*min(frR,1.)*(1.-.8*cov);","col += vec3(%s) * %.2f*min(fr,1.)*(1.-.8*cov) + vec3(1.,.08,.02)*%.2f*min(frR,1.)*(1.-.8*cov);"%(g('FCC','.10,.80,1.'),g('FRC',.30),g('FRR',.22)),PN)
# --- hairlines: fewer
rep("step(.35, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31)))","step(.70, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31)))",PN)
# --- coverage for field-only sweep
rep("float gCY = 0., gPH = 0.;","float gCY = 0., gPH = 0., gCVa = 0.;")
rep("  return col;\n}\nvec3 petalsSN(","  gCVa += clamp(cov,0.,1.);\n  return col;\n}\nvec3 petalsSN(")
a=s.index("vec3 petalsSN("); b=s.index("vec3 petalsSM(")
SMP=g('SMEARP',0)
if SMP:
  s=s[:a]+'''vec3 petalsSN(vec2 uv, float zoom, float rot, float NP){      /* v2t: v2p smear/softness kept exactly */
  gCVa = 0.;
  vec3 c0 = petalsN(uv, zoom, rot, NP, 0.);
  float cv0 = gCVa; gCVa = 0.;
  vec3 c1 = petalsN(uv, zoom - .06, rot - .02, NP, 0.);
  vec3 c2 = petalsN(uv*.985, zoom, rot, NP, 0.);
  gCVa = cv0*.5 + gCVa*.25;
  return vec3(.72*c0.r + .28*c1.r, .76*c0.g + .14*c1.g + .10*c2.g, .72*c0.b + .28*c2.b);
}
'''+s[b:]
else:
  s=s[:a]+'''vec3 petalsSN(vec2 uv, float zoom, float rot, float NP){      /* v2r: small round (isotropic) blur */
  const float RB = %.4f;
  gCVa = 0.;
  vec3 c0 = petalsN(uv + RB*vec2(1.,0.), zoom, rot, NP, 0.);
  vec3 c1 = petalsN(uv + RB*vec2(-.5,.866), zoom, rot, NP, 0.);
  vec3 c2 = petalsN(uv + RB*vec2(-.5,-.866), zoom, rot, NP, 0.);
  gCVa *= .3333;
  return (c0 + c1 + c2)*.3333;
}
'''%g('RB',.0020)+s[b:]
rep("""          m = mix(m, clamp(rs, 0., 1.), gCY*(.04 + .96*smoothstep(.40, .54, r))*(1.-keep)); }""",
"""          vec3 fld = mix(m, clamp(rs, 0., 1.), gCY*(.04 + .96*smoothstep(.40, .54, r))*(1.-keep));
          m = mix(fld, m, smoothstep(.20, .60, gCVa)); }                  /* v2r: sweep on field + gaps only, petal bodies unswept */""")
rep("float lm = dot(m, W7); float lT","float lm = dot(m, W7); lm = mix(lm, max(lm, %.2f), gCY*smoothstep(.42, .55, r)); float lT"%g('LMF',.30))
# --- blue floor / luma shaping
rep("gBK = 1. + .16*(1. - smoothstep(.25,.55,sSweep.y)) - .03*smoothstep(.45,.7,sSweep.y) - .15*dkr;","gBK = 1. + %.3f*(1. - smoothstep(.25,.55,sSweep.y)) - %.3f*smoothstep(.45,.7,sSweep.y) - %.3f*dkr;"%(g('BK0',.16),g('BK1',.03),g('BK2',.15)))
rep("mix(-.07, -.02, smoothstep(.33,.67,yy)) : yy < 1.0 ? mix(-.02, .13, smoothstep(.67,1.,yy)) : yy < 1.33 ? mix(.13, .06, smoothstep(1.,1.33,yy)) : yy < 1.53 ? mix(.06, .03, smoothstep(1.33,1.53,yy)) : yy < 1.8 ? mix(.03, -.07, smoothstep(1.53,1.8,yy)) : -.07*(1. - smoothstep(1.83,1.97,yy));",
 "mix(%s, %s, smoothstep(.33,.67,yy)) : yy < 1.0 ? mix(%s, %s, smoothstep(.67,1.,yy)) : yy < 1.33 ? mix(%s, %s, smoothstep(1.,1.33,yy)) : yy < 1.53 ? mix(%s, %s, smoothstep(1.33,1.53,yy)) : yy < 1.8 ? mix(%s, %s, smoothstep(1.53,1.8,yy)) : %s*(1. - smoothstep(1.83,1.97,yy));"%tuple(str(x) for x in (lambda L:[L[0],L[1],L[1],L[2],L[2],L[3],L[3],L[4],L[4],L[5],L[5]])(g('LG',[-.07,-.02,.13,.06,.03,-.07]))))
rep("gPH = sSweep.y*1.3 - .08;","gPH = sSweep.y*1.3 + %.3f;   /* v2r: f370/f390 field lands on blue/purple (ref corners dark purple there) */"%g('PH0',-.363))
rep("vec3 P[8] = vec3[8](vec3(.02,.12,1.), vec3(.55,.08,.95), vec3(.95,.03,.05), vec3(1.,.50,0.), vec3(1.,.92,.05), vec3(1.,1.,1.), vec3(0.,.90,1.), vec3(.02,.12,1.));",
 "vec3 P[8] = vec3[8](vec3(.05,.17,.55), vec3(.09,0.,.14), vec3(.45,.04,.04), vec3(.80,.19,.03), vec3(.93,.49,.16), vec3(.83,.78,.50), vec3(.41,.67,.83), vec3(.05,.17,.55));   /* v2r: palette sampled from the ref corner cycle */")
rep("          float keep = smoothstep(.70, .92, min(m.r, min(m.g, m.b)));","          rs = mix(rs, T, smoothstep(.42, .55, r));   /* v2r: outer field takes the palette colour itself (dark purple stays dark) */\n          float keep = smoothstep(.70, .92, min(m.r, min(m.g, m.b)));")
rep("float qq = .85*yc + .55*(1.-e);","float qq = max(%.2f*yc + %.2f*(1.-e) + %.2f, %.2f*(1. - smoothstep(0., %.2f, e)));   /* v2r: hot white/yellow at the inner point, red rim at the edges */"%(g('QY',1.10),g('QE',.25),g('QO',-.05),g('QR',.88),g('QW',.35)),PN)
rep("col += vec3(.55,.95,1.) * .95*stk*(1.-cov)","col += vec3(.55,.95,1.) * %.2f*stk*(1.-cov)"%g('STK',.95),PN)
rep("gCY = .95*smoothstep(.10, .34, sSweep.y);","gCY = smoothstep(.10, .34, sSweep.y);")
# --- f420 lift
rep("- .03*exp(-pow((sSweep.y - 1.83)/.07, 2.));","- .03*exp(-pow((sSweep.y - 1.83)/.07, 2.)) + %.3f*exp(-pow((sSweep.y - 2.0)/.035, 2.));"%g('L420',.10))
# ---------------- v2t structure (geometry from v2p, density + stagger) ----------------
rep("#define KSO 2.40","#define KSO %.2f"%g('KSO',3.6))
rep("float sh = mod(ii,2.) < 1. ? .14 : -.14;","float sh = mod(ii,2.) < 1. ? %.3f : -%.3f;   /* v2t: staggered mosaic (half-cell offset kept) */"%(g('SH',.0),g('SH',.0)),PN)
rep("blue *= 1. - .45*dk;","blue *= 1. - %.2f*dk;   /* v2t: blurred petal edges fall off through dark, not violet */"%g("DK",.45),PN)
rep("vec3 col = mix(blue, pc, clamp(cov,0.,1.));","pc = mix(pc, vec3(.50,.95,1.), %.2f*min(fr,1.));   /* v2t: chromatic cyan edge on one side of each petal (ref) */\n  vec3 col = mix(blue*(1. - %.2f*smoothstep(0., .45, cov)), pc, clamp(cov,0.,1.));   /* v2t: soft edge falls off through dark */"%(g('CYF',0.),g('HD',.0)),PN)
rep("m = mix(fld, m, smoothstep(.20, .60, gCVa)); }","m = mix(fld, m, smoothstep(%.2f, %.2f, gCVa)); }"%(g('CV0',.20),g('CV1',.60)))
# f390 ring: white band ~50% thinner
rep("c = mix(c, vec3(1.,.55,.06), smoothstep(.0050, .0090, d));","c = mix(c, vec3(1.,.55,.06), smoothstep(%.4f, %.4f, d));   /* v2t: white band ~half */"%(g('RW0',.0022),g('RW1',.0050)))
# f390 ghosts in navy zone
rep("vec3 early = mix((vec3(.03,.09,.44) + .22*m)*mix(1., .44, ringA), m, wEarly);","vec3 early = mix((vec3(.03,.09,.44) + %.2f*m)*mix(1., .44, ringA), m, wEarly);   /* v2t: dim petal ghosts in the navy zone */"%g('GH',.45))
rep("pc *= PCL*bri;","pc *= PCL*bri; pc = clamp(mix(vec3(dot(pc,vec3(.299,.587,.114))), pc, %.2f), 0., 1.);   /* v2t: saturation hold vs v2r */"%g('SATB',1.),PN)
open(p,'w').write(s); print('ok')
