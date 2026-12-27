"""All actual halfdates (1–840) independent source distal soil burial and
five retained low branch proximal actual source cap seating. Actual
piecewise-linear new integrated mesh, exact old soil pressure and owner
curves. Both source polygon fans and three fixed nearly-vertical rays.
Full 3D unrelated wood/self intersections and native optics separate."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from derive_actual_jac_integrated_root_crown_all_age_v1 import soil
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def triangulate(F,fan):
 out=[]
 for f in F:
  a=f if fan==0 else f[1:]+f[:1];out.extend([a[0],a[j],a[j+1]]for j in range(1,len(a)-1))
 return np.asarray(out,dtype='i4')
def rays(v,idx,points,axis):
 v=v@axis;Q=points@axis;T=v[idx]
 # Nearly vertical actual fixed ray, no omitted triangle whose maximum
 # projected height could contribute to a positive ray crossing.
 T=T[T[:,:,2].max(1)>Q[:,2].min()+1e-9];a=T[:,0];u=T[:,1]-a;w=T[:,2]-a;den=u[:,0]*w[:,1]-u[:,1]*w[:,0];ok=np.abs(den)>1e-15;a,u,w,den=a[ok],u[ok],w[ok],den[ok]
 s=Q[:,None,:2]-a[None,:,:2];b=(s[:,:,0]*w[:,1]-s[:,:,1]*w[:,0])/den;c=(u[:,0]*s[:,:,1]-u[:,1]*s[:,:,0])/den
 hit=(b>=-1e-9)&(c>=-1e-9)&(b+c<=1+1e-9);z=a[:,2]+b*u[:,2]+c*w[:,2];hit&=z>Q[:,None,2]+1e-9
 out=[]
 for i in range(len(Q)):
  r=np.sort(z[i,hit[i]]);n=0 if not len(r)else 1+int(np.count_nonzero(np.diff(r)>1e-8));out.append(bool(n%2))
 return np.asarray(out,dtype=bool)
def matrix(axis):
 a=np.asarray(axis,dtype='f8');a/=np.linalg.norm(a);x=np.cross(a,[0.,1.,0.]);x/=np.linalg.norm(x);y=np.cross(a,x);return np.stack([x,y,a],axis=1)
def main(base,plan,expected,out,start,end):
 assert not out.exists()and sha(plan)==expected;p=json.loads(plan.read_bytes());assert p['actual_new_topology_all_source_dates_pass']
 zz=next(plan.parent.glob('*.npz'));assert sha(zz)==p['actual_source_numeric_archive_sha256'];z=np.load(zz);dd=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];top=[triangulate(F,f)for f in(0,1)]
 E=orig.binding(base,'jac');owner=orig.owner_path(base,'jac');assert sha(owner)==orig.OWNER_PINS['jac']['owner_archive_sha'];G=soil();Q={};O={}
 n=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(n)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(E['arr'],allow_pickle=False)as a,np.load(owner,allow_pickle=False)as o,np.load(n,allow_pickle=False)as m:
  for i in(583,585,587,589,591):
   k=f'axis_{i:04d}';d=a[k+'_dates'];x=m[k+'_rings']if k+'_rings'in m else E['combined'].get(i,a[k+'_rings']);Q[i]=(d,x);O[i]=(o[k+'_dates'],o[k+'_uniform_scale'],o[k+'_location'])
 mats=[matrix(x)for x in ([.013,.018,1.],[-.021,.017,1.],[.031,-.011,1.])]
 rows=[];held=[];counts=0
 for k in range(start,end+1):
  f=1.+.5*k;v=E['sample'](dd,V,f).astype('f8');ground,_=G(f);outer=v[132+132*29:132+132*30];under=v[132+132*30:132+132*31];q=np.concatenate([outer,under],axis=0);clear=ground(q[:,:2])-q[:,2];soilmin=float(clear.min());bad=[]
  if soilmin<=.00015:bad.append(dict(reason='distal root skirt exposed or inadequate soil margin',actual_min_burial_m=soilmin))
  ids=[];points=[]
  for i,(d,x)in Q.items():
   a=E['sample'](d,x,f);dd0,g,l=O[i];scale=float(np.interp(f,dd0,g))
   if f<dd0[1]or scale<=1e-8:continue
   a=a*scale+np.array([np.interp(f,dd0,l[:,j])for j in range(3)]);ct=a[0].mean(0);points.extend([ct,*a[0]]);ids.append(i)
  if points:
   p0=np.asarray(points);classifications=[rays(v,t,p0,m)for t in top for m in mats];first=classifications[0];agree=np.all(np.stack(classifications)==first[None],axis=0)
   for j,i in enumerate(ids):
    sl=slice(j*12,(j+1)*12);c=first[sl];eq=agree[sl];counts+=len(c)
    if not c[0]or not np.all(c[1:])or not np.all(eq):bad.append(dict(axis=i,actual_root_cap_center_inside=bool(c[0]),actual_first_root_ring_vertices_inside=int(c[1:].sum()),actual_ray_fan_disagree=int((~eq).sum())))
  rows.append(dict(frame=f,actual_min_distal_soil_burial_m=soilmin,actual_active_low_branch_axes=ids,actual_failures=bad));held.extend(dict(frame=f,**x)for x in bad)
 result=dict(scope='All selected actual halfdates new connected Jacaranda crown distal skirt soil burial, every active actual old low branch root center +11 cap vertices exact source seat classification, both source triangle fans and three nearly vertical rays. Full other wood/3D/natively separate.',actual_age_source_sha256=expected,actual_halfdate_index_range=[start,end],actual_halfdate_count=len(rows),actual_min_distal_soil_burial_m=min(r['actual_min_distal_soil_burial_m']for r in rows),actual_low_branch_root_cap_point_checks=counts,actual_all_halfdate_distal_and_low_branch_seat_pass=not held,actual_held=held,rows=rows)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in ('rows','actual_held')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve(),int(sys.argv[5]),int(sys.argv[6]))
