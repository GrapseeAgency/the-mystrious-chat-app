"""Fast Cycles preview. Fixed portrait camera, actual evaluated poses and keyed pigments.
No optical flow, image tween, pan or zoom. Soft orientation lighting replaces the
full studio path trace for this low-resolution movie only. The source file is not saved.
"""
import bpy,sys,json,math,os
from pathlib import Path
import numpy as np
s=bpy.context.scene;D=Path(sys.argv[sys.argv.index('--')+1]).resolve();D.mkdir(exist_ok=True,parents=True)
s.render.resolution_x=326;s.render.resolution_y=706;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=4
s.cycles.samples=3;s.cycles.use_animated_seed=False;s.cycles.max_bounces=0;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
s.render.use_simplify=True;s.render.simplify_subdivision_render=0
for m in bpy.data.materials:
    if not m.use_nodes:continue
    t=m.node_tree;ns=t.nodes;ln=t.links;bs=ns.get('Principled BSDF');out=ns.get('Material Output')
    if not out or not bs:continue
    base=bs.inputs['Base Color'];emit=ns.new('ShaderNodeEmission')
    if base.links:ln.new(base.links[0].from_socket,emit.inputs[0])
    else:emit.inputs[0].default_value=base.default_value
    if m.name.startswith('Limestone'):
        if bs.inputs['Emission Color'].links:ln.new(bs.inputs['Emission Color'].links[0].from_socket,emit.inputs[0])
        emit.inputs[1].default_value=1.34
    else:
        geo=ns.new('ShaderNodeNewGeometry');dot=ns.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.56,-.53,.633)
        ln.new(geo.outputs['Normal'],dot.inputs[0])
        val=ns.new('ShaderNodeMath');val.operation='MULTIPLY_ADD';ln.new(dot.outputs['Value'],val.inputs[0]);val.inputs[1].default_value=.69;val.inputs[2].default_value=1.03
        ln.new(val.outputs[0],emit.inputs[1])
    ln.new(emit.outputs[0],out.inputs[0])
# No scene swaps. Shorter stretches of dormant time, and more samples at break, release and opening.
# Monotone cubic retiming, with a longer view of young wood and of individual cups.
K=np.array([[0,1],[19,26],[36,71],[73,231],[83,298],[105,340],[118,379],[128,442],[144,480],[153,491],[172,520],[191,551],[210,596],[214,600]],dtype=float)
rate=np.diff(K[:,1])/np.diff(K[:,0]);v=[.45]+[2*p*q/(p+q)for p,q in zip(rate[:-1],rate[1:])]+[.31]
times=[]
for i,((a,y),(b,z))in enumerate(zip(K[:-1],K[1:])):
 for fr in range(int(a),int(b)):
  t=(fr-a)/(b-a)
  f=y+(z-y)*t*t*(3-2*t)+(b-a)*t*(1-t)*((1-t)*v[i]-t*v[i+1])
  times.append(round(float(f),4))
times.append(600.)
assert np.all(np.diff(times)>0) and len(times)==215
if 'check' in sys.argv:times=[1.,111.,343.,399.,492.,511.,551.,596.]
(D/'times.json').write_text(json.dumps(times))
for i,fr in enumerate(times):
    file=D/f'frame-{i:04}.png'
    if file.exists() and file.stat().st_size>2000:continue
    s.frame_set(int(fr),subframe=fr-int(fr));s.render.filepath=str(file)
    print('FRAME',i,'of',len(times),'source',fr,flush=True)
    bpy.ops.render.render(write_still=True)
