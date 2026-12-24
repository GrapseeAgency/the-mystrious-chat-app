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
 phase.append(dict(frame=f,age_years=age,active_axes=active,measured_visible_leader_height_m=top,
  worst_supported_axil_gap_m=err,camera_ortho_scale_m=camera.data.ortho_scale))
 assert math.isfinite(top)
assert phase[0]['measured_visible_leader_height_m']<phase[1]['measured_visible_leader_height_m']
assert phase[0]['active_axes']<phase[1]['active_axes']
seed=bpy.data.collections['04 · flowers, cones and fruit on their own shoots']
assert len(seed.objects)>4 and all(q.parent and q.parent['native_axis_id'] in rig for q in seed.objects)
p=Path(bpy.data.filepath);h=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
q=dict(verified=True,native_scene=S.name,exact_bytes=p.stat().st_size,sha256=h,blender=bpy.app.version_string,
    source_plan_species=L['species'],original_root_axis_id=0,persistent_timed_axes=len(A),
    stored_organ_seats=sum(sum(v)for v in attachments_by_name.values()),actual_reproductive_objects=len(seed.objects),
    isolated_native_observations=phase,film_and_visuals='NOT RENDERED; this receipt only verifies reopened native author source and support continuity.')
with out.open('x')as f:json.dump(q,f,indent=2);f.write('\n')
print('INDEPENDENT NATIVE REOPEN',key,q['persistent_timed_axes'],h,flush=True)
