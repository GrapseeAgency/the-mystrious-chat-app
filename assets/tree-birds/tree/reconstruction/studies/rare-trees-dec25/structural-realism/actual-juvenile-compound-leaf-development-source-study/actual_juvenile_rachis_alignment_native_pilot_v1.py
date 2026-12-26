"""Future root-authorized stock Blender native in-memory pilot of exact
positive young central rachis correction. Changes only two existing
shared young donor coordinate arrays and exact matching old Silk key
target middle rings. No new donor, new object, camera, action, modifier,
save, render or launch. Exact prior live parent supplied by root.
Independent actual local evaluation of one real visible original
actor from EACH of the two original variants plus actual bearing wood.
"""
import bpy,numpy as np,hashlib,json,sys
from pathlib import Path
PIN={
 'jac':('8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','5ad26d2abcbb6b21e3e202803c1e45d590c9f158e1ba83a948dd498ffee259bf','26342d524c06d9cf2c435b4ead13e4a32786f04e43399d6bf0dc286bd2e15f14','b5d1ba2847b76b887792f45b5424fe8ae659cf1bfb6309688da0b796dbdb4733'),
 'silk':('032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','fdc8830b7262833dbf7f34763dfa2663256f5947b524ec9ddbe791b62e336109','9a4b26a3f6c930efdb5b195d80903bcf4a93300a1b89a285c1af431e7361d165','f819c86a1690f16ca4a756f52512bd2f469aab92e4b16b393008827b74e6ad59')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def main():
 argv=sys.argv[sys.argv.index('--')+1:];assert len(argv)==2 and argv[1]in PIN;base=Path(argv[0]);sp=argv[1];folder=base/'structural-realism/actual-juvenile-compound-leaf-development-source-study';M,I,P,R=PIN[sp];assert sha(bpy.data.filepath)==M
 ip=folder/('actual-native-young-compound-inputs-attempt1/jac.json'if sp=='jac'else'actual-native-young-compound-inputs-v2-attempt1/silk.json');pp=folder/'actual-young-central-rachis-living-node-alignment-attempt1'/(sp+'.json');rp=folder/'independent-juvenile-rachis-node-alignment-attempt1'/(sp+'.json');assert (sha(ip),sha(pp),sha(rp))==(I,P,R)
 raw=read(ip);plan=read(pp);proof=read(rp);assert plan['exact_old_juvenile_source_input_sha256']==I and proof['exact_original_source_input_sha256']==I and proof['exact_positive_candidate_source_sha256']==P
 # Reuse independently reviewed source-connected exact original native
 # coordinate/action helpers; no invocation of prior main.
 src=folder/'actual_young_leaf_native_focal_pilot_v1.py';assert sha(src)=='82c04267d907dace95ae3d458197c2825b2a8d87fd69ab11a3993371d2414c42';text=src.read_text();assert text.count('\ndef main():')==1;Q={};exec(compile(text.split('\ndef main():')[0],src.name,'exec'),Q)
 fp=folder/'native_actual_young_leaf_development_field_v1.py';assert sha(fp)=='3ff558af35fc52a45ddf14589196ecf49d5e5feb49d63c92bf98abed51fedc92';N={};exec(compile(fp.read_bytes(),fp.name,'exec'),N)
 kp=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(kp)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K)
 actors=raw['actual_exact_original_young_leaf_actor_inputs'];owners={w['axis']:w for w in raw['actual_exact_original_young_leaf_owner_inputs']};assert len(actors)==51
 def all_actor_identity():
  ids={}
  for w in actors:
   o=bpy.data.objects[w['name']];r=owners[w['axis']];assert o.parent.name==r['native_actor']
   assert Q['actual_action'](o,N)==w['actual_original_actor_action_sha256']and Q['actual_action'](o.parent,N)==w['actual_original_owner_action_sha256']==r['action_sha256']
   ids[o.name]=(o.as_pointer(),o.parent.as_pointer(),o.data.as_pointer(),o.animation_data.action.as_pointer(),o.parent.animation_data.action.as_pointer())
  return ids
 ids=all_actor_identity();scene=bpy.context.scene;camera=scene.camera.as_pointer();objects=len(bpy.data.objects);meshes=len(bpy.data.meshes)
 assert len(plan['actual_source_donor_rows'])==2 and all(w['actual_source_candidate_pass']for w in plan['actual_source_donor_rows'])
 state=[];sample=[]
 for var,(d,c,r)in enumerate(zip(raw['actual_native_original_young_donors'],plan['actual_source_donor_rows'],proof['actual_native_local_field_independent_rows'])):
  assert var==d['variant']==c['variant']==r['variant'];m=bpy.data.meshes[d['native_donor_name']];old=N['check_old'](m,d);delta=np.zeros_like(old);delta[5:15]=np.asarray(c['actual_candidate_exact_middle_ring_offset_float32_m'],dtype='f4');new=old+delta
  assert hd(delta)==c['actual_candidate_full_point_offset_sha256']==r['actual_exact_middle_ring_delta_sha256']and hd(new)==c['actual_candidate_new_position_sha256']
  ks=[];action=None
  if m.shape_keys:
   action=Q['actual_action'](m.shape_keys,N)
   for k,src0,new0 in zip(m.shape_keys.key_blocks,d['actual_native_shape_key_targets'],r['actual_existing_native_shape_key_target_rows']):
    a=N['cols'](k.data,'co',3);assert hd(a)==src0['sha256']==new0['actual_old_position_sha256'];b=a+delta;assert hd(b)==new0['actual_new_position_sha256'];ks.append((k,a,b))
  state.append((m,old,new,ks,action,d))
  # Real old actor existing actual local-scale/gate/owner inputs, choose
  # actual visible young mid-growth date closest to f30. No fake frame.
  dates=np.arange(1.,325.01,.5);choices=[]
  for w in actors:
   if w['variant']!=var:continue
   ow=owners[w['axis']];g=Q['scalar'](w['actual_native_gate_keys'],dates,True)&Q['scalar'](ow['gate_keys'],dates,True)&(Q['scalar'](ow['scale_keys'],dates)>0.)&(np.max([Q['scalar'](a,dates)for a in w['actual_native_scale_xyz_keys']],axis=0)>.08)
   if np.any(g):
    for t in dates[g]:choices.append((abs(t-30.),w['name'],float(t)))
  assert choices;_,name,t=min(choices);o=bpy.data.objects[name];dg=Q['update'](scene,t);v,l,f,w=Q['native_local'](o,dg,N);assert np.array_equal(v,old)and hd(l)==d['actual_corners_sha256']and hd(f)==d['actual_face_offsets_sha256']
  sample.append((o,t,v,l,f,w,var))
 # Mutate these two original shared mesh datablocks only, in memory.
 for m,old,new,ks,action,d in state:
  m.vertices.foreach_set('co',new.reshape(-1))
  for k,a,b in ks:k.data.foreach_set('co',b.reshape(-1))
  m.update();assert np.array_equal(N['cols'](m.vertices,'co',3),new)
  for k,a,b in ks:assert np.array_equal(N['cols'](k.data,'co',3),b) and np.array_equal(b[:5],a[:5])and np.array_equal(b[15:],a[15:])
  if m.shape_keys:assert Q['actual_action'](m.shape_keys,N)==action
  assert np.array_equal(new[:5],old[:5])and np.array_equal(new[15:],old[15:])
 result=[]
 for o,t,old,l,f,w,var in sample:
  dg=Q['update'](scene,t);v,l2,f2,w2=Q['native_local'](o,dg,N);new=state[var][2];assert np.array_equal(v,new)and np.array_equal(l,l2)and np.array_equal(f,f2)and np.array_equal(w,w2)
  p=Q['bearing_proof'](old,v,l,f,w,o.parent,dg,N,K)
  result.append(dict(actual_native_original_actor=o.name,actual_native_young_visible_source_frame=t,variant=var,actual_original_native_evaluated_positions_sha256=hd(old),actual_corrected_native_evaluated_positions_sha256=hd(v),actual_exact_source_candidate_position_sha256=hd(new),actual_original_mesh_topology_and_actor_world_matrix_exact=True,actual_original_first_tip_all_pinna_points_exact=True,actual_local_bearing_contact_proof=p))
 assert all_actor_identity()==ids and scene.camera.as_pointer()==camera and len(bpy.data.objects)==objects and len(bpy.data.meshes)==meshes and sha(bpy.data.filepath)==M
 print(json.dumps(dict(scope='Actual stock native in-memory exact shared juvenile rachis candidate, both original donor variants, all 51 existing actor/owner/action identities and one genuine visible original actor per variant. No file saved or render; own bearing wood only, no whole canopy/native appearance claim.',species_slug=sp,exact_existing_source_master_sha256=M,exact_source_candidate_sha256=P,exact_independent_source_sha256=R,actual_original_all_actor_owner_mesh_action_identities_exact=True,actual_original_shared_mesh_count=len(state),actual_changed_coordinate_count_per_shared_donor=10,actual_native_focal_pose_rows=result),ensure_ascii=False,separators=(',',':')),flush=True)
main()
