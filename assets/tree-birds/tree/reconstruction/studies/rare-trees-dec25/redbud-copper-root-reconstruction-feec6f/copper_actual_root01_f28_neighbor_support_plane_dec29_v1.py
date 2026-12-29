"""Actual f28 root01/root02 neighboring root material separated by measured support plane, not inferred taper ratio (which is invalid at this age). Smooth one-sided contraction only on actual root02-facing root01 neck/first shaft. Stem aperture, root02, other qualified roots and all cap/distal source exact. f18 qualified root01 separate."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','990613916a68a518c1c00f346b9a198c5f6d1764b76847ae44ed78877e28e68a','68c16f48ace935d3a9b4f26f7c9e819493124687148022e23e307acf03b30f26')
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','root01','f18','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.root01,a.f18))==PINS,'exact source and earlier root01 actual qualification')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same original strict predicate');exact=onlyfn(sat,'exact_sat')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));poly=polygons(d['original_aperture_vertex_ids'],ids);P=d['original_raw_f28'];prior=P.copy()
 for path in (a.root0,a.roots45):
  r=next(x for x in json.loads(path.read_text())['actualRows'] if x['actualFrame']==28);need(not r['held'],'previous qualified other roots')
  for z in r['actualRootRecords']:prior[ix[np.asarray(z['actualRootOriginalIDs'])]]=np.asarray(z['actualCorrectedWorldXYZ'],dtype='<f4')
 r=next(x for x in json.loads(a.root01.read_text())['actualRows'] if x['actualFrame']==28);I=np.asarray(r['actualOriginalRoot01VertexIDs']);W=np.asarray(r['actualCorrectedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualCorrectedRoot01XYZSHA256'],'actual root01 prior held source');prior[ix[I]]=W
 groups=[np.arange(212780,212802),np.arange(212802,212824),np.arange(6768,6792)];neighbor=[np.arange(212824,212846),np.arange(212846,212868),np.arange(7584,7608)];A=[prior[ix[v]].astype(float) for v in groups];B=[prior[ix[v]].astype(float) for v in neighbor];n=np.mean([x.mean(0)-y.mean(0) for x,y in zip(A,B)],axis=0);n/=np.linalg.norm(n)
 # All actual prior root01/root02 strict contact triangle vertices lie
 # within the genuine three selected cross sections on each root.
 need(all(set(x[2])<=set(np.concatenate(groups)) and set(x[3])<=set(np.concatenate(neighbor)) for z in r['actualChecks'] for x in z['actualNewRoot01CombinedContactPairs']),'actual all held root01 vs root02 contact witness support groups')
 plane=max(float((x@n).max()) for x in B);target=plane+1e-6;Y=prior.copy();report=[];changed=[]
 for g,X in zip(groups,A):
  p0=X@n;ctr=float(X.mean(0)@n);mn=float(p0.min());deficit=max(0.,target-mn);radius=ctr-mn
  need(radius>0 and deficit<.5*radius,'actual smoothly monotone support contraction feasible')
  w=np.maximum(0.,(ctr-p0)/radius)**2;V=(X+deficit*w[:,None]*n).astype('<f4');Y[ix[g]]=V;need(float((V.astype(float)@n).min())>=plane+9e-7,'actual corrected support plane separation')
  report.append({'actualOriginalRingIDs':g.tolist(),'actualProjectedOriginalMinimumM':mn,'actualRadialProjectedHalfWidthM':radius,'actualMaximumCorrectionM':deficit,'actualProjectedCorrectedMinimumM':float((V.astype(float)@n).min()),'actualFarHalfUnchanged':True,'actualNewCenterShiftM':float(np.linalg.norm(V.astype(float).mean(0)-X.mean(0)))})
  changed.extend(g[np.any(V!=prior[ix[g]],axis=1)].tolist())
 need(np.array_equal(Y[~np.isin(ids,changed)],prior[~np.isin(ids,changed)]) and np.array_equal(Y[ix[d['original_aperture_vertex_ids']]],prior[ix[d['original_aperture_vertex_ids']]]),'all other original source, including neighbor and stem aperture untouched')
 checks=[];scope=np.r_[np.arange(6768,7584),np.arange(212780,212824)]
 for fan in (0,1):
  T,L=triangles(poly,fan);J=ix[T];loc=np.flatnonzero(np.isin(T,scope).any(1));V=Y[J].astype(float);i,j,_=sweep(V[loc],V,T[loc],T);i=loc[i];hit=exact(V[i],V[j]);pairs={tuple(sorted((int(x),int(y)))) for x,y in zip(i[hit],j[hit])}
  o=P[J[loc]].astype(float);p0=prior[J[loc]].astype(float);y=Y[J[loc]].astype(float);M=np.cross(y[:,1]-y[:,0],y[:,2]-y[:,0]);m=np.linalg.norm(M,axis=1)
  results={}
  for label,z in [('original',o),('prior',p0)]:
   N=np.cross(z[:,1]-z[:,0],z[:,2]-z[:,0]);n0=np.linalg.norm(N,axis=1);k=n0>1e-14;dot=(N[k]*M[k]).sum(1)/np.maximum(n0[k]*m[k],1e-30);results[label]={'actualMinimumOrientationDot':float(dot.min()),'actualOrientationHolds':[list(L[i]) for i in loc[k][dot<=0]]}
  checks.append({'fan':fan,'actualCurrentStrictPairs':[[list(L[i]),list(L[j])] for i,j in sorted(pairs)],'actualOrientations':results})
 out={'kind':'Actual Copper f28 physically measured shared support plane separation of real root01/root02 nearby proximal walls. Source-only, original three other root corrections and f18 root01 qualification untouched.','pins':PINS,'actualFrame':28,'actualMeasuredNeighborSupportDirection':n.tolist(),'actualMeasuredNeighborMaximumPlaneM':plane,'actualTargetSeparationM':1e-6,'actualRingRecords':report,'actualChangedOriginalSourceIDs':changed,'actualChangedWorldXYZ':Y[ix[changed]].tolist(),'actualChangedXYZSHA256':F(Y[ix[changed]],'<f4'),'actualChecks':checks,'held':any(x['actualCurrentStrictPairs'] or any(y['actualOrientationHolds'] for y in x['actualOrientations'].values()) for x in checks),'actualOriginalRootCapAndDistalExact':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),out['held'],[(x['fan'],len(x['actualCurrentStrictPairs']),{k:len(v['actualOrientationHolds']) for k,v in x['actualOrientations'].items()}) for x in checks])
if __name__=='__main__':main()
