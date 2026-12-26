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
from primary_aperture_surface_candidate import ApertureCandidate
import itertools
p1=Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json';p2=Q/'ACTUAL-MATURE-PRIMARY-ARM00-COMBINED-LINEAR-PILOT.json';policy=J(p1)['selectedPoliciesNotProductionReady'];policy['arm/00']=J(p2)['actualNoContactPolicies'][0]['parameters'];sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=ApertureCandidate(a,L,faces,sorted(policy));out=[]
for f,k in ((282,'arm/00'),(282,'arm/01'),(282,'arm/02'),(282,'arm/03'),(106,'arm/02'),(143,'arm/02'),(135,'arm/03'),(161,'arm/03'),(58,'arm/01'),(38,'arm/00')):
 x=deck[f];old=G.metrics(k,x,f);candidates=[]
 for pow0,contract,tan in itertools.product((1.4,1.9,2.4,3.),(.70,1.,1.35),(.0,.10)):
  y,info=G.solve(k,x,f,policy[k],pow0,contract,tan)
  if y is None:continue
  z=G.metrics(k,y,f);m=z['allLocalSharedEdgeDihedralDegrees'];hs=z['sharedHostBoundaryDihedralDegrees'];rank=(m['over120'],m['over90'],hs['median'],m['mean']);candidates.append((rank,(pow0,contract,tan),z,info))
 candidates.sort(key=lambda q:q[0]);result=[];ok=[]
 for rank,params,z,info in candidates[:10]:
  y,_=G.solve(k,x,f,policy[k],*params);oc,nc=G.contacts_before_after(k,x,y,f)
  r0={'parameters':params,'actualOldContacts':len(oc),'actualNewContacts':len(nc),'actualNewUninheritedContacts':len(nc-oc),'newSurfaceMeasures':z,'candidatePhysicalInfo':info};result.append(r0)
  if not nc:ok.append(r0);break
 print('RESULT',f,k,'valid',len(candidates),'min',min((q['actualNewContacts'] for q in result),default=-1),'best',json.dumps(ok[0] if ok else result[:1],sort_keys=True),flush=True)
 out.append({'frame':f,'axis':k,'actualTrialOptions':result,'actualClearCandidates':ok,'oldSurfaceMeasures':old})
p=Q/'ACTUAL-PRIMARY-APERTURE-FOLLOWING-SURFACE-PILOT.json'
with p.open('x') as h:json.dump({'kind':'Actual original physical source parent aperture bilinear surface-guided candidate, no native, source only','actualNativeRawSHA256':H(P),'allTrialWitnesses':out,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),flush=True)
