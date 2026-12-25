"""Bounded, cache-bound independent native save-only readback; never renders or changes a master."""
import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent));sys.path.insert(1,str(Path('/workspace/shared/rare-trees-dec25/colorado-blue-spruce/revision-d6/Source').resolve()))
p=Path(bpy.data.filepath);key,source,out,cache,rootproof,proofdir,authorpath=sys.argv[sys.argv.index('--')+1:];out=Path(out)
L=json.loads(Path(source).read_text());A=L['genome_axes']
S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather']
rig={q['native_axis_id']:q for q in S.objects if 'native_axis_id' in q}
assert len(rig)==L['axes_total']==len(A)
assert sorted(rig)==list(range(len(A))) and not bpy.utils.blend_paths(absolute=False,packed=False)
new_sites=[q for q in S.objects if 'distal_spray_sites' in q];new_protos=[q for q in S.objects if 'individual_distal_organs' in q]
assert len(new_sites)>100 and len(new_protos)==2 and all(len(o.data.polygons)>2000 for o in new_protos)
assert all(o.parent and int(o['distal_spray_sites'])==len(o.data.vertices) and len(o.modifiers)==0 and o.hide_render and o.hide_viewport for o in new_sites)
assert all(q['real_connected_twig_axes']>=10 and q['individual_distal_organs']>=85 for q in new_protos)
# Compare actual saved mesh vertices (single precision), faces and material selectors to exact C's unchanged source templates.
import struct
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from crown_modules import module as expected_module
f32=lambda x:struct.pack('<f',x)
templates=[expected_module('spruce',i)for i in range(2)]
expected_digests=[hashlib.sha256(json.dumps([m.vertices,m.faces,m.material],separators=(',',':')).encode()).hexdigest()for m in templates]
actual_by_digest={o['template_geometry_sha256']:o for o in new_protos}
assert len(actual_by_digest)==2 and set(actual_by_digest)==set(expected_digests)
prototype_by_variant=[actual_by_digest[h]for h in expected_digests]
# Blender truncates long ID labels and the lexical order reverses variants. Use the saved stable content key only.
for i,o in enumerate(prototype_by_variant):
 orig=templates[i];assert len(o.data.vertices)==len(orig.vertices) and len(o.data.polygons)==len(orig.faces)
 for v,p0 in zip(o.data.vertices,orig.vertices):assert all(f32(x)==f32(y)for x,y in zip(v.co,p0))
 for f,p0,j in zip(o.data.polygons,orig.faces,orig.material):assert tuple(f.vertices)==tuple(p0) and f.material_index==j

# Prove native linked data identity and exact original C station records rather than independent GN geometry copies.
linked=[o for o in S.objects if 'shared_distal_site_owner' in o];site_map={o['source_axis_id']:o for o in new_sites};mesh_ids={o.data.as_pointer() for o in new_protos};assert len(mesh_ids)==2
assert len(linked)==sum(o['distal_spray_sites'] for o in new_sites)==5488
assert {o.data.as_pointer()for o in linked}==mesh_ids and all(not o.modifiers for o in linked)
assert len({(o['shared_distal_site_owner'],o['shared_distal_site_index'])for o in linked})==len(linked)
for o in linked:
 i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];ledger=site_map[i];assert o.parent==rig[i] and 0<=j<len(ledger.data.vertices)
 assert (o.location-ledger.data.vertices[j].co).length<1e-6
 assert (Vector(o.rotation_euler)-ledger.data.attributes['organ_rotation'].data[j].vector).length<1e-6
 assert o['shared_distal_template_variant']==i%2 and o.data.as_pointer()==prototype_by_variant[i%2].data.as_pointer()
 prefix=f'distal_site_{j:02d}_'
 values={'birth':'organ_birth','retire':'organ_retire','size':'organ_length','tone':'tone_seed'}
 for prop,attr in values.items():assert float(o.parent[prefix+prop])==float(ledger.data.attributes[attr].data[j].value)
 expected_paths={'scale':{'a':(C,'["Years"]'),'b':(o.parent,'["'+prefix+'birth"]'),'s':(o.parent,'["'+prefix+'size"]')},'hide_render':{'a':(C,'["Years"]'),'b':(o.parent,'["'+prefix+'birth"]'),'r':(o.parent,'["'+prefix+'retire"]')},'hide_viewport':{'a':(C,'["Years"]'),'b':(o.parent,'["'+prefix+'birth"]'),'r':(o.parent,'["'+prefix+'retire"]')},'color':{'a':(C,'["Years"]'),'d':(C,'["Day"]'),'b':(o.parent,'["'+prefix+'birth"]'),'c':(o.parent,'["'+prefix+'tone"]')}}
 for fc in o.animation_data.drivers:
  drv=fc.driver;simple=bool(drv.is_simple_expression);valid=bool(drv.is_valid)
  assert simple and valid,(o.name,fc.data_path,fc.array_index,o['shared_distal_template_variant'],simple,valid,drv.expression)
  assert '**' not in drv.expression and len(drv.expression)<256
  refs={var.name:(var.targets[0].id,var.targets[0].data_path)for var in drv.variables};assert refs==expected_paths[fc.data_path]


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
 linked_visible=0;linked_gap=0.;scale_err=0.;tone_err=0.;day=float(C.evaluated_get(l)['Day'])
 for o in linked:
  i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];ll=site_map[i].data;birth=float(ll.attributes['organ_birth'].data[j].value);end=float(ll.attributes['organ_retire'].data[j].value);size=float(ll.attributes['organ_length'].data[j].value)
  active_link=birth<age<end;q=o.evaluated_get(l)
  for fc in o.animation_data.drivers:
   drv=fc.driver;simple=bool(drv.is_simple_expression);valid=bool(drv.is_valid)
   assert simple and valid,(f,o.name,fc.data_path,fc.array_index,simple,valid,drv.expression)
  assert bool(q.hide_render)==bool(q.hide_viewport)==(not active_link),(o.name,f,age,birth,end,q.hide_render,q.hide_viewport)
  if active_link:
   linked_visible+=1;t=min(1.,max(0.,(age-birth)/.29));ideal=size*t**3*(6*t*t-15*t+10)
   scale_err=max(scale_err,max(abs(v-ideal)for v in q.scale));expected=rig[i].evaluated_get(l).matrix_world@ll.vertices[j].co;linked_gap=max(linked_gap,(q.matrix_world.translation-expected).length)
   tint=float(ll.attributes['tone_seed'].data[j].value);wanted=tint-.29*(t**3*(6*t*t-15*t+10))+.034*math.cos(.0172024*day);tone_err=max(tone_err,abs(q.color[0]-wanted))
 assert linked_visible==distal_active and scale_err<5e-5 and linked_gap<1e-4 and tone_err<5e-5
 phase.append(dict(frame=f,age_years=age,active_axes=active,measured_visible_leader_height_m=top,
  worst_supported_axil_gap_m=err,camera_ortho_scale_m=camera.data.ortho_scale,active_distal_sites=distal_active,actual_template_organs_at_active_sites=distal_organs,linked_visible_shoots=linked_visible,linked_site_world_error_m=linked_gap,worst_linked_scale_error=scale_err,worst_linked_tone_scalar_error=tone_err))
 assert math.isfinite(top)
assert phase[0]['measured_visible_leader_height_m']<phase[1]['measured_visible_leader_height_m']
assert phase[0]['active_axes']<phase[1]['active_axes']
seed=bpy.data.collections['04 · flowers, cones and fruit on their own shoots']
assert len(seed.objects)>4 and all(q.parent and q.parent['native_axis_id'] in rig for q in seed.objects)
from verify_d8_cached_import_fixed import verify_structural
structural_proof=verify_structural(bpy,key,rig,C,Path(cache),Path(rootproof),Path(proofdir),Path(authorpath))
p=Path(bpy.data.filepath);h=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
q=dict(verified=True,native_scene=S.name,exact_bytes=p.stat().st_size,sha256=h,blender=bpy.app.version_string,
    source_plan_species=L['species'],original_root_axis_id=0,persistent_timed_axes=len(A),
    stored_organ_seats=sum(sum(v)for v in attachments_by_name.values()),actual_reproductive_objects=len(seed.objects),
    new_distal_spray_objects=len(new_sites),explicit_distal_source_templates=len(new_protos),shared_distal_mesh_datablocks=len(mesh_ids),linked_distal_shoot_objects=len(linked),strict_native_linked_simple_valid_channels=len(linked)*6,static_parent_site_property_channels=len(linked)*4,template_geometry_sha256=[q['template_geometry_sha256']for q in prototype_by_variant],stored_distal_sites=sum(o['distal_spray_sites']for o in new_sites),isolated_native_observations=phase,structural_realism=structural_proof,film_and_visuals='NOT RENDERED; this receipt only verifies reopened native author source and support continuity.')
prior=Path(rootproof).parent/'native-reopen-base.json';assert hashlib.file_digest(prior.open('rb'),'sha256').hexdigest()=='6962724a56d040441783ed50845c2de19738130fd0348a9e11ee299210cd4926'
old=json.loads(prior.read_bytes());ignored={'exact_bytes','sha256','stored_organ_seats','structural_realism','film_and_visuals'}
assert {k:v for k,v in q.items()if k not in ignored}=={k:v for k,v in old.items()if k not in ignored}
assert q['stored_organ_seats']==old['stored_organ_seats']+1635
q['actual_old_D7_base_nonjuvenile_fields_exact']=True
with out.open('x')as f:json.dump(q,f,indent=2);f.write('\n')
print('INDEPENDENT NATIVE REOPEN',key,q['persistent_timed_axes'],h,flush=True)
