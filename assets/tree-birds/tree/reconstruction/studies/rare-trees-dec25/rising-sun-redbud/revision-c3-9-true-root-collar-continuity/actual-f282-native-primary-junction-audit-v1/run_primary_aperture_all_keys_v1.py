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
from primary_tiny_emergence_candidate_v2 import TinyDeparture
p1=Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json';p2=Q/'ACTUAL-MATURE-PRIMARY-ARM00-COMBINED-LINEAR-PILOT.json';policy=J(p1)['selectedPoliciesNotProductionReady'];policy['arm/00']=J(p2)['actualNoContactPolicies'][0]['parameters']
p3=Q/'ACTUAL-TINY-PRIMARY-BRANCH-DEPARTURE-PILOT-V2.json';tiny={ (q['frame'],q['axis']):q['actualClearCandidates'][0]['parameters'] for q in J(p3)['actualTrialWitnesses'] if q['actualClearCandidates']}
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=TinyDeparture(a,L,faces,sorted(policy))
def radius(k,x):
 b,n,t=L[k];q=x[b:b+n].astype(float);return float(np.max(np.linalg.norm(q-q.mean(0),axis=1)))
def smooth(x):q=np.clip(x,0.,1.);return float(q*q*(3-2*q))
mature=deck[282];out=[]
def shape(k,r):
 w=smooth(r)
 return {'arm/00':(3.,1.35,0.),'arm/01':(1.9+.5*w,1.35,.10*(1-w)),'arm/02':(2.4,.7,0.),'arm/03':(3.-1.1*w,.7+.3*np.sin(np.pi*r),.10*w)}[k]
for f in dates:
 x=deck[f];y=x.copy();rows=[];original_rosters={}
 for k in sorted(policy):
  if f<L.axis_birth[k]:continue
  r=radius(k,x)/radius(k,mature);reach=C.reach(a[k],f);params=shape(k,r)
  row={'axis':k,'actualMatureRadiusFraction':r,'actualSourceReach':reach}
  if (f,k) in tiny:
   original_rosters[k]=G.roster[k];G.roster[k]=G.entire_branch_local_scope(k,f);p,detail=G.tiny(k,x,f,*tiny[f,k]);row.update({'method':'tiny whole existing shoot','parameters':tiny[f,k]})
  elif f==38 and k=='arm/00':
   # This prior earliest candidate remains held while the distinct exact
   # physical clearance pilot runs. Original remains, no invented pass.
   p=None;detail={'heldPreviousTinySourceContactNotYetRepaired':True};row.update({'method':'held tiny'})
  else:
   p,detail=G.solve(k,x,f,policy[k],*params);row.update({'method':'actual host aperture','parameters':params})
  row['validCandidate']=p is not None;row['detail']=detail
  if p is not None:y[G.roster[k]['moved']]=p[G.roster[k]['moved']]
  rows.append(row)
 for row in rows:
  k=row['axis']
  if row['validCandidate']:
   oc,nc=G.contacts_before_after(k,x,y,f);row.update({'actualOldLocalContacts':len(oc),'actualCombinedLocalContacts':len(nc),'actualCombinedNewUninheritedContacts':len(nc-oc),'actualNewSurfaceMeasures':G.metrics(k,y,f)})
 for k,g in original_rosters.items():G.roster[k]=g
 out.append({'frame':f,'actualOriginalWoodSHA256':F(x),'actualCombinedCandidateSHA256':F(y),'rows':rows})
 print(f,[(r['axis'],r['method'],r['validCandidate'],r.get('actualCombinedLocalContacts')) for r in rows],flush=True)
p=Q/'ACTUAL-PRIMARY-APERTURE-COMBINED-ALL-KEY-TRIAL-V1.json'
with p.open('x') as h:json.dump({'kind':'Actual stored all source key pilot, tiny departure and actual parent-aperture surface mixed; prior exact root only, no dormant/organ coupling or full between-key pass','actualNativeRawSHA256':H(P),'sourceOriginalMatureBasePrimaryPolicy':policy,'allExactCurrentNativeSourceKeyTrials':out,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),flush=True)
