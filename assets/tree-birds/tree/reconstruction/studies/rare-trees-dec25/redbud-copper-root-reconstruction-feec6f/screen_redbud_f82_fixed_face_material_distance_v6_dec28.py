#!/usr/bin/env python3
"""Exact cached finite local contact check, no factory replay/no native.
One fixed host/shaft material distance restoration; retain negative proof."""
from pathlib import Path
import argparse,json
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_cold_f82_intrinsic_saddle_transport_v5_dec28 import actual_intrinsic_saddle
from redbud_cold_f82_fixed_face_material_distance_v6_dec28 import restore_fixed_face_material_distance
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists(),'new receipt')
 v5=HERE/'REDBUD-COLD-F82-INTRINSIC-SADDLE-V5-DEC28.json';oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(H(a.npz)=='68635032454af694fac752005483a4035159d0df493145fd2aec2cd3cc240a18' and H(v5)=='ac1ecdccca9863463bb98d846f5a8449bdfa5bdde747da490aaf30fb9799174e' and H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact actual sources')
 pairscan=onlyfn(oldscan,'pairscan');exact_sat=onlyfn(sat,'exact_sat');q=json.loads(v5.read_text())['bestCandidate']
 with np.load(a.npz,allow_pickle=False) as data:
  ids=data['original_source_ids'];r=data['original_raw_xyz'];x=data['original_cogrowth_xyz'];station=data['original_station_indices'];triids=data['original_triangle_ids'];T=data['original_triangle_vertex_ids']
 ix=np.full(99506,-1,int);ix[ids]=np.arange(len(ids));localT=ix[T];loc=np.flatnonzero(np.isin(T,station[16:48]).any(1))
 z,_=actual_intrinsic_saddle(r,x,ix[station]);need(F(z,'<f4')==q['actualGeometrySHA256'],'exact V5 geometry')
 def scan(g):
  h,b=pairscan(localT,np.ones(len(T),bool),loc,g,exact_sat)
  return {tuple(sorted(map(int,triids[v]))) for v in h},int(b)
 base,b0=scan(r);before,b1=scan(z);need(before-base==set(map(tuple,q['introducedVersusOriginal'])) and len(before-base)==7,'actual exact V5 seven pairs')
 y,record=restore_fixed_face_material_distance(r,z,ids,T,triids,station,sorted(before-base));new,b2=scan(y);intro=new-base
 report={'kind':'Actual cached original physical material distance correction on seven remaining V5 contact pairs; no factory replay/no native','npzSHA256':H(a.npz),'priorReceiptSHA256':H(v5),'sourceSHA256':H(HERE/'redbud_cold_f82_fixed_face_material_distance_v6_dec28.py'),'actualFiniteRows':len(ids),'actualFiniteTriangles':len(T),'actualMovedRingTriangles':len(loc),'actualBroadphasePairs':[b0,b1,b2],'actualPreviousIntroducedPairs':7,'actualNewIntroducedPairs':[list(v) for v in sorted(intro)],'actualNewVersusPrior':[list(v) for v in sorted(new-before)],'actualGeometrySHA256':F(y,'<f4'),'actualMaterialCorrection':record,'held':bool(intro),'uncomputedAerialScopeHeld':True,'nativeStarted':False,'fullSweptClearance':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('ACTUAL_FIXED_FACE',H(a.out),len(intro),len(new-before),flush=True)
if __name__=='__main__':main()
