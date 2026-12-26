#!/usr/bin/env python3
"""Pure source mature trial from exact currently stored C3.8/C2.7 geometry.
Independent old actual collar angle and candidate surface checks only.
Do not modify or claim a new native scene. No edits to sealed source.
"""
from pathlib import Path
import hashlib,json,sys,time
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;sys.path.insert(0,str(D/'src'));sys.path.insert(0,str(Q))
import cambial_wood as C
from true_host_seats import TrueHostSeats
from root_collar_fairing import RootCollarGeometry
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
E=J(D/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json');p=D/E['sourceManifestName'];m=J(p);need(H(p)==E['sourceManifestSHA256'] and all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in m['files'].items()),'exact existing sealed source')
pol=J(D/'src/DISTAL-HOST-SEAT-POLICY.json');need(H(D/'src/DISTAL-HOST-SEAT-POLICY.json')==E['policySHA256'],'exact current true distal source seat')
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);f=282;st=C.roots_at(a,f);raw=C.wood_at(a,L,f,st);need(F(raw)==pol['exactPriorWoodPoseHashes'][str(f)],'exact stored source old pose');x,_=M.wood_pose(raw,st,pol['measuredSeatPolicy'],set(pol['selectedStrictDetachedAxes']),pol['collisionDeflectionPolicy']);need(F(x)==pol['exactCorrectedWoodPoseHashes'][str(f)],'exact currently authored source root geometry')
G=RootCollarGeometry(a,L,faces);moved=set();r=[]
options=[(mode,h,c,t) for mode,h,c in [('cubic',.38,.22),('cubic',.65,.34),('cubic',.85,.45),('two-ring',.18,.16),('two-ring',.28,.26),('two-ring',.40,.36),('first-ring',.18,0.),('first-ring',.32,0.)] for t in (.35,.65,1.)]
for k in G.roots:
 g=G.roster[k];idx=g['moved'];base=G.metrics(k,x,f);cands=[]
 for opt in options:
  y=x.copy();y[idx]=G.candidate(k,x,f,*opt);v=G.metrics(k,y,f);old=base['sharedHostBoundaryDihedralDegrees'];new=v['sharedHostBoundaryDihedralDegrees'];p0=base['allLocalSharedEdgeDihedralDegrees'];p1=v['allLocalSharedEdgeDihedralDegrees'];s0=base['shaftBoundaryDihedralDegrees'];s1=v['shaftBoundaryDihedralDegrees']
  if v['zeroLocalFaces'] or not new['mean']<old['mean']*.94 or new['max']>old['max']+1. or p1['mean']>p0['mean']*1.08 or s1['mean']>s0['mean']*1.2:continue
  score=old['mean']-new['mean']+.20*(p0['mean']-p1['mean'])+.15*(old['max']-new['max'])+.75*(old['over120']-new['over120'])
  cands.append((score,opt,v,float(np.max(np.linalg.norm(y[idx].astype(float)-x[idx].astype(float),axis=1)))))
 cands.sort(reverse=True,key=lambda q:q[0]);scored=[]
 # Actual collision computation for every local candidate only until a
 # collision-clear meaningful candidate found. Baseline is not waived.
 for score,opt,v,disp in cands:
  y=x.copy();y[idx]=G.candidate(k,x,f,*opt);old,new=G.contacts_before_after(k,x,y,f)
  item={'options':list(opt),'score':float(score),'surface':v,'maximumLocalTransitionVertexShiftM':disp,'oldNonadjacentLocalSourceTriangleIntersections':len(old),'newNonadjacentLocalSourceTriangleIntersections':len(new),'newlyAddedSourceTriangleIntersections':len(new-old),'removedSourceTriangleIntersections':len(old-new)}
  scored.append(item)
  if not new-old and len(new)<=len(old):break
 passing=next((t for t in scored if t['newlyAddedSourceTriangleIntersections']==0 and t['newNonadjacentLocalSourceTriangleIntersections']<=t['oldNonadjacentLocalSourceTriangleIntersections']),None)
 r.append({'actualOriginalRootAxis':k,'originalSharedHostBoundaryEdges':len(g['hostEdges']),'oldExactSourceSurface':base,'candidateCountWithInitialCoherentMetrics':len(cands),'actualScoredCollisionCandidates':scored,'collisionClearMaturePilotCandidate':passing})
 print(slug,k,'old',base['sharedHostBoundaryDihedralDegrees'],'new',None if passing is None else passing['surface']['sharedHostBoundaryDihedralDegrees'],'attempts',len(scored),flush=True)
z={'kind':'Actual exact current source primary-root collar mature topology/dihedral and limited local candidate pilot only; no source/native modification','species':slug,'sourceManifestSHA256':E['sourceManifestSHA256'],'exactCurrentF282WoodSourceSHA256':F(x),'sourceRootCollarTransitionCandidateSHA256':H(Q/'root_collar_fairing.py'),'actualAllOriginalWeldedPrimaryRootCollarCount':len(r),'candidateMeaningfulCollisionClearMatureCount':sum(q['collisionClearMaturePilotCandidate'] is not None for q in r),'frames':[282],'roots':r,'constraints':'Actual adjacent parent tangents, original shaft-ring tangent, only two existing cambial transition rings move. All source ring/roots/stem/trunk/aerial/organ station tissue exact. Existing local self-intersection source pairs counted; no new pair accepted (including nonadjacent direct parent and same-axis). No actual native or optical, no full all-date proof yet.'}
p=Q/'ACTUAL-SOURCE-PRIMARY-ROOT-COLLAR-PILOT.json'
with p.open('x') as h:json.dump(z,h,indent=2,sort_keys=True);h.write('\n')
print('FINAL',slug,z['candidateMeaningfulCollisionClearMatureCount'],H(p),p.stat().st_size,flush=True)
