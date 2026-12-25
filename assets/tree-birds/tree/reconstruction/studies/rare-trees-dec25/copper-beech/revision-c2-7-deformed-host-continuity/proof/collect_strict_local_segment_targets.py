#!/usr/bin/env python3
"""Conservative exact multi-box host-volume separation of original source distal caps.
Each actual host swept segment's convex hull lies inside its two-ring box.
"""
from pathlib import Path
import numpy as np,sys,json,hashlib
from collections import defaultdict
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));import cambial_wood as C
from true_host_seats import TrueHostSeats
slug=D.parent.name;bee=slug=='copper-beech';P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
F=lambda x:hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest();H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=D/'proof/STRICT-ACTUAL-DETACHED-TARGETS.json';old=json.load(p.open());E=P/'native-juvenile-stock-v4/EXPECTED-STOCK-SEASONAL-READBACK.json';e=json.load(E.open())
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);owner=M.owner;dates=C.wood_frames(a)
sel=set(old['strictTargetAxes']);why=dict(old['sourceWitnessReasons']);mixed=defaultdict(list)
# Assigned host's own transition-volume bounds explicitly included, and
# all touching mixed-owner face boxes included as conservative extra.
for f in faces:
 ids=np.asarray(f[:-1],int);o=np.unique(owner[ids])
 if len(o)>1:
  for k in o:mixed[int(k)].append(ids)
ks=np.array([i for i,k in enumerate(M.keys) if not M.root[i] and not M.welded[i]],int)
statecache={};st={f:C.roots_at(a,f,statecache) for f in dates};del statecache;kin={};summary=[]
for f in dates:
 xyz=C.wood_at(a,L,f,st[f],kin);assert F(xyz)==e['expectedSavedWoodPoseFloat32SHA256'][str(f)]
 bounds={}
 for i,k in enumerate(M.keys):
  b,n=M.base[i],M.side[i];r=xyz[b:b+n*M.nring[i]].reshape(M.nring[i],n,3)
  rlo=r.min(axis=1);rhi=r.max(axis=1);lo=[*np.minimum(rlo[:-1],rlo[1:])];hi=[*np.maximum(rhi[:-1],rhi[1:])]
  if k in L.sockets:
   a0=L.sockets[k];rs=[xyz[a0['boundary']],*[xyz[j] for j in a0['transitionRings']],r[0]]
   for v,w in zip(rs,rs[1:]):
    lo.append(np.minimum(v.min(0),w.min(0)));hi.append(np.maximum(v.max(0),w.max(0)))
  for ids in mixed[i]:
   xyz0=xyz[ids];lo.append(xyz0.min(0));hi.append(xyz0.max(0))
  bounds[i]=(np.asarray(lo,float),np.asarray(hi,float))
 count=0
 for i in ks:
  k=M.keys[i];p0=M.parents[i]
  if C.birth_switch(a[k])>f or C.birth_switch(a[M.keys[p0]])>f:continue
  cap=xyz[M.base[i]:M.base[i]+M.side[i]];lo=cap.min(0);hi=cap.max(0);L0,H0=bounds[p0]
  g=np.linalg.norm(np.maximum(0.,np.maximum(lo-H0,L0-hi)),axis=1);gap=float(g.min())
  if gap>2e-5:
   sel.add(k);why.setdefault(k,[]).append({'frame':f,'strictActualCapOutsideEveryAssignedHostSourceSegmentAndCollarBoundsM':gap});count+=1
 summary.append({'frame':f,'nativeMatchedWoodSourceSHA256':F(xyz),'rigorousLocalSegmentSeparatedCaps':count})
 print(slug,f,'segment caps',count,'union',len(sel),flush=True)
z={'kind':'Actual exact old native-matched source local segment/transition box lower bound detached-cap target selection','sourceManifestSHA256':e['sourceManifestSHA256'],'earlierStrictGlobalTargetProofSHA256':H(p),'sourceDates':list(dates),'targetCount':len(sel),'strictTargetAxes':sorted(sel),'sourceWitnessReasons':why,'actualSourcePerDateSegmentBounds':summary,'rigorousEvidence':'A host real polygonal swept segment and transition collar volume are contained in conservative boxes of its successive actual source ring vertex sets; mixed-owner faces included. Positive child cap-box separation from every such assigned-host box proves actual cap physically separate from assigned parent, not a radius proxy. This does not prove the child touches no unrelated neighboring axis. Exact previous stored source pose SHA rederived at each date. No native process.'}
out=D/'proof'/'STRICT-LOCAL-SEGMENT-DETACHED-TARGETS.json'
with out.open('x') as h:json.dump(z,h,indent=2,sort_keys=True);h.write('\n')
print('FINAL',slug,len(sel),H(out))
