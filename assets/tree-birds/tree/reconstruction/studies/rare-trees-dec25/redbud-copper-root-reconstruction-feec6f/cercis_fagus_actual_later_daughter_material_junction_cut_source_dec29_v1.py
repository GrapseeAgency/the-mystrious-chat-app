"""Actual original later branch parent–distal daughter intersection boundary.
These capped daughters have no welded source socket; derive actual finite
triangle intersection segments and their parent/child material barycentric
coordinates. A downstream genuine aperture may only use a closed measured
interface, never invented ellipse or an old missing socket. No geometry
replacement, native or full lifecycle claim.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
HERE=Path(__file__).resolve().parent
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943')}
def bary(P,T):
 a,b,c=T;v=b-a;w=c-a;u=P-a;vv=v@v;ww=w@w;vw=v@w;den=vv*ww-vw*vw
 if den<=1e-30:return None
 x=(ww*(v@u)-vw*(w@u))/den;y=(vv*(w@u)-vw*(v@u))/den
 return np.asarray((1-x-y,x,y))
def edge_plane(A,B):
 n=np.cross(B[1]-B[0],B[2]-B[0]);size=np.linalg.norm(n)
 if size<1e-15:return []
 n/=size;d=(A-B[0])@n;out=[]
 for i in range(3):
  j=(i+1)%3
  if abs(d[i])<1e-12 and abs(d[j])<1e-12:continue
  if d[i]*d[j]>0 and min(abs(d[i]),abs(d[j]))>1e-12:continue
  den=d[i]-d[j]
  if abs(den)<1e-16:continue
  u=d[i]/den
  if not -1e-10<=u<=1+1e-10:continue
  P=A[i]+u*(A[j]-A[i]);bb=bary(P,B)
  if bb is not None and np.min(bb)>=-1e-9 and np.max(bb)<=1+1e-9:out.append(P)
 return out
def intersect(A,B):
 pts=[]
 for x in edge_plane(A,B)+edge_plane(B,A):
  if not any(np.linalg.norm(x-y)<1e-10 for y in pts):pts.append(x)
 if len(pts)<2:return None
 if len(pts)>2:
  # Noncoplanar triangle intersection is a line; extreme exact points.
  pq=max(((i,j) for i in range(len(pts)) for j in range(i)),key=lambda t:float(np.linalg.norm(pts[t[0]]-pts[t[1]])))
  pts=[pts[pq[0]],pts[pq[1]]]
 if np.linalg.norm(pts[0]-pts[1])<1e-10:return None
 return pts
def tris(P,ids,faces,faceids,scope,fan):
 out=[];label=[]
 for q,j in zip(faces,faceids):
  if not set(q).issubset(scope):continue
  q=q[fan:]+q[:fan]
  for k in range(1,len(q)-1):
   t=[q[0],q[k],q[k+1]];ix=np.searchsorted(ids,t);need(np.array_equal(ids[ix],t),'actual source face indices');out.append(P[ix]);label.append((int(j),k-1,t))
 return np.asarray(out,float),label
def weld_graph(segs):
 # Exact shared triangle edge intersection computed twice in double.
 # A 1e-8m arithmetic grouping is below original source float32 spacing
 # for these meter-scale positions and is not a contact SAT threshold.
 V=[];E=[];maxd=0.
 for q in segs:
  edge=[]
  for P in q:
   d=np.asarray([np.linalg.norm(P-x) for x in V])
   if len(d) and d.min()<=1e-8:
    i=int(np.argmin(d));maxd=max(maxd,float(d[i]))
   else:i=len(V);V.append(P)
   edge.append(i)
  if edge[0]!=edge[1]:E.append(tuple(sorted(edge)))
 E=sorted(set(E));adj=[set() for x in V]
 for i,j in E:adj[i].add(j);adj[j].add(i)
 unseen=set(range(len(V)));components=[]
 while unseen:
  i=unseen.pop();todo=[i];c={i}
  while todo:
   j=todo.pop()
   for k in adj[j]&unseen:unseen.remove(k);c.add(k);todo.append(k)
  components.append(sorted(c))
 good=bool(E) and len(components)==1 and all(len(adj[i])==2 for i in range(len(V)))
 return {'actualInterfaceVertices':[p.tolist() for p in V],'actualEdges':[list(e) for e in E],'actualDegreeCounts':{str(k):sum(len(x)==k for x in adj) for k in sorted(set(map(len,adj)))},'actualConnectedComponents':components,'actualIdenticalEndpointMaxGroupingErrorM':maxd,'closedSingleMeasuredInterface':good}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('young',type=Path);p.add_argument('out',type=Path);a=p.parse_args();rh,bh,yh=PINS[a.species];need(not a.out.exists() and H(a.receipt)==rh and H(a.bundle)==bh and H(a.young)==yh,'exact actual original age atlas and f166 branch anchor')
 q=json.loads(a.receipt.read_text());young=json.loads(a.young.read_text());target=q['target'];r=next(x for x in young['originalBranchesAndMaterialApertureRows'] if x['owner']==target);first=r['originalFirstShaftIDs'];need(len(first)==6 and first==list(range(first[0],first[0]+6)),'actual original target shaft ring')
 host=set(range(first[0],first[0]+42))|set(r['originalBoundaryIDs'])|set(np.asarray(r['originalTransitionIDs']).ravel().tolist())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'actual exact all atlas arrays');ids=d['original_ids'];out=[]
 for f in (193,282,506):
  P=d[f'raw_{f}'].astype(float);faceids=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:r].tolist() for l,r in zip(off[:-1],off[1:])];lookup={int(v):j for j,v in enumerate(faceids)}
  for k in q['actualOriginalDaughters']:
   j=q['actualOriginalJunctionSchemaByAxis'][k];cap=j['actualOriginalBaseCapFaceID']
   if cap not in lookup:continue
   base=min(faces[lookup[cap]]);child=set(range(base,base+30));need(set(faces[lookup[cap]])==set(range(base,base+6)),'actual daughter base closure')
   for fan in (0,1):
    A,AL=tris(P,ids,faces,faceids,host,fan);B,BL=tris(P,ids,faces,faceids,child,fan);need(len(A)>0 and len(B)>0,'actual parent and child surface triangles')
    ii,jj=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-10)&(A.max(1)[:,None]>=B.min(1)[None]-1e-10)).all(2));segs=[];records=[]
    for i,l in zip(ii,jj):
     u=intersect(A[i],B[l])
     if u is None:continue
     segs.append(u);ends=[]
     for v in u:
      ab=bary(v,A[i]);bb=bary(v,B[l]);need(ab is not None and bb is not None and np.linalg.norm(ab@A[i]-v)<1e-8 and np.linalg.norm(bb@B[l]-v)<1e-8,'actual measured intersection point in both source material charts')
      ends.append({'actualXYZ':v.tolist(),'actualParentBarycentric':ab.tolist(),'actualChildBarycentric':bb.tolist()})
     records.append({'actualParentFaceFanAndVertices':AL[i],'actualChildFaceFanAndVertices':BL[l],'actualEndpoints':ends})
    graph=weld_graph(segs);out.append({'actualSourceFrame':f,'actualDaughter':k,'actualOriginalDaughterBaseCapFaceID':cap,'actualOriginalAxisBirth':j['actualOriginalAxisBirth'],'fan':fan,'actualParentTriangleCount':len(A),'actualChildTriangleCount':len(B),'actualFiniteCandidateTrianglePairs':len(ii),'actualMaterialIntersectionSegments':records,**graph})
 report={'kind':'Actual original later capped distal daughter-parent material intersection boundaries; true physical support prerequisite for future welded aperture, no current source replacement or contact acceptance','species':a.species,'actualAtlasReceiptSHA256':rh,'actualAtlasBundleSHA256':bh,'actualOriginalF166BranchReceiptSHA256':yh,'actualRows':out,'actualClosedSingleMeasuredInterfaceCount':sum(r['closedSingleMeasuredInterface'] for r in out),'actualOriginalAllGeometryActorClockAndHeldCorrectionsUnchanged':True,'nativeStarted':False,'actualPhysicalWeldAndStrictClearancePending':True};a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(H(a.out),len(out),report['actualClosedSingleMeasuredInterfaceCount'],flush=True)
if __name__=='__main__':main()
