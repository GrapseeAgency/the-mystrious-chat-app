#!/usr/bin/env python3
"""Actual native Copper C2.9 raw same original source root anatomy audit.
Pure source candidate on independently verified actual f282 wood.
No new native, source author, or scene change."""
from pathlib import Path
import sys,hashlib,json,mmap,struct,collections
import numpy as np
Q=Path(__file__).resolve().parent;R=Q.parent;B=R.parent
sys.path.insert(0,str(R/'src'));sys.path.insert(0,str(Q))
import cambial_wood as C
from root_mapped_loft import RootMappedLoft
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
P=R/'sanitized-v1/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.portable.blend';assert H(P)=='204532b3be4069be6f7569d42686c31b4733b4867b58c7ef5ba271ac1a2a9cac'
stock=R/'proof-native-persistent-spray-v7/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.compact.inspect.json';assert H(stock)=='560229e51ff90b3cdf544a1d9501a94a82b1ea0844501233351c8dbec60dac7c'
E=B/'revision-c2-8-1-true-host-wind-agefill-lineage-fix/native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';assert H(E)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041'
e=J(E);n=e['expectedWoodVertices'];need={v:int(k) for k,v in e['oldAndNewSourceWoodPoseHashes']['new'].items()};deck={}
with P.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 pos=12
 while pos+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,pos);i=pos+24;j=i+z
  if c==b'DATA' and z==n*12:
   v=need.get(hashlib.sha256(m[i:j]).hexdigest())
   if v is not None:deck[v]=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy()
  if c==b'ENDB':assert j==len(m);break
  pos=j
assert sorted(deck)==e['expectedWoodDates'] and F(deck[282])=='39e3ba96a1112a4d0a957279e3cc80fed15e91b581876d043ebb804fbb2dbcda'
sp,a=C.grow_tree('copper-beech');faces,meta,L=C.wood_geom(a);assert len(meta)==n and len(faces)==e['expectedWoodPolygons']
G=RootMappedLoft(a,L,faces);x=deck[282];prior=B/'revision-c2-7-deformed-host-continuity/primary-root-collar-surface-study-v1/ACTUAL-SOURCE-PRIMARY-ROOT-COLLAR-PILOT.json';r0=J(prior);assert r0['exactCurrentF282WoodSourceSHA256']==F(x)
old={q['actualOriginalRootAxis']:q for q in r0['roots']};rows=[]
for k in G.roots:
 base=G.metrics(k,x,282);B0=base['sharedHostBoundaryDihedralDegrees'];assert B0==old[k]['oldExactSourceSurface']['sharedHostBoundaryDihedralDegrees'],('current actual native source root aperture matches old pilot',k,B0)
 opts=[]
 for cl in (.025,.075,.14):
  for mode,h,c in [('linear',.0,.0),('cubic',.43,.25),('cubic',.7,.35),('two-ring',.4,.36)]:
   for w in (.5,.75,1.):
    p=[cl,mode,h,c,w]
    try:y,info=G.mapped_loft(k,x,282,*p)
    except (AssertionError,RuntimeError):continue
    if y is None:continue
    v=G.metrics(k,y,282);b=v['sharedHostBoundaryDihedralDegrees'];A=v['allLocalSharedEdgeDihedralDegrees'];o=base['allLocalSharedEdgeDihedralDegrees']
    if v['zeroLocalFaces'] or b['median']>B0['median']*.90 or b['max']>=B0['max'] or A['mean']>o['mean']*1.08:continue
    # Prefer genuine reduction of both exposed host seam and local surface;
    # no root topological or grade claim before separate source contact.
    score=(B0['median']-b['median'])+.65*(B0['max']-b['max'])+.20*(o['mean']-A['mean']);opts.append((score,p,y,v,info))
 opts.sort(key=lambda q:-q[0]);tried=[];chosen=None
 for score,p,y,v,info in opts[:12]:
  oldc,newc=G.contacts_before_after(k,x,y,282);ids=G.roster[k]['moved'];outside=np.ones(len(x),bool);outside[ids]=False;assert np.array_equal(x[outside],y[outside])
  q={'actualParameters':p,'actualScore':float(score),'actualSourceOldLocalContactCount':len(oldc),'actualSourceNewLocalContactCount':len(newc),'actualNewUnintendedSourceContactCount':len(newc-oldc),'actualSurfaceMetrics':v,'actualNewLocalLoft':info,'actualMovedOriginalProximalSourceVertices':len(ids),'actualWholeOtherOriginalNativeWoodCoordinatesByteExact':True}
  tried.append(q)
  if not newc-oldc and len(newc)<=len(oldc):chosen=q;break
 rows.append({'actualOriginalRootAxis':k,'actualOldRealNativeSourceSurfaceMetrics':base,'actualOldLimitedPilotMatureCandidate':old[k]['collisionClearMaturePilotCandidate'],'actualMappedProximalRootCandidatesCoherentCount':len(opts),'actualTriedRootSourceContactChecks':tried,'actualChosenMatureSourceOnlyPilot':chosen})
 print(k,'actual old',B0['median'],B0['max'],'new',None if chosen is None else chosen['actualSurfaceMetrics']['sharedHostBoundaryDihedralDegrees'],'tried',len(tried),flush=True)
out={'kind':'Actual Copper C2.9 intact native root aperture geometry and source-only physically mapped proximal root pilot, no new native, grade or all-life claim','actualC29NativeRawSHA256':H(P),'actualC29IndependentNativeStockSHA256':H(stock),'actualExactAll23NativeWoodKeysVerified':True,'actualCurrentMatureNativeWoodSHA256':F(x),'actualPreviousRootPilotSHA256':H(prior),'actualRootSourceCount':len(rows),'actualMatureCollisionClearMeaningfulSourceCandidateCount':sum(q['actualChosenMatureSourceOnlyPilot'] is not None for q in rows),'actualEachRootSourceTrial':rows,'nativeStarted':False}
p=Q/'ACTUAL-C29-NATIVE-PRIMARY-ROOT-APERTURE-MAPPED-MATURE-PILOT-V1.json'
with p.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write('\n')
print('OUTPUT',H(p),out['actualMatureCollisionClearMeaningfulSourceCandidateCount'],flush=True)
