"""Actual provisional Jac local branch583 repaired union membrane strict
source contact. Hold if any unintended self/other source contact."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CK
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
def main(out):
 H=D/'dec29-jac-actual-low-branch583-cambial-membrane-v1';p=need(H/'actual-jac-low-branch583-cambial-membrane.npz','7597a84d19536a2613b338d715e2b6740bd012418f3063a810043cded61d6048');pr=need(H/'actual-jac-low-branch583-cambial-membrane-receipt.json','90a382bd73ffbcc67360813ca904de1b7ec00911db115a10f18f2b4ba30466a1')
 U=need(D/'dec29-jac-mature-measured-root-shoulder-v3/jac-mature-measured-root-shoulder.npz','9d3b486c20e0afc636d70142afad98c44370dce17296eaba38f232ccc0bd0533')
 C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 assert json.loads(pr.read_bytes())['actual_source_closed_candidate'];Z=np.load(p,allow_pickle=False);W=np.load(C,allow_pickle=False);X=np.load(U,allow_pickle=False);V=Z['vertices'].astype('f8');F=Z['triangles'];old=W['actual_wood_ring_world'];o=W['actual_wood_ring_offsets'];sh=W['actual_wood_ring_shapes'];base=np.concatenate((X['vertices'],old[o[583]:o[584]]));d,ii=cKDTree(base).query(V);seed=np.flatnonzero(d>1e-7);ix=np.unique(np.r_[np.flatnonzero(np.any(np.isin(F,seed),axis=1)),Z['actual_new_membrane_triangle_indices']]);tri=V[F];A=tri[ix]
 K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);n,hit=pairs(A,tri,K);a=ix[hit[:,0]];b=hit[:,1];e=np.any(F[a,:,None]==F[b,None,:],axis=(1,2));non=np.unique(np.sort(np.column_stack((a[~e],b[~e])),axis=1),axis=0);lo=A.min((0,1));hi=A.max((0,1));rows=[]
 for fan in(0,1):
  blocked=0;other=[]
  for ax in range(7,len(sh)):
   if ax==583:continue
   v=old[o[ax]:o[ax+1]].astype('f8')
   if not np.all((v.max(0)>=lo-K['TOL'])&(v.min(0)<=hi+K['TOL'])):blocked+=1;continue
   nn,hh=pairs(A,v[wire(*sh[ax],fan)],K);other.append(dict(axis=ax,actual_broad_pairs=nn,actual_strict_contacts=len(hh),actual_first_pairs=hh[:24].tolist()))
  rows.append(dict(fan=fan,actual_other_original_axes_culled=blocked,actual_other_source_rows=other))
 assert not out.exists();out.mkdir();r=out/'actual-jac-low-branch583-cambial-membrane-contact-receipt.json';r.write_text(json.dumps(dict(scope='Actual changed union seam triangles and 11 real constrained membrane faces vs actual entire connected mesh and other original branches, both source fans. No coordinate changes, root/leaf/global lifecycle held.',source_hashes={str(v.relative_to(R)):sha(v)for v in(p,pr,U,C,CK)},actual_new_union_vertices=len(seed),actual_changed_triangle_count=len(ix),actual_self_broad_pairs=n,actual_nonincident_strict_self_contacts=len(non),actual_first_self_pairs=non[:40].tolist(),actual_other_axes_rows=rows,actual_local_membrane_contacts_pass=len(non)==0 and all(all(x['actual_strict_contacts']==0 for x in rr['actual_other_source_rows'])for rr in rows)),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
