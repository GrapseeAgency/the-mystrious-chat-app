"""Distinct expanded anatomy route: include actual neighboring source ancestor material faces around the omitted original ancestor material
patch as literal virtual quads, measure intersection against all actual
selected descendant shaft facets, not imagined branch tangent or
artificial hole squeeze. No moved shaft, root, foliage or parent points.
Closed intersection is only eligible for later true aperture split.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris,intersect,weld_graph,bary
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','6aede6a7ae9c9625f71256705bc36a41848b61f10967ff82e24fa2d9ef1003ee'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','07bf2087f1ac1f4180b33d0b8fb7d456bd43626f306969f7e88ebb11a1dff51c')}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('radial',type=Path);p.add_argument('young',type=Path);p.add_argument('prior_cut',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.radial))==PINS[a.species],'exact source atlas and prior radial hold')
 q=json.loads(a.receipt.read_text());rad=json.loads(a.radial.read_text())
 need(a.species=='copper-beech' and H(a.young)=='7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943' and H(a.prior_cut)=='148c7c85631b6f78169eb4ef000bd0f51ee742458388d056fcf493093c0e822a','actual Copper open cut endpoints on old patch exterior boundary')
 young=json.loads(a.young.read_text());pr=json.loads(a.prior_cut.read_text());need(all(x['held'] for x in pr['actualRows']),'prior patch-only cut held')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact all original source arrays');ids=d['original_ids'];rows=[]
 for r in rad['actualRows']:
  f=r['actualFrame'];P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];base=r['actualOriginalFirstShaftRingIDs'][0];shaft=set(range(base,base+42));Q=r['actualOriginalOmittedAncestorQuads'];qids=q['target']
  for fan in (0,1):
   A=[];AL=[]
   for index,v in enumerate(Q):
    z=v[fan:]+v[:fan]
    for j in (1,2):
     t=[z[0],z[j],z[j+1]];ix=np.searchsorted(ids,t);need(np.array_equal(ids[ix],t),'actual virtual facet original IDs');A.append(P[ix]);AL.append(['virtual omitted ancestor patch',index,j-1,t])
   # Include actual original adjacent ancestor material shaft faces.
   rec=next(x for x in young['originalBranchesAndMaterialApertureRows'] if x['owner']==r['actualAncestorOwner']);base0=rec['originalFirstShaftIDs'][0];n=len(rec['originalFirstShaftIDs']);stations=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==r['actualAncestorOwner']);count=len(stations['actualMaterialStationCenters']);scope=set(range(base0,base0+count*n))
   E,EL=tris(P,ids,faces,fi,scope,fan);need(len(E)>0,'actual adjacent ancestor whole shaft material, not virtual')
   A=np.r_[np.asarray(A),E];AL += [['actual adjacent ancestor facet',j,jj,v] for j,jj,v in EL]
   B,BL=tris(P,ids,faces,fi,shaft,fan)
   need(len(A)>0 and len(B)>0,'actual distinct shaft source mesh facets')
   ii,jj=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-10)&(A.max(1)[:,None]>=B.min(1)[None]-1e-10)).all(2));segs=[];records=[]
   for i,j in zip(ii,jj):
    u=intersect(A[i],B[j])
    if u is None:continue
    ends=[]
    for x in u:
     ab=bary(x,A[i]);bb=bary(x,B[j]);need(ab is not None and bb is not None and np.linalg.norm(ab@A[i]-x)<1e-8 and np.linalg.norm(bb@B[j]-x)<1e-8,'exact actual ancestor/child facet material chart')
     ends.append({'actualXYZ':x.tolist(),'actualAncestorBarycentric':ab.tolist(),'actualChildBarycentric':bb.tolist()})
    segs.append(u);records.append({'actualAncestorVirtualPatchFaceAndVertices':AL[i],'actualOriginalChildFaceFanAndVertices':BL[j],'actualEndpoints':ends})
   graph=weld_graph(segs);rows.append({'actualFrame':f,'fan':fan,'actualOwner':qids,'actualVirtualAncestorMaterialQuads':Q,'actualExactOriginalSelectedChildShaftRangeIDs':[base,base+41],'actualOriginalChildFacetCount':len(B),'actualVirtualAncestorFacetCount':len(A),'actualBroadCandidatePairs':len(ii),'actualMeasuredCutSegments':records,'actualGraph':graph,'held':not graph['closedSingleMeasuredInterface'],'actualSourceShaftAndParentPositionsUnchanged':True})
 out={'kind':'Actual repaired ancestor material grid plus adjacent literal ancestor facets intersect literal mature original shaft, exact dual barycentric cut. Not source mutation, not complete root/branch weld. Prior failed radial seating and strict parent folds retained.','species':a.species,'actualPins':PINS[a.species],'actualYoungSourceSHA256':H(a.young),'actualPriorOpenCutSHA256':H(a.prior_cut),'actualRows':rows,'actualAllPriorPhysicalHoldsUnchanged':True,'nativeStarted':False};a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(x['actualFrame'],x['fan'],x['held'],len(x['actualMeasuredCutSegments']),x['actualGraph']['actualDegreeCounts']) for x in rows])
if __name__=='__main__':main()
