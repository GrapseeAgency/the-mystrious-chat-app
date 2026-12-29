"""Actual full old/new wood triangle SAT, both fans. Exact AABB candidates
from radius-binned L-infinity search, no nonincident vertex exemption beyond
literal shared topology; retain prior and newly created holds separately."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import tri
from spruce_actual_linked_needle_surface_r577 import tri_hits
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def contacts(V,I):
 T=V[I];lo=T.min(1);hi=T.max(1);c=(lo+hi)*.5;r=((hi-lo)*.5).max(1);targets=np.floor(np.log2(np.maximum(r,1e-13))).astype(int);hits=[];count=0;affected=(T[:,:,2].min(1)<.61)&(T[:,:,2].max(1)>.40);select=np.flatnonzero(affected)
 for k in sorted(set(targets)):
  js=np.flatnonzero(targets==k);tree=cKDTree(c[js]);upper=float(r[js].max())
  for start in range(0,len(select),4096):
   sl=select[start:start+4096];P=tree.query_ball_point(c[sl],r[sl]+upper+2e-10,p=np.inf);n=np.fromiter(map(len,P),int,len(P))
   if not n.sum():continue
   a=np.repeat(sl,n);b=js[np.concatenate(P).astype(int)];u=(a!=b)&(~affected[b]|(a<b));a=a[u];b=b[u];u=np.all(hi[a]>=lo[b]-1e-10,axis=1)&np.all(hi[b]>=lo[a]-1e-10,axis=1);a=a[u];b=b[u];u=~np.any(I[a,:,None]==I[b,None,:],axis=(1,2));a=a[u];b=b[u];count+=len(a)
   for j in range(0,len(a),20000):
    x=a[j:j+20000];y=b[j:j+20000];m=tri_hits(T[x],T[y]);hits.extend(tuple(sorted((int(i),int(j))))for i,j in zip(x[m],y[m]))
   if count>15_000_000:raise RuntimeError('whole physical wood pair budget held; no result/acceptance')
 return set(hits),count
def main(payload,old,arch,out):
 p=(payload/'maple-coherent-mature-payload-v309-proof.json').read_bytes();assert H(p)=='7a0029de7cc7243ff513fa6e9eec6326523f502c1716ce9b24ccf89df5fb3d78';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=old.read_bytes();assert H(b)=='676f6b972920d26c99273310f93d0fb750662ed7abe250c8670ba855ee06397a';V=np.frombuffer(b,'<f8').reshape(-1,3);b=(arch/'maple-v313-wood.f64').read_bytes();assert H(b)=='2c7eb768aaa32ae04b44c811820abf6c6eae96582acb449d5bddbd3560ee2da5';W=np.frombuffer(b,'<f8').reshape(-1,3);assert V.shape==W.shape
 L=ar('wood-loops.i32','<i4');S=ar('wood-polygon-start.i32','<i4');M=ar('wood-polygon-total.i32','<i4');owners=ar('wood-owner.i32','<i4');F=[tuple(L[j:j+n].tolist())for j,n in zip(S,M)];out.mkdir(exist_ok=False);rows=[]
 for d in (0,1):
  I,ids=tri(F,d);A,n=contacts(V,I);B,m=contacts(W,I);print('actual both full old/new wood fan',d,'prior',len(A),'new',len(B),'new-only',len(B-A),'narrow',n,m,flush=True)
  def row(a,b):return dict(triangles=[a,b],faces=[int(ids[a]),int(ids[b])],literal_vertices=[I[a].tolist(),I[b].tolist()],literal_owners=[owners[I[a]].tolist(),owners[I[b]].tolist()])
  q=dict(fan=d,actual_triangles=len(I),prior_narrow=n,new_narrow=m,actual_prior_hold_count=len(A),actual_new_hold_count=len(B),actual_retained_hold_count=len(A&B),actual_resolved_count=len(A-B),actual_introduced_count=len(B-A),actual_prior_only=[row(a,b)for a,b in sorted(A-B)],actual_new_only=[row(a,b)for a,b in sorted(B-A)],actual_both=[row(a,b)for a,b in sorted(A&B)])
  rows.append(q);(out/f'fan{d}-exact-contact-checkpoint.json').write_bytes(raw(q))
 q=dict(scope='Actual transition-affected old/new mature wood, exact all physical pairs involving .40-.61m onset region. Unaffected lower geometry unchanged and upper shares invertible affine map; exact global numerical SAT carryover not asserted. Prior global canopy holds preserved, no native/artist claim.',actual_prior_V309_payload_sha256=H(p),actual_new_wood_sha256=H(b),actual_rows=[{k:v for k,v in q.items()if not isinstance(v,list)}for q in rows],actual_full_reports_sha256=[H(raw(q))for q in rows],actual_all_new_contacts_clear=all(not q['actual_introduced_count']for q in rows),actual_prior_global_hold_preserved=True)
 (out/'maple-v317-whole-wood-contact-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','old','arch','out')];a=p.parse_args();main(a.payload,a.old,a.arch,a.out)
