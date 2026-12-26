#!/usr/bin/env python3
"""Existing actual rooted L2 native source, exact C3.11 historical physical
primary cambial source composed locally; no original tree redraw.
Exact source wood/bark source keys, mature fascicle material stations,
21 actual juvenile leaf relative material keys and existing direct leaf
fields. All other existing source data exactly retained."""
from pathlib import Path
import argparse,hashlib,json,copy,sys,time,resource
import numpy as np
import bpy
Q=Path(__file__).resolve().parent;D=Q.parent;B=D.parent;P=B/'revision-c3-10-1-l-2-exact-l2-material-retained-root-crest';R=B/'revision-c3-11-primary-cambial-material-continuity'
PSTEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-10-1-L-2-Exact-L2-Material-Retained-Root-Crest'
INPUT=P/'compressed-portable-v1'/(PSTEM+'.portable.blend');STOCK=P/'proof-native-exact-l2-root03-crest-v9'/(PSTEM+'.compact.inspect.json');AUTH=P/'deliver'/(PSTEM+'.author.json');PB=P/'native-exact-l2-root03-crest-stock-v9-ready/NATIVE-EXACT-L2-ROOT03-CREST-PINS.json'
INPUT_SHA='41fad2313633724060819addee34bb98465ec9e756d54f676cb55f95bfb36c50';STOCK_SHA='a6f3244bf70019987bb6789673b5ad154cba1e7a0d3707f1cfeb1aee2440b8bc';AUTH_SHA='2324963d2beb4cffac6e0399c3fb4fd96f13881e7e1ab59302dd1b9f60c926f9';PB_SHA='d4b237bccc24363dd19f3eee3fdb16115e25904f39a28e441e732b7dd836130a'
sys.path.insert(0,str(Q));import parent_scene_source_inventory as I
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
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=('BOUNDED_EXACT_C311L2_PRIMARY_CAMBIAL_LOCAL_NATIVE_AUTHOR_ONLY',),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(D.name=='revision-c3-11-l-2-exact-stock-parent-primary-cambial' and bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==INPUT and all(H(p)==h for p,h in ((INPUT,INPUT_SHA),(STOCK,STOCK_SHA),(AUTH,AUTH_SHA),(PB,PB_SHA))) and all(v.parent==D/'deliver' and not v.exists() and not v.is_symlink() for v in (a.out,a.report)),'exact accepted original L2 rooted native and fresh current local output')
 parent=J(STOCK);pb=J(PB);need(parent['actualNativeMeasuredRootCrestVerified'] and parent['actualSourceNativeLeafContinuityVerified'] and parent['actualExactOriginalMaterialRetainedNativeFakeUser'] and parent['sourceSHA256']==INPUT_SHA and parent['actualBindingSHA256']==PB_SHA,'actual present exact native independent parent')
 W=J(Q/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json');L=J(Q/'ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json');policy=J(R/'src/PRIMARY-CAMBIAL-MATERIAL-POLICY.json')
 need(W['actualCurrentExactNativeStockSHA256']==L['actualCurrentL2RootNativeStockSHA256']==STOCK_SHA and W['actualHistoricalC311PolicySHA256']==H(R/'src/PRIMARY-CAMBIAL-MATERIAL-POLICY.json') and policy['actualNoNewContactWoodSource'] and not W['nativeStarted'] and not L['nativeStarted'],'exact prior historical source and actual current native parent')
 sc=bpy.context.scene;need(sc.camera.name=='Main lifecycle portrait' and sc.frame_current==1 and sc.frame_start==1 and sc.frame_end==672 and sc.render.fps==24 and not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images),'actual current original source clock, camera, self-contained')
 mat=bpy.data.materials.get('Material');need(mat is not None and mat.library is None and mat.use_fake_user,'actual original Material storage preserved')
 before=I.snapshot();beforehash=I.jhash(before);need(beforehash==parent['actualCompleteReopenedCurrentSourceInventorySHA256']==pb['actualCurrentExpectedNativeInventorySHA256'],'exact actual parent whole source inventory from independent root stock');expect=copy.deepcopy(before)
 # Primary wood: exact old 35 source shape keys, ragged changed original
 # vertices per date. Unchanged original root03 indices excluded.
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;ks=m.shape_keys;N=len(m.vertices);need(N==W['actualOriginalWoodSourceRows']==99506 and len(ks.key_blocks)==35,'actual original wood roster')
 rec=expect['meshes'][m.name_full];dates=W['actualOriginalSourceDates'];csv=Q/W['actualPerDateSparseSourceCSV'];need(H(csv)==W['actualPerDateSparseSourceCSVSHA256'],'exact primary source per-date compact float32 fixture')
 table=np.loadtxt(csv,dtype='f8',delimiter=',',ndmin=2);need(table.shape[1]==5 and np.isfinite(table).all(),'exact ragged source geometry table')
 roots=set(J(B/'revision-c3-10-1-aperture-root-crest/src/ROOT03-EXPOSED-CREST-POLICY.json')['actualCrestChangedSourceVertexIndices']);counts=[]
 for j,f in enumerate(dates):
  z=table[table[:,0]==f];ii=z[:,1].astype(int);new=z[:,2:].astype('<f4');key=ks.key_blocks[j];old=C(key.data,N);h0=F(old);v=W['actualPerDateOriginalSourceRowChanges'][str(f)];need(len(ii)==v['actualChangedOriginalSourceVertexCount'] and len(set(ii))==len(ii) and not roots.intersection(ii.tolist()) and h0==v['actualFullOldSourceSHA256']==rec['shape_keys']['blocks'][j]['coordinates'],'actual precise root-preserving original source geometry and scope')
  y=old.copy();y[ii]=new;h1=F(y);need(h1==v['actualFullNewSourceSHA256']==W['actualNewWoodSourceHashes'][str(f)],'exact new primary branch geometry full source date')
  if len(ii):
   need(j>0,'original earliest wood basis unchanged');key.data.foreach_set('co',y.ravel());need(F(C(key.data,N))==h1,'actual primary wood native source shape readback')
  rec['shape_keys']['blocks'][j]['coordinates']=h1;counts.append(len(ii))
 # Exact old/new source bark axial field measured independently. No new material node.
 bk=Q/W['actualSparseBarkCSV'];need(H(bk)==W['actualSparseBarkCSVSHA256'],'exact bark source fixture');z=np.loadtxt(bk,dtype='f8',delimiter=',',ndmin=2);bi=z[:,0].astype(int);bv=z[:,1:].astype('<f4');need(len(bi)==W['actualChangedBarkNativeRowsCount'] and F(bv)==W['actualSparseBarkCoordinatesSHA256'],'exact mature source bark subrows')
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
 # Exact current 21 juvenile leaf source field changes: old point geometry
 # and prior old clocks unchanged; add only prior proven source relative keys.
 g='juvenile node leaf';o=bpy.data.objects['Attachment cloud • '+g];m=o.data;rec=expect['meshes'][m.name_full];n=len(m.vertices);need(n==L['actualOriginalActorRows']==439,'actual exact juvenile actor point roster')
 p=Q/L['actualSparseSourceFieldCSV'];need(H(p)==L['actualSparseSourceFieldCSVSHA256'],'exact juvenile material source sparse fields');tb=np.loadtxt(p,dtype='f8',delimiter=',',ndmin=2);ii=tb[:,0].astype(int);ang=tb[:,1:4].astype('<f4');need(ii.tolist()==L['actualChangedOriginalRows'] and len(ii)==21 and F(ang)==L['actualNewSparseStationAttitudeSHA256'],'exact original juvenile material station angular source rows')
 mutate_attr(m,rec,'Station attitude','FLOAT_VECTOR',ii,ang,L['actualPriorNativeOldStationAttitudeSHA256'],L['actualNewNativeStationAttitudeSHA256'])
 for x in L['actualChangedFields']:
  i=x['firstColumn'];c=x['columnCount'];v=tb[:,i:i+c].astype('<f4');need(F(v)==x['actualChangedSparseFieldSHA256'],'exact source changed direct physical leaf field rows');mutate_attr(m,rec,x['actualField'],x['nativeType'],ii,v,x['actualOldFieldSHA256'],x['actualNewFieldSHA256'])
 fields=L['actualCurrentCompleteNewDirectLeafFieldsSHA256'];need(all(F(attr(m,name,rec['attributes'][name]['type'])[1])==h for name,h in fields.items()),'actual all complete 30 direct leaf source fields exact, other 418 original actors unchanged')
 ks=m.shape_keys;need(ks is not None and ks.use_relative and len(ks.key_blocks)>1,'actual original juvenile source relative shape keys');base=ks.key_blocks[0];basis=C(base.data,n);need(F(basis)==L['actualOriginalStoredPointBasisSHA256'],'actual exact previous native juvenile source basis')
 original=rec['shape_keys'];oldcount=len(original['blocks']);need(oldcount==len(ks.key_blocks),'all original juvenile shape keys preserved')
 pp=R/'src'/policy['actualCorrectionSourceCSVName'];need(H(pp)==L['actualOriginalRelativeKeyCSVSourceSHA256'],'exact historical 73 source relative correction vector file')
 v=np.loadtxt(pp,dtype='<f4',delimiter=',',ndmin=2).reshape(len(L['actualRelativeCorrectionKeyFrameTimes']),len(ii),3);times=L['actualRelativeCorrectionKeyFrameTimes'];need(len(times)==73 and times[0]==1,'exact original chronological sparse correction times')
 newpaths={}
 for j,fr in enumerate(times):
  xy=basis.copy();xy[ii]=v[j];need(F(xy)==L['actualFullRelativeCorrectionKeyCoordinateSHA256'][j],'actual exact new physical relative material correction source key')
  k=o.shape_key_add(name=f'Primary material station {j:03d}',from_mix=False);k.relative_key=base;k.data.foreach_set('co',xy.ravel());witness=[]
  if j:k.value=0.;k.keyframe_insert('value',frame=times[j-1]);witness.append((times[j-1],0.))
  k.value=1.;k.keyframe_insert('value',frame=fr);witness.append((fr,1.))
  if j+1<len(times):k.value=0.;k.keyframe_insert('value',frame=times[j+1]);witness.append((times[j+1],0.))
  newpaths[k.path_from_id('value')]=witness
 curves=ks.animation_data.action.fcurves
 for c in curves:
  if c.data_path in newpaths:
   for k in c.keyframe_points:k.interpolation='LINEAR'
   got=[tuple(map(float,k.co)) for k in c.keyframe_points];need(np.array_equal(np.asarray(got,dtype='<f4'),np.asarray(newpaths[c.data_path],dtype='<f4')) and all(k.interpolation=='LINEAR' for k in c.keyframe_points),'actual exact new original material interpolation source action')
 key_now=I.mesh(m)['shape_keys'];need(len(key_now['blocks'])==oldcount+73 and key_now['blocks'][:oldcount]==original['blocks'],'exact original juvenile shape key data preserved')
 oldcur=original['animation'];cur=key_now['animation'];need(cur['action']==oldcur['action'] and [v for v in cur['curves'] if v['path'] not in newpaths]==oldcur['curves'] and len([v for v in cur['curves'] if v['path'] in newpaths])==73,'actual original juvenile shape key action and old clock curves exact')
 for j,v in enumerate(key_now['blocks'][oldcount:]):need(v['name']==f'Primary material station {j:03d}' and v['relative']==original['blocks'][0]['name'] and v['coordinates']==L['actualFullRelativeCorrectionKeyCoordinateSHA256'][j],'exact added material source key relative geometry')
 rec['shape_keys']=key_now
 o['primary material node source']='Same original 21 physical juvenile leaf material seats and exact original 73 source relative correction keys, complete real release/soil field source retained.' 
 after=I.snapshot();need(after==expect and mat.use_fake_user and mat.library is None and not bpy.data.libraries and not any(v.source=='FILE' for v in bpy.data.images),'entire actual source scene matches exactly declared source geometry, field and action changes only; no other objects/graphs/materials/camera modifications')
 auth=J(AUTH);model=auth['model'];prior=model['actualDirectLeafReleaseMassAndSoilContinuity'][g];X=J(R/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')['actualAllOriginalDirectLeafSourceActorTransfers'][g]
 model['actualDirectLeafReleaseMassAndSoilContinuity'][g]={**X,'actualNativeExactAllStoredTransferFieldsReadbackSHA256':fields,'actualOriginalLegacyDirectLeafGraphPreservedDisabled':prior['actualOriginalLegacyDirectLeafGraphPreservedDisabled'],'actualNativeNewPhysicalGraph':prior['actualNativeNewPhysicalGraph'],'actualIndependentPriorSourceSoilContactProof':{k:v for k,v in X['actualSoilSourceFoldAndSettleContact'].items() if k!='actualPerRowContactClearanceFloat32'}}
 model['actualComposablePrimaryCambialMaterialCurrentNative']={'actualExactStockParentSHA256':STOCK_SHA,'actualExactParentCompactSHA256':INPUT_SHA,'actualExactParentNativeInventorySHA256':beforehash,'actualExpectedCurrentNativeInventorySHA256':I.jhash(after),'actualHistoricalC311SourcePolicySHA256':W['actualHistoricalC311PolicySHA256'],'actual35CurrentPrimaryWoodKeysVerified':True,'actualChangedOriginalWoodSourceVertexPoseRows':sum(counts),'actualChangedBarkSourceRows':len(bi),'actualExactAllOriginalMatureFascicleMaterialSourceRebound':floral,'actualSame21OriginalJuvenileMaterialRows':ii.tolist(),'actualNewExactRelativeSourceKeys':73,'actualNewExactDirectLeafFieldValuesSHA256':fields,'actualAllOtherOriginalNativeSourceInventoryExact':True,'actualOriginalRootGeometryAndMaterialRetained':True,'actualNoExternalDependencyOrNativeRedraw':True,'actualNativeIndependentCurrentTreeOpticsPending':True}
 sc['current exact primary material continuity']='Actual current same native tree source: historically source-proven primary branch geometry, same physical 26 floral and 21 juvenile living material sites, source clocks and original root/litter retained.'
 for x,h in ((INPUT,INPUT_SHA),(STOCK,STOCK_SHA),(AUTH,AUTH_SHA)):need(H(x)==h,'actual old root native parent unchanged')
 status('actual_exact_composable_primary_material_source_ready',elapsedSeconds=round(time.monotonic()-t,3),woodSourceVertexPoseRows=sum(counts),barkRows=len(bi),matureOriginalActors=sum(floral.values()),actualJuvenileRelativeKeys=73)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 h=H(a.out);report={**auth,'model':model,'nativeSceneSHA256':h,'nativeSceneBytes':a.out.stat().st_size,'sourceRig':'Exact stock-passed L2 current root native parent with complete historical C3.11 local primary physical material source; no redraw','runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0,'note':'Actual new source author exact wood/bark/organ/relative source data inventory; native independent stock and actual optics pending.'}
 with a.report.open('x') as f:json.dump(report,f,indent=2,sort_keys=True);f.write('\n')
 status('actual_exact_primary_native_source_saved',sceneSHA256=h,bytes=a.out.stat().st_size)
if __name__=='__main__':main()
