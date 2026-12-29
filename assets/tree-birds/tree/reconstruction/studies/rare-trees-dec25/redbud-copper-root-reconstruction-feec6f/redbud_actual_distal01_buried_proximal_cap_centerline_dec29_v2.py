"""V2 true measured parent centerline seat after radial nearest-face extension failed.
Extend the literal original shaft base ring proximally into its actual
parent material section; retain every original shaft actor/station and
replace old cap only in this candidate. Unlike shifting the original
daughter, new buried cap is offset by the measured outermost clearance
and one real child radius. Exact both fan material cut plus local strict
source contacts; no native or whole crown acceptance."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris,intersect,weld_graph,bary
from audit_cercis_fagus_actual_f166_leaf_root_seat_support_dec29_v1 import closest
PINS=('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','536795f1b3507870938c0eec7004a68ee9fdfca0bdf3e1aaf8118ae2d28c42ad')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','compound','prior','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.compound))==PINS,'exact original atlas and current residual compound hold')
 need(H(a.prior)=='31651de24dec10a7278a1aacf63dac9dcbf2a89d3ce961256f70690582cb084a' and all(x['held'] for x in json.loads(a.prior.read_text())['actualRows']),'prior nearest-face radial cap held');q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());prior=json.loads(a.compound.read_text());need(all(x['held'] for x in prior['actualRows']),'prior full compound hold unchanged')
 h=next(r for r in y['originalBranchesAndMaterialApertureRows'] if r['owner']==q['target']);host=set(range(h['originalFirstShaftIDs'][0],h['originalFirstShaftIDs'][0]+42));tr=set(np.asarray(h['originalTransitionIDs']).ravel());k='arm/03/00/00/01';cap=q['actualOriginalJunctionSchemaByAxis'][k]['actualOriginalBaseCapFaceID'];need(cap==55789,'actual residual cap face identity')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'literal original source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict predicate');exact=onlyfn(sat,'exact_sat')
 rows=[]
 for f in (282,506):
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];ix={int(v):i for i,v in enumerate(fi)};base=min(faces[ix[cap]]);I=np.arange(base,base+6);need(faces[ix[cap]]==I[::-1].tolist(),'literal original source base ring winding');child=set(range(base,base+30));old=P[np.searchsorted(ids,I)];C=old.mean(0);radius=np.linalg.norm(old-C,axis=1);A,AL=tris(P,ids,faces,fi,host,0)
  N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N/=np.linalg.norm(N,axis=1)[:,None];nearest=np.asarray([closest(C,t) for t in A]);j=int(np.argmin(np.linalg.norm(nearest-C,axis=1)));direction=-N[j]
  initial=[]
  for v in old:
   near=np.asarray([closest(v,t) for t in A]);j0=int(np.argmin(np.linalg.norm(near-v,axis=1)));initial.append(float((v-near[j0])@N[j0]))
  # Choose literal current parent material centerline station nearest
  # the existing child first-ring center. Root cap is fully buried only
  # if actual parent cross-section supports it; no arbitrary extension.
  station=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==q['target']);PC=np.asarray(station['actualMaterialStationCenters']);pr=np.asarray(station['actualMaterialStationRadii']);L=np.diff(PC,axis=0);phase=np.clip(np.sum((C-PC[:-1])*L,axis=1)/np.sum(L*L,axis=1),0,1);proj=PC[:-1]+phase[:,None]*L;j=int(np.argmin(np.linalg.norm(proj-C,axis=1)));u=float(phase[j]);seatj=j;seat=proj[j];localrad=float(pr[j]*(1-u)+pr[j+1]*u);need(localrad>float(radius.max()),'actual parent local radius can support child ring');delta=seat-C;shift=float(np.linalg.norm(delta));direction=delta/shift;E=old+delta;V=np.r_[E,old];newf=[tuple(range(5,-1,-1))]+[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)];checks=[]
  for fan in (0,1):
   A,AL=tris(P,ids,faces,fi,host,fan);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]
   # Remove just the previous cap, original shaft faces exact.
   B,BL=tris(P,ids,faces,fi,child,fan);keep=np.asarray([x[0]!=cap for x in BL]);B=B[keep];BL=[['original daughter shaft',*x] for x,z in zip(BL,keep) if z];T=[];NL=[]
   for j,p0 in enumerate(newf):
    z=p0[fan:]+p0[:fan]
    for l in range(1,len(z)-1):t=[z[0],z[l],z[l+1]];T.append(t);NL.append(['new buried root extension',j,l-1,[(-1-i if i<6 else int(I[i-6])) for i in t]])
   T=np.asarray(T);B0=V[T];B1=np.r_[B,B0];BL+=NL
   ii,jj=np.nonzero(((A.min(1)[:,None]<=B1.max(1)[None]+1e-10)&(A.max(1)[:,None]>=B1.min(1)[None]-1e-10)).all(2));segs=[];material=[]
   for i,j in zip(ii,jj):
    u=intersect(A[i],B1[j])
    if u is None:continue
    ends=[]
    for v in u:
     a0=bary(v,A[i]);b0=bary(v,B1[j]);need(a0 is not None and b0 is not None and np.linalg.norm(a0@A[i]-v)<1e-8 and np.linalg.norm(b0@B1[j]-v)<1e-8,'exact source material intersection charts')
     ends.append({'actualXYZ':v.tolist(),'actualParentMaterialBarycentric':a0.tolist(),'actualChildMaterialBarycentric':b0.tolist()})
    segs.append(u);material.append({'actualParentFacet':AL[i],'actualChildFacet':BL[j],'actualEndpoints':ends})
   graph=weld_graph(segs);signed=[]
   for v in E:
    near=np.asarray([closest(v,t) for t in A]);i=int(np.argmin(np.linalg.norm(near-v,axis=1)));signed.append(float((v-near[i])@N[i]))
   # New support self contacts and original child contacts not sharing
   # actual first ring vertices; local original external faces exclude
   # intended parent shaft and prior old folded transition only.
   ii,jj=np.nonzero(((B0.min(1)[:,None]<=B0.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=B0.min(1)[None]-1e-9)).all(2));sel=ii<jj;ii=ii[sel];jj=jj[sel];sel=~(T[ii,:,None]==T[jj,None,:]).any((1,2));ii=ii[sel];jj=jj[sel];hit=exact(B0[ii],B0[jj]);self0=[[int(i),int(j)] for i,j in zip(ii[hit],jj[hit])]
   ii,jj=np.nonzero(((B0.min(1)[:,None]<=B.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=B.min(1)[None]-1e-9)).all(2));use=[l for l,(i,j) in enumerate(zip(ii,jj)) if not ({int(I[v-6]) for v in T[i] if v>=6}&set(BL[j][3]))];ii=ii[use];jj=jj[use];hit=exact(B0[ii],B[jj]);own=[[int(i),BL[j]] for i,j in zip(ii[hit],jj[hit])]
   X=[];XL=[]
   for v,ii in zip(faces,fi):
    s=set(v)
    if s<=host or s<=child or s&tr:continue
    z=v[fan:]+v[:fan]
    for i in range(1,len(z)-1):X.append(P[np.searchsorted(ids,[z[0],z[i],z[i+1]])]);XL.append([int(ii),i-1])
   X=np.asarray(X);ii,jj=np.nonzero(((B0.min(1)[:,None]<=X.max(1)[None]+1e-9)&(B0.max(1)[:,None]>=X.min(1)[None]-1e-9)).all(2));hit=exact(B0[ii],X[jj]);ext=[[int(i),XL[j]] for i,j in zip(ii[hit],jj[hit])]
   checks.append({'fan':fan,'actualMeasuredMaterialGraph':graph,'actualMeasuredMaterialSegments':material,'actualNewCapNearestParentNormalDistancesM':signed,'actualNewCapAllInside':max(signed)<0,'actualNewSelfStrictPairs':self0,'actualOriginalChildNonseatStrictPairs':own,'actualExternalStrictPairs':ext,'held':not graph['closedSingleMeasuredInterface'] or max(signed)>=0 or bool(self0 or own or ext)})
  rows.append({'actualFrame':f,'actualDaughter':k,'actualOriginalCapFaceID':cap,'actualOriginalFirstRingIDs':I.tolist(),'actualOriginalFirstRingXYZ':old.tolist(),'actualNewBuriedCapXYZ':E.tolist(),'actualProposedNewFaces':newf,'actualMeasuredChildRootRadiusM':float(radius.mean()),'actualOriginalRingNearestParentNormalDistancesM':initial,'actualRootParentMaterialStation':[seatj,u],'actualParentLocalRadiusM':localrad,'actualNewBurialDepthM':shift,'actualNewBurialDirection':direction.tolist(),'actualChecks':checks,'held':any(x['held'] for x in checks),'actualOtherOriginalShaftParentAndActorGeometryUnchanged':True})
 result={'kind':'Actual mature Redbud distal01 old cap replaced by measured inward support extension. Exact source candidate only, prior compound remains held until new full cut closure.','pins':PINS,'actualPriorRadialCapHoldSHA256':H(a.prior),'actualRows':rows,'priorAllEarlierHoldsUnchanged':True};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['actualFrame'],r['held'],[(x['actualMeasuredMaterialGraph']['closedSingleMeasuredInterface'],x['actualNewCapAllInside'],len(x['actualNewSelfStrictPairs']),len(x['actualOriginalChildNonseatStrictPairs']),len(x['actualExternalStrictPairs'])) for x in r['actualChecks']]) for r in rows])
if __name__=='__main__':main()
