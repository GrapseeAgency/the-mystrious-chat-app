"""One actual exact current Jacaranda V3.2 native whole-tree fixed-profile still.
Requires an actual three-date V3.2 camera-plan pass and both actual stock
receipts. Full 9,914 source actors retained; temporary render camera only.
Native source geometry/parents checked before rendering. No source save."""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Matrix,Vector
M='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
A='5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b'
I='3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658'
LH='cd0df2c940ade0633dda5f7792d4edbf5a86349a95d0d5da6f776f63ec388cc6'
CH='4a86fb0b1866e85d19eea55b2ccbb54216043e4c3a64a253a2ce03327387144e'
KEYS='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'
PLAN_SOURCE='5d38d54242ce37b6f233713a71ae6b9cdbc541ae52aafffc3536218e7e91e420'
SLICES={'first-decline':[451,462,474],'second-decline':[702,726,774],'first-crop':[510,594,774]}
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
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==6
shot,fram,plan_arg,plan_sha,keys_arg,out_arg=args;f=int(fram);assert shot in SLICES and f in SLICES[shot]
plan=Path(plan_arg);archive=Path(keys_arg);out=Path(out_arg)
assert sha(plan)==plan_sha and sha(archive)==KEYS and out.is_dir()and not out.is_symlink()
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I
au=read(AP);proof=read(IP);cam=read(plan)
assert au['sha256']==M and au['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in au['status']
assert proof['clean_master_sha256']==M and proof['author_receipt_sha256']==A and proof['actual_private_browser_path_count']==0
assert cam['shot']==shot and cam['native_source_sha256']==M and cam['actual_author_receipt_sha256']==A and cam['actual_neutral_identity_sha256']==I
assert cam['actual_stock_leaf_wood_sha256']==LH and cam['actual_stock_crop_sha256']==CH and cam['exact_original_fixed_camera_helper_sha256']==PLAN_SOURCE
assert cam['source_dates']==SLICES[shot]and cam['actual_common_whole_plant_bbox_with_margin']and cam['no_original_native_scene_camera_modified_or_saved']
for phase,d in [('leaf-wood',LH),('crop',CH)]:
 p=P.parent/('independent-stock-v32-'+phase+'-attempt1')/('native-v32-'+phase+'-reopen.json')
 assert sha(p)==d;r=read(p)
 assert r['phase']==phase and r['native_master_sha256']==M and r['native_author_sha256']==A and r['neutral_identity_sha256']==I
 if phase=='leaf-wood':assert r['actual_existing_parent_aware_v33_forecast_input_exact']
 else:assert r['actual_native_capsule_pairs']==160 and r['all_new_current_crop_actions_match_actual_pure_source_audit']
D=bpy.data;S=bpy.context.scene;initial_cam=S.camera;names=set(o.name for o in S.objects);ptr={o.name:o.data.as_pointer()if o.data else None for o in S.objects}
assert not D.libraries and len(names)==9914 and S.camera.name==au['full_profile_camera']and(S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
stem='%s-f%04d'%(shot,f);png=out/(stem+'.png');receipt=out/(stem+'.json');geometry=out/(stem+'-source-geometry.json')
assert not any(p.exists()or p.is_symlink()for p in (png,receipt,geometry))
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
g=dict(scope='Actual exact current native stock source geometry/owner and full actor gate proof at one rendered source date. No physical pollination or photoreal claim.',native_source_sha256=M,actual_native_source_frame=f,actual_fixed_profile_plan_sha256=plan_sha,actual_source_actors=9914,actual_tracked_source_actors=9894,actual_visible_nonzero_source_counts=counts,actual_hidden_true_zero_source_counts=hidden,actual_visible_zero_size_counts=zeros,actual_native_local_ring_max_residual_m=maxlocal,actual_native_supported_parent_max_gap_m=maxgap,actual_native_visible_organ_seat_max_residual_m=maxseat,actual_native_visible_organ_parent_matrix_max_residual=maxmatrix,actual_native_shared_leaf_donor_count=7,actual_full_source_plan_gate_counts_reproduced=True)
with geometry.open('x',encoding='utf-8')as q:q.write(json.dumps(g,ensure_ascii=False,indent=2)+'\n')
# Temporary fixed camera only. All original objects, mesh/material assignments
# and native actions remain; original full source lighting and world retained.
q=cam['fixed_camera'];name='Temporary Jac actual V3.2 fixed whole profile'
assert name not in D.objects and name not in D.cameras
cd=D.cameras.new(name);cd.type='ORTHO';cd.ortho_scale=q['ortho_scale_m'];cd.shift_x=q['shift_x'];cd.shift_y=q['shift_y']
cd.clip_start=q['clip_start_m'];cd.clip_end=q['clip_end_m'];cd.sensor_fit=q['sensor_fit'];cd.sensor_width=q['sensor_width'];cd.sensor_height=q['sensor_height'];cd.dof.use_dof=False
ob=D.objects.new(name,cd);S.collection.objects.link(ob);ob.matrix_world=Matrix(q['matrix_world']);S.camera=ob
S.render.resolution_x=360;S.render.resolution_y=612;S.render.resolution_percentage=100
bpy.context.view_layer.update()
assert np.max(np.abs(np.asarray(ob.matrix_world,dtype='f8')-np.asarray(q['matrix_world'],dtype='f8')))<2.e-6
assert set(o.name for o in S.objects)-{name}==names and len(S.objects)==9915
assert all((D.objects[k].data.as_pointer()if D.objects[k].data else None)==v for k,v in ptr.items())
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=16;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
S.render.filepath=str(png);S.render.use_file_extension=True
bpy.ops.render.render(write_still=True)
assert png.is_file()and png.stat().st_size>0
assert sha(P)==M and sha(AP)==A and sha(IP)==I and len(S.objects)==9915
r=dict(scope='One actual exact current V3.2 native fixed portrait source frame; not interpolated or simulated film, provisional specimen only.',native_source_sha256=M,native_author_sha256=A,neutral_identity_sha256=I,source_stock_leaf_wood_sha256=LH,source_stock_crop_sha256=CH,shot=shot,native_source_frame=f,actual_fixed_profile_plan_sha256=plan_sha,actual_geometry_receipt_sha256=sha(geometry),raw_native_png_sha256=sha(png),dimensions=[360,612],samples=16,native_denoising='OPENIMAGEDENOISE',source_objects_retained=9914,source_mesh_or_actor_assignments_changed=False,source_actor_omissions=0,source_scene_saved=False,only_temporary_camera_and_render_settings_changed=True)
with receipt.open('x',encoding='utf-8')as q:q.write(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('EXACT JAC V3.2 ACTUAL FIXED PROFILE NATIVE STILL',shot,f,sha(receipt),flush=True)
