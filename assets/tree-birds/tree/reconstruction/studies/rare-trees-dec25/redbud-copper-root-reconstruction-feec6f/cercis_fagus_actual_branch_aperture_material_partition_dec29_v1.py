"""Partition real intersected source triangles into exact dual-chart
regions. Retain the exterior region on each parent/daughter material
triangle, preserving the measured seam vertex IDs. This is local
pre-weld topology; unaffected triangles, full mesh occupancy,
material attribute transfer, rounding and continuous age remain held."""
import argparse,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,need
PINS={'rising-sun-redbud':'fd5dc7096a3262b4a5ce5d722a9382184bf9fa6bc3a973d810788dc8f86e000b','copper-beech':'a4c3111188e8d41683264960bdca6149bee5986049dee199f072548b6caa30d5'}
def area(v):
 return .5*sum(x[0]*y[1]-y[0]*x[1] for x,y in zip(v,v[1:]+v[:1]))
def partition(key,source_ids,edges):
 pts={f'v:{source_ids[0]}':np.array([0.,0.]),f'v:{source_ids[1]}':np.array([1.,0.]),f'v:{source_ids[2]}':np.array([0.,1.])}
 graph=set();side={};h=[]
 for i,j,b0,b1,s in edges:
  for x,b in [(i,b0),(j,b1)]:
   k=f's:{x}';v=np.asarray(b)[1:]
   if k in pts and np.linalg.norm(pts[k]-v)>1e-8:h.append('same material chart endpoint inconsistent')
   pts[k]=v
  u,v=f's:{i}',f's:{j}';edge=tuple(sorted((u,v)));graph.add(edge)
  if (u,v) in side and side[u,v]!=s:h.append('dual chart directed side inconsistent')
  side[u,v]=s;side[v,u]=not s
  if min(np.linalg.norm(pts[u]-p) for k,p in pts.items() if k!=u)<1e-12 or min(np.linalg.norm(pts[v]-p) for k,p in pts.items() if k!=v)<1e-12:h.append('seam endpoint coincides with distinct chart token')
 # Subdivide real source triangle boundary by measured source-edge points.
 for i in range(3):
  j=(i+1)%3;a=f'v:{source_ids[i]}';b=f'v:{source_ids[j]}';A=pts[a];B=pts[b];D=B-A;l=float(D@D);sub=[]
  for k,P in pts.items():
   t=float((P-A)@D/l);cross=abs(float(D[0]*(P-A)[1]-D[1]*(P-A)[0]))
   if cross<=1e-8 and -1e-8<=t<=1+1e-8:sub.append((t,k))
  sub.sort()
  for (_,u),(_,v) in zip(sub,sub[1:]):
   if u!=v:graph.add(tuple(sorted((u,v))))
 adj={k:[] for k in pts}
 for u,v in graph:adj[u].append(v);adj[v].append(u)
 for k,ne in adj.items():ne.sort(key=lambda v:math.atan2(*(pts[v]-pts[k])[::-1]))
 if any(len(v)<2 for v in adj.values()):h.append('isolated or dangling material segment')
 directed={(u,v) for u,v in graph}|{(v,u) for u,v in graph};regions=[];covered=set()
 for start in sorted(directed):
  if start in covered:continue
  cur=start;poly=[]
  for _ in range(len(directed)+1):
   if cur in covered:
    if cur!=start:h.append('material halfedge revisited before cycle')
    break
   covered.add(cur);u,v=cur;poly.append(u)
   nxt=adj[v][(adj[v].index(u)-1)%len(adj[v])];cur=(v,nxt)
  else:h.append('material halfedge walk did not close')
  if len(poly)<3 or len(poly)!=len(set(poly)):continue
  signed=area([pts[k] for k in poly])
  if signed<=1e-12:continue
  labels=[side[u,v] for u,v in zip(poly,poly[1:]+poly[:1]) if (u,v) in side]
  if not labels or len(set(labels))!=1:h.append('material region no unique exterior side')
  regions.append({'actualRegionVertices':poly,'actualBarycentricArea':signed,'actualOutside':bool(labels and all(labels)),'actualSeamBoundaryEdges':[[u,v] for u,v in zip(poly,poly[1:]+poly[:1]) if (u,v) in side]})
 total=sum(x['actualBarycentricArea'] for x in regions)
 if abs(total-.5)>1e-8:h.append('partition does not cover original triangle area exactly')
 return {'actualOriginalSourceTriangle':key,'actualOriginalTriangleVertices':source_ids,'actualMaterialChartXY':{k:v.tolist() for k,v in pts.items()},'actualChartRegions':regions,'actualTotalBarycentricArea':total,'held':bool(h),'actualHolds':sorted(set(h))}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('chart',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and H(a.chart)==PINS[a.species],'exact prior actual dual material chart')
 q=json.loads(a.chart.read_text());rows=[]
 for r in q['actualRows']:
  if r['held']:
   rows.append({'frame':r['frame'],'fan':r['fan'],'daughter':r['daughter'],'held':True,'reason':'prior missing/transverse-hold interface unchanged'});continue
  parts={}
  for e in r['actualSeamDualMaterialEdges']:
   i=e['fromSourceSeamVertex'];j=e['toSourceSeamVertex']
   for x in e['actualDualChartSegmentRows']:
    b0,b1=x['actualEndpointMaterialBarycentrics']
    if i>j:b0,b1=b1,b0
    for owner,label,b,s in [('parent','actualParentFaceFanAndVertices','actualParentBarycentric','actualParentOutsideOnLeft'),('child','actualChildFaceFanAndVertices','actualChildBarycentric','actualChildOutsideOnLeft')]:
     z=x[label];key=(owner,z[0],z[1],tuple(z[2]));parts.setdefault(key,set()).add((i,j,tuple(b0[b]),tuple(b1[b]),x[s]))
  arr=[]
  for key,edges in sorted(parts.items()):
   rec=partition([key[0],key[1],key[2]],list(key[3]),sorted(edges));arr.append(rec)
  ec={}
  for x in arr:
   for reg in x['actualChartRegions']:
    if not reg['actualOutside']:continue
    for u,v in reg['actualSeamBoundaryEdges']:ec.setdefault(tuple(sorted((u,v))),[]).append([x['actualOriginalSourceTriangle'][0],u,v])
  seamkeys={tuple(sorted((f's:{e["fromSourceSeamVertex"]}',f's:{e["toSourceSeamVertex"]}'))) for e in r['actualSeamDualMaterialEdges']}
  bad=[]
  for k in sorted(seamkeys):
   v=ec.get(k,[])
   if len(v)!=2 or {x[0] for x in v}!={'parent','child'} or v[0][1:]!=v[1][1:][::-1]:bad.append([k,v])
  rows.append({'frame':r['frame'],'fan':r['fan'],'daughter':r['daughter'],'held':any(x['held'] for x in arr) or bool(bad),'actualPartitionedSourceTriangles':arr,'actualOriginalMeasuredSeamEdgeCount':len(seamkeys),'actualUnpairedOrSameOrientationExteriorSeamEdges':bad,'actualOriginalSeamSourceXYZ':r['actualSourceSeamXYZ'],'actualExteriorRegionCount':sum(sum(y['actualOutside'] for y in x['actualChartRegions']) for x in arr)})
 out={'kind':'Exact dual chart local triangle partition and retained opposite paired seam halfedges, not complete welded branch or native claim. No original source mutation.','species':a.species,'actualChartSHA256':H(a.chart),'actualRows':rows,'allOriginalPhysicalHoldsUnchanged':True,'wholeCrownAndNativePending':True}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['daughter'],r['frame'],r['fan'],r['held'],len(r.get('actualPartitionedSourceTriangles',[])),len(r.get('actualUnpairedOrSameOrientationExteriorSeamEdges',[]))) for r in rows])
if __name__=='__main__':main()
