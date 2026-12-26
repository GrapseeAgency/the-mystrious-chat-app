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
from primary_tiny_emergence_candidate_v2 import TinyDeparture
import itertools
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=TinyDeparture(a,L,faces,['arm/00','arm/01','arm/02','arm/03']);out=[]
for f,k in ((37,'arm/00'),(38,'arm/00'),(48,'arm/01'),(90,'arm/02'),(119,'arm/03')):
 x=deck[f];old_g=G.roster[k];G.roster[k]=G.entire_branch_local_scope(k,f);old=G.metrics(k,x,f);cand=[]
 for d,mar,warp,pow0,contr in itertools.product((.6,.85),(.025,.075),(.55,.85),(1.9,2.4),(.7,1.1)):
  q=(d,mar,warp,pow0,contr);y,info=G.tiny(k,x,f,*q)
  if y is None:continue
  z=G.metrics(k,y,f);m=z['allLocalSharedEdgeDihedralDegrees'];hs=z['sharedHostBoundaryDihedralDegrees'];rank=(m['over120'],m['over90'],hs['median'],m['mean']);cand.append((rank,q,z,info))
 cand.sort(key=lambda q:q[0]);trial=[];ok=[]
 for rank,params,z,info in cand[:12]:
  y,_=G.tiny(k,x,f,*params);oc,nc=G.contacts_before_after(k,x,y,f)
  r={'parameters':params,'actualOldVisibleBranchLocalNonadjacentContacts':len(oc),'actualNewVisibleBranchLocalNonadjacentContacts':len(nc),'actualNewUninheritedContacts':len(nc-oc),'actualNewSurfaceMeasures':z,'details':info};trial.append(r)
  if not nc:ok.append(r);break
 print('RESULT',f,k,'valid',len(cand),'min',min((r['actualNewVisibleBranchLocalNonadjacentContacts'] for r in trial),default=-1),'best',json.dumps(ok[0] if ok else trial[:1],sort_keys=True),flush=True)
 out.append({'frame':f,'axis':k,'actualTrialOptions':trial,'actualClearCandidates':ok,'actualOldSurfaceMeasure':old});G.roster[k]=old_g
p=Q/'ACTUAL-TINY-PRIMARY-BRANCH-DEPARTURE-PILOT-V2.json'
with p.open('x') as h:json.dump({'kind':'Actual earliest primary branch source reach, genuine existing topological shoot departure; source-only pilot, not complete dormant descendant coupling','actualNativeRawSHA256':H(P),'actualTrialWitnesses':out,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),flush=True)
