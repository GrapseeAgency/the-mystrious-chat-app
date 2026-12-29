#!/usr/bin/env python3
"""Distinct actual Copper interior daughter source branch support candidate, no fake weld.
All original positions exact; original base cap replaced by new buried
cap on same actual branch role. Strict physical contacts against actual
other local source geometry checked separately from intended parent
intersection. Keep actual original actor station geometry frozen.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris,intersect,weld_graph
from audit_cercis_fagus_actual_f166_leaf_root_seat_support_dec29_v1 import closest
from copper_actual_later_daughter02_measured_proximal_support_dec29_v1 import make
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('daughter',choices=('00','01'));p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('young',type=Path);p.add_argument('cut',type=Path);p.add_argument('prior',type=Path);p.add_argument('prior01',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and H(a.receipt)=='3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4' and H(a.bundle)=='02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5' and H(a.young)=='7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943' and H(a.cut)=='f39f95ccf456376ed8e4bf5250d2875eb9141931ac3625d6ec3be910ff3b09df' and H(a.prior)=='6f74f9fc2290b1571d80fe2932ef8c93f609009f8cf5ffcf7276f404774bdeaa' and H(a.prior01)=='6e37e3d620a9d8603691cc272ca781fb901b4c840f3ff6cf15c063a853b0bc57','exact actual original mature branch/material intersection topology')
 q=json.loads(a.receipt.read_text());r=next(x for x in json.loads(a.young.read_text())['originalBranchesAndMaterialApertureRows'] if x['owner']==q['target']);k='interior-b2/0155/'+a.daughter;cap=q['actualOriginalJunctionSchemaByAxis'][k]['actualOriginalBaseCapFaceID'];cap0,base={'00':(166993,172542),'01':(172638,178674)}[a.daughter];need(cap==cap0,'actual daughter base cap');I=np.arange(base,base+6);child=set(range(base,base+30));host=set(range(r['originalFirstShaftIDs'][0],r['originalFirstShaftIDs'][0]+42))|set(r['originalBoundaryIDs'])|set(np.asarray(r['originalTransitionIDs']).ravel());cut=json.loads(a.cut.read_text());need(all(not x['closedSingleMeasuredInterface'] and not x['actualMaterialIntersectionSegments'] for x in cut['actualRows'] if x['actualDaughter']==k),'actual original branch no parent interface')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 priors=[{r['actualFrame']:r for r in json.loads(p.read_text())['actualRows']} for p in (a.prior,a.prior01)];ids=d['original_ids'];rows=[];sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict source predicate');exact=onlyfn(sat,'exact_sat')
 for f in (193,282,506):
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:r].tolist() for l,r in zip(off[:-1],off[1:])];ix={int(v):j for j,v in enumerate(fi)};need(faces[ix[cap]]==list(I[::-1]),'actual original daughter base cap topology')
  old=P[np.searchsorted(ids,I)];A,AL=tris(P,ids,faces,fi,host,0);center=old.mean(0);C=np.asarray([closest(center,t) for t in A]);dist=np.linalg.norm(C-center,axis=1);j=int(np.argmin(dist));N=np.cross(A[j,1]-A[j,0],A[j,2]-A[j,0]);N/=np.linalg.norm(N);signed=float((center-C[j])@N)
  if signed<=0:
   rows.append({'actualFrame':f,'actualOriginalBaseCapFaceID':cap,'actualOriginalDaughterRingIDs':I.tolist(),'held':True,'actualOriginalBaseCenterSignedDistanceM':signed,'reason':'actual original base center already inside nearest parent plane, outside-to-inside support not appropriate; no geometry change','actualChecks':[]});continue
  try:E,hits,rad=make(old,A,N)
  except ValueError as e:
   rows.append({'actualFrame':f,'actualOriginalBaseCapFaceID':cap,'actualOriginalDaughterRingIDs':I.tolist(),'held':True,'reason':str(e),'actualChecks':[]});continue
  V=np.r_[E,old];newf=[tuple(range(5,-1,-1))]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
  # Triangulation of same original daughter cap ring ordering, new
  # extension surfaces join exactly old six first ring edges.
  checks=[]
  for fan in (0,1):
   A,AL=tris(P,ids,faces,fi,host,fan);T=[]
   for face in newf:
    a0=face[fan:]+face[:fan]
    T.extend((a0[0],a0[j],a0[j+1]) for j in range(1,len(a0)-1))
   T=np.asarray(T,int);B=V[T];area=np.linalg.norm(np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]),axis=1)*.5;need((area>0).all(),'actual new source support faces finite')
   l,m=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-10)&(A.max(1)[:,None]>=B.min(1)[None]-1e-10)).all(2));segs=[]
   for i,j in zip(l,m):
    u=intersect(A[i],B[j])
    if u is not None:segs.append(u)
   graph=weld_graph(segs)
   # Every remaining actual selected source face not belonging to
   # parent target/daughter is a separate external obstacle. Test all
   # finite candidate triangle pairs with preserved strict SAT.
   X=[];XL=[]
   for v,id0 in zip(faces,fi):
    if set(v).issubset(host) or set(v).issubset(child):continue
    z=v[fan:]+v[:fan]
    for j in range(1,len(z)-1):X.append(P[np.searchsorted(ids,[z[0],z[j],z[j+1]])]);XL.append([int(id0),j-1])
   for ip,prior in enumerate(priors):
    if f not in prior:continue
    pr=prior[f];PV=np.r_[pr['actualNewEmbeddedRootXYZ'],pr['actualOriginalRingXYZ']]
    for ix,pf in enumerate(pr['actualNewLocalFaces']):
     z=pf[fan:]+pf[:fan]
     for j in range(1,len(z)-1):X.append(PV[[z[0],z[j],z[j+1]]]);XL.append(['previous daughter measured support',ip,ix,j-1])
   X=np.asarray(X);i0,j0=np.nonzero(((B.min(1)[:,None]<=X.max(1)[None]+1e-9)&(B.max(1)[:,None]>=X.min(1)[None]-1e-9)).all(2));hit=exact(B[i0],X[j0]);checks.append({'fan':fan,'actualParentSupportIntersection':graph,'actualExternalLocalStrictPairs':[[int(i),XL[j]] for i,j in zip(i0[hit],j0[hit])],'actualMinNewTriangleAreaM2':float(area.min()),'actualExternalFinitePairs':len(i0)})
  actualactor=[x for x in q['actualAgeRows'][str(f)]['actualAttachedOriginalActors'] if x['originalRow']['owner']==k];rows.append({'actualFrame':f,'actualOriginalBaseCapFaceID':cap,'actualOriginalDaughterRingIDs':I.tolist(),'actualOriginalBaseCenterOutsideDistanceM':float(dist.min()),'actualOriginalDaughterRootRadiusM':rad,'actualNewEmbeddedRootXYZ':E.tolist(),'actualOriginalRingXYZ':old.tolist(),'actualOriginalNearestParentFacet':AL[0] if False else None,'actualMeasuredParentRayRows':[{'actualFacet':int(i),'actualDistanceM':float(t),'actualParentPoint':Q.tolist(),'actualBarycentric':list(b)} for i,t,Q,b in hits],'actualNewLocalFaces':newf,'actualOriginalAllSourceVerticesUnchanged':True,'actualUnchangedAttachedActorRecords':actualactor,'actualChecks':checks})
 out={'kind':'Actual Copper interior detached distal shaft measured proximal support candidate, three original ages and prior daughter01/02 extensions explicit, no true welded aperture or native. Original vertices and actor clocks unchanged. Parent intersection and external local source contacts explicit; full foliage and continuous age pending.','actualAtlasBundleSHA256':H(a.bundle),'actualOriginalCutProofSHA256':H(a.cut),'actualRows':rows,'actualAllPriorHeldCorrectionsUnchanged':True,'held':any(r.get('held',False) or any(not x['actualParentSupportIntersection']['closedSingleMeasuredInterface'] or x['actualExternalLocalStrictPairs'] for x in r['actualChecks']) for r in rows),'actualPriorDaughter02SHA256':H(a.prior),'actualPriorDaughter01SHA256':H(a.prior01),'actualInteriorDaughter':k,'nativeStarted':False,'actualFoliageAndGlobalSourceClearancePending':True};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),out['held'],[(r['actualFrame'],[x['actualParentSupportIntersection']['closedSingleMeasuredInterface'] for x in r['actualChecks']],[len(x['actualExternalLocalStrictPairs']) for x in r['actualChecks']]) for r in rows],flush=True)
if __name__=='__main__':main()
