"""Exact dual material-chart seam for actual closed parent/daughter cuts.
Every measured endpoint remains attached to the original source triangle
and both barycentric charts. Unifying the edge chains is a prerequisite
for a genuine branch aperture; it is not a fabricated welded skin.
Closed simple loops and consistent chart-side orientation are measured,
and no unsupported lower-age interface receives geometry.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','838d885cda4f31545ba2ec863029df0092614ae1e3787a9d574d9fbb89ce3cd1'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','f39f95ccf456376ed8e4bf5250d2875eb9141931ac3625d6ec3be910ff3b09df')}
def unit(v):
 n=float(np.linalg.norm(v));need(n>0,'nonzero actual direction');return v/n
def triangle(P,ids,record):
 ix=np.searchsorted(ids,record[2]);need(np.array_equal(ids[ix],record[2]),'exact source face vertices');return P[ix]
def normal(t):return unit(np.cross(t[1]-t[0],t[2]-t[0]))
def loop(g):
 V=np.asarray(g['actualInterfaceVertices'],float);adj=[set() for v in V]
 for i,j in g['actualEdges']:adj[i].add(j);adj[j].add(i)
 need(len(V)>2 and all(len(s)==2 for s in adj),'actual simple degree2 interface')
 start=min(range(len(V)),key=lambda i:tuple(V[i]));order=[start];prev=-1;at=start
 while True:
  nxt=min(adj[at]-{prev})
  if nxt==start:break
  need(nxt not in order,'actual closed unique loop');order.append(nxt);prev,at=at,nxt
 need(len(order)==len(V),'one actual loop')
 return V,order
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('cut',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.cut))==PINS[a.species],'exact original source atlas and measured cut')
 q=json.loads(a.receipt.read_text());c=json.loads(a.cut.read_text())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'actual source array no mutation');ids=d['original_ids'];rows=[]
 for r in c['actualRows']:
  f=r['actualSourceFrame'];k=r['actualDaughter'];fan=r['fan']
  if not r['closedSingleMeasuredInterface']:
   rows.append({'frame':f,'fan':fan,'daughter':k,'held':True,'reason':'actual source did not yield single closed material interface; no chart/aperture invented'});continue
  P=d[f'raw_{f}'].astype(float);V,order=loop(r);positions=V[order];edges=[tuple(sorted((order[i],order[(i+1)%len(order)]))) for i in range(len(order))];em={e:[] for e in edges}
  for seg in r['actualMaterialIntersectionSegments']:
   pair=[];pT=triangle(P,ids,seg['actualParentFaceFanAndVertices']);cT=triangle(P,ids,seg['actualChildFaceFanAndVertices']);pn=normal(pT);cn=normal(cT)
   for x in seg['actualEndpoints']:
    z=np.asarray(x['actualXYZ']);dist=np.linalg.norm(V-z,axis=1);i=int(np.argmin(dist));need(dist[i]<1e-8,'same measured seam vertex')
    b=np.asarray(x['actualParentBarycentric']);b2=np.asarray(x['actualChildBarycentric']);need(np.linalg.norm(b@pT-z)<1e-8 and np.linalg.norm(b2@cT-z)<1e-8,'exact dual chart')
    pair.append((i,z,x))
   e=tuple(sorted((pair[0][0],pair[1][0])));need(e in em,'actual seam segment edge');em[e].append((seg,pair,pn,cn))
  need(all(em[e] for e in edges),'all physical seam edges carry both source charts')
  # Orient loop around the actual daughter first material station tangent.
  s=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==k);C=np.asarray(s['actualMaterialStationCenters'],float);R=np.asarray(s['actualMaterialStationRadii'],float);axis=unit(C[1]-C[0]);center=positions.mean(0);area=.5*np.cross(positions-center,np.roll(positions,-1,axis=0)-center).sum(0)
  if area@axis<0:order=order[::-1];positions=V[order];area=-area
  # In one geometric seam, each outside face cut uses the opposite
  # retained-side direction in the two source charts. Orient from actual normals.
  records=[];twists=[];sidehold=[]
  for i,j in zip(order,order[1:]+order[:1]):
   E=tuple(sorted((i,j)));t=unit(V[j]-V[i]);segrows=[]
   for seg,pair,pn,cn in em[E]:
    # On the oriented source plane, positive normal cross tangent is left.
    # Dot with other surface normal determines which half lies outside.
    pside=float(np.cross(pn,t)@cn);cside=float(np.cross(cn,t)@pn)
    if pside*cside>=0 or min(abs(pside),abs(cside))<1e-8:sidehold.append([i,j,pside,cside])
    twists.append(float(np.rad2deg(np.arccos(np.clip(pn@cn,-1,1)))))
    segrows.append({'actualParentFaceFanAndVertices':seg['actualParentFaceFanAndVertices'],'actualChildFaceFanAndVertices':seg['actualChildFaceFanAndVertices'],'actualEndpointMaterialBarycentrics':[x[2] for x in sorted(pair,key=lambda x:x[0])],'actualParentOutwardNormal':pn.tolist(),'actualChildOutwardNormal':cn.tolist(),'actualParentOutsideOnLeft':pside>0,'actualChildOutsideOnLeft':cside>0,'actualSignedTransverseSupport':[pside,cside]})
   records.append({'fromSourceSeamVertex':i,'toSourceSeamVertex':j,'actualEdgeLengthM':float(np.linalg.norm(V[j]-V[i])),'actualDualChartSegmentRows':segrows})
  # Biological branch shape comes from real source material stations,
  # not a smooth imaginary spline. Diagnose taper and curvature without
  # changing the original axis or growth timing.
  ds=np.diff(C,axis=0);length=np.linalg.norm(ds,axis=1);D=ds/length[:,None];angles=np.rad2deg(np.arccos(np.clip(np.sum(D[:-1]*D[1:],axis=1),-1,1)))
  pt=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==q['target']);PC=np.asarray(pt['actualMaterialStationCenters']);j=int(np.argmin(np.linalg.norm(PC-center,axis=1)));j0=max(0,j-1);j1=min(len(PC)-1,j+1);pa=unit(PC[j1]-PC[j0]);angle=float(np.rad2deg(np.arccos(np.clip(pa@axis,-1,1))))
  perimeter=sum(x['actualEdgeLengthM'] for x in records);radial=np.linalg.norm((positions-center)-((positions-center)@axis)[:,None]*axis,axis=1)
  rows.append({'frame':f,'fan':fan,'daughter':k,'held':bool(sidehold),'actualOriginalBirth':s['actualOriginalAxisBirth'],'actualOriginalParentOwner':q['target'],'actualSourceSeamXYZ':V.tolist(),'actualOrderedSeamIDs':order,'actualSeamPerimeterM':perimeter,'actualSeamOrientedAreaAlongDaughterM2':float(area@axis),'actualSeamRadialMinMaxM':[float(radial.min()),float(radial.max())],'actualSeamDualMaterialEdges':records,'actualTransverseChartHolds':sidehold,'actualFaceDihedralDegreesMinMax':[min(twists),max(twists)],'actualOriginalDaughterCenters':C.tolist(),'actualOriginalDaughterCrossSectionRadii':R.tolist(),'actualOriginalDaughterRadiusBaseTipRatio':float(R[-1]/R[0]),'actualOriginalDaughterArcM':float(length.sum()),'actualOriginalDaughterTurnAnglesDeg':angles.tolist(),'actualOriginalDaughterAttachmentAngleDeg':angle,'actualOriginalParentMaterialStationIndexNearestSeam':j,'actualOriginalParentRadiusM':pt['actualMaterialStationRadii'][j],'actualOriginalChildBaseToParentRadiusRatio':float(R[0]/pt['actualMaterialStationRadii'][j]),'actualOriginalMaterialShapeUnchanged':True})
 out={'kind':'Exact closed measured parent-child dual-material interface oriented by actual daughter axis; preserved original biological shape, branch birth, and explicit held missing interface. No aperture mutation or whole clearance.','species':a.species,'pins':PINS[a.species],'actualRows':rows,'actualAllOriginalGeometryUnchanged':True,'actualNativeOrWholeMaster':False,'priorPhysicalHoldsUnchanged':True}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['daughter'],r['frame'],r['fan'],r['held'],len(r.get('actualOrderedSeamIDs',[]))) for r in rows])
if __name__=='__main__':main()
