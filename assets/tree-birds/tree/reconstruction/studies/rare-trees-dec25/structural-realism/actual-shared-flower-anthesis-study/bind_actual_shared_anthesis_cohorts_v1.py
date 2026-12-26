"""Actual source-only shared opening cohorts. One geometrically evaluated
prototype per distinct original mesh/actual opening trajectory, never one
deformed donor copy per flower actor. All real actors retain their original
mesh pointer, pose, action, owner and scale. Hidden helper evaluation and
instance transforms remain required native checks, never asserted here.
"""
from pathlib import Path
import hashlib,json,sys,collections,numpy as np
PINS={
 'jac':('a894fc6e783e4eb3f7b7f5ce7b4e12337c170a9fc31503022947dfaebc359767','d6ea7d4e6ede2e2562cdec4a909e0ff94bbc84d6e87582ebe7e1efa13c9fe387','abb941aa99c7a2af121aa18eb0b82aeac260c333b1c61ba05040b5fe85b297e5','07529969d260a5dc6151fc0fc9a30fbbe871744fe2336bacf626ef02634c2003','8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf','1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60'),
 'silk':('42c647b02b9801fc10167818309188c5e75f26cfd9c0fde6bc09735d272de31b','ee3f5b042d51b7f8a6529ee186f1093e62c166746c5782a9a2a10e071a01bc47','71dd3033dc8df7721ebdeb69788f049c3204fe6293514b9020016836e83fd721','b9def5a28e983da95a1721ff15e67d75dc3e4c8c7d47112afceecfd20b1df90f','032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8','a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def load(root,slug):
 src=root/('actual-'+slug+'-native-flower-inputs-v3-attempt1')
 pp=[src/'actual-native-flower-donor-and-actor-inputs-receipt.json',root/'actual-shared-anthesis-source-phase-attempt1'/(slug+'.json'),root/'actual-native-shared-anthesis-modifier-gates-attempt1'/(slug+'.json'),root/'actual-independent-shared-flower-field-replay-attempt1'/(slug+'.json')]
 assert tuple(sha(p)for p in pp)==PINS[slug][:4]
 R,P,G,D=map(read,pp)
 assert R['source_master_sha256']==P['source_master_sha256']==G['source_master_sha256']==D['source_master_sha256'] and R['source_author_sha256']==P['source_author_sha256']==G['source_author_sha256']==D['source_author_sha256']
 return src,pp,R,P,G,D
def build(root,slug):
 src,pp,R,P,G,D=load(root,slug);donors=[];points={}
 kpath=root/('shared_flower_anthesis_fields_v2.py'if slug=='jac'else'shared_flower_anthesis_fields_v3.py')
 assert sha(kpath)==D['exact_field_kernel_sha256'];K={};exec(compile(kpath.read_bytes(),kpath.name,'exec'),K)
 for r,f in zip(R['actual_six_original_native_donors'],D['actual_original_six_donor_fields_replayed']):
  var=r['variant'];assert var==f['variant'];p=src/r['path'];q=root/f['actual_source_shared_field_path'];assert sha(p)==r['sha256']==f['actual_native_donor_input_sha256'] and sha(q)==f['actual_source_shared_field_sha256']
  a,b=read(p),read(q);v=np.asarray(a['actual_vertices_xyz_float32_m'],dtype='f4');idx=np.asarray(b['actual_shared_sparse_compact_offset_indices'],dtype='i4');delta=np.zeros_like(v);g=np.zeros(len(v),dtype='i4')
  delta[idx]=np.asarray(b['actual_shared_sparse_compact_delta_xyz_float32_m'],dtype='f4');g[idx]=np.asarray(b['actual_shared_sparse_group_id'],dtype='i4')
  assert hd(v)==a['actual_native_source_position_sha256'] and hd(delta)==b['exact_full_point_compact_delta_sha256']
  if slug=='jac':
   tube,corolla,lobes,done,_=K['create_parser'](v,np.asarray(a['actual_native_corner_vertices'],dtype='i4'),np.asarray(a['actual_native_face_offsets'],dtype='i4'),np.asarray(a['actual_native_face_material_index'],dtype='i4'))
   tube(4,6,[4,4,4],'central stalk')
   for fl in range(14+var%4):
    tube(3,5,[4,4],'pedicel',fl);c=corolla(var,fl);lobes()
    for _ in range(4):tube(3,5,[5,5],'anther',fl)
    j=c['start'];assert len(delta[j:j+120])==120
    if np.any(delta[j:j+120]):g[j:j+120]=(fl+var+(fl//3)%2)%3
   done()
  start=np.asarray(b['actual_shared_group_begin'],dtype='f4')[g];end=np.asarray(b['actual_shared_group_end'],dtype='f4')[g]
  assert hd(start)==b['exact_full_point_open_begin_float32_sha256']and hd(end)==b['exact_full_point_open_end_float32_sha256']and np.all(end>start)and not np.any(delta[:6])
  donors.append(dict(variant=var,native_mesh_name=a['native_mesh_name'],actual_input_member=p.relative_to(root).as_posix(),actual_input_sha256=sha(p),actual_field_member=q.relative_to(root).as_posix(),actual_field_sha256=sha(q),actual_donor_geometry_position_sha256=a['actual_native_source_position_sha256'],actual_donor_mesh_points=len(v),actual_untouched_peduncle_root=True,exact_full_point_group_id=g.tolist(),exact_full_point_delta_sha256=hd(delta),exact_full_point_begin_sha256=hd(start),exact_full_point_end_sha256=hd(end)))
  points[var]=len(v)
 out=[];groups=collections.defaultdict(list);H=np.arange(1.,840.01,.5);allold=np.zeros(len(H),dtype='i4');alloldpts=np.zeros(len(H),dtype='i8');seen=set()
 for a,b in zip(P['actual_per_existing_flower_actor_opening_scalar_rows'],G['actual_existing_actor_modifier_enable_rows']):
  i=a['actor_ordinal'];assert i==b['actor_ordinal']==len(out) and a['actor']==b['actor'] and a['variant']==b['actual_existing_variant'] and a['exact_original_actor_native_action_sha256']==b['exact_unchanged_actor_source_action_sha256'] and a['actor'] not in seen;seen.add(a['actor'])
  phase=np.asarray(a['actual_native_candidate_one_scalar_linear_phase_knots'],dtype='f4');gate=np.asarray(b['new_native_modifier_enable_show_render_and_viewport_constant_keys'],dtype='f4')
  assert hd(phase)==a['actual_new_scalar_phase_xyz_key_sha256']==b['actual_exact_existing_source_phase_key_sha256'] and hd(gate)==b['actual_new_modifier_enable_key_sha256']
  active=gate[np.clip(np.searchsorted(gate[:,0],H,side='right')-1,0,len(gate)-1),1]>.5
  z=np.interp(H,phase[:,0],phase[:,1]);assert np.all(z[active]<1)and np.all((phase[:,1]>=0)&(phase[:,1]<=1))
  k=(a['variant'],hd(phase));groups[k].append((i,phase,active))
  allold+=active.astype('i4');alloldpts+=active.astype('i8')*points[a['variant']]
  out.append(dict(actor_ordinal=i,actor=a['actor'],owner_axis=a['owner_axis'],exact_original_actor_native_action_sha256=a['exact_original_actor_native_action_sha256'],exact_original_owner_native_action_sha256=a['exact_source_owner_action_sha256'],variant=a['variant'],phase_sha256=hd(phase),new_modifier_gate_keys=gate.tolist(),gate_sha256=hd(gate)))
 assert len(out)==len(P['actual_per_existing_flower_actor_opening_scalar_rows'])==len(G['actual_existing_actor_modifier_enable_rows'])==R['actual_native_existing_flower_actor_count']
 assert int(allold.max())==G['actual_source_max_concurrent_potentially_active_old_visible_modifier_count'] and int(alloldpts.max())==G['actual_source_max_concurrent_potentially_active_modifier_mesh_point_count']
 cs=[];allco=np.zeros(len(H),dtype='i4');pts=np.zeros(len(H),dtype='i8');union_actor=np.zeros(len(H),dtype='i4')
 for k,L in sorted(groups.items()):
  var,ps=k;phase=L[0][1];assert all(np.array_equal(x[1],phase) for x in L)
  who=[x[0]for x in L];active=np.logical_or.reduce([x[2]for x in L]);assert np.any(active)
  id0=len(cs);name=('Jac'if slug=='jac'else'Albizia')+' anthesis source cohort %03d'%id0
  for i in who:
   assert 'prototype' not in out[i] and out[i]['variant']==var and out[i]['phase_sha256']==ps
   out[i]['prototype']=name
  allco+=active.astype('i4');pts+=active.astype('i8')*points[var]
  union_actor+=sum((x[2].astype('i4')for x in L),start=np.zeros(len(H),dtype='i4'))
  cs.append(dict(prototype=name,variant=var,exact_phase_knots=phase.tolist(),phase_sha256=ps,actual_original_actor_members=who,actual_union_active_half_dates=int(active.sum())))
 assert np.array_equal(union_actor,allold) and np.all(pts<=alloldpts) and all('prototype'in r for r in out)
 m=int(np.argmax(pts));k=int(np.argmax(allco));pinned=PINS[slug]
 return dict(scope='Actual original native flower/owner keys, actual all six physical donor fields and independently replayed source phase; exact shared cohort instances plan. Old actors, original six base mesh geometries and identity transforms retained, no per-actor evaluated mesh copies required by design. Native helper isolation, dependency graph instance reuse, actual native memory and optical output NOT tested. Future structural edits require exact new source binding.',species_slug=slug,source_master_sha256=R['source_master_sha256'],source_author_sha256=R['source_author_sha256'],expected_exact_native_parent_sha256=pinned[4],expected_parent_author_sha256=pinned[5],expected_exact_required_stock_receipt_sha256=pinned[6],exact_input_members=[dict(path=x.relative_to(root).as_posix(),sha256=sha(x))for x in pp],actual_actual_original_actor_count=len(out),actual_unique_original_donor_mesh_count=len(donors),actual_distinct_phase_donor_cohort_count=len(cs),actual_distinct_phase_timing_count=len({x['phase_sha256']for x in cs}),actual_source_all_half_dates=H.tolist(),actual_exact_actor_gate_and_phase_cohort_replay_half_pose_count=int(len(out)*len(H)),actual_per_actor_deform_points_upper_bound=int(alloldpts.max()),actual_shared_active_prototype_point_count_upper_bound=int(pts[m]),actual_shared_active_prototype_point_count_peak_frame=float(H[m]),actual_shared_active_prototype_count_peak=int(allco[k]),actual_shared_active_prototype_count_peak_frame=float(H[k]),actual_preall_members_all_cohort_mesh_points=sum(points[x['variant']]for x in cs),actual_active_prototype_points_over_old_actor_bound=float(pts[m]/alloldpts.max()),actual_original_actor_to_prototype_exact_once=True,actual_original_actor_gates_exact_at_all_half_dates=True,actual_original_source_mature_phase_no_modifier_all=True,actual_source_protected_prior_visible_dates=P['actual_protected_prior_visible_flower_source_dates'],actual_original_donor_field_plans=donors,actual_shared_prototypes=cs,actual_original_actor_bindings=out)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PINS
 print(json.dumps(build(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
