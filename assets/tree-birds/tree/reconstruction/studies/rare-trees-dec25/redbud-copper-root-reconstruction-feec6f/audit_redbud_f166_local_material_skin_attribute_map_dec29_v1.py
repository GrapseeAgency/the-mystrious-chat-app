#!/usr/bin/env python3
"""Exact actual material map for new local parent skin, actual original
point ID/weight and actual old neighbor polygon source. No reconstructed
bark values until later guarded actual material closure."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,need
from redbud_f166_local_material_skin_attribute_map_dec29_v1 import build
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'REDBUD-F166-NEW-DISTAL-LOCAL-MATERIAL-SKIN-TOPOLOGY-V1-DEC29.json'
 need(not a.out.exists() and H(a.receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.npz)=='7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3' and H(prior)=='61d8ace6fc638a2b9e05b0f1ede15e667e886057740ff8c36d34ed64e4614b49','exact original local topology source')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']}
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 faces=[tuple(flat[l:r].tolist()) for l,r in zip(off[:-1],off[1:])];rows,mat=build(raw,ids,faces,records)
 report={'kind':'Exact original material inheritance map of actual appended local Redbud f166 parent skin, native material fields not yet executed','priorTopologyReceiptSHA256':H(prior),'actualSourceRows':rows,'actualNewFaceOriginalParentFaceIDs':[int(fids[i]) for i in mat],'actualAllNewCoordinatesByteExactBarycentricSource':True,'actualMaterialWeightsBoundedAndPartitionUnity':True,'actualNewPointCount':len(rows),'actualNewFaceCount':len(mat),'actualBarkFieldApplicationPending':True,'strictAndNativePending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F166_LOCAL_SKIN_MATERIAL_MAP',H(a.out),len(rows),len(mat))
if __name__=='__main__':main()
