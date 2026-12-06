import sys
A='/workspace/music-visuals/app/'; P={}
exec(open(sys.argv[1] if len(sys.argv)>1 else A+'v4a-tools/v4a-params.py').read(),P); g=lambda k,d=None:P.get(k,d); VER=g('VER')
s=open(A+'visual.v2r.js').read()
def rep(a,b):
    global s
    assert a in s, a[:90]; s=s.replace(a,b,1)
rep("(h21(id+63.1)-.5)*.08)/0.800;","(h21(id+63.1)-.5)*.08)/%.3f;"%g('OV'))
rep("#define KSO 2.40","#define KSO %.3f"%g('KL'))
rep("float sh = mod(ii,2.) < 1. ? .14 : -.14;\n    float vv = (a + rot)/TAU*NP + .5*mod(ii,2.) + sh*(u - ii);",
    "float sh = mod(ii,2.) < 1. ? %.3f : -%.3f;\n    float vv = (a + rot*(mod(ii,2.) < 1. ? 1. : -1.) + %.3f*sSweep.y*(mod(ii,2.) < 1. ? 1. : -1.))/TAU*NP + .5*mod(ii,2.) + sh*(u - ii);   /* v4a: two counter-rotating crossing spiral families */"%(g('SH'),g('SH'),g('CR')))
a=s.index("      float yc = clamp(y,0.,1.);\n      /* v2n SDF"); b=s.index("      if (sd > sdB)")
s=s[:a]+'''      float yc = clamp(y,0.,1.);
      /* v4a: idle crossing-lattice cell (nested-V arch around the cell base) as a flame blob */
      float xs = x*%(XS).3f*sc;
      float yy = y - %(YB).3f;
      float st = yy > 0. ? mix(1.25*yy + 1.1*abs(xs), length(vec2(xs*1.30, yy)), .5) : length(vec2(xs*1.30, yy*%(TIPK).2f));   /* idle chevron/arch coordinate, rounded hot tip (no flat ring-seam base) */
      float sd = (%(ST1).3f - st)*%(SDK).3f/.35;
      float w1 = %(ST1).3f;
      float e = clamp(sd/(%(ET).3f*%(ST1).3f*%(SDK).3f/.35), 0., 1.);
      yc = clamp(st/%(ST1).3f, 0., 1.);
      float c = smoothstep(-fwp*%(C0).2f, fwp*%(C1).2f, sd);
'''%P+s[b:]
rep("step(.70, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31)))","step(%.2f, h21(vec2(cx + (x0>0.?1.:0.), ii*7.31)))"%g('STKT'))
rep("col += vec3(1.,.97,.85) * 0.20*min(glow,1.2)","col += vec3(1.,.97,.85) * %.2f*min(glow,1.2)"%g('GLW'))
rep("float E[6] = float[6](0., .09, .22, .34, .55, .86);","float E[6] = float[6](%s);"%g('E','0., .09, .22, .34, .55, .86'))
rep("- 0.350*dkr;","- %.3f*dkr;"%g('BK2',.35))
rep("gIK = .20*dkr;","gIK = %.3f*dkr;"%g('GIK',.20))
rep("+ 0.160*exp(-pow((sSweep.y - 2.0)/.035, 2.));","+ 0.160*exp(-pow((sSweep.y - 2.0)/.035, 2.)) + %.3f*exp(-pow((sSweep.y - %.3f)/%.3f, 2.));   /* v4a: f410-417 trim */"%(g('LFA',0.),g('LFC',1.72),g('LFW',.12)))
s=s.replace("v2r",VER)
open(A+'visual.%s.js'%VER,'w').write(s); print('ok',VER)
