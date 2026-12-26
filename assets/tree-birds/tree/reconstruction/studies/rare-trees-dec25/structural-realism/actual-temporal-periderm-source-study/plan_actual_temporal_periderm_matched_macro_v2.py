"""Actual pure-source matched optical camera plan for the separate exact
temporal periderm material candidate. Source physical shape remains old.
A real two-fan closed wood surface ray test positions detailed lower bole
shots at juvenile/stem/mature dates and an existing major fork. Pure
target-only hits do not establish complete native scene occlusion.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==3
B=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=B/'structural-realism';folder=root/'actual-temporal-periderm-source-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
p=folder/'audit_actual_wood_periderm_temporal_source_v4.py';assert sha(p)=='aadc1cb612b2c63a357df1a9761de0841f6475b4441fb16bf8ba11caa2e1d937'
plan=folder/'actual-periderm-v4-attempt1'/(slug+'.json');ind=folder/'actual-independent-periderm-bounds-attempt1'/(slug+'.json')
pp={'jac':'025d585e7857682752028ca0a730b8b802e84786ab8eb002454e8aa31f83b908','silk':'7d252fc1b27784178a864e5c25340056551421e6f1d215bc6deaad15a92a5e8d'}[slug]
ip={'jac':'2caf9be1c1d0b9b5c0d4bca9e36a279ab7a1b6fbdfa53c218b846e380c430986','silk':'f6ececbcf4dd3e27de1ae99103574159d9cc5293d16fc33b57d0ce1421857685'}[slug]
assert sha(plan)==pp and sha(ind)==ip
q=json.loads(plan.read_text());ii=json.loads(ind.read_text());assert ii['actual_all_true_source_integer_checks_pass']
macro=root/'native-root-safe-trunk-cap-study/actual-root-crest-macro-plan-attempt1'/(slug+'-fixed-root-crest-macro-camera-plan.json')
assert sha(macro)=={'jac':'71123066439ed7feff760e8b02e59beacee8ec1bbab924215f737836b805a56b','silk':'41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9'}[slug]
mc=json.loads(macro.read_text());assert mc['source_master_sha256']==q['source_master_sha256']
t=p.read_text();mark='\nrows=[];assign=collections.Counter()';assert t.count(mark)==1
N={'__name__':'source_exact_optical_native_input_only'};sys.argv=[str(p),str(B),slug];exec(compile(t.split(mark)[0],p.name,'exec'),N)
W=N['W'];O=N['O'];MA=N['MA'];ME=N['ME'];ID=N['ID'];o=N['objs'][W[0]['native_object']];r0=q['candidate_source_fcurve_rows'][0]
assert N['raw_action'](o)[2] and all(x[0]in ('color','hide_render','hide_viewport')for x in N['raw_action'](o)[2])
for k,w in [('loc[3]',[0.]*3),('rot[3]',[0.]*3),('size[3]',[1.]*3),('dloc[3]',[0.]*3),('drot[3]',[0.]*3),('dscale[3]',[1.]*3)]:assert N['fl'](o,O,k)==w
top=root/'native-upper-cambium-source-study'/('jacaranda-v33-actual-all-wood-topology.json'if slug=='jac'else'persian-v42-actual-all-wood-topology.json')
assert sha(top)=={'jac':'7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7','silk':'9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b'}[slug]
T=json.loads(top.read_text());assert T['source_master_sha256']==N['M']
def exact_pose(z,i,f):
 d=z['axis_%04d_dates'%i];r=z['axis_%04d_rings'%i];assert hd(r)==q['candidate_source_fcurve_rows'][i]['source_geometry_full_key_payload_sha256']
 j=int(np.searchsorted(d,f,side='right'))
 if j==len(d):return r[-1].astype('f8')
 if j==0:return r[0].astype('f8')
 u=(f-d[j-1])/(d[j]-d[j-1]);return r[j-1].astype('f8')*(1-u)+r[j].astype('f8')*u
def faces(n,k,fan):
 F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j)for i in range(n-1)for j in range(k)]
 F.extend([tuple(range(k-1,-1,-1)),tuple((n-1)*k+j for j in range(k))])
 ls=np.array([i for a in F for i in a],dtype='i4');off=np.r_[np.int32(0),np.cumsum([len(f)for f in F],dtype='i4')].astype('i4');top=T['actual_native_topology_shape_groups'][f'{n}x{k}'];assert hd(ls)==top['actual_corner_sha256']and hd(off)==top['actual_offsets_sha256']
 a=[]
 for f in F:
  q=f if fan==0 else f[1:]+f[:1]
  a.extend((q[0],q[j],q[j+1])for j in range(1,len(q)-1))
 return np.asarray(a,dtype='i4')
def cast(origin,direction,tris):
 a,b,c=tris[:,0],tris[:,1],tris[:,2];u=b-a;v=c-a
 p=np.cross(np.broadcast_to(direction,v.shape),v);den=np.sum(u*p,axis=1)
 valid=abs(den)>1.e-14;de=np.where(valid,den,1.)
 rr=origin-a;u0=np.sum(rr*p,axis=1)/de;q0=np.cross(rr,u)
 v0=(q0@direction)/de;dist=np.sum(v*q0,axis=1)/de
 hits=valid&(u0>=-1.e-10)&(v0>=-1.e-10)&(u0+v0<=1.+1.e-10)&(dist>1.e-6)
 if not hits.any():return None
 j=int(np.argmin(np.where(hits,dist,np.inf)));norm=np.cross(u[j],v[j]);norm/=np.linalg.norm(norm)
 return dict(t=float(dist[j]),point=(origin+direction*dist[j]).tolist(),outward_facing=float(norm@(-direction)))
# Retain same documented profile azimuth, but a horizontal orthographic
# close camera directed toward true current bark rather than a ground
# scene shot. Art tests compare both material variants at identical pose.
look=np.asarray(mc['fixed_camera']['matrix_world'],dtype='f8')[:3,2].copy();look[2]=0;look/=np.linalg.norm(look)
right=np.cross(np.array([0.,0.,1.]),look);right/=np.linalg.norm(right);up=np.cross(look,right);assert np.allclose(up,[0,0,1])
rows=[];fs=[(150,'juvenile-bole'),(283,'trained-bole'),((474 if slug=='jac'else 534),'mature-bole'),(738,'dry-bole'),((474 if slug=='jac'else 738),'mature-fork')]
with np.load(N['archive'],allow_pickle=False)as z:
 for f,kind in fs:
  ids=[0]
  if kind=='mature-fork':ids+=[75 if slug=='jac'else 71];a=W[ids[1]];assert a['parent']==0
  R=[exact_pose(z,i,f)for i in ids];C=[x.mean(1)for x in R]
  # Actual current mature source owners identity at these focal dates.
  if len(ids)>1:
   actor=N['objs'][W[ids[1]]['native_object']];_,c,paths=N['raw_action'](actor)
   assert c['scale',0][f-1]==1 and c['hide_render',0][f-1]<.5
   # Prior mature source author independently proved actual all terminal
   # branch owner matrices are identity through mature handoff at this pose.
   assert f>=(474 if slug=='jac'else 451)
  meshes=[np.concatenate([r.reshape(-1,3)[faces(*r.shape[:2],fan)]for r in R],axis=0)for fan in (0,1)]
  if kind!='mature-fork':
   j=3;radius=float(np.max(np.linalg.norm(R[0][j]-C[0][j],axis=1)));center=C[0][j]
   # Actual local bole width defines optical crop; avoid false giant
   # seedling bark effects, yet let the same real source pixels show it.
   scale=max(.022,min(.43,1.6*radius));distance=max(.30,4.0*radius)
  else:
   a=W[ids[1]];center=(C[1][0]+C[1][1])*.5
   radius=float(np.max(np.linalg.norm(R[1][1]-C[1][1],axis=1)));scale=max(.22,min(.62,5.5*radius));distance=max(1.15,8*radius)
  loc=center+look*distance
  # Pure target-only actual surface ray hits; allow profile edges to
  # have background naturally, count actual first hits and normals.
  points=[]
  for yy in [-.25,0.,.25]:
   for xx in [-.25,0.,.25]:
    org=loc+scale*(xx*right+yy*up)
    points.append(dict(sample_xy_normalized=[xx,yy],original_wood_target_ray_hits_by_face_fan=[cast(org,-look,t)for t in meshes]))
  central=points[4]['original_wood_target_ray_hits_by_face_fan'];assert all(x is not None and x['outward_facing']>0. for x in central),(kind,central)
  hits=sum(all(v is not None and v['outward_facing']>0 for v in x['original_wood_target_ray_hits_by_face_fan'])for x in points)
  assert hits>=3
  matrix=np.eye(4);matrix[:3,:3]=np.column_stack([right,up,look]);matrix[:3,3]=loc
  rows.append(dict(shot=kind,actual_source_frame=f,actual_wood_axes=ids,actual_exact_source_interpolated_target_geometry_float64_sha256=[hd(r)for r in R],actual_target_centerline_focus_m=center.tolist(),actual_target_local_source_radius_m=radius,actual_fixed_camera_matrix_world=matrix.tolist(),actual_fixed_camera_ortho_scale_m=scale,clip_start_m=.002,clip_end_m=100.,actual_resolution=[640,640],actual_source_target_surface_dual_fan_hit_count=hits,actual_source_target_surface_9_rays=points,actual_same_camera_for_old_and_new_material_candidate=True,actual_no_source_geometry_removed=True))
out=dict(scope='Actual source-target-only both native face fans and close optical camera plan for existing material-only source. No complete native scene ray/occlusion, image or rendered source acceptance. A future native renderer must prove same exact original and candidate source geometry and strict scene rays, no actor omissions, same camera/render settings.',species_slug=slug,source_master_sha256=N['M'],source_author_sha256=N['A'],actual_exact_current_bed_parent_source_sha256={'jac':'8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','silk':N['M']}[slug],exact_periderm_plan_sha256=pp,exact_independent_periderm_source_bounds_sha256=ip,exact_existing_root_overview_plan_sha256=sha(macro),exact_source_native_topology_sha256=sha(top),actual_prior_original_wood_camera_unchanged=True,actual_study_close_camera_rows=rows)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
