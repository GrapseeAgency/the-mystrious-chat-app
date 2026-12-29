"""Actual full later material crown contact, exact packed diagnostic source."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def load(p,h):
 need(sha(p)==h,'exact '+p.name);return json.loads(p.read_bytes())
def read(root,manifest,n,t):
 p=root/n;need(sha(p)==manifest['members'][n]['sha256'],'exact '+n);return np.fromfile(p,t)
def narrow(A,B,fa,fb,role=None,seat=None,host=None,faces=None):
 l1=A.min(1);h1=A.max(1);l2=B.min(1);h2=B.max(1)
 ia=np.flatnonzero(np.all((l1<h2.max(0)+1e-9)&(h1>l2.min(0)-1e-9),axis=1));ib=np.flatnonzero(np.all((l2<h1.max(0)+1e-9)&(h2>l1.min(0)-1e-9),axis=1))
 if not len(ia) or not len(ib):return set(),0,0
 aa=A[ia];bb=B[ib]
 p=broad(aa,bb,idx(bb))if len(aa)<=len(bb)else broad(bb,aa,idx(aa))[:,::-1].copy()
 H,e=hit_pairs(aa,bb,p,prox=seat,faceA=fa[ia],faceB=fb[ib],roleA=role[ia]if role is not None else None,host=host,woodfaces=faces)
 return H,e,len(p)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--partition',type=int,choices=range(16),required=True);p.add_argument('--diag',type=int,choices=(0,1),required=True);a=p.parse_args();need(not a.out.exists(),'new receipt')
 src=load(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json','5b4045f05d2d751da4797bd67cb73db66680ea48f8f20f2168b97e2af5b4add2')
 bank=load(D/'Ginkgo-Dec29-Actual-V7-0460-P2-Radial-Current-Lineage-13-Source.json','21575888d93c56bedab27a88c899a4ce9e421dee265aaeb30a5383a25b7434a2')
 r=a.workspace/'ginkgo-dec29-actual-v7-0460-layered-native-source';b=a.workspace/'ginkgo-dec29-actual-v7-0460-curved-material-donor-bank'
 V=read(r,src,'WoodVertices.f32le','<f4').reshape(-1,3);o=read(r,src,'WoodOffsets.i32le','<i4');f=read(r,src,'WoodFaceIndices.i32le','<i4')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 donors={}
 for q in bank['actual_donor_rows']:
  k=q['source_donor_key'];v=read(b/k,q,'Vertices.f64le','<f8').reshape(-1,3);oo=read(b/k,q,'Offsets.i32le','<i4');ff=read(b/k,q,'Faces.i32le','<i4');rm=read(b/k,q,'Roles.i32le','<i4')
  ss,F=triangulate([ff[oo[j]:oo[j+1]]for j in range(len(rm))],range(len(rm)),a.diag);donors[k]=(v,ss,F,rm)
 # Independently replay exact geometry coordinate hash for all747, then
 # true exact world AABB. Lazy strict triangulation for overlapping peers
 # and current source targets only; same 1nm conservative cull and predicate.
 actors={};source={};bounds={}
 for q in bank['actual_current_actor_rows']:
  i=q['source_id'];v,ss,F,rm=donors[q['actual_source_donor_key']];h=q['actual_source_host'];P=v*q['actual_source_weight']@np.asarray(q['actual_source_rest_matrix']).T+V[h]
  need(hashlib.sha256(np.ascontiguousarray(P,dtype='<f4').tobytes()).hexdigest()==q['actual_source_world_sha256'],'exact current actor '+str(i));source[i]=(P,ss,F,rm,h);bounds[i]=(P.min(0),P.max(0))
 def actor(i):
  if i not in actors:
   P,ss,F,rm,h=source[i];_,F,T=valid(P,ss,F);actors[i]=(T,F,rm[F],V[h].astype(float),h)
  return actors[i]
 ids=sorted(source);targets=ids[a.partition*47:(a.partition+1)*47];checks=[];peers=[];seen=set()
 for i in targets:
  A,fa,role,seat,h0=actor(i);l,h=bounds[i];cand=np.flatnonzero(active&np.all((lo<=h+1e-9)&(hi>=l-1e-9),axis=1));need(len(cand)<40000,'unchanged actual local face cap')
  faces={int(k):f[o[k]:o[k+1]]for k in cand};ss,F=triangulate(list(faces.values()),list(faces),a.diag);_,F,T=valid(V,ss,F);H,e,n=narrow(A,T,fa,F,role,seat,h0,faces)if len(T)else(set(),0,0)
  checks.append({'source_id':i,'wood_faces':len(cand),'tested':n,'intentional':e,'held':sorted(H)})
  for j in ids:
   if j==i or (min(i,j),max(i,j)) in seen:continue
   ll,hh=bounds[j]
   if np.any(ll>h+1e-9)or np.any(hh<l-1e-9):continue
   seen.add((min(i,j),max(i,j)));B,fb,*_=actor(j);H,e,n=narrow(A,B,fa,fb)if i<j else narrow(B,A,fb,fa);peers.append({'a':min(i,j),'b':max(i,j),'tested':n,'held':sorted(H)})
 report={'schema':'anuxeve.ginkgo.actual.0460.p0p1p2.current.crown.contacts.partition','diag':a.diag,'partition':a.partition,'source_native_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json'),'source_bank_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-P2-Radial-Current-Lineage-13-Source.json'),'actual_all_actor_count':len(source),'actual_target_ids':targets,'actual_wood':checks,'actual_peers':peers,'wood_held':[q['source_id']for q in checks if q['held']],'peer_held':[[q['a'],q['b']]for q in peers if q['held']],'scope':'Exact later source all 747 actors and packed wood including thirteen cap patches; unchanged strict predicate, local true-host petiole exemption only; every conservatively overlapping peer against each target including previously screened lower source IDs, deduped within this partition; both diagonals required. No native or artistic acceptance.'}
 a.out.open('x').write(json.dumps(report,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(checks),len(peers),len(report['wood_held']),len(report['peer_held']))
if __name__=='__main__':main()
