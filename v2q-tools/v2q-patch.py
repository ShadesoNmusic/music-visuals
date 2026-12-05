p='/workspace/music-visuals/app/visual.v2q.js'; s=open('/workspace/music-visuals/app/visual.v2p.js').read()
def rep(a,b):
    global s
    assert a in s, a[:70]; s=s.replace(a,b,1)
# 1a re-phase: f370 & f390 land on the red/orange boundary (phase .36); mean rate stays ~1.3 cycles/s
rep("gPH = sSweep.y*1.3 - .08;","gPH = sSweep.y*1.3 + .133*smoothstep(.333,1.0,sSweep.y) - .073;")
# 1b petal bodies: hue shift clamped to ~+-20deg; field/gaps/streaks carry the full sweep (needs petal coverage)
rep("float gCY = 0., gPH = 0.;","float gCY = 0., gPH = 0., gCVa = 0.;\nvec3 hueRot(vec3 c, float an){ float cs = cos(an), sn = sin(an); vec3 k = vec3(.57735); return c*cs + cross(k,c)*sn + k*dot(k,c)*(1.-cs); }")
rep("  return col;\n}\nvec3 petalsSN(","  gCVa += clamp(cov,0.,1.);\n  return col;\n}\nvec3 petalsSN(")
# 2 isotropic blur: 3 equal taps on a small round triangle (screen space), no radial/zoom smear
a=s.index("vec3 petalsSN("); b=s.index("vec3 petalsSM(")
s=s[:a]+'''vec3 petalsSN(vec2 uv, float zoom, float rot, float NP){      /* v2q: isotropic (round) softness, no radial smear */
  const float RB = .0022;
  gCVa = 0.;
  vec3 c0 = petalsN(uv + RB*vec2(1.,0.), zoom, rot, NP, 0.);
  vec3 c1 = petalsN(uv + RB*vec2(-.5,.866), zoom, rot, NP, 0.);
  vec3 c2 = petalsN(uv + RB*vec2(-.5,-.866), zoom, rot, NP, 0.);
  gCVa *= .3333;
  return (c0 + c1 + c2)*.3333;
}
'''+s[b:]
rep("""          m = mix(m, clamp(rs, 0., 1.), gCY*(.04 + .96*smoothstep(.40, .54, r))*(1.-keep)); }""",
"""          vec3 fld = mix(m, clamp(rs, 0., 1.), gCY*(.04 + .96*smoothstep(.40, .54, r))*(1.-keep));
          vec3 pet = hueRot(m, (.35 + 1.0*smoothstep(.44, .56, r))*sin(6.2832*gPH)*gCY);                       /* petal bodies: +-20deg around the red-orange ramp */
          m = mix(fld, pet, smoothstep(.30, .75, gCVa)); }""")
rep("float lm = dot(m, W7); float lT = max(dot(T, W7), .05);","float lm = dot(m, W7); lm = mix(lm, max(lm, .42), gCY*smoothstep(.42, .55, r)); float lT = max(dot(T, W7), .05);   /* v2q: outer field stays bright so the sweep reads at the corners */")
# 2 cyan radial hairlines cut ~70% (fewer, weaker)
rep("step(.35, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31)))","step(.80, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31)))")
rep("col += vec3(.55,.95,1.) * .95*stk*(1.-cov)","col += vec3(.55,.95,1.) * .60*stk*(1.-cov)")
# 3 f390 ring: narrow cyan/white band, orange-red glow dominant
a=s.index("vec4 buildRing(float r){"); b=s.index("\n}\n",a)+3
s=s[:a]+'''vec4 buildRing(float r){                 /* v2q: thin cyan/white inner band, orange-red glow dominant */
  float d = r - .034;
  vec3 c = mix(vec3(.05,.80,1.), vec3(.88,1.,1.), smoothstep(.0002, .0010, d));
  c = mix(c, vec3(1.,.56,.05), smoothstep(.0012, .0026, d));
  c = mix(c, vec3(.95,.14,.02), smoothstep(.0050, .0100, d));
  c = mix(c, vec3(.45,.03,.03), smoothstep(.0150, .0300, d));
  float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(.016, .036, d));
  return vec4(c, a);
}
'''+s[b:]
rep("- .03*smoothstep(.45,.7,sSweep.y) - .15*dkr;","+ .02*(1. - smoothstep(.25,.55,sSweep.y)) - .03*smoothstep(.45,.7,sSweep.y) - .04*dkr;")
rep("float c = smoothstep(-fwp*6.0, fwp*12.0, sd);","float c = smoothstep(-fwp*6.5, fwp*8.0, sd);   /* v2q: fuller petal bodies (soft rim, saturated interior) */")
rep("#define KWN .66","#define KWN .50")
# 4 lift f420
rep("mix(-.07, -.02, smoothstep(.33,.67,yy)) : yy < 1.0 ? mix(-.02, .13, smoothstep(.67,1.,yy)) : yy < 1.33 ? mix(.13, .06, smoothstep(1.,1.33,yy)) : yy < 1.53 ? mix(.06, .03, smoothstep(1.33,1.53,yy)) : yy < 1.8 ? mix(.03, -.07, smoothstep(1.53,1.8,yy)) : -.07*(1. - smoothstep(1.83,1.97,yy));",
 "mix(-.13, -.10, smoothstep(.33,.67,yy)) : yy < 1.0 ? mix(-.10, -.03, smoothstep(.67,1.,yy)) : yy < 1.33 ? mix(-.03, -.04, smoothstep(1.,1.33,yy)) : yy < 1.53 ? mix(-.04, -.08, smoothstep(1.33,1.53,yy)) : yy < 1.8 ? mix(-.08, -.15, smoothstep(1.53,1.8,yy)) : -.15*(1. - smoothstep(1.83,1.97,yy));")
rep("- .03*exp(-pow((sSweep.y - 1.83)/.07, 2.));","- .03*exp(-pow((sSweep.y - 1.83)/.07, 2.)) + .14*exp(-pow((sSweep.y - 2.0)/.035, 2.));")
# petal ramp: white/yellow tip -> orange -> deep red; less white wash
rep("vec3 B[6] = vec3[6](vec3(1.,1.,.95), vec3(1.,.97,.82), vec3(1.,.82,.05)","vec3 B[6] = vec3[6](vec3(1.,1.,.95), vec3(1.,.93,.50), vec3(1.,.74,.04)")
rep("float E[6] = float[6](0., .38, .50, .58, .74, .92);","float E[6] = float[6](0., .26, .40, .55, .76, .93);")
rep("* 1.0*min(glow,1.3)","* .85*min(glow,1.3)")
rep("glow += exp(-dp*dp*16.)","glow += exp(-dp*dp*20.)")
open(p,'w').write(s); print('ok')
