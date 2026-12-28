#!/usr/bin/env python3
"""Actual original 99 linked flowering host seats on saved historical
corrected mature wood. Original and axis-aligned calyx bodies compared
at original full bloom scale, all computed real wood polygons and both
fans. Any-roll radial exclusion, no assumed actual roll/wind.
"""
from pathlib import Path
import argparse,json
from math import cos,sin
import numpy as np
from audit_cercis_calyx_axis_actual_peer_contacts_dec29_v1 import load,H,need,B
from audit_cercis_actual_linked_flower_fruit_interaction_dec28_v1 import FlowerEnvelope
from cercis_fruit_roll_invariant_axial_radial_clearance_dec28_v2 import wood_gap
from cercis_calyx_corolla_axis_material_dec29_v1 import orient_points
HERE=Path(__file__).resolve().parent
def unit(x):return x/np.linalg.norm(x)
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 A=HERE/'CERCIS-ACTUAL-99-FRUIT-HOST-CLOCKS-V1-DEC28.json';Q=HERE/'CERCIS-ACTUAL-FLOWER-LOCAL-BUD-OPEN-CLOCK-V1-1-DEC28.json';G=B/'DISTAL-HOST-SEAT-POLICY.json'
 need(not a.out.exists() and H(a.npz)=='04604327a81a548d151abcd15f1078dc87d9f24326b8e0d7452fe0e9a82471fb' and H(A)=='f1ab0ac5dc6bc94fbb8d49ae0c13adfb9ece1e4ba39459d35b924fee852a9121' and H(Q)=='c7600b0f68427b37106e27e74c1b60c21edd81496a818586651beb33b76fe38e' and H(G)=='ec315d12cb7f0d386d1a55913b7b6c3b4f0ef267b2a52867a5fcd132fce42650','exact historical corrected wood and linked clock')
 gs=load();from true_host_seats import TrueHostSeats
 rv=list(json.loads(G.read_text())['collisionDeflectionPolicy'].values());need(len(rv)==1,'actual original rigid deflection');R=TrueHostSeats.rigid_rotation(rv[0][:3],rv[0][3])
 donors=[]
 for g,s in enumerate(gs):
  V=[];O=[];F=[]
  for i,r in enumerate(s.organs):
   th=i*2.399963+.29*g;z=unit(np.array((cos(th)*.63,sin(th)*.63,.66)));u=unit(np.cross(z,(0,0,1)));v=np.cross(z,u);o=orient_points(r['calyx'],r['center'],u,v,z)
   F.extend(tuple(len(V)+k for k in q) for q in r['faces']);V.extend(r['calyx']);O.extend(o)
  donors.append((FlowerEnvelope(np.asarray(V),F),FlowerEnvelope(np.asarray(O),F)))
 with np.load(a.npz,allow_pickle=False) as d:
  ids=d['original_ids'];wood=d['original_corrected_xyz'];fids=d['original_face_ids'];off=d['original_polygon_offsets'];flat=d['original_polygon_vertices']
 polys=[wood[np.searchsorted(ids,flat[l:h])].astype(float) for l,h in zip(off[:-1],off[1:])]
 lo=np.array([v.min(0) for v in polys]);hi=np.array([v.max(0) for v in polys])
 actual=json.loads(A.read_text())['actualOriginalFruitActorRows'];links={z['actualOriginalFruitRow']:(g,z) for g,q in enumerate(json.loads(Q.read_text())['actualSourceGroupSummaries']) for z in q['actualPreservedUniqueFruitLinks']}
 rows=[]
 for i,r in enumerate(actual):
  g,z=links[i];x=r['actualOriginalFruit'];f=z['actualOriginalFlowerActor'];need(x['owner']==f['owner'] and x['seat']==f['seat'] and x['normal']==f['normal'],'original flower host identity')
  oldhead=unit(np.asarray(x['axis'],float));head=unit(np.asarray(r['actualOriginalCorrectedHeading'],float));choices=[M for M in (np.eye(3),R) if np.linalg.norm(unit(M@oldhead)-head)<1e-12];need(len(choices)==1,'exact original correct host rotation')
  N=unit(choices[0]@np.asarray(f['axis'],float));P=np.asarray(r['actualOriginalHostSeatMatureXYZ'],float);s=float(f['scale']);normal=np.asarray(r['actualOriginalHostRadialOutward'],float)
  sets=[]
  for D in donors[g]:
   radius=D.radial_max(D.min,D.max)*s;start=P+N*D.min*s;end=P+N*D.max*s;L=np.minimum(start,end)-radius;H0=np.maximum(start,end)+radius
   near=np.flatnonzero(((lo<=H0)&(hi>=L)).all(1));potential=[]
   for k in near:
    V=polys[k];gaps=[]
    for fan in (0,1):
     W=V if fan==0 else np.roll(V,-1,axis=0);gg=[wood_gap(W[[0,j,j+1]],P,N,s,D) for j in range(1,len(W)-1)];gg=[q for q in gg if q is not None];gaps.append(min(gg) if gg else None)
    if any(v is not None and v<=1e-9 for v in gaps):potential.append({'originalWoodFaceID':int(fids[k]),'minimumRadialGapMByFan':gaps})
   sets.append((len(near),potential))
  p0={v['originalWoodFaceID'] for v in sets[0][1]};p1={v['originalWoodFaceID'] for v in sets[1][1]}
  rows.append({'linkedFruitRow':i,'actualFlowerGroup':g,'actualFlowerHostOwner':f['owner'],'actualOriginalFullScale':s,'actualRootInsideMarginM':r['actualOriginalHostInsideMarginM'],'actualFlowerHeadingDotHostNormal':float(N@normal),'actualOldPotentialFaces':sets[0][1],'actualNewPotentialFaces':sets[1][1],'actualIntroducedPotentialFaceIDs':sorted(p1-p0),'oldNewBroadCandidates':[sets[0][0],sets[1][0]]})
 report={'kind':'Actual 99 linked flowering seats, old/new true calyx body envelopes against computed historical corrected mature wood at original peak scale, all axial rolls; root seat physical historical witness; no invented roll','actualRows':rows,'computedWoodPolygons':len(polys),'oldPotentialFaceCount':sum(len(r['actualOldPotentialFaces']) for r in rows),'newPotentialFaceCount':sum(len(r['actualNewPotentialFaces']) for r in rows),'introducedPotentialFaceCount':sum(len(r['actualIntroducedPotentialFaceIDs']) for r in rows),'actualPositiveHostRootMargins':sum(r['actualRootInsideMarginM']>0 for r in rows),'fullAllFlowersUncomputedOtherWoodWindAndScaleTransitionPending':True,'potentialNotSAT':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('CERCIS_ACTUAL_LINKED_CALYX_HOST',H(a.out),report['oldPotentialFaceCount'],report['newPotentialFaceCount'],report['introducedPotentialFaceCount'],flush=True)
if __name__=='__main__':main()
