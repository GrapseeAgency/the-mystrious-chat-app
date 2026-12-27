"""Actual mature Jac root crown V1 check of low juvenile branches retained.
Point-in-closed surface using three fixed non-axis-aligned ray directions,
both source face fans, actual owner transformed root cap center/ring and
tip. Source derivative, no native run or physical acceptance beyond these."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def inside(v,F,q,fan,axis):
 axis=np.asarray(axis,dtype='f8');axis/=np.linalg.norm(axis);x=np.cross(axis,[0.,1.,0.]);x/=np.linalg.norm(x);y=np.cross(axis,x);R=np.stack([x,y,axis],axis=1);v=v@R;q=q@R
 tri=[]
 for f in F:
  a=f if fan==0 else f[1:]+f[:1];tri.extend([a[0],a[j],a[j+1]]for j in range(1,len(a)-1))
 T=v[np.asarray(tri,dtype='i4')];a=T[:,0];u=T[:,1]-a;w=T[:,2]-a;den=u[:,0]*w[:,1]-u[:,1]*w[:,0];ok=np.abs(den)>1e-13;a,u,w,den=a[ok],u[ok],w[ok],den[ok]
 outs=[]
 for p in q:
  s=p[:2]-a[:,:2];b=(s[:,0]*w[:,1]-s[:,1]*w[:,0])/den;c=(u[:,0]*s[:,1]-u[:,1]*s[:,0])/den;m=(b>=-1e-9)&(c>=-1e-9)&(b+c<=1+1e-9);z=a[m,2]+b[m]*u[m,2]+c[m]*w[m,2];z=np.sort(z[z>p[2]+1e-8]);nn=len(z) and 1+int(np.count_nonzero(np.diff(z)>1e-7));outs.append(bool(nn%2))
 return outs
def main(base,out):
 assert not out.exists();p=D/'actual-jac-integrated-root-crown-mature-f474-v1/actual-jac-integrated-root-crown-mature-f474-v1.npz';assert sha(p)=='498f1f97600563a2a2fe19cbf3a79b84e3ecd13359e88838db38192f315a157c'
 z=np.load(p);v=z['vertices'].astype('f8');c=z['faces_flat'];of=z['face_offsets'];F=[c[of[j]:of[j+1]].tolist()for j in range(len(of)-1)]
 E=orig.binding(base,'jac');owner=orig.owner_path(base,'jac');assert sha(owner)==orig.OWNER_PINS['jac']['owner_archive_sha'];rows=[]
 A=D/'actual-original-source-reauthor-jac-v1/Cerrado-Jacaranda-Reconstructed-Original-Source-v1.author.json';assert sha(A)=='016e353a75b5f2d900b1a63d33fe1c4d6bd0c4cb3628d118e7141cc8f89d65c6';hist=json.loads(A.read_bytes())['stable_axis_history'];assert all(hist[i]['parent']==0 for i in(583,585,587,589,591))
 with np.load(E['arr'],allow_pickle=False)as a,np.load(owner,allow_pickle=False)as o:
  for i in(583,585,587,589,591):
   k=f'axis_{i:04d}';d=a[k+'_dates'];x=E['combined'].get(i,a[k+'_rings']);q=E['sample'](d,x,474.);dd=o[k+'_dates'];g=o[k+'_uniform_scale'];l=o[k+'_location'];s=np.interp(474.,dd,g);q=q*s+np.array([np.interp(474.,dd,l[:,j])for j in range(3)])
   ct=q.mean(1);points=np.concatenate([ct,q[0]],axis=0);tests=[inside(v,F,points,fan,axis)for fan in(0,1)for axis in(([.91,.25,.35],[.18,-.90,.47],[.43,.39,.81]))]
   agree=all(t==tests[0]for t in tests);t=tests[0];rows.append(dict(axis=i,actual_cap_center_inside=bool(t[0]),actual_tip_center_inside=bool(t[12]),actual_first_cap_vertices_inside=sum(t[13:]),actual_centerline_rings_inside=t[:13],actual_all_six_ray_fan_classifications_agree=agree,actual_proximal_cap_expected_vertices=q.shape[1],actual_contiguous_centerline_exit=next((j for j,x in enumerate(t[:13])if not x),13),actual_centerline_contiguous_exit=bool(t[0]and not any(t[next((j for j,x in enumerate(t[:13])if not x),13):13])),actual_world_cap_center=ct[0].tolist(),actual_world_tip_center=ct[-1].tolist()))
 result=dict(scope='Mature f474 actual connected V3 root crown retained original five low juvenile branch proximal source seating point classifications, not full physical union topology.',actual_mature_v3_numeric_sha256=sha(p),rows=rows,actual_all_low_branch_root_centers_inside_and_tip_centers_outside=all(x['actual_cap_center_inside']and not x['actual_tip_center_inside']and x['actual_all_six_ray_fan_classifications_agree']and x['actual_first_cap_vertices_inside']==x['actual_proximal_cap_expected_vertices']and x['actual_centerline_contiguous_exit']for x in rows))
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
 if not result['actual_all_low_branch_root_centers_inside_and_tip_centers_outside']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
