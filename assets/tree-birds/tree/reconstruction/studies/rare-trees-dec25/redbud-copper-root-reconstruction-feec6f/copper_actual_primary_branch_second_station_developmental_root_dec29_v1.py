"""Distinct Copper retained second material station: genuine parent-centerline root to actual second original shaft ring instead of translating or prolonging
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
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','5edb20fe12378db0816f1ff13ea2e32b0b17a8e98880867f143e526b3c35e4c3'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','f18677a7e0482882ab3b6082fcc21b18a9845d5b6f762c9216824d69750a644a')}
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
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=('copper-beech',))
 for k in ('receipt','bundle','young','prior','prior_curve','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.prior))==PINS[a.species],'exact actual source and no feasible prior straight-root interval')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());old=json.loads(a.prior.read_text());need(all(not x['actualCommonFeasible'] for x in old['actualRows']),'prior all straight-root intervals held');need(H(a.prior_curve)=='8b92934f0937f8c3644b3e9998b2ebf175ac2fc99109537a77c2b1b10474e0cf' and all(x['held'] for x in json.loads(a.prior_curve.read_text())['actualRows']),'old shortest radial centerline candidate held')
 k=q['target'];host=k.rsplit('/',1)[0];recs={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']};r=recs[k];hr=recs[host];oldfirst=np.asarray(r['originalFirstShaftIDs']);shaft=oldfirst+len(oldfirst);base=int(shaft[0]);b=hr['originalFirstShaftIDs'][0];n=len(hr['originalFirstShaftIDs']);bd=np.asarray(r['originalBoundaryIDs']);tr=np.asarray(r['originalTransitionIDs']);I=(bd-b)//n;js=list(range(4,10));Q=[]
 for i in range(int(I.min()),int(I.max())):
  for j in js[:-1]:Q.append([b+i*n+j%n,b+i*n+(j+1)%n,b+(i+1)*n+(j+1)%n,b+(i+1)*n+j%n])
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict predicate');exact=onlyfn(sat,'exact_sat')
 rows=[];station=None
 for f in (193,282,506):
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];child=set(range(base,base+36));first=P[np.searchsorted(ids,shaft)];second=P[np.searchsorted(ids,shaft+6)];D=first.mean(0);T1=unit(second.mean(0)-D);offset=first-D;childrad=float(np.linalg.norm(offset,axis=1).mean())
  # Actor supports and daughter roots are kept exact. Retire only
  # original root-side first material interval if every attached source
  # organ point is closer to a retained actual shaft section and no
  # original daughter root starts on retired section.
  old0=P[np.searchsorted(ids,oldfirst)].mean(0);old1=first.mean(0);station0=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==k);CS=np.asarray(station0['actualMaterialStationCenters']);S0=CS[:-1];D0=np.diff(CS,axis=0);actorrows=[]
  for arow in q['actualAgeRows'][str(f)]['actualAttachedOriginalActors']:
   if arow['originalRow']['owner']!=k:continue
   point=np.asarray(arow['physicalSeat']);u0=np.clip(np.sum((point-S0)*D0,axis=1)/np.sum(D0*D0,axis=1),0,1);P0=S0+u0[:,None]*D0;dis=np.linalg.norm(P0-point,axis=1);j0=int(np.argmin(dis));actorrows.append({'group':arow['group'],'index':arow['index'],'originalSeat':arow['originalRow']['seat'],'nearestActualOriginalSegment':j0,'actualOriginalActorPoint':point.tolist(),'actualRetainedSupport':j0>=1})
  daughters=[]
  for z0 in q['actualAgeRows'][str(f)]['actualBranchStationGeometry']:
   if z0['owner'] not in q['actualOriginalDaughters']:continue
   point=np.asarray(z0['actualMaterialStationCenters'][0]);u0=np.clip(np.sum((point-S0)*D0,axis=1)/np.sum(D0*D0,axis=1),0,1);P0=S0+u0[:,None]*D0;j0=int(np.argmin(np.linalg.norm(P0-point,axis=1)));daughters.append({'actualDaughter':z0['owner'],'nearestActualOriginalSegment':j0,'actualRetainedSupport':j0>=1})
  need(all(z['actualRetainedSupport'] for z in actorrows+daughters),'no original attached actor/daughter first-interval support retired')
  ancestor=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==host);C0=np.asarray(ancestor['actualMaterialStationCenters']);radii=np.asarray(ancestor['actualMaterialStationRadii'])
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
   x=i/(len(cent)-1);blend=x*x*(3-2*x);scale=(rootrad*(1-blend)+childrad*blend)/childrad;V.extend(center+rotate(offset,T1,t)*scale)
  V=np.asarray(V);V[-6:]=first;need(np.array_equal(V[-6:],first),'literal original child first ring exact');newfaces=[tuple(range(5,-1,-1))]
  for i in range(8):
   for j in range(6):newfaces.append((i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j))
  v=set(shaft.tolist());direction=[(u-base,w-base) for p in faces if set(p)<=child for u,w in zip(p,p[1:]+p[:1]) if u in v and w in v];need(len(direction)==6,'actual original first ring boundary winding')
  if (0,1) not in direction:newfaces=[tuple(reversed(v)) for v in newfaces]
  scope=set(range(b,b+len(C0)*n));checks=[]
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
   graph=weld_graph(segs);signed=[]
   for o in V[:6]:
    X=np.asarray([closest(o,t) for t in A]);i=int(np.argmin(np.linalg.norm(X-o,axis=1)));signed.append(float((o-X[i])@N[i]))
   ii,jj=np.nonzero(((B0.min(1)[:,None]<=B0.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=B0.min(1)[None]-1e-9)).all(2));sel=ii<jj;ii=ii[sel];jj=jj[sel];sel=~(T[ii,:,None]==T[jj,None,:]).any((1,2));ii=ii[sel];jj=jj[sel];selfhit=exact(B0[ii],B0[jj]);selfrows=[[int(i),int(j)] for i,j in zip(ii[selfhit],jj[selfhit])]
   # Exact original child shaft versus new root transition excluding only
   # actual shared first ring original IDs; all other pairs explicit.
   ii,jj=np.nonzero(((B0.min(1)[:,None]<=B.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=B.min(1)[None]-1e-9)).all(2));use=[u for u,(i,j) in enumerate(zip(ii,jj)) if not ({int(shaft[x-48]) for x in T[i] if x>=48}&set(BL[j][3]))];ii=ii[use];jj=jj[use];hit=exact(B0[ii],B[jj]);childrows=[[int(i),BL[j]] for i,j in zip(ii[hit],jj[hit])]
   X=[];XL=[];trans=set(tr.ravel())|set(oldfirst.tolist())
   for p,j in zip(faces,fi):
    v=set(p)
    if v&trans or v<=scope or v<=child:continue
    z=p[fan:]+p[:fan]
    for i in range(1,len(z)-1):X.append(P[np.searchsorted(ids,[z[0],z[i],z[i+1]])]);XL.append([int(j),i-1])
   X=np.asarray(X);ii,jj=np.nonzero(((B0.min(1)[:,None]<=X.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=X.min(1)[None]-1e-9)).all(2));hit=exact(B0[ii],X[jj]);external=[[int(i),XL[j]] for i,j in zip(ii[hit],jj[hit])]
   checks.append({'fan':fan,'actualMaterialIntersectionGraph':graph,'actualMeasuredMaterialSegments':material,'actualProposedRootCapLocalNormalSignedDistancesM':signed,'actualCapAllInsideNearestOriginalAncestorPlane':max(signed)<0,'actualNewSelfStrictPairs':selfrows,'actualOriginalChildNonseatStrictPairs':childrows,'actualExternalStrictPairs':external,'held':not graph['closedSingleMeasuredInterface'] or max(signed)>=0 or bool(selfrows or childrows or external)})
  rows.append({'actualFrame':f,'actualParentOwner':host,'actualChildOwner':k,'actualParentMaterialStationSegmentAndPhase':station,'actualParentRadiusM':localrad,'actualOriginalChildRadiusM':childrad,'actualNewRootRadiusM':rootrad,'actualProposedCenterlineWorldXYZ':cent.tolist(),'actualProposedTransportedRootWorldXYZ':V.tolist(),'actualProposedRootFaces':newfaces,'actualRetainedSecondRingIDs':shaft.tolist(),'actualOriginalFirstRingToRetireOnlyIfFutureClosure':oldfirst.tolist(),'actualOriginalActorSupportRoster':actorrows,'actualOriginalDaughterSupportRoster':daughters,'actualRetiredFoldedOriginalTransitionIDsOnlyIfFutureQualified':tr.tolist(),'actualChecks':checks,'held':any(x['held'] for x in checks),'actualOriginalSourceAllOtherVerticesAndActorsUnchanged':True})
 result={'kind':'Developmentally attached parent-centerline to actual original shaft curved material-root candidate; no original living branch shift, exact endpoint and source station across ages; no native/global claim.','species':a.species,'pins':PINS[a.species],'actualPriorCurveSHA256':H(a.prior_curve),'actualRows':rows,'priorOldPhysicalHoldsRetained':True};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['actualFrame'],r['held'],[(x['actualMaterialIntersectionGraph']['closedSingleMeasuredInterface'],x['actualCapAllInsideNearestOriginalAncestorPlane'],len(x['actualNewSelfStrictPairs']),len(x['actualOriginalChildNonseatStrictPairs']),len(x['actualExternalStrictPairs'])) for x in r['actualChecks']]) for r in rows])
if __name__=='__main__':main()
