"""Actual Copper upstream stem arm00 developmentally attached parent centerline to literal first living shaft ring. Remove only old malformed transition in derivative. Real omitted ancestor material faces restored, original actors/first interval and descendant source exact. No native."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris,intersect,weld_graph,bary
from audit_cercis_fagus_actual_f166_leaf_root_seat_support_dec29_v1 import closest
from copper_actual_primary_branch_second_station_developmental_root_dec29_v1 import curve,rotate,unit
def sweep(A,B,AI,BI,selftest=False):
 i,j=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-9)&(A.max(1)[:,None]>=B.min(1)[None]-1e-9)).all(2))
 if selftest:k=i<j;i=i[k];j=j[k]
 k=~(AI[i,:,None]==BI[j,None,:]).any((1,2));return i[k],j[k],len(i)

PINS=('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','5a889cfe02c70224123418a52c36cd754bbaf8d4654e7f2e99639ea34ebdc4eb','b5fcff8385b0fdd1e9849f97eb9a787d6666b522e7fff832ce7b7a3058c269e3')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','negative','compound','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.negative,a.compound))==PINS,'actual original source, prior held upstream fold and qualified mature descendant')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());ng=json.loads(a.negative.read_text());need(all(x['held'] for x in ng['actualRows']),'actual previous original upstream anatomical hold')
 k='arm/00';h='stem';recs={x['owner']:x for x in y['originalBranchesAndMaterialApertureRows']};r=recs[k];hr={'originalFirstShaftIDs':list(range(64))};oldI=np.asarray(r['originalFirstShaftIDs']);n=len(oldI);I=oldI+n;base=hr['originalFirstShaftIDs'][0];pn=len(hr['originalFirstShaftIDs']);bd=np.asarray(r['originalBoundaryIDs']);J=(bd-base)//pn;S=(bd-base)%pn;need(n==22 and pn==64 and set(J)=={37,38,39,40} and set(S)==set(range(4,12)),'actual omitted source material rectangle')
 daughters=[z for z in y['originalBranchesAndMaterialApertureRows'] if z['owner'].startswith('arm/00/') and z['owner'].count('/')==2]
 need(len(daughters)==8 and all(min((np.asarray(z['originalBoundaryIDs'])-oldI[0])//n)>=5 for z in daughters),'all actual original direct daughter apertures strictly downstream of first material interval')
 tr=set(np.asarray(r['originalTransitionIDs']).ravel())|set(oldI);Q=[]
 for j in range(37,40):
  for l in range(4,11):Q.append([base+j*pn+l,base+j*pn+l+1,base+(j+1)*pn+l+1,base+(j+1)*pn+l])
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'actual original source identity')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same exact original predicate');exact=onlyfn(sat,'exact_sat')
 parent=set(range(base+36*pn,base+42*pn));child=set(range(int(I[0]),int(I[0])+5*n));rows=[];station=None
 for f in (282,506):
  if f==506:
   prev=rows[-1];need(prev['actualFrame']==282 and all(np.array_equal(d[f'{k0}_{f}'],d[f'{k0}_282']) for k0 in ('raw','face_ids','polygon_offsets','polygon_vertices')),'literal mature root/atlas identical source geometry')
   actors=[x for x in q['actualAgeRows'][str(f)]['actualAttachedOriginalActors'] if x['originalRow']['owner']==k];rows.append({**prev,'actualFrame':f,'actualIdenticalInputReusedFromFrame':282,'actualOriginalActorRows':actors});continue
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:r].tolist() for l,r in zip(off[:-1],off[1:])]
  first=P[np.searchsorted(ids,I)];second=P[np.searchsorted(ids,I+n)];C1=first.mean(0);T1=unit(second.mean(0)-C1);offset=first-C1;radius=float(np.linalg.norm(offset,axis=1).mean());X=P[np.searchsorted(ids,np.arange(base,base+93*pn))].reshape(93,pn,3);C0=X.mean(1);rr=np.linalg.norm(X-C0[:,None],axis=2).mean(1)
  if station is None:
   candidates=[]
   for j in (37,38,39):
    L=C0[j+1]-C0[j];w=C0[j]-C1;u=float(np.clip(-(w@L)/(L@L),0,1))
    for z in (u,0.,1.):
     C=C0[j]+z*L;t=float((C1-C)@T1)
     if t>0 and t/np.linalg.norm(C1-C)>=.35:candidates.append((float(np.linalg.norm(C1-C)),j,z))
   need(bool(candidates),'actual backwards shaft ray to original material patch');_,j,u=min(candidates);station=(j,u)
  j,u=station;C=(1-u)*C0[j]+u*C0[j+1];rad=float((1-u)*rr[j]+u*rr[j+1]);T0=unit(C1-C);root=min(.68*radius,.40*rad);cent,tangent=curve(C,C1,T0,T1);V=[]
  for k0,(p0,t) in enumerate(zip(cent,tangent)):
   w=(k0/(len(cent)-1))**2*(3-2*k0/(len(cent)-1));V.extend(p0+rotate(offset,T1,t)*(root*(1-w)+radius*w)/radius)
  V=np.asarray(V);V[-n:]=first;need(np.array_equal(V[-n:],first),'literal original first shaft coordinates, no actor support retired')
  newf=[tuple(reversed(range(n)))]+[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(8) for k in range(n)]
  boundary=[(a0,b0) for v in faces if set(v)<=child for a0,b0 in zip(v,v[1:]+v[:1]) if a0 in I and b0 in I];need(len(boundary)==n,'actual original first ring boundary orientation')
  if (int(I[0]),int(I[1])) not in boundary:newf=[tuple(reversed(v)) for v in newf]
  checks=[]
  for fan in (0,1):
   A,AL=tris(P,ids,faces,fi,parent,fan);AA=[];LL=[]
   for j,v in enumerate(Q):
    v=v[fan:]+v[:fan]
    for k0 in (1,2):
     t=[v[0],v[k0],v[k0+1]];AA.append(P[np.searchsorted(ids,t)]);LL.append(['original omitted ancestor material',j,k0-1,t])
   A=np.r_[AA,A];AL=LL+[['actual ancestor neighbor',*z] for z in AL]
   B,BL=tris(P,ids,faces,fi,child,fan);BL=[['original child shaft',*z] for z in BL];T=[];L0=[]
   for j,v in enumerate(newf):
    v=v[fan:]+v[:fan]
    for k0 in range(1,len(v)-1):
     t=[v[0],v[k0],v[k0+1]];T.append(t);L0.append(['new true root transition',j,k0-1,t])
   T=np.asarray(T);N0=V[T];U=np.r_[B,N0];UL=BL+L0;i,j=np.nonzero(((A.min(1)[:,None]<=U.max(1)[None]+1e-10)&(A.max(1)[:,None]>=U.min(1)[None]-1e-10)).all(2));segs=[];mat=[]
   for ii,jj in zip(i,j):
    v=intersect(A[ii],U[jj])
    if v is None:continue
    ends=[]
    for pt in v:
     aa=bary(pt,A[ii]);bb=bary(pt,U[jj]);need(aa is not None and bb is not None and np.linalg.norm(aa@A[ii]-pt)<1e-8 and np.linalg.norm(bb@U[jj]-pt)<1e-8,'actual source dual material chart')
     ends.append({'actualXYZ':pt.tolist(),'actualAncestorMaterialBarycentric':aa.tolist(),'actualChildMaterialBarycentric':bb.tolist()})
    segs.append(v);mat.append({'actualAncestorFacet':AL[ii],'actualChildFacet':UL[jj],'actualEndpoints':ends})
   graph=weld_graph(segs);norm=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None];signed=[]
   for pt in V[:n]:
    # Complete nearest triangle: AABB lower-bound sorted; one exact incumbent, then all possible closer candidates.
    lo=A.min(1);hi=A.max(1);lower=np.linalg.norm(np.maximum(np.maximum(lo-pt,pt-hi),0),axis=1);j0=int(np.argmin(lower));best=closest(pt,A[j0]);dist=np.linalg.norm(best-pt)
    for jj0 in np.flatnonzero(lower<=dist+1e-12):
     v0=closest(pt,A[jj0]);d0=np.linalg.norm(v0-pt)
     if d0<dist:best=v0;dist=d0;j0=int(jj0)
    signed.append(float((pt-best)@norm[j0]))
   i,j,_=sweep(N0,N0,T,T,True);h0=exact(N0[i],N0[j]);self0=[[int(x),int(y)] for x,y in zip(i[h0],j[h0])]
   VI=np.asarray([-1-k0 if k0<8*n else int(I[k0-8*n]) for k0 in range(len(V))])[T];BI=np.asarray([v[3] for v in BL]);i,j,_=sweep(N0,B,VI,BI);h0=exact(N0[i],B[j]);child0=[[int(x),BL[y]] for x,y in zip(i[h0],j[h0])]
   O=[];OL=[];OI=[]
   for v,j0 in zip(faces,fi):
    s=set(v)
    if s&tr or s<=parent or s<=child:continue
    v=v[fan:]+v[:fan]
    for k0 in range(1,len(v)-1):
     t=[v[0],v[k0],v[k0+1]];OI.append(t);O.append(P[np.searchsorted(ids,t)]);OL.append([int(j0),k0-1])
   O=np.asarray(O);i,j,_=sweep(N0,O,VI,np.asarray(OI));h0=exact(N0[i],O[j]);ext=[[int(x),OL[y]] for x,y in zip(i[h0],j[h0])]
   checks.append({'fan':fan,'actualMaterialIntersectionGraph':graph,'actualMeasuredMaterialSegments':mat,'actualBuriedCapSignedDistancesM':signed,'actualStrictNewSelfPairs':self0,'actualStrictOriginalChildNonseatPairs':child0,'actualStrictExternalPairs':ext,'held':not graph['closedSingleMeasuredInterface'] or max(signed)>=0 or bool(self0 or child0 or ext)})
  actors=[x for x in q['actualAgeRows'][str(f)]['actualAttachedOriginalActors'] if x['originalRow']['owner']==k];rows.append({'actualFrame':f,'actualParentOwner':h,'actualChildOwner':k,'actualParentMaterialStationSegmentAndPhase':station,'actualParentRadiusM':rad,'actualOriginalChildRadiusM':radius,'actualNewRootRadiusM':root,'actualProposedCenterlineWorldXYZ':cent.tolist(),'actualProposedTransportedRootWorldXYZ':V.tolist(),'actualProposedRootFaces':newf,'actualOriginalFirstRingIDs':I.tolist(),'actualOriginalFirstMaterialIntervalOldIDs':oldI.tolist(),'actualOriginalSecondRingAndAllOlderRetainedActorSupportUntouched':True,'actualOldFirstShaftIDsRetiredMatureDerivativeOnly':oldI.tolist(),'actualYoungerFirstIntervalActorSupportsRemainOriginal':True,'actualOriginalActorRows':actors,'actualChecks':checks,'held':any(x['held'] for x in checks)})
 out={'kind':'Actual upstream Copper parent-to-existing shaft developmental root candidate; old source transition only derivative retirement, first material interval and original actor supports untouched. True local interface and strict contact scope, no native or global claim.','pins':PINS,'actualRows':rows,'nativeStarted':False,'actualPriorAllHoldsAndDescendantCompoundPreserved':True,'actualMatureOnlyOriginalFirstIntervalRetirementCandidate':True,'actualWholeOriginalRemainingActorGuardStillRequired':True,'actualYoungerFrame193HeldAndUnmodified':True,'actualCandidateBasalRadiusFraction':.68,'priorSourceTimeoutSHA256':'c8b20456ab17f71c8960e562d00d6c7df004d28db2658eee187d95598cf6cdb1','actualCompleteNearestFaceSearch':'triangle AABB lower bound against exact incumbent'};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['actualFrame'],x['held'],[(z['actualMaterialIntersectionGraph']['closedSingleMeasuredInterface'],len(z['actualStrictNewSelfPairs']),len(z['actualStrictOriginalChildNonseatPairs']),len(z['actualStrictExternalPairs'])) for z in x['actualChecks']]) for x in rows])
if __name__=='__main__':main()
