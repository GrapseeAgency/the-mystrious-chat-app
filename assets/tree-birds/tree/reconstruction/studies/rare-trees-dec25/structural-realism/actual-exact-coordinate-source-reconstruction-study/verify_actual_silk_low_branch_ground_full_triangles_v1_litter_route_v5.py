"""Actual low twig rigid flight and landing vs exact original triangulated
moving terrain, both source face fans (all triangle surfaces, not just vertices).
Vertex-side clearance + no strict surface crossing at all flight and
persistent halfdates. Source only."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from derive_actual_silk_integrated_root_crown_all_age_v5 import soil
from root_source_triangle_closest_witness_v1 import closest
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 plan=D/'actual-silk-low-branch-shedding-source-v5/actual-silk-low-branch-shedding-source-receipt-v5.json';assert sha(plan)=='3dcbb59bdb906f18c8313694fe730fc4911399f7a906ceec8ec276b237229535'
 P=json.loads(plan.read_bytes());n=plan.parent/'actual-silk-low-branch-shedding-source-v5.npz';assert sha(n)==P['actual_candidate_numeric_sha256']
 E=orig.binding(base,'silk');K=E['K'];G=soil();gp=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/silk.json';g=json.loads(gp.read_bytes());B=np.asarray(g['actual_original_ground_shape_basis_xyz'],dtype='f4').astype('f8');Q=np.asarray(g['actual_original_ground_relative_pressure_xyz'],dtype='f4').astype('f8');c=np.asarray(g['actual_original_ground_corner_vertices']);off=np.asarray(g['actual_original_ground_face_offsets']);T=[]
 for f in(0,1):
  t=[]
  for j in range(len(off)-1):
   a=c[off[j]:off[j+1]].tolist();a=a if f==0 else a[1:]+a[:1];t.extend([a[0],a[k],a[k+1]]for k in range(1,len(a)-1))
  T.append(np.asarray(t))
 rows=[];held=[]
 with np.load(n,allow_pickle=False)as z:
  for j,r in enumerate(P['rows']):
   k=f'branch_{j:02d}';p=z[k+'_primary_cut_world_vertices'];s=z[k+'_secondary_world_vertices'];v=np.concatenate([p.reshape(-1,3),s.reshape(-1,3)])-z[k+'_center'];d=z[k+'_dates'];q=z[k+'_location'];m=Rotation.from_quat(z[k+'_quaternion_xyzw']).as_matrix()
   t=[np.concatenate([K['indices'](*p.shape[:2],f),K['indices'](*s.shape[:2],f)+p.shape[0]*p.shape[1]])for f in(0,1)]
   for f in np.arange(float(d[0]),840.01,.5):
    ix=min(int(round((f-d[0])*2)),len(d)-1);x=v@m[ix].T+q[ix];ground,w=G(f);gap=x[:,2]-ground(x[:,:2]);y=B+w*(Q-B);tests=0;bad=[]
    for fan in(0,1):
     a=x[t[fan]];b=y[T[fan]];al=a.min(1);ah=a.max(1);bl=b.min(1);bh=b.max(1);A=np.flatnonzero(np.all((al<=bh.max(0)+K['TOL'])&(ah>=bl.min(0)-K['TOL']),axis=1));C=np.flatnonzero(np.all((bl<=ah.max(0)+K['TOL'])&(bh>=al.min(0)-K['TOL']),axis=1))
     if not len(A)or not len(C):continue
     ii,jj=np.nonzero(np.all((al[A,None,:]<=bh[C][None,:,:]+K['TOL'])&(bl[C][None,:,:]<=ah[A,None,:]+K['TOL']),axis=2));i0=A[ii];i1=C[jj];tests+=len(i0)
     if len(i0):
      hit=K['sat'](a[i0],b[i1])
      for u,h in zip(i0[hit],i1[hit]):
       dist,_,_=closest(a[u],b[h])
       if dist<=K['TOL']+1e-10:bad.append([fan,int(u),int(h),float(dist)])
    # Preserve the original 0.2mm designed source threshold; float32
    # serialized motion may round at most 0.1um in independent replay.
    if gap.min()<.0001999 or bad:held.append(dict(frame=float(f),axis=r['axis'],actual_minimum_vertex_clearance_m=float(gap.min()),actual_true_triangle_contacts=bad))
    rows.append(dict(frame=float(f),axis=r['axis'],actual_minimum_vertex_clearance_m=float(gap.min()),actual_narrow_triangle_pairs=tests,actual_true_contact_pairs=len(bad)))
 R=dict(scope='Actual original triangular terrain both source fans and detached low twig body all source flight+fixed landing through next spring; independently serialized source motion/pose, strict 2e-7 triangle contact plus minimum vertex clearance 0.2mm less 0.1um float32 bound. Native held.',actual_branch_source_sha256=sha(plan),actual_branch_halfdate_poses=len(rows),actual_narrow_triangle_pairs=sum(x['actual_narrow_triangle_pairs']for x in rows),actual_minimum_vertex_clearance_m=min(x['actual_minimum_vertex_clearance_m']for x in rows),actual_held_count=len(held),actual_held_rows=held,actual_pass=not held,rows=rows)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps({k:v for k,v in R.items()if k not in ('rows','actual_held_rows')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
