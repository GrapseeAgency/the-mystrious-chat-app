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
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--partition',type=int,choices=range(3),required=True);p.add_argument('--diag',type=int,choices=(0,1),required=True);a=p.parse_args();need(not a.out.exists(),'new receipt')
 src=load(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Native-Source.json','feed3e5c5bd545c805d5d13fc93086f709f14018057ee443ea7b0188d5087a78')
 bank=load(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Native-Donor-Bank-Source.json','e97aafde61f701de0242c66e63318070bdb867ec3fbe0a871ff895417d2fc79e')
 r=a.workspace/'ginkgo-dec29-actual-v7-0516-living-native-source';b=a.workspace/'ginkgo-dec29-actual-v7-0460-curved-material-donor-bank'
 V=read(r,src,'WoodVertices.f32le','<f4').reshape(-1,3);o=read(r,src,'WoodOffsets.i32le','<i4');f=read(r,src,'WoodFaceIndices.i32le','<i4')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 donors={}
 for q in bank['actual_donor_rows']:
  k=q['source_donor_key'];b0=a.workspace/q['source_payload_root'];v=read(b0/k,q,'Vertices.f64le','<f8').reshape(-1,3);oo=read(b0/k,q,'Offsets.i32le','<i4');ff=read(b0/k,q,'Faces.i32le','<i4');rm=read(b0/k,q,'Roles.i32le','<i4')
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
 ids=sorted(source);previous=load(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json','81d51cea6c25beb21747fb847a2bc1f3840295003da45b3cfbe188286a581c09');selected=sorted(q['source_id']for q in previous['actual_transported_prior_actor_donor_overrides']);need(len(selected)==15 and set(selected)<=set(ids)and len(ids)==1628,'all15 original actors in current source geometry');targets=selected[a.partition*5:(a.partition+1)*5];checks=[];peers=[];seen=set()
 for i in targets:
  A,fa,role,seat,h0=actor(i);l,h=bounds[i];cand=np.flatnonzero(active&np.all((lo<=h+1e-9)&(hi>=l-1e-9),axis=1));need(len(cand)<40000,'unchanged actual local face cap')
  faces={int(k):f[o[k]:o[k+1]]for k in cand};ss,F=triangulate(list(faces.values()),list(faces),a.diag);_,F,T=valid(V,ss,F);H,e,n=narrow(A,T,fa,F,role,seat,h0,faces)if len(T)else(set(),0,0)
  checks.append({'source_id':i,'wood_faces':len(cand),'tested':n,'intentional':e,'held':sorted(H)})
  for j in ids:
   if j==i or (min(i,j),max(i,j)) in seen:continue
   ll,hh=bounds[j]
   if np.any(ll>h+1e-9)or np.any(hh<l-1e-9):continue
   seen.add((min(i,j),max(i,j)));B,fb,*_=actor(j);H,e,n=narrow(A,B,fa,fb)if i<j else narrow(B,A,fb,fa);peers.append({'a':min(i,j),'b':max(i,j),'tested':n,'held':sorted(H)})
 report={'schema':'anuxeve.ginkgo.actual.0516.v7.living.crown.contacts.partition','diag':a.diag,'partition':a.partition,'source_native_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Native-Source.json'),'source_bank_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Native-Donor-Bank-Source.json'),'actual_all_actor_count':len(source),'actual_target_ids':targets,'actual_wood':checks,'actual_peers':peers,'wood_held':[q['source_id']for q in checks if q['held']],'peer_held':[[q['a'],q['b']]for q in peers if q['held']],'scope':'Exact current V7 .516 source all1628 actors and packed wood including seventeen terminal cap patches; unchanged strict predicate, local true-host petiole exemption only; every conservatively overlapping peer against each target including previously screened lower source IDs, deduped within this partition; both diagonals required. No native or artistic acceptance.'}
 a.out.open('x').write(json.dumps(report,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(checks),len(peers),len(report['wood_held']),len(report['peer_held']))
if __name__=='__main__':main()
