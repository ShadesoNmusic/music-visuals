p='app/visual.v2o.js'; s=open(p).read()
i=s.index('vec3 petalsN('); j=s.index('vec3 petalsSN(')
b=s[i:j]
for x,y in [("float u = log(r)*KSM - zoom;","float u = log(r)*KSO - zoom;                /* v2o: ~half the ring density */"),
 ("if (j==0) stk = exp(-pow((.5-abs(x0))/.035,2.)) * step(.50,","if (j==0) stk = exp(-pow((.5-abs(x0))/.018,2.)) * step(.35,"),
 ("vec3 B[6] = vec3[6](vec3(.92,1.,1.), vec3(.70,.95,1.), vec3(1.,.88,.28), vec3(1.,.40,.02), vec3(.80,.07,.02), vec3(.32,0.,.02));\n    float E[6] = float[6](0., .13, .22, .34, .64, .86);",
  "vec3 B[6] = vec3[6](vec3(1.,1.,.95), vec3(1.,.95,.55), vec3(1.,.82,.05), vec3(1.,.42,0.), vec3(.86,.05,0.), vec3(.34,0.,0.));   /* v2o: fully saturated */\n    float E[6] = float[6](0., .17, .28, .38, .62, .86);"),
 ("blue = mix(vec3(.03,.06,.38), vec3(.02,.08,.70), smoothstep(.05, .14, r));","blue = mix(vec3(.02,.04,.30), vec3(.01,.06,.62), smoothstep(.05, .14, r));   /* deeper royal blue */"),
 ("col += vec3(.85,.97,1.) * .45*min(glow,1.2)","col += vec3(1.,.97,.85) * .30*min(glow,1.2)"),
 ("col += vec3(.20,.70,1.) * .32*min(fr,1.) + vec3(1.,.15,.05)*.22*min(frR,1.);","col += vec3(.10,.80,1.) * .55*min(fr,1.)*(1.-.7*cov) + vec3(1.,.08,.02)*.40*min(frR,1.)*(1.-.7*cov);   /* thin edge-only fringe */"),
 ("col += vec3(.45,.85,1.) * .40*stk*(1.-cov)","col += vec3(.55,.95,1.) * .95*stk*(1.-cov)"),
 ("exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.8)); frR += step(x, 0.) * exp(-(sd+.006)*(sd+.006)/(fwp*fwp*.8));","exp(-(sd+.004)*(sd+.004)/(fwp*fwp*.35)); frR += step(x, 0.) * exp(-(sd+.004)*(sd+.004)/(fwp*fwp*.35));")]:
  assert x in b, x[:60]; b=b.replace(x,y)
s=s[:i]+b+s[j:]
s=s.replace("#define KWN .86","#define KWN .92\n#define KSO 1.70\n#define NPO 18.",1)
# 3-tap smear: keep but narrower so petals stay saturated
i=s.index('vec3 petalsSN('); j=s.index('\n}\n',i)
b=s[i:j]; b=b.replace("return vec3(.58*c0.r + .42*c1.r, .60*c0.g + .22*c1.g + .18*c2.g, .58*c0.b + .42*c2.b);","return vec3(.72*c0.r + .28*c1.r, .76*c0.g + .14*c1.g + .10*c2.g, .72*c0.b + .28*c2.b);")
s=s[:i]+b+s[j:]
for a,b2 in [("vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, 28.);","vec3 m = petalsSN(uv, .92*sSweep.y + .4, .35*sSweep.y, NPO);"),
 ("float dkr = smoothstep(.60, 1.0, sSweep.y);","float dkr = smoothstep(.40, 1.0, sSweep.y);   /* v2o: darkening starts earlier (f380 ~17% blue) */"),
 ("float wEarly = smoothstep(.040 + .020*ringA, .072 + .016*ringA, r);",
  "float zr = mix(r, max(abs(uv.x), abs(uv.y))*1.08, .65*ringA);   /* roughly square dark zone */\n        float wEarly = smoothstep(.040 + .034*ringA, .072 + .030*ringA, zr);   /* petals pushed out to ~2x core radius+ */"),
 ("vec3 early = mix((vec3(.03,.06,.34) + .22*m)*mix(1., .45, ringA*gIK), m, wEarly);","vec3 early = mix((vec3(.03,.06,.34) + .22*m)*mix(1., .30, ringA), m, wEarly);   /* dark navy zone at f390 */"),
 ("col *= 1. + DIPB*exp(-pow((sSweep.y - 1.97)/.075, 2.));","col *= 1. + DIPB*exp(-pow((sSweep.y - 1.97)/.075, 2.)) + .16*exp(-pow((sSweep.y - 2.083)/.033, 2.));   /* v2o: lift f422-f423 */")]:
  assert a in s, a[:60]; s=s.replace(a,b2)
# ring: bigger, redder outside, cyan/white inner band
a=s[s.index('vec4 buildRing(float r){'):]; a=a[:a.index('\n}\n')+3]
s=s.replace(a,'''vec4 buildRing(float r){                 /* v2o: bigger, red outside, cyan/white inner band */
  float d = r - .034;
  vec3 c = mix(vec3(.05,.80,1.), vec3(.90,1.,1.), smoothstep(-.0005, .0030, d));
  c = mix(c, vec3(1.,.55,.06), smoothstep(.0050, .0090, d));
  c = mix(c, vec3(.92,.10,.02), smoothstep(.0090, .0150, d));
  c = mix(c, vec3(.40,.02,.03), smoothstep(.0160, .0300, d));
  float a = smoothstep(-.0018, .0012, d) * (1. - smoothstep(.016, .036, d));
  return vec4(c, a);
}
''')
# idle: revert to v2m arch layout (no extra overlap, no wobble); keep dark arch centres + finer stripes
for a,b2 in [("float y = (u - ii)/1.60;","float y = (u - ii)/1.45;"),
 ("st = mix(1.25*y + 1.1*abs(x), sa, .5) + .035*sin(sa*23. + h21(vec2(floor(v)-float(dx), ii))*6.28); ca = sa;","st = mix(1.25*y + 1.1*abs(x), sa, .5); ca = sa;")]:
  assert a in s, a[:50]; s=s.replace(a,b2)
open(p,'w').write(s); print('ok')
