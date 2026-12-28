#!/usr/bin/env python3
"""Actual two active original raw Redbud ages, common skin face topology
and exact per-age parent source triangles. Test directed edge incidence
and actual facet plane errors both endpoints; full motion strict pending."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from redbud_f166_f282_common_material_skin_topology_dec29_v1 import stage,build,TOTAL
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('young',type=Path);p.add_argument('mature',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 prior=HERE/'REDBUD-ACTUAL-F166-F282-LOCAL-SKIN-COGROWTH-V1-DEC29.json'
 need(not a.out.exists() and H(a.receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.young)=='7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3' and H(a.mature)=='04604327a81a548d151abcd15f1078dc87d9f24326b8e0d7452fe0e9a82471fb' and H(prior)=='d7d0e2dc92555817cfe54ec6cb67ab6b8f0e980e334f8d06eafd29135ca27fe2','actual two original active source ages')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']};st=[];fps=[]
 for frame,path in ((166,a.young),(282,a.mature)):
  with np.load(path,allow_pickle=False) as d:
   if frame==166:ids=d['original_row_ids'];raw=d['source_xyz'];ff=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
   else:ids=d['original_ids'];raw=d['original_raw_xyz'];ff=d['original_face_ids'];off=d['original_polygon_offsets'];flat=d['original_polygon_vertices']
  faces=[tuple(flat[l:r].tolist()) for l,r in zip(off[:-1],off[1:])];st.append(stage(ids,raw,faces,records));fps.append((ff,faces))
 V,skin,bridge,rec=build(st);rows=[];replacement_ids=[int(fps[0][0][i]) for i,p in bridge]
 for j,(frame,s,v,(ff,faces)) in enumerate(zip((166,282),st,V,fps)):
  # Local face index differs by source-active subset, original IDs same.
  repl={int(np.searchsorted(ff,orig)):p for orig,(_,p) in zip(replacement_ids,bridge)};need(all(int(ff[k])==o for k,o in zip(repl,replacement_ids)),'actual original rewired face identities each age')
  allfaces=[repl.get(i,p) for i,p in enumerate(faces)]+skin;relevant=set(rec['actualOuterBoundaryIDs'])|set(range(TOTAL,TOTAL+len(v)));edges={}
  for p0 in allfaces:
   for x,y in zip(p0,p0[1:]+p0[:1]):
    if int(x) not in relevant or int(y) not in relevant:continue
    k=tuple(sorted((int(x),int(y))));edges.setdefault(k,[]).append((int(x),int(y)))
  faults=[{'edge':list(k),'occurrences':v0} for k,v0 in edges.items() if len(v0)!=2 or v0[0]!=tuple(reversed(v0[1]))]
  pos={int(k):s['Y'][i].astype(float) for i,k in enumerate(s['ids'])};pos.update({TOTAL+i:v0.astype(float) for i,v0 in enumerate(v)});raw={int(k):s['raw'][i].astype(float) for i,k in enumerate(s['ids'])};err=[];area=[]
  for tri,P in zip(skin,rec['actualTwoAgeFacetIDs']):
   X=np.asarray([pos[i] for i in tri]);T=np.asarray([raw[i] for i in P[j]]);n=np.cross(T[1]-T[0],T[2]-T[0]);d=np.linalg.norm(n);need(d>1e-16,'actual source parent facet nonzero')
   err.append(float(np.max(np.abs((X-T[0])@(n/d)))));area.append(float(np.linalg.norm(np.cross(X[1]-X[0],X[2]-X[0]))*.5))
  rows.append({'frame':frame,'actualNewVertexCount':len(v),'actualNewXYZSHA256':F(v,'<f4'),'actualOriginalXYZSHA256':F(s['Y'],'<f4'),'actualMinimumSkinAreaM2':min(area),'actualMaxParentPlaneErrorM':max(err),'actualDirectedEdgeFaultRows':faults,'held':bool(faults or max(err)>2e-7 or min(area)<=1e-18)})
 report={'kind':'Actual active f166/f282 local parent material common-refined topology, per-age exact source facets; no between-age strict or visual proof','priorActualCoGrowthReceiptSHA256':H(prior),'actualCommonTopologySkinTriangles':skin,'actualCommonRewiredOriginalFaceIDs':[[o,list(v)] for o,(_,v) in zip(replacement_ids,bridge)],'actualCommonMaterialMap':rec,'actualRows':rows,'held':any(r['held'] for r in rows),'actualOriginalBranchClockUnchanged':True,'intermediateAndNativeStrictPending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n');print('REDBUD_F166_F282_COMMON_SKIN',H(a.out),len(V[0]),len(skin),[(r['frame'],r['actualMaxParentPlaneErrorM'],len(r['actualDirectedEdgeFaultRows'])) for r in rows],report['held'])
if __name__=='__main__':main()
