"""Actual juvenile root01 locally tapered cambial neck, preserve original parent aperture and root centers. Unlike rejected host-shift taper, use measured downstream shaft taper and smooth radial contraction distributed through physical original transition centerline. Root00/04/05 actual qualified geometry untouched. Existing contacts remain explicit."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','990613916a68a518c1c00f346b9a198c5f6d1764b76847ae44ed78877e28e68a')
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','root01','prior_hold','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and H(a.prior_hold)==hashlib.sha256((D/'COPPER-ACTUAL-ROOT01-CENTER-PRESERVING-MATERIAL-TAPER-V1-HOLD-DEC29.json').read_bytes()).hexdigest() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.root01))==PINS,'exact original and held root01 compound source')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same exact predicate');exact=onlyfn(sat,'exact_sat')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));poly=polygons(d['original_aperture_vertex_ids'],ids);q=json.loads(a.root01.read_text());R=np.arange(6768,7584).reshape(34,24);B=np.arange(212780,212824).reshape(2,22);ap=d['original_aperture_vertex_ids'].reshape(6,22)[1];rows=[]
 for r in q['actualRows']:
  f=r['actualFrame'];P=d[f'original_raw_f{f}'];prior=P.copy()
  for path in (a.root0,a.roots45):
   rec=next(x for x in json.loads(path.read_text())['actualRows'] if x['actualFrame']==f);need(not rec['held'],'actual previously qualified other roots')
   for z in rec['actualRootRecords']:prior[ix[np.asarray(z['actualRootOriginalIDs'])]]=np.asarray(z['actualCorrectedWorldXYZ'],dtype='<f4')
  I=np.asarray(r['actualOriginalRoot01VertexIDs']);W=np.asarray(r['actualCorrectedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualCorrectedRoot01XYZSHA256'],'actual previous root01 held geometry');prior[ix[I]]=W
  S=prior[ix[R[:3]]].astype(float);c=S.mean(1);rad=np.linalg.norm(S-c[:,None],axis=2).mean(1);target=float(rad[1]**2/rad[2])
  if not 0<target<rad[0]:
   rows.append({'actualFrame':f,'held':True,'reason':'actual later original material does not support smaller first shaft taper, untouched','actualMeasuredOriginalFirstRadiusM':float(rad[0]),'actualMeasuredDownstreamTaperTargetM':target});continue
  groups=[ap,*B,R[0]];C=np.asarray([prior[ix[v]].astype(float).mean(0) for v in groups]);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];need(np.all(np.diff(arc)>0),'actual source transition centerline')
  Y=prior.copy();record=[]
  for n,J in enumerate(groups[1:],1):
   u=arc[n]/arc[-1];w=u*u*(3-2*u);scale=1.-(1.-target/rad[0])*w;old=prior[ix[J]].astype(float);center=old.mean(0);Y[ix[J]]=(center+(old-center)*scale).astype('<f4')
   record.append({'actualOriginalRingIDs':J.tolist(),'actualCenterlineArcFraction':float(u),'actualScale':float(scale),'actualOldMeanRadiusM':float(np.linalg.norm(old-center,axis=1).mean()),'actualNewMeanRadiusM':float(np.linalg.norm(Y[ix[J]].astype(float)-Y[ix[J]].astype(float).mean(0),axis=1).mean()),'actualMaxCenterShiftM':float(np.linalg.norm(Y[ix[J]].astype(float).mean(0)-center))})
  changed=np.r_[B.ravel(),R[0]];need(np.array_equal(Y[~np.isin(ids,changed)],prior[~np.isin(ids,changed)]) and np.array_equal(Y[ix[ap]],prior[ix[ap]]) and np.array_equal(Y[ix[R[1:]]],prior[ix[R[1:]]]),'literal original parent aperture/other roots/distal root unchanged')
  checks=[];scope=np.r_[B.ravel(),R.ravel()]
  for fan in (0,1):
   T,L=triangles(poly,fan);J=ix[T];loc=np.flatnonzero(np.isin(T,scope).any(1));chl=np.flatnonzero(np.isin(T,changed).any(1))
   def test(X):
    A=X[J].astype(float);i,j,_=sweep(A[loc],A,T[loc],T);i=loc[i];h=exact(A[i],A[j]);return {tuple(sorted((int(u),int(v)))) for u,v in zip(i[h],j[h])}
   before=test(prior);after=test(Y);A=prior[J[chl]].astype(float);M=Y[J[chl]].astype(float);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);Q=np.cross(M[:,1]-M[:,0],M[:,2]-M[:,0]);nn=np.linalg.norm(N,axis=1);qq=np.linalg.norm(Q,axis=1);sel=nn>1e-14;dot=(N[sel]*Q[sel]).sum(1)/np.maximum(nn[sel]*qq[sel],1e-30)
   checks.append({'fan':fan,'actualBeforeStrictPairCount':len(before),'actualAfterStrictPairCount':len(after),'actualNewStrictPairs':[[list(L[i]),list(L[j])] for i,j in sorted(after-before)],'actualRemovedStrictPairs':[[list(L[i]),list(L[j])] for i,j in sorted(before-after)],'actualRemainingStrictPairs':[[list(L[i]),list(L[j])] for i,j in sorted(after)],'actualMinimumNormalDot':float(dot.min()),'actualOrientationHolds':[list(L[i]) for i in chl[sel][dot<=0]]})
  rows.append({'actualFrame':f,'actualMeasuredOriginalFirstRadiusM':float(rad[0]),'actualMeasuredDownstreamTaperTargetM':target,'actualMaterialRingRecords':record,'actualChangedRoot01XYZ':Y[ix[changed]].tolist(),'actualChangedRoot01XYZSHA256':F(Y[ix[changed]],'<f4'),'actualChecks':checks,'held':any(x['actualAfterStrictPairCount'] or x['actualOrientationHolds'] for x in checks),'actualOriginalParentAndDistalEndpointsExact':True})
 out={'kind':'Distinct actual center-preserving maternal root01 taper candidate, no host patch shift, exact original distal source/grade. Root01 strict contact holds remain explicit, even when reduced.','pins':PINS,'actualRows':rows,'actualPreviousThreeRootContinuousProofUnchanged':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['actualFrame'],x['held'],[(z['fan'],z['actualBeforeStrictPairCount'],z['actualAfterStrictPairCount'],len(z['actualNewStrictPairs']),len(z['actualOrientationHolds'])) for z in x.get('actualChecks',[])]) for x in rows])
if __name__=='__main__':main()
