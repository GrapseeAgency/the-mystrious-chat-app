#!/usr/bin/env python3
"""Exact three held linear source triangles; distinguish source parent
facet evolution from changing material chart. No candidate correction,
no gate change, not an actual intermediate frame claim."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from redbud_f166_f282_common_material_skin_topology_dec29_v1 import stage,build,TOTAL
from audit_cercis_original_pea_corolla_morph_projected_geometry_dec28_v2_1 import min_area
HERE=Path(__file__).resolve().parent
def chart_area(A,B):
 e=A[1]-A[0];g=A[2]-A[0];E=B[1]-B[0]-e;G=B[2]-B[0]-g
 def cross(x,y):return float(x[0]*y[1]-x[1]*y[0])
 c=np.array([cross(e,g),cross(E,g)+cross(e,G),cross(E,G)])
 sign=1 if c[0]>0 else -1;c*=sign
 t=[0.,1.];r=float(-c[1]/(2*c[2])) if c[2]>0 else -1
 if 0<r<1:t.append(r)
 return min(float(np.polynomial.polynomial.polyval(u,c))*.5 for u in t),sign
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('young',type=Path);p.add_argument('mature',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'REDBUD-F166-F282-COMMON-SKIN-LINEAR-COGROWTH-V1-1-DEC29.json';common=HERE/'REDBUD-F166-F282-COMMON-MATERIAL-SKIN-TOPOLOGY-V1-DEC29.json'
 need(not a.out.exists() and H(a.receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.young)=='7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3' and H(a.mature)=='04604327a81a548d151abcd15f1078dc87d9f24326b8e0d7452fe0e9a82471fb' and H(prior)=='8c8cdfe5770884427b4e543dd7b66e8490058b01edc59f9a206a440329bcbe51' and H(common)=='a838252064dafeaf0a91c6d6cb8b5060a23d1395f296470f739e47eaf3a07a4f','exact actual original source held three triangles')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']};st=[]
 for frame,path in ((166,a.young),(282,a.mature)):
  with np.load(path,allow_pickle=False) as d:
   if frame==166:ids=d['original_row_ids'];raw=d['source_xyz'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
   else:ids=d['original_ids'];raw=d['original_raw_xyz'];off=d['original_polygon_offsets'];flat=d['original_polygon_vertices']
  st.append(stage(ids,raw,[tuple(flat[l:r].tolist()) for l,r in zip(off[:-1],off[1:])],records))
 V,skin,bridge,rec=build(st);refs={r['newID']:r['baseMaterialStationWeights'] for r in rec['commonMaterialStationRows']};orig=json.loads(prior.read_text());need(len(orig['heldTriangleRows'])==3,'exact original held triangle roster')
 result=[]
 for h in orig['heldTriangleRows']:
  i=h['triangle'];t=skin[i];need(list(t)==h['originalSourceIDs'],'exact held topology IDs')
  chart=[]
  for s in st:chart.append(np.asarray([sum(s['coords'][k]*w for k,w in refs[v]) if v in refs else s['coords'][v] for v in t]))
  ch,sign=chart_area(*chart);facets=rec['actualTwoAgeFacetIDs'][i];parent=[]
  for f in sorted(set(tuple(x) for x in facets)):
   X=[s['raw'][s['ix'][list(f)]].astype(float) for s in st];mn=float(min_area(X[0][None],X[1][None])[0]);parent.append({'originalRawParentFacetIDs':list(f),'actualParentFacetLinearProjectedMinimumAreaM2':mn,'parentFacetHeld':mn<=1e-18})
  result.append({'actualCommonSkinTriangle':i,'actualOriginalSourceIDs':list(t),'actualPriorSkinMinimumProjectedAreaM2':h['minimumProjectedAreaM2'],'actualMaterialChartSignedMinimumAreaM_Rad':ch,'actualMaterialChartOrientationHeld':ch<=0,'actualOriginalParentFacetRows':parent})
 report={'kind':'Actual prior3 held common skin triangles: exact old parent facet evolution and actual persistent material chart diagnosis only','priorHeldReceiptSHA256':H(prior),'actualRows':result,'noGateChanged':True,'noNewVariant':True,'actualIntermediateOriginalSourcesStillPending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_COMMON_SKIN_THREE_HOLDS',H(a.out),[(r['actualMaterialChartOrientationHeld'],[x['parentFacetHeld'] for x in r['actualOriginalParentFacetRows']]) for r in result])
if __name__=='__main__':main()
