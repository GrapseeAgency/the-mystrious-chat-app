"""Future stock guarded one donor pilot ONLY, no save/render. Uses
actual original native preflight AND actual source contact proof;
cannot use source recipe forecast. Adds seven shared relative corrective
shape keys driven by the old same Key datablock's exact existing fold
value, no per-actor geometry copy. Checks actual old actor shape and old
world pose before/after at actual source fold times. Same original
source scene/actors/owner/clock/action and existing old targets kept.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
import bpy
M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
KERNEL='a3f2c4fe78e6829c2902273471588fea25002accd0a404e27ef18c56ba957023'
PRE='3e1dbe0309119d8e27919b1850190467d878c1d731ffe5a90435e644b476d5e4'
ACTUAL='e55fb6204e18f660d54dc57b0f61c9035c05ff99f8b7356c5e6145079d346771'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def old_fc(q,r):
 ac=q.animation_data.action;assert ac.name==r['actual_original_native_key_action_name']and len(ac.fcurves)==1
 fc=ac.fcurves[0];assert fc.data_path==r['actual_original_fold_native_curve_path']and fc.extrapolation==r['actual_original_fold_native_curve_extrapolation']and fc.array_index==0
 ks=fc.keyframe_points;rows=[dict(co=list(k.co),handle_left=list(k.handle_left),handle_right=list(k.handle_right),interpolation=k.interpolation,handle_left_type=k.handle_left_type,handle_right_type=k.handle_right_type,easing=k.easing,amplitude=k.amplitude,back=k.back,period=k.period)for k in ks]
 assert rows==r['actual_old_fold_native_curve_keys_handles_modes']
 vv=np.array([fc.evaluate(x)for x in r['actual_original_native_fold_curve_exact_half_dates']],dtype='f4');assert hd(vv)==r['actual_original_native_fold_curve_values_sha256']
 return fc
def frame(S,t):
 a=int(np.floor(t));S.frame_set(a,subframe=float(t-a));bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def actor_pose(o,DG):
 e=o.evaluated_get(DG);m=e.to_mesh(preserve_all_data_layers=False,depsgraph=DG)
 try:return cols(m.vertices,'co',3),np.asarray(e.matrix_world,dtype='f8')
 finally:e.to_mesh_clear()
def main():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==6
 study,pre,pre_sha,proof,proof_sha,out=args;study,pre,proof,out=map(Path,(study,pre,proof,out));orig=Path(bpy.data.filepath);ap=orig.with_suffix('.author.json')
 assert sha(orig)==M and sha(ap)==A and sha(proof)==proof_sha and sha(study/'replay_actual_stock_silk_focal_arc_source_v1.py')==ACTUAL
 rr=pre/'actual-old-silk-native-leaf-fold-inputs-receipt.json';assert sha(rr)==pre_sha;R=read(rr);d=next(z for z in R['actual_five_all_native_donor_members']if z['variant']==3);data=pre/d['path'];assert sha(data)==d['sha256'];r=read(data);z=read(proof)
 assert R['exact_actual_preflight_script_sha256']==PRE and z['source_master_sha256']==M and z['source_author_sha256']==A and z['exact_actual_stock_old_leaf_preflight_receipt_sha256']==pre_sha and z['exact_actual_stock_native_old_donor_member_sha256']==sha(data)
 assert z['actual_final_native_input_sampled_new_contact_count']==0 and z['actual_candidate_original_root_points_and_unchanged_groups_exact']and z['actual_source_no_new_native_save_or_render']and z['actual_candidate_corrected_blades_count']>0
 assert R['actual_all_five_original_adult_donor_keys_byte_equal_prior']and R['actual_native_no_save_no_render']and not out.exists()and out.parent.is_dir()
 k=study/'actual_source_nyctinasty_rotational_correction_kernel_v2.py';assert sha(k)==KERNEL;K={};exec(compile(k.read_bytes(),k.name,'exec'),K)
 m=bpy.data.meshes[r['native_mesh_name']];Q=m.shape_keys;B,T=Q.key_blocks[0],Q.key_blocks[1];assert Q.use_relative and T.relative_key==B and len(Q.key_blocks)==2 and not Q.animation_data.drivers
 b=cols(B.data,'co',3);q=cols(T.data,'co',3);assert hd(b)==r['actual_original_basis_sha256']==z['actual_original_native_old_basis_sha256'] and hd(q)==r['actual_original_target_sha256']==z['actual_original_native_old_fold_target_sha256']and np.array_equal(cols(m.vertices,'co',3),b)
 fc=old_fc(Q,r);S=bpy.context.scene;entry=float(S.frame_current)+float(S.frame_subframe)
 assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24) and not bpy.data.libraries
 G,C,rows,err=K['field'](b,q,r['actual_native_source_pinna_pairs'],r['actual_native_source_pinnule_pairs'],r['actual_native_source_recipe_broadening_scale_xyz']);grp=np.empty(len(b),dtype='i4')
 for i,(n,c,*_)in enumerate(G):grp[n:n+c]=i
 w=np.zeros(len(G))
 for x in z['actual_candidate_selected_donor03_group_weight_rows']:
  i=x['group'];assert G[i][2]=='blade'and x['actual_arc_weight']in (0.,.25,.5,1.);w[i]=x['actual_arc_weight']
 assert int(np.count_nonzero(w))==z['actual_candidate_corrected_blades_count']
 fixed=np.array([j for n,c,typ,*_ in G for j in (range(n,n+c)if typ!='blade'else (n,))],dtype='i4');assert len(fixed)>len(rows) and np.array_equal(b[fixed],q[fixed])
 d=np.array([(b.astype('f8')+C[j]*w[grp,None]).astype('f4')for j in range(K['NSTEP']+1)])
 assert [hd(d[j])for j in range(1,K['NSTEP'])]==z['actual_exact_new_native_float32_corrective_shape_target_sha256']
 scene_names={o.name for o in S.objects};old_actor_names=sorted(o.name for o in S.objects if o.type=='MESH'and o.data==m)
 assert old_actor_names==r['actual_original_mesh_actor_names']
 candidates=[bpy.data.objects[n]for n in old_actor_names if not n.startswith('Leaf morphology template')];assert candidates
 template=bpy.data.objects['Leaf morphology template 03'];assert template.data==m
 H=np.array(r['actual_original_native_fold_curve_exact_half_dates']);vals=np.array(r['actual_original_native_fold_curve_exact_half_date_values'])
 t0=float(H[np.argmin(abs(vals-.50))]);dates=sorted({534.,t0,583.});assert len(dates)==3 and abs(fc.evaluate(t0)-.5)<.1
 originals={};chosen=[]
 for t in dates:
  dg=frame(S,t);visible=[o for o in candidates if not o.hide_render and not o.hide_viewport and o.parent and not o.parent.hide_render and not o.parent.hide_viewport and float(o.scale.length)>0.01]
  assert visible; o=visible[0];v,world=actor_pose(o,dg);a0=float(fc.evaluate(t));expect=b.astype('f8')+(q.astype('f8')-b)*a0
  assert np.max(abs(v-expect))<=4.e-7
  originals[t]=(o.name,world,hd(v));chosen.append(o.name)
 # New shared actual corrective keys have no alteration to the old
 # native action. Each reads precisely the existing fold property's
 # value, not source time, not a fake phase or another clock. If stock
 # dependency evaluation rejects same-ID driver, this pilot must fail.
 for j in range(1,K['NSTEP']):
  name='Living leaflet arc interpolation correction %02d'%j
  assert name not in Q.key_blocks;v=template.shape_key_add(name=name,from_mix=False);v.relative_key=B;v.slider_min=0.;v.slider_max=1.;v.value=0.;v.data.foreach_set('co',d[j].reshape(-1));assert hd(cols(v.data,'co',3))==hd(d[j])
  h=v.driver_add('value');dr=h.driver;dr.type='SCRIPTED';a=dr.variables.new();a.name='fold';a.type='SINGLE_PROP';a.targets[0].id_type='KEY';a.targets[0].id=Q;a.targets[0].data_path=T.path_from_id('value');dr.expression=K['driver_expression'](j)
  assert dr.is_simple_expression and dr.expression==K['driver_expression'](j)and a.targets[0].id==Q
 assert len(Q.key_blocks)==9 and len(Q.animation_data.drivers)==7 and old_fc(Q,r)==fc
 rows=[]
 for t in dates:
  dg=frame(S,t);nm,world0,oldsha=originals[t];o=bpy.data.objects[nm];v,world=actor_pose(o,dg);a0=float(fc.evaluate(t));ind=a0*8.;j=min(7,int(ind));h=ind-j
  delta0=d[j].astype('f8')-b;delta1=d[j+1].astype('f8')-b
  expect=b.astype('f8')+(q.astype('f8')-b)*a0+(delta0*(1.-h)+delta1*h)
  eps=float(np.max(abs(v-expect)));assert eps<=4.e-7 and np.max(abs(world-world0))<=2.e-7
  assert np.array_equal(v[fixed],b[fixed])
  if a0==0:assert np.array_equal(v,b)
  assert all(abs(Q.key_blocks['Living leaflet arc interpolation correction %02d'%s].value-max(0.,1.-abs(a0*8.-s)))<2.e-6 for s in range(1,8))
  rows.append(dict(actual_existing_actor=nm,actual_source_frame=t,actual_existing_native_fold_value=a0,actual_old_native_local_mesh_sha256=oldsha,actual_new_local_mesh_sha256=hd(v),actual_native_expected_max_local_error_m=eps,actual_existing_actor_matrix_world_exact_tolerance=True))
 frame(S,entry);assert set(o.name for o in S.objects)==scene_names and sorted(o.name for o in S.objects if o.type=='MESH' and o.data==m)==old_actor_names and old_fc(Q,r)==fc
 assert hd(cols(B.data,'co',3))==hd(b)and hd(cols(T.data,'co',3))==hd(q)and np.array_equal(cols(m.vertices,'co',3),b)and sha(orig)==M and sha(ap)==A
 v=dict(scope='Actual native one existing shared Silk adult donor03 corrective shape driver/evaluated old actor pilot only, no save/render. Same source fold clock and donor/keys/actors, no new geometry actor. Full donor/scene/optical acceptance not claimed.',source_master_sha256=M,source_author_sha256=A,exact_actual_stock_old_preflight_sha256=pre_sha,exact_actual_native_input_contact_proof_sha256=proof_sha,actual_7_native_corrective_shape_keys_created_in_memory=True,actual_old_native_fold_action_and_targets_exact=True,actual_old_source_scene_and_actor_mesh_pointer_inventory_exact=True,actual_native_evaluated_selected_source_poses=rows,actual_native_pilot_no_save_no_render=True)
 with out.open('x',encoding='utf-8')as f:json.dump(v,f,ensure_ascii=False,indent=2)
if __name__=='__main__':main()
