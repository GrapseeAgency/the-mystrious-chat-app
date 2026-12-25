"""Exact current Persian V4.2 one real silk head fixed macro ray plan.
Actual source f498/510/534. No camera edits, render, object hiding, or scene
save. Future exact separate local silk-extension candidate must prove same
actor transforms and pass this identical fixed world view before comparison."""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Vector,Matrix
M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
I='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
C='39327b9bb2533348dc8bc77fcdd28a9fc78a7dfd0b22e21f47fd549085b39389'
PURE='ffeaedcbf0d132ff7675161a0f17ae6c279b0fc7d2f22eb6c632b2364b2cf817'
stock=dict(keys='7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2',young='e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715',emergence='49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627',season='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def h(b):return hashlib.sha256(b).hexdigest()
def xy(m):
 v=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',v);return v.reshape(-1,3)
def unit(a):
 q=Vector(a);assert q.length>1.e-8;return q.normalized()
def at(a,t):
 u=float(t)*(len(a)-1);i=min(len(a)-2,int(u));return a[i]*(1-u+i)+a[i+1]*(u-i)
def gate(o,f):
 a=o.animation_data.action;r=a.fcurves.find('hide_render',index=0);v=a.fcurves.find('hide_viewport',index=0)
 assert r and v and not r.mute and not v.mute
 q=(r.evaluate(f)>=.5,v.evaluate(f)>=.5);assert q[0]==q[1];return q[0]
def points(v,variant):
 # Actual native topology was fully certified in the pure source census.
 # 18 stem vertices; per florets 28 seated spindle,18 calyx and 20 per
 # original five-ring filament. Choose centers just inside sampled tissue.
 p=18;rows=[('head_seat',v[:6].mean(0)),('peduncle',v[6:12].mean(0))]
 for fl in range(13+variant%3):
  p+=28
  rows.append(('calyx_'+str(fl),v[p+6:p+12].mean(0)))
  p+=18;n=17+(fl+variant)%9
  # Two real filament centers per existing floret. Ray visibility assesses
  # head surface identity, not proof each microscopic filament is visible.
  for u in sorted({n//4,3*n//4}):
   start=p+20*u;rows.append(('filament_'+str(fl)+'_'+str(u),v[start+12:start+16].mean(0)))
  p+=20*n
 assert p==len(v)
 return rows
def camera_geometry(box,target,d):
 q=(-d).to_track_quat('-Z','Y').inverted();v=[q@(Vector(x)-Vector(target))for x in box]
 bounds=[min(x.x for x in v),max(x.x for x in v),min(x.y for x in v),max(x.y for x in v)]
 scale=max(.115,2.25*max(abs(x)for x in bounds));assert scale<.29
 loc=Vector(target)+d*.52
 M=Matrix.Translation(loc)@(Vector(target)-loc).to_track_quat('-Z','Y').to_matrix().to_4x4()
 return dict(matrix_world=[list(x)for x in M],target_m=list(target),camera_out_direction=list(d),ortho_scale_m=scale,projected_local_head_and_wood_context_bounds_m=bounds,resolution=[768,768],clip_start_m=.001,clip_end_m=70.,dof=False)
def ray(S,g,d,base,owner,name,samples):
 found=[]
 for key,aim in samples:
  aim=Vector(aim);orig=aim+d*.52
  hit,loc,normal,index,obj,matrix=S.ray_cast(g,orig,-d,distance=.525)
  other=obj.name if hit and obj else None
  gap=(loc-aim).length if hit else None
  ok=bool(hit and gap<=.0045 and (other==name or(key=='head_seat'and other==owner)))
  found.append(dict(sample=key,first_hit_native_object=other,first_hit_distance_from_target_m=gap,target_head_surface_visible=ok))
 f=[x for x in found if x['sample'].startswith('filament_')];assert len(f)>=26
 return dict(actual_sample_count=len(found),actual_filament_sample_count=len(f),actual_visible_filament_samples=sum(x['target_head_surface_visible']for x in f),actual_visible_head_or_owner_seat=found[0]['target_head_surface_visible'],actual_ray_samples=found)
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4
vat=int(args[0]);out=Path(args[1]);cfile=Path(args[2]);pfile=Path(args[3]);assert vat in range(6)
assert sha(cfile)==C and sha(pfile)==PURE and out.parent.is_dir()and not out.exists()and not out.is_symlink()
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I
au=read(AP);census=read(cfile);pure=read(pfile);assert au['sha256']==M and au['species']=='Albizia julibrissin Durazz.'
assert census['source_master_sha256']==M and pure['source_master_sha256']==M and pure['census_sha256']==C
for phase,d in stock.items():
 p=P.parent/('independent-stock-v42-'+phase+'-attempt1')/('native-v42-'+phase+'-reopen.json')
 assert sha(p)==d;r=read(p)
 assert r['phase']==phase and r['native_master_sha256']==M and r['native_author_sha256']==A and r['neutral_identity_sha256']==I
 assert r['source_object_count']==5203 and r['native_wood_axes']==576 and r['actual_native_organ_parents']==4607
 if phase=='keys':assert r['actual_all_22731_reopened_stored_wood_key_payloads_byte_equal']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current;original_cam=S.camera;assert len(S.objects)==5203 and not D.libraries
assert S.camera.name==au['full_profile_camera']and(S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
selected={}
for q in census['potential_front_flower_macro_sources']:selected.setdefault(q['variant'],q)
assert len(selected)==6
w=selected[vat];name=w['name'];pw=next(q for q in pure['actual_candidate_rows']if q['actor']==name)
row=next(q for q in au['flower_anchor_witnesses']if q['name']==name);assert row['axis']==w['axis']and row['station']==w['station']
W=au['stable_axis_history'];dep={}
for i,z in enumerate(W):dep[i]=0 if i==0 else dep[z['parent']]+1
own=W[row['axis']]['native_object'];o=D.objects[name];p=D.objects[own]
assert o.parent==p and not o.constraints and not o.modifiers and not o.data.shape_keys
assert h(xy(o.data).tobytes())==pw['actual_donor_native_topology']['native_source_position_sha256']
frames=[498,510,534];evaluated={};box=[];poses=[]
try:
 for f in frames:
  S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  assert not gate(o,f)and not gate(p,f)
  e=o.evaluated_get(dg);q=p.evaluated_get(dg)
  assert not e.hide_render and not e.hide_viewport and not q.hide_render and not q.hide_viewport
  x=xy(e.data);n=13 if dep[row['axis']]<=2 else 9;k=11 if dep[row['axis']]<=1 else 7
  assert len(q.data.vertices)==n*k and len(x)==len(o.data.vertices)
  mw=np.asarray(e.matrix_world,dtype='f8');pm=np.asarray(q.matrix_world,dtype='f8')
  a=xy(q.data).reshape(n,k,3).astype('f8')
  rings=a@pm[:3,:3].T+pm[:3,3];oc=rings.mean(axis=1);seat=at(oc,row['station'])
  world=x.astype('f8')@mw[:3,:3].T+mw[:3,3]
  err=float(np.linalg.norm(mw[:3,3]-seat));assert err<5.e-5
  sample=points(world,vat)
  box.extend(world.tolist());idx=min(n-1,max(0,int(round(float(row['station'])*(n-1)))))
  box.extend(rings[max(0,idx-1):min(n,idx+2)].reshape(-1,3).tolist())
  evaluated[f]=(sample,seat)
  poses.append(dict(native_source_frame=f,actor=name,actual_original_world_matrix=[list(r)for r in e.matrix_world],actual_native_parent_axis=row['axis'],actual_material_station=row['station'],actual_owner_seat_m=seat.tolist(),actual_owner_station_error_m=err,actual_source_mesh_local_position_sha256=h(x.tobytes()),actual_head_world_bbox_m=[world.min(0).tolist(),world.max(0).tolist()],actual_source_candidate_group_values=pw['selected_temporal_shape_values'][next(i for i,z in enumerate(pw['selected_temporal_shape_values'])if z[0]==f)][1]))
 box=np.asarray(box);target=(box.min(0)+box.max(0))*.5
 directions=[unit(x)for x in [(.10,-1.,.22),(.60,-1.,.11),(-.58,-1.,.14),(.0,-1.,-.17)]]
 choices=[dict(camera=camera_geometry(box,target,d),date_rays={})for d in directions]
 for f in frames:
  S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  sample,seat=evaluated[f]
  for d,choice in zip(directions,choices):
   choice['date_rays'][str(f)]=ray(S,dg,d,seat,own,name,sample)
 def score(x):
  ratios=[v['actual_visible_filament_samples']/v['actual_filament_sample_count']for v in x['date_rays'].values()]
  return min(ratios),sum(ratios),sum(v['actual_visible_head_or_owner_seat']for v in x['date_rays'].values())
 choice=max(choices,key=score);rat=score(choice)
 # A real actual view should retain both head and its rooted support and
 # appreciable silk detail at every stage. If occulted, stop and review;
 # no source actor hiding or alternate invented camera approval.
 reject=rat[0]<.30 or not all(v['actual_visible_head_or_owner_seat']for v in choice['date_rays'].values())
 r=dict(scope='Actual native source head fixed camera-only ray study from original exact Persian V4.2, not rendered optics or edited flower proof. Camera stays unchanged.',source_master_sha256=M,source_author_sha256=A,source_identity_sha256=I,source_stock_receipts=stock,actual_candidate_census_sha256=C,actual_pure_target_witness_sha256=PURE,selected_existing_head=name,actual_variant=vat,existing_wood_owner=own,existing_wood_axis=row['axis'],actual_source_frames=frames,actual_source_pose_witnesses=poses,camera=choice['camera'],actual_fixed_direction_scene_ray_tests=choice['date_rays'],all_candidate_direction_minimum_and_total_visibility=[dict(out_direction=x['camera']['camera_out_direction'],score=score(x))for x in choices],actual_minimum_filament_ray_fraction=rat[0],occlusion_review_required=reject,no_source_actor_hidden_or_modified=True,same_camera_required_for_future_exact_six_head_study=True)
 assert S.camera==original_cam and sha(P)==M and sha(AP)==A and sha(IP)==I
 with out.open('x',encoding='utf-8')as q:q.write(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print('ACTUAL EXACT BASE SILK MACRO CAMERA PLAN',name,'occlusion_review_required',reject,sha(out),flush=True)
finally:
 S.frame_set(entry);bpy.context.view_layer.update()
 assert S.camera==original_cam
