"""Independent continuous source XY geometry proof of every new radial roof
triangle while source absolute vertices interpolate linearly: exact quadratic
min over each full key interval, both face fans, both boundaries winding and
conservative disjoint annulus enclosure via radial/angular edge bound. No
native, other-wood or unsupported optical acceptance."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def qrange(a,b,c):
 v0=a;v1=a+b+c
 mn=np.minimum(v0,v1);mx=np.maximum(v0,v1);t=np.divide(-b,2*c,out=np.full_like(b,-1.),where=c!=0.)
 z=a+b*t+c*t*t;valid=(t>0)&(t<1)
 mn=np.minimum(mn,np.where(valid&(c>0),z,np.inf));mx=np.maximum(mx,np.where(valid&(c<0),z,-np.inf))
 return mn,mx
def crossrange(a0,a1,b0,b1):
 da=a1-a0;db=b1-b0;return qrange(cross(a0,b0),cross(da,b0)+cross(a0,db),cross(da,db))
def dotrange(a0,a1,b0,b1):
 da=a1-a0;db=b1-b0;dot=lambda a,b:np.sum(a*b,axis=-1)
 return qrange(dot(a0,b0),dot(da,b0)+dot(a0,db),dot(da,db))
def main(base,plan,expected,out):
 assert not out.exists()and sha(plan)==expected
 p=json.loads(plan.read_bytes());assert p['actual_new_topology_all_source_dates_pass'];zpath=next(plan.parent.glob('*.npz'));assert sha(zpath)==p['actual_source_numeric_archive_sha256'];z=np.load(zpath);d=z['dates'];V=z['vertices'].astype('f8');flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[i]:off[i+1]].tolist()for i in range(len(off)-1)]
 E=orig.binding(base,'jac');n=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(n)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(n,allow_pickle=False)as q:ds=q['axis_0000_dates'];old=q['axis_0000_rings']
 center=[];cin=[]
 for f in d:
  a=E['sample'](ds,old,float(f)).astype('f8');ct=a.mean(1);c=ct[0,:2];u=np.clip((float(f)-115.)/336.,0.,1.);aw=u*u*(3.-2.*u);shift=.55*aw**6
  ci=c*.45+ct[1,:2]*.55 if aw==1. else c*(1.-shift)+ct[1,:2]*shift;center.append(c);cin.append(ci);assert np.array_equal(V[len(center)-1,11:132].astype('f4'),a[2:].reshape(-1,3).astype('f4'))
 center=np.asarray(center);cin=np.asarray(cin);inner=V[:,132:264,:2];outer=V[:,132+132*29:132+132*30,:2];I=inner-cin[:,None];O=outer-center[:,None]
 idx=[]
 for fan in(0,1):
  rows=[]
  for f in F:
   if not all(132<=i<132+132*30 for i in f):continue
   a=f if fan==0 else f[1:]+f[:1];rows.extend([a[0],a[j],a[j+1]]for j in range(1,len(a)-1))
  assert len(rows)==2*29*132;idx.append(np.asarray(rows,dtype='i4'))
 reports=[];held=[]
 for j,(f0,f1)in enumerate(zip(d[:-1],d[1:])):
  fans=[]
  for fan,inds in enumerate(idx):
   a0=V[j,inds[:,1],:2]-V[j,inds[:,0],:2];a1=V[j+1,inds[:,1],:2]-V[j+1,inds[:,0],:2];b0=V[j,inds[:,2],:2]-V[j,inds[:,0],:2];b1=V[j+1,inds[:,2],:2]-V[j+1,inds[:,0],:2]
   mn,_=crossrange(a0,a1,b0,b1);fans.append(dict(fan=fan,actual_all_roof_triangles=len(mn),actual_continuous_min_xy_double_area=float(mn.min()),actual_continuous_held_triangle_count=int(np.count_nonzero(mn<=0.))))
  boundary=[]
  for name,q in [('inner',I),('outer',O)]:
   a0=q[j];a1=q[j+1];b0=np.roll(a0,-1,axis=0);b1=np.roll(a1,-1,axis=0);cm,cM=crossrange(a0,a1,b0,b1);dm,dM=dotrange(a0,a1,b0,b1);boundary.append(dict(name=name,actual_continuous_adjacent_boundary_ray_cross_min=float(cm.min()),actual_continuous_boundary_dot_min=float(dm.min())))
   if name=='outer':
    n2,_=dotrange(a0,a1,a0,a1);rmin=np.sqrt(np.maximum(0.,n2));edge_r=np.minimum(rmin,np.roll(rmin,-1));angle=np.arctan2(np.maximum(0.,cM),dm);edge_lower=edge_r*np.cos(angle*.5);ol=float(edge_lower.min())
  # Relative inner vertices to ACTUAL outer root-center; convex norm
  # max over linear key interpolation occurs at one of the endpoints.
  im=float(max(np.linalg.norm(inner[j]-center[j],axis=1).max(),np.linalg.norm(inner[j+1]-center[j+1],axis=1).max()));gap=ol-im
  ok=all(x['actual_continuous_held_triangle_count']==0 for x in fans)and all(x['actual_continuous_adjacent_boundary_ray_cross_min']>0. and x['actual_continuous_boundary_dot_min']>0. for x in boundary)and gap>0
  row=dict(source_date_interval=[float(f0),float(f1)],actual_roof_triangle_fans=fans,actual_boundary_rays=boundary,actual_outer_boundary_edge_radial_lower_m=ol,actual_inner_relative_outer_center_vertex_upper_m=im,actual_disjoint_inner_outer_annulus_lower_m=gap,actual_continuous_xy_annulus_gate_pass=ok);reports.append(row)
  if not ok:held.append(row)
 r=dict(scope='Actual continuous source XY roof no inversions for all linear key intervals, both triangle fans exact quadratic min, each inner/outer boundary star winding and conservative disjoint annulus radial enclosure. No all 3D union/self/other-wood substrate or native optical acceptance.',actual_source_plan_sha256=expected,actual_original_key_dates=len(d),actual_linear_intervals=len(reports),actual_source_continuous_roof_triangle_fan_intervals=sum(sum(a['actual_all_roof_triangles']for a in x['actual_roof_triangle_fans'])for x in reports),actual_min_all_continuous_roof_xy_double_area=min(a['actual_continuous_min_xy_double_area']for x in reports for a in x['actual_roof_triangle_fans']),actual_min_all_continuous_annulus_gap_m=min(x['actual_disjoint_inner_outer_annulus_lower_m']for x in reports),actual_all_source_continuous_xy_annulus_gate_pass=not held,actual_held_intervals=held,rows=reports)
 out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k not in ('rows','actual_held_intervals')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve())
