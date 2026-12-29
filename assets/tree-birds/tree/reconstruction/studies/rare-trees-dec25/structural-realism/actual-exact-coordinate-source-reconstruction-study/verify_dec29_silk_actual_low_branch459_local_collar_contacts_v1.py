"""Strict changed seam source check, actual f451 local lowest branch
junction sculpt. All original surviving points/old roots held exact."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CK
from compose_dec28_silk_fresh_mature_whole_canopy_common_subset_v4 import wire
def main(out):
 H=D/'dec29-silk-actual-low-branch459-local-collar-v1';p=need(H/'actual-silk-low-branch459-local-collar.npz','40d9a102a803f57d29252afcf41db418a3b5a1a27db7d65f36f97f6ce9c8b2bc');pr=need(H/'actual-silk-low-branch459-local-collar-receipt.json','7ab1cacec471f8b17ff5e5ee0cfcde783a12b7f3be15f7efe837ad4c2baf21c5')
 C=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 U=need(D/'dec29-silk-actual-lower-branch-cohort-union-v1/actual-silk-lower-branch-cohort-union.npz','751ff4002acc556b6a51278b869099d665b00e1ac4a004e24fdb4ecedb7f1cef')
 J=json.loads(pr.read_bytes());assert J['actual_source_closed_collar_candidate'];Z=np.load(p,allow_pickle=False);W=np.load(C,allow_pickle=False);X=np.load(U,allow_pickle=False);V=Z['vertices'].astype('f8');F=Z['triangles'];ix=Z['changed_triangle_indices'];retain=Z['retained_original_union_vertices'];assert np.array_equal(V[retain].astype('f4'),X['final_vertices'][retain])and len(retain)==4525
 tri=V[F];A=tri[ix];K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);n,hit=pairs(A,tri,K);a=ix[hit[:,0]];b=hit[:,1];e=np.any(F[a,:,None]==F[b,None,:],axis=(1,2));non=np.unique(np.sort(np.column_stack((a[~e],b[~e])),axis=1),axis=0);lo=A.min((0,1));hi=A.max((0,1))
 old=W['actual_wood_ring_world'][0];o=W['actual_wood_ring_offsets'];sh=W['actual_wood_ring_shapes'];rows=[]
 for fan in(0,1):
  blocked=0;other=[]
  for ax in range(7,len(sh)):
   if ax in (451,459):continue
   v=old[o[ax]:o[ax+1]].astype('f8')
   if not np.all((v.max(0)>=lo-K['TOL'])&(v.min(0)<=hi+K['TOL'])):blocked+=1;continue
   nn,hh=pairs(A,v[wire(*sh[ax],fan)],K);other.append(dict(axis=ax,actual_broad_pairs=nn,actual_strict_contacts=len(hh),actual_first_pairs=hh[:24].tolist()))
  rows.append(dict(fan=fan,actual_other_original_axes_culled=blocked,actual_other_source_rows=other))
 # No original parent or child leaf socket is in sculpt region. Actual
 # source positions compare distance to seam AABB (not a distal test).
 ax=W['source_actor_axis'];ids=np.flatnonzero((ax==459)|(ax==0));pos=W['source_actor_world_locations'][0,ids];close=np.flatnonzero(np.all((pos>=lo-.0015)&(pos<=hi+.0015),axis=1));assert len(close)==0
 assert not out.exists();out.mkdir();r=out/'actual-silk-low-branch459-local-collar-contact-receipt.json';r.write_text(json.dumps(dict(scope='Strict actual changed triangles of VTK original local lateral459 union, prior collar451 exact and bounded cambial collar. No old original point changes; other existing axes tested both source fans. Source local scope only, actual parent/child leaf material sockets outside sculpt region; unrelated global leaf/branch and continuous contacts held.',source_hashes={str(v.relative_to(R)):sha(v)for v in(p,pr,C,U,CK)},actual_changed_triangle_count=len(ix),actual_self_broad_pairs=n,actual_nonincident_strict_self_contacts=len(non),actual_first_self_pairs=non[:40].tolist(),actual_old_parent_and_child_leaf_sockets_inside_sculpt_region=len(close),actual_other_axes_rows=rows,actual_local_collar_contacts_pass=len(non)==0 and all(all(x['actual_strict_contacts']==0 for x in rr['actual_other_source_rows'])for rr in rows)),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
