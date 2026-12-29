"""Actual independent V275 branch and V268 complete-pair leaf source cross
composition. Both source bodies literal, no removal or false new clearance.
Current cross source contact only; native/global holds separate."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import mesh,query
from spruce_actual_linked_needle_surface_r577 import tri_hits
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(branch,leaf,prior,out):
 b=branch.read_bytes();assert H(b)=='f7a91392aa7adbbe8f91b90d6b72bdf7cc00b2aa4c7e0221ea97597e7837b754';B=json.loads(b)['actual_fine_branchlets'];l=leaf.read_bytes();assert H(l)=='f21ff1ab96927634a19b1db990b49a4599fa4389d3327e45fcc8c4b6aeee4060';L=[json.loads(x)for x in l.splitlines()];assert len(B)==29 and len(L)==234;old=prior.read_bytes();assert H(old)=='52913b9cfce3a20cc458d14085ea69bba3630dffbc620cdd635c09e14241ee65';O=[json.loads(x)for x in old.splitlines()];assert [x['id']for x,y in zip(L,O)if x!=y]==[4515,4530]
 M=[mesh(np.asarray(q['vertices'],'f8'),[tuple(f)for f in q['faces']])for q in L];lo=np.asarray([m['lo']for m in M]);hi=np.asarray([m['hi']for m in M]);rows=[];tests=0;broad=0
 for q in B:
  m=mesh(np.asarray(q['actual_vertices'],'f8'),[tuple(f)for f in q['actual_faces']])
  for i in np.flatnonzero(np.all(hi>=m['lo'],axis=1)&np.all(lo<=m['hi'],axis=1)):
   broad+=1;z=M[i];r=[]
   for d in (0,1):
    x=m['Q'][d];y=z['Q'][d];a,c=query(x,y);tests+=len(a)
    if len(a):
     h=tri_hits(x['T'][a],y['T'][c])
     if np.any(h):r.append([d,int(h.sum())])
   if r:rows.append(dict(actual_branchlet=q['id'],actual_new_leaf_id=L[i]['id'],actual_held_contacts=r))
 q=dict(scope='Actual literal V275 independently physically admitted branches checked against exact newly independently admitted V268 234 leaf bodies, both fan source. Native and full canopy unresolved; no old asset removal.',actual_V275_source_sha256=H(b),actual_V281_corrected_source_sha256=H(l),actual_branchlets=len(B),actual_new_leaf_actors=len(L),actual_broad_cross_pairs=broad,actual_narrow_cross_pairs=tests,actual_held_cross_pairs=rows,actual_all_cross_source_clear=not rows,prior_global_hold_preserved=True);out.write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('branch','leaf','prior','out')];a=p.parse_args();main(a.branch,a.leaf,a.prior,a.out)
