#!/usr/bin/env python3
"""Native strict source expectation for actual new root collar, no native."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-8-deformed-host-continuity'
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from root_mapped_loft import RootMappedLoft
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
m=D/'SOURCE-CHECKPOINT-C3-9.json';j=J(m);assert all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in j['files'].items())
p=P/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json';assert H(p)=='2dc9523dfbeb00c2926a515326594f18a058c605f8278fee311deaace7725790';e=J(p)
proof=D/'proof/COMBINED-ACTUAL-ROOT-COLLAR-SOURCE-CONTINUITY-TRIAL-V2.json';z=J(proof);R=z['acceptedCompleteSourceGate'];assert H(proof)==j['actualRootSourceProofSHA256'] and R and not R['anyActualNewIntersectionsOrHeld']
p2=D/'src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json';pol=J(p2)
par=J(D/'proof/BUNDLED-PYTHON-ROOT-CONTINUITY-AUTHOR-PARITY.json')
e.update({'kind':'Actual C3.9 root collar source native stock expectation, prior exact C3.8 physical station and other wood source intact','sourceManifestName':m.name,'sourceManifestSHA256':H(m),'nativeFileStem':'Rising-Sun-Redbud-Cambial-Rootplate-C3-9-True-Root-Collar-Continuity','priorC38ExpectedStockSHA256':H(p),'actualRootContinuitySourceProofSHA256':H(proof),'actualRootPolicySHA256':H(p2),'actualOriginalRootCameraNewGeometrySourceProjectionNDC':par['actualOriginalRootCameraExactNewSourceProjectionNDC'],'actualRootOnlyProximalScopeVertices':z['maxEligibleProximalRootVertices'],'actualAllOtherWoodVerticesExact':z['actualAllOriginalOtherSourceVerticesNeverChanged'],'actualPriorC38NativeStockSHA256':'4c95ce4f6cc47bf48aa30d090291a97aa50e0e9ac5811e3c1220b046824ca641','newActualBarkAxisField':{'attribute':par['actualNewLocalBarkField']['attribute'],'sha256':par['actualNewLocalBarkField']['actualMatureFloat32SHA256'],'count':par['actualNewLocalBarkField']['actualRootAndAerialVertexCount'],'sharedGraftWitnesses':par['actualNewLocalBarkField']['actualSharedSourceGraftWitnessCount']},'nativeStarted':False})
e['oldAndNewSourceWoodPoseHashes']['new']=pol['exactCorrectedRootWoodPoseHashes']
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=RootMappedLoft(a,L,faces);recent={v['root']:v for v in R['allSourceDates'][-1]['roots']}
rr=[]
for q,g in G.roster.items():
 b,n,t=L[q];s=recent[q];rr.append({'axis':q,'actualSourceMovedVertexIndices':list(map(int,g['moved'])),'actualSourceHostSharedEdges':[list(map(int,v)) for v in g['hostEdges']],'actualSourceShaftSharedEdges':[list(map(int,v)) for v in g['shaftEdges']],'actualFirstOriginalBuriedRootChildRing':g['actualFirstBuriedChildRing'],'actualProtectedOuterRingIndex':g['firstUnchangedSharedOrOuterRing'],'actualRootTerminalIndices':list(range(b+n*(len(t)-1),b+n*len(t))),'previousMatureRootHostSeamDegrees':s['actualOldHostSeamDegrees'],'expectedCurrentMatureRootHostSeamDegrees':s['actualNewHostSeamDegrees'],'exactSourceMatureLocalNonadjacentTriangleContacts':s['newNonadjacentSourceTriangleContacts']})
assert sum(len(x['actualSourceMovedVertexIndices']) for x in rr)==1016 and all(x['exactSourceMatureLocalNonadjacentTriangleContacts']==0 for x in rr)
e['actualNativeAllFourRootProximalSurfaceWitnesses']=rr
f=Q/'EXPECTED-TRUE-ROOT-NATIVE-STOCK.json'
with f.open('x') as h:json.dump(e,h,indent=2,sort_keys=True);h.write(chr(10))
print(H(f),f.stat().st_size)
