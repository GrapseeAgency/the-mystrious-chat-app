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
p1=Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json';p2=Q/'ACTUAL-MATURE-PRIMARY-ARM00-COMBINED-LINEAR-PILOT.json'
assert H(p1)=='db35763f59750e648353981bfe655c7e25d8b41e844b7a3d53daf7bdf9a8894a' and H(p2)=='1e67e12962e8f4d57174d23af9351cbb1144083cda3dab314b3bb73ceb23f9d3'
policy=J(p1)['selectedPoliciesNotProductionReady'];policy['arm/00']=J(p2)['actualNoContactPolicies'][0]['parameters'];sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=Candidate(a,L,faces,sorted(policy));mature=deck[282];out=[]
def radius(k,x):
 b,n,t=L[k];v=x[b:b+n].astype(float);return float(np.max(np.linalg.norm(v-v.mean(0),axis=1)))
for f in dates:
 x=deck[f];y=x.copy();rows=[]
 for k in sorted(policy):
  if f<L.axis_birth[k]:continue
  r=radius(k,x)/radius(k,mature);p,detail=G.loft(k,x,f,*policy[k]);row={'axis':k,'actualSourceFirstRingRadiusMaturityFraction':r,'actualSourceBranchReach':float(C.reach(a[k],f)),'actualValidFullPhysicalLoft':p is not None,'actualPhysicalDetails':detail}
  if p is not None:y[G.roster[k]['moved']]=p[G.roster[k]['moved']]
  rows.append(row)
 for row in rows:
  k=row['axis']
  if row['actualValidFullPhysicalLoft']:
   oc,nc=G.contacts_before_after(k,x,y,f);row.update({'actualOldNonadjacentContacts':len(oc),'actualCombinedFullLoftNonadjacentContacts':len(nc),'actualCombinedNewUninheritedContacts':len(nc-oc),'actualMatureGeometryMetricsNotOptical':G.metrics(k,y,f)})
 out.append({'frame':f,'actualOriginalWoodSHA256':F(x),'actualFullCandidateCombinedWoodSHA256':F(y),'rows':rows})
 print(f,[(q['axis'],round(q['actualSourceFirstRingRadiusMaturityFraction'],3),q['actualValidFullPhysicalLoft'],q.get('actualCombinedFullLoftNonadjacentContacts'),q.get('actualCombinedNewUninheritedContacts')) for q in rows],flush=True)
p=Q/'ACTUAL-PRIMARY-AERIAL-ALL-KEY-FULL-TRIAL-V1.json'
with p.open('x') as f:json.dump({'kind':'Actual 35 original stored native age source positions; full candidate primary branch loft trial, not accepted continuity','actualParentNativeSHA256':H(P),'actualSourceKeyFrames':dates,'sourceMatureCandidatePolicy':policy,'allDatedSourceTrials':out,'stillNoOrganCouplingOrBetweenKeyGate':True,'nativeStarted':False},f,indent=2,sort_keys=True);f.write('\n')
print('REPORT',H(p),flush=True)
