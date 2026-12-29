"""V4 actual mature trunk arm/03 constrained transverse-root cap topology, deterministic facet bounds pruning, preserving V1 timeout, true material-root support after current primary compound qualification instead of translating or prolonging
a detached first ring along its original tangent. Actual material
ancestor centerline seat, same station over all age keys, curvature
transfers the current shaft orientation back to a physically rooted
proximal cambial ring. All original shaft, ancestor, distal actor
vertices/clocks remain exact. No native or production claim; complete
local strict and actual closed parent intersection gate promotion.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris,intersect,weld_graph,bary
from audit_cercis_fagus_actual_f166_leaf_root_seat_support_dec29_v1 import closest
from cercis_fagus_actual_branch_aperture_local_triangulation_dec29_v1 import triangulate
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','2ecac2f751d410eefe0bdfb80de929da370bad89e9ba98a0d434fa514532aa0a'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','f18677a7e0482882ab3b6082fcc21b18a9845d5b6f762c9216824d69750a644a')}
def unit(x):
 n=np.linalg.norm(x);need(n>1e-12,'actual nonzero vector');return x/n
def rotate(X,a,b):
 a=unit(a);b=unit(b);v=np.cross(a,b);c=float(a@b);s=np.linalg.norm(v)
 if s<1e-10:
  if c<0:raise ValueError('actual opposite branch tangent, no transported ring')
  return X.copy()
 v/=s
 return c*X+s*np.cross(v,X)+(1-c)*((X@v)[:,None])*v
def curve(C,D,T0,T1):
 # Endpoint controls use one third of actual span, no arbitrary extension.
 # Original shaft ring exact at t=1; six measured first-ring offsets
 # transported through the true centerline, with modest basal flare.
 span=np.linalg.norm(D-C);B=C+T0*span/3;E=D-T1*span/3
 t=np.linspace(0,1,9);cent=[];tangent=[]
 for x in t:
  cent.append((1-x)**3*C+3*(1-x)**2*x*B+3*(1-x)*x*x*E+x**3*D)
  tangent.append(unit(3*(1-x)**2*(B-C)+6*(1-x)*x*(E-B)+3*x*x*(D-E)))
 return np.asarray(cent),np.asarray(tangent)
def nearest_exact_bounded(o,A):
 # Exact same closest() on every facet that could beat incumbent.
 # Distance to triangle AABB is a mathematical lower bound, not a
 # tolerance change or a physical-contact pruning. Recheck all ties.
 low=A.min(1);high=A.max(1);D=np.maximum(np.maximum(low-o,o-high),0);lb=np.sum(D*D,axis=1)
 order=np.argsort(lb,kind='stable');best=float('inf');bi=-1;bq=None;examined=0
 for j in order:
  if lb[j]>best+1e-16:break
  p=closest(o,A[j]);dist=float((p-o)@(p-o));examined+=1
  if dist<best or (dist==best and int(j)<bi):best=dist;bi=int(j);bq=p
 need(bi>=0,'exact bounded nearest candidate');return bi,bq,examined
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS)
 for k in ('receipt','bundle','young','prior','prior_curve','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.prior))==PINS[a.species],'exact actual source and no feasible prior straight-root interval')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());old=json.loads(a.prior.read_text());need(all(x['held'] for x in old['actualRows'] if x['frame']!=193),'prior source broad upstream contact hold');need(H(a.prior_curve)=='8ff5500f49b34006f5c709882632d520c5934448d5891f2a1bf44a69f98997cd','exact qualified immutable mature trunk source');mature=json.loads(a.prior_curve.read_text())
 k='arm/03';host='stem';recs={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']};r=recs[k];shaft=np.asarray(r['originalFirstShaftIDs']);base=int(shaft[0]);b=0;n=60;bd=np.asarray(r['originalBoundaryIDs']);tr=np.asarray(r['originalTransitionIDs']);I=(bd-b)//n;js=list(range(36,44));Q=[]
 for i in range(int(I.min()),int(I.max())):
  for j in js[:-1]:Q.append([b+i*n+j%n,b+i*n+(j+1)%n,b+(i+1)*n+(j+1)%n,b+(i+1)*n+j%n])
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict predicate');exact=onlyfn(sat,'exact_sat')
 rows=[];station=tuple(mature['actualRows'][0]['actualParentMaterialStationSegmentAndPhase'])
 for f in (193,):
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];m=len(shaft);need(m==22 and n==60,'actual trunk material ring cardinalities');child=set(range(base,base+12*m));first=P[np.searchsorted(ids,shaft)];second=P[np.searchsorted(ids,shaft+m)];D=first.mean(0);T1=unit(second.mean(0)-D);offset=first-D;childrad=float(np.linalg.norm(offset,axis=1).mean())
  # Actual adjacent ancestor shaft source rings from original selected
  # local atlas IDs, not a fabricated extrapolated centerline. Scope
  # rings39..47 includes real old aperture span41..45 and neighbors.
  gridids=np.arange(b,b+48*n).reshape(48,n);ix=np.searchsorted(ids,gridids);need(np.array_equal(ids[ix],gridids),'actual original upstream ancestor material ring IDs');grid=P[ix];C0=grid.mean(1);radii=np.linalg.norm(grid-C0[:,None,:],axis=2).mean(1)
  if station is None:
   # Actual material patch span only. Find the closest point on
   # real ancestor centerline segments to the backwards axis ray from
   # original child first ring. Choose by exact line-segment projection.
   candidates=[]
   for j in range(int(I.min()),int(I.max())):
    S=C0[j];L=C0[j+1]-S;W=S-D;perp=L-T1*(L@T1);wp=W-T1*(W@T1)
    den=perp@perp;u=float(np.clip(-wp@perp/den,0,1)) if den>1e-20 else 0.
    for phase in (u,0.,1.):
     Y=S+phase*L;t=float((D-Y)@T1)
     if t<=0:continue
     err=float(np.linalg.norm(Y-(D-t*T1)));candidates.append((err,-t,j,phase))
   need(bool(candidates),'actual original material aperture has no ray-aligned station')
   _,_,j,u=min(candidates);station=(j,u)
  j,u=station;C=(1-u)*C0[j]+u*C0[j+1];localrad=float((1-u)*radii[j]+u*radii[j+1]);T0=unit(D-C);span=float(np.linalg.norm(D-C))
  # Proximal support ring lies at the measured ancestor cambial section.
  # Its radius is bounded by the actual parent local radius and retains
  # the original child first-ring cross-section profile.
  rootrad=min(1.12*childrad,.43*localrad);cent,tangent=curve(C,D,T0,T1);V=[]
  for i,(center,t) in enumerate(zip(cent,tangent)):
   x=i/(len(cent)-1);blend=x*x*(3-2*x);scale=(rootrad*(1-blend)+childrad*blend)/childrad;# A genuine basal cap section is transverse to the living root
   # tangent, not a copied oblique warped distal ring. Remove axial
   # displacement at the new root and blend the original measured
   # axial component smoothly back to the exact original shaft ring.
   axial=(offset@T1)[:,None]*T1;cross=(offset-axial)+blend*axial
   V.extend(center+rotate(cross,T1,t)*scale)
  V=np.asarray(V);V[-m:]=first;need(np.array_equal(V[-m:],first),'literal original child first ring exact');# Root cap is genuine measured transverse polygon, not a fan
  # over a nonconvex contour. Constrained ear triangulation retains all
  # perimeter vertices and produces explicit triangles for both fans.
  caporder=list(range(m-1,-1,-1));captris,caperror=triangulate(V[caporder]);newfaces=[tuple(caporder[j] for j in t) for t in captris]
  for i in range(8):
   for j in range(m):newfaces.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
  v=set(shaft.tolist());direction=[(u-base,w-base) for p in faces if set(p)<=child for u,w in zip(p,p[1:]+p[:1]) if u in v and w in v];need(len(direction)==m,'actual original first ring boundary winding')
  if (0,1) not in direction:newfaces=[tuple(reversed(v)) for v in newfaces]
  scope=set(range(b+39*n,b+48*n));checks=[]
  for fan in (0,1):
   A=[];AL=[]
   for j,v in enumerate(Q):
    z=v[fan:]+v[:fan]
    for i in (1,2):t=[z[0],z[i],z[i+1]];A.append(P[np.searchsorted(ids,t)]);AL.append(['original omitted ancestor material',j,i-1,t])
   actual,labels=tris(P,ids,faces,fi,scope,fan);A=np.r_[np.asarray(A),actual];AL += [['actual ancestor neighbor',j,l,t] for j,l,t in labels];N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]
   B,BL=tris(P,ids,faces,fi,child,fan);B0=[];T=[];lab=[]
   for j,v in enumerate(newfaces):
    z=v[fan:]+v[:fan]
    for i in range(1,len(z)-1):t=[z[0],z[i],z[i+1]];B0.append(V[t]);T.append(t);lab.append(['new true root transition',j,i-1,t])
   B0=np.asarray(B0);T=np.asarray(T);B1=np.r_[B,B0];BL=[['original child shaft',j,l,t] for j,l,t in BL]+lab
   ii,jj=np.nonzero(((A.min(1)[:,None]<=B1.max(1)[None]+1e-10)&(A.max(1)[:,None]>=B1.min(1)[None]-1e-10)).all(2));segs=[];material=[]
   for i,j in zip(ii,jj):
    u=intersect(A[i],B1[j])
    if u is None:continue
    ends=[]
    for x in u:
     a0=bary(x,A[i]);b0=bary(x,B1[j]);need(a0 is not None and b0 is not None and np.linalg.norm(a0@A[i]-x)<1e-8 and np.linalg.norm(b0@B1[j]-x)<1e-8,'actual parent-child chart')
     ends.append({'actualXYZ':x.tolist(),'actualAncestorMaterialBarycentric':a0.tolist(),'actualChildMaterialBarycentric':b0.tolist()})
    segs.append(u);material.append({'actualAncestorFacet':AL[i],'actualChildFacet':BL[j],'actualEndpoints':ends})
   graph=weld_graph(segs);signed=[];nearest_checks=[]
   for o in V[:m]:
    i,X,count=nearest_exact_bounded(o,A);signed.append(float((o-X)@N[i]));nearest_checks.append(count)
   ii,jj=np.nonzero(((B0.min(1)[:,None]<=B0.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=B0.min(1)[None]-1e-9)).all(2));sel=ii<jj;ii=ii[sel];jj=jj[sel];sel=~(T[ii,:,None]==T[jj,None,:]).any((1,2));ii=ii[sel];jj=jj[sel];selfhit=exact(B0[ii],B0[jj]);selfrows=[[int(i),int(j)] for i,j in zip(ii[selfhit],jj[selfhit])]
   # Exact original child shaft versus new root transition excluding only
   # actual shared first ring original IDs; all other pairs explicit.
   ii,jj=np.nonzero(((B0.min(1)[:,None]<=B.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=B.min(1)[None]-1e-9)).all(2));use=[u for u,(i,j) in enumerate(zip(ii,jj)) if not ({int(shaft[x-8*m]) for x in T[i] if x>=8*m}&set(BL[j][3]))];ii=ii[use];jj=jj[use];hit=exact(B0[ii],B[jj]);childrows=[[int(i),BL[j]] for i,j in zip(ii[hit],jj[hit])]
   X=[];XL=[];trans=set(tr.ravel())
   for p,j in zip(faces,fi):
    v=set(p)
    if v&trans or v<=scope or v<=child:continue
    z=p[fan:]+p[:fan]
    for i in range(1,len(z)-1):X.append(P[np.searchsorted(ids,[z[0],z[i],z[i+1]])]);XL.append([int(j),i-1])
   X=np.asarray(X);ii,jj=np.nonzero(((B0.min(1)[:,None]<=X.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=X.min(1)[None]-1e-9)).all(2));hit=exact(B0[ii],X[jj]);external=[[int(i),XL[j]] for i,j in zip(ii[hit],jj[hit])]
   checks.append({'fan':fan,'actualMaterialIntersectionGraph':graph,'actualMeasuredMaterialSegments':material,'actualProposedRootCapLocalNormalSignedDistancesM':signed,'actualNearestFacetExactCandidateCounts':nearest_checks,'actualCapAllInsideNearestOriginalAncestorPlane':max(signed)<0,'actualNewSelfStrictPairs':selfrows,'actualOriginalChildNonseatStrictPairs':childrows,'actualExternalStrictPairs':external,'held':not graph['closedSingleMeasuredInterface'] or max(signed)>=0 or bool(selfrows or childrows or external)})
  rows.append({'actualFrame':f,'actualParentOwner':host,'actualChildOwner':k,'actualParentMaterialStationSegmentAndPhase':station,'actualParentRadiusM':localrad,'actualOriginalChildRadiusM':childrad,'actualNewRootRadiusM':rootrad,'actualProposedCenterlineWorldXYZ':cent.tolist(),'actualProposedTransportedRootWorldXYZ':V.tolist(),'actualProposedRootFaces':newfaces,'actualExplicitCapConstrainedTriangles':len(captris),'actualCapOrientedAreaErrorM2':caperror,'actualOriginalFirstRingIDs':shaft.tolist(),'actualRetiredFoldedOriginalTransitionIDsOnlyIfFutureQualified':tr.tolist(),'actualChecks':checks,'held':any(x['held'] for x in checks),'actualOriginalSourceAllOtherVerticesAndActorsUnchanged':True,'actualExactOriginalMaterialStationAsMature':True})
 result={'kind':'Developmentally attached parent-centerline to actual original shaft curved material-root candidate; no original living branch shift, exact endpoint and source station across ages; no native/global claim.','species':a.species,'pins':PINS[a.species],'actualPriorRootCapContactSHA256':H(a.prior_curve),'actualRows':rows,'priorOldPhysicalHoldsRetained':True};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['actualFrame'],r['held'],[(x['actualMaterialIntersectionGraph']['closedSingleMeasuredInterface'],x['actualCapAllInsideNearestOriginalAncestorPlane'],len(x['actualNewSelfStrictPairs']),len(x['actualOriginalChildNonseatStrictPairs']),len(x['actualExternalStrictPairs'])) for x in r['actualChecks']]) for r in rows])
if __name__=='__main__':main()
