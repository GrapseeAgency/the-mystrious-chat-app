"""Actual individual Copper Beech root00 juvenile C2-smooth distal root descent on actual qualified root04/05 base.
Preserve original proximal flare, both actual cambial bridge rings,
all original XY and root cross-section radii; distribute exact prior
measured tip burial target over real distal arc, separate from held
root01 chronology. Source-only sampled f18/f28, no global lifecycle.
"""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('prior',type=Path);p.add_argument('timeout_hold',type=Path);p.add_argument('out',type=Path);a=p.parse_args();D=Path(__file__).resolve().parent
 need(not a.out.exists() and H(a.timeout_hold)=='b8b899cc427edc8fd250de64fcee1f3f33862a6393d58c51eed6701cc6bede9b' and H(a.prior)=='e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e' and H(a.source)=='2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','exact actual f18/f28 source root bundle')
 G=D.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py';need(H(G)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact original triangle grade source')
 fn=ast.parse(G.read_text());ns={'np':np,'math':math};exec(compile(ast.Module(body=[n for n in fn.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('exact_terrain_grid','ActualPolarGround')],type_ignores=[]),str(G),'exec'),ns);v,ff,rr=ns['exact_terrain_grid']();grade=ns['ActualPolarGround'](v,ff,rr)
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same exact strict source predicate');exact=onlyfn(sat,'exact_sat')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 pr=json.loads(a.prior.read_text());ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));poly=polygons(d['original_aperture_vertex_ids'],ids);rows=[]
 for f in (18,28):
  raw=d[f'original_raw_f{f}'].copy();v2=d[f'original_v2_f{f}'];
  for rec in next(x for x in pr['actualRows'] if x['actualFrame']==f)['actualRootRecords']:
   raw[ix[np.asarray(rec['actualRootOriginalIDs'])]]=np.asarray(rec['actualCorrectedWorldXYZ'],dtype='<f4')
  Y=raw.copy();records=[];changed=set()
  for ri in (0,):
   I=np.arange(5952+ri*816,6768+ri*816).reshape(34,24);Z=raw[ix[I]].astype(float);C=Z.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
   prior=v2[ix[I]].astype(float);depth=float(np.mean(Z[-1,:,2]-prior[-1,:,2]));need(depth>0 and np.array_equal(Z[:,:,:2],prior[:,:,:2]) and np.max(np.abs((Z[-1,:,2]-prior[-1,:,2])-depth))<4e-8,'actual prior measured rigid tip descent target')
   # Complete exact cap burial target smoothly from real ring1 to tip;
   # old two-ring collar and first two shaft cross-sections untouched.
   u=np.clip((arc-arc[2])/(arc[-1]-arc[2]),0,1);w=u*u*u*(10+u*(-15+6*u))
   Y[ix[I],2]=(Z[:,:,2]-depth*w[:,None]).astype('<f4')
   Y[ix[I[-1]]]=v2[ix[I[-1]]]
   need(np.array_equal(Y[ix[I[:3]]],raw[ix[I[:3]]]) and np.array_equal(Y[ix[I[-1]]],v2[ix[I[-1]]]),'actual proximal and source buried cap exact')
   after=Y[ix[I]].astype(float);
   G0=Z[:,:,2]-grade(Z[:,:,0],Z[:,:,1]);G1=after[:,:,2]-grade(after[:,:,0],after[:,:,1]);changed.update(I[np.any(Y[ix[I]]!=raw[ix[I]],axis=2)].tolist())
   # Ring shape is translated, not artificially compressed or narrowed.
   rr0=np.linalg.norm(Z-Z.mean(1)[:,None],axis=2);rr1=np.linalg.norm(after-after.mean(1)[:,None],axis=2)
   records.append({'actualRoot':f'root/{ri:02}','actualRootOriginalIDs':I.tolist(),'actualRootArclengthM':arc.tolist(),'actualPriorExactCapDescentM':depth,'actualSmoothMeasuredArcWeights':w.tolist(),'actualBeforeCrestGradeM':G0.max(1).tolist(),'actualAfterCrestGradeM':G1.max(1).tolist(),'actualMaxRingRadiusChangeM':float(np.max(np.abs(rr0-rr1))),'actualOldCapExact':True,'actualOldFirstThreeRingGeometryExact':True,'actualOuterXYUnchanged':True,'actualCorrectedWorldXYZ':after.tolist(),'held':bool(G1[-1].max()>0)})
  sel=np.isin(ids,list(changed));need(np.array_equal(raw[~sel],Y[~sel]) and np.array_equal(raw[:,:2],Y[:,:2]),'all other roots/stem source exact')
  checks=[]
  for fan in (0,1):
   T,labels=triangles(poly,fan);J=ix[T];need((J>=0).all(),'same actual original finite root topology');loc=np.flatnonzero(np.isin(T,list(changed)).any(1))
   def test(V):
    A=V[J].astype(float);i,j,_=sweep(A[loc],A,T[loc],T);I=loc[i];keep=I!=j;I=I[keep];j=j[keep];hit=exact(A[I],A[j]);return {tuple(sorted((int(u),int(v)))) for u,v in zip(I[hit],j[hit])}
   old=test(raw);new=test(Y);extra=sorted(new-old);A=raw[J[loc]].astype(float);B=Y[J[loc]].astype(float);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);M=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);area0=np.linalg.norm(N,axis=1);area1=np.linalg.norm(M,axis=1);active=area0>1e-14;dot=(N[active]*M[active]).sum(1)/np.maximum(1e-30,area0[active]*area1[active]);bad=np.flatnonzero(dot<=0)
   checks.append({'fan':fan,'actualChangedSourceTriangles':len(loc),'actualPriorStrictOriginalCount':len(old),'actualNewStrictSourceCount':len(new),'actualNewVersusOriginalStrictPairs':[[list(labels[i]),list(labels[j])] for i,j in extra],'actualMinNormalDot':float(dot.min()),'actualOrientationHolds':[list(labels[i]) for i in loc[active][bad]]})
  rows.append({'actualFrame':f,'actualRootRecords':records,'actualChecks':checks,'held':any(x['held'] for x in records) or any(x['actualNewVersusOriginalStrictPairs'] or x['actualOrientationHolds'] for x in checks),'actualOriginalOtherGeometryExact':True,'actualChangedRows':len(changed)})
 out={'kind':'Actual Copper root00/04/05 gradual grade-conforming measured distal arc burial, exact previous cap target and original proximal tissue; no source mutation or full developmental continuity, keep root01 holds.','actualOriginalRootBundleSHA256':H(a.source),'actualRows':rows,'priorFullChronologyStillHeld':True,'actualPriorRoot04And05Unchanged':True,'actualPriorRoot04And05SHA256':H(a.prior),'actualPriorTimeoutHoldSHA256':H(a.timeout_hold),'actualNewRoot00StrictChecksAgainstQualifiedPriorCompound':True,'nativeStarted':False};a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(x['actualFrame'],x['held'],[(y['fan'],len(y['actualNewVersusOriginalStrictPairs'])) for y in x['actualChecks']]) for x in rows])
if __name__=='__main__':main()
