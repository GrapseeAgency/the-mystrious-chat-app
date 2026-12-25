"""One exact current provisional Jac V3.1 actual matched major-fork/root local native still.
Require actual camera-only ray gate, exact independent support receipts, direct
actual frame source pose/owner/mesh proof. No source mesh replacement/culling,
camera save or source overwrite. Future local shot only, not a lifecycle film.
"""
from pathlib import Path
import bpy,hashlib,json,struct,sys
import numpy as np
from mathutils import Matrix,Vector,Euler
from mathutils.bvhtree import BVHTree
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def h(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def write(p,x):
 with p.open('x')as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def cols(c,p,n):
 x=np.empty(len(c)*n,dtype='f4');c.foreach_get(p,x);return x.reshape(-1,n)
def fc(o,path,i):
 assert o.animation_data and o.animation_data.action
 return o.animation_data.action.fcurves.find(path,index=i)
def gate(o,f):
 r=fc(o,'hide_render',0);v=fc(o,'hide_viewport',0);assert r and v and not r.mute and not v.mute
 x=(r.evaluate(float(f))>=.5,v.evaluate(float(f))>=.5);assert x[0]==x[1],(f,o.name)
 return x
def channel(o,p,i,f,d):
 c=fc(o,p,i)
 if c is None:return float(d)
 assert not c.mute and c.is_valid and c.driver is None
 return float(c.evaluate(float(f)))
def local(o,f):
 a=[channel(o,'location',j,f,o.location[j])for j in range(3)]
 b=[channel(o,'rotation_euler',j,f,o.rotation_euler[j])for j in range(3)]
 c=[channel(o,'scale',j,f,o.scale[j])for j in range(3)]
 assert np.isfinite(a+b+c).all()
 return Matrix.Translation(Vector(a))@Euler(b,'XYZ').to_matrix().to_4x4()@Matrix.Diagonal((*c,1.))
def sample(d,v,f):
 k=int(np.searchsorted(d,f,side='right'))
 if k==0:return v[0].astype('f8')
 if k==len(d):return v[-1].astype('f8')
 a=(f-d[k-1])/float(d[k]-d[k-1]);return v[k-1].astype('f8')*(1-a)+v[k].astype('f8')*a
def at(x,t):
 u=t*(len(x)-1);j=min(len(x)-2,int(u));return x[j]*(1-(u-j))+x[j+1]*(u-j)
def image_header(p):
 with p.open('rb')as f:b=f.read(29)
 assert b[:8]==bytes.fromhex('89504e470d0a1a0a')and b[12:16]==b'IHDR'and b[24]==8 and b[25]==2
 return list(struct.unpack('>II',b[16:24]))
MASTER='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb'
AUTHOR='f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e'
IDENTITY='3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb'
RECIPE='35bb3618ff67414ee7f360b8ef86c33091c00d2e18e4c8d7bcc401a98e860d7b'
CURVES='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'
OLD='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'
FORK_AUDIT='fa13d72c8d22f5a8c05a85b1a9ad9b02dee30b72a0868c9c398b0c94ca14c8c4'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
STOCK={'keys':'558b30fe96707106ce4e7ed448a3c42edd592dfbe5973a4ca0ff2bebdf0cef04','young':'9356ff6c2fc4864a70c858db860ede7e6172399b42662119bc62cdc12ff75932','emergence':'a9cfa7f7f712b44c8127719d2ee353b9a4eeb562556b42db7081d03335990bde','season':'6c55cf7603c9bc79021be485f017a2647e2eff02a0e5e0e212233e35d4d1926d'}
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==6
shot,frame0,plan0,plan_sha,arrays0,out0=args
f=int(frame0);plan=Path(plan0);arrays=Path(arrays0);out=Path(out0)
assert shot in ('root-overview','root-bark','major-union-matched')and f in ((510,774)if shot=='major-union-matched'else (510,))
assert sha(plan)==plan_sha and sha(arrays)==OLD and out.is_dir()and not out.is_symlink()
q=read(plan);assert q['shot_id']==shot and f in q['source_frames']
assert q['source_frames']==([510,774]if shot=='major-union-matched'else [510])
assert q['source_master_sha256']==MASTER and q['author_receipt_sha256']==AUTHOR and q['neutral_identity_sha256']==IDENTITY and q['actual_mature_fork_source_audit_sha256']==FORK_AUDIT
assert q['required_independent_reopen_receipts']==STOCK
if shot=='major-union-matched':
 assert q['child_axis_id']==7 and q['parent_axis_id']==0 and q['occlusion_review_required']is False
else:assert q['actual_geometry_detail']['occlusion_review_required']is False
camplan=q['camera'];matrix=np.asarray(camplan['matrix_world'],dtype='f8')
assert matrix.shape==(4,4)and np.isfinite(matrix).all()and camplan['resolution']==[768,768]and camplan['dof']is False
assert camplan['ortho_scale_m']>0 and 0<camplan['clip_start_m']<camplan['clip_end_m']
master=Path(bpy.data.filepath);author=master.with_suffix('.author.json');ident=master.parent/'neutral-factory-ui-identity-proof.json'
assert sha(master)==MASTER and sha(author)==AUTHOR and sha(ident)==IDENTITY
A=read(author);v=A['supported_juvenile_emergence_revision']
assert A['species']=='Jacaranda cuspidifolia Mart.'and 'Provisional'in A['status']and v['actual_adult_float32_exact_matrix_rows']==29682
assert v['exact_pure_precompute_receipt_sha256']==RECIPE and v['exact_transform_archive_sha256']==CURVES and v['maximum_actual_adult_world_matrix_difference']==0.
receipt={}
for phase,dig in STOCK.items():
 p=master.parent/('independent-stock-v31-'+phase+'-attempt1')/('native-v31-'+phase+'-reopen.json');assert sha(p)==dig
 r=read(p);assert r['phase']==phase and r['native_master_sha256']==MASTER and r['native_author_sha256']==AUTHOR and r['neutral_identity_sha256']==IDENTITY
 assert r['native_wood_axes']==802 and r['actual_native_organ_parents']==9092 and r['original_absolute_wood_key_count']==31427
 assert r['exact_pure_recipe_sha256']==RECIPE and r['exact_transform_archive_sha256']==CURVES
 receipt[phase]=r
assert receipt['keys']['actual_all_31427_reopened_stored_wood_key_payloads_byte_equal']
oldpose=receipt['season']['actual_reopened_native_pose_checks'][str(f)]
S=bpy.context.scene;D=bpy.data;assert len(S.objects)==9914 and not D.libraries
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==A['full_profile_camera']
assert S.render.use_motion_blur is False and S.render.pixel_aspect_x==S.render.pixel_aspect_y==1.
assert bpy.app.version_string=='4.3.2'and sha(Path(bpy.app.binary_path).resolve())==BINARY
S.frame_set(f);bpy.context.view_layer.update()
original=S.camera;original_matrix=[list(x)for x in original.matrix_world];original_scale=original.data.ortho_scale
W=A['stable_axis_history'];nodes={i:D.objects[w['native_object']]for i,w in enumerate(W)};assert len(nodes)==802
orgs={w['name']:(kind,w,D.objects[w['name']])for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]for w in A[key]}
assert len(orgs)==9092
leafs=[o for kind,w,o in orgs.values()if kind=='leaf'];assert len(leafs)==6128
assert len({o.data.as_pointer()for o in leafs})==7 and all(o.data.shape_keys is None and not o.modifiers and not o.constraints for o in leafs)
for i,o in nodes.items():assert o.parent is None and not o.modifiers and not o.constraints
for kind,w,o in orgs.values():assert o.parent==nodes[w['axis']] and o.parent_type=='OBJECT' and not o.modifiers and not o.constraints
tracked=list(nodes.values())+[o for k,w,o in orgs.values()];assert len(tracked)==9894
for o in tracked:
 assert o.rotation_mode=='XYZ' and np.array_equal(np.asarray(o.delta_location),[0.,0.,0.])and np.array_equal(np.asarray(o.delta_scale),[1.,1.,1.])
 assert np.array_equal(np.asarray(o.delta_rotation_euler),[0.,0.,0.])and np.array_equal(np.asarray(o.delta_rotation_quaternion),[1.,0.,0.,0.])
 assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
locals={o.name:local(o,f)for o in tracked};authored={}
for o in tracked:
 m=locals[o.name]
 if o.parent is not None:m=locals[o.parent.name]@o.matrix_parent_inverse@m
 authored[o.name]=(np.asarray(m,dtype='f8'),gate(o,f))
g=bpy.context.evaluated_depsgraph_get();depth={};visible={};world_rows={};hidden_wood=hidden_org=visible_zero=orgcount=0
max_local=max_matrix=max_gap=max_org=org_matrix=0.
with np.load(arrays,allow_pickle=False)as z:
 for i,o in nodes.items():
  w=W[i];depth[i]=0 if i==0 else depth[w['parent']]+1
  expected,hidden=authored[o.name]
  if hidden[0]:
   assert hidden[1]and np.max(np.abs(expected[:3,:3]))<1.e-10;hidden_wood+=1
   world_rows[o.name]=['hidden_true_zero_authored',expected.tolist()]
   continue
  e=o.evaluated_get(g);assert not e.hide_render and not e.hide_viewport
  n=13 if depth[i]<=2 else 9;k=11 if depth[i]<=1 else 7
  r=cols(e.data.vertices,'co',3).reshape(n,k,3).astype('f8')
  localerr=float(np.max(np.abs(r-sample(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i],f))));max_local=max(max_local,localerr);assert localerr<4.e-5
  m=np.asarray(e.matrix_world,dtype='f8');err=float(np.max(np.abs(m-expected)));max_matrix=max(max_matrix,err);assert err<3.e-6 and float(np.max(np.abs(m-np.eye(4))))<3.e-6
  world=r@m[:3,:3].T+m[:3,3];c=world.mean(axis=1);rr=np.sqrt(np.mean(np.sum((world-c[:,None,:])**2,axis=2),axis=1))
  visible[i]=(c,rr,world);world_rows[o.name]=['visible_actual_native',m.tolist()]
for i,(c,rr,r)in visible.items():
 if not i:continue
 p=W[i]['parent'];assert p in visible
 pc,pr,_=visible[p];t=0. if 'root toe'in nodes[i].name else W[i]['parent_station']
 max_gap=max(max_gap,max(0.,float(np.linalg.norm(c[0]-at(pc,t)))-float(at(pr,t))))
for kind,w,o in orgs.values():
 expected,hidden=authored[o.name]
 if hidden[0]:
  assert hidden[1]and np.max(np.abs(expected[:3,:3]))<1.e-10;hidden_org+=1
  world_rows[o.name]=['hidden_true_zero_authored',expected.tolist()]
  continue
 e=o.evaluated_get(g);assert not e.hide_render and not e.hide_viewport
 m=np.asarray(e.matrix_world,dtype='f8');err=float(np.max(np.abs(m-expected)));org_matrix=max(org_matrix,err);assert err<3.e-6
 world_rows[o.name]=['visible_actual_native',m.tolist()]
 if np.max(np.linalg.norm(m[:3,:3],axis=0))<=1.e-10:visible_zero+=1;continue
 i=w['axis'];assert i in visible
 c,_,_=visible[i];max_org=max(max_org,float(np.linalg.norm(m[:3,3]-at(c,w['station']))));orgcount+=1
assert max_gap<.001 and max_org<5.e-5
assert hidden_wood+len(visible)==802 and hidden_org+visible_zero+orgcount==9092
assert [len(visible),hidden_wood,hidden_org,visible_zero,orgcount]==[oldpose[k]for k in ('visible_wood_axes','actual_hidden_wood_zero_size_source_fcurve_count','actual_hidden_organ_zero_size_source_fcurve_count','actual_visible_zero_size_organ_count','actual_nonzero_organ_world_support_count')]
rootproof=None
if f==510:
 b=D.objects['Jacaranda V2 • seamless planted bed'];e=b.evaluated_get(g);tree=BVHTree.FromObject(b,g);inv=e.matrix_world.inverted()
 def soil(x):
  p=inv@Vector((float(x[0]),float(x[1]),3.));d=(inv.to_3x3()@Vector((0,0,-1))).normalized();hit,_,_,_=tree.ray_cast(p,d,10.)
  assert hit is not None;return float((e.matrix_world@hit).z)
 center=visible[0][0][0];toes=[]
 for i,o in nodes.items():
  if 'root toe'not in o.name:continue
  r=visible[i][2];top=r[np.arange(len(r)),np.argmax(r[:,:,2],axis=1)];clear=[float(x[2])-soil(x)for x in top]
  toes.append(dict(axis=i,midroot_top_clearance_m=max(clear[2:-3]),distal_top_clearance_m=clear[-1]))
 rootproof=dict(foot_center_burial_m=soil(center)-center[2],actual_root_toes=toes)
 oldroot=oldpose['actual_native_root_soil'];assert len(toes)==6
 assert abs(rootproof['foot_center_burial_m']-oldroot['foot_center_burial_m'])<1.e-6
 for a,b in zip(toes,oldroot['actual_root_toes']):
  assert a['axis']==b['axis']and all(abs(a[k]-b[k])<1.e-6 for k in ('midroot_top_clearance_m','distal_top_clearance_m'))
def actor_inventory():
 return {o.name:(o.type,o.data.as_pointer()if o.data else None,o.data.name if o.data else None,o.parent.name if o.parent else None,tuple(m.material.name if m.material else None for m in o.material_slots),o.animation_data.action.name if o.animation_data and o.animation_data.action else None)for o in S.objects}
before=actor_inventory();assert len(before)==9914
geom=dict(scope='One exact current native Jac V3.1 matched close source integer pose. All 9914 source actors unchanged; all material/data/parent/action IDs retained, actual visible native transforms and genuine hidden FCurve zero-world-pose checks, seven existing immutable non-shape leaf donors retained (no geometry-sharing edit).',source_master_sha256=MASTER,actual_stage_season_receipt_sha256=STOCK['season'],frame=f,source_actor_count=9914,source_wood_axes=802,source_organs=9092,source_leaf_count=6128,actual_shared_leaf_mesh_count=7,source_actor_omissions=0,actual_visible_wood_axis_count=len(visible),actual_hidden_wood_zero=hidden_wood,actual_hidden_organ_zero=hidden_org,actual_visible_zero_size_organs=visible_zero,actual_nonzero_organs=orgcount,maximum_actual_native_local_ring_residual_m=max_local,maximum_actual_visible_native_wood_matrix_error=max_matrix,maximum_actual_visible_organ_matrix_error=org_matrix,maximum_actual_parent_gap_m=max_gap,maximum_actual_organ_seat_residual_m=max_org,actual_actor_world_pose_sha256=h(world_rows),actual_native_root_soil=rootproof,actual_stock_season_pose_counts_match=True,source_actors_unchanged_before_camera=True)
stem='%s-f%04d'%(shot,f);gp=out/(stem+'-exact-geometry.json');write(gp,geom)
name='Temporary Jac V3.1 exact '+shot
assert name not in D.objects and name not in D.cameras
cam=D.cameras.new(name);cam.type='ORTHO';cam.ortho_scale=camplan['ortho_scale_m'];cam.clip_start=camplan['clip_start_m'];cam.clip_end=camplan['clip_end_m'];cam.dof.use_dof=False
o=D.objects.new(name,cam);S.collection.objects.link(o);o.matrix_world=Matrix(camplan['matrix_world']);S.camera=o
bpy.context.view_layer.update();assert np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-matrix))<2.e-6
S.render.engine='CYCLES';S.render.resolution_x=768;S.render.resolution_y=768;S.render.resolution_percentage=100;S.cycles.device='CPU';S.cycles.samples=16;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=579
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
assert S.cycles.use_denoising and S.cycles.denoiser=='OPENIMAGEDENOISE'
png=out/(stem+'.png');side=out/(stem+'.json');assert not png.exists()and not side.exists()
print('EXACT JAC V3.1 MATCHED LOCAL SOURCE GEOMETRY',shot,f,sha(gp),flush=True)
S.render.filepath=str(png);bpy.ops.render.render(write_still=True)
assert image_header(png)==[768,768]and S.frame_current==f and S.camera==o
after=actor_inventory();assert len(after)==9915 and set(after)-set(before)=={name} and {k:after[k]for k in before}==before
assert original_matrix==[list(x)for x in original.matrix_world]and original_scale==original.data.ortho_scale
assert sha(master)==MASTER and sha(author)==AUTHOR and sha(ident)==IDENTITY and sha(plan)==plan_sha and sha(arrays)==OLD
r=dict(scope='Actual native current supported provisional Jacaranda V3.1 matched macro local diagnostic still; not a lifecycle film, current V3.2 or V3.3 scene, fused-junction or photo-species certification.',source_master_sha256=MASTER,source_author_sha256=AUTHOR,neutral_identity_sha256=IDENTITY,actual_stock_reopen_receipts=STOCK,shot_id=shot,native_source_frame=f,source_frame_series=q['source_frames'],actual_camera_plan_sha256=plan_sha,actual_geometry_receipt_sha256=sha(gp),camera_matrix=[list(x)for x in o.matrix_world],camera_ortho_scale_m=cam.ortho_scale,camera_clip=[cam.clip_start,cam.clip_end],native_source_objects_retained=9914,source_actor_omissions=0,source_mesh_or_actor_assignments_changed=False,source_scene_modified_or_saved=False,synthetic_interpolation=False,motion_blur=False,dimensions=[768,768],samples=16,seed=579,renderer='Cycles CPU',native_denoising='OPENIMAGEDENOISE',native_stock=bpy.app.version_string,official_binary_sha256=BINARY,raw_native_png_sha256=sha(png),raw_native_png_bytes=png.stat().st_size,raw_native_png_local_only=True)
write(side,r)
print('ACTUAL JAC V3.1 MATCHED MACRO NATIVE STILL',shot,f,sha(png),sha(side),flush=True)
