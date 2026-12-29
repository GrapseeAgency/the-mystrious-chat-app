"""Actual full mature 4446 leaf bodies before/after whole crown architecture.
All actor-level exact AABB pairs, both actual fan triangles, conservative SAT.
No exemption for any leaf peer contact. No native/full seasonal acceptance."""
import argparse,functools,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import tri
from spruce_actual_linked_needle_surface_r577 import tri_hits
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(payload,arch,out):
 p=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(p)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 rec=json.loads((payload/'leaf-actor-records.json').read_bytes());O=ar('leaf-vertices.f32','<f4').reshape(-1,3).astype('f8');b=(arch/'maple-v271-leaf.f64').read_bytes();assert H(b)=='ebcc978dce41bd118a3bb913c83aeb679c544142665dcfa9e25969e72928602f';W=np.frombuffer(b,'<f8').reshape(-1,3);L=ar('leaf-loops.i32','<i4');S=ar('leaf-polygon-start.i32','<i4');M=ar('leaf-polygon-total.i32','<i4');F=[];start=0
 for q in rec:
  i=q['first_vertex'];f=[tuple(int(k)-i for k in L[j:j+m])for j,m in zip(S[start:start+q['faces']],M[start:start+q['faces']])];F.append([tri(f,d)[0]for d in (0,1)]);start+=q['faces']
 assert len(rec)==4446;out.mkdir(exist_ok=False);rr=[]
 for stage,V in (('prior',O),('new',W)):
  lo=np.asarray([V[q['first_vertex']:q['first_vertex']+q['vertices']].min(0)for q in rec]);hi=np.asarray([V[q['first_vertex']:q['first_vertex']+q['vertices']].max(0)for q in rec]);c=(lo+hi)*.5;r=((hi-lo)*.5).max(1);pair=cKDTree(c).query_pairs(2*r.max()+2e-10,p=np.inf,output_type='ndarray');m=np.all(lo[pair[:,0]]<=hi[pair[:,1]]+1e-10,axis=1)&np.all(lo[pair[:,1]]<=hi[pair[:,0]]+1e-10,axis=1);pair=pair[m];pair=pair[np.lexsort((pair[:,1],pair[:,0]))]
  @functools.lru_cache(maxsize=180)
  def get(i,d):
   q=rec[i];v=V[q['first_vertex']:q['first_vertex']+q['vertices']];T=v[F[i][d]];l=T.min(1);h=T.max(1);C=(l+h)*.5;R=((h-l)*.5).max(1);return T,l,h,C,R,cKDTree(C)
  records=[];narrow=0
  for k,(i,j)in enumerate(pair):
   i=int(i);j=int(j);hits=[]
   for d in (0,1):
    A,al,ah,ac,ar0,at=get(i,d);B,bl,bh,bc,br,bt=get(j,d);P0=bt.query_ball_point(ac,ar0+float(br.max())+2e-10,p=np.inf);n=np.fromiter(map(len,P0),int,len(P0))
    if not n.sum():continue
    a=np.repeat(np.arange(len(A)),n);b0=np.concatenate(P0).astype(int);m=np.all(ah[a]>=bl[b0]-1e-10,axis=1)&np.all(bh[b0]>=al[a]-1e-10,axis=1);a=a[m];b0=b0[m];narrow+=len(a)
    if len(a):
     z=tri_hits(A[a],B[b0])
     if np.any(z):hits.append(dict(fan=d,actual_pairs=int(z.sum()),actual_triangle_rows=np.stack((a[z],b0[z]),axis=1).tolist()))
   if hits:records.append(dict(actor_i=i,actor_j=j,hits=hits))
   if k%1000==0:print(stage,'actual leaf pair',k,'of',len(pair),'held',len(records),'narrow',narrow,flush=True)
   if narrow>15_000_000:raise RuntimeError('actual whole mature leaf pair budget held before full result')
  x=dict(stage=stage,actual_leaf_actor_count=len(rec),actual_broad_actor_pairs=len(pair),actual_narrow_triangle_pairs=narrow,actual_strict_peer_held_actor_pairs=len(records),actual_held_rows=records);(out/(stage+'-actual-full-leaf-peer-contact.json')).write_bytes(raw(x));rr.append(x);get.cache_clear()
 a={(z['actor_i'],z['actor_j'])for z in rr[0]['actual_held_rows']};b0={(z['actor_i'],z['actor_j'])for z in rr[1]['actual_held_rows']};q=dict(scope='Actual all 4446 same-date source leaf bodies existing and corrected whole crown, complete actor AABB broad and exact leaf-leaf triangle SAT both fans. Old/new held actual rows retained; native/full wood/seasonal acceptance separate.',actual_prior_V260_payload_sha256=H(p),actual_new_V271_leaf_sha256=H(b),actual_old_held_actor_pairs=len(a),actual_new_held_actor_pairs=len(b0),actual_old_retained_pairs=len(a&b0),actual_new_introduced_pairs=len(b0-a),actual_resolved_pairs=len(a-b0),actual_new_only_actor_pairs=sorted(b0-a),actual_prior_reports=[H(raw(x))for x in rr],prior_global_hold_preserved=True);(out/'maple-v273-full-leaf-peer-contact-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_new_only_actor_pairs'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','arch','out')];a=p.parse_args();main(a.payload,a.arch,a.out)
