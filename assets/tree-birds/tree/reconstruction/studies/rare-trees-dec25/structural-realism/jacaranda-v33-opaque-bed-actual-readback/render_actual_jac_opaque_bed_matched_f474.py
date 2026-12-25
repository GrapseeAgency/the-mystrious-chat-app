"""Actual one matched f474 opaque-ground native still, only after the exact
independent stock reopen. Same old V33 full plant, fixed actual camera,
geometry, render settings and source clock. One added earth annulus plus
its already-authored material, one temporary camera; no source save.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Matrix,Vector
M='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f'
A='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf'
OLD='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369'
OLDA='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f'
FIXED='f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981'
GEOM='13a41cf554db126f2afe303d4c9cd22bf99995946dfc112f5a9df5d21f9080c3'
RECEIPT='b8e4fd7b904fa97fe2b8a9a44b9b149fd4c2c2b1024c37339b2151c14937e11c'
RAW='1f2f5674fc4efbb157194f5a93b8d8fa90c211cabf57ba8c26b2388bebe1d43a'
STRICT='e2f264b07d759879b7d35b8471214d429811fcb5efcc3c87b3fc3e0ef440190b'
STRICTPROOF='113917586775456a9d4c19e31a46ea7b5735d62e557d7a6471e092eeece7bb7b'
KEYS='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'
BEDPROOF='b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4'
KERNEL='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
AUTHORHELPER='05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b'
REOPENHELPER='8f561849a9b86e2237310c6999b867d43959de07ede51d9c31f93b7cdeb4a86f'
BED='Jacaranda V2 • seamless planted bed'
ANN='Jacaranda V33 • separate opaque exterior loam annulus'
MAT='Jacaranda V33 • local opaque mineral loam continuation'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(c,p,w):
 a=np.empty(len(c)*w,dtype='f4');c.foreach_get(p,a);return a.reshape(-1,w)
def at(a,t):
 u=float(t)*(len(a)-1);i=min(len(a)-2,int(u));return a[i]*(1-u+i)+a[i+1]*(u-i)
def sample(d,v,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j==len(d):return v[-1].astype('f8')
 u=(f-d[j-1])/float(d[j]-d[j-1]);return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
def own_scale(o,f):
 a=o.animation_data.action;r=[a.fcurves.find('scale',index=i)for i in range(3)]
 if not any(r):return 1.
 assert all(r);v=[x.evaluate(float(f))for x in r];assert min(v)>=0. and max(v)-min(v)<1.e-6
 return float(v[0])
def source_gate(o,f):
 a=o.animation_data.action;v=a.fcurves.find('hide_viewport',index=0);r=a.fcurves.find('hide_render',index=0)
 assert v and r and not v.mute and not r.mute
 h=v.evaluate(float(f))>=.5;assert h==(r.evaluate(float(f))>=.5)
 return h
def local_scale(o,f):
 a=o.animation_data.action;cs=[a.fcurves.find('scale',index=i)for i in range(3)];assert all(cs)
 x=[q.evaluate(float(f))for q in cs];assert min(x)>=0.
 return float(max(x))

args=sys.argv[sys.argv.index('--')+1:];assert len(args)==13
old_arg,old_author_arg,plan_arg,geom_arg,receipt_arg,strict_arg,strictproof_arg,keys_arg,reopen_arg,reopen_sha,q_arg,k_arg,out_arg=args
assert len(reopen_sha)==64 and all(c in '0123456789abcdef'for c in reopen_sha)
old=Path(old_arg);old_author=Path(old_author_arg);plan=Path(plan_arg);baseline_geom=Path(geom_arg);baseline_receipt=Path(receipt_arg);baseline_strict=Path(strict_arg);baseline_strictproof=Path(strictproof_arg)
archive=Path(keys_arg);reopen=Path(reopen_arg);qp=Path(q_arg);kp=Path(k_arg);out=Path(out_arg)
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json')
for pp,h in [(P,M),(AP,A),(old,OLD),(old_author,OLDA),(plan,FIXED),(baseline_geom,GEOM),(baseline_receipt,RECEIPT),(baseline_strict,STRICT),(baseline_strictproof,STRICTPROOF),(archive,KEYS),(reopen,reopen_sha),(qp,BEDPROOF),(kp,KERNEL)]:assert sha(pp)==h,pp.name
au=read(AP);prev=read(old_author);cam=read(plan);before=read(baseline_geom);br=read(baseline_receipt);bs=read(baseline_strictproof);r=read(reopen);bedq=read(qp)
assert au['sha256']==M and au['nbytes']==P.stat().st_size and 'Provisional'in au['status']
assert r['native_master_sha256']==M and r['native_author_sha256']==A and r['exact_previous_master_sha256']==OLD and r['exact_previous_fixed_camera_plan_sha256']==FIXED and r['exact_ground_pure_source_proof_sha256']==BEDPROOF
assert r['actual_native_scene_objects']==9915 and r['actual_native_wood_absolute_payload_count']==31427 and sum(r['actual_native_actor_counts'].values())==9894 and r['actual_no_source_save_and_no_render']
rg=r['actual_native_ground_geometry_and_material_proof']
assert len(rg['actual_f474_nine_forward_evaluated_triangle_bvh_hits'])==9 and rg['actual_original_ground_mesh_and_key_payload_hashes_exact']and rg['actual_annulus_mesh_and_both_native_seams_exact']
assert bs['strict_png_sha256']==STRICT and bs['actual_native_receipt_sha256']==RECEIPT and bs['actual_native_geometry_sha256']==GEOM and bs['original_raw_png_sha256']==RAW
assert br['native_source_sha256']==OLD and br['actual_fixed_profile_plan_sha256']==FIXED and br['native_source_frame']==474 and br['actual_geometry_receipt_sha256']==GEOM
assert br['dimensions']==[360,612]and br['samples']==16 and br['native_seed']==579 and br['native_denoising']=='OPENIMAGEDENOISE'and not br['motion_blur']and not br['adaptive_sampling']and not br['film_transparent']
assert cam['native_source_sha256']==OLD and cam['actual_common_whole_plant_bbox_with_margin']and not cam['common_wider_camera_review_required']
for key in ('stable_axis_history','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','life_camera_rows','supported_juvenile_emergence_revision','gradual_dry_leaf_decline_revision','first_displayed_reproductive_crop_revision'):assert au[key]==prev[key]
D=bpy.data;S=bpy.context.scene;initial_cam=S.camera;names=set(o.name for o in S.objects);ptr={o.name:o.data.as_pointer()if o.data else None for o in S.objects}
assert not D.libraries and len(names)==9915 and S.camera.name==au['full_profile_camera']and(S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert initial_cam.name==cam['fixed_camera']['original_native_profile_camera'] and cam['source_dates']==[451,462,474]
assert D.objects[BED].material_slots[0].material.name==D.objects[ANN].material_slots[0].material.name==MAT
assert out.is_dir()and not out.is_symlink()
f=474;stem='v33-opaque-bed-f0474';png=out/(stem+'.png');receipt=out/(stem+'.json');geometry=out/(stem+'-source-geometry.json')
assert not any(p.exists()or p.is_symlink()for p in(png,receipt,geometry))
S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
W=au['stable_axis_history'];nodes={w['id']:D.objects[w['native_object']]for w in W};assert len(nodes)==802
rings={};owners={};counts={k:0 for k in('wood','leaf','bloom','fruit')};hidden={k:0 for k in counts};zeros={k:0 for k in counts};maxlocal=maxgap=maxseat=maxmatrix=0.
with np.load(archive,allow_pickle=False)as z:
 for i,w in enumerate(W):
  o=nodes[i];s=own_scale(o,f);hide=source_gate(o,f);owners[i]=(s,hide)
  if hide:assert s==0.;hidden['wood']+=1;continue
  e=o.evaluated_get(dg);assert not e.hide_render and not e.hide_viewport
  d=z['axis_%04d_dates'%i];r=z['axis_%04d_rings'%i];n,k=r.shape[1:3]
  assert len(e.data.vertices)==n*k
  a=cols(e.data.vertices,'co',3).reshape(n,k,3).astype('f8');exp=sample(d,r,f)
  err=float(np.max(np.abs(a-exp)));assert err<2.e-6;maxlocal=max(maxlocal,err)
  mw=np.asarray(e.matrix_world,dtype='f8');world=a@mw[:3,:3].T+mw[:3,3];c=world.mean(1);rad=np.sqrt(np.mean(np.sum((world-c[:,None,:])**2,axis=2),axis=1))
  rings[i]=(c,rad,e)
  if np.max(np.linalg.norm(mw[:3,:3],axis=0))<1.e-10:zeros['wood']+=1;continue
  counts['wood']+=1
  if i:
   par=w['parent'];assert par in rings
   pc,pr,_=rings[par];seat=at(pc,w['parent_station']);margin=float(at(pr,w['parent_station']))
   gap=max(0.,float(np.linalg.norm(c[0]-seat))-margin);assert gap<.0015;maxgap=max(gap,maxgap)
for kind,key in [('leaf','leaf_anchor_witnesses'),('bloom','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
 for w in au[key]:
  i=w['axis'];o=D.objects[w['name']];p=nodes[i]
  assert o.parent==p and o.parent_type=='OBJECT'and np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
  assert not o.modifiers and not o.constraints
  g,ph=owners[i];h=source_gate(o,f);s=local_scale(o,f)
  if h:assert g*s<1.e-10;hidden[kind]+=1;continue
  assert not ph and i in rings
  e=o.evaluated_get(dg);assert not e.hide_render and not e.hide_viewport
  mw=np.asarray(e.matrix_world,dtype='f8')
  if np.max(np.linalg.norm(mw[:3,:3],axis=0))<1.e-10:assert g*s<1.e-10;zeros[kind]+=1;continue
  counts[kind]+=1
  c,_,pe=rings[i];expected=at(c,w['station'])
  err=float(np.linalg.norm(mw[:3,3]-expected));assert err<1.e-4;maxseat=max(maxseat,err)
  er=float(np.max(np.abs(mw-np.asarray(pe.matrix_world@e.matrix_basis,dtype='f8'))));assert er<3.e-6;maxmatrix=max(maxmatrix,er)
assert sum(counts.values())+sum(hidden.values())+sum(zeros.values())==9894
planned=cam['actual_native_bbox_visibility_witnesses'][str(f)]
assert {k:v for k,v in counts.items()if v}==planned['actual_native_nonzero_visible_actor_counts']
assert sum(hidden.values())==planned['actual_hidden_gate_count']
leaf_ids={D.objects[x['name']].data.as_pointer()for x in au['leaf_anchor_witnesses']}
assert len(leaf_ids)==7 and all(not D.objects[x['name']].data.shape_keys for x in au['leaf_anchor_witnesses'])

# Independently recompute all prior native f474 tracked geometry/gate
# witness values using the same reviewed source checks. Same count, exact
# matrices, and old float residuals; no geometry alteration or omission.
values=dict(actual_tracked_source_actors=9894,actual_visible_nonzero_source_counts=counts,actual_hidden_true_zero_source_counts=hidden,actual_visible_zero_size_counts=zeros,actual_native_local_ring_max_residual_m=maxlocal,actual_native_supported_parent_max_gap_m=maxgap,actual_native_visible_organ_seat_max_residual_m=maxseat,actual_native_visible_organ_parent_matrix_max_residual=maxmatrix,actual_native_shared_leaf_donor_count=7,actual_full_source_plan_gate_counts_reproduced=True)
for k,v in values.items():assert v==before[k],(k,v,before[k])
# Re-check the exact rendered-date mesh and shading in current memory.
# Load only reviewed helper definitions, never the previous native main.
from mathutils.bvhtree import BVHTree
base=P.parent.parent.parent;study=base/'structural-realism/jacaranda-v33-opaque-continued-bed-study'
ah=study/'author_jac_v33_opaque_continued_bed_study_rna_v2.py'
rh=base/'structural-realism/jacaranda-v33-opaque-bed-actual-readback/verify_actual_jac_opaque_bed_stock.py'
assert sha(ah)==AUTHORHELPER and sha(rh)==REOPENHELPER
ns={'__name__':'exact_opaque_bed_native_readback_definitions'};exec(compile(rh.read_bytes(),rh.name,'exec'),ns)
H=ns['prelude'](ah,AUTHORHELPER,"\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==3")
K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K)
ground=ns['ground'](S,D,au,bedq,K,H,cam);assert ground==rg
g=dict(scope='Actual matching same-source f474 geometry/owner/gate proof. Exact old visible tree preserved; present new local opaque bed and one exterior annulus. Not a photo or whole-life optical acceptance.',native_source_sha256=M,previous_source_sha256=OLD,actual_native_source_frame=f,old_geometry_receipt_sha256=GEOM,actual_fixed_profile_plan_sha256=FIXED,actual_source_actors=9915,actual_previous_source_actors=9914,actual_one_added_opaque_annulus=True,actual_all_original_f474_tree_values_exact=values,actual_ground_proof=ground)
with geometry.open('x',encoding='utf-8')as q:q.write(json.dumps(g,ensure_ascii=False,indent=2)+'\n')
# The old matched scene was frozen at actual native f451; use exactly the
# same fixed orthographic pose and same render configuration at f474.
q=cam['fixed_camera'];name='Temporary Jac exact V33 opaque bed matched fixed whole profile'
assert name not in D.objects and name not in D.cameras
cd=D.cameras.new(name);cd.type='ORTHO';cd.ortho_scale=q['ortho_scale_m'];cd.shift_x=q['shift_x'];cd.shift_y=q['shift_y']
cd.clip_start=q['clip_start_m'];cd.clip_end=q['clip_end_m'];cd.sensor_fit=q['sensor_fit'];cd.sensor_width=q['sensor_width'];cd.sensor_height=q['sensor_height'];cd.dof.use_dof=False
ob=D.objects.new(name,cd);S.collection.objects.link(ob);ob.matrix_world=Matrix(q['matrix_world']);S.camera=ob
S.render.resolution_x=360;S.render.resolution_y=612;S.render.resolution_percentage=100
bpy.context.view_layer.update()
assert np.max(np.abs(np.asarray(ob.matrix_world,dtype='f8')-np.asarray(q['matrix_world'],dtype='f8')))<2.e-6
assert [list(x)for x in ob.matrix_world]==br['actual_render_camera_matrix']and float(cd.ortho_scale)==br['actual_render_camera_ortho_scale_m']
assert set(o.name for o in S.objects)-{name}==names and len(S.objects)==9916
assert all((D.objects[k].data.as_pointer()if D.objects[k].data else None)==v for k,v in ptr.items())
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=16;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
S.render.use_motion_blur=False;S.render.film_transparent=False
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
S.render.filepath=str(png);S.render.use_file_extension=True
bpy.ops.render.render(write_still=True)
assert png.is_file()and png.stat().st_size>0 and sha(P)==M and sha(AP)==A and sha(old)==OLD and sha(old_author)==OLDA and len(S.objects)==9916
r=dict(scope='Actual native one matched f474 opaque-bed study still only. Provisional specimen, no film or photo claim.',native_source_sha256=M,native_author_sha256=A,previous_native_source_sha256=OLD,previous_native_author_sha256=OLDA,actual_current_native_stock_reopen_sha256=reopen_sha,actual_previous_fixed_profile_plan_sha256=FIXED,actual_prior_render_receipt_sha256=RECEIPT,actual_prior_raw_png_sha256=RAW,actual_prior_strict_png_sha256=STRICT,actual_prior_strict_proof_sha256=STRICTPROOF,actual_prior_geometry_sha256=GEOM,native_source_frame=f,actual_geometry_receipt_sha256=sha(geometry),raw_native_png_sha256=sha(png),dimensions=[360,612],samples=16,native_denoising='OPENIMAGEDENOISE',native_seed=579,adaptive_sampling=False,motion_blur=False,film_transparent=False,same_fixed_camera_and_render_config_for_both_source_versions=True,actual_render_camera_matrix=[list(x)for x in ob.matrix_world],actual_render_camera_ortho_scale_m=float(cd.ortho_scale),stock_blender=bpy.app.version_string,source_objects_retained=9915,previous_source_objects=9914,one_new_opaque_annulus=True,source_actor_omissions=0,source_mesh_or_actor_assignments_changed_during_render=False,source_scene_saved=False,only_temporary_camera_and_render_settings_changed=True)
with receipt.open('x',encoding='utf-8')as q:q.write(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('EXACT JAC V33 OPAQUE BED MATCHED F474 NATIVE STILL',sha(receipt),flush=True)
