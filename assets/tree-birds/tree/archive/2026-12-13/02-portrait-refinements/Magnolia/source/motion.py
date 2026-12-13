"""Fast Cycles preview. Fixed portrait camera, actual evaluated poses and keyed pigments.
No optical flow, image tween, pan or zoom. Soft orientation lighting replaces the
full studio path trace for this low-resolution movie only. The source file is not saved.
"""
import bpy,sys,json,math,os
from pathlib import Path
import numpy as np
s=bpy.context.scene;D=Path(sys.argv[sys.argv.index('--')+1]).resolve();D.mkdir(exist_ok=True,parents=True)
s.render.resolution_x=316;s.render.resolution_y=684;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=4
s.cycles.samples=2;s.cycles.max_bounces=0;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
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
keys=[(1,231,79),(231,288,6),(288,312,6),(312,377,40),(377,430,10),(430,460,6),(460,492,25),(492,530,25),(530,570,24),(570,600,7)]
times=[round(x,4) for a,b,n in keys for x in np.linspace(a,b,n,endpoint=False)]+[600.]
if 'check' in sys.argv:times=[1.,111.,343.,399.,492.,511.,551.,596.]
(D/'times.json').write_text(json.dumps(times))
for i,fr in enumerate(times):
    file=D/f'frame-{i:04}.png'
    if file.exists() and file.stat().st_size>2000:continue
    s.frame_set(int(fr),subframe=fr-int(fr));s.render.filepath=str(file)
    print('FRAME',i,'of',len(times),'source',fr,flush=True)
    bpy.ops.render.render(write_still=True)
