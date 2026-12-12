# v4v: built on the frozen v4u (e715596).
import subprocess
A='/workspace/music-visuals/app/'; P={}
exec(open(A+'v4v-tools/v4v-params.py').read(),P); g=lambda k:P[k]
s=subprocess.check_output(['git','-C',A,'show','e715596:visual.v4u.js']).decode()
def rep(a,b):
    global s
    assert s.count(a)==1, a[:90]; s=s.replace(a,b,1)
rep("k < 40","k < %d"%g('NA')); rep("6.2831853/40.*","6.2831853/%d.*"%g('NA')); rep("float(k)/40.","float(k)/%d."%g('NA'))
rep("    vec3 cW = mix(mix(pc*1.000, cS, 0.000), cS, max(par, dr));","    vec3 cW = mix(mix(pc*%.3f, cS, %.3f), cS, max(par, dr));   /* v4v: spheres in every dark-phase cell */"%(g('DKB'),g('SPA')))
rep("mix(vec3(.43,.0,.06)*1.000, vec3(.75,.30,.26)*1.000, core)","mix(vec3(%.3f,.0,.02), vec3(%.3f,%.3f,%.3f), pow(core, %.3f))"%(g('DRA'),g('DRB'),g('DRG'),g('DRG')*0.8,g('DRP')))   # v4v: n552 darker red/black with bright red cores
rep("vec3(.30,.10,.10)*1.000, dr);","vec3(%.3f,.03,.03), dr);"%g('DRL'))
rep("0.300*exp(-pow(sdm/0.010, 2.)));   /* thin white arc cores on the dark phases only */","%.3f*exp(-pow(sdm/0.010, 2.)));   /* thin white arc cores on the dark phases only */"%g('WCD'))
rep("    if (wb > .5) gm = mix(gm, pc, step(0.820, r/D));","    if (wb > .5) gm = mix(gm, pl < .6 ? pc*%.3f : vec3(%.3f,%.3f,%.3f), step(%.3f, r/D));   /* v4v: wider rim; orange (brighter) on the orange phase, blue on the white/ice phases like the ref */"%(g('RGO'),g('RB0'),g('RB1'),g('RB2'),g('RR')))
rep("gm *= wb > .5 ? 1. : 1.300;","gm *= wb > .5 ? 1. : %.3f;"%g('ENL'))
rep("wb > .5 ? (pl < .6 ? 0.110 : 0.050) : 0.035","wb > .5 ? (pl < .6 ? %.3f : (pl > .95 ? %.3f : %.3f)) : 0.035"%(g('LWO'),g('LWW'),g('LWB')))
rep("    vec3 cW = mix(mix(pc*","    cS *= mix(1., %.3f, 1. - smoothstep(.05, .20, distance(pc, vec3(.02,.016,.63))));   /* v4v: dimmer spheres on the navy phase (luma balance) */\n    vec3 cW = mix(mix(pc*"%g('NVS'))
exec(open(A+'v4v-tools/v4v-spec.py').read())
#@@END@@
s=s.replace("v4u","v4v")
open(A+'visual.v4v.js','w').write(s); print('ok v4v')
