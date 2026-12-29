"""V2 identifier-only correction, distinct proximal root-extension of the original first-ring shaft.
No original wood or actor geometry moves. The actual open cut terminates
on first-ring edges; extend backwards by one measured original first
internode length, restore literal omitted ancestor patch, test closed
material cut against neighboring original ancestor facets. Added cap
must lie inside true local ancestor face planes. Local external strict
contacts must pass. Not native, not a welded aperture or final artwork."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris,intersect,weld_graph,bary
from audit_cercis_fagus_actual_f166_leaf_root_seat_support_dec29_v1 import closest
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','6aede6a7ae9c9625f71256705bc36a41848b61f10967ff82e24fa2d9ef1003ee','7bef3ce26f18bd4aab322bd265e39b49e34dfce8f6868584ebb72f7257f3b4df'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','07bf2087f1ac1f4180b33d0b8fb7d456bd43626f306969f7e88ebb11a1dff51c','5e6cb4e972d3dabde7ccbf9e9cbf9a23c7bfce629eb263c8b119e7f230c2c5fd')}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS)
 for k in ('receipt','bundle','young','radial','open','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.radial,a.open))==PINS[a.species],'exact prior source and measured open cut')
 q=json.loads(a.receipt.read_text());young=json.loads(a.young.read_text());rad=json.loads(a.radial.read_text());oldcut=json.loads(a.open.read_text())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact original source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same exact strict predicate');exact=onlyfn(sat,'exact_sat')
 rows=[]
 for r in rad['actualRows']:
  f=r['actualFrame'];P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];base=r['actualOriginalFirstShaftRingIDs'][0];shaft=set(range(base,base+42));I=np.arange(base,base+6);old=P[np.searchsorted(ids,I)];next_ring=P[np.searchsorted(ids,I+6)];delta=next_ring.mean(0)-old.mean(0);E=old-delta;V=np.r_[E,old];rootids=[f'new-root:{i}' for i in range(6)]
  # Source side orientation derived from actual original first-ring boundary edge.
  v=set(I.tolist());directions=[]
  for face in faces:
   if not set(face)<=shaft:continue
   for u,w in zip(face,face[1:]+face[:1]):
    if u in v and w in v:directions.append((u-base,w-base))
  need(len(directions)==6,'actual first shaft ring boundary winding')
  newfaces=[tuple(range(5,-1,-1))]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
  # new extension upper boundary must oppose original shaft side orientation
  if (0,1) not in directions:newfaces=[tuple(reversed(p)) for p in newfaces]
  check={}
  for fan in (0,1):
   prior=next(x for x in oldcut['actualRows'] if x['actualFrame']==f and x['fan']==fan);need(prior['held'],'original open cut stays held')
   A=[];AL=[]
   for j,v in enumerate(r['actualOriginalOmittedAncestorQuads']):
    z=v[fan:]+v[:fan]
    for l in (1,2):t=[z[0],z[l],z[l+1]];A.append(P[np.searchsorted(ids,t)]);AL.append(['original omitted ancestor material',j,l-1,t])
   rec=next(x for x in young['originalBranchesAndMaterialApertureRows'] if x['owner']==r['actualAncestorOwner']);base0=rec['originalFirstShaftIDs'][0];n=len(rec['originalFirstShaftIDs']);stations=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==r['actualAncestorOwner']);scope=set(range(base0,base0+len(stations['actualMaterialStationCenters'])*n))
   actual,labels=tris(P,ids,faces,fi,scope,fan);A=np.r_[np.asarray(A),actual];AL += [['actual neighbor ancestor',j,l,t] for j,l,t in labels];N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]
   B,BL=tris(P,ids,faces,fi,shaft,fan);B0=[];newlabels=[]
   for j,p in enumerate(newfaces):
    z=p[fan:]+p[:fan]
    for l in range(1,len(z)-1):
     t=[z[0],z[l],z[l+1]];B0.append(V[t]);newlabels.append(['added one actual first internode extension',j,l-1,[rootids[i] if i<6 else int(I[i-6]) for i in t]])
   B0=np.asarray(B0);B=np.r_[B,B0];BL=[['original child',j,l,t] for j,l,t in BL]+newlabels
   ii,jj=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-10)&(A.max(1)[:,None]>=B.min(1)[None]-1e-10)).all(2));segs=[];records=[]
   for i,j in zip(ii,jj):
    u=intersect(A[i],B[j])
    if u is None:continue
    ends=[]
    for x in u:
     a0=bary(x,A[i]);b0=bary(x,B[j]);need(a0 is not None and b0 is not None and np.linalg.norm(a0@A[i]-x)<1e-8 and np.linalg.norm(b0@B[j]-x)<1e-8,'actual dual material cut')
     ends.append({'actualXYZ':x.tolist(),'actualAncestorMaterialBarycentric':a0.tolist(),'actualChildMaterialBarycentric':b0.tolist()})
    segs.append(u);records.append({'actualAncestorFacet':AL[i],'actualChildFacet':BL[j],'actualEndpoints':ends})
   graph=weld_graph(segs)
   signed=[]
   for o in E:
    C=np.asarray([closest(o,t) for t in A]);i=int(np.argmin(np.linalg.norm(C-o,axis=1)));signed.append(float((o-C[i])@N[i]))
   # Newly proposed extension tested against all remaining original local
   # obstacles, excluding only old folded transition to be replaced,
   # intended ancestor intersection and existing same shaft adjacent.
   trans=set(np.asarray(r['actualOriginalTransitionIDs']).ravel())
   X=[];XL=[]
   for p,j in zip(faces,fi):
    v=set(p)
    if v&trans or v<=scope or v<=shaft:continue
    t=p[fan:]+p[:fan]
    for i in range(1,len(t)-1):X.append(P[np.searchsorted(ids,[t[0],t[i],t[i+1]])]);XL.append([int(j),i-1])
   X=np.asarray(X);ii,jj=np.nonzero(((B0.min(1)[:,None]<=X.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=X.min(1)[None]-1e-9)).all(2));hits=exact(B0[ii],X[jj]);contacts=[[int(i),XL[j]] for i,j in zip(ii[hits],jj[hits])]
   check[fan]={'actualCutGraph':graph,'actualDualChartMeasuredSegments':records,'actualNewRootCapNearestAncestorNormalDistancesM':signed,'actualCapLocallyAllInside':max(signed)<0,'actualExternalLocalStrictPairs':contacts,'actualExternalFinitePairs':len(ii),'held':not graph['closedSingleMeasuredInterface'] or max(signed)>=0 or bool(contacts)}
  rows.append({'actualFrame':f,'actualOriginalBranchOwner':q['target'],'actualOriginalFirstRingIDs':I.tolist(),'actualOriginalFirstInternodeDisplacement':delta.tolist(),'actualProposedProximalLengthM':float(np.linalg.norm(delta)),'actualOriginalFirstRingWorldXYZ':old.tolist(),'actualNewProximalRingWorldXYZ':E.tolist(),'actualNewLocalFaces':newfaces,'actualPriorFoldedTransitionVerticesToRetireOnlyLaterIfQualified':r['actualOriginalTransitionIDs'],'actualChecks':check,'held':any(x['held'] for x in check.values()),'actualAllOriginalShaftParentAndActorsUnchanged':True})
 out={'kind':'Distinct measured one-original-internode proximal extension after original open cut on first ring; virtual parent patch and real adjacent ancestor material, no source mutation. Not a native or global qualification.','species':a.species,'pins':PINS[a.species],'actualRows':rows,'priorAllPhysicalHoldsUnchanged':True}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['actualFrame'],r['held'],[(v['actualCutGraph']['closedSingleMeasuredInterface'],v['actualCapLocallyAllInside'],len(v['actualExternalLocalStrictPairs'])) for v in r['actualChecks'].values()]) for r in rows])
if __name__=='__main__':main()
