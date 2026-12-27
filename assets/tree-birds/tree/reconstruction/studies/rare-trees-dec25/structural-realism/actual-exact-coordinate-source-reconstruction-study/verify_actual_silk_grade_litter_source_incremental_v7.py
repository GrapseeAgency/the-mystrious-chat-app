"""Actual new root grade V7 and genuine V5 low twig litter trajectory
composition. Exact original cut host and scar source triangles unchanged,
new root roof only shrinks and all altered triangles independently checked
against both actual detached twig bodies through all persistent halfdates.
Native/artist acceptance held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
from root_source_triangle_closest_witness_v1 import closest
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists();p=D/'actual-silk-root-grade-contact-refinement-source-v7/actual-silk-root-grade-contact-refinement-source-v7.json';assert sha(p)=='75cb48739d271c75b00e2ad54f4b379e79fd5bb2a0c33b252289049b6f6bc19c';P=json.loads(p.read_bytes());n=p.parent/'actual-silk-root-grade-contact-refinement-all-age-v7.npz';assert sha(n)==P['actual_new_source_numeric_sha256'];old=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(old)==P['actual_prior_numeric_sha256'];z=np.load(n);o=np.load(old);v=z['vertices'];oldv=o['vertices'];d=z['dates'];assert np.array_equal(v[:,:,:2],oldv[:,:,:2])and np.all(v[:,:,2]<=oldv[:,:,2])and np.array_equal(v[:,:132],oldv[:,:132]);changed=np.flatnonzero(np.any(v[:,:,2]!=oldv[:,:,2],axis=0));assert changed.min()>=264;F=[z['faces_flat'][z['face_offsets'][j]:z['face_offsets'][j+1]].tolist()for j in range(len(z['face_offsets'])-1)];T=[triangulate(F,f)for f in (0,1)];T=[t[np.isin(t,changed).any(1)]for t in T]
 lp=D/'ACTUAL-SILK-LOW-BRANCH-LITTER-ECOLOGY-FULL-SOURCE-SEAL-v5.json';assert sha(lp)=='d881b48faf9da30defccfb937e0fe32e434c29032005504fe66e16061fac5fc7';L=json.loads(lp.read_bytes());assert L['actual_complete_low_branch_litter_ecology_source_seal_pass'];bp=D/'actual-silk-low-branch-shedding-source-v5/actual-silk-low-branch-shedding-source-receipt-v5.json';assert sha(bp)=='3dcbb59bdb906f18c8313694fe730fc4911399f7a906ceec8ec276b237229535';B=json.loads(bp.read_bytes());bn=bp.parent/'actual-silk-low-branch-shedding-source-v5.npz';assert sha(bn)==B['actual_candidate_numeric_sha256'];sp=D/'actual-silk-low-branch-scar-surface-station-v1.json';assert sha(sp)=='20597fe3a729bd78f50a9f67e3d87741e60b0870d30a2cb8244e5f9b1cf9ab9f';S=json.loads(sp.read_bytes());cut=[]
 for r in B['rows']:
  t=np.asarray(r['actual_cut_surface_fan0_barycentric_triangles'],dtype='i4');assert t.max()<132 and np.array_equal(v[:,t],oldv[:,t]);cut.append(dict(axis=r['axis'],actual_original_cut_host_source_vertices=int(len(np.unique(t))),actual_all_cut_host_triangles_exact=True))
 E=orig.binding(base,'silk');K=E['K'];Z=np.load(bn);Q={}
 for j,r in enumerate(B['rows']):
  k=f'branch_{j:02d}';a=Z[k+'_primary_cut_world_vertices'];b=Z[k+'_secondary_world_vertices'];x=np.concatenate([a.reshape(-1,3),b.reshape(-1,3)])-Z[k+'_center'];t=[np.concatenate([np.asarray(K['indices'](*a.shape[:2],f)),np.asarray(K['indices'](*b.shape[:2],f))+a.shape[0]*a.shape[1]])for f in (0,1)];dd=Z[k+'_dates'];loc=Z[k+'_location'];rot=Rotation.from_quat(Z[k+'_quaternion_xyzw']).as_matrix();Q[r['axis']]=(dd,loc,rot,x,t)
 held=[];tests=0;rows=[]
 for f in np.arange(498.,840.01,.5):
  a=E['sample'](d,v,float(f)).astype('f8');n0=0;bad=[]
  for i,(dd,l,m,x,t)in Q.items():
   if f<dd[0]:continue
   k=min(int(round((f-dd[0])*2)),len(dd)-1);b=x.astype('f8')@m[k].T+l[k];bl=b.min(0);bh=b.max(0)
   for fan in (0,1):
    q=a[T[fan]];lo=q.min(1);hi=q.max(1);C=np.flatnonzero(((lo<=bh+K['TOL'])&(hi>=bl-K['TOL'])).all(1));
    if not len(C):continue
    w=b[t[fan]];wl=w.min(1);wh=w.max(1);ii,jj=np.nonzero(((lo[C,None]<=wh[None]+K['TOL'])&(hi[C,None]>=wl[None]-K['TOL'])).all(2));ix=C[ii];jx=jj;n0+=len(ix)
    if len(ix):
     hits=K['sat'](q[ix],w[jx]);
     for aa,bb in zip(ix[hits],jx[hits]):
      x0,_,_=closest(q[aa],w[bb]);
      if x0<=K['TOL']+1e-10:bad.append(dict(frame=float(f),axis=i,fan=fan,root_triangle=int(aa),twig_triangle=int(bb),distance_m=float(x0)))
  held.extend(bad);tests+=n0;rows.append(dict(frame=float(f),actual_new_changed_roof_twig_narrow_pairs=n0,actual_held=bad))
 R=dict(scope='Actual grade V7 and genuine litter V5 source composition; new root closed solid subset original, exact original cut/scar host triangles and old true detached geometry/clock. Full actual changed root triangle vs detached twig both source fans across 685 halfdates; no new contact allowed. Native/optics held.',actual_grade_source_sha256=sha(p),actual_litter_full_source_seal_sha256=sha(lp),actual_original_source_scar_sha256=sha(sp),actual_cut_host_original_geometry_exact=cut,actual_source_halfdates=len(rows),actual_new_changed_roof_twig_triangle_pairs=tests,actual_held_count=len(held),actual_held_rows=held,actual_grade_litter_source_composition_pass=not held)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps(R),flush=True)
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
