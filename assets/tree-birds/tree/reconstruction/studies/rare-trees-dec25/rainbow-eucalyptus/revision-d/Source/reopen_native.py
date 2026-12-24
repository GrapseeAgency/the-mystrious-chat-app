"""Bounded, independent native save-only readback; never renders or changes a master."""
import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath);key,source,out=sys.argv[sys.argv.index('--')+1:];out=Path(out)
L=json.loads(Path(source).read_text());A=L['genome_axes']
S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather']
rig={q['native_axis_id']:q for q in S.objects if 'native_axis_id' in q}
assert len(rig)==L['axes_total']==len(A)
assert sorted(rig)==list(range(len(A))) and not bpy.utils.blend_paths(absolute=False,packed=False)
new_sites=[q for q in S.objects if 'distal_spray_sites' in q];new_protos=[q for q in S.objects if 'individual_distal_organs' in q]
assert len(new_sites)>100 and len(new_protos)==2 and all(len(o.data.polygons)>2000 for o in new_protos)
assert all(o.parent and int(o['distal_spray_sites'])==len(o.data.vertices) and len(o.modifiers)==1 for o in new_sites)
assert all(q['real_connected_twig_axes']>=10 and q['individual_distal_organs']>=85 for q in new_protos)
for o in new_sites:
 assert o.parent==rig[o['source_axis_id']] and o['distal_organs_per_spray'] in [q['individual_distal_organs'] for q in new_protos]
 assert min(v.value for v in o.data.attributes['organ_birth'].data)>=A[o['source_axis_id']]['birth']+A[o['source_axis_id']]['extension']-1e-4
attachments_by_name={q.name:[]for q in rig.values()}
for obj in S.objects:
 if 'source_axis_id' in obj:
  idx=obj['source_axis_id'];assert obj.parent==rig[idx]
  n=len(obj.data.vertices); assert n==obj['live_station_count']
  assert all(x in obj.data.attributes for x in ('organ_birth','organ_length','organ_retire','organ_rotation','tone_seed'))
  attachments_by_name[obj.parent.name].append(n)
for row in A:
 q=rig[row['id']];assert q['native_parent_id']==row['parent'] and abs(q['birth_year']-row['birth'])<1e-5
 if row['parent']>=0:
  assert q.parent==rig[row['parent']]
  p0=A[row['parent']]
  assert row['birth']+1e-4>=p0['birth']+p0['extension']
assert all(q.name.startswith('Wood ') or q.name.startswith('Actual loose bark ribbon ') for q in bpy.data.collections['02 · continuous stem sections'].objects)
phase=[]
for f in (43,241):
 S.frame_set(f);l=bpy.context.evaluated_depsgraph_get();age=float(C.evaluated_get(l)['Years'])
 err=0.0;top=0.0;active=0
 for i,x in rig.items():
  q=x.evaluated_get(l)
  if A[i]['birth']<age<A[i]['retirement'] and max(q.scale)>.01:
   active+=1
   if x.parent:
    pp=x.parent.evaluated_get(l);z=pp.matrix_world @ q.location
    err=max(err,(z-q.matrix_world.translation).length)
   if A[i]['role']=='leader':
    z=q.matrix_world @ Vector(A[i]['points'][-1])
    top=max(top,z.z)
 assert err<1e-4 and active>1
 camera=S.camera.evaluated_get(l)
 assert camera.data.ortho_scale>top
 distal_active=0;distal_organs=0
 for o in new_sites:
  B0=o.data.attributes['organ_birth'].data;R0=o.data.attributes['organ_retire'].data
  n=sum(v.value<age<r.value for v,r in zip(B0,R0));distal_active+=n;distal_organs+=n*o['distal_organs_per_spray']
 phase.append(dict(frame=f,age_years=age,active_axes=active,measured_visible_leader_height_m=top,
  worst_supported_axil_gap_m=err,camera_ortho_scale_m=camera.data.ortho_scale,active_distal_sites=distal_active,actual_template_organs_at_active_sites=distal_organs))
 assert math.isfinite(top)
assert phase[0]['measured_visible_leader_height_m']<phase[1]['measured_visible_leader_height_m']
assert phase[0]['active_axes']<phase[1]['active_axes']
seed=bpy.data.collections['04 · flowers, cones and fruit on their own shoots']
assert len(seed.objects)>4 and all(q.parent and q.parent['native_axis_id'] in rig for q in seed.objects)
bark_proof=None
if key=='eucalyptus':
 ribbons=[o for o in bpy.data.collections['02 · continuous stem sections'].objects if o.name.startswith('Actual loose bark ribbon ')]
 assert len(ribbons)==52
 for x in ribbons:
  f=[fc for fc in x.animation_data.drivers if fc.data_path in ('hide_viewport','hide_render')]
  assert len(f)==2 and all(fc.driver.is_simple_expression and fc.driver.is_valid for fc in f),(x.name,[fc.driver.expression for fc in f])
 rows=[]
 for frame in (1,43,85,135,241,338,423,506,593,672,696):
  S.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get();clock=C.evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);visible=0
  assert 0<=day<=365
  for x in ribbons:
   offset=int(x['strip_clock_offset']);expected=bool(age<7.8 or ((day+offset)%365)>154)
   y=x.evaluated_get(dg)
   assert bool(y.hide_viewport)==bool(y.hide_render)==expected,(frame,x.name,age,day,offset,y.hide_viewport,y.hide_render,expected)
   visible+=not expected
  rows.append(dict(frame=frame,age_years=age,clock_day=day,visible_ribbons=visible,hidden_ribbons=52-visible))
 assert all(r['visible_ribbons']==0 for r in rows if r['age_years']<7.8)
 assert len({r['visible_ribbons']for r in rows if r['age_years']>7.8})>=2
 assert rows[-1]['clock_day']==365
 bark_proof=dict(native_simple_expression_channels=104,checked_timeline_rows=rows,exact_visibility_comparisons=2*52*len(rows),autoexec_required=False)
p=Path(bpy.data.filepath);h=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
q=dict(verified=True,native_scene=S.name,exact_bytes=p.stat().st_size,sha256=h,blender=bpy.app.version_string,
    source_plan_species=L['species'],original_root_axis_id=0,persistent_timed_axes=len(A),
    stored_organ_seats=sum(sum(v)for v in attachments_by_name.values()),actual_reproductive_objects=len(seed.objects),
    new_distal_spray_objects=len(new_sites),explicit_distal_source_templates=len(new_protos),stored_distal_sites=sum(o['distal_spray_sites']for o in new_sites),isolated_native_observations=phase,bark_ribbon_visibility=bark_proof,film_and_visuals='NOT RENDERED; this receipt only verifies reopened native author source and support continuity.')
with out.open('x')as f:json.dump(q,f,indent=2);f.write('\n')
print('INDEPENDENT NATIVE REOPEN',key,q['persistent_timed_axes'],h,flush=True)
