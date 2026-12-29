"""Close actual Copper retained second-station root local exterior from qualified
measured ancestor/new curved shaft seam. The original malformed
transition is excluded only in this derivative. All source ancestor
shaft positions, distal shaft and foliage actors untouched. Restored
omitted original ancestor grid and new root closure share exact measured
seam vertices; local topology only, strict triangulation pending."""
import argparse,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris
from cercis_fagus_actual_branch_aperture_local_surface_dec29_v1 import edge,edges,token
PINS=('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','ed147ab25e1170828d5a388a37c67ba83ea2ac5b20a66c60b2ddba77a8f6aa2f','2e11e8662caec42a63d15cbe15a08240e8d1ba543338d5d3ccc4028054880bcc')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','qualified','partition','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.qualified,a.partition))==PINS,'same mature source and actual primary partition')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());qr=json.loads(a.qualified.read_text());pr=json.loads(a.partition.read_text());target=q['target'];host=target.rsplit('/',1)[0];rec={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']};r0=rec[target];h0=rec[host];oldfirst=r0['originalFirstShaftIDs'];first=[x+len(oldfirst) for x in oldfirst];base=first[0];b=h0['originalFirstShaftIDs'][0];n=len(h0['originalFirstShaftIDs']);bd=np.asarray(r0['originalBoundaryIDs']);I=(bd-b)//n;Q=[]
 for i in range(int(I.min()),int(I.max())):
  for j in range(4,9):Q.append([b+i*n+j%n,b+i*n+(j+1)%n,b+(i+1)*n+(j+1)%n,b+(i+1)*n+j%n])
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'actual original array hashes')
 out=[]
 for r in pr['actualRows']:
  f=r['actualFrame']
  if r['held']:
   out.append({'frame':f,'held':True,'reason':'prior held primary developmental age or exact partition'});continue
  fan=r['fan'];P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];rr=next(x for x in qr['actualRows'] if x['actualFrame']==f);need(not rr['held'],'qualified exact mature source only')
  V={token(int(i)):v for i,v in zip(ids,P)};new=np.asarray(rr['actualProposedTransportedRootWorldXYZ']);need(np.array_equal(new[48:],np.asarray([V[token(i)] for i in first])),'literal existing first shaft ring');V.update({token(-1-i):v for i,v in enumerate(new[:48])});V.update({f's:{i}':np.asarray(x) for i,x in enumerate(r['actualSeamXYZ'])})
  ancestor=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==host);scope=set(range(b,b+len(ancestor['actualMaterialStationCenters'])*n));child=set(range(base,base+36));labs={}
  for role,sc in [('parent',scope),('child',child)]:
   _,L=tris(P,ids,faces,fi,sc,fan);labs[role]=[(j,l,v) for j,l,v in L]
  for ix,p0 in enumerate(Q):
   z=p0[fan:]+p0[:fan]
   for i in (1,2):labs['parent'].append((-1-ix,i-1,[z[0],z[i],z[i+1]]))
  for ix,p0 in enumerate(rr['actualProposedRootFaces']):
   z=p0[fan:]+p0[:fan]
   for i in range(1,len(z)-1):labs['child'].append((-1-ix,i-1,[-1-j if j<48 else first[j-48] for j in (z[0],z[i],z[i+1])]))
  groups={};seam=set();esplit=defaultdict(dict);h=[]
  for s in r['actualPartitions']:
   role,j,l=s['actualOriginalSourceTriangle'];key=(role,j,l);groups[key]=s;v=[token(x) for x in s['actualOriginalTriangleVertices']]
   for t,(x,y) in s['actualMaterialChartXY'].items():
    if not t.startswith('s:'):continue
    bary=[1-x-y,x,y]
    for left in range(3):
     right=(left+1)%3;opp=(left+2)%3
     if abs(bary[opp])<=1e-8:
      u,w=v[left],v[right];e=edge(u,w);alpha=bary[right] if e[0]==u else bary[left]
      if t in esplit[role,e] and abs(esplit[role,e][t]-alpha)>1e-8:h.append('inconsistent source edge split')
      esplit[role,e][t]=alpha
   for z in s['actualChartRegions']:
    for u,w in z['actualSeamBoundaryEdges']:seam.add(edge(u,w))
  results=[]
  for role in ('parent','child'):
   original=defaultdict(list);regions=[];keys=set()
   for b0,j,iv in labs[role]:
    key=(role,b0,j);need(key not in keys,'unique original/derivative triangle source identity');keys.add(key);v=[token(x) for x in iv]
    for u,w in edges(v):original[edge(u,w)].append((u,w))
    if key in groups:
     p0=groups[key];need(p0['actualOriginalTriangleVertices']==iv,'exact actual measured material triangle')
     for p0 in p0['actualChartRegions']:regions.append({'face':key,'vertexIDs':p0['actualRegionVertices'],'side':p0['actualOutside'],'chartArea':p0['actualBarycentricArea']})
    else:
     poly=[]
     for u,w in edges(v):
      poly.append(u);e=edge(u,w);sp=esplit.get((role,e),{});poly.extend(sorted(sp,key=lambda z:sp[z],reverse=e[0]!=u))
     regions.append({'face':key,'vertexIDs':poly,'side':None,'chartArea':.5})
   need({k for k in groups if k[0]==role}.issubset(keys),'all actual partition source triangles in local surface')
   oldBoundary={e:v[0] for e,v in original.items() if len(v)==1};badold=[(e,v) for e,v in original.items() if len(v)>2 or (len(v)==2 and v[0]!=v[1][::-1])]
   if badold:h.append('original restored local material source topology not manifold')
   adj=defaultdict(list)
   for i,z in enumerate(regions):
    for u,w in edges(z['vertexIDs']):adj[edge(u,w)].append((i,u,w))
   graph=[set() for _ in regions]
   for e,v in adj.items():
    if e in seam:continue
    if len(v)==2 and v[0][1:]==v[1][1:][::-1]:
     i,j=v[0][0],v[1][0];graph[i].add(j);graph[j].add(i)
    elif len(v)!=1:h.append('actual divided source edge mismatch')
   unseen=set(range(len(regions)));components=[];ret=[]
   while unseen:
    i=unseen.pop();todo=[i];co={i}
    while todo:
     i=todo.pop()
     for j in graph[i]&unseen:unseen.remove(j);co.add(j);todo.append(j)
    labels={regions[i]['side'] for i in co if regions[i]['side'] is not None}
    if len(labels)!=1:h.append('actual local connected region not uniquely classified')
    outside=labels=={True}
    if outside:ret.extend(regions[i] for i in sorted(co))
    components.append({'actualRegionCount':len(co),'actualSeedSides':sorted(labels),'actualRetainedExterior':outside})
   M=defaultdict(list)
   for z in ret:
    for u,w in edges(z['vertexIDs']):M[edge(u,w)].append((u,w))
   expect=set()
   for e,(u,w) in oldBoundary.items():
    sp=esplit.get((role,e),{});v=[u]+sorted(sp,key=lambda z:sp[z],reverse=e[0]!=u)+[w];expect.update(edge(x,y) for x,y in zip(v,v[1:]))
   actual={e for e,v in M.items() if len(v)==1}
   if actual-seam!=expect:h.append('original local external boundary changed')
   if any(len(v)>2 or (len(v)==2 and v[0]!=v[1][::-1]) for v in M.values()):h.append('retained actual plane topology not oriented')
   results.append({'actualRole':role,'actualOriginalSourceTriangleCount':len(labs[role]),'actualOriginalBoundaryCount':len(oldBoundary),'actualExpectedBoundaryAfterExactSubdivisionCount':len(expect),'actualRetainedNonSeamBoundaryCount':len(actual-seam),'actualMissingOriginalBoundaryEdges':sorted(expect-(actual-seam)),'actualUnexpectedNonSeamBoundaryEdges':sorted((actual-seam)-expect),'actualOriginalTopologyHolds':badold,'actualConnectedComponents':components,'actualExteriorRegions':ret,'actualSeamBoundaryDirectedEdges':[M[e][0] for e in sorted(actual&seam)]})
  union=defaultdict(list);ret=[z for result in results for z in result['actualExteriorRegions']]
  for z in ret:
   for u,w in edges(z['vertexIDs']):union[edge(u,w)].append((u,w))
  badseam=[(e,union[e]) for e in seam if len(union[e])!=2 or union[e][0]!=union[e][1][::-1]]
  if badseam:h.append('actual union seam not opposite paired')
  badunion=[(e,v) for e,v in union.items() if len(v)>2 or (len(v)==2 and v[0]!=v[1][::-1])]
  if badunion:h.append('actual union not oriented local manifold')
  used=sorted({i for z in ret for i in z['vertexIDs']});W=np.asarray([V[i] for i in used],dtype='<f8')
  out.append({'frame':f,'fan':fan,'daughter':target,'held':bool(h),'actualHolds':sorted(set(h)),'actualRoles':results,'actualPairedSeamEdgeCount':len(seam),'actualBadCombinedSeamEdges':badseam,'actualBadCombinedEdges':badunion,'actualNewLocalVertexTokens':used,'actualNewLocalWorldXYZDouble':W.tolist(),'actualNewLocalWorldXYZSHA256':F(W,'<f8'),'actualOriginalVerticesNotMoved':True,'actualFloat32AndStrictContactHeld':True,'actualOriginalFoldedTransitionExcludedOnlyFromThisDerivative':r0['originalTransitionIDs'],'actualOriginalFirstRingExcludedAfterActorSupportProof':oldfirst})
 result={'kind':'Actual joined mature primary root and original ancestor restored patch exterior local topology. Original parent and all distal geometry untouched, no native; triangulated contacts held pending.','actualPins':PINS,'actualRows':out,'priorHoldsUnchanged':True};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['frame'],r.get('fan'),r['held'],r.get('actualHolds')) for r in out])
if __name__=='__main__':main()
