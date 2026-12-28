#!/usr/bin/env python3
"""Exact actual Copper f166 raw one-frame-old branch geometry arithmetic.
No strict SAT or new whole geometry proof. Existing old f111/other f166
negative evidence unchanged.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from copper_f166_actual_distal_branch_material_emergence_dec29_v1 import make,OWNER
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and H(a.receipt)=='7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943' and H(a.npz)=='9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc','actual exact guarded Copper f166 source')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']};need(q['species']=='copper-beech' and q['frame']==166,'actual original stage')
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 faces=[flat[l:r] for l,r in zip(off[:-1],off[1:])];y,r=make(raw,ids,faces,records)
 r0=records[OWNER];bd=np.asarray(r0['originalBoundaryIDs'],int);ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));P=y[ix[bd]].astype(float);_,_,V=np.linalg.svd(P-P.mean(0),full_matrices=False);span=np.ptp((P-P.mean(0))@V[:2].T,axis=0)
 actors=[a for a in q['actualAttachedLeafRows'] if a['originalRow']['owner']==OWNER];need(not any(a['originalScale']>0 for a in actors),'no actual positive leaves on corrected new branch')
 report={'kind':'Actual Copper f166 original distal branch rounded connected material arithmetic, no strict proof','actualOriginalReceiptSHA256':H(a.receipt),'actualOriginalBundleSHA256':H(a.npz),'actualMaterialCorrection':r,'actualCandidateBoundarySpanM':span.tolist(),'actualCandidateGeometrySHA256':F(y,'<f4'),'actualOriginalChildAttachedLeafRows':actors,'strictAndOldNormalAndAcrossAgePending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_F166_BRANCH_ARITHMETIC',H(a.out),span.tolist(),len(r['actualOriginalChildRows']))
if __name__=='__main__':main()
