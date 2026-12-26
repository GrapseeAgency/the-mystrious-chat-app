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
p1=Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json';p2=Q/'ACTUAL-MATURE-PRIMARY-ARM00-COMBINED-LINEAR-PILOT.json';policy=J(p1)['selectedPoliciesNotProductionReady'];policy['arm/00']=J(p2)['actualNoContactPolicies'][0]['parameters'];sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=ApertureCandidate(a,L,faces,sorted(policy))
def radius(k,x):
 b,n,t=L[k];q=x[b:b+n].astype(float);return float(np.max(np.linalg.norm(q-q.mean(0),axis=1)))
def smooth(x):q=np.clip(x,0.,1.);return float(q*q*(3-2*q))
mature=deck[282]
def shape(k,r):
 w=smooth(r);return {'arm/00':(3.,1.35,0.),'arm/01':(1.9+.5*w,1.35,.10*(1-w)),'arm/02':(2.4,.7,0.),'arm/03':(3.-1.1*w,.7+.3*np.sin(np.pi*r),.10*w)}[k]
report=[]
for f in (173,183,205,226,240,248,282):
 x=deck[f];other=x.copy()
 for k in ('arm/01','arm/02','arm/03'):
  y,info=G.solve(k,x,f,policy[k],*shape(k,radius(k,x)/radius(k,mature)));assert y is not None;other[G.roster[k]['moved']]=y[G.roster[k]['moved']]
 k='arm/00';a0,_=G.loft(k,x,f,*policy[k]);a1,_=G.solve(k,x,f,policy[k],*shape(k,radius(k,x)/radius(k,mature)));assert a0 is not None and a1 is not None
 ids=G.roster[k]['moved'];ti=np.r_[G.roster[k]['first'],G.roster[k]['second']]
 assert np.array_equal(a0[np.setdiff1d(ids,ti)],a1[np.setdiff1d(ids,ti)])
 counts=[]
 for w in (0.,.25,.45,.60,.75,.85,.95,1.):
  y=other.copy();y[ids]=a0[ids];y[ti]=((1-w)*a0[ti].astype(float)+w*a1[ti].astype(float)).astype('<f4')
  oc,nc=G.contacts_before_after(k,x,y,f);z=G.metrics(k,y,f);counts.append({'blendApertureSurface':w,'actualNewContacts':len(nc),'actualNewUninheritedContacts':len(nc-oc),'actualHostSeamMedianDegrees':z['sharedHostBoundaryDihedralDegrees']['median'],'actualAllLocalMaxDegrees':z['allLocalSharedEdgeDihedralDegrees']['max']})
 print(f,[(q['blendApertureSurface'],q['actualNewContacts'],round(q['actualHostSeamMedianDegrees'],1)) for q in counts],flush=True)
 report.append({'frame':f,'actualMatureRadiusFraction':radius(k,x)/radius(k,mature),'actualTrials':counts})
p=Q/'ACTUAL-PRIMARY-ARM00-APERTURE-BLEND-AGE-PILOT.json'
with p.open('x') as h:json.dump({'kind':'Actual saved source local arm00 aperture transition weight trial, no native','actualNativeRawSHA256':H(P),'actualAllTrialWitnesses':report,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),flush=True)
