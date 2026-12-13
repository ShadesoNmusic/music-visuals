# v4y: classic equal-circle rosette on the frozen v4w colour base (5d215b1); v4x (3c98b94) is frozen but not used as code base.
import subprocess, re
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4y-tools/v4y-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','5d215b1:visual.v4w.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
F=lambda L:",".join("%.3f"%x for x in L)
N=g('NA')
rep("k < 11; k++) { float th = tR*0.250 + 6.2831853*float(k)/11.;","k < %d; k++) { float th = %.3f*tR + (1. - wb)*3.14159265/%d. + 6.2831853*float(k)/%d.;   /* v4y: N equal circles through the centre; static within a phase, dark phases offset half a period */"%(N,g('ROT'),N,N))
rep("float aR = 0.500*D,","float aR = %.3f*D,"%g('RAD'))
rep("smoothstep(0.220, 0.320, r/D) + 9.*wb);","smoothstep(0.220, 0.320, r/D) + 9.);   /* v4y: inner mesh off (the rosette makes the centre star) */")
rep("float core = pow(smoothstep(.02, 0.400, sdm), 1.500);","float core = smoothstep(.02, %.3f, sdm);   /* v4y: lens-cell profile 0 edge -> 1 core */"%g('CPR'))
rep("float hotc = mix(1., 0.150, abs(par - wb));","float hotc = mix(1., %.3f, abs(par - wb));"%g('HOTD'))
rep("vec3 cell = mix(SCB[pi6], SHC[pi6], pow(core, SHP[pi6])*hotc);",
 "const float SBO[3] = float[3](%s); vec3 cell;\n    if (wb > .5) { float c = clamp(core + SBO[min(pi6, 2)], 0., 1.);   /* v4y bright lens gradient: orange/red edge -> yellow -> ice/cyan -> deep blue core */\n      cell = mix(vec3(.90,.24,.05), vec3(1.,.84,.15), smoothstep(0., .16, c)); cell = mix(cell, vec3(.22,.80,1.), smoothstep(.14, .30, c)); cell = mix(cell, vec3(.03,.10,.62), smoothstep(.48, .88, c)); }\n    else { cell = mix(vec3(.30,.02,.03), SCB[pi6], smoothstep(0., .35, core)); cell = mix(cell, SHC[pi6], smoothstep(.45, .85, core)*hotc); cell = mix(cell, vec3(.85,.93,1.), smoothstep(.88, 1., core)*.6*hotc); }   /* v4y dark lens: dark-red edge -> red-orange body -> yellow-orange glow -> ice highlight */"%F(g('BO')))
rep("cell *= mix(0.600, 1., core);","")
rep("cell = mix(wb > .5 ? vec3(.212,.106,.349) : SDL[pi6]*1.3, cell, smoothstep(0., 0.500, cpro));","")
rep("cell *= mix(wb > .5 ? 0.800 : 0.750, 1., hotc);","if (wb < .5) cell *= mix(%.3f, 1., hotc);"%g("HBD"))
i=s.index("    if (pi6 == 0) cell = mix(cell, mix(vec3(.831"); j=s.index("\n",i)+1; s=s[:i]+s[j:]
rep("gm = mix(gm, SRM[pi6]*mix(.8, 1.1, smoothstep(0.880, .97, r/D)), smoothstep(0.880, 0.900, r/D));   /* rim */",
 "gm = mix(gm, vec3(.95,.36,.08)*mix(1., .6, smoothstep(.93, .99, r/D)), %.3f*smoothstep(%.3f, .985, r/D));   /* v4y: soft glowing orange/red rim, no border ring */"%(g('GLA'),g('GLO')))
s=re.sub(r"const float SLW\[6\] = float\[6\]\([^)]*\);","const float SLW[6] = float[6](%.3f,%.3f,%.3f,%s);"%(g('SLWB'),g('SLWB'),g('SLWB'),F(g('SLWD'))),s,count=1)
s=re.sub(r"const float SRW\[6\] = float\[6\]\([^)]*\);","const float SRW[6] = float[6](%.3f,%.3f,%.3f,%.3f,%.3f,%.3f);"%(g('SRWB'),g('SRWB'),g('SRWB'),g('SRWD'),g('SRWD'),g('SRWD')),s,count=1)
s=re.sub(r"const float SPG\[6\] = float\[6\]\([^)]*\);","const float SPG[6] = float[6](%s);"%F(g('SPG')),s,count=1)
rep("float sdr = wb > .5 ? sdm : abs(sdm - 0.140);","float sdr = sdm;   /* v4y: ridges on the lattice in all phases (no in-cell rings) */")
s=s.replace("v4w","v4y")
open(A+'visual.v4y.js','w').write(s); print('ok v4y')
