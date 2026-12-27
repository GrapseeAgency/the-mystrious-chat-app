#!/usr/bin/env python3
"""Fresh reconstructed Redbud root+leaf source plus exact physical primary
wood, local axial bark and 26 mature floral material seats; NEW adaptive
282 living material continuity keys and actual remeasured 21 direct leaf
release/contact fields. Historical final relative-key bytes were not recovered.
All original existing source fields/inventory except declared local scope preserved."""
from pathlib import Path
import argparse,hashlib,json,copy,sys,time,resource
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
Q=S/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src'
sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'));import parent_scene_source_inventory as I
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def C(seq,n):
 x=np.empty(n*3,dtype='<f4');seq.foreach_get('co',x);return x.reshape(n,3)
def attr(m,name,ty):
 a=m.attributes[name];n=len(m.vertices);need(a.domain=='POINT' and a.data_type==ty and len(a.data)==n,'actual original native source field '+name)
 v=np.empty((n,3) if ty=='FLOAT_VECTOR' else (n,1),dtype='<f4');prop='vector' if ty=='FLOAT_VECTOR' else 'value';a.data.foreach_get(prop,v.ravel());return a,v,prop
def mutate_attr(m,rec,name,ty,ii,new,h0,h1):
 a,v,prop=attr(m,name,ty);need(F(v)==h0==rec['attributes'][name]['sha256'],'actual old complete source field '+name);w=v.copy();w[ii]=new.reshape(len(ii),-1);need(F(w)==h1,'exact new source field '+name);a.data.foreach_set(prop,w.ravel());need(F(attr(m,name,ty)[1])==h1,'actual stored native field readback '+name);rec['attributes'][name]['sha256']=h1
def status(stage,**kw):print('RARE_TREE_V1 '+json.dumps({'stage':stage,**kw},sort_keys=True),flush=True)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for k in ('master','author','stock','out','report','wood-fixture-root','adaptive-fixture-root','diagnostic'):p.add_argument('--'+k,type=Path,required=True)
 for k in ('master-sha','author-sha','stock-sha','diagnostic-sha'):p.add_argument('--'+k,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 INPUT,AUTH,STOCK,INPUT_SHA,AUTH_SHA,STOCK_SHA=a.master,a.author,a.stock,a.master_sha,a.author_sha,a.stock_sha
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==INPUT and all(H(p)==h for p,h in ((INPUT,INPUT_SHA),(AUTH,AUTH_SHA),(STOCK,STOCK_SHA))) and all(not v.exists() and not v.is_symlink() and v.parent.resolve().is_relative_to(S) for v in (a.out,a.report)),'actual current root+leaf native source and additive output')
 parent=J(STOCK);auth=J(AUTH);need(parent['actualNativeLoaded'] and parent['sourceUnchanged'] and not parent['nativeRendered'] and parent['stage']=='root-leaf-transfer' and parent['actualSceneSHA256']==INPUT_SHA and parent['actualNewAuthorSHA256']==AUTH_SHA and len(parent['actualDirectLeafTransferGraphReadback'])==10,'actual independently reopened 14870 leaf graph parent')
 W=J(Q/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json');L=J(Q/'ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json')
 wd=a.wood_fixture_root;ad=a.adaptive_fixture_root;proof=ad/'NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json';V=J(proof)
 need(H(proof)=='7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b' and V['actualAllNewSourceActiveMaterialInterkeyCasesClear'] and V['actualUntouched418OriginalActorFieldsExact'] and not V['nativeStarted'],'actual complete newly measured adaptive material source')
 need(a.diagnostic.resolve().is_relative_to(S) and H(a.diagnostic)==a.diagnostic_sha,'actual same-parent native insertion diagnostic custody')
 diag=J(a.diagnostic);need(diag['actualParentMasterSHA256']==INPUT_SHA and diag['actualParentIndependentStockSHA256']==STOCK_SHA and diag['actualSourceProofSHA256']==H(proof) and diag['actualSourceRelativeKeyCount']==282 and diag['actualConstructionMethod']=='sorted explicit point co and LINEAR, no FCurve.update() or deduplicating insert' and len(diag['actualOriginalInsertionMismatches'])==3 and diag['actualPriorFailedDiagnosticSHA256'] and not diag['actualDirectExactKeyPointMismatches'] and not diag['actualDirectFCurveEvaluationViolations'] and diag['actualDirectFCurveEvaluationSamplesPerCurve']==563 and diag['actualDirectPointAndEvaluationPass'] and diag['actualOriginalCurveInventoryExact'] and diag['originalSourceUnchanged'] and not diag['nativeSaved'] and not diag['nativeRendered'],'actual sampled mismatch isolated, direct exact replacement proven on same native parent')

 need(V['actualOldAndNewPrimaryWoodCSV_sha256']==W['actualPerDateSparseSourceCSVSHA256'] and V['actualOriginalDropTimesUnchanged'],'primary wood/leaf source exact custody')
 sc=bpy.context.scene;need(sc.camera.name=='Main lifecycle portrait' and sc.frame_current==1 and sc.frame_start==1 and sc.frame_end==672 and sc.render.fps==24 and not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images),'actual current source clock camera portable')
 before=I.snapshot();beforehash=I.jhash(before);expect=copy.deepcopy(before)
 # Primary wood: exact old 35 source shape keys, ragged changed original
 # vertices per date. Unchanged original root03 indices excluded.
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;ks=m.shape_keys;N=len(m.vertices);need(N==W['actualOriginalWoodSourceRows']==99506 and len(ks.key_blocks)==35,'actual original wood roster')
 rec=expect['meshes'][m.name_full];dates=W['actualOriginalSourceDates'];csv=wd/W['actualPerDateSparseSourceCSV'];need(H(csv)==W['actualPerDateSparseSourceCSVSHA256'],'exact primary source per-date compact float32 fixture')
 table=np.loadtxt(csv,dtype='f8',delimiter=',',ndmin=2);need(table.shape[1]==5 and np.isfinite(table).all(),'exact ragged source geometry table')
 roots=set(J(S/'revision-c3-10-1-aperture-root-crest/src/ROOT03-EXPOSED-CREST-POLICY.json')['actualCrestChangedSourceVertexIndices']);counts=[]
 for j,f in enumerate(dates):
  z=table[table[:,0]==f];ii=z[:,1].astype(int);new=z[:,2:].astype('<f4');key=ks.key_blocks[j];old=C(key.data,N);h0=F(old);v=W['actualPerDateOriginalSourceRowChanges'][str(f)];need(len(ii)==v['actualChangedOriginalSourceVertexCount'] and len(set(ii))==len(ii) and not roots.intersection(ii.tolist()) and h0==v['actualFullOldSourceSHA256']==rec['shape_keys']['blocks'][j]['coordinates'],'actual precise root-preserving original source geometry and scope')
  y=old.copy();y[ii]=new;h1=F(y);need(h1==v['actualFullNewSourceSHA256']==W['actualNewWoodSourceHashes'][str(f)],'exact new primary branch geometry full source date')
  if len(ii):
   need(j>0,'original earliest wood basis unchanged');key.data.foreach_set('co',y.ravel());need(F(C(key.data,N))==h1,'actual primary wood native source shape readback')
  rec['shape_keys']['blocks'][j]['coordinates']=h1;counts.append(len(ii))
 # Exact old/new source bark axial field measured independently. No new material node.
 bk=wd/W['actualSparseBarkCSV'];need(H(bk)==W['actualSparseBarkCSVSHA256'],'exact bark source fixture');z=np.loadtxt(bk,dtype='f8',delimiter=',',ndmin=2);bi=z[:,0].astype(int);bv=z[:,1:].astype('<f4');need(len(bi)==W['actualChangedBarkNativeRowsCount'] and F(bv)==W['actualSparseBarkCoordinatesSHA256'],'exact mature source bark subrows')
 mutate_attr(m,rec,'Bark local axial grain coordinates','FLOAT_VECTOR',bi,bv,W['actualOldBarkSHA256'],W['actualNewBarkSHA256']);status('actual_primary_native_wood_and_bark_source_keys_ready',elapsedSeconds=round(time.monotonic()-t,3),changedSourceVertexPoseRows=sum(counts),barkRows=len(bi))
 # Exact adult fascicle material seat and native Euler source rows. Preserve
 # all original shape-key actions and every other actor; new keys match
 # historical source's actual same-parent material transformation.
 floral={}
 for g,f in W['actualMatureFascicleGroups'].items():
  o=bpy.data.objects['Attachment cloud • '+g];m=o.data;rec=expect['meshes'][m.name_full];n=len(m.vertices);need(n==f['actualOriginalActorRows'],'actual original mature fascicle row count')
  p=Q/f['actualExactFixtureFile'];need(H(p)==f['actualExactFixtureSHA256'],'exact fascicle spatial/attitude source fixture');tb=np.loadtxt(p,dtype='f8',delimiter=',',ndmin=2);ii=tb[:,0].astype(int);pos=tb[:,1:4].astype('<f4');euler=tb[:,4:].astype('<f4');need(ii.tolist()==f['actualChangedOldActorRows'] and F(pos)==f['actualNewSparsePositionSHA256'] and F(euler)==f['actualNewSparseEulerSHA256'],'exact mature original source seat values')
  ds=sorted(map(int,f['actualOldPoseSHA256ByDate']));base=C(m.vertices,n);need(F(base)==f['actualOldPoseSHA256ByDate'][str(ds[0])]==rec['positions'],'actual original basis mesh position source')
  keys=m.shape_keys;data=[]
  if keys:
   need(len(keys.key_blocks)==len(ds),'actual original point shape key chronology all retained')
   for j,date in enumerate(ds):
    old=C(keys.key_blocks[j].data,n);need(F(old)==f['actualOldPoseSHA256ByDate'][str(date)]==rec['shape_keys']['blocks'][j]['coordinates'],'actual old fascicle source date coordinates');next0=old.copy();next0[ii]=pos;need(F(next0)==f['actualNewPoseSHA256ByDate'][str(date)],'actual new exact fascicle source date');data.append(next0)
  else:need(len(set(f['actualOldPoseSHA256ByDate'].values()))==1 and len(set(f['actualNewPoseSHA256ByDate'].values()))==1,'actual static original mature source pose')
  y=base.copy();y[ii]=pos;h1=F(y);need(h1==f['actualNewPoseSHA256ByDate'][str(ds[0])],'actual exact new original mesh basis seat')
  m.vertices.foreach_set('co',y.ravel());need(F(C(m.vertices,n))==h1,'actual new original native point mesh basis readback');rec['positions']=h1;need('position' in rec['attributes'],'actual original native mesh position field');rec['attributes']['position']['sha256']=h1
  if keys:
   for j,date in enumerate(ds):
    k=keys.key_blocks[j];k.data.foreach_set('co',data[j].ravel());need(F(C(k.data,n))==f['actualNewPoseSHA256ByDate'][str(date)],'actual new original fascicle native shape key readback');rec['shape_keys']['blocks'][j]['coordinates']=f['actualNewPoseSHA256ByDate'][str(date)]
  mutate_attr(m,rec,'Station attitude','FLOAT_VECTOR',ii,euler,f['actualOldNativeStationAttitudeSHA256'],f['actualNewNativeStationAttitudeSHA256'])
  floral[g]=len(ii)
 need(sum(floral.values())==26,'actual exactly 26 mature existing fascicle source actors')
 # NEW exact tested adaptive juvenile material correction; no missing
 # historical 73 relative key data assumed or reconstructed.
 g='juvenile node leaf';o=bpy.data.objects['Attachment cloud • '+g];m=o.data;rec=expect['meshes'][m.name_full];n=len(m.vertices);need(n==439,'actual original juvenile source roster')
 ii=np.asarray(V['actualChangedOriginalRows'],int);need(ii.tolist()==L['actualChangedOriginalRows'] and len(ii)==21,'same actual original juvenile owners')
 p=Q/L['actualSparseSourceFieldCSV'];need(H(p)==L['actualSparseSourceFieldCSVSHA256'],'exact physically transported source euler')
 tab=np.loadtxt(p,dtype='f8',delimiter=',',ndmin=2);need(np.array_equal(tab[:,0].astype(int),ii),'same actual material row index')
 ang=tab[:,1:4].astype('<f4');mutate_attr(m,rec,'Station attitude','FLOAT_VECTOR',ii,ang,V['actualOldStationAttitudeSHA256'],V['actualNewStationAttitudeSHA256'])
 field=ad/'NEW-JUVENILE-PRIMARY-DETACHED-FIELDS.csv';need(H(field)==V['actualNewFieldCSV_SHA256'],'new actual physically proven leaf release/ground fixture')
 table=np.loadtxt(field,dtype='<f4',delimiter=',',ndmin=2);need(table.shape==(439,36),'actual exact new complete source leaf field table')
 for v in V['actualNewPhysicalLeafFieldChanges']:
  name=v['name'];i=v['columnStart'];c=v['count'];x=table[ii,i:i+c]
  need(F(x)==v['sparseNewSha'],'exact adaptive physical source sparse field')
  mutate_attr(m,rec,name,'FLOAT_VECTOR' if c==3 else 'FLOAT',ii,x,v['oldSha'],v['newSha'])
 fields=V['actualAllNewPhysicalLeafFieldHashes'];need(all(F(attr(m,name,rec['attributes'][name]['type'])[1])==h for name,h in fields.items()),'actual all complete 30 direct original fields including new physical leaf/soil')
 ks=m.shape_keys;need(ks is not None and ks.use_relative and len(ks.key_blocks)>1,'actual original source relative shape keys');base=ks.key_blocks[0];basis=C(base.data,n);need(F(basis)==V['actualOriginalPointBasisSHA256'],'actual original stored relative basis')
 original=rec['shape_keys'];oldcount=len(original['blocks']);need(oldcount==len(ks.key_blocks),'all original juvenile keys preserved')
 pp=ad/'NEW-JUVENILE-ADAPTIVE-MATERIAL-KEYS.csv';need(H(pp)==V['actualRelativeCSV_SHA256'],'exact fresh source adaptive relative material keys')
 times=V['actualRelativeCorrectionKeyTimes'];v=np.loadtxt(pp,dtype='<f4',delimiter=',',ndmin=2).reshape(len(times),len(ii),3)
 need(len(times)==282 and times[0]==1,'complete 282 newly measured adaptive keys')
 newpaths={};curves={};newkeys=[];action=ks.animation_data.action
 for j,fr in enumerate(times):
  xy=basis.copy();xy[ii]=v[j];need(F(xy)==V['actualFullRelativeKeyCoordinateHashes'][j],'actual exact source new adaptive living material key')
  k=o.shape_key_add(name=f'Primary living material station {j:03d}',from_mix=False);k.relative_key=base;k.data.foreach_set('co',xy.ravel());witness=[];newkeys.append(k)
  if j:witness.append((times[j-1],0.))
  witness.append((fr,1.))
  if j+1<len(times):witness.append((times[j+1],0.))
  path=k.path_from_id('value');newpaths[path]=witness
  # Actual same parent diagnostic must prove the direct construction
  # preserves even sub-.01-frame source sample points and evaluation.
  c=action.fcurves.new(data_path=path,index=0);c.keyframe_points.add(len(witness));c.keyframe_points.foreach_set('co',np.asarray(witness,dtype='<f4').ravel())
  for q in c.keyframe_points:q.interpolation='LINEAR'
  # Sorted explicit source coordinates; actual prior FCurve.update()
  # deduplicated the 0.0078125 frame knot intervals. Do not call it.
  curves[path]=c
  got=[tuple(map(float,q.co)) for q in c.keyframe_points];need(np.array_equal(np.asarray(got,dtype='<f4'),np.asarray(witness,dtype='<f4')) and all(q.interpolation=='LINEAR' for q in c.keyframe_points),'actual direct exact source relative interpolation: '+path)
 samples=np.sort(np.r_[np.asarray(times,dtype='<f4'),(np.asarray(times[:-1],dtype='<f4')+np.asarray(times[1:],dtype='<f4'))*.5]);maximum=0.
 for path,w in newpaths.items():
  q=np.asarray(w,float);ex=np.interp(samples,q[:,0],q[:,1]);got=np.asarray([curves[path].evaluate(float(f)) for f in samples]);maximum=max(maximum,float(np.max(abs(got-ex))))
  need(np.max(abs(got-ex))<=2e-6,'actual new FCurve complete source key/midpoint evaluation: '+path)
 close=np.flatnonzero(np.diff(np.asarray(times,dtype='<f4'))<.01);scenevalues=[]
 for j in sorted(set(z for i in close for z in (int(i),int(i)+1))):
  for fr in (float(times[j]),float((times[j]+times[min(j+1,len(times)-1)])*.5)):
   sc.frame_set(int(fr),subframe=fr-int(fr));got=np.asarray([float(k.value) for k in newkeys]);ex=np.asarray([np.interp(fr,np.asarray(newpaths[k.path_from_id('value')])[:,0],np.asarray(newpaths[k.path_from_id('value')])[:,1]) for k in newkeys]);err=float(np.max(abs(got-ex)));need(err<=2e-6,'actual actor shape key value at close source cluster');scenevalues.append({'frame':fr,'maximumError':err})
 sc.frame_set(1);need(sc.frame_current==1,'restore original actual scene clock')
 status('actual_direct_exact_subframe_adaptive_source_keys_and_evaluation_ready',curves=len(curves),samplesPerCurve=len(samples),maximumEvaluationError=maximum,nearSceneValues=scenevalues)
 key_now=I.mesh(m)['shape_keys'];need(len(key_now['blocks'])==oldcount+282 and key_now['blocks'][:oldcount]==original['blocks'],'all existing relative key source bytes unchanged')
 oldcur=original['animation'];cur=key_now['animation'];need(cur['action']==oldcur['action'] and [v for v in cur['curves'] if v['path'] not in newpaths]==oldcur['curves'] and len([v for v in cur['curves'] if v['path'] in newpaths])==282,'original old actions and clock curves retained')
 for j,v in enumerate(key_now['blocks'][oldcount:]):
  need(v['name']==f'Primary living material station {j:03d}' and v['relative']==original['blocks'][0]['name'] and v['coordinates']==V['actualFullRelativeKeyCoordinateHashes'][j],'new relative key source native readback')
 rec['shape_keys']=key_now
 # Preserve current actual native original editable material data and
 # source before/after actor, plane, optics, geometry graphs exactly.
 retained=[]
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True;retained.append(mat.name_full)
 after=I.snapshot();need(after==expect and not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images),'entire actual source inventory matches declared physical local changes only')
 model=auth['model'];prior=model['actualDirectLeafReleaseMassAndSoilContinuity'][g];prior['actualNativeExactAllStoredTransferFieldsReadbackSHA256']=fields;prior['actualIndependentNewAdaptiveTrueSourceSoilContactProof']=V['actualNewPhysicalGroundContactProof']
 model['actualFreshPrimaryCambialAdaptiveMaterial']={'actualCurrentNativeParentSHA256':INPUT_SHA,'actualCurrentNativeParentIndependentStockSHA256':STOCK_SHA,'actualFreshSourceMaterialProofSHA256':H(proof),'actualParentSourceInventorySHA256':beforehash,'actualCurrentSourceInventorySHA256':I.jhash(after),'actualAll35WoodKeysExact':True,'actualChangedOriginalWoodVertexPoseRows':sum(counts),'actualChangedBarkRows':len(bi),'actualOriginalMatureFloralMaterialRows':floral,'actualOriginal21JuvenileMaterialRows':ii.tolist(),'actualNewAdaptiveRelativeMaterialKeys':282,'actualSameParentNativeInsertionDiagnosisSHA256':H(a.diagnostic),'actualAdaptiveConstructionMethod':diag['actualConstructionMethod'],'actualPriorFailedNativeInsertionAndUpdateDiagnosisSHA256':diag['actualPriorFailedDiagnosticSHA256'],'actualDirectAdaptiveFCurveEvaluationSamplesPerCurve':len(samples),'actualDirectAdaptiveFCurveMaximumEvaluationError':maximum,'actualNearSourceKeySceneValueWitnesses':scenevalues,'actualCompleteSameLeafNewPhysicalFieldHashes':fields,'actualAllOtherEditableSourceInventoryExact':True,'actualExistingUnusedMaterialsRetained':retained,'actualHistoricalRelativeKeysRecovered':False,'actualNativeIndependentStockAndVisualAcceptancePending':True}
 for x,h in ((INPUT,INPUT_SHA),(STOCK,STOCK_SHA),(AUTH,AUTH_SHA)):need(H(x)==h,'actual previous source unchanged')
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 for x,h in ((INPUT,INPUT_SHA),(STOCK,STOCK_SHA),(AUTH,AUTH_SHA)):need(H(x)==h,'actual previous source unchanged after additive save')
 r={**auth,'model':model,'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'sourceRig':'Fresh reconstructed rooted and direct-leaf native source with exact physical primary cambium and new proven adaptive juvenile material release/soil. Historical relative keys not recovered.','runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0,'note':'Actual fresh source native author/save, all original scene inventory outside declared source scope unchanged; independent native and optical review pending.'}
 a.report.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print('FRESH_PRIMARY_ADAPTIVE_NATIVE',r['nativeSceneSHA256'],H(a.report),flush=True)
if __name__=='__main__':main()
