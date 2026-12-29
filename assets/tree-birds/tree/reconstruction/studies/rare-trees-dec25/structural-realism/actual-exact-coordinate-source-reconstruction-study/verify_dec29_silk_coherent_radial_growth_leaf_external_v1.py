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
 loc=X['source_actor_world_locations'][0];basis=X['source_actor_world_basis'][0];radii=X['source_actor_parent_radius_and_petiole_base'][0];variants=X['source_actor_donor_variants'];ids=X['source_actor_ids'];affected=[];assert not any(k.startswith("actor_")for k in Z.files);cache={};corners={}
 for k in range(2,7):
  t=f'donor_{k}';d={n:Q[t+'_'+n]for n in('root_vertices','root_triangles','root_adaptive_vertex_indices','root_center_vertex_index','distal_vertices','distal_triangles')};cache[k]=d;w=np.concatenate((d['root_vertices'],d['distal_vertices']));a=w.min(0);b=w.max(0);corners[k]=np.array([[x,y,z]for x in(a[0],b[0])for y in(a[1],b[1])for z in(a[2],b[2])])
 moved={a:[np.concatenate((Z[f'actor_{a}_{m}_root_world'][Z[f'actor_{a}_root_triangles']],Z[f'actor_{a}_{m}_distal_world'][Z[f'actor_{a}_distal_triangles']])).astype('f8')for m in ('old','new')]for a in affected}
 def changedwood(a,fan):
  t=wood(a,fan);i=np.flatnonzero(np.any(t[0]!=t[1],axis=(1,2)));return [x[i]for x in t],i
 region=bounds(ct);extra=[bounds(changedwood(a,0)[0])for a in changed]
 lo=np.min([region[0]]+[x[0]for x in extra],axis=0);hi=np.max([region[1]]+[x[1]for x in extra],axis=0)
 for i,k in enumerate(variants):
  a=int(ids[i]);q=corners[int(k)]@basis[i].T+loc[i];
  if a not in affected and not np.all((q.max(0)>=lo-tol)&(q.min(0)<=hi+tol)):continue
  if a in affected:B=moved[a]
  else:
   d=cache[int(k)];w=d['root_vertices'].astype('f8').copy();ix0=d['root_adaptive_vertex_indices'];c=w[int(d['root_center_vertex_index'])];w[ix0]=c+(w[ix0]-c)*radii[i,2];tt=np.concatenate(((w@basis[i].T+loc[i])[d['root_triangles']],(d['distal_vertices'].astype('f8')@basis[i].T+loc[i])[d['distal_triangles']]));B=[tt,tt]
  A=whole if a in affected else ct;aid=np.arange(len(F))if a in affected else ix;r=compare(A,B,aid,np.arange(len(B[0])),['cortex/leaf',a]);
  if r:rows.append(r)
  for fan in (0,1):
   for b in (axes if a in affected else changed):
    A,ai=changedwood(b,fan);r=compare(A,B,ai,np.arange(len(B[0])),['raw/leaf',fan,b,a]);
    if r:rows.append(r)
  for b,A in moved.items():
   if b==a or (a in affected and b<a):continue
   r=compare(A,B,np.arange(len(A[0])),np.arange(len(B[0])),['leaf/leaf',b,a]);
   if r:rows.append(r)
 assert not out.exists();out.mkdir();r=out/'silk-coherent-radial-growth-leaf-external-receipt.json';r.write_text(json.dumps(dict(scope='Exact changed cortex/raw wood versus all actual complete original compound donors old-to-new comparisons (only foliage external), same SAT; old contacts remain recorded, no no-contact assertion for prior holds. No native or art acceptance.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,pr,C,P,CK)},actual_changed_external_raw_axes=changed,actual_affected_leaves=affected,actual_rows=rows,actual_new_pair_count=sum(x['introduced']for x in rows),actual_old_pair_count=sum(x['old']for x in rows),actual_unresolved_pair_count=sum(x['new']for x in rows),actual_changed_external_no_introduced_pairs=all(x['introduced']==0 for x in rows)),indent=2)+'\n');print(sha(r),len(rows),sum(x['introduced']for x in rows),[(x['scope'],x['introduced'])for x in rows if x['introduced']],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
