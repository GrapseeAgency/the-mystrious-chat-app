#!/usr/bin/env python3
"""Actual source topology derivative: exact outer original parent geometry,
closed new skin/bridge edge incidence, actual new surface area. No old
normal gate relaxation, no strict contact/native claim.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from copper_f166_new_distal_local_material_skin_topology_dec29_v1 import make
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'COPPER-F166-ACTUAL-DISTAL-BRANCH-ORIENTATION-V1-DEC29.json'
 need(not a.out.exists() and H(a.receipt)=='7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943' and H(a.npz)=='9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc' and H(prior)=='39896217a011182944e9d4c4f72743ae9406bfac47d47399a0b70b61fd999023','exact original stage and prior held negatives')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']}
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 faces=[tuple(flat[l:r].tolist()) for l,r in zip(off[:-1],off[1:])];Y,V,skin,replaced,rec=make(raw,ids,faces,records)
 changed=dict(replaced);allfaces=[changed.get(i,p) for i,p in enumerate(faces)]+skin
 # Each directed relevant edge occurs exactly once in each direction:
 # old outer boundary parent↔skin, middle skin↔skin, inner skin↔bridge.
 relevant=set(rec['actualOldOuterBoundaryIDs'])|set(range(221272,221272+len(V)));edges={}
 for p in allfaces:
  for x,y in zip(p,p[1:]+p[:1]):
   if int(x) not in relevant or int(y) not in relevant:continue
   k=tuple(sorted((int(x),int(y))));edges.setdefault(k,[]).append((int(x),int(y)))
 interior={k:v for k,v in edges.items() if min(k)>=221272 or set(k)<=set(rec['actualOldOuterBoundaryIDs']) or max(k)>=221272}
 faults=[{'edge':list(k),'directedOccurrences':v} for k,v in interior.items() if len(v)!=2 or v[0]!=tuple(reversed(v[1]))]
 geometry={int(k):Y[i].astype(float) for i,k in enumerate(ids)};geometry.update({221272+i:v.astype(float) for i,v in enumerate(V)});checks=[]
 for fan in (0,1):
  area=[]
  for p in skin:
   p=p if fan==0 else p[1:]+p[:1]
   for j in range(1,len(p)-1):
    X=np.array([geometry[k] for k in (p[0],p[j],p[j+1])]);area.append(float(np.linalg.norm(np.cross(X[1]-X[0],X[2]-X[0]))*.5))
  checks.append({'fan':fan,'actualNewSkinTriangles':len(area),'actualMinAreaM2':min(area),'zeroAreaTriangleCount':sum(x<=1e-18 for x in area)})
 report={'kind':'Actual f166 new local parent skin topology on exact old material; original exterior preserved; held previous old-normal and strict gates remain','priorHeldReceiptSHA256':H(prior),'actualSourceReceiptSHA256':H(a.receipt),'actualCorrection':rec,'actualOriginalXYZSHA256':F(Y,'<f4'),'actualNewAppendedXYZSHA256':F(V,'<f4'),'actualNewSkinVertexCount':len(V),'actualNewSkinFaces':skin,'actualRewiredOriginalFaceIDs':[[int(fids[i]),list(p)] for i,p in replaced],'actualRelevantEdgeCount':len(interior),'actualEdgeIncidenceFaults':faults,'actualAreaChecks':checks,'held':bool(faults or any(r['zeroAreaTriangleCount'] for r in checks)),'strictOldNormalAndContactsPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_F166_LOCAL_MATERIAL_SKIN',H(a.out),len(V),len(skin),len(faults),report['held'])
if __name__=='__main__':main()
