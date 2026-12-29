"""Reconstruct exact local original parent and child source triangle
surfaces around one measured branch interface. Propagate material-region
inside/outside labels across untouched source edges; retain exterior
regions and weld only identical measured seam IDs. The local parent
boundary must remain identical and the original child closed surface
must expose none. No vertex displacement, smoothing, material attribute
transfer, full crown contacts, float32 or native claim."""
import argparse,json
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','8203ae1d3cde57b282cd1b974028686e2ca335426530efe4ddc049db29c7caec'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','cdb18c91708f6c8ce35b7a598a36390df4d1ebb7c4bcc1069cd293217df4d0fa')}
def edge(u,v):return tuple(sorted((u,v)))
def edges(v):return zip(v,v[1:]+v[:1])
def area_chart(V):
 return .5*sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(V,V[1:]+V[:1]))
def token(n):return f'v:{n}'
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('young',type=Path);p.add_argument('partition',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.partition))==PINS[a.species],'exact actual atlas and local partition')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());part=json.loads(a.partition.read_text());r=next(x for x in y['originalBranchesAndMaterialApertureRows'] if x['owner']==q['target']);first=r['originalFirstShaftIDs'];host=set(range(first[0],first[0]+42))|set(r['originalBoundaryIDs'])|set(np.asarray(r['originalTransitionIDs']).ravel())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'all original atlas arrays exact');ids=d['original_ids'];rows=[]
 for r in part['actualRows']:
  f=r['frame'];fan=r['fan'];k=r['daughter']
  if r['held']:
   rows.append({'frame':f,'fan':fan,'daughter':k,'held':True,'reason':'prior partition hold unchanged'});continue
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];lookup={int(v):i for i,v in enumerate(fi)};cap=q['actualOriginalJunctionSchemaByAxis'][k]['actualOriginalBaseCapFaceID'];base=min(faces[lookup[cap]]);child=set(range(base,base+30))
  V={token(int(i)):x for i,x in zip(ids,P)};V.update({f's:{i}':np.asarray(x,float) for i,x in enumerate(r['actualOriginalSeamSourceXYZ'])})
  results=[];seam=set();esplit=defaultdict(dict);h=[];groups={}
  for s in r['actualPartitionedSourceTriangles']:
   role,b,j=s['actualOriginalSourceTriangle'];key=(role,b,j);groups[key]=s;v=[token(z) for z in s['actualOriginalTriangleVertices']]
   xy=s['actualMaterialChartXY']
   for t,(x,y) in xy.items():
    if not t.startswith('s:'):continue
    bary=[1-x-y,x,y]
    for left in range(3):
     right=(left+1)%3;opp=(left+2)%3
     if abs(bary[opp])<=1e-8:
      u,w=v[left],v[right];e=edge(u,w);alpha=bary[right] if e[0]==u else bary[left]
      if t in esplit[(role,e)] and abs(esplit[role,e][t]-alpha)>1e-8:h.append('inconsistent shared original edge split')
      esplit[role,e][t]=alpha
   for reg in s['actualChartRegions']:
    for u,w in reg['actualSeamBoundaryEdges']:seam.add(edge(u,w))
  for role,scope in [('parent',host),('child',child)]:
   T,L=tris(P,ids,faces,fi,scope,fan);original=defaultdict(list);regions=[];keys=set()
   for t,label in zip(T,L):
    b,j,iv=label;key=(role,b,j);keys.add(key);v=[token(z) for z in iv]
    for u,w in edges(v):original[edge(u,w)].append((u,w))
    if key in groups:
     p0=groups[key];need(p0['actualOriginalTriangleVertices']==iv,'actual source triangle chart ID exact')
     for p in p0['actualChartRegions']:
      tri=p['actualRegionVertices'];regions.append({'face':key,'vertexIDs':tri,'side':p['actualOutside'],'chartArea':p['actualBarycentricArea']})
    else:
     poly=[]
     for u,w in edges(v):
      poly.append(u);e=edge(u,w);spl=esplit.get((role,e),{});poly.extend(sorted(spl,key=lambda z:spl[z],reverse=e[0]!=u))
     regions.append({'face':key,'vertexIDs':poly,'side':None,'chartArea':.5})
   need({k for k in groups if k[0]==role}.issubset(keys),'all actual partition triangles in original local surface')
   orig_boundary={e:vals[0] for e,vals in original.items() if len(vals)==1};bad_original=[(e,len(vals)) for e,vals in original.items() if len(vals)>2 or (len(vals)==2 and vals[0]!=vals[1][::-1])]
   if bad_original:h.append('original selected local source non-manifold or misoriented')
   neighbors=defaultdict(list)
   for i,z in enumerate(regions):
    for u,w in edges(z['vertexIDs']):neighbors[edge(u,w)].append((i,u,w))
   graph=[set() for z in regions];internal_bad=[]
   for e,v in neighbors.items():
    if e in seam:continue
    if len(v)==2 and v[0][1:]==v[1][1:][::-1]:
     i,j=v[0][0],v[1][0];graph[i].add(j);graph[j].add(i)
    elif len(v)==1:pass
    else:internal_bad.append((e,v))
   if internal_bad:h.append('partition source edges inconsistent before exterior classification')
   unseen=set(range(len(regions)));components=[];ret=[]
   while unseen:
    i=unseen.pop();todo=[i];co={i}
    while todo:
     i=todo.pop()
     for j in graph[i]&unseen:unseen.remove(j);co.add(j);todo.append(j)
    labels={regions[i]['side'] for i in co if regions[i]['side'] is not None}
    if len(labels)!=1:h.append('unclassified or conflicting actual connected local surface region')
    out=labels=={True}
    if out:ret.extend(regions[i] for i in sorted(co))
    components.append({'actualRegionCount':len(co),'actualSeedSides':sorted(labels),'actualRetainedExterior':out})
   ret_edges=defaultdict(list)
   for z in ret:
    for u,w in edges(z['vertexIDs']):ret_edges[edge(u,w)].append((u,w))
   expected_boundary=set()
   for e,(u,w) in orig_boundary.items():
    sp=esplit.get((role,e),{});v=[u]+sorted(sp,key=lambda z:sp[z],reverse=e[0]!=u)+[w];expected_boundary.update(edge(x,y) for x,y in zip(v,v[1:]))
   new_boundary={e for e,l in ret_edges.items() if len(l)==1}
   surf_seam=new_boundary&seam
   if new_boundary-seam!=expected_boundary:h.append('original local exterior boundary changed')
   if any(len(l)>2 or (len(l)==2 and l[0]!=l[1][::-1]) for l in ret_edges.values()):h.append('retained role surface non-manifold or orientation')
   results.append({'actualRole':role,'actualOriginalSourceTriangleCount':len(T),'actualOriginalBoundaryCount':len(orig_boundary),'actualExpectedBoundaryAfterExactSubdivisionCount':len(expected_boundary),'actualRetainedNonSeamBoundaryCount':len(new_boundary-seam),'actualMissingOriginalBoundaryEdges':sorted(expected_boundary-(new_boundary-seam)),'actualUnexpectedNonSeamBoundaryEdges':sorted((new_boundary-seam)-expected_boundary),'actualOriginalTopologyHolds':bad_original,'actualConnectedComponents':components,'actualExteriorRegions':ret,'actualSeamBoundaryDirectedEdges':[ret_edges[e][0] for e in sorted(surf_seam)]})
  # Merge selected parent and child exterior surfaces using equal original
  # material seam vertices (not an artificial ring). Existing outer boundary
  # is allowed only when exactly the original local parent selection boundary.
  union=defaultdict(list)
  for result in results:
   for z in result['actualExteriorRegions']:
    for u,w in edges(z['vertexIDs']):union[edge(u,w)].append((u,w))
  bad_seam=[(e,union[e]) for e in seam if len(union[e])!=2 or union[e][0]!=union[e][1][::-1]]
  if bad_seam:h.append('actual connected seam not paired oppositely')
  bad_union=[(e,v) for e,v in union.items() if len(v)>2 or (len(v)==2 and v[0]!=v[1][::-1])]
  if bad_union:h.append('combined actual local exterior topology not oriented manifold')
  retained=[z for result in results for z in result['actualExteriorRegions']]
  # Source geometry positions remain literal, record only used vertices,
  # polygons can be nonconvex and require constrained later triangulation.
  used=sorted({i for z in retained for i in z['vertexIDs']});W=np.asarray([V[i] for i in used],dtype='<f8')
  rows.append({'frame':f,'fan':fan,'daughter':k,'held':bool(h),'actualHolds':sorted(set(h)),'actualRoles':results,'actualPairedSeamEdgeCount':len(seam),'actualBadCombinedSeamEdges':bad_seam,'actualBadCombinedEdges':bad_union,'actualNewLocalVertexTokens':used,'actualNewLocalWorldXYZDouble':W.tolist(),'actualNewLocalWorldXYZSHA256':F(W,'<f8'),'actualOriginalVerticesNotMoved':True,'actualFloat32AndStrictContactHeld':True})
 out={'kind':'Actual local parent-child exterior surface topology, exact measured seam and unchanged external boundary; nonconvex polygon triangulation and strict local contacts still held.','species':a.species,'pins':PINS[a.species],'actualRows':rows,'allPriorActualPhysicalHoldsUnchanged':True,'wholeCrownAndNativePending':True};a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print(H(a.out),[(r['daughter'],r['frame'],r['fan'],r['held'],r.get('actualHolds')) for r in rows])
if __name__=='__main__':main()
