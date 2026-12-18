"""Independent Blender check of radial shape, original contact field, and dormant hold."""
import sys,os,json,hashlib,math,bpy,numpy as np
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=spec_from_file_location('A',Path(__file__).with_name('author-nenrin.py'));A=module_from_spec(s);s.loader.exec_module(A)
D=bpy.data; S=bpy.context.scene
MODE=os.environ['NENRIN_MODE'];prototype=(MODE=='prototype');old=(MODE=='parent')
author=Path(os.environ['NENRIN_AUTHOR']);sha=A.hashfile(D.filepath)
assert sha==(A.SHA if old or prototype else os.environ['NENRIN_EXPECT_SHA'])
survey=json.loads(Path(os.environ['NENRIN_SURVEY']).read_text())
if prototype:r=A.apply()
else:r=json.loads(author.read_text())
positions={k:np.asanyarray(survey['coupled_bark'][k]['basis']if k!=A.COLLAR else survey['collar_world_xyz'],dtype='d')for k in r['targeted_native_surfaces']}
roles={D.objects[k]for k in positions}
C=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
assert len(roles)>=9 and D.objects[A.COLLAR]in roles
matrices={k:np.asarray(survey['coupled_bark'][k]['matrix']if k!=A.COLLAR else survey['collar_matrix'],dtype='d')for k in positions}
cams={o for o in S.objects if o.type=='CAMERA'and o.name[:2]in ('20','21','22','25','43','54')}
keep=set(roles)|cams|{D.objects['A · stem']}
for _ in range(6):
 n=len(keep)
 for o in list(keep):
  if o.parent:keep.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):keep.add(c.target)
  for k in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None):
   if k:
    for f in k.drivers:
     for v in f.driver.variables:
      keep.update(t.id for t in v.targets if isinstance(t.id,bpy.types.Object))
 if len(keep)==n:break
D.batch_remove(ids=[o for o in D.objects if o not in keep])
def exacthash(x):
 return hashlib.sha256(np.asarray(x,dtype='<f8').tobytes()).hexdigest()
def smooth(x):
 x=max(0.,min(1.,x));return x*x*x*(x*(x*6.-15.)+10.)
def weight(f):
 return .79*smooth((f-676.)/(865.-676.))+.21*smooth((f-1018.)/(1092.-1018.))
data={}
if not old:
 for n,p in r['targeted_native_surfaces'].items():
  o=D.objects[n]; q=o.data.attributes[A.FIELD]; z=np.empty(len(q.data)*3,'f');q.data.foreach_get('vector',z)
  assert q.data_type=='FLOAT_VECTOR' and q.domain=='POINT'and len(z)==3*len(o.data.vertices)
  assert hashlib.sha256(z.astype('<f4').tobytes()).hexdigest()==p['local_field_sha']
  V=z.reshape(-1,3)@matrices[n][:3,:3].T
  assert np.max(np.abs(V[:,2]))<2.e-7
  if n==A.COLLAR:
   k=np.asarray([x==[1]for x in survey['collar_point_owners']],bool)
   grounded=(positions[n][:,2]<=A.Z0)|(~k)|(np.asarray(survey['sampled_attachment_mindist_m'])<=A.C0)
   assert np.all(V[grounded]==0.)
  data[n]=V
T=[1,29,94,178,217,320,420,526.90,527,527.08,581,622,656,675.90,676,676.10,695,726,762,810,846,865,890,910,956,978,999,1016,1018,1028,1063,1084,1092]
controls={};year={};metrics={};visible_gap=[];gm=None
for f in T:
 A.at(f);g=bpy.context.evaluated_depsgraph_get()
 detail={};moved={};w=weight(f)
 for n in sorted(positions):
  o=D.objects[n];e=o.evaluated_get(g);x,M=A.world(o,g);h=bool(e.hide_render)
  P=positions[n];assert len(P)==len(x)
  detail[n]=[len(x),len(e.data.polygons),h,exacthash(M),list(e.color)]
  if old:
   detail[n].append(exacthash(x))
   if f>=676.:assert np.max(np.abs(x-P))<5.e-5,(n,f,float(np.max(np.abs(x-P))))
   continue
  if f<=676.:
   detail[n].append(exacthash(x))
   moved[n]=dict(frame=f,world_max_delta_mm=0.,idle_or_before_growth_exact=True)
   continue
  V=data[n]
  err=np.linalg.norm(x-(P+w*V),axis=1).max()
  disp=np.linalg.norm(x-P,axis=1)
  assert w==0. or err<3.e-6,(n,f,err)
  assert np.max(np.abs(x[:,2]-P[:,2]))<1.e-7
  moved[n]=dict(frame=f,world_max_delta_mm=float(disp.max()*1000.),field_error_mm=float(err*1000.),
   preserved_exact_vertices=int(np.count_nonzero(np.all(x==P,axis=1))),position_sha=exacthash(x))
  detail[n].append(None)
  if n==A.COLLAR:
   q=(np.linalg.norm(x-P,axis=1)>3.e-5)
   slices=[]
   for z in [.23,.37,.53,.70,.89,1.08,1.27,1.46,1.65,1.88,2.12]:
    k=(P[:,2]>z-.085)&(P[:,2]<z+.085)
    if k.any():
     a=np.max(P[k,:2],axis=0)-np.min(P[k,:2],axis=0)
     b=np.max(x[k,:2],axis=0)-np.min(x[k,:2],axis=0)
     slices.append(dict(height_center_m=z,original_xy_span_mm=(a*1000.).tolist(),grown_xy_span_mm=(b*1000.).tolist()))
   metrics[f]=dict(radial_peak_mm=float(disp.max()*1000.),active_vertices=int(q.sum()),representative_world_bounds_by_height=slices)
 cams_at={n.name:np.asarray(n.evaluated_get(g).matrix_world).tolist()for n in cams}
 controls[str(f)]=dict(weight=w,source_optics=cams_at,source_mesh_observations=detail,measured_radial_effect=moved)
 if not old and f in (865,890,910,956,978,999,1016,1018):year[f]={n:t.get('position_sha')for n,t in moved.items()}
if not old:
 assert len(year)==8 and all(z==year[865]for z in year.values())
 assert metrics[810]['radial_peak_mm']<metrics[865]['radial_peak_mm']<metrics[1092]['radial_peak_mm']
 # Verify late shape orientation and registration on the co-registered local braid.
 A.at(1092.);g=bpy.context.evaluated_depsgraph_get()
 o=D.objects[A.COLLAR];e=o.evaluated_get(g);m=e.data;m.calc_loop_triangles()
 idx=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',idx.ravel())
 oldp=positions[A.COLLAR];newp=A.world(o,g)[0]
 oldb=BVHTree.FromPolygons(oldp,idx.tolist(),all_triangles=True)
 newb=BVHTree.FromPolygons(newp,idx.tolist(),all_triangles=True)
 around={}
 for n in positions:
  o=D.objects[n];e=o.evaluated_get(g);m=e.data;m.calc_loop_triangles()
  idx=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',idx.ravel())
  x=positions[n];y=A.world(o,g)[0];v=data[n]
  oa=x[idx];ob=y[idx]
  u=np.cross(oa[:,1]-oa[:,0],oa[:,2]-oa[:,0]);w=np.cross(ob[:,1]-ob[:,0],ob[:,2]-ob[:,0])
  c=np.linalg.norm(u,axis=1);d=np.linalg.norm(w,axis=1)
  k=(c>2.e-8)&(d>2.e-8)&np.any(np.linalg.norm(v[idx],axis=2)>1.e-5,axis=1)
  p=np.sum(u[k]*w[k],axis=1)/(c[k]*d[k])
  assert not np.any(p<0),(n,float(np.min(p)))
  q=np.linalg.norm(v,axis=1)>4.e-5
  near=[];watch=[];bad=[]
  if n!=A.COLLAR:
   for a,b in zip(x[q],y[q]):
    oa=oldb.find_nearest(a);ob=newb.find_nearest(b)
    d0=oa[3];d1=ob[3]
    if d0 is not None and d1 is not None and d0<.055:
     delta=abs(d1-d0)*1000.
     near.append(delta)
     s0=float(np.dot(a-np.array(oa[0]),np.array(oa[1])))*1000.
     s1=float(np.dot(b-np.array(ob[0]),np.array(ob[1])))*1000.
     watch.append([delta,d0*1000.,d1*1000.,s0,s1,a.tolist()])
     if d0<.005 and d1<.006 and float(oa[1].dot(ob[1]))>.3 and s0*s1<0. and min(abs(s0),abs(s1))>1.:bad.append([s0,s1,a.tolist()])
  around[n]=dict(visible_test_triangle_count=len(p),minimum_normal_cosine=float(p.min())if len(p)else 1.,
    sampled_existing_close_surface_points=len(near),max_near_surface_spacing_change_mm=max(near,default=0.),near_surface_spacing_change_p95_mm=float(np.quantile(near,.95))if near else 0.)
  close=[z for z in watch if z[1]<10.]
  touching=[z for z in watch if z[1]<2.]
  around[n].update(contacts_under_2mm_count=len(touching),contacts_under_2mm_max_clearance_change=max((z[0]for z in touching),default=0.),
   close_under_10mm_count=len(close),close_under_10mm_max_clearance_change=max((z[0]for z in close),default=0.),
   displaced_crossing_over_1mm_count=len(bad),most_changed_near=max(watch,default=None,key=lambda z:z[0]),
   most_changed_contact=max(touching,default=None,key=lambda z:z[0]))
  if os.environ.get('NENRIN_DIAGNOSE')!='yes':
   assert max((z[0]for z in touching),default=0.)<1.35,(n,around[n])
   assert max((z[0]for z in close),default=0.)<3.0,(n,around[n])
   assert max(near,default=0.)<9.6 and not bad,(n,around[n])
else:around={}
out=dict(main_master_sha256=sha,mode=MODE,control_count=len(T),all_before_and_after_dates=controls,winter_poses_identical=len(year),
 mature_increments=metrics,sampled_braid_spacing_and_topology=around,
 scope='Exact native viewport shape positions after authored radial field; finite checks of nearby supporting braid registration and triangle normals. No app footage, plant model calibration, or global collision guarantee.')
if prototype:out['prototype_authoring']=r
Path(os.environ['NENRIN_POSES']).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('NENRIN NATIVE DORMANCY AND ATTACHMENT',MODE,len(roles),len(T),len(year),metrics.get(1092),max(v.get('max_near_surface_spacing_change_mm',0)for v in around.values())if around else 0,flush=True)
