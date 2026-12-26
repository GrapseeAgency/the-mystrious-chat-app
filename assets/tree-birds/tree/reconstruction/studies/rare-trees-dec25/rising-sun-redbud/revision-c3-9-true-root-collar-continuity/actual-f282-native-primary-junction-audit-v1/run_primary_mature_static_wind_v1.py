#!/usr/bin/env python3
"""Pure exact actual C3.9 all stored dated primary branch trial. Holds
original source; no native, source author, or hidden contact excuse."""
from pathlib import Path
import hashlib,struct,json,mmap,sys,time
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;sys.path.insert(0,str(D/'src'));import cambial_wood as C
from primary_aerial_candidate_v2 import Candidate
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
E=D/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(E)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';e=J(E);n=e['expectedWoodVertices'];dates=e['expectedWoodDates'];want={v:int(k) for k,v in e['oldAndNewSourceWoodPoseHashes']['new'].items()};assert sorted(want.values())==dates
P=D/'sanitized-v1'/(e['nativeFileStem']+'.portable.blend');assert H(P)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73';deck={}
with P.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 o=12
 while o+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,o);i=o+24;j=i+z
  if c==b'DATA' and z==n*12:
   v=want.get(hashlib.sha256(m[i:j]).hexdigest())
   if v is not None:deck[v]=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy()
  if c==b'ENDB':assert j==len(m);break
  o=j
 assert set(deck)==set(dates)
from primary_coupled_candidate_v1 import PrimaryCoupledCandidate
p1=Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json';p2=Q/'ACTUAL-MATURE-PRIMARY-ARM00-COMBINED-LINEAR-PILOT.json';base=J(p1)['selectedPoliciesNotProductionReady'];base['arm/00']=J(p2)['actualNoContactPolicies'][0]['parameters'];p3=Q/'ACTUAL-TINY-PRIMARY-BRANCH-DEPARTURE-PILOT-V2.json';tiny={str(q['frame'])+'/'+q['axis']:q['actualClearCandidates'][0]['parameters'] for q in J(p3)['actualTrialWitnesses'] if q['actualClearCandidates']}
p4=Q/'ACTUAL-TINY-PRIMARY-ARM00-PHYSICAL-CLEARANCE-PILOT.json';tiny.update({str(q['frame'])+'/'+q['axis']:q['actualClearCandidates'][0]['parameters'] for q in J(p4)['actualTrialWitnesses'] if q['actualClearCandidates']});assert len(tiny)==5
policy={'matureBasePrimaryPolicy':base,'tinySourcePolicy':tiny,'arm00ApertureSurfaceWeight':.85}
# Include the exact separately sealed source root crest, whose 35 source
# pose hashes were independently replayed from the same prior native.
R0=D.parent/'revision-c3-10-1-aperture-root-crest';sys.path.insert(0,str(R0/'src'));from root_crest_author import RootCrestAuthor;from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,h32
rp=J(R0/'src/ROOT03-EXPOSED-CREST-POLICY.json');assert H(R0/'src/ROOT03-EXPOSED-CREST-POLICY.json')=='c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5';tv,tf,tr=exact_terrain_grid();assert h32(tv)==rp['actualOriginalSoilPositionSHA256'];grade=ActualPolarGround(tv,tf,tr)
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);root=RootCrestAuthor(a,L,faces,deck[282],grade,rp)
old={}
for f in dates:
 yy,_,_=root.apply(deck[f],f);assert h32(yy)==rp['actualAll35NewSourcePoseSHA256'][str(f)];old[f]=yy
from root_collar_fairing import exact_sat
from leaf_mass_contact import redbud_wind_offsets
proof=Q/'ACTUAL-PRIMARY-DORMANT-COUPLED-ALL-KEY-TRIAL-V1.json';assert H(proof)=='67574e34b340f27cc08f1144a6b10da204700210346c760d1b90ac15335606fa';E=J(proof)
assert E['actualPrimarySourcePolicy']==policy
G=PrimaryCoupledCandidate(a,L,faces,meta,old[282],policy)
new={}
for f in dates:
 y,rows,ids,rosters=G.apply(old[f],f);G.reset(rosters);p0=next(q for q in E['actualAllSourceKeyTrialWitnesses'] if q['frame']==f);assert F(y)==p0['actualNewPrimaryGeometryWoodSHA256'] and F(old[f])==p0['actualExactParentRootCrestSourceWoodSHA256'];new[f]=y
# Mature all source age keys held at f282+; old source prior already
# intersects. Checking every actual new physical half-frame directly
# without computing the known-failed former branch on each mature sample
# is sufficient for a strict zero-new-contact gate.
T0=G.G.T;tf=G.G.TF;active=(G.G.start[tf]<=282)&(282<G.G.end[tf]);T=T0[active];tid=np.flatnonzero(active);base=new[1];v=(base+(new[282]-base)).astype('<f4');oldv=old[282];changed=np.any(oldv!=new[282],axis=1);moving=np.flatnonzero(changed[T].any(1));H0=float(sp['H'])
lift=np.clip(v[:,2].astype('f8')/H0,0,1)**1.52;b=lift[:,None]*np.array((.093,.043,.008))+5e-6;TL=(v.astype(float)-b)[T].min(1);TH=(v.astype(float)+b)[T].max(1);near=np.flatnonzero(((TL<=TH[moving].max(0))&(TH>=TL[moving].min(0))).all(1));pairs=set()
for m in moving:
 q=near[((TL[near]<=TH[m])&(TH[near]>=TL[m])).all(1)];q=q[~np.any(T[m,:,None]==T[q,None,:],axis=(1,2))];pairs.update((min(int(m),int(j)),max(int(m),int(j))) for j in q)
pairs=np.asarray(sorted(pairs),int).reshape(-1,2);U=T[pairs[:,0]];V=T[pairs[:,1]];ix=np.unique(np.r_[U.ravel(),V.ravel()]);U=np.searchsorted(ix,U);V=np.searchsorted(ix,V);v=v[ix]
print('MATURE exact conservative pair count',len(pairs),'sourceVertices',len(v),flush=True)
def count(P):
 A=P[U].astype(float);B=P[V].astype(float);j=np.flatnonzero(((A.min(1)<=B.max(1)+1e-9)&(A.max(1)>=B.min(1)-1e-9)).all(1));return j[exact_sat(A[j],B[j])]
result=[]
for f in np.arange(282.,672.001,.5):
 p=(v+redbud_wind_offsets(v,float(f),H0)).astype('<f4');j=count(p);row={'frame':float(f),'actualNewSourceNonadjacentLocalContacts':len(j)}
 if len(j):
  row['actualContactSourceTrianglePairs']=[{'originalTriangleOrdinalA':int(tid[pairs[i,0]]),'originalTriangleOrdinalB':int(tid[pairs[i,1]]),'actualSourceVertexTripleA':list(map(int,T[pairs[i,0]])),'actualSourceVertexTripleB':list(map(int,T[pairs[i,1]]))} for i in j]
 result.append(row)
 if len(j) or f%32==0:print('MATURE',f,len(j),flush=True)
p=Q/'ACTUAL-PRIMARY-MATURE-ALL-SEASON-HALF-FRAME-WIND-TRIAL-V1.json'
with p.open('x') as h:json.dump({'kind':'Exact mature source static geometry all original seasonal half-frame wind, conservative whole-interval per-vertex amplitude pair set and exact same SAT, no native','actualNativeRawSHA256':H(P),'actualPrimaryCoupledKeyProofSHA256':H(proof),'actualAllSourceMatureHalfFrameDates':len(result),'actualConservativeNewSourceLocalTrianglePairs':len(pairs),'actualNewSourceAllMatureContacts':sum(q['actualNewSourceNonadjacentLocalContacts'] for q in result),'actualAllMatureFrames':result,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),flush=True)
