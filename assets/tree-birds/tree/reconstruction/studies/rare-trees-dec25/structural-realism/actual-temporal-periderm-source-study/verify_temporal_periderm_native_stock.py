"""Future independent stock native readback of the exact separate
material-only study, not a native launch. Compare all old actual stored
native geometry/input owner channels and every new native shader graph,
vertex material field and time curve. No save, render, or scene edits.
"""
from pathlib import Path
import sys,hashlib,json
import bpy,numpy as np
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==8
slug,source_script,plan0,ind0,M,A,authorfile0,out0=args;src,plan,ind,AP,out=map(Path,(source_script,plan0,ind0,authorfile0,out0))
assert sha(src)=='0ded996358274b0720dcab44dc5b305d96f6def0b8e195635abc8c811f6de665';N={'__name__':'exact_source_material_readback_definitions'}
exec(compile(src.read_bytes(),src.name,'exec'),N)
P=Path(bpy.data.filepath);assert AP==P.with_suffix('.author.json') and sha(P)==M and sha(AP)==A and out.parent.is_dir()and not out.exists()
assert not bpy.data.libraries
b,q,i=N['load_plan'](slug,plan,ind);a=N['read'](AP);assert a['sha256']==M
r=a['separate_temporal_periderm_material_study'];assert r['source_master_sha256']==b['M']and r['source_author_sha256']==b['A']and r['exact_native_source_plan_sha256']==b['plan']and r['exact_independent_pure_source_bound_sha256']==N['INDEPENDENT'][slug]and r['exact_native_shader_source_sha256']==N['SHADER']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current;assert len(S.objects)==b['actors'] and S.camera.name==a['full_profile_camera']
W=a['stable_axis_history'];woods={w['native_object']:D.objects[w['native_object']]for w in W};assert len(woods)==b['axes'];rows=q['candidate_source_fcurve_rows'];assert N['proof_snapshot'](S,woods)==r['actual_original_actor_geometry_camera_and_owner_signature']
for n,h in r['actual_old_material_graphs_sha256'].items():
 assert N['graph'](D.materials[n])==h and D.materials[n].use_fake_user
for k,h in r['actual_new_material_graphs_sha256'].items():
 m=N['validate_materials'](D,slug,k,q['candidate_nominal_stack_total_budget_m']);assert N['graph'](m)==h
new=[];nk=0
for w,x in zip(W,rows):
 o=woods[w['native_object']];assert w['id']==x['axis']and o.name==x['native_actor']
 assert N['owner_rna'](o,N['PATHS'])==x['source_native_owner_channel_fingerprint_sha256']
 f,n=N['read_native_geometry'](o,x);nk+=n;v=N['native_field_hashes'](o,x,f,False)
 c1=N['check_new_curve'](o,N['PROPS'][0],x['candidate_living_tissue_age_keys']);c2=N['check_new_curve'](o,N['PROPS'][1],x['candidate_body_physical_radius_response_keys'])
 kind=x['kind']if x['kind']in ('root','twig')else'body'
 assert o.data.materials[0]==N['validate_materials'](D,slug,kind,q['candidate_nominal_stack_total_budget_m'])
 new.append([x['axis'],o.name,kind,v,c1,c2])
assert nk==b['keys']and N['hs'](new)==r['actual_new_actor_material_field_and_curve_rows_sha256']
e=[]
for f in q['source_dates']:
 S.frame_set(f);bpy.context.view_layer.update();row=[]
 for x in rows:
  o=woods[x['native_actor']];vals=[]
  for p,ks in zip(N['PROPS'],[x['candidate_living_tissue_age_keys'],x['candidate_body_physical_radius_response_keys']]):
   k=np.asarray(ks,dtype='f4');want=float(np.interp(f,k[:,0],k[:,1]));v=float(o[p]);assert abs(v-want)<2.e-6;vals.append(v)
  row.append(vals)
 e.append([f,N['hs'](row)])
assert N['hs'](e)==r['actual_native_optical_age_at_real_source_dates_sha256']
S.frame_set(entry);bpy.context.view_layer.update();assert N['proof_snapshot'](S,woods)==r['actual_original_actor_geometry_camera_and_owner_signature']
assert sha(P)==M and sha(AP)==A
out.write_text(json.dumps(dict(scope='Independent actual stock native readback of separate periderm material-only study, no native save or rendering. Genuine matched optics still required. This does not imply production realism or corrected root/branch physical geometry.',native_master_sha256=M,native_author_sha256=A,actual_input_original_master_sha256=b['M'],actual_input_original_author_sha256=b['A'],actual_source_plan_sha256=b['plan'],actual_exact_independent_pure_source_bound_sha256=N['INDEPENDENT'][slug],actual_old_native_wood_key_payload_count=nk,actual_existing_native_scene_objects=len(S.objects),actual_old_native_geometry_organ_owners_and_original_channels_exact=True,actual_all_new_material_fields_and_FCurve_keys_exact=True,actual_all_candidate_curve_midpoints_continuous=True,actual_native_new_scalar_evaluations_reproduced_on_all_real_sample_dates=True,actual_all_old_material_graphs_retained=True,actual_new_shader_graphs_exact=True,actual_no_native_source_save_or_render=True),ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print('ACTUAL STOCK TEMPORAL PERIDERM REOPEN PASS',slug,flush=True)
