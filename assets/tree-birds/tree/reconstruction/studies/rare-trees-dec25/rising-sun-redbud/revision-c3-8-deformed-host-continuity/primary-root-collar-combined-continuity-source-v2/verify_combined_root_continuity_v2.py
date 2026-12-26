#!/usr/bin/env python3
"""True combined actual Redbud root surface across exact saved source ages.
Preserve all prior indexed topology and exact outside proximal root geometry.
No native, no current author changes; fail if any new nonadjacent intersection.
"""
from pathlib import Path
import hashlib,json,sys,mmap,struct
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
sys.path[:0]=[str(D/'src'),str(D/'primary-root-collar-surface-study-v1'),str(D/'primary-root-collar-surface-study-v2'),str(D/'primary-root-collar-surface-study-v4')]
import cambial_wood as C
from root_loft import RootLoftGeometry
from root_mapped_loft import RootMappedLoft
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
E=J(D/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json');B=J(D/'native-deformed-host-stock-v5/NATIVE-DEFORMED-PINS.json');raw=D/'sanitized-v1'/(E['nativeFileStem']+'.portable.blend');need(H(raw)==B['neutralRawSHA256'],'exact C3.8 actual stock saved source geometry')
pi=[(D/'primary-root-collar-surface-study-v2/ACTUAL-PROXIMAL-ROOT-LOFT-PILOT.json','58c117a2b734b5f9281543b6620d83d0e5f913ae2402f984a7dd2b0e953a94b3'),(D/'primary-root-collar-surface-study-v3/ACTUAL-TWO-UNRESOLVED-ROOT-SUPPORT-LOFT-PILOT.json','37f3f3a4e79275f4b30f7e15bbe4c522119f1637dc5e7fdde4e04d4a72eb77f7'),(D/'primary-root-collar-surface-study-v4/ACTUAL-ROOT01-MEASURED-ANGULAR-CORRESPONDENCE-PILOT.json','c821d5323fd49cc9564cba196440f6406e50b53ce4058dea0379b6513ecb4c89')]
policy={}
for p,h in pi:
 need(H(p)==h,'exact prior collision-clear mature root source candidate')
 for r in J(p)['rootCandidateResults']:
  q=r['collisionClearMaturePilotCandidate']
  if q:need(not q['newlyAddedSourceTriangleIntersections'],'exact real source candidate zero new crossing');policy[r['root']]=q['options']
need(set(policy)=={'root/00','root/01','root/02','root/03'},'all four real root source candidates, no omission')
p=D/'primary-root-collar-combined-continuity-source-v1/ACTUAL-ROOT02-LATE-TRANSITION-CONTACT-SOLUTION.json';h='65d4bb093730e60152cd67235199809dad1e453c923c183312ff34b56feef881';need(H(p)==h,'exact earlier six genuine root02 transition crossings and mature root02 source solved')
q=J(p)['acceptedTargetedMappedRoot02Candidate'];need(q and all(not x['actualNewUnintendedSourceContacts'] for x in q['actualTargetedSourceDateContacts']),'exact corrected root02 source actual selected dates');policy['root/02']=q['actualMappedLoftOptions'];pi.append((p,h))
n=E['expectedWoodVertices'];dates=E['expectedWoodDates'];want={v:int(f) for f,v in E['oldAndNewSourceWoodPoseHashes']['new'].items()};poses={}
with raw.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as mm:
  p=12
  while p+24<=len(mm):
   k,j,ptr,sd,nr=struct.unpack_from('<4sIQii',mm,p);i=p+24;end=i+j
   if k==b'DATA' and j==n*12:
    f=want.get(hashlib.sha256(mm[i:end]).hexdigest())
    if f is not None:
     v=np.frombuffer(mm[i:end],dtype='<f4').reshape(n,3).copy()
     if f in poses:need(np.array_equal(poses[f],v),'actual duplicate old mesh/basis source identical')
     else:poses[f]=v
   if k==b'ENDB':need(j==0 and end==len(mm),'complete actual raw exact native readback');break
   p=end
need(sorted(poses)==dates,'all 35 actual exact native original source keys')
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=RootLoftGeometry(a,L,faces);A=RootMappedLoft(a,L,faces)
changed=np.unique(np.concatenate([g['moved'] for g in G.roster.values()]));outside=np.ones(n,bool);outside[changed]=False;need(len(changed)==sum(len(g['moved']) for g in G.roster.values()),'distinct root physical proximal vertex rosters no shared ambiguity')
def radius(k,x):
 b,n0,t=L[k];v=x[b:b+n0].astype(float);return float(np.max(np.linalg.norm(v-v.mean(0),axis=1)))
ref={k:radius(k,poses[282]) for k in policy}
def S(t):return float(np.clip(t,0.,1.)**2*(3.-2.*np.clip(t,0.,1.)))
results=[];thresholds=(.45,.65,.80)
for threshold in thresholds:
 records=[];failed=False
 for f in dates:
  x=poses[f];y=x.copy();rows=[];ws={}
  for k in sorted(policy):
   g=G.roster[k];w=S((radius(k,x)/ref[k]-threshold)/(1.-threshold));ws[k]=w
   if w<=0.:rows.append({'root':k,'actualMaturityWeight':0.,'originalYoungProximalRootKeptExact':True});continue
   pp,metrics=(A.mapped_loft(k,x,f,*policy[k]) if k in ('root/01','root/02') else G.loft(k,x,f,*policy[k]))
   if pp is None:
    rows.append({'root':k,'actualMaturityWeight':w,'actualPhysicalCandidateHeld':metrics});failed=True;continue
   idx=g['moved'];y[idx]=((1.-w)*x[idx].astype(float)+w*pp[idx].astype(float)).astype('<f4')
   rows.append({'root':k,'actualMaturityWeight':w,'actualMeasuredSupportingLoft':metrics})
  need(np.array_equal(x[outside],y[outside]),'all other actual root/trunk/aerial vertices untouched')
  for row in rows:
   k=row['root'];g=G.roster[k];w=ws[k]
   if not w or row.get('actualPhysicalCandidateHeld'):continue
   old,new=G.contacts_before_after(k,x,y,f);o=G.metrics(k,x,f);v=G.metrics(k,y,f)
   row.update({'oldNonadjacentSourceTriangleContacts':len(old),'newNonadjacentSourceTriangleContacts':len(new),'newlyAddedSourceTriangleContacts':len(new-old),'actualOldHostSeamDegrees':o['sharedHostBoundaryDihedralDegrees'],'actualNewHostSeamDegrees':v['sharedHostBoundaryDihedralDegrees'],'actualLocalNoDegenerateFaces':v['zeroLocalFaces']==0})
   if new-old or v['zeroLocalFaces']:failed=True
  rec={'frame':f,'exactOldWoodFloat32SHA256':F(x),'actualNewWoodFloat32SHA256':F(y),'allOutsideProximalRootGeometryByteExact':True,'roots':rows,'actualAnyNewSourceIntersectionOrHeldCandidate':any(r.get('actualPhysicalCandidateHeld') or r.get('newlyAddedSourceTriangleContacts',0) or r.get('actualLocalNoDegenerateFaces') is False for r in rows)}
  records.append(rec)
  if any(ws.values()):print('gate',threshold,'frame',f,'weights',list(round(w,2) for w in ws.values()),'new',sum(r.get('newlyAddedSourceTriangleContacts',0) for r in rows),'held',sum('actualPhysicalCandidateHeld' in r for r in rows),flush=True)
 results.append({'sourceRootRadiusMaturityThresholdFraction':threshold,'allSourceDates':records,'anyActualNewIntersectionsOrHeld':failed})
 if not failed:break
out={'kind':'Combined actual real proximal root geometry source continuity trial across exact native source wood key dates, no native author','sourceManifestSHA256':E['sourceManifestSHA256'],'actualOldNativeRawSHA256':B['neutralRawSHA256'],'actualMatureRootPolicy':policy,'allExactRootPilotEvidenceSHA256':{p.name:h for p,h in pi},'actualAllOriginalOtherSourceVerticesNeverChanged':int(np.count_nonzero(outside)),'maxEligibleProximalRootVertices':len(changed),'allExactSourceGrowthDates':dates,'actualAllGateTrials':results,'acceptedCompleteSourceGate':next((v for v in results if not v['anyActualNewIntersectionsOrHeld']),None),'nativeStarted':False,'limits':'Actual combined original indexed wood, only selected real proximal root collars and shaft before buried shared root children. Smooth source maturity tied to actual radius, retains original earliest tiny root pose before visible mature correction; deterministic exact nonadjacent fan triangle comparison at all stored source dates. Actual native and arbitrary subframe optics remain distinct.'}
p=Q/'COMBINED-ACTUAL-ROOT-COLLAR-SOURCE-CONTINUITY-TRIAL-V2.json'
with p.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write(chr(10))
print('FINAL',out['acceptedCompleteSourceGate'] is not None,H(p),p.stat().st_size,flush=True)
