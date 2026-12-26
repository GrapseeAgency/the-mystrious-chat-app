"""Future sole native read-only input capture. No save, no render, no
new shape key. Exact existing adult native mesh basis/target hashes and
full old key action curve; all five verified adult donors. No daily
clock is invented. Root grants actual guarded stock lane only separately.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
import bpy
M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
ST='a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4'
AUD='ff3053915bf8321f041b0faec70c125d88f453cf61fb8f19980b89d86184f0cc'
RING='de1684148db92ccb26b8ac7b7767765764a996f3bf69963860e8ed42c974e51f'
KERNEL='a3f2c4fe78e6829c2902273471588fea25002accd0a404e27ef18c56ba957023'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def read(p):return json.loads(Path(p).read_text())
def write(p,d):
 assert p.parent.is_dir()and not p.exists()and not p.is_symlink()
 with p.open('x',encoding='utf-8')as f:json.dump(d,f,ensure_ascii=False,separators=(',',':'))
def main():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==3
 root,stock,out=map(Path,args)
 P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json')
 prior=root.resolve().parent/'actual-mature-organ-wood-seat-study'
 audit=prior/'actual-native-leaf-pinna-selective-seat-v3-attempt2/silk-actual-leaf-pinna-seat-candidate.json'
 shape=prior/'actual-leaf-pinna-source-recipe-seat-forecast-v2-attempt1/silk-source-recipe-seat-forecast.json'
 k=root/'actual_source_nyctinasty_rotational_correction_kernel_v2.py'
 assert tuple(sha(p)for p in (P,ap,stock,audit,shape,k))==(M,A,ST,AUD,RING,KERNEL)
 assert not out.exists()and out.parent.is_dir()and not out.is_symlink()
 a=read(audit);s=read(shape);assert a['source_master_sha256']==M and a['source_author_sha256']==A and len(a['actual_source_donor_root_seat_rows'])==5
 K={};exec(compile(k.read_bytes(),k.name,'exec'),K)
 S=bpy.context.scene;assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and not bpy.data.libraries
 H=np.arange(1.,840.01,.5);rows=[]
 out.mkdir()
 for r in a['actual_source_donor_root_seat_rows']:
  nm=r['donor'];v=int(nm.rsplit(' ',1)[1]);m=bpy.data.meshes[nm];o=bpy.data.objects['Leaf morphology template %02d'%v];assert o.data==m
  assert m.shape_keys and m.shape_keys.use_relative and len(m.shape_keys.key_blocks)==2
  Q=m.shape_keys;B,T=Q.key_blocks[0],Q.key_blocks[1]
  assert B.name=='Daylit expanded pairs'and T.name=='Nyctinasty illustration • app clock not wired' and T.relative_key==B and Q.reference_key==B
  assert not Q.animation_data.drivers and len(Q.animation_data.nla_tracks)==0 and Q.animation_data.action
  old=r['actual_existing_native_shape_key_target_payloads'];assert [x['name']for x in old]==[B.name,T.name]
  b=cols(B.data,'co',3);t=cols(T.data,'co',3);assert np.array_equal(cols(m.vertices,'co',3),b)and hd(b)==r['actual_original_position_float32_sha256']==old[0]['original_position_float32_sha256']and hd(t)==old[1]['original_position_float32_sha256']
  f=next(x for x in s['source_recipe_pinna_rows']if x['donor']==nm);pc,nc=f['source_original_pinna_pairs'],f['source_original_leaflet_pairs_per_pinna'];scale=np.array([1.23,1.16,1.]);assert abs(scale[1]-f['source_native_y_scale_recovered_from_actual_root_ring'])<5.e-7
  assert len(b)==r['actual_native_vertex_count'] and len(m.polygons)==r['actual_native_face_count']
  G,C,fit,eps=K['field'](b,t,pc,nc,scale);assert len(fit)==4*pc*nc
  loops=cols(m.loops,'vertex_index',1,'i4').ravel();off=np.r_[cols(m.polygons,'loop_start',1,'i4').ravel(),len(m.loops)].astype('i4')
  polys=[loops[off[i]:off[i+1]].tolist()for i in range(len(off)-1)]
  ac=Q.animation_data.action;assert len(ac.fcurves)==1;fc=ac.fcurves[0];assert fc.data_path==T.path_from_id('value') and fc.array_index==0 and not fc.mute and len(fc.modifiers)==0
  ks=fc.keyframe_points;co=cols(ks,'co',2);hl=cols(ks,'handle_left',2);hr=cols(ks,'handle_right',2)
  assert np.all(np.diff(co[:,0])>0.) and set(co[:,0])=={1.,553.,574.,583.,601.,840.}
  assert np.array_equal(co[:,1],np.asarray([0.,0.,.70,.82,0.,0.],dtype='f4'))
  values=np.array([fc.evaluate(float(t0))for t0 in H],dtype='f4');assert float(values.min())>=0. and float(values.max())<=1. and values[2*(534-1)]==0. and values[2*(738-1)]==0.
  objs=sorted(x.name for x in S.objects if x.type=='MESH' and x.data==m)
  knotrows=[dict(co=co[i].tolist(),handle_left=hl[i].tolist(),handle_right=hr[i].tolist(),interpolation=key.interpolation,handle_left_type=key.handle_left_type,handle_right_type=key.handle_right_type,easing=key.easing,amplitude=key.amplitude,back=key.back,period=key.period)for i,key in enumerate(ks)]
  payload=dict(scope='Actual original native adult Silk shared mesh and both old fold targets; original fold FC source complete, no new shape key/clock, no old scene change.',source_master_sha256=M,source_author_sha256=A,variant=v,native_mesh_name=nm,actual_original_mesh_actor_names=objs,actual_original_basis_xyz_float32_m=b.tolist(),actual_original_fold_xyz_float32_m=t.tolist(),actual_original_basis_sha256=hd(b),actual_original_target_sha256=hd(t),actual_original_face_lists=polys,actual_old_loop_corner_sha256=hd(loops),actual_old_face_offset_sha256=hd(off),actual_native_source_pinna_pairs=pc,actual_native_source_pinnule_pairs=nc,actual_native_source_recipe_broadening_scale_xyz=scale.tolist(),actual_all_existing_original_leaflet_fold_target_rotation_fit_max_m=eps,actual_original_native_key_action_name=ac.name,actual_original_native_key_data_name=Q.name,actual_original_fold_native_curve_path=fc.data_path,actual_original_fold_native_curve_extrapolation=fc.extrapolation,actual_old_fold_native_curve_keys_handles_modes=knotrows,actual_original_native_fold_curve_exact_half_dates=[float(z)for z in H],actual_original_native_fold_curve_exact_half_date_values=values.tolist(),actual_original_native_fold_curve_values_sha256=hd(values))
  fpath=out/('donor-%02d-native-source.json'%v);write(fpath,payload);rows.append(dict(variant=v,path=fpath.name,sha256=sha(fpath),bytes=fpath.stat().st_size,actual_original_basis_sha256=hd(b),actual_original_target_sha256=hd(t),actual_real_source_mesh_actor_count=len(objs),actual_existing_original_leaflet_endpoint_rotation_fit_max_abs_m=eps))
 assert sha(P)==M and sha(ap)==A and sha(stock)==ST and len(rows)==5
 write(out/'actual-old-silk-native-leaf-fold-inputs-receipt.json',dict(scope='Actual existing five adult native Silk donor old expanded and folded key bytes, old native fold clock/curve, source actor references and topology. Read-only no save/render. Future actual source contact proof and native artifact author separate; no younger donor claim.',source_master_sha256=M,source_author_sha256=A,exact_stock_receipt_sha256=ST,exact_prior_actual_donor_receipt_sha256=AUD,exact_prior_actual_root_recipe_receipt_sha256=RING,exact_source_field_kernel_sha256=KERNEL,exact_actual_preflight_script_sha256=sha(Path(__file__)),actual_all_five_original_adult_donor_keys_byte_equal_prior=True,actual_five_all_native_donor_members=rows,actual_native_no_save_no_render=True))
if __name__=='__main__':main()
