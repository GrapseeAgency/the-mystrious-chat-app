"""Provisional Jacaranda V3.1 actual mature root/fork close camera-only plans.
Use exact new source after all independent stock phases. Real stored mature fork
audit identified largest original primary branch axis7 with near parallel union.
One fixed camera is derived from actual f510 and f774 evaluated rings; no render,
camera-save, plant geometry alteration or hidden-scene trick.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Vector,Matrix
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())

MASTER='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb'
AUTHOR='f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e'
IDENTITY='3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb'
RECIPE='35bb3618ff67414ee7f360b8ef86c33091c00d2e18e4c8d7bcc401a98e860d7b'
CURVES='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'
FORK_AUDIT='fa13d72c8d22f5a8c05a85b1a9ad9b02dee30b72a0868c9c398b0c94ca14c8c4'
SHOTS={'root-overview':510,'root-bark':510}
def check_receipts(hashes):
 P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json');idp=P.parent/'neutral-factory-ui-identity-proof.json'
 assert sha(P)==MASTER and sha(ap)==AUTHOR and sha(idp)==IDENTITY
 A=read(ap);v=A['supported_juvenile_emergence_revision']
 assert A['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in A['status']
 assert v['exact_pure_precompute_receipt_sha256']==RECIPE and v['exact_transform_archive_sha256']==CURVES
 assert v['actual_adult_float32_exact_matrix_rows']==29682 and v['maximum_actual_adult_world_matrix_difference']==0.
 out={}
 for phase in ('keys','young','emergence','season'):
  p=P.parent/('independent-stock-v31-'+phase+'-attempt1')/('native-v31-'+phase+'-reopen.json')
  assert sha(p)==hashes[phase]
  r=read(p);assert r['phase']==phase and r['native_master_sha256']==MASTER and r['native_author_sha256']==AUTHOR
  assert r['neutral_identity_sha256']==IDENTITY and r['exact_pure_recipe_sha256']==RECIPE and r['exact_transform_archive_sha256']==CURVES
  assert r['native_wood_axes']==802 and r['actual_native_organ_parents']==9092 and r['original_absolute_wood_key_count']==31427
  if phase=='keys':assert r['actual_all_31427_reopened_stored_wood_key_payloads_byte_equal'] and r['actual_transform_action_knots']==84161
  else:
   assert len(r['actual_reopened_native_pose_checks'])==5
   for f,d in r['actual_reopened_native_pose_checks'].items():
    assert d['actual_supported_wood_max_gap_m']<(.0015 if '.'in f else .001) and d['actual_organ_world_station_max_residual_m']<5.e-5
    assert d['actual_hidden_wood_zero_size_source_fcurve_count']+d['visible_wood_axes']==802
    assert d['actual_hidden_organ_zero_size_source_fcurve_count']+d['actual_visible_zero_size_organ_count']+d['actual_nonzero_organ_world_support_count']==9092
   if phase=='season':assert len(r['actual_reopened_native_pose_checks']['510']['actual_native_root_soil']['actual_root_toes'])==6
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
def derive_roots(A,shot,prior_pins):
 S=bpy.context.scene;D=bpy.data;entry=S.frame_current;original=S.camera
 assert shot in ('root-overview','root-bark') and S.camera.name==A['full_profile_camera']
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
  return dict(view=shot,source_master_sha256=MASTER,author_receipt_sha256=AUTHOR,neutral_identity_sha256=IDENTITY,source_frames=[f],required_independent_reopen_receipts=prior_pins,camera=state,actual_geometry_detail=detail,
   actual_mature_fork_source_audit_sha256=FORK_AUDIT,
   scope='Actual provisional Jac V3.1 source root/soil camera framing after independent native support/root-soil proof; no render/save/visual species or realism claim.')
 finally:
  S.frame_set(entry);bpy.context.view_layer.update();assert S.camera==original
def derive_union(A,prior_pins):
 S=bpy.context.scene;entry=S.frame_current;original=S.camera
 W,dep=context(A);i=7;w=W[i];p=W[0];assert w['parent']==0 and abs(w['parent_station']-.6750516877841943)<1.e-8
 dates=[510,774];t=w['parent_station'];target_rows=[];all_points=[];actual=[]
 try:
  for f in dates:
   S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
   stem,sc,sr=actual_ring(p,0,f,g);child,cc,cr=actual_ring(w,dep[i],f,g)
   seat=at(sc,t);pr=float(at(sr,t));gap=max(0.,float(np.linalg.norm(cc[0]-seat))-pr);assert gap<.001
   j=int(round(t*(len(sc)-1)))
   all_points.extend((stem[max(0,j-1):min(len(stem),j+2)].reshape(-1,3),child[:4].reshape(-1,3)))
   target_rows.append(seat*.64+cc[2]*.36)
   actual.append(dict(source_frame=f,parent_seat_m=seat.tolist(),child_first_ring_center_m=cc[0].tolist(),actual_parent_gap_m=gap,parent_station_rms_radius_m=pr,child_base_rms_radius_m=float(cr[0]),child_base_to_parent_ratio=float(cr[0]/pr)))
   if f==dates[0]:
    v=Vector(cc[3]-cc[0]);v.z=0.;v=unit(v);side=unit((-v.y,v.x,0.))
  target=np.mean(target_rows,axis=0);points=np.concatenate(all_points)
  directions=[unit(side+Vector((0,0,.22))),unit(-side+Vector((0,0,.22))),unit(v+Vector((0,0,.38))),unit(-v+Vector((0,0,.38)))]
  trials=[]
  for d in directions:
   state=camera_state(points,target,d,.84,1.13);tests=[]
   for f in dates:
    S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
    r,sc,sr=actual_ring(p,0,f,g);c,cc,cr=actual_ring(w,dep[i],f,g);j=int(round(t*(len(sc)-1)))
    z=screen_test(S,g,d,[(p['native_object'],r,[max(0,j-1),j,min(len(sc)-1,j+1)]),(w['native_object'],c,[0,1,3])],state['ortho_scale_m'])
    tests.append(dict(source_frame=f,ray_witness=z))
   both=min(min(x['ray_witness']['visible_counts_by_actual_native_object'].get(p['native_object'],0),x['ray_witness']['visible_counts_by_actual_native_object'].get(w['native_object'],0))for x in tests)
   n=sum(x['ray_witness']['visible_target_count']for x in tests);trials.append((both,n,state,tests))
  best=max(range(len(trials)),key=lambda k:(trials[k][0],trials[k][1]))
  both,n,state,tests=trials[best]
  return dict(view='matched mature primary union',source_master_sha256=MASTER,author_receipt_sha256=AUTHOR,neutral_identity_sha256=IDENTITY,source_frames=dates,
   required_independent_reopen_receipts=prior_pins,actual_mature_fork_source_audit_sha256=FORK_AUDIT,
   camera=state,parent_axis_id=0,child_axis_id=7,unchanged_material_station=t,actual_native_ring_witnesses=actual,actual_common_scene_ray_tests=tests,
   actual_candidate_side_ray_counts=[dict(min_both_visible_over_both_dates=x[0],total_visible=x[1])for x in trials],occlusion_review_required=both==0,
   scope='Actual native geometry f510 and f774 matched with one fixed world orthographic camera; actual parent/child target ray tests through the entire original scene. No source actor removal, geometry or camera change, saved scene, native render or fused-junction/realism claim.')
 finally:
  S.frame_set(entry);bpy.context.view_layer.update();assert S.camera==original
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==6
 shot,out,*h=args;assert shot in ('root-overview','root-bark','major-union-matched')
 A,proofs=check_receipts(dict(zip(('keys','young','emergence','season'),h)))
 q=derive_union(A,proofs)if shot=='major-union-matched'else derive_roots(A,shot,proofs)
 q['shot_id']=shot;p=Path(out);assert p.parent.is_dir()and not p.exists()and not p.is_symlink()
 with p.open('x')as f:f.write(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 print('ACTUAL JAC V3.1 CLOSE CAMERA-ONLY PLAN',shot,p.name,flush=True)
