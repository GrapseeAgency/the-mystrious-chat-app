"""Native V4.2 exact close framing plan, no render or source save.
Root reviews actual independent receipts, then may assign a bounded camera-only slot.
A fixed world camera for each birth series is derived from actual evaluated rings
at every listed source date; source camera never changes during planning.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Vector,Matrix
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
MASTER='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
AUTHOR='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
IDENTITY='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
RECIPE='e6a4b0db2021fee9e9291816ffcadd5b3eeeb01eabaa6ef6eb9f77511e3648a2'
CURVES='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486'
SERIES={
 # First newly supported axis, prior premature birth328. Actual supported
 # hinge f336, parent begins f335. Later branch becomes physically legible.
 'birth-collar':dict(axis=181,parent=174,birth=336,dates=[335,336,339,342,345,348,350],minimum=.38),
 # Original largest interdate gap was 351.634mm on this branch at f350,
 # now zero-size attached hinge, then actual growing twig from older parent.
 'birth-established-parent':dict(axis=187,parent=174,birth=350,dates=[349,350,353,356,359,362],minimum=.28),
 # The original erroneous seed-era birth1 was an actual tiny floating twig.
 'birth-late-twig':dict(axis=299,parent=296,birth=401,dates=[400,401,404,407,410,413,421],minimum=.18)}
SHOTS={'root-overview':605,'root-bark':605,'major-union':738}
def check_receipts(hashes,required):
 P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json');idp=P.parent/'neutral-factory-ui-identity-proof.json'
 assert sha(P)==MASTER and sha(ap)==AUTHOR and sha(idp)==IDENTITY
 A=read(ap);v=A['supported_juvenile_emergence_revision']
 assert v['revision'].startswith('V4.2 Supported juvenile emergence')and v['exact_pure_precompute_receipt_sha256']==RECIPE and v['exact_transform_archive_sha256']==CURVES
 assert v['actual_adult_float32_exact_matrix_rows']==15549 and v['maximum_actual_adult_world_matrix_difference']==0.
 assert set(required)<=set(hashes)
 out={}
 for phase in required:
  p=P.parent/('independent-stock-v42-'+phase+'-attempt1')/('native-v42-'+phase+'-reopen.json')
  assert sha(p)==hashes[phase]
  r=read(p);assert r['phase']==phase and r['native_master_sha256']==MASTER and r['native_author_sha256']==AUTHOR
  assert r['neutral_identity_sha256']==IDENTITY and r['exact_pure_recipe_sha256']==RECIPE and r['exact_transform_archive_sha256']==CURVES
  assert r['native_wood_axes']==576 and r['actual_native_organ_parents']==4607 and r['original_absolute_wood_key_count']==22731
  if phase=='keys':assert r['actual_all_22731_reopened_stored_wood_key_payloads_byte_equal'] and r['actual_transform_action_knots']==51131
  else:
   for d in r['actual_reopened_native_pose_checks'].values():
    assert d['actual_supported_wood_max_gap_m']<.0015 and d['actual_organ_world_station_max_residual_m']<.0001
    assert d['actual_hidden_wood_zero_size_source_fcurve_count']+d['visible_wood_axes']==576
    assert d['actual_hidden_organ_zero_size_source_fcurve_count']+d['actual_visible_zero_size_organ_count']+d['actual_nonzero_organ_world_support_count']==4607
  out[phase]=hashes[phase]
 return A,out
def unit(v):
 v=Vector(v);assert v.length>1.e-8;return v.normalized()
def at(arr,t):
 u=float(np.clip(t,0,1))*(len(arr)-1);i=min(len(arr)-2,int(u))
 return arr[i]*(1-u+i)+arr[i+1]*(u-i)
def context(A):
 dep={};rows={}
 for w in A['stable_axis_history']:
  i=w['id'];dep[i]=0 if w['parent']is None else dep[w['parent']]+1;rows[i]=w
 return rows,dep
def gate(obj,frame):
 a=obj.animation_data.action
 r=a.fcurves.find('hide_render',index=0);v=a.fcurves.find('hide_viewport',index=0)
 assert r and v and not r.mute and not v.mute
 q=(r.evaluate(frame)>=.5,v.evaluate(frame)>=.5);assert q[0]==q[1];return q[0]
def actual_ring(row,depth,frame,g):
 obj=bpy.data.objects[row['native_object']]
 assert not gate(obj,frame)
 e=obj.evaluated_get(g);assert not e.hide_render and not e.hide_viewport
 n=13 if depth<=2 else 9;k=11 if depth<=1 else 7
 assert len(e.data.vertices)==n*k
 xyz=np.empty(n*k*3,dtype='f4');e.data.vertices.foreach_get('co',xyz)
 x=xyz.reshape(n,k,3).astype('f8');m=np.asarray(e.matrix_world,dtype='f8')
 r=x@m[:3,:3].T+m[:3,3];c=r.mean(axis=1);rad=np.sqrt(np.mean(np.sum((r-c[:,None,:])**2,axis=2),axis=1))
 return r,c,rad
def arc(c):return float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum())
def projected(points,target,d):
 q=(-d).to_track_quat('-Z','Y').inverted()
 v=[q@(Vector(x)-Vector(target))for x in points]
 return [min(x.x for x in v),max(x.x for x in v),min(x.y for x in v),max(x.y for x in v)]
def camera_state(points,target,d,minimum,margin=1.15):
 bounds=projected(points,target,d);scale=max(minimum,2*margin*max(abs(v)for v in bounds))
 assert all(abs(v)<=scale/2 for v in bounds)
 center=Vector(target);location=center+d*max(3.,scale*1.8)
 rot=(center-location).to_track_quat('-Z','Y')
 M=Matrix.Translation(location)@rot.to_matrix().to_4x4()
 return dict(matrix_world=[list(x)for x in M],target_m=list(center),camera_out_direction=list(d),ortho_scale_m=scale,
  projected_actual_witness_bounds_m=bounds,resolution=[768,768],clip_start_m=.001,clip_end_m=70.,dof=False)
def screen_test(S,g,d,test_rows,scale):
 # Actual native scene ray visibility of near-side sampled woody surfaces,
 # no source actor hides or removals. Test slightly within each target
 # ring so a ray on an exact triangle vertex does not produce a false miss.
 dist=max(3.,scale*1.8);samples=[];counts={}
 for name,arr,ring_indices in test_rows:
  c=arr.mean(axis=1)
  for j in ring_indices:
   rv=arr[j];vv=rv[int(np.argmax(rv@np.asarray(d,dtype='f8')))]
   aim=Vector(.92*vv+.08*c[j]);origin=aim+d*dist
   hit,loc,normal,index,obj,matrix=S.ray_cast(g,origin,-d,distance=dist+.02)
   seen=bool(hit and obj and obj.name==name)
   counts[name]=counts.get(name,0)+int(seen)
   samples.append(dict(expected_native_object=name,ring_index=j,first_hit_native_object=obj.name if hit and obj else None,expected_surface_visible=seen))
 return dict(visible_target_count=sum(counts.values()),visible_counts_by_actual_native_object=counts,all_tests=samples)
def close_rows(r,c,t):
 j=int(round(t*(len(c)-1)));lo=max(0,j-2);hi=min(len(c),j+3)
 return r[lo:hi].reshape(-1,3)
def derive_birth(A,recipe,prior_pins):
 S=bpy.context.scene;D=bpy.data;entry=S.frame_current;original_cam=S.camera
 W,dep=context(A);i=recipe['axis'];q=recipe['parent'];b=recipe['birth'];sw=W[i];pw=W[q]
 assert sw['id']==i and sw['parent']==q and sw['born']==b and b>pw['born']
 assert S.camera.name==A['full_profile_camera']
 station=float(sw['parent_station']);pname=pw['native_object'];cname=sw['native_object'];points=[];poses=[]
 final=None
 try:
  for f in recipe['dates']:
   S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
   p,pc,pr=actual_ring(pw,dep[q],f,g);seat=at(pc,station);radius=float(at(pr,station))
   points.extend(close_rows(p,pc,station).tolist())
   obj=D.objects[cname];hide=gate(obj,f)
   if f<b:
    assert hide
    # Actual source action says absent and physically zero-size, do not use
    # cached hidden object matrices as geometry at this frame.
    act=obj.animation_data.action
    s=[act.fcurves.find('scale',index=j).evaluate(f)for j in range(3)]
    assert np.max(np.abs(s))==0.
    poses.append(dict(source_frame=f,child_hidden_source_gate=True,child_source_uniform_scale=0.,actual_parent_axis_length_m=arc(pc),actual_parent_station_m=seat.tolist(),actual_parent_station_radius_m=radius))
    continue
   assert not hide
   child,cc,cr=actual_ring(sw,dep[i],f,g);gap=max(0.,float(np.linalg.norm(cc[0]-seat))-radius)
   extent=float(np.max(np.linalg.norm(child.reshape(-1,3)-cc[0],axis=1)))
   assert gap<.001
   if f==b:assert extent<1.e-9 and arc(cc)<1.e-9 and float(np.max(cr))<1.e-9
   points.extend(child.reshape(-1,3).tolist())
   poses.append(dict(source_frame=f,child_hidden_source_gate=False,actual_parent_axis_length_m=arc(pc),actual_parent_station_m=seat.tolist(),actual_parent_station_radius_m=radius,actual_child_first_ring_center_m=cc[0].tolist(),
    actual_child_axis_length_m=arc(cc),actual_child_max_ring_radius_m=float(np.max(cr)),actual_child_extent_m=extent,actual_parent_material_seat_gap_m=gap))
   if f==recipe['dates'][-1]:final=(p,pc,child,cc,g)
  assert final is not None
  p,pc,c,cc,g=final;points=np.asarray(points,dtype='f8');assert np.isfinite(points).all()
  target=(points.min(axis=0)+points.max(axis=0))*.5
  j=int(round(station*(len(pc)-1)));u=unit(pc[min(len(pc)-1,j+1)]-pc[max(0,j-1)])
  v=unit(cc[-1]-cc[0]);normal=u.cross(v)
  if normal.length<1.e-5:normal=u.cross(Vector((0.,0.,1.)))
  if normal.length<1.e-5:normal=u.cross(Vector((1.,0.,0.)))
  stem_ids=sorted({max(0,j-1),j,min(len(pc)-1,j+1)})
  child_ids=sorted({0,1,len(cc)//2,len(cc)-2})
  candidates=[]
  for d0 in (normal,-normal):
   d=unit(unit(d0)+Vector((0.,0.,.18)))
   state=camera_state(points,target,d,recipe['minimum'])
   tests=screen_test(S,g,d,[(pname,p,stem_ids),(cname,c,child_ids)],state['ortho_scale_m'])
   candidates.append((state,tests))
  # A matched camera is fitted once to all real poses, not zoomed per frame.
  def score(z):
   counts=z[1]['visible_counts_by_actual_native_object']
   return (int(counts.get(pname,0)>0 and counts.get(cname,0)>0),z[1]['visible_target_count'])
  state,tests=max(candidates,key=score)
  assert poses[-1]['actual_child_axis_length_m']>.02
  return dict(view='fixed-world supported branch birth',source_master_sha256=MASTER,author_receipt_sha256=AUTHOR,neutral_identity_sha256=IDENTITY,
   required_independent_reopen_receipts=prior_pins,corrected_native_transform_receipt_sha256=RECIPE,source_frames=recipe['dates'],
   camera=state,child_axis_id=i,parent_axis_id=q,unchanged_parent_material_station=station,actual_native_poses=poses,
   final_frame_scene_ray_visibility_tests=tests,all_tested_sides=[z[1]for z in candidates],
   occlusion_review_required=score((state,tests))[0]==0,
   scope='True fixed world orthographic camera fits the actual native branch and supporting-ring witness extents over all sampled dates. Native scene ray checks at final pose are a framing/readability witness only, not final optical/photoreal acceptance. No per-frame zoom, source camera change, saved scene, or hidden-scene tricks.')
 finally:
  S.frame_set(entry);bpy.context.view_layer.update();assert S.camera==original_cam
def derive_adult(A,shot,prior_pins):
 S=bpy.context.scene;D=bpy.data;entry=S.frame_current;original=S.camera
 assert shot in SHOTS and S.camera.name==A['full_profile_camera']
 W,dep=context(A);f=SHOTS[shot]
 try:
  S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  stem,sc,sr=actual_ring(W[0],0,f,g)
  toes={i:actual_ring(w,dep[i],f,g)for i,w in W.items()if 'root toe'in w['native_object']}
  assert len(toes)==6
  if shot=='root-overview':
   roots=np.concatenate([r.reshape(-1,3)for r,c,rad in toes.values()])
   lower=stem[sc[:,2]<.72].reshape(-1,3);assert len(lower)
   points=np.concatenate([roots,lower]);mid=(roots.min(axis=0)+roots.max(axis=0))*.5;target=np.array([mid[0],mid[1],.14])
   d=unit((.35,-.8,.62));state=camera_state(points,target,d,1.85)
   tests=screen_test(S,g,d,[(W[0]['native_object'],stem,[1,2])]+[(W[i]['native_object'],r,[max(2,len(c)//3),len(c)//2])for i,(r,c,rad)in toes.items()],state['ortho_scale_m'])
   readable=sum(tests['visible_counts_by_actual_native_object'].get(W[i]['native_object'],0)>0 for i in toes)
   detail=dict(all_six_radial_native_root_ids=sorted(toes),actual_whole_root_ring_and_lower_bole_projected=True,intentional_crop=False,
    actual_scene_root_surface_visibility_tests=tests,root_paths_with_at_least_one_ray_visible=readable,occlusion_review_required=readable<4)
  elif shot=='root-bark':
   front=unit((.15,-1.,0.));choices=[]
   for i,(r,c,ra)in toes.items():
    v=Vector(c[-1]-c[0]);v.z=0.
    if v.length>1.e-6:choices.append((unit(v).dot(front),i))
   i=max(choices)[1];r,c,ra=toes[i];mid=c[len(c)//3];target=.56*mid+.44*sc[0];target[2]=max(.085,float(target[2])+.13)
   ray=unit((c[-1,0]-c[0,0],c[-1,1]-c[0,1],0.));side=Vector((-ray.y,ray.x,0.));d=unit(.89*ray+.45*side+Vector((0,0,.36)))
   points=np.concatenate([stem[:2].reshape(-1,3),r[:5].reshape(-1,3)])
   state=camera_state(points,target,d,.70,1.10)
   tests=screen_test(S,g,d,[(W[0]['native_object'],stem,[1,2]),(W[i]['native_object'],r,[2,len(c)//3])],state['ortho_scale_m'])
   detail=dict(selected_actual_root_id=i,actual_midroot_center_m=mid.tolist(),intentional_crop=True,
    actual_scene_root_surface_visibility_tests=tests,occlusion_review_required=not all(tests['visible_counts_by_actual_native_object'].get(n,0)>0 for n in (W[0]['native_object'],W[i]['native_object'])))
  else:
   i=246;w=W[i];assert w['parent']==0 and w['parent_station']>.60
   child,cc,cr=actual_ring(w,dep[i],f,g);t=w['parent_station'];seat=at(sc,t);gap=max(0.,float(np.linalg.norm(cc[0]-seat))-float(at(sr,t)));assert gap<.001
   v=Vector(cc[3]-cc[0]);v.z=0.;v=unit(v);side=unit((-v.y,v.x,0.));d=unit(side+Vector((0,0,.22)))
   target=seat*.64+cc[2]*.36;j=int(round(t*(len(sc)-1)));points=np.concatenate([stem[max(0,j-1):min(len(stem),j+2)].reshape(-1,3),child[:4].reshape(-1,3)])
   candidates=[]
   for x in (d,unit(-side+Vector((0,0,.22)))):
    state=camera_state(points,target,x,.84,1.13);tests=screen_test(S,g,x,[(W[0]['native_object'],stem,[max(0,j-1),j,min(len(sc)-1,j+1)]),(w['native_object'],child,[0,1,3])],state['ortho_scale_m'])
    candidates.append((state,tests))
   def score(z):
    return (int(all(z[1]['visible_counts_by_actual_native_object'].get(n,0)>0 for n in (W[0]['native_object'],w['native_object']))),z[1]['visible_target_count'])
   state,tests=max(candidates,key=score)
   detail=dict(parent_axis_id=0,child_axis_id=i,unchanged_material_station=t,actual_native_parent_seat_m=seat.tolist(),actual_child_first_ring_center_m=cc[0].tolist(),actual_parent_seat_gap_m=gap,
    actual_scene_ray_visibility_tests=tests,all_tested_sides=[x[1]for x in candidates],occlusion_review_required=score((state,tests))[0]==0,intentional_crop=True)
  return dict(view=shot,source_master_sha256=MASTER,author_receipt_sha256=AUTHOR,neutral_identity_sha256=IDENTITY,source_frames=[f],
   required_independent_reopen_receipts=prior_pins,camera=state,actual_geometry_detail=detail,
   scope='Actual evaluated V4.2 native rooted/union framing after independent stock support and native root-soil proof. Camera-only geometry receipt; no actual render, photoreal claim, source camera edit or saved scene.')
 finally:
  S.frame_set(entry);bpy.context.view_layer.update();assert S.camera==original
def create_temporary_render_camera(plan_path,plan_sha,hashes):
 # Caller must already have completed actual V4.2 parent-aware leaf equality
 # proof on this exact source frame/5203 actors, before the temporary camera.
 p=Path(plan_path);assert sha(p)==plan_sha;plan=read(p)
 need=('keys','young','emergence','season')if plan['view'] in SHOTS else ('keys','young','emergence')
 A,actual=check_receipts(hashes,need);assert plan['required_independent_reopen_receipts']==actual
 assert plan['source_master_sha256']==MASTER and plan['author_receipt_sha256']==AUTHOR and plan['neutral_identity_sha256']==IDENTITY
 S=bpy.context.scene;D=bpy.data;assert S.frame_current in plan['source_frames'] and S.frame_subframe==0. and len(S.objects)==5203
 assert S.camera.name==A['full_profile_camera']
 q=plan['camera'];assert q['resolution']==[768,768]and q['dof']is False
 name='Temporary V4.2 exact '+plan['view'];assert name not in D.objects and name not in D.cameras
 d=D.cameras.new(name);d.type='ORTHO';d.ortho_scale=q['ortho_scale_m'];d.clip_start=q['clip_start_m'];d.clip_end=q['clip_end_m'];d.dof.use_dof=False
 o=D.objects.new(name,d);S.collection.objects.link(o);o.matrix_world=Matrix(q['matrix_world']);S.camera=o
 S.render.resolution_x=768;S.render.resolution_y=768;S.render.resolution_percentage=100
 bpy.context.view_layer.update()
 assert np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-np.asarray(q['matrix_world'],dtype='f8')))<2.e-6
 return o
if __name__=='__main__':
 # One reviewed camera-only native slot after independent source proof. No
 # render or save. The JSON feeds future exact single-frame native renderer.
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)in (5,6)
 shot,out_arg,*h=args;required=('keys','young','emergence','season')if shot in SHOTS else ('keys','young','emergence')
 assert len(h)==len(required) and (shot in SERIES or shot in SHOTS)
 hashes=dict(zip(required,h));A,proofs=check_receipts(hashes,required)
 result=derive_birth(A,SERIES[shot],proofs)if shot in SERIES else derive_adult(A,shot,proofs)
 result['shot_id']=shot
 p=Path(out_arg);assert p.parent.is_dir()and not p.exists()and not p.is_symlink()
 with p.open('x')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print('ACTUAL V4.2 CLOSE CAMERA GEOMETRY PLAN',shot,p.name,flush=True)
