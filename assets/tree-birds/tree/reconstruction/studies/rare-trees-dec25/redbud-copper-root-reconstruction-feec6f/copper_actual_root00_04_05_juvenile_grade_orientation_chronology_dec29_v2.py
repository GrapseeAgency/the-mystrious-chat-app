"""Actual original f18/f28 native source shape-key interpolation with qualified root00/04/05 endpoint material geometry. Original grade, root IDs, source clocks and exact strict predicate retained. Independent original-key grade and active-face orientation source chronology, not collision proof or native."""
import argparse,ast,json,math,hashlib
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','8161de7c645f0f9003d50fbc0f4ca14159a95e81013a7a8285a278ec354c804c')
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','prior_hold','strict_timeout','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and H(a.strict_timeout)==hashlib.sha256((D/'COPPER-ACTUAL-ROOT00-04-05-JUVENILE-HALFDATE-CHRONOLOGY-V1-HOLD-DEC29.json').read_bytes()).hexdigest() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.prior_hold))==PINS,'exact original source, qualified endpoint geometry, previous broad chronology hold')
 G=D.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py';need(H(G)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','original triangle grade source')
 fn=ast.parse(G.read_text());ns={'np':np,'math':math};exec(compile(ast.Module(body=[n for n in fn.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('exact_terrain_grid','ActualPolarGround')],type_ignores=[]),str(G),'exec'),ns);v,ff,rr=ns['exact_terrain_grid']();grade=ns['ActualPolarGround'](v,ff,rr)
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same original exact strict predicate');exact=onlyfn(sat,'exact_sat')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));poly=polygons(d['original_aperture_vertex_ids'],ids);orig={};new={};allroots={};changed=set()
 for f in (18,28):
  P=d[f'original_raw_f{f}'];Y=P.copy()
  for recs in (json.loads(a.roots45.read_text())['actualRows'],json.loads(a.root0.read_text())['actualRows']):
   r=next(x for x in recs if x['actualFrame']==f);need(not r['held'],'actual endpoint source prior qualified')
   for x in r['actualRootRecords']:
    I=np.asarray(x['actualRootOriginalIDs']);Z=np.asarray(x['actualCorrectedWorldXYZ'],dtype='<f4');need(np.array_equal(P[ix[I],:2],Z[:,:,:2]),'actual original root XY exact');Y[ix[I]]=Z;allroots[x['actualRoot']]=I;changed.update(I[np.any(P[ix[I]]!=Z,axis=2)].tolist())
  need(np.array_equal(P[:,:2],Y[:,:2]) and np.array_equal(P[ix[d['original_aperture_vertex_ids']]],Y[ix[d['original_aperture_vertex_ids']]]),'actual original root aperture and XY exact')
  orig[f]=P;new[f]=Y
 def pose(deck,f):
  t=(f-18.)/10.;return ((1-t)*deck[18]+t*deck[28]).astype('<f4')
 rows=[{'frame':float(f),'actualRootGrade':[],'actualFans':[],'held':False} for f in np.arange(18.,28.5,.5)]
 for r in rows:
  f=r['frame'];P=pose(orig,f);Y=pose(new,f);need(np.array_equal(P[:,:2],Y[:,:2]) and np.array_equal(P[ix[d['original_aperture_vertex_ids']]],Y[ix[d['original_aperture_vertex_ids']]]),'original XY and tissue aperture exact throughout source key interpolation')
  for k,I in allroots.items():
   x=Y[ix[I]].astype(float);h=x[:,:,2]-grade(x[:,:,0],x[:,:,1]);cap=float(h[-1].max());rad=np.linalg.norm(x-x.mean(1)[:,None],axis=2);old=P[ix[I]].astype(float);oldrad=np.linalg.norm(old-old.mean(1)[:,None],axis=2)
   r['actualRootGrade'].append({'root':k,'newCapMaximumAboveGradeM':cap,'oldCapMaximumAboveGradeM':float((old[-1,:,2]-grade(old[-1,:,0],old[-1,:,1])).max()),'actualMaximumCrossSectionRadiusDifferenceM':float(np.max(np.abs(rad-oldrad)))})
   r['held']|=cap>0
 # Evaluate all original active source orientation on the selected
 # changing root material, without rerunning the held strict envelope.
 for fan in (0,1):
  activeT=d['original_fan_vertex_ids'][fan];activeJ=ix[activeT];start=d['original_fan_start'][fan];end=d['original_fan_end'][fan];need((activeJ>=0).all(),'literal original active source faces')
  ch=np.isin(activeT,list(changed)).any(1)
  for r in rows:
   f=r['frame'];P=pose(orig,f);Y=pose(new,f);sel=(start<=f)&(f<end)&ch;A=P[activeJ[sel]].astype(float);B=Y[activeJ[sel]].astype(float);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);M=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);n=np.linalg.norm(N,axis=1);m=np.linalg.norm(M,axis=1);k=n>1e-14;dot=(N[k]*M[k]).sum(1)/np.maximum(n[k]*m[k],1e-30)
   x={'fan':fan,'actualChangedActiveOriginalTriangles':int(sel.sum()),'actualMinimumOrientationDot':float(dot.min()) if len(dot) else None,'actualMinimumAreaRatio':float((m[k]/n[k]).min()) if len(dot) else None,'actualOrientationHolds':int((dot<=0).sum())};r['actualFans'].append(x);r['held']|=bool(x['actualOrientationHolds'])
 result={'kind':'Actual original f18–28 source interpolation 21 halfdates of root00/04/05 grade and active face orientation only; strict halfdate collision envelope held at 15s, no native.','actualPins':PINS,'actualRows':rows,'priorRoot01AndOtherChronologyHoldsUnchanged':True,'actualContinuousSweptCollisionNotClaimed':True,'actualStrictHalfdateCollisionHeld':True,'actualPriorStrictTimeoutSHA256':H(a.strict_timeout),'nativeStarted':False};a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows),sum(x['held'] for x in rows),flush=True)
if __name__=='__main__':main()
