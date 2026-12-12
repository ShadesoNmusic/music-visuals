# v4j: built on the frozen v4i (20f26a5), read from git. Unlocked: 0-2 s and 7-10 s. Build (f360-f430) and strobe 4.3-7.0 s must not regress.
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4j-tools/v4j-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','20f26a5:visual.v4i.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
# ---- 0-2 s ----
rep("vec3 gSEC = vec3(.5,.95,1.); float gSEW = 0.070;","vec3 gSEC = vec3(%s); float gSEW = %.3f;"%(g('SECE'),g('SEWE')))
rep("(1. - gLD)*0.300*smoothstep(0.720, 0.720 + .06, h1v));","(1. - gLD)*%.3f*smoothstep(%.3f, %.3f + .06, h1v));"%(g('DKC'),g('DK0'),g('DK0')))
rep("(1. - gLD)*0.100*max(col.r - col.g - .15, 0.)*(1. - col.b));","(1. - gLD)*%.3f*max(col.r - col.g - %.3f, 0.)*(1. - col.b));"%(g('RG'),g('RGT')))
rep("gEA*(1. - gLD)*0.400*smoothstep(.1, .5, col.r - col.b));","gEA*(1. - gLD)*%.3f*smoothstep(.1, .5, col.r - col.b));"%g('WK'))
rep("  col *= 1. - -0.050*(gEA > 0. ? pow(gEA, 0.450) : 0.)*(1. - gLD);","  if (gEA > 0.) col.g = mix(col.g, max(col.g, col.b*%.3f), gEA*(1. - gLD)*%.3f*smoothstep(%.3f, .95, col.b)*(1. - col.r));   /* v4j: bright blue -> cyan */\n  col *= 1. - %.3f*(gEA > 0. ? pow(gEA, 0.450) : 0.)*(1. - gLD);"%(g('CYR'),g('CYA'),g('CY0'),g('LM')))
rep("*vec3(.82,1.,1.12), gEA*(1. - gLD)","*vec3(%s), gEA*(1. - gLD)"%g('WKC'))
rep("gWCa = 0.900, gLD = 0.;","gWCa = %.3f, gLD = 0.;"%g('WCE'))
rep("  gITa = 0.; gWCa = 0.900; gLD = 0.;","  gITa = 0.; gWCa = %.3f; gLD = 0.;"%g('WCE'))
rep("  col = mix(col, gINT*(.30 + .95*dot(col, vec3(.2126,.7152,.0722))), gITa*gEA);","  col *= mix(1., %.3f, gLD*smoothstep(gSEW*%.3f, gSEW*%.3f, sd));   /* v4j: dark cell centres (7-10 s) */\n  col = mix(col, gINT*(.30 + .95*dot(col, vec3(.2126,.7152,.0722))), gITa*gEA);"%(g('DCV'),g('DCA'),g('DCB')))
rep("gSEC *= 1. - 0.850*smoothstep(.25, .70, gSEC.b - max(gSEC.r, gSEC.g));","gSEC *= 1. - 0.850*smoothstep(.25, .70, gSEC.b - max(gSEC.r, gSEC.g)); gSEC = mix(gSEC, vec3(%s), %.3f*smoothstep(%.3f, %.3f, tR)*smoothstep(.3, .7, gSEC.r - gSEC.g));   /* v4j: late red seams -> yellow-white */"%(g('YWC'),g('YW'),g('YW0'),g('YW1')))
rep("gSEW = mix(0.110, 0.110, p);","gSEW = mix(%.3f, %.3f, p);"%(g('LSWJ'),g('LSWJ')))
rep("gWCa = 0.600;","gWCa = %.3f;"%g('LWCJ'))
rep("  m.g *= mix(1., 1.000, smoothstep(.0, .35, m.r - m.b));","  m.g += %.3f*smoothstep(%.3f, %.3f, tR)*max(m.r - m.g - .15, 0.)*(1. - m.b);   /* v4j: late red cell tongues -> orange/yellow */\n  m.g *= mix(1., 1.000, smoothstep(.0, .35, m.r - m.b));"%(g('GAJ'),g('YW0'),g('YW1')))
rep("blue = mix(blue, vec3(.16,.0,.03)*(.5 + h2v), (gEA > 0. ? pow(gEA, 0.450) : 0.)","blue = mix(blue, vec3(%s)*(.5 + h2v), (gEA > 0. ? min(1., pow(gEA, 0.450)*%.3f) : 0.)"%(g('DKCOL'),g('DKM')))
rep("  col *= 1. - %.3f*(gEA > 0. ? pow(gEA, 0.450) : 0.)*(1. - gLD);"%g('LM'),"  if (gEA > 0.) { float eE = pow(gEA, 0.450); col = mix(vec3(dot(col, vec3(.2126,.7152,.0722))), col, 1. + %.3f*eE*(1. - gLD)*(1. - smoothstep(.45, .75, col.g))); col *= 1. - %.3f*eE*(1. - eE)*(1. - gLD); col *= 1. - %.3f*gEA*(1. - gLD)*(1. - smoothstep(%.3f, %.3f, r)); }   /* v4j: saturate, darken 1-2 s, dark hub core */\n  col *= 1. - %.3f*(gEA > 0. ? pow(gEA, 0.450) : 0.)*(1. - gLD);"%(g('SATE'),g('DL'),g('HCD'),g('HC0'),g('HC1'),g('LM')))
rep("col.g = min(1., col.g + (gEA > 0. ? pow(gEA, 0.450) : 0.)*(1. - gLD)*","col.g = min(1., col.g + (gEA > 0. ? min(1., pow(gEA, 0.450)*%.3f) : 0.)*(1. - gLD)*"%g('RGM'))
rep("gEA*gEA*smoothstep(.28, .56, r)*0.550);","gEA*gEA*smoothstep(.28, .56, r)*%.3f);"%g('CWJ'))
rep("  { float rm = smoothstep(D*0.930, D*0.975, r);","""  { float rd = r/D, rb = smoothstep(%.3f, 0.975, rd);   /* v4j: sphere shading, cross-hatched rim, bright petal highlight */
    m *= 1. - %.3f*rb*rb;
    vec2 hq = uv/D*%.3f; float hx = step(0., sin(hq.x + hq.y)*sin(hq.x - hq.y));
    m *= mix(1., %.3f + %.3f*hx, smoothstep(0.80, 0.95, rd)*(1. - smoothstep(0.965, 0.985, rd))*%.3f);
    vec2 lq = (uv - vec2(-.35, .35)*D)/D; m += vec3(1., .95, .75)*%.3f*exp(-dot(lq, lq)*2.2)*(1. - rb); }
  { float rm = smoothstep(D*0.930, D*0.975, r);"""%(g('SP0'),g('SPD'),g('HK'),g('HL'),1.-g('HL'),g('HA'),g('SPL')))
#@@LATE@@
s=s.replace("v4i","v4j")
open(A+'visual.v4j.js','w').write(s); print('ok v4j')
