"""Strict all changed three source collar regions and exact old surviving
source geometry; other original wood both fans, old leaf sockets separate."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CK
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
def main(out):
 p=need(D/'dec29-jac-actual-three-lower-living-collars-v1/actual-jac-three-lower-living-collars.npz','5727f0bf01cde0393203afe713a2f6833fcbc7fb280e048f339914d1da9f66d1');pr=need(D/'dec29-jac-actual-three-lower-living-collars-v1/actual-jac-three-lower-living-collars-receipt.json','ef04a72f30110c76558d5f489096fd74178427eea72033c956a7902894e13485');C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c');U=need(D/'dec29-jac-actual-lower-living-branch-cohort-v1/jac-actual-lower-living-branch-cohort.npz','c60ee5df74d794c6d7fba7b635d3b48677c55d1d5ac530b8a5b7b4e5776d3fa7');J=json.loads(pr.read_bytes());assert J['actual_source_closed_collar_candidate'];Z=np.load(p,allow_pickle=False);W=np.load(C,allow_pickle=False);X=np.load(U,allow_pickle=False);V=Z['vertices'].astype('f8');F=Z['triangles'];ix=Z['changed_triangle_indices'];retain=Z['retained_original_union_vertices'];assert np.array_equal(V[retain].astype('f4'),X['axis_589_candidate_vertices'][retain]);tri=V[F];A=tri[ix];K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);n,hit=pairs(A,tri,K);a=ix[hit[:,0]];b=hit[:,1];e=np.any(F[a,:,None]==F[b,None,:],axis=(1,2));non=np.unique(np.sort(np.column_stack((a[~e],b[~e])),axis=1),axis=0)
 old=W['actual_wood_ring_world'];o=W['actual_wood_ring_offsets'];sh=W['actual_wood_ring_shapes'];rows=[];used=set([583,585,587,589]);seed=Z['new_seam_vertices'];off=Z['seam_groups'];c0=np.asarray([V[seed[s:t]].mean(0)for s,t in zip(off[:-1],off[1:])]);closest=np.argmin(np.linalg.norm(A.mean(1)[:,None]-c0[None,:],axis=2),axis=1);ax=W['source_actor_axis'];ids=np.flatnonzero(np.isin(ax,[0,583,585,587,589]));pos=W['source_actor_world_locations'][ids]
 for j,axis in enumerate((585,587,589)):
  q=A[closest==j];lo=q.min((0,1));hi=q.max((0,1));close=np.flatnonzero(np.all((pos>=lo-.0015)&(pos<=hi+.0015),axis=1));assert len(close)==0
  for fan in(0,1):
   blocked=0;other=[]
   for i in range(7,len(sh)):
    if i in used:continue
    v=old[o[i]:o[i+1]].astype('f8')
    if not np.all((v.max(0)>=lo-K['TOL'])&(v.min(0)<=hi+K['TOL'])):blocked+=1;continue
    nn,hh=pairs(q,v[wire(*sh[i],fan)],K);other.append(dict(axis=i,actual_broad_pairs=nn,actual_strict_contacts=len(hh),actual_first_pairs=hh[:24].tolist()))
   rows.append(dict(actual_new_collar_axis=axis,fan=fan,actual_changed_triangles=len(q),actual_old_parent_and_child_leaf_sockets_in_scope=len(close),actual_other_original_axes_culled=blocked,actual_other_source_rows=other))
 result=dict(scope='Strict all three new connected original lower lateral collar changed triangles; exact old original and prior583 qualified collar preserved. Actual other original axes both triangulations and true leaf socket exclusion; global distal and continuous contacts and optic held.',source_hashes={str(v.relative_to(R)):sha(v)for v in(p,pr,C,U,CK)},actual_changed_triangle_count=len(ix),actual_self_broad_pairs=n,actual_nonincident_strict_self_contacts=len(non),actual_first_self_pairs=non[:40].tolist(),actual_other_axes_rows=rows,actual_local_collar_contacts_pass=len(non)==0 and all(all(x['actual_strict_contacts']==0 for x in rr['actual_other_source_rows'])for rr in rows));assert not out.exists();out.mkdir();rec=out/'actual-jac-three-lower-living-collars-contact-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),result['actual_local_collar_contacts_pass'],n,len(non),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
