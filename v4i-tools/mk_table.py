import json, numpy as np
r=json.load(open('/workspace/mv-v4i-work/strobe/dp.json'))
DK=[0,.004,.008,.012,.016,.02,.025,.03,.036,.043,.05,.06,.07,.085,.1,.12,.14,.17,.2,.24,.29,.35,.42,.5]
ns=list(range(431,522))
KP=[(431,.022),(443,.026),(455,.028),(461,.030),(467,.033),(473,.037),(479,.044),(485,.051),(491,.059),(497,.071),(503,.095),(508,.13),(512,.165),(515,.195),(518,.227),(521,.234)]
sd=','.join('%.4f'%np.interp(n,[k[0] for k in KP],[k[1] for k in KP]) for n in ns)
sx=','.join('%.2f'%v for n in ns for v in r[str(n)])
T='''// v4i: strobe wash rebuilt from ref n431-n521: palette phase x at 24 radial knots per frame (monotone, fitted to the ref's radial profile), disc radius per frame
const float DKN[24] = float[24](@DK@);
const float SXK[2184] = float[2184](@SX@);
const float SDD[91] = float[91](@SD@);
vec3 washT(float r, float edge, int ni){
  float d = max(r - edge, 0.);
  int k = 0;
  for (int i = 1; i < 23; i++) { if (d >= DKN[i]) k = i; }
  float f = clamp((d - DKN[k])/(DKN[k+1] - DKN[k]), 0., 1.);
  float x = mix(SXK[ni*24 + k], SXK[ni*24 + k + 1], f);
  float tv = clamp((r - .05)/.35, 0., 1.);
  return cycH(x)*(1. - .2*tv*tv*(3. - 2.*tv));
}
'''
T=T.replace('@DK@',','.join('%.4f'%v for v in DK)).replace('@SX@',sx).replace('@SD@',sd)
open('/workspace/music-visuals/app/v4i-tools/strobe-table.glsl','w').write(T)
