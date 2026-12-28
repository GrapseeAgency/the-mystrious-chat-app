#!/usr/bin/env python3
"""Provisional linear relative source shape interval between two actual
raw active Redbud ages. Same common-refined topology. Analytic minimum
projected triangle area throughout linear interpolation, and measured
intermediate aperture/child radius progression. Not original nonlinear
all-date source or strict contacts; actual original clocks preserved.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from redbud_f166_f282_common_material_skin_topology_dec29_v1 import stage,build,TOTAL
from audit_cercis_original_pea_corolla_morph_projected_geometry_dec28_v2_1 import min_area
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('young',type=Path);p.add_argument('mature',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'REDBUD-F166-F282-COMMON-MATERIAL-SKIN-TOPOLOGY-V1-DEC29.json'
 need(not a.out.exists() and H(a.receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.young)=='7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3' and H(a.mature)=='04604327a81a548d151abcd15f1078dc87d9f24326b8e0d7452fe0e9a82471fb' and H(prior)=='a838252064dafeaf0a91c6d6cb8b5060a23d1395f296470f739e47eaf3a07a4f','exact actual common refined endpoints')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']};st=[]
 for frame,path in ((166,a.young),(282,a.mature)):
  with np.load(path,allow_pickle=False) as d:
   if frame==166:ids=d['original_row_ids'];raw=d['source_xyz'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
   else:ids=d['original_ids'];raw=d['original_raw_xyz'];off=d['original_polygon_offsets'];flat=d['original_polygon_vertices']
  faces=[tuple(flat[l:r].tolist()) for l,r in zip(off[:-1],off[1:])];st.append(stage(ids,raw,faces,records))
 V,skin,bridge,rec=build(st);old=json.loads(prior.read_text());need([F(v,'<f4') for v in V]==[r['actualNewXYZSHA256'] for r in old['actualRows']] and [list(t) for t in skin]==old['actualCommonTopologySkinTriangles'],'exact actual common topology')
 points=[]
 for s,v in zip(st,V):
  pos={int(k):s['Y'][i].astype(float) for i,k in enumerate(s['ids'])};pos.update({TOTAL+i:v0.astype(float) for i,v0 in enumerate(v)});points.append(pos)
 A=np.asarray([[points[0][i] for i in t] for t in skin]);B=np.asarray([[points[1][i] for i in t] for t in skin]);area=min_area(A,B);held=np.flatnonzero(area<=1e-18)
 # Actual inner rim growth with child first shaft radius. Report both
 # principal extents, not merely major dimension or old fixed-material seat.
 inner=st[0]['rec']['newMaterialInnerIDs'];shaft=records['arm/03/00/00']['originalFirstShaftIDs'];a0=np.asarray([points[0][i] for i in inner]);a1=np.asarray([points[1][i] for i in inner]);b0=np.asarray([points[0][i] for i in shaft]);b1=np.asarray([points[1][i] for i in shaft]);rows=[]
 for f in np.linspace(0,1,101):
  rim=(1-f)*a0+f*a1;b=(1-f)*b0+f*b1;radius=float(np.mean(np.linalg.norm(b-b.mean(0),axis=1)));_,_,Q0=np.linalg.svd(rim-rim.mean(0),full_matrices=False);s=np.ptp((rim-rim.mean(0))@Q0[:2].T,axis=0);rows.append({'relativeMorph':float(f),'actualLinearCandidateShaftRadiusM':radius,'actualLinearCandidateInnerSpanM':s.tolist(),'minimumSpanToShaftDiameter':float(s.min()/(2*radius)),'maximumSpanToShaftDiameter':float(s.max()/(2*radius))})
 report={'kind':'Exact common source two-age relative linear skin interpolation study; original all-date source geometry not implied','priorCommonTopologySHA256':H(prior),'actualCommonSkinTriangleCount':len(skin),'actualAnalyticalProjectedMinimumAreaM2':float(area.min()),'heldTriangleRows':[{'triangle':int(i),'originalSourceIDs':list(skin[i]),'minimumProjectedAreaM2':float(area[i])} for i in held],'actualRelativeMorphApertureSamples':rows,'actualMinimumInnerSpanToShaftRatio':min(r['minimumSpanToShaftDiameter'] for r in rows),'actualSourceRadiusMonotone':all(rows[i+1]['actualLinearCandidateShaftRadiusM']>=rows[i]['actualLinearCandidateShaftRadiusM'] for i in range(len(rows)-1)),'held':bool(len(held)),'actualOriginalSourceIntermediateFramesNotComputed':True,'strictAndNativePending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n');print('REDBUD_COMMON_SKIN_LINEAR',H(a.out),len(held),report['actualMinimumInnerSpanToShaftRatio'],report['actualSourceRadiusMonotone'])
if __name__=='__main__':main()
