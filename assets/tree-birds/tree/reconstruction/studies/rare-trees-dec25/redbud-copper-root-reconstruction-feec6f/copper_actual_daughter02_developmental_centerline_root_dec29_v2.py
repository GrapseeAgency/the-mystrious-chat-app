"""Distinct daughter02 actual source analytically nearest compatible centerline developmental root: original cap extension was inward-oriented relative to its shaft. Preserve original first ring because mature actor owns that interval. Transport measured original cross section from real parent cambial centerline with anatomically compatible terminal tangent. No native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris,intersect,weld_graph,bary
from audit_cercis_fagus_actual_f166_leaf_root_seat_support_dec29_v1 import closest
from copper_actual_primary_branch_second_station_developmental_root_dec29_v1 import unit,rotate,curve
def sweep(A,B,AI,BI,self0=False):
 # Same original conservative +/-1e-9m AABB, no dropped candidate,
 # directly broadcast only local candidate size. Original strict SAT unchanged.
 i,j=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-9)&(A.max(1)[:,None]>=B.min(1)[None]-1e-9)).all(2))
 if self0:k=i<j;i=i[k];j=j[k]
 k=~(AI[i,:,None]==BI[j,None,:]).any((1,2));return i[k],j[k],len(i)

PINS=('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','6f74f9fc2290b1571d80fe2932ef8c93f609009f8cf5ffcf7276f404774bdeaa','b59b3c899ca2f0026b098c0c1a8542c84dbda57b1b47628b6d46fd3083ec98a4','0d80c4754a7de92b56b1c1ef396935580e92b59ce62eb4f6676584c340c303bf')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','prior','negative','compound','timeout_hold','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and H(a.timeout_hold)=='12e2bf1ca9ab25a6155e7735d918fd3b3e715d97cea61fe733a38920f47e82bd' and tuple(H(x) for x in (a.receipt,a.bundle,a.prior,a.negative,a.compound))==PINS,'exact source and previous boundary negative')
 q=json.loads(a.receipt.read_text());pr=json.loads(a.prior.read_text());ng=json.loads(a.negative.read_text());co=json.loads(a.compound.read_text());need(all(x['held'] for x in ng['actualRows']),'previous actual boundary hold')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact original source')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict source predicate');exact=onlyfn(sat,'exact_sat')
 rows=[];station=None;k=q['target']+'/02';host=q['target']
 for r in pr['actualRows']:
  f=r['actualFrame']
  if rows:
   prev=rows[0];f0=prev['actualFrame']
   need(all(np.array_equal(d[f'{n}_{f}'],d[f'{n}_{f0}']) for n in ('raw','face_ids','polygon_offsets','polygon_vertices')),'literal original mature geometry and topology exactly identical')
   need(all(next(x for x in co['actualRows'] if x['frame']==f and x['fan']==fan)['actualLocalXYZFloat32SHA256']==next(x for x in co['actualRows'] if x['frame']==f0 and x['fan']==fan)['actualLocalXYZFloat32SHA256'] and next(x for x in co['actualRows'] if x['frame']==f and x['fan']==fan)['actualLocalTrianglesSHA256']==next(x for x in co['actualRows'] if x['frame']==f0 and x['fan']==fan)['actualLocalTrianglesSHA256'] and next(x for x in co['actualRows'] if x['frame']==f and x['fan']==fan)['actualLocalOriginalSourceLabels']==next(x for x in co['actualRows'] if x['frame']==f0 and x['fan']==fan)['actualLocalOriginalSourceLabels'] for fan in (0,1)),'literal qualified neighboring compound geometry and labels identical')
   a0=next(x for x in pr['actualRows'] if x['actualFrame']==f0);need(r['actualOriginalRingXYZ']==a0['actualOriginalRingXYZ'] and r['actualNewEmbeddedRootXYZ']==a0['actualNewEmbeddedRootXYZ'],'actual original prior proximal positions exactly identical')
   rows.append({**prev,'actualFrame':f,'actualIdenticalPhysicalGeometryReplayFrame':f0,'actualOriginalActorRows':r['actualUnchangedAttachedActorRecords']});continue
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])]
  I=np.asarray(r['actualOriginalDaughterRingIDs']);first=P[np.searchsorted(ids,I)];second=P[np.searchsorted(ids,I+6)];D=first.mean(0);T1=unit(second.mean(0)-D);offset=first-D;childrad=float(np.linalg.norm(offset,axis=1).mean());old=np.asarray(r['actualNewEmbeddedRootXYZ']);oldaxis=unit(D-old.mean(0));need(float(oldaxis@T1)<0,'actual prior root attached backwards relative to living shaft tangent')
  st=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==host);C0=np.asarray(st['actualMaterialStationCenters']);radii=np.asarray(st['actualMaterialStationRadii'])
  if station is None:
   candidates=[]
   for j in range(1,len(C0)-1):
    S=C0[j];L=C0[j+1]-S
    # Continuous analytic feasible interval, not endpoints-only:
    # dot >= .35*chord and at least two original radii projected.
    w=D-S;p=float(w@T1);v=float(L@T1);a0=v*v-.35**2*float(L@L);b0=-2*p*v+2*.35**2*float(w@L);c0=p*p-.35**2*float(w@w)
    roots=np.roots([a0,b0,c0]) if abs(a0)>1e-20 else np.roots([b0,c0])
    test=[0.,1.,float(np.clip((w@L)/(L@L),0,1))]
    if abs(v)>1e-12:test.append((p-2*childrad)/v)
    test.extend(float(x.real) for x in roots if abs(x.imag)<1e-12)
    for phase in test:
     if not 0<=phase<=1:continue
     C=S+phase*L;delta=D-C;span=np.linalg.norm(delta);proj=float(delta@T1)
     if proj>=2*childrad-1e-12 and proj/span>=.35-1e-12:candidates.append((span,j,phase))
   need(bool(candidates),'no anatomical centerline point before original ring');_,j,u=min(candidates);station=(j,u)
  j,u=station;C=(1-u)*C0[j]+u*C0[j+1];T0=unit(D-C);rad=float((1-u)*radii[j]+u*radii[j+1]);root=min(1.12*childrad,.43*rad);cent,tangent=curve(C,D,T0,T1);V=[]
  for n,(p0,t) in enumerate(zip(cent,tangent)):
   x=n/(len(cent)-1);w=x*x*(3-2*x);V.extend(p0+rotate(offset,T1,t)*(root*(1-w)+childrad*w)/childrad)
  V=np.asarray(V);V[-6:]=first;newf=[tuple(range(5,-1,-1))]+[(6*i+j,6*i+(j+1)%6,6*(i+1)+(j+1)%6,6*(i+1)+j) for i in range(8) for j in range(6)]
  cap=r['actualOriginalBaseCapFaceID'];child=set(range(int(I[0]),int(I[0])+30));hostscope=set(range(42570,42606));boundary=[(i,j) for v,fid in zip(faces,fi) if fid!=cap and set(v)<=child for i,j in zip(v,v[1:]+v[:1]) if i in I and j in I]
  need(len(boundary)==6,'actual source shaft boundary')
  if (int(I[0]),int(I[1])) not in boundary:newf=[tuple(reversed(v)) for v in newf]
  checks=[]
  for fan in (0,1):
   A,AL=tris(P,ids,faces,fi,hostscope,fan);U,UL=tris(P,ids,faces,fi,child,fan);sel=[i for i,x in enumerate(UL) if x[0]!=cap];U=U[sel];UL=[UL[i] for i in sel]
   T=[];BL=[]
   for j,v in enumerate(newf):
    v=v[fan:]+v[:fan]
    for i in range(1,len(v)-1):T.append([v[0],v[i],v[i+1]]);BL.append(['new true root transition',j,i-1,[-1-k if k<48 else int(I[k-48]) for k in T[-1]]])
   T=np.asarray(T);B=V[T];i0,j0=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-10)&(A.max(1)[:,None]>=B.min(1)[None]-1e-10)).all(2));segs=[];material=[]
   for i,j in zip(i0,j0):
    x=intersect(A[i],B[j])
    if x is None:continue
    ends=[]
    for pt in x:
     aa=bary(pt,A[i]);bb=bary(pt,B[j]);need(aa is not None and bb is not None and np.linalg.norm(aa@A[i]-pt)<1e-8 and np.linalg.norm(bb@B[j]-pt)<1e-8,'actual dual chart')
     ends.append({'actualXYZ':pt.tolist(),'actualParentMaterialBarycentric':aa.tolist(),'actualChildMaterialBarycentric':bb.tolist()})
    segs.append(x);material.append({'actualParentFacet':AL[i],'actualChildFacet':BL[j],'actualEndpoints':ends})
   graph=weld_graph(segs);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N/=np.linalg.norm(N,axis=1)[:,None];signed=[]
   for pt in V[:6]:
    cp=np.array([closest(pt,t) for t in A]);j=int(np.argmin(np.linalg.norm(cp-pt,axis=1)));signed.append(float((pt-cp[j])@N[j]))
   i,j,_=sweep(B,B,T,T,True);h=exact(B[i],B[j]);self0=[[int(x),int(y)] for x,y in zip(i[h],j[h])]
   VI=np.asarray([-1-k if k<48 else int(I[k-48]) for k in range(len(V))])[T];UI=np.asarray([v[2] for v in UL]);i,j,_=sweep(B,U,VI,UI);h=exact(B[i],U[j]);child0=[[int(x),UL[y]] for x,y in zip(i[h],j[h])]
   X=[];XL=[];XV=[];comp=next(x for x in co['actualRows'] if x['frame']==f and x['fan']==fan);need(not comp['held'],'actual current mature compound')
   W=np.asarray(comp['actualLocalXYZFloat32'],float);Q0=np.asarray(comp['actualLocalTriangles']);tokens=comp['actualLocalVertexTokens'];wi=np.asarray([int(x[2:]) if x.startswith('v:') and int(x[2:])>=0 else -10000 for x in tokens])[Q0]
   for p0,v,j0 in zip(W[Q0],wi,comp['actualLocalOriginalSourceLabels']):
    if j0[0]=='shared original shaft':continue
    X.append(p0);XV.append(v);XL.append(j0)
   removed=set(comp['actualRetiredOriginalFaceIDs'])
   for v,j in zip(faces,fi):
    if j in removed or j==cap or set(v)<=hostscope or set(v)<=child:continue
    v=v[fan:]+v[:fan]
    for n in range(1,len(v)-1):
     t=[v[0],v[n],v[n+1]];X.append(P[np.searchsorted(ids,t)]);XV.append(t);XL.append([int(j),n-1])
   X=np.asarray(X);XV=np.asarray(XV);i,j,_=sweep(B,X,VI,XV);h=exact(B[i],X[j]);ext=[[int(x),XL[y]] for x,y in zip(i[h],j[h])]
   checks.append({'fan':fan,'actualMeasuredMaterialGraph':graph,'actualMeasuredMaterialSegments':material,'actualBuriedCapSignedDistancesM':signed,'actualStrictNewSelfPairs':self0,'actualStrictOldChildNonseatPairs':child0,'actualStrictExternalPairs':ext,'held':not graph['closedSingleMeasuredInterface'] or max(signed)>=0 or bool(self0 or child0 or ext)})
  rows.append({'actualFrame':f,'actualOriginalFirstRingIDs':I.tolist(),'actualOriginalFirstRingXYZ':first.tolist(),'actualOriginalFirstIntervalAndActorsUnchanged':True,'actualOriginalActorRows':r['actualUnchangedAttachedActorRecords'],'actualPriorInwardRootAxisDotOriginalShaft':float(oldaxis@T1),'actualNewRootAxisDotOriginalShaft':float(T0@T1),'actualParentMaterialStationSegmentAndPhase':station,'actualProposedCenterlineWorldXYZ':cent.tolist(),'actualProposedRootXYZ':V.tolist(),'actualProposedRootFaces':newf,'actualChecks':checks,'held':any(x['held'] for x in checks)})
 result={'kind':'Actual daughter02 anatomical developmental root candidate correcting prior inward extension with original first interval and mature actor preserved. No native or global claim.','pins':PINS,'actualRows':rows,'priorHoldsUnchanged':True,'actualPriorTimeoutHoldSHA256':H(a.timeout_hold)};a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['actualFrame'],x['held'],[(z['actualMeasuredMaterialGraph']['closedSingleMeasuredInterface'],len(z['actualStrictNewSelfPairs']),len(z['actualStrictOldChildNonseatPairs']),len(z['actualStrictExternalPairs'])) for z in x['actualChecks']]) for x in rows])
if __name__=='__main__':main()
