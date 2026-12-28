#!/usr/bin/env python3
"""Only exact saved NPZ, original finite moved-ring contact scope; no model
replay/native. One physical intrinsic-tissue transport and bounded convex
continuation along its single path. Retain all negative results."""
import argparse, json, hashlib
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_cold_f82_intrinsic_saddle_transport_v5_dec28 import actual_intrinsic_saddle
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists(),'new receipt')
 need(H(a.npz)=='68635032454af694fac752005483a4035159d0df493145fd2aec2cd3cc240a18','exact saved actual NPZ required')
 oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 prev=HERE/'REDBUD-COLD-F82-COMPACT-V4-1-ACTUAL-NPZ-READBACK-DEC28.json'
 need(H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4' and H(prev)=='cb12e1cbd10e5ee5e74a6d43165039538e054453c39189af95e568c358072121','exact strict contact sources and actual prior receipt')
 pairscan=onlyfn(oldscan,'pairscan');exact_sat=onlyfn(sat,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as q:
  ids=q['original_source_ids'];r=q['original_raw_xyz'];x=q['original_cogrowth_xyz'];station=q['original_station_indices'];triids=q['original_triangle_ids'];T=q['original_triangle_vertex_ids']
 ix=np.full(99506,-1,int);ix[ids]=np.arange(len(ids));localT=ix[T];loc=np.flatnonzero(np.isin(T,station[16:48]).any(1))
 need(len(T)==23198 and len(ids)==19990 and (localT>=0).all(),'original finite source scope')
 def scan(g):
  h,b=pairscan(localT,np.ones(len(T),bool),loc,g,exact_sat)
  return {tuple(sorted(map(int,triids[v]))) for v in h},int(b)
 base,b0=scan(r);prior,b1=scan(x);need(len(prior-base)==66,'replay actual prior finite pair roster')
 rows=[];best=None;bestset=None
 # A single measured physical target. Three intermediate points provide
 # one bounded continuation if the full endpoint transport is constrained.
 # No per-row arbitrary parameter sweeps, no relaxation of contact rules.
 for w in (1.,.75,.5,.25):
  y,rec=actual_intrinsic_saddle(r,x,ix[station],w);new,b=scan(y);intro=new-base;additional=new-prior
  row={**rec,'actualBroadphasePairs':b,'introducedVersusOriginal':[list(z) for z in sorted(intro)],'newVersusSavedCoGrowth':[list(z) for z in sorted(additional)],'actualGeometrySHA256':F(y,'<f4')}
  rows.append(row);print('INTRINSIC',w,len(intro),len(additional),flush=True)
  if best is None or (len(intro),len(additional))<(len(best['introducedVersusOriginal']),len(best['newVersusSavedCoGrowth'])):best=row;bestset=intro
  if not intro:break
 # Count exact contact pairs where neither side includes a moved ring:
 # by construction zero, because bounded predicate scans only moving
 # ring faces. Identify whether remaining pairs involve fixed aperture or
 # shaft triangles (vertices on real fixed endpoints in that triangle).
 fixedA=set(station[:16].tolist());fixedS=set(station[48:].tolist());moved=set(station[16:48].tolist())
 def role(t):
  v=set(T[np.searchsorted(triids,t)].tolist())
  return {'transition':bool(v&moved),'fixedAperture':bool(v&fixedA),'fixedShaft':bool(v&fixedS)}
 classified=[{'pair':list(p),'left':role(p[0]),'right':role(p[1])} for p in sorted(bestset)]
 report={'kind':'Actual saved NPZ intrinsic physical saddle correction; no source replay or native','npzSHA256':H(a.npz),'priorReceiptSHA256':H(prev),'correctionSourceSHA256':H(HERE/'redbud_cold_f82_intrinsic_saddle_transport_v5_dec28.py'),'originalFinitePairScope':{'rows':len(ids),'activeTriangles':len(T),'movingRingTriangles':len(loc),'priorIntroduced':len(prior-base),'priorBroadphase':[b0,b1]},'candidateTrials':rows,'bestCandidate':best,'bestIntroducedPairFixedBoundaryClassification':classified,'actualBestImprovement':66-len(bestset),'actualFullLocalClearance':not bestset,'held':bool(bestset),'uncomputedAerialScopeHeld':True,'fullSweptClearance':False,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('INTRINSIC_RECEIPT',H(a.out),len(bestset),flush=True)
if __name__=='__main__':main()
