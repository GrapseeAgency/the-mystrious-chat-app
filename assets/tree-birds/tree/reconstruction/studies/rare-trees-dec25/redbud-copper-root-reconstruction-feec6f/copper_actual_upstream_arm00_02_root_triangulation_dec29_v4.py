"""Triangulate actual measured local joined exterior surfaces, preserving
all seam and original-edge tokens, checking oriented connectivity and
actual strict nonincident source triangle contact under existing predicate.
No native/float32/material/whole crown claim. Original source positions
not changed, earlier unsupported interfaces stay held."""
import argparse,json
from pathlib import Path
from collections import defaultdict
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
PINS={'copper-beech':'513db9bea5ba631706771709065a29fe70e5fc12add688d585b08852ac0073ac'}
def cross(a,b):return float(a[0]*b[1]-a[1]*b[0])
def orient(a,b,c):return cross(b-a,c-a)
def triangulate(X):
 A=np.asarray(X,float);N=np.cross(A,np.roll(A,-1,axis=0)).sum(0);length=float(np.linalg.norm(N))
 if length<=1e-18:raise ValueError('original exterior region has no finite area')
 # Projection from the polygon itself fixes orientation and is invariant
 # to original triangle diagonal choice; all positions remain literal.
 k=int(np.argmax(np.abs(N)));ix=[i for i in range(3) if i!=k];P=A[:,ix].copy()
 if sum(cross(a,b) for a,b in zip(P,np.roll(P,-1,axis=0)))<0:P[:,0]*=-1
 rows=list(range(len(A)));out=[]
 while len(rows)>3:
  found=False
  for j,b in enumerate(rows):
   a=rows[j-1];c=rows[(j+1)%len(rows)];u,v,w=P[[a,b,c]];den=orient(u,v,w)
   if den<=1e-18:continue
   valid=True
   for i in rows:
    if i in (a,b,c):continue
    p=P[i];e=[orient(u,v,p),orient(v,w,p),orient(w,u,p)]
    if min(e)>=-1e-18:valid=False;break
   if not valid:continue
   out.append([a,b,c]);rows.remove(b);found=True;break
  if not found:raise ValueError('constrained ear clipping would lose collinear source token or invert face')
 out.append(rows)
 T=A[np.asarray(out)];norms=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);need(np.all(norms@N>0),'actual triangulation orientation')
 error=float(np.linalg.norm(norms.sum(0)-N))
 need(error<=1e-12,'actual oriented area vector preserved')
 return out,error
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('surface',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and H(a.surface)==PINS[a.species],'exact prior source local exterior surface')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact existing strict predicate');exact=onlyfn(sat,'exact_sat')
 q=json.loads(a.surface.read_text());rows=[]
 for r in q['actualRows']:
  if r['held']:
   rows.append({'frame':r['frame'],'fan':r.get('fan'),'daughter':r.get('daughter','arm/03/00/00'),'held':True,'reason':'prior early primary surface hold unchanged'});continue
  if r['frame']==506:
   original=next(x for x in q['actualRows'] if x['frame']==282 and x['fan']==r['fan'])
   need(all(original[k]==r[k] for k in ('actualNewLocalWorldXYZSHA256','actualNewLocalVertexTokens','actualRoles')),'exact f506 source local geometry and all original material region identity')
   z=next(x for x in rows if x['frame']==282 and x['fan']==r['fan']);rows.append({**z,'frame':506,'actualExactLocalSourceReusedFromFrame282':True});continue
  V=np.asarray(r['actualNewLocalWorldXYZDouble'],dtype='<f8');need(F(V,'<f8')==r['actualNewLocalWorldXYZSHA256'],'literal original local positions');lookup={x:i for i,x in enumerate(r['actualNewLocalVertexTokens'])};T=[];source=[];boundary=defaultdict(list);h=[];err=[]
  for part in r['actualRoles']:
   for z in part['actualExteriorRegions']:
    ix=[lookup[k] for k in z['vertexIDs']]
    for i,j in zip(ix,ix[1:]+ix[:1]):boundary[tuple(sorted((i,j)))].append((i,j))
    try:tri,e=([[0,1,2]],0.) if len(ix)==3 else triangulate(V[ix])
    except (ValueError,AssertionError) as ex:h.append({'actualFace':z['face'],'reason':str(ex)});continue
    err.append(e)
    for t in tri:T.append([ix[i] for i in t]);source.append(z['face'])
  if h:
   rows.append({'frame':r['frame'],'fan':r['fan'],'daughter':r['daughter'],'held':True,'actualTriangulationHolds':h,'actualOriginalSourceUnchanged':True});continue
  T=np.asarray(T,int);A=V[T];n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);areas=np.linalg.norm(n,axis=1)*.5
  adj=defaultdict(list)
  for x in T:
   for u,v in zip(x,np.roll(x,-1)):adj[tuple(sorted((int(u),int(v))))].append((int(u),int(v)))
  oldBoundary={e:x for e,x in boundary.items() if len(x)==1};newBoundary={e:x for e,x in adj.items() if len(x)==1};bad=[(e,x) for e,x in adj.items() if len(x)>2 or (len(x)==2 and x[0]!=x[1][::-1])]
  # Existing exact predicate on all local nonincident triangle pairs.
  mn=A.min(1);mx=A.max(1);i,j=np.nonzero(((mn[:,None]<=mx[None]+1e-9)&(mx[:,None]>=mn[None]-1e-9)).all(2));sel=i<j;i=i[sel];j=j[sel];sel=~(T[i,:,None]==T[j,None,:]).any((1,2));i=i[sel];j=j[sel];hit=exact(A[i],A[j]);contacts=[[int(x),int(y),source[x],source[y]] for x,y in zip(i[hit],j[hit])]
  rows.append({'frame':r['frame'],'fan':r['fan'],'daughter':r['daughter'],'held':bool(bad or contacts or oldBoundary!=newBoundary or not (areas>0).all()),'actualOriginalLocalVertexTokens':r['actualNewLocalVertexTokens'],'actualWorldXYZDouble':V.tolist(),'actualWorldXYZSHA256':F(V,'<f8'),'actualConstrainedSourceTriangles':T.tolist(),'actualConstrainedSourceTriangleSHA256':F(T,'<i4'),'actualOriginalSourceTriangleLabels':source,'actualMinimumTriangleAreaM2':float(areas.min()),'actualMaxPolygonOrientedAreaErrorM2':float(max(err)),'actualOldBoundaryUnchanged':oldBoundary==newBoundary,'actualBadOrientedEdges':bad,'actualStrictNonincidentFinitePairs':len(i),'actualStrictNonincidentPairs':contacts,'actualCappedSupportAndOtherBranchesUnchanged':True})
 out={'kind':'Actual mature upstream arm00/02 buried cap material-root constrained triangles, both original fans, existing strict nonincident test. Local scope only, not native or whole crown.','species':a.species,'actualInputSurfaceSHA256':H(a.surface),'actualRows':rows,'allPreviousHeldInterfacesUnchanged':True,'priorV3TimeoutSHA256':'b2174fce1432225e59e5fa8ecccc6a1ca07dedbde556c0091b94b4191bb969df','sourceMethod':'literal triangular material faces bypass ear clipping; only nontrivial divided material regions use original constrained ear clipping. Exact f506 local geometry and region reuse.','nativeAndFloat32AndExternalCrownPending':True}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['daughter'],r['frame'],r['fan'],r['held'],len(r.get('actualConstrainedSourceTriangles',[])),len(r.get('actualStrictNonincidentPairs',[]))) for r in rows])
if __name__=='__main__':main()
