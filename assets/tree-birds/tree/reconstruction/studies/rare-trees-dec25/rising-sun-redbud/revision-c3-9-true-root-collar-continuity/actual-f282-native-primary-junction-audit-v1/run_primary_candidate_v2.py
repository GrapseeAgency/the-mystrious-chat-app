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
targets=['arm/00','arm/01','arm/02','arm/03'];G=Candidate(a,L,F,targets)
reports=[]
for k in targets:
 old=G.metrics(k,x,282);results=[]
 # small physical policy shortlist; no full scene repeated evaluation
 params=list(itertools.product((.45,.72),(.04,.13),(.24,.38),(.32,),(.75,),(.24,.38),('cubic','fair10','fair25')))
 for arg in params:
  y,info=G.loft(k,x,282,*arg)
  if y is None:continue
  z=G.metrics(k,y,282);m=z['allLocalSharedEdgeDihedralDegrees'];hs=z['sharedHostBoundaryDihedralDegrees'];rank=(m['over120'],m['over90'],hs['median'],m['mean'],m['max']);results.append((rank,arg,z,info))
 results.sort(key=lambda q:q[0]);print(k,'valid',len(results),'old host',old['sharedHostBoundaryDihedralDegrees'],flush=True)
 attempts=[];passed=[]
 for rank,args,z,info in results[:15]:
  y,_=G.loft(k,x,282,*args);oc,nc=G.contacts_before_after(k,x,y,282)
  r={'parameters':args,'newSurfaceMeasures':z,'actualOldLocalNonadjacentContacts':len(oc),'actualNewLocalNonadjacentContacts':len(nc),'actualNewUninheritedContacts':len(nc-oc),'details':info};attempts.append(r)
  if not nc:
   passed.append(r)
   if len(passed)>=3:break
 print(k,'best',json.dumps(passed[0] if passed else attempts[:1],sort_keys=True),flush=True)
 reports.append({'axis':k,'oldSurfaceMeasures':old,'allMeasuredTrialPolicies':attempts,'actualPassedNoContacts':passed})
# Combine best disjoint local corrections, check all corrected local faces
# against the entire corrected source; includes other changed branch surfaces.
allx=x.copy();selected={}
for g0 in reports:
 k=g0['axis'];pass0=g0['actualPassedNoContacts']
 if pass0:
  p=pass0[0]['parameters'];y,_=G.loft(k,x,282,*p);allx[G.roster[k]['moved']]=y[G.roster[k]['moved']];selected[k]=p
combined=[]
for k in selected:
 oc,nc=G.contacts_before_after(k,x,allx,282);combined.append({'axis':k,'actualNewContacts':len(nc),'actualNewUninheritedContacts':len(nc-oc)})
 print('COMBINED',combined[-1],flush=True)
out=Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json';r0={'kind':'Measured actual C3.9 stored f282 primary scaffold proximal geometry trial only; no organ corrections, no earlier age proof, no native launch','actualNativeRawSHA256':H(P),'actualOldExactMatureWoodSHA256':want,'allActualSourceLocalCollarPureTrials':reports,'selectedPoliciesNotProductionReady':selected,'actualCombinedCurrentFrameIntersections':combined,'nativeStarted':False}
with out.open('x') as f:json.dump(r0,f,indent=2,sort_keys=True);f.write('\n')
print('OUTPUT',H(out),flush=True)
