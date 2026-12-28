#!/usr/bin/env python3
"""Read actual completed NPZ solely; no geometry generation or Blender.
The original run produced this NPZ after all geometry/pair scans, before
JSON serialization failed on np.int64. Preserve this original failure.
Recompute only original finite moved-ring local pairs from saved arrays.
"""
from pathlib import Path
import argparse,ast,hashlib,json
import numpy as np
HERE=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
F=lambda a,d:hashlib.sha256(np.asarray(a,dtype=d).tobytes()).hexdigest()
def need(c,s):
 if not c:raise RuntimeError(s)
def onlyfn(path,name):
 node=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
 ns={'np':np};exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),ns);return ns[name]
def main():
 a=argparse.ArgumentParser();a.add_argument('npz',type=Path);a.add_argument('out',type=Path);p=a.parse_args()
 need(not p.out.exists(),'new receipt output only')
 oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py'
 sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 recipe=HERE/'replay_redbud_f82_compact_station_v4_1_dec28.py'
 wit=HERE/'REDBUD-COLD-COGROWTH-SELECTED-ARM00-00-CONTACT-DEC28-V2.json'
 need(H(p.npz)=='68635032454af694fac752005483a4035159d0df493145fd2aec2cd3cc240a18','actual completed original NPZ changed')
 need(H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0','exact pairscan source')
 need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact SAT source')
 need(H(recipe)=='bbee625a99a72e6d205fd53920c41c3c83def0f43811abc5246d330f6d2c170c','exact failed report recipe')
 need(H(wit)=='59448b94741338a6d31fcf10e44670342afc006cb9fca533ce2bc733afd19a46','exact original held pair witness')
 w=json.loads(wit.read_text());pairscan=onlyfn(oldscan,'pairscan');exact_sat=onlyfn(sat,'exact_sat')
 with np.load(p.npz,allow_pickle=False) as q:
  ids=q['original_source_ids'];raw=q['original_raw_xyz'];y=q['original_cogrowth_xyz'];z=q['original_saddle_xyz'];station=q['original_station_indices'];triids=q['original_triangle_ids'];T=q['original_triangle_vertex_ids'];pairs=q['known_original_pair_ids'];hits=q['source_pair_hit']
 need(len(ids)==19990 and raw.shape==y.shape==z.shape==(19990,3) and station.shape==(72,) and len(triids)==len(T)==23198 and pairs.shape==(191,2) and hits.shape==(3,191),'actual source dimensions')
 need((np.diff(ids)>0).all() and (np.diff(triids)>0).all() and all(np.isfinite(q).all() for q in (raw,y,z)),'actual finite original indices')
 rr=station[16:48];inside=np.isin(ids,rr);need(inside.sum()==32 and np.array_equal(y[~inside],z[~inside]),'only 32 actual transition rows may change')
 ix=np.full(99506,-1,int);ix[ids]=np.arange(len(ids));localT=ix[T]
 need((localT>=0).all(),'exact finite source triangle rows')
 need(np.array_equal(pairs,np.unique(np.asarray(w['candidateIntroducedPairIDs']+w['priorIntroducedPairIDs'],int),axis=0)),'saved actual pair roster exact')
 tid=np.searchsorted(triids,pairs)
 need(np.array_equal(triids[tid],pairs),'actual old pair triangle indices in finite closure')
 def pairhits(geo):
  t=localT[tid];return exact_sat(geo[t[:,0]].astype(float),geo[t[:,1]].astype(float))
 recomputed=np.stack([pairhits(g) for g in (raw,y,z)])
 need(np.array_equal(recomputed,hits),'original saved actual pair hit readback mismatch')
 need(set(map(tuple,pairs[hits[1]&~hits[0]].tolist()))==set(map(tuple,w['candidateIntroducedPairIDs'])),'actual known 66 pair parity')
 loc=np.flatnonzero(np.isin(T,rr).any(1))
 def scan(g):
  h,b=pairscan(localT,np.ones(len(T),bool),loc,g,exact_sat)
  return {tuple(sorted(map(int,triids[r]))) for r in h},int(b)
 r0,b0=scan(raw);r1,b1=scan(y);r2,b2=scan(z)
 delta=np.linalg.norm(z[inside].astype(float)-y[inside].astype(float),axis=1)
 rows=lambda p:[list(v) for v in sorted(p)]
 report={'kind':'Actual completed compact source NPZ readback after original JSON serialization failure. No source replay.',
 'originalProcess':{'exit':1,'failure':'TypeError numpy.int64 during JSON serialization after NPZ write','receiptProducedByOriginal':False,'recipeSHA256':H(recipe)},
 'readbackNPZ':{'sha256':H(p.npz),'bytes':p.npz.stat().st_size},
 'exactOriginalGeometryAndPairIDsHashes':{'originalRowIDs':F(ids,'<i8'),'rawXYZ':F(raw,'<f4'),'cogrowthXYZ':F(y,'<f4'),'saddleXYZ':F(z,'<f4'),'originalTriangleIDs':F(triids,'<i8'),'originalTriangleVertices':F(T,'<i8'),'knownOriginalPairIDs':F(pairs,'<i8'),'knownOriginalPairHits':F(hits,'u1')},
 'frame':82,'owner':'arm/00/00','actualComputedRows':len(ids),'uncomputedRows':99506-len(ids),'actualStationOriginalIDs':station.tolist(),'actualOriginalOpeningExact':bool(np.array_equal(y[ix[station[:16]]],z[ix[station[:16]]])),'actualAllOutsideTransitionRowsExact':True,'actualTransitionRowsChanged':int(np.count_nonzero(delta)),'actualMaximumTransitionDisplacementM':float(delta.max()),
 'actualKnownPairCount':len(pairs),'actualSavedPairReadbackExact':True,'actualKnownPairHits':hits.sum(1).tolist(),'actualKnownNewAfterSaddle':pairs[hits[2]&~hits[0]].tolist(),'actualKnownNewAgainstPrior':pairs[hits[2]&~hits[1]].tolist(),
 'finiteRingScope':{'finiteActiveTriangles':len(T),'movedRingActiveTriangles':len(loc),'exactBroadphasePairCounts':[b0,b1,b2],'strictPairCounts':[len(r0),len(r1),len(r2)],'cogrowthNewVersusOriginal':rows(r1-r0),'saddleNewVersusOriginal':rows(r2-r0),'saddleNewVersusCogrowth':rows(r2-r1)},
 'fullGlobalGeometryParityNotExecuted':True,'uncomputedAerialPairScopeHeld':True,'fullSweptClearance':False,'nativeStarted':False,'artAccepted':False,'held':True}
 p.out.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
 print('ACTUAL_READBACK',H(p.out),'known hits',hits.sum(1).tolist(),'finite newly introduced',len(r1-r0),len(r2-r0),'new against V2',len(r2-r1),flush=True)
if __name__=='__main__':main()
