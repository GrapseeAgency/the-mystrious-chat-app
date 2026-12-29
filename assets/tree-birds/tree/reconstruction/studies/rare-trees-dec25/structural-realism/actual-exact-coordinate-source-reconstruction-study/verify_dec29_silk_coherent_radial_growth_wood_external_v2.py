"""Compare exact changed actual cortex and external raw wood/compound donor face pairs
between old and coherent radial growth V4, retaining historical contacts.
Both real wood fans, same exact original SAT. No native or art claim."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
from compose_dec29_jac_fresh_lower_mature_crown_opposite_compounds_v2 import fastpairs,CK

def main(out):
 H=D/'dec29-silk-mature-bole-source-coherent-radial-growth-v5';p=need(H/'silk-mature-bole-source-coherent-radial-growth.npz','12dbd325e953540f8977e8214ae75978c5cecb004f94306399a428b698ffb3e5');pr=need(H/'silk-mature-bole-source-coherent-radial-growth-receipt.json','106ab5810785f9e8f1336b77f9309c86ee885ffadb7a0e7952a8fc4c4987dfd7');C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d');P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a');Z=np.load(p);X=np.load(C);Q=np.load(P);K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);tol=K['TOL']
 F=Z['actual_physical_cortex_triangles'];ix=Z['actual_new_cortex_changed_triangle_indices'];v=[Z['actual_'+m+'_physical_cortex_vertices'].astype('f8') for m in ('old','new')];W=[Z['actual_'+m+'_raw_wood'].astype('f8') for m in ('old','new')];o=Z['actual_raw_wood_ring_offsets'];S=Z['actual_raw_wood_ring_shapes'];axes=[a for a in range(7,576)if a not in (451,459)];changed=[a for a in axes if np.any(W[0][o[a]:o[a+1]]!=W[1][o[a]:o[a+1]])];print('changed',changed,flush=True)
 def bounds(ts):
  return np.minimum(ts[0].min((0,1)),ts[1].min((0,1))),np.maximum(ts[0].max((0,1)),ts[1].max((0,1)))
 def near(A,B):
  a,b=bounds(A);c,d=bounds(B);return np.all((b>=c-tol)&(a<=d+tol))
 def compare(A,B,aid,bid,label):
  if not near(A,B):return None
  counts=[];hits=[]
  for a,b in zip(A,B):
   lo=b.min((0,1));hi=b.max((0,1));al=a.min(1);ah=a.max(1);i=np.flatnonzero(np.all((ah>=lo-tol)&(al<=hi+tol),axis=1));n,h=fastpairs(a[i],b,K);counts.append(n);hits.append(set(zip(aid[i[h[:,0]]].tolist(),bid[h[:,1]].tolist()))if len(h)else set())
  new=hits[1]-hits[0];lost=hits[0]-hits[1]
  return dict(scope=label,narrow=counts,old=len(hits[0]),new=len(hits[1]),introduced=len(new),removed=len(lost),introduced_first=sorted(new)[:20],prior_first=sorted(hits[0])[:10])
 def wood(a,fan):
  f=wire(*S[a],fan);return [w[o[a]:o[a+1]][f]for w in W]
 rows=[];ct=[v0[F[ix]]for v0 in v];whole=[v0[F]for v0 in v]
 for fan in (0,1):
  for a in axes:
   b=wood(a,fan);A=whole if a in changed else ct;aid=np.arange(len(F))if a in changed else ix;r=compare(A,b,aid,np.arange(len(b[0])),['cortex/raw',fan,a]);
   if r:rows.append(r)
  for a in changed:
   A=wood(a,fan)
   for b in axes:
    if b==a or (b in changed and b<a):continue
    B=wood(b,fan);r=compare(A,B,np.arange(len(A[0])),np.arange(len(B[0])),['raw/raw',fan,a,b]);
    if r:rows.append(r)
 print('wood',len(rows),sum(r['introduced']for r in rows),flush=True)
 affected=[int(k.split('_')[1])for k in Z.files if k.startswith('actor_')and k.endswith('_new_root_world')]
 assert not out.exists();out.mkdir();r=out/'silk-coherent-radial-growth-wood-external-receipt.json';r.write_text(json.dumps(dict(scope='Exact changed cortex/raw wood source old-to-new external pair comparisons (only wood, leaf held), same SAT; old contacts remain recorded, no no-contact assertion for prior holds. No native or art acceptance.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,pr,C,P,CK)},actual_changed_external_raw_axes=changed,actual_affected_leaves=affected,actual_rows=rows,actual_new_pair_count=sum(x['introduced']for x in rows),actual_old_pair_count=sum(x['old']for x in rows),actual_unresolved_pair_count=sum(x['new']for x in rows),actual_changed_external_no_introduced_pairs=all(x['introduced']==0 for x in rows)),indent=2)+'\n');print(sha(r),len(rows),sum(x['introduced']for x in rows),[(x['scope'],x['introduced'])for x in rows if x['introduced']],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
