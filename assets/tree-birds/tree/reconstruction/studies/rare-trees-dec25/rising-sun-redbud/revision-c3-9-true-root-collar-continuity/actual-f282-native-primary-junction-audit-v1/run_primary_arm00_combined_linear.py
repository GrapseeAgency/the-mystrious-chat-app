from pathlib import Path
import hashlib,json,struct,mmap,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;sys.path.insert(0,str(D/'src'));import cambial_wood as C
from primary_aerial_geometry import PrimaryAerialGeometry
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
E=D/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';e=json.loads(E.read_text());n=e['expectedWoodVertices'];want=e['oldAndNewSourceWoodPoseHashes']['new']['282'];P=D/'sanitized-v1'/(e['nativeFileStem']+'.portable.blend');assert H(P)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73'
with P.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 o=12
 while o+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,o);i=o+24;j=i+z
  if c==b'DATA' and z==n*12 and hashlib.sha256(m[i:j]).hexdigest()==want:x=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy();break
  o=j
 else:raise AssertionError()
sp,a=C.grow_tree('rising-sun-redbud');F,M,L=C.wood_geom(a)
targets=[]
from primary_aerial_candidate_v2 import Candidate
import itertools
pilot=json.loads((Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json').read_text());targets=['arm/00','arm/01','arm/02','arm/03'];G=Candidate(a,L,F,targets);combined=x.copy()
for k,p in pilot['selectedPoliciesNotProductionReady'].items():
 y,_=G.loft(k,x,282,*p);combined[G.roster[k]['moved']]=y[G.roster[k]['moved']]
k='arm/00';results=[]
for params in itertools.product((.32,.45,.62,.82),(.025,.075),(.24,.38),(.32,),(.0,.25,.50,.75),(.32,),('linear',)):
 y,info=G.loft(k,combined,282,*params)
 if y is None:continue
 z=G.metrics(k,y,282);m=z['allLocalSharedEdgeDihedralDegrees'];hs=z['sharedHostBoundaryDihedralDegrees'];rank=(m['over120'],m['over90'],hs['median'],m['mean']);results.append((rank,params,z,info))
results.sort(key=lambda q:q[0]);print('arm00 valid',len(results),flush=True)
out=[];accepted=[]
for _,arg,z,info in results[:24]:
 y,_=G.loft(k,combined,282,*arg);oc,nc=G.contacts_before_after(k,x,y,282)
 pair=[]
 for A,B in sorted(nc):
  pair.append([sorted(set(M[i][0] for i in A)),sorted(set(M[i][0] for i in B))])
 r={'parameters':arg,'actualNewNonadjacentContacts':len(nc),'actualNewUninheritedContacts':len(nc-oc),'actualOldContacts':len(oc),'actualNewContactOwnerPairs':pair,'actualNewMeasures':z,'details':info};out.append(r)
 if not nc:
  accepted.append(r);print('PASS',json.dumps(r,sort_keys=True),flush=True)
  if len(accepted)>=3:break
 if len(out)%10==0:print('progress',len(out),min(q['actualNewNonadjacentContacts'] for q in out),flush=True)
p=Q/'ACTUAL-MATURE-PRIMARY-ARM00-COMBINED-LINEAR-PILOT.json'
with p.open('x') as f:json.dump({'kind':'Actual f282 source coupled primary branch 00 candidate; source only','actualCurrentMatureSourceSHA256':want,'priorAcceptedThreeBranchPilotSHA256':H(Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json'),'actualTrials':out,'actualNoContactPolicies':accepted,'nativeStarted':False},f,indent=2,sort_keys=True);f.write('\n')
print('OUTPUT',H(p),flush=True)
