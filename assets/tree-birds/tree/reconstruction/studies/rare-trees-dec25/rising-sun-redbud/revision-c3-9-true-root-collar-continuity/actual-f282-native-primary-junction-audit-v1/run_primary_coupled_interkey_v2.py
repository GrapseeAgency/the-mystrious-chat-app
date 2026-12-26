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
T=G.G.T;TF=G.G.TF;ST=G.G.start[TF];EN=G.G.end[TF];H0=float(sp['H'])
def bounds(q):
 z=q[:,2].astype(float);lift=np.clip(z/H0,0,1)**1.52;young=np.clip(z/.34,0,1)**1.64
 return lift[:,None]*np.array((.093,.043,.008))+young[:,None]*np.array((.0068,.0032,0.))+5e-6
def pairlist(f0,f1,X0,X1,Y0,Y1):
 ch=np.any(X0!=Y0,axis=1)|np.any(X1!=Y1,axis=1);moving=np.flatnonzero(ch[T].any(1))
 if not len(moving):return np.empty((0,2),int)
 stack=np.stack((X0,X1,Y0,Y1)).astype(float);lo=stack.min(0);hi=stack.max(0);b=bounds(hi);TL=(lo-b)[T].min(1);TH=(hi+b)[T].max(1);active=(ST<=f1)&(f0<EN);mv=moving[active[moving]]
 if not len(mv):return np.empty((0,2),int)
 near=np.flatnonzero(active&((TL<=TH[mv].max(0))&(TH>=TL[mv].min(0))).all(1));pairs=set()
 for m in mv:
  q=near[((TL[near]<=TH[m])&(TH[near]>=TL[m])).all(1)];q=q[~np.any(T[m,:,None]==T[q,None,:],axis=(1,2))]
  pairs.update((min(int(m),int(j)),max(int(m),int(j))) for j in q)
 return np.asarray(sorted(pairs),int).reshape(-1,2)
def source_eval(basis,lo,hi,r):
 q=basis+(lo-basis)*np.float32(1.-r)+(hi-basis)*np.float32(r)
 return q.astype('<f4')
def contacts(X,U,V,active):
 A=X[U].astype(float);B=X[V].astype(float);j=np.flatnonzero(active&((A.min(1)<=B.max(1)+1e-9)&(A.max(1)>=B.min(1)-1e-9)).all(1))
 return set(map(int,j[exact_sat(A[j],B[j])]))
segments=[];samples=0;all_dates=dates+[672]
for f0,f1 in zip(all_dates[:-1],all_dates[1:]):
 d0=min(f0,282);d1=min(f1,282);x0=old[d0];x1=old[d1];y0=new[d0];y1=new[d1];pairs=pairlist(f0,f1,x0,x1,y0,y1)
 if not len(pairs):continue
 U=T[pairs[:,0]];V=T[pairs[:,1]];idx=np.unique(np.r_[U.ravel(),V.ravel()]);U=np.searchsorted(idx,U);V=np.searchsorted(idx,V)
 first=x0[idx];last=x1[idx];nf=y0[idx];nl=y1[idx];oldbasis=old[1][idx];newbasis=new[1][idx];all_old=0;all_new=0;added=0;bad=[]
 for f in np.arange(f0,f1+.001,.5):
  r=0. if d0==d1 else float((f-f0)/(f1-f0));a0=source_eval(oldbasis,first,last,r);b0=source_eval(newbasis,nf,nl,r);a0+=redbud_wind_offsets(a0,f,H0);b0+=redbud_wind_offsets(b0,f,H0);valid=(ST[pairs[:,0]]<=f)&(f<EN[pairs[:,0]])&(ST[pairs[:,1]]<=f)&(f<EN[pairs[:,1]])
  oc=contacts(a0,U,V,valid);nc=contacts(b0,U,V,valid);all_old+=len(oc);all_new+=len(nc);added+=len(nc-oc);samples+=1
  if nc:
   kinds=[]
   for p0 in sorted(nc):
    i,j=pairs[p0];kinds.append({'sourceOwnersA':sorted(set(meta[v][0] for v in T[i])),'sourceOwnersB':sorted(set(meta[v][0] for v in T[j])),'actualOriginalVertexTripleA':list(map(int,T[i])),'actualOriginalVertexTripleB':list(map(int,T[j])),'newUninherited':p0 not in oc})
   bad.append({'frame':float(f),'oldContactPairs':len(oc),'newContactPairs':len(nc),'newUninheritedPairs':len(nc-oc),'actualTrianglePairs':kinds})
 segments.append({'sourceFromFrame':f0,'sourceToFrame':f1,'actualConservativeSourceTrianglePairs':len(pairs),'actualHalfFrameOldLocalContacts':all_old,'actualHalfFrameNewLocalContacts':all_new,'actualHalfFrameNewUninheritedContacts':added,'actualFailedNewLocalSampleWitnesses':bad})
 print('SEGMENT',f0,f1,'pairs',len(pairs),'old',all_old,'new',all_new,'added',added,'bad frames',len(bad),flush=True)
p=Q/'ACTUAL-PRIMARY-COUPLED-INTERKEY-WIND-TRIAL-V2.json'
with p.open('x') as h:json.dump({'kind':'Actual primary source material and dormant child correction + exact root crest, all affected original key intervals and mature half-frame exact source-like wind; no native or living organ proof','actualNativeRawSHA256':H(P),'actualSourceKeyPassSHA256':H(proof),'actualHalfFrameSampleCount':samples,'actualTotalInterkeyNewLocalContacts':sum(q['actualHalfFrameNewLocalContacts'] for q in segments),'actualTotalInterkeyUninheritedContacts':sum(q['actualHalfFrameNewUninheritedContacts'] for q in segments),'allActualSourceSegmentReports':segments,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),flush=True)
