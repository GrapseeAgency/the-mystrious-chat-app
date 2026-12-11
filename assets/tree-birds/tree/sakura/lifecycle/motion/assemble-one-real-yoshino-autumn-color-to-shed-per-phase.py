"""Editable continuous yellow-gold/bronze senescence on existing leaf materials."""
import bpy,sys,json,hashlib,struct,math
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
release_proof=Path(sys.argv[sys.argv.index('--')+2])
release=json.loads(release_proof.read_text());assert release['accepted']
fall=release['leaf']; parts=(fall,fall+'.petiole'); shifted_by=100

s=bpy.context.scene
def capture_pose(frame):
 k=math.floor(frame);s.frame_set(k,subframe=frame-k)
 G=bpy.context.evaluated_depsgraph_get();r={}
 for name in parts:
  o=bpy.data.objects[name].evaluated_get(G);m=o.to_mesh()
  r[name]=[o.matrix_world@p.co for p in m.vertices];o.to_mesh_clear()
 return r
held=[1.,8.9,31.2,58.8,89.7,101.]
oldfall={x:capture_pose(x) for x in held}
for name in parts:
 o=bpy.data.objects[name]; keys=o.data.shape_keys.animation_data.action
 for f in keys.fcurves:
  for point in f.keyframe_points:
   point.co.x+=shifted_by;point.handle_left.x+=shifted_by;point.handle_right.x+=shifted_by
  f.update()
# Uniform temporal translation of the already-certified exact flower-independent
# leaf/petiole fall. None of its originally static neighbors become animated.
s.frame_set(1)
leaf=bpy.data.collections['04 Alternate blades']
targets={m.name:m for o in leaf.objects if 'woody_branch_id' in o and not o.name.endswith('.petiole') for m in o.data.materials if m}
def fingerprint():
 h=hashlib.sha256()
 for o in sorted(leaf.objects,key=lambda x:x.name):
  h.update(o.name.encode()+b'\x00')
  for p in o.data.vertices:h.update(struct.pack('<fff',*(o.matrix_world@p.co)))
 return h.hexdigest()
before=fingerprint(); keys=[(1,0.),(24,.18),(55,.52),(83,.76),(100,.94),(205,1.)]
cal='Yoshino normalized local autumn progress'
s[cal]=0.;s.id_properties_ui(cal).update(min=0.,max=1.,description='Continuous local autumn progression, not month or field-calibrated')
for frame,value in keys:s[cal]=value;s.keyframe_insert(data_path=f'["{cal}"]',frame=frame)
for f in s.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
for m in targets.values():
 m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
 b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); src=b.inputs['Base Color']
 # Retain the artist's existing spring leaf material signal (veins, variance,
 # diffuse color) and all nonpigment controls.
 former=src.links[0].from_socket if src.is_linked else None
 original=tuple(src.default_value)
 info=N.new('ShaderNodeObjectInfo');info.label='Different eligible foliage cohorts senesce at slightly different rates'
 par=N.new('ShaderNodeValue');par.label='Calibrated local autumn input, zero is summer'
 fc=par.outputs[0].driver_add('default_value');fc.driver.type='AVERAGE'
 v=fc.driver.variables.new();v.name='season_input';v.targets[0].id_type='SCENE';v.targets[0].id=s;v.targets[0].data_path=f'["{cal}"]'
 jitter=N.new('ShaderNodeMapRange');jitter.label='Small bounded per-leaf timing variation'
 jitter.inputs['From Min'].default_value=0.;jitter.inputs['From Max'].default_value=1.
 jitter.inputs['To Min'].default_value=-.115;jitter.inputs['To Max'].default_value=.115
 L.new(info.outputs['Random'],jitter.inputs['Value'])
 f=N.new('ShaderNodeMath');f.operation='ADD';f.use_clamp=True
 L.new(par.outputs[0],f.inputs[0]);L.new(jitter.outputs[0],f.inputs[1])
 fading=N.new('ShaderNodeMapRange');fading.label='Summer to local autumn chlorophyll transition';fading.clamp=True;fading.interpolation_type='SMOOTHSTEP'
 fading.inputs['From Min'].default_value=.17;fading.inputs['From Max'].default_value=.70
 L.new(f.outputs[0],fading.inputs['Value'])
 ramp=N.new('ShaderNodeValToRGB');ramp.label='Yoshino leaf pigment study: autumn gold, then bronze'
 ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(.32,.205,.029,1.)
 g=ramp.color_ramp.elements.new(.60);g.color=(.53,.323,.035,1.)
 ramp.color_ramp.elements[2].position=.96;ramp.color_ramp.elements[2].color=(.234,.107,.019,1.)
 L.new(f.outputs[0],ramp.inputs[0])
 blend=N.new('ShaderNodeMixRGB');blend.label='Existing leaf material carried into seasonal pigment'
 L.new(fading.outputs['Result'],blend.inputs[0])
 if former:L.new(former,blend.inputs[1])
 else:blend.inputs[1].default_value=original
 L.new(ramp.outputs['Color'],blend.inputs[2]);L.new(blend.outputs[0],src)
assert before==fingerprint()
for frame,value in keys:
 s.frame_set(frame)
 assert abs(s[cal]-value)<1e-6
for frame in (12,39,69,98):
 s.frame_set(frame)
 a,b=next((a,b) for a,b in zip(keys,keys[1:]) if a[0]<frame<b[0]);t=(frame-a[0])/(b[0]-a[0])
 assert abs(s[cal]-(a[1]+(b[1]-a[1])*t))<1e-6
early=capture_pose(99.)
assert all(max((a-b).length for a,b in zip(oldfall[1.][n],early[n]))<1.e-6 for n in parts)
holdout_errors=[]
for f,model in oldfall.items():
 newer=capture_pose(f+shifted_by)
 errors=[(a-b).length for n in parts for a,b in zip(model[n],newer[n])]
 holdout_errors.append(max(errors))
 assert max(errors)<1.e-6
s.frame_set(99)
bpy.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
out.with_suffix('.json').write_text(json.dumps({'phase':'autumn pigment transition','material_ids':sorted(targets),'blade_geometry_sha256':before,'keyframes':keys,'holdout_frames':[12,39,69,98],'actual_shedding_leaf':fall,'fall_pose_calendar_frame_shift':shifted_by,
 'matched_phase_holdout_position_errors_m':holdout_errors,
 'fall_clearance_supplied_by':release_proof.name,'scope':'Exact unchanged rest geometry, local normalized senescence plus one actual certified release after gold/bronze changes. Leaf motion is the exact original time-shifted track; surrounding geometry remains fixed. No climate dates or all foliage mechanics inferred.'},indent=2))
