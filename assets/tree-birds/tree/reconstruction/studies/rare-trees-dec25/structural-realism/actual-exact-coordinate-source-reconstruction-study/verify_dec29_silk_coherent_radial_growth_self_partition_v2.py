"""Actual physically displaced adaptive cortex geometry strict nonincident
self-contact. Canonical common grid cell per exact broad pair ensures
no skipped or double tested pairs; same prior source SAT tolerance.
Bounded disjoint deterministic cell partitions, complete only after all."""
import json,sys,collections
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha
from compose_dec29_jac_fresh_lower_mature_crown_opposite_compounds_v2 import CK

def main(out,mode,part,total):
 H=D/'dec29-silk-mature-bole-source-coherent-radial-growth-v5';p=need(H/'silk-mature-bole-source-coherent-radial-growth.npz','12dbd325e953540f8977e8214ae75978c5cecb004f94306399a428b698ffb3e5');pr=need(H/'silk-mature-bole-source-coherent-radial-growth-receipt.json','106ab5810785f9e8f1336b77f9309c86ee885ffadb7a0e7952a8fc4c4987dfd7');Z=np.load(p);J=json.loads(pr.read_bytes());assert J['actual_selected_amplitude']==1.0 and mode in ('relief','unrelieved')and 0<=part<total;v=Z['actual_new_physical_cortex_vertices'if mode=='relief'else'actual_old_physical_cortex_vertices'].astype('f8');F=Z['actual_physical_cortex_triangles'];T=v[F];lo=T.min(1);hi=T.max(1);changed=np.zeros(len(F),bool);changed[Z['actual_new_cortex_changed_triangle_indices']]=True;K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);tol=K['TOL'];step=.035;lower=np.floor((lo-tol)/step).astype('i4');upper=np.floor((hi+tol)/step).astype('i4');mn=lo[changed].min(0);mx=hi[changed].max(0);active=np.flatnonzero(np.all((lo<=mx+tol)&(hi>=mn-tol),axis=1));G=collections.defaultdict(list)
 for i in active:
  a=lower[i];b=upper[i]
  for x in range(a[0],b[0]+1):
   for y in range(a[1],b[1]+1):
    for z in range(a[2],b[2]+1):G[x,y,z].append(int(i))
 keys=sorted(k for k,v0 in G.items()if len(v0)>1 and np.any(changed[v0]));start=(len(keys)*part)//total;end=(len(keys)*(part+1))//total;checks=0;witness=[];broad=0
 for key in keys[start:end]:
  ids=np.asarray(G[key],'i4');ii,jj=np.triu_indices(len(ids),1);i=ids[ii];j=ids[jj];sel=(changed[i]|changed[j])&np.all(np.maximum(lower[i],lower[j])==np.asarray(key),axis=1);i=i[sel];j=j[sel];sel=np.all((lo[i]<=hi[j]+tol)&(hi[i]>=lo[j]-tol),axis=1);i=i[sel];j=j[sel];broad+=len(i);sel=~np.any(F[i,:,None]==F[j,None,:],axis=(1,2));i=i[sel];j=j[sel];checks+=len(i)
  if len(i):
   k=np.flatnonzero(K['sat'](T[i],T[j]));witness.extend(zip(i[k].tolist(),j[k].tolist()))
 assert not out.exists();out.mkdir();r=out/'silk-coherent-radial-growth-self-partition-receipt.json';r.write_text(json.dumps(dict(scope='Actual adaptive cortex refined source exact physical triangle nonincident self contact, broad and strict original tolerance. Canonical common grid cell ensures every qualifying pair has one deterministic assignment. Disjoint part of full physical source scope; external/artist/native held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,pr,CK)},actual_mode=mode,actual_partition=[part,total],actual_total_cells=len(keys),actual_partition_cell_range=[start,end],actual_changed_faces=int(changed.sum()),actual_broad_unique_pairs=broad,actual_exact_nonincident_narrow_pairs=checks,actual_strict_hits=len(witness),actual_first_witnesses=witness[:30],actual_partition_pass=len(witness)==0),indent=2)+'\n');print(sha(r),mode,part,total,len(keys),broad,checks,len(witness),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
