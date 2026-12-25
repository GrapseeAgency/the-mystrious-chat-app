#!/usr/bin/env python3
"""Only source detached caps with rigorous actual bounds separation are targets."""
from pathlib import Path
import hashlib,json,sys,time
import numpy as np
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));import cambial_wood as C
from true_host_seats import TrueHostSeats
slug=D.parent.name;bee=slug=='copper-beech';P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
F=lambda x:hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
H=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
E=P/'native-juvenile-stock-v4/EXPECTED-STOCK-SEASONAL-READBACK.json';e=json.load(E.open());S=P/'physical-distal-seat-audit-v1/EXACT-SOURCE-DISTAL-BASE-SEPARATION.json';s=json.load(S.open())
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);owner=M.owner;N=len(a);dates=C.wood_frames(a)
selected=set();why={};summary=[]
# Include every earlier rigorous source witnessed no surface intersection,
# even if its full assigned owner boxes overlap. Its source proof remains
# independently reproducible and is not merely the broad proxy census.
for r in s['dates']:
 for w in r['sourceWitnesses']:
  if w['actualVerifiedNoSourcePolygonSurfaceContact']:
   k=w['axis'];selected.add(k);why.setdefault(k,[]).append({'frame':r['frame'],'strictSourcePolygonAABBGapM':w['sourceFullChildToAssignedHostFaceAABBMinimumLowerBoundM']})
# Build conservative host polygon bounds from ALL its own source vertices
# plus EVERY mixed-owner face vertex. Inactive growth vertices may widen
# a box, making this test conservative, never a false positive separation.
extra=defaultdict if False else {}
for f in faces:
 ids=np.asarray(f[:-1],int);o=np.unique(owner[ids])
 if len(o)>1:
  for k in o:extra.setdefault(int(k),set()).update(map(int,ids))
ks=np.array([i for i,k in enumerate(M.keys) if not M.root[i] and not M.welded[i]],int);par=M.parents[ks]
cache={};states={f:C.roots_at(a,f,cache) for f in dates};del cache
kin={}
for f in dates:
 old=C.wood_at(a,L,f,states[f],kin);assert F(old)==e['expectedSavedWoodPoseFloat32SHA256'][str(f)]
 lo=np.full((N,3),np.inf);hi=np.full((N,3),-np.inf);np.minimum.at(lo,owner,old);np.maximum.at(hi,owner,old)
 for k,v in extra.items():
  t=old[np.asarray(sorted(v),int)];lo[k]=np.minimum(lo[k],t.min(0));hi[k]=np.maximum(hi[k],t.max(0))
 count=0;whole=0
 for i,p in zip(ks,par):
  k=M.keys[i]
  if C.birth_switch(a[k])>f or C.birth_switch(a[M.keys[p]])>f:continue
  cap=old[M.base[i]:M.base[i]+M.side[i]];cl=cap.min(0);ch=cap.max(0)
  gap=float(np.linalg.norm(np.maximum(0.,np.maximum(cl-hi[p],lo[p]-ch))))
  allgap=float(np.linalg.norm(np.maximum(0.,np.maximum(lo[i]-hi[p],lo[p]-hi[i]))))
  if gap>2e-5:
   selected.add(k);why.setdefault(k,[]).append({'frame':f,'strictSourceProximalCapOutsideCompleteConservativeAssignedParentBoxM':gap,'strictEntireChildAndAssignedParentBoxSeparationM':allgap});count+=1
   whole+=int(allgap>2e-5)
 summary.append({'frame':f,'oldNativeMatchedWoodSHA256':F(old),'strictActualCapBoundsSeparatedCount':count,'strictActualEntireBoundsSeparatedCount':whole})
 print(slug,f,'strict simple caps',count,'union',len(selected),flush=True)
z={'kind':'Exact old source actual detached proximal caps, no arbitrary broad correction','sourceManifestSHA256':e['sourceManifestSHA256'],'earlierStrictSourceProofSHA256':H(S),'sourceDates':list(dates),'exactTargetCount':len(selected),'strictTargetAxes':sorted(selected),'sourceWitnessReasons':why,'sourcePerDateStrictBounds':summary,'scope':'Conservative actual source named child cap disjoint from complete assigned-parent box, or prior exact polygon-box separation. Non-target old healthy branches are not re-centred; they inherit only their physically shifted ancestors. This is a strict selected subset, not all approximate proxy flags.'}
p=D/'proof'/'STRICT-ACTUAL-DETACHED-TARGETS.json'
with p.open('x') as f:json.dump(z,f,indent=2,sort_keys=True);f.write('\n')
print('FINAL',slug,len(selected),H(p))
