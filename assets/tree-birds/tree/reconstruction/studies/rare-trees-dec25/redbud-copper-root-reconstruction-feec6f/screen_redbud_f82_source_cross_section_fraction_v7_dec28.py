#!/usr/bin/env python3
"""One actual two-contact original cross-section fraction correction.
Reads only existing exact saved NPZ; all strict finite moved-ring pairs
checked, no full model replay and no native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_cold_f82_intrinsic_saddle_transport_v5_dec28 import actual_intrinsic_saddle
from redbud_cold_f82_fixed_face_material_distance_v6_dec28 import restore_fixed_face_material_distance
from redbud_cold_f82_source_cross_section_fraction_v7_dec28 import restore_original_cross_fraction
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists(),'new receipt')
 v5=HERE/'REDBUD-COLD-F82-INTRINSIC-SADDLE-V5-DEC28.json';v6=HERE/'REDBUD-COLD-F82-FIXED-FACE-MATERIAL-DISTANCE-V6-DEC28.json';oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(H(a.npz)=='68635032454af694fac752005483a4035159d0df493145fd2aec2cd3cc240a18' and H(v5)=='ac1ecdccca9863463bb98d846f5a8449bdfa5bdde747da490aaf30fb9799174e' and H(v6)=='820b227f4fb65c441fb0ce6ed9bc103b99d22b7b1043799ca70a51a4845b300f' and H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','actual exact saved inputs')
 pairscan=onlyfn(oldscan,'pairscan');exact_sat=onlyfn(sat,'exact_sat');q5=json.loads(v5.read_text())['bestCandidate'];q6=json.loads(v6.read_text())
 with np.load(a.npz,allow_pickle=False) as d:
  ids=d['original_source_ids'];r=d['original_raw_xyz'];x=d['original_cogrowth_xyz'];station=d['original_station_indices'];triids=d['original_triangle_ids'];T=d['original_triangle_vertex_ids']
 ix=np.full(99506,-1,int);ix[ids]=np.arange(len(ids));localT=ix[T];loc=np.flatnonzero(np.isin(T,station[16:48]).any(1))
 z,_=actual_intrinsic_saddle(r,x,ix[station]);need(F(z,'<f4')==q5['actualGeometrySHA256'],'actual V5 geometry')
 y,_=restore_fixed_face_material_distance(r,z,ids,T,triids,station,q5['introducedVersusOriginal']);need(F(y,'<f4')==q6['actualGeometrySHA256'],'actual V6 geometry')
 def scan(g):
  h,b=pairscan(localT,np.ones(len(T),bool),loc,g,exact_sat)
  return {tuple(sorted(map(int,triids[v]))) for v in h},int(b)
 base,b0=scan(r);before,b1=scan(y);need(before-base==set(map(tuple,q6['actualNewIntroducedPairs'])),'exact actual two V6 residuals')
 cand,rec=restore_original_cross_fraction(r,y,ids,T,triids,station,sorted(before-base));new,b2=scan(cand);intro=new-base
 report={'kind':'Actual saved source original cross-plane edge fractions, one physically motivated correction; all finite moved-ring strict contacts','npzSHA256':H(a.npz),'priorV6ReceiptSHA256':H(v6),'sourceSHA256':H(HERE/'redbud_cold_f82_source_cross_section_fraction_v7_dec28.py'),'actualFiniteRows':len(ids),'actualFiniteTriangles':len(T),'actualMovedRingTriangles':len(loc),'actualBroadphasePairs':[b0,b1,b2],'actualPreviousIntroducedPairs':[list(v) for v in sorted(before-base)],'actualNewIntroducedPairs':[list(v) for v in sorted(intro)],'actualNewVersusPrior':[list(v) for v in sorted(new-before)],'actualGeometrySHA256':F(cand,'<f4'),'actualPhysicalCorrection':rec,'held':bool(intro),'uncomputedAerialScopeHeld':True,'nativeStarted':False,'fullSweptClearance':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('ACTUAL_CROSS_FRACTION',H(a.out),len(intro),len(new-before),flush=True)
if __name__=='__main__':main()
