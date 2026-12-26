#!/usr/bin/env python3
"""Exact historical C3.10.1 source geometry + bark parity into sparse,
readable local composition fixtures. No Blender/native launch, no source
recreation or edit of original sources."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-10-1-aperture-root-crest'
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
orig=P/'proof/verify_root_crest_actual_native_author_parity_v2.py';pol=P/'src/ROOT03-EXPOSED-CREST-POLICY.json'
m=J(P/'SOURCE-CHECKPOINT-C3-10-1.json');need={k:v for k,v in m['files'].items()};assert all(H(P/k)==v['sha256'] for k,v in need.items())
# Execute only sealed pure source parity before any writer in same script.
prefix=orig.read_text().split("policy={'kind':")[0]
ns={'__file__':str(orig),'__name__':'exact_pure_source_parity'};exec(compile(prefix,str(orig),'exec'),ns)
old,new,ob,nb,idx=ns['old'],ns['new'],ns['old_bark'],ns['nb'],ns['ids'];r=J(pol);dates=ns['dates'];ii=np.array(idx,int);bidx=np.flatnonzero(np.any(ob!=nb,axis=1))
assert len(ii)==260 and F(ob)==r['actualPreviousExactNativeRootBarkFieldSHA256'] and F(nb)==r['actualNewMatureBarkAxisFieldSHA256']
assert {str(f):F(old[f]) for f in dates}==r['actualAll35OldSourcePoseSHA256'] and {str(f):F(new[f]) for f in dates}==r['actualAll35NewSourcePoseSHA256']
assert all(np.array_equal(np.delete(old[f],ii,axis=0),np.delete(new[f],ii,axis=0)) for f in dates)
v=np.asarray([new[f][ii] for f in dates],dtype='<f4');g=D/'src/ROOT03-EXACT-LOCAL-COORDINATES.csv';h=D/'src/ROOT03-EXACT-BARK-DIFFERENCES.csv'
with g.open('x') as k:np.savetxt(k,v.reshape(len(dates),-1),delimiter=',',fmt='%.9g')
with h.open('x') as k:np.savetxt(k,np.column_stack((bidx,nb[bidx])),delimiter=',',fmt=['%d','%.9g','%.9g','%.9g'])
o=np.loadtxt(g,dtype='<f4',delimiter=',',ndmin=2).reshape(v.shape);a=np.loadtxt(h,dtype='f8',delimiter=',',ndmin=2);assert np.array_equal(o,v) and np.array_equal(a[:,0].astype(int),bidx) and np.array_equal(a[:,1:].astype('<f4'),nb[bidx])
assert len(set(ii.tolist()))==len(ii)
manifest={'kind':'Exact historical full C3.10.1 physical root03 crest and actual original mature bark axial field from same sealed C3.9 native source, comparable future C3.10-L parent after actual stock; no native','priorFullC3101SourceManifestSHA256':H(P/'SOURCE-CHECKPOINT-C3-10-1.json'),'priorFullC3101RootPolicySHA256':H(pol),'priorSourceParitySHA256':H(orig),'currentC310LSourceManifestSHA256':H(D.parent/'revision-c3-10-l-exact-c39-local-leaf-transfer/SOURCE-CHECKPOINT-C3-10-L.json'),'actualOriginalRootSourceVertexIndices':ii.tolist(),'actualOtherOriginalWoodVerticesExact':99246,'actual35OriginalSourceDates':dates,'actualOldFullOriginalWoodHashes':r['actualAll35OldSourcePoseSHA256'],'actualNewFullOriginalWoodHashes':r['actualAll35NewSourcePoseSHA256'],'actualExactSparseSourceCoordinateSHA256':F(v),'actualSparseSourceCSV':g.name,'actualSparseSourceCSVsha256':H(g),'actualBarkChangedOldOriginalVertexRows':len(bidx),'actualBarkChangedOriginalVertices':bidx.tolist(),'actualBarkSparseCoordinatesSHA256':F(nb[bidx]),'actualBarkSparseCSV':h.name,'actualBarkSparseCSVsha256':H(h),'actualOldBarkFieldSHA256':F(ob),'actualNewBarkFieldSHA256':F(nb),'actualAllOriginalAerialOrganOwnersAndClocksUnchanged':r['actualRootOnlySourceNoOrganOwnership'] and r['actualAllOriginalOrganDeckHashesFromC310RemainApplicable'],'actualSameOriginalCameraNewExposedRootWitness':r['actualNewExposedRootProjectionNDCMinMax'],'actualPriorHalfFrameContactProofSHA256':r['actualAffectedSourceInterkeyHalfFrameContactProofSHA256'],'actualPriorHalfFrameNewSourceContacts':r['actualAffectedSourceNewContacts'],'nativeStarted':False}
out=D/'src/EXACT-LOCAL-ROOT03-CREST-FIXTURES.json'
with out.open('x') as k:json.dump(manifest,k,sort_keys=True,indent=2);k.write(chr(10))
print(H(out),'wood',len(ii),'bark',len(bidx),'source bytes',g.stat().st_size+h.stat().st_size,flush=True)
