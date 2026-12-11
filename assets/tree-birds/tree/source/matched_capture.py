"""A shared, locked camera and unaltered light both trials use. Optional primary-sample visible tissue mask."""
import bpy,pathlib,sys,numpy as np
from mathutils import Vector
D=pathlib.Path(sys.argv[sys.argv.index('--')+1]);mode=sys.argv[sys.argv.index('--')+2];s=bpy.context.scene;cam=s.camera;D.mkdir(exist_ok=True,parents=True);s.render.use_stamp=False;s.render.use_persistent_data=True;s.cycles.use_denoising=False;s.cycles.use_animated_seed=False;s.cycles.seed=733
cam.location=(.55,-7.62,1.76);target=Vector((-.265,.03,.720));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=2.89;cam.data.dof.focus_distance=(target-cam.location).length;cam.data.dof.aperture_fstop=15.;s.render.resolution_x=682;s.render.resolution_y=568;s.render.film_transparent=False
s.render.resolution_percentage=89 if mode!='film' else 77;s.cycles.samples=30 if mode!='film' else 20
assert mode in ('landmarks','matte','film');frames=[14,156,335,515,720] if mode!='film' else list(range(0,721,6))
if len(sys.argv)>sys.argv.index('--')+3:frames=[int(t) for t in sys.argv[sys.argv.index('--')+3].split(',')]
if mode=='matte':
 s.cycles.samples=10;s.cycles.adaptive_min_samples=2;s.cycles.max_bounces=2;ly=s.view_layers[0];aov=ly.aovs.add();aov.name='SourceTissue';aov.type='COLOR'
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  nt=m.node_tree;layer=nt.nodes.new('ShaderNodeOutputAOV');layer.aov_name='SourceTissue';info=nt.nodes.new('ShaderNodeObjectInfo');rgb=nt.nodes.new('ShaderNodeCombineXYZ')
  for n in range(3):
   v=nt.nodes.new('ShaderNodeMath');v.operation='COMPARE';v.inputs[1].default_value=n+1;v.inputs[2].default_value=.012;nt.links.new(info.outputs['Object Index'],v.inputs[0]);nt.links.new(v.outputs[0],rgb.inputs[n])
  nt.links.new(rgb.outputs[0],layer.inputs['Color'])
 s.use_nodes=True;nn=s.node_tree.nodes;nn.clear();rl=nn.new('CompositorNodeRLayers');rl.layer=ly.name;cmp=nn.new('CompositorNodeComposite');s.node_tree.links.new(rl.outputs['SourceTissue'],cmp.inputs[0]);s.view_settings.view_transform='Raw';s.display_settings.display_device='sRGB'
for f in frames:
 dst=D/('%04d.png'%f)
 if dst.exists() and dst.stat().st_size>200 and dst.read_bytes()[-8:]==bytes.fromhex('49454e44ae426082'):continue
 s.frame_set(f)
 if mode=='matte':
  for o in s.objects:
   k=o.get('kind');o.pass_index=1 if k=='source-wood' else 2 if k=='source-leaf' and (not 'explicit_release_day'in o or o['explicit_release_day']>f) else 3 if k=='source-bud' else 0
 s.render.filepath=str(dst);bpy.ops.render.render(write_still=True);print('MATCHED FRAME',mode,f,flush=True)
