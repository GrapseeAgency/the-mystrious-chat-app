#!/usr/bin/env python3
"""Exact actual material map for new local parent skin, actual original
point ID/weight and actual old neighbor polygon source. No reconstructed
bark values until later guarded actual material closure."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,need
from copper_f166_local_material_skin_attribute_map_dec29_v1 import build
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'COPPER-F166-NEW-DISTAL-LOCAL-MATERIAL-SKIN-TOPOLOGY-V1-DEC29.json'
 need(not a.out.exists() and H(a.receipt)=='7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943' and H(a.npz)=='9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc' and H(prior)=='421ce15c35f942fd8280061544ec7ada2d883b44a2ab4bef77af9cc17172b263','exact original local topology source')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']}
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 faces=[tuple(flat[l:r].tolist()) for l,r in zip(off[:-1],off[1:])];rows,mat=build(raw,ids,faces,records)
 report={'kind':'Exact original material inheritance map of actual appended local Copper f166 parent skin, native material fields not yet executed','priorTopologyReceiptSHA256':H(prior),'actualSourceRows':rows,'actualNewFaceOriginalParentFaceIDs':[int(fids[i]) for i in mat],'actualAllNewCoordinatesByteExactBarycentricSource':True,'actualMaterialWeightsBoundedAndPartitionUnity':True,'actualNewPointCount':len(rows),'actualNewFaceCount':len(mat),'actualBarkFieldApplicationPending':True,'strictAndNativePending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_F166_LOCAL_SKIN_MATERIAL_MAP',H(a.out),len(rows),len(mat))
if __name__=='__main__':main()
