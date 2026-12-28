#!/usr/bin/env python3
"""Actual active same original raw Redbud source lineage f166 and f282.
The previous mature fruit-host cache retains all parent/child/bridge rows
needed for this one true newborn branch. Measure true radial source growth,
material aperture target, exact old exterior source. Rebuild local source
skin arithmetic only, not whole source graph/native. Fixed-parent-station
transport vs age-adaptive seat measured; no all-date/strict proof.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from redbud_f166_new_distal_local_material_skin_topology_dec29_v1 import make,OWNER
from cercis_fagus_local_skin_material_transport_dec29_v1 import material_rows,transport
HERE=Path(__file__).resolve().parent
def span(P):
 P=np.asarray(P,float);_,_,V=np.linalg.svd(P-P.mean(0),full_matrices=False);return np.ptp((P-P.mean(0))@V[:2].T,axis=0)
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('young',type=Path);p.add_argument('mature',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 m=HERE/'REDBUD-F166-LOCAL-MATERIAL-SKIN-ATTRIBUTE-MAP-V1-DEC29.json';t=HERE/'RISING-SUN-REDBUD-F166-LOCAL-SKIN-EXACT-PARENT-FACET-V1-DEC29.json';h=HERE/'CERCIS-ACTUAL-99-FRUIT-HOST-CLOCKS-V1-DEC28.json'
 need(not a.out.exists() and H(a.receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.young)=='7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3' and H(a.mature)=='04604327a81a548d151abcd15f1078dc87d9f24326b8e0d7452fe0e9a82471fb' and H(m)=='7614b8e82856c5b292276918c3518e4f6665b3f220a714ee9476934bcfcc2cfd' and H(t)=='29bbf479e51439a506a9ba880ba7577ead34ae85894cf0f4af8a004afcd76890' and H(h)=='f1ab0ac5dc6bc94fbb8d49ae0c13adfb9ece1e4ba39459d35b924fee852a9121','actual guarded young and cached original raw mature lineage')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']};r=records[OWNER];shaft=np.asarray(r['originalFirstShaftIDs'],int)
 actual=[]
 for frame,path in ((166,a.young),(282,a.mature)):
  with np.load(path,allow_pickle=False) as d:
   if frame==166:ids=d['original_row_ids'];raw=d['source_xyz'];ff=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
   else:ids=d['original_ids'];raw=d['original_raw_xyz'];ff=d['original_face_ids'];off=d['original_polygon_offsets'];flat=d['original_polygon_vertices']
  faces=[tuple(flat[l:r0].tolist()) for l,r0 in zip(off[:-1],off[1:])];Y,V,skin,rewire,rec=make(raw,ids,faces,records)
  oldshaft=raw[np.searchsorted(ids,shaft)].astype(float);rad=float(np.mean(np.linalg.norm(oldshaft-oldshaft.mean(0),axis=1)))
  # Exact new base topology unchanged; actual diameter and material seat
  # respond to original physical source child growth at each date.
  newspan=span(V[-len(r['originalBoundaryIDs']):]);outer=span(raw[np.searchsorted(ids,r['originalBoundaryIDs'])].astype(float))
  actual.append((ids,raw,ff,V,skin,rewire,rec,{'frame':frame,'actualOriginalFirstShaftRadiusM':rad,'actualOldOuterApertureSpanM':outer.tolist(),'actualAdaptiveInnerApertureSpanM':newspan.tolist(),'actualAdaptiveInnerToShaftDiameterRatio':float(newspan.max()/(2*rad)),'actualAdaptiveSourceRadiusM':rec['actualInnerTargetRadiusM'],'actualOriginalChildRows':rec['actualOriginalChildRows'],'actualRewiredOriginalFaceIDs':[[int(ff[i]),list(v)] for i,v in rewire],'actualNewMaterialSkinFaceCount':len(skin),'actualNewMaterialSkinVertexCount':len(V),'actualInnerMaterialParameters':rec['actualInnerMaterialParameter']}))
 a0,a1=actual;need(a0[4]==a1[4] and a0[7]['actualOriginalChildRows']==a1[7]['actualOriginalChildRows'] and a0[7]['actualRewiredOriginalFaceIDs']==a1[7]['actualRewiredOriginalFaceIDs'],'same new base topology and original child IDs across active source frames')
 vid,tri,w=material_rows(json.loads(m.read_text()),json.loads(t.read_text()));fixed=transport(a1[0],a1[1],tri,w);baseid=int(vid[0]);innerids=np.asarray(a0[6]['newMaterialInnerIDs'],int);fixedspan=span(fixed[innerids-baseid]);adaptive=a1[7]['actualAdaptiveInnerApertureSpanM'];rad=a1[7]['actualOriginalFirstShaftRadiusM']
 report={'kind':'Actual same lineage f166/f282 original raw active branch growth, adaptive local parent skin target and fixed material alternative, no between-key strict/native proof','youngRawReceiptSHA256':H(a.receipt),'matureActualRawBundleSHA256':H(a.mature),'actualMatureRawSourceCacheProvenanceSHA256':H(h),'actualTwoActiveSourceRows':[a0[7],a1[7]],'actualSourceBirthUnchanged':r['originalSwitch'],'actualFixedF166MaterialRimAtMatureSpanM':fixedspan.tolist(),'actualFixedMatureRimToShaftDiameterRatio':float(fixedspan.max()/(2*rad)),'actualAdaptiveMatureRimToShaftDiameterRatio':a1[7]['actualAdaptiveInnerToShaftDiameterRatio'],'actualChildRadiusGrowthRatio':a1[7]['actualOriginalFirstShaftRadiusM']/a0[7]['actualOriginalFirstShaftRadiusM'],'sameLocalBaseTopologyAndOriginalActorIDs':True,'actualExactFacetSubdivisionAcrossAgePending':True,'actualStrictAndNativePending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_ACTUAL_F166_F282_COGROWTH',H(a.out),report['actualChildRadiusGrowthRatio'],report['actualFixedMatureRimToShaftDiameterRatio'],report['actualAdaptiveMatureRimToShaftDiameterRatio'])
if __name__=='__main__':main()
