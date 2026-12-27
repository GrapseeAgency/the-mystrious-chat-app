#!/usr/bin/env python3
"""Independent Blender readback of a *newly rebuilt*, not recovered, native source.
Original source policy supplies expected coordinate hashes. No render or save.
"""
import argparse,hashlib,json,sys,time,resource
from pathlib import Path
import numpy as np
import bpy

P=Path(__file__).resolve().parent
SPECS={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json','exactCorrectedRootWoodPoseHashes',99506),
       'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','DISTAL-HOST-SEAT-POLICY.json','exactCorrectedWoodPoseHashes',221272)}
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def read_json(p):return json.loads(p.read_text())
def need(q,text):
 if not q:raise RuntimeError(text)
def co(data,n):
 v=np.empty(n*3,dtype='<f4');data.foreach_get('co',v);return v.reshape(n,3)
def attr(mesh,name,dim=1):
 a=mesh.attributes[name]
 need(a.domain=='POINT','not point attribute '+name)
 v=np.empty(len(a.data)*dim,dtype='<f4');a.data.foreach_get('value' if dim==1 else 'vector',v)
 return v.reshape(-1,dim) if dim!=1 else v
def match_mesh(mesh,expected):
 dates=sorted(map(int,expected));blocks=mesh.shape_keys.key_blocks if mesh.shape_keys else None
 if blocks:
  need(len(blocks)==len(dates),'stored coordinate key count '+mesh.name)
  need([1]+[int(k.name.split()[0]) for k in list(blocks)[1:]]==dates,'stored date names '+mesh.name)
  actual={str(date):h(co(k.data,len(mesh.vertices))) for date,k in zip(dates,blocks)}
 else:
  base=h(co(mesh.vertices,len(mesh.vertices)));actual={str(date):base for date in dates}
 need(actual==expected,'stored coordinate hashes mismatch '+mesh.name)
 if blocks:need(h(co(mesh.vertices,len(mesh.vertices)))==expected[str(dates[0])],'raw first pose mismatch '+mesh.name)
 return {'vertices':len(mesh.vertices),'dates':dates,'all_exact':True,'coordinates':actual,'shape_keys':len(blocks) if blocks else 0}
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--species',choices=SPECS,required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--author-sha',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--stage',choices=('base','root-refined','four-sector','root-leaf-transfer','root-detached-transfer','four-sector-detached-transfer','redbud-primary-adaptive','redbud-four-buttress'),default='base');p.add_argument('--float-input-diagnostic',type=Path);p.add_argument('--float-input-diagnostic-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2),'exact official Blender version required')
 need(Path(bpy.data.filepath)==a.master and H(a.master)==a.master_sha and H(a.author)==a.author_sha,'new author custody mismatch')
 au=read_json(a.author);need(au['nativeSceneSHA256']==a.master_sha and au['species']==a.species and au['nativeSceneBytes']==a.master.stat().st_size and au['executedBeautyFrames']==0,'new author receipt mismatch')
 if a.stage=='redbud-primary-adaptive':
  need(a.float_input_diagnostic and a.float_input_diagnostic_sha and a.float_input_diagnostic.resolve().is_relative_to(P.parent/a.species) and H(a.float_input_diagnostic)==a.float_input_diagnostic_sha,'actual independent representable saved-source diagnosis required before stock correction')
  d=read_json(a.float_input_diagnostic);need(d['actualMasterSHA256']==a.master_sha and d['actualAuthorSHA256']==a.author_sha and d['actualNativeRepresentationDiagnosisPass'] and d['actualSavedInventoryMatchesAuthor'] and d['actualAll282SavedPointsAndLinearSourceExact'] and not d['actualAuthorNativeRepresentableSampleViolations'] and not d['actualNativeReturnParityViolations'] and d['originalSourceUnchanged'] and not d['nativeSaved'] and not d['nativeRendered'],'actual observed same saved native curve input representation diagnosis')

 src=P.parent/a.species/SPECS[a.species][0]/'src';pol=read_json(src/SPECS[a.species][1]);old=pol[SPECS[a.species][2]];expected=old
 if a.stage in ('root-refined','root-leaf-transfer','root-detached-transfer'):
  if a.species=='rising-sun-redbud':expected=read_json(P.parent/a.species/'revision-c3-10-1-aperture-root-crest/src/ROOT03-EXPOSED-CREST-POLICY.json')['actualAll35NewSourcePoseSHA256']
  else:expected=read_json(P.parent/a.species/'revision-c2-11-1-physical-root-aperture-receipt-key-fix/src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json')['actualNewFullSourceGeometrySHA256ByDate']
 if a.stage in ('four-sector','four-sector-detached-transfer'):
  need(a.species=='copper-beech','four-sector actual specific Copper source');p0=P/'COPPER-FOUR-SECTOR-BASAL-SOURCE.json';need(H(p0)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual complete new source proof');expected={str(x['frame']):x['new'] for x in read_json(p0)['newRootFlareDateRecords']}
 W=V=None
 if a.stage in ('redbud-primary-adaptive','redbud-four-buttress'):
  need(a.species=='rising-sun-redbud','actual Redbud primary source scope')
  wp=P.parent/a.species/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json';vp=P/'REDBUD-NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json'
  need(H(wp)=='f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba' and H(vp)=='7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b','actual exact primary/NEW adaptive source manifest')
  W=read_json(wp);V=read_json(vp);expected=W['actualNewWoodSourceHashes'];need(V['actualAllNewSourceActiveMaterialInterkeyCasesClear'],'actual source interkey gate')
 if a.stage=='redbud-four-buttress':
  bp=P/'REDBUD-FOUR-BUTTRESS-SOURCE-V3.json';need(H(bp)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','exact complete new source proof')
  b=read_json(bp);need(b['actualAllAffectedHalfFrameNoNewContactsOrGradeLoss'] and not b['held'] and b['actualHalfFrameSamples']==1189,'all actual source dates and contacts')
  expected={str(r['frame']):r['new'] for r in b['bodyShapeDates']}
 sc=bpy.context.scene;need(sc.frame_start==1 and sc.frame_end==672 and sc.render.fps==24 and sc.frame_current==1 and sc.camera.name=='Main lifecycle portrait','source timeline/camera mismatch')
 need(not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images),'external files in rebuilt scene')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];need(len(wood.data.vertices)==SPECS[a.species][3],'actual wood vertex roster')
 source=match_mesh(wood.data,expected);need(len(wood.data.polygons)>0 and all(x in wood.data.attributes for x in ('Cambial face start','Cambial face end','Support axis ordinal')),'perennial mesh face fields missing')
 groups=read_json(src/'DISTAL-HOST-STATION-EXPECTATIONS.json')['correctedStoredPointDeckHashesByGroup'];points={};primary={}
 if W:
  need(h(attr(wood.data,'Bark local axial grain coordinates',3))==W['actualNewBarkSHA256'],'actual native primary axial bark field exact')
  primary['actualMatureBarkFieldSHA256']=W['actualNewBarkSHA256']

 for group,want in groups.items():
  obj=bpy.data.objects['Attachment cloud • '+group];m=obj.data
  if W and group in W['actualMatureFascicleGroups']:
   ff=W['actualMatureFascicleGroups'][group];points[group]=match_mesh(m,ff['actualNewPoseSHA256ByDate']);need(h(attr(m,'Station attitude',3))==ff['actualNewNativeStationAttitudeSHA256'],'actual new original mature floral material orientation');points[group]['actualPrimaryMatureMaterialRows']=len(ff['actualChangedOldActorRows'])
  elif V and group=='juvenile node leaf':
   dates=sorted(map(int,want));blocks=m.shape_keys.key_blocks;times=V['actualRelativeCorrectionKeyTimes'];oldcount=len(dates)
   need(len(blocks)==oldcount+len(times)==oldcount+282 and [1]+[int(k.name.split()[0]) for k in list(blocks)[1:oldcount]]==dates,'original juvenile 35 age keys plus 282 adaptive material keys')
   actual={str(date):h(co(k.data,len(m.vertices))) for date,k in zip(dates,blocks[:oldcount])};need(actual==want and h(co(m.vertices,len(m.vertices)))==want['1'],'original juvenile point data exact')
   action=m.shape_keys.animation_data.action;need(action is not None,'actual adaptive material animation')
   source_f32=np.asarray(times,dtype='<f4');source_f64=source_f32.astype(float);samples64=np.sort(np.r_[source_f64,(source_f64[:-1]+source_f64[1:])*.5]);samples=np.sort(np.r_[source_f32,(source_f32[:-1]+source_f32[1:])*.5]);need(len(samples)==563 and np.array_equal(samples64.astype('<f4'),samples),'actual same original source sample schedule after native float representation');maximum=0.;theoretical=0.;actualReturnParity=0.;expect_tables=[]
   for i,k in enumerate(blocks[oldcount:]):
    need(k.name==f'Primary living material station {i:03d}' and k.relative_key==blocks[0] and h(co(k.data,len(m.vertices)))==V['actualFullRelativeKeyCoordinateHashes'][i],'exact adaptive primary material native key coordinates')
    curves=[c for c in action.fcurves if c.data_path==k.path_from_id('value')];need(len(curves)==1,'one actual relative interpolation curve per new key')
    expected=([(times[i-1],0.)] if i else [])+[(times[i],1.)]+([(times[i+1],0.)] if i+1<len(times) else [])
    need(np.array_equal(np.asarray([tuple(map(float,x.co)) for x in curves[0].keyframe_points],dtype='<f4'),np.asarray(expected,dtype='<f4')) and all(x.interpolation=='LINEAR' for x in curves[0].keyframe_points),'original exact adaptive interpolation source clock')
    table=np.asarray(expected,float);expect_tables.append(table);wanted=np.interp(samples.astype(float),table[:,0],table[:,1]);stored=np.asarray([curves[0].evaluate(float(f)) for f in samples]);requested=np.asarray([curves[0].evaluate(float(f)) for f in samples64]);parity=float(np.max(abs(stored-requested)));actualReturnParity=max(actualReturnParity,parity);need(parity==0.,'actual native return exact parity on original theoretical/represented requests '+k.name);terr=float(np.max(abs(requested-np.interp(samples64,table[:,0],table[:,1]))));theoretical=max(theoretical,terr);err=float(np.max(abs(stored-wanted)));maximum=max(maximum,err);need(err<=2e-6,'actual reopened full exact adaptive FCurve evaluation at actual represented native frame '+k.name)
   near=np.flatnonzero(np.diff(np.asarray(times,float))<.01);scene_witness=[]
   for i in sorted(set(z for i in near for z in (int(i),int(i)+1))):
    for f in (float(times[i]),float((times[i]+times[min(i+1,len(times)-1)])*.5)):
     sc.frame_set(int(f),subframe=f-int(f));actual=float(sc.frame_current_final);need(actual==float(np.float32(f)),'actual source scene final frame representation');got=np.asarray([float(k.value) for k in blocks[oldcount:]]);want0=np.asarray([np.interp(actual,w[:,0],w[:,1]) for w in expect_tables]);err=float(np.max(abs(got-want0)));need(err<=2e-6,'actual reopened source close-knot scene material evaluation');scene_witness.append({'requestedFrame':f,'actualNativeFrame':actual,'maximumError':err})
   sc.frame_set(1,subframe=0.);need(sc.frame_current==1 and sc.frame_subframe==0.,'actual original source scene timeframe restored')
   primary['actualAllAdaptiveCurvesReopenedEvaluationSamplesPerCurve']=len(samples);primary['actualReopenedMaximumAdaptiveCurveEvaluationError']=maximum;primary['actualReopenedMaximumTheoreticalUnrepresentableRequestExpectedError']=theoretical;primary['actualReopenedMaximumBothNativeRequestReturnDifference']=actualReturnParity;primary['actualIndependentSameSavedNativeRepresentationDiagnosisSHA256']=a.float_input_diagnostic_sha if a.stage=='redbud-primary-adaptive' else None;primary['actualReopenedNearKeySceneValueWitnesses']=scene_witness
   need(h(attr(m,'Station attitude',3))==V['actualNewStationAttitudeSHA256'],'actual new juvenile local euler')
   points[group]={'vertices':len(m.vertices),'dates':dates,'all_exact':True,'coordinates':actual,'shape_keys':len(blocks),'actualAdaptiveRelativeMaterialKeyCount':len(times),'actualFullAdaptiveRelativeKeysExact':True}
   primary['actualAll282NewRelativeMaterialKeysAndTimingExact']=True
  else:points[group]=match_mesh(m,want)

  fields={k:attr(m,k) for k in ('Start frame','Exit frame','Open span','Senescence span','Release frame','Specimen scale','Support axis ordinal')}
  need(all(np.isfinite(v).all() for v in fields.values()),'nonfinite organ fields '+group)
  need(np.all(fields['Start frame']<fields['Exit frame']) and np.all(fields['Open span']>0.) and np.all(fields['Senescence span']>0.) and np.all(fields['Specimen scale']>0.),'invalid original organ chronology '+group)
  points[group]['fields_sha256']={k:h(v) for k,v in fields.items()}
 need(len(points)==len(groups),'organ roster')
 ground=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'];soil=h(co(ground.data.vertices,len(ground.data.vertices)))
 leaf_support={}
 if a.species=='copper-beech':
  for group,expect in read_json(src/'PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json')['groupActualFields'].items():
   m=bpy.data.objects['Attachment cloud • '+group].data
   sys.path.insert(0,str(src));from persistent_spray_wood import BIRTH,SPAN
   birth,span=attr(m,BIRTH),attr(m,SPAN)
   need(len(birth)==expect['sourceRows'] and h(birth)==expect['twigBirthFloat32SHA256'] and h(span)==expect['twigSpanFloat32SHA256'],'persistent twig source '+group)
   leaf_support[group]={'rows':len(birth),'birth_sha256':h(birth),'span_sha256':h(span)}
 leaf_transfer={}
 if a.stage in ('root-leaf-transfer','redbud-primary-adaptive','redbud-four-buttress'):
  need(a.species=='rising-sun-redbud','same-source direct leaf only Redbud')
  exp=P.parent/a.species/'revision-c3-10-actual-leaf-flight-and-soil/src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json'
  need(H(exp)=='4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3','exact retained source leaf/terrain fields')
  fixture=P/'REDBUD-LEAF-FIELD-REPLAY.json';need(H(fixture)=='48a9dc3915f1d7efe5fad6018985856ae68c64870d6eeb72fe15c059e2f267fa','fresh exact actual source leaf fixture')
  inputs=read_json(fixture)['actualLocalNumericTables'];wanted=read_json(exp)['actualAllOriginalDirectLeafSourceActorTransfers'];models=au['model']['actualDirectLeafReleaseMassAndSoilContinuity']
  need(set(inputs)==set(wanted)==set(models),'exact ten actual transferred actor groups')
  for group,e in sorted(inputs.items()):
   o=bpy.data.objects['Attachment cloud • '+group];m=o.data;v=wanted[group]
   hashes={col['name']:h(attr(m,col['name'],col['columnCount'])) for col in e['actualColumns']}
   want=V['actualAllNewPhysicalLeafFieldHashes'] if V and group=='juvenile node leaf' else v['actualSourceFieldsSHA256']
   need(len(m.vertices)==e['actualOriginalDirectLeafRows'] and len(hashes)==30 and hashes==want,'actual stored physical transfer fields '+group)
   mods=list(o.modifiers);need(len(mods)==2 and not mods[0].show_render and not mods[0].show_viewport and mods[1].show_render and mods[1].show_viewport,'actual disabled original and active new transferable graph '+group)
   graph=mods[1].node_group;need(graph.name_full==models[group]['actualNativeNewPhysicalGraph'] and sum(n.bl_idname=='GeometryNodeInstanceOnPoints' for n in graph.nodes)==1,'same original single direct leaf instancer '+group)
   old_objects={x.inputs['Object'].default_value.name_full for x in mods[0].node_group.nodes if x.bl_idname=='GeometryNodeObjectInfo' and x.inputs['Object'].default_value}
   new_objects={x.inputs['Object'].default_value.name_full for x in graph.nodes if x.bl_idname=='GeometryNodeObjectInfo' and x.inputs['Object'].default_value}
   need(len(new_objects)==1 and new_objects<=old_objects,'same real old donor, not replacement geometry '+group)
   leaf_transfer[group]={'rows':len(m.vertices),'allThirtyFieldsExact':True,'actualNewGraph':graph.name_full,'actualOriginalGraphRetainedDisabled':mods[0].node_group.name_full,'actualOriginalDonorNames':sorted(new_objects),'fieldHashes':hashes}
  need(sum(x['rows'] for x in leaf_transfer.values())==14870,'actual 14870 source direct leaf rows')
 detached_transfer={}
 if a.stage in ('root-detached-transfer','four-sector-detached-transfer'):
  need(a.species=='copper-beech','same original detached petiole only Copper')
  exp=P.parent/a.species/'revision-c2-10-2-exact-c29-local-transfer-patch/src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json'
  need(H(exp)=='fb7aebb8572c75c4141ab8b999b81ff33d01643865e987ba05d3457feebb4483','actual original detached source expectations')
  fixture=P/'COPPER-DETACHED-FIELD-REPLAY.json';need(H(fixture)=='cf4090072e5dbd50532954c7c8f343147b595188b96529996ad26f694eb0385b','fresh native detached field replay')
  wanted=read_json(exp)['actualSourceAndRealExistingBladeReleaseFields'];inputs=read_json(fixture)['actualAllFieldFixtures'];models=au['model']['actualExactDetachedPetioleTransfers']
  need(set(wanted)==set(inputs)==set(models),'exact five original detached actor source groups')
  for g,e in sorted(inputs.items()):
   o=bpy.data.objects['Attachment cloud • '+g];m=o.data;v=wanted[g]
   hashes={c['name']:h(attr(m,c['name'],c['columnCount'])) for c in e['actualColumns']}
   need(len(m.vertices)==e['actualOriginalDetachedRepresentativeCount'] and len(hashes)==22 and hashes==v['actualExactNativeSourceClockFieldHashes'],'actual complete original detached field table '+g)
   mods=list(o.modifiers);need(len(mods)==2 and not mods[0].show_render and not mods[0].show_viewport and mods[1].show_render and mods[1].show_viewport,'actual retained original graph and one active physical graph')
   graph=mods[1].node_group;need(graph.name_full==models[g]['actualNativeNewPhysicalGraph'] and sum(n.bl_idname=='GeometryNodeInstanceOnPoints' for n in graph.nodes)==10,'original 10 individual blade variants, not whole spray clone')
   parent=e['actualOriginalParentAnnualGroup'];source=au['model']['actualPersistentAnnualSprayWood'][parent];po=bpy.data.objects['Attachment cloud • '+parent];need(len(po.modifiers)==1 and po.modifiers[0].show_render and po.modifiers[0].show_viewport,'same original annual attached leaf/wood group')
   nodes=po.modifiers[0].node_group.nodes;pv=[];names=[]
   for j,(r,w) in enumerate(zip(source['individualBlades'],e['actualExactActualNativeLocalDonorShapeHashes'])):
    d0=bpy.data.objects[r['object']];k=d0.data.shape_keys.key_blocks;need(len(d0.data.vertices)==78 and len(d0.data.polygons)==60 and len(k)==2 and h(co(k[0].data,78))==w['basis'] and h(co(k[1].data,78))==w['alternate'],'actual local single-blade donor basis/fold')
    infos=[n for n in nodes if n.bl_idname=='GeometryNodeObjectInfo' and n.inputs['Object'].default_value==d0];need(len(infos)==1,'actual original annual single donor graph')
    inst=[n for n in nodes if n.bl_idname=='GeometryNodeInstanceOnPoints' and n.inputs['Instance'].is_linked and n.inputs['Instance'].links[0].from_node==infos[0]];need(len(inst)==1,'actual annual instancer identity')
    at=inst[0].inputs['Points'].links[0].from_node;need(at.bl_idname=='GeometryNodeSetPosition' and at.inputs['Offset'].is_linked,'original actual leaf node support field')
    rv=at.inputs['Offset'].links[0].from_node;need(rv.bl_idname=='ShaderNodeVectorRotate' and rv.rotation_type=='EULER_XYZ' and rv.inputs['Vector'].is_linked,'actual same physical petiole attitude')
    mul=rv.inputs['Vector'].links[0].from_node;need(mul.bl_idname=='ShaderNodeVectorMath' and mul.operation=='SCALE' and not mul.inputs[0].is_linked,'actual old node local pivot')
    pv.append(list(mul.inputs[0].default_value));names.append(d0.name_full)
   need(len(names)==10 and h(pv)==e['actualExactActualNativeDonorPivotsSHA256'],'actual original 10 linked physical pivot nodes')
   new_names={n.inputs['Object'].default_value.name_full for n in graph.nodes if n.bl_idname=='GeometryNodeObjectInfo' and n.inputs['Object'].default_value}
   need(new_names==set(names),'actual new detached graph uses same original true single donors')
   detached_transfer[g]={'rows':len(m.vertices),'actualFields':hashes,'actualNewPhysicalGraph':graph.name_full,'actualOriginalGraphRetainedDisabled':mods[0].node_group.name_full,'actualExactOriginalTenDonorsAndLinkedPivots':True}
  need(sum(x['rows'] for x in detached_transfer.values())==11988,'actual original 11988 detached source rows')
 # Exact source old/new proof is independent of the author receipt.
 # No optical or evaluated-contact claim: the original native shape keys,
 # source seat data, calendar and persistent twig fields were actually read.
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha,'source changed during read')
 receipt={'species':a.species,'stage':a.stage,'actualNativeLoaded':True,'nativeRendered':False,'sourceUnchanged':True,'actualSceneSHA256':a.master_sha,'actualNewAuthorSHA256':a.author_sha,'actualSceneBytes':a.master.stat().st_size,'wood':source,'actualWoodPolygons':len(wood.data.polygons),'actualStationGroups':points,'actualStationCount':sum(x['vertices'] for x in points.values()),'actualRootGroundMeshCoordinateSHA256':soil,'actualGroundMeshVertexCount':len(ground.data.vertices),'actualPersistentAnnualTwigFields':leaf_support,'actualDirectLeafTransferGraphReadback':leaf_transfer,'actualDetachedTransferGraphReadback':detached_transfer,'actualPrimaryAdaptiveSourceReadback':primary,'actualEditableObjects':len(bpy.data.objects),'actualEditableMeshes':len(bpy.data.meshes),'actualMaterials':len(bpy.data.materials),'actualCameraNames':[x.name for x in sc.objects if x.type=='CAMERA'],'actualTimeline':[sc.frame_start,sc.frame_end,sc.render.fps],'wallSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'historicalSceneBytesRecovered':False,'actualNativeRootContactAndOpticalAcceptancePending':True}
 need(not a.report.exists(),'fresh report only');a.report.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 print('RECONSTRUCTED_STOCK',json.dumps({'species':a.species,'stage':a.stage,'wood_keys':len(source['dates']),'organ_groups':len(points),'actualStationCount':receipt['actualStationCount'],'actualRootGroundMeshCoordinateSHA256':soil,'receipt_sha256':H(a.report)}),flush=True)
if __name__=='__main__':main()
