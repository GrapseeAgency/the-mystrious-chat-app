#!/usr/bin/env python3
"""Distinct composable actual C2.9 native scene author.

Do not regenerate any old wood, old plant source or habitat. Reopen the
exact independently stock-passed existing native master, add all proven
complete original detached source fields and attach exact current native
transfer graphs only to five existing source representatives. Historical
old graphs remain editable but disabled. Save one fresh native candidate.
"""
from pathlib import Path
import argparse,hashlib,json,resource,sys,time
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'copper-beech'
Q=S/'revision-c2-10-2-exact-c29-local-transfer-patch/src'
sys.path.insert(0,str(S/'revision-c2-9-persistent-spray-wood-node-leaves/src'));sys.path.insert(0,str(Q))
from exact_detached_native_graph import NG
from parent_scene_source_inventory import snapshot,verify
from detached_petiole_transfer import PAIR
def H(p):
 assert p.is_file() and not p.is_symlink()
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def f32(x):return np.asarray(x,dtype='<f4')
def h(x):return hashlib.sha256(f32(x).tobytes()).hexdigest()
def field(m,k,ty='FLOAT'):
 v=m.attributes[k];assert v.domain=='POINT' and v.data_type==ty and len(v.data)==len(m.vertices)
 x=np.empty((len(v.data),3) if ty=='FLOAT_VECTOR' else len(v.data),dtype='<f4');v.data.foreach_get('vector' if ty=='FLOAT_VECTOR' else 'value',x.ravel());return x
def coords(v,n):
 x=np.empty(n*3,dtype='<f4');v.foreach_get('co',x);return x.reshape(n,3)
def stored(o,hashes):
 m=o.data;n=len(m.vertices);d=sorted(map(int,hashes));k=m.shape_keys
 if len(set(hashes.values()))==1:
  assert k is None and h(coords(m.vertices,n))==hashes[str(d[0])]
  return
 assert k and len(k.key_blocks)==len(d) and k.animation_data and k.animation_data.action
 for j,f in enumerate(d):
  q=k.key_blocks[j];assert h(coords(q.data,n))==hashes[str(f)]
  if j:
   fc=[x for x in k.animation_data.action.fcurves if x.data_path==q.path_from_id('value')]
   w=[(d[j-1],0.),(f,1.)]+([(d[j+1],0.)] if j+1<len(d) else [])
   assert len(fc)==1 and [(float(x.co.x),float(x.co.y)) for x in fc[0].keyframe_points]==w and all(x.interpolation=='LINEAR' for x in fc[0].keyframe_points)
def donor_geometry(group,auth,expect):
 o=bpy.data.objects['Attachment cloud • '+group];assert len(o.modifiers)==1 and o.modifiers[0].show_render and o.modifiers[0].show_viewport
 p=auth['model']['actualPersistentAnnualSprayWood'][group];nodes=o.modifiers[0].node_group.nodes;pv=[];singles=[]
 for j,(q,x) in enumerate(zip(p['individualBlades'],expect['actualExactActualNativeLocalDonorShapeHashes'])):
  d=bpy.data.objects[q['object']];assert len(d.data.vertices)==78 and len(d.data.polygons)==60 and len(d.data.shape_keys.key_blocks)==2
  k=d.data.shape_keys.key_blocks;assert h(coords(k[0].data,78))==x['basis'] and h(coords(k[1].data,78))==x['alternate']
  info=[v for v in nodes if v.bl_idname=='GeometryNodeObjectInfo' and v.inputs['Object'].default_value==d];assert len(info)==1
  inst=[v for v in nodes if v.bl_idname=='GeometryNodeInstanceOnPoints' and v.inputs['Instance'].is_linked and v.inputs['Instance'].links[0].from_node==info[0]];assert len(inst)==1
  at=inst[0].inputs['Points'].links[0].from_node;assert at.bl_idname=='GeometryNodeSetPosition' and at.inputs['Offset'].is_linked
  rv=at.inputs['Offset'].links[0].from_node;assert rv.bl_idname=='ShaderNodeVectorRotate' and rv.rotation_type=='EULER_XYZ' and rv.inputs['Vector'].is_linked
  mul=rv.inputs['Vector'].links[0].from_node;assert mul.bl_idname=='ShaderNodeVectorMath' and mul.operation=='SCALE' and not mul.inputs[0].is_linked
  pv.append(list(mul.inputs[0].default_value));singles.append(d)
 assert len(singles)==10 and h(pv)==expect['actualExactActualNativeDonorPivotsSHA256']
 return {'singles':singles,'group':1 if group=='young spray' else int(group[-1]),'kind':'nursery spray' if group=='young spray' else 'spray'}
def status(stage,**kw):print('RARE_TREE_V1 '+json.dumps({'stage':stage,**kw},sort_keys=True),flush=True)
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for name in ('out','report','master','author','stock','fixture'):p.add_argument('--'+name,type=Path,required=True)
 for name in ('master-sha','author-sha','stock-sha','fixture-sha'):p.add_argument('--'+name,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 PARENT,PARENT_AUTHOR,PARENT_STOCK,INPUT_SHA,AUTHOR_SHA,STOCK_SHA=a.master,a.author,a.stock,a.master_sha,a.author_sha,a.stock_sha
 assert bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==PARENT and H(PARENT)==INPUT_SHA and H(PARENT_AUTHOR)==AUTHOR_SHA and H(PARENT_STOCK)==STOCK_SHA and H(a.fixture)==a.fixture_sha
 assert all(not x.exists() and not x.is_symlink() and x.parent.resolve().is_relative_to(S) for x in (a.out,a.report))
 auth=J(PARENT_AUTHOR);parent=J(PARENT_STOCK);assert parent['actualNativeLoaded'] and not parent['nativeRendered'] and parent['sourceUnchanged'] and parent['actualSceneSHA256']==INPUT_SHA and parent['actualNewAuthorSHA256']==AUTHOR_SHA and parent['stage'] in ('root-refined','four-sector')
 sc=bpy.context.scene;assert sc.frame_current==1 and sc.frame_start==1 and sc.frame_end==672 and sc.camera.name=='Main lifecycle portrait' and not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images)
 exfile=Q/'ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json';assert H(exfile)=='fb7aebb8572c75c4141ab8b999b81ff33d01643865e987ba05d3457feebb4483';X=J(exfile)
 fixture=J(a.fixture)
 assert fixture['actualAllSourceFieldHashesMatched'] and fixture['actualAllOriginalDetachedRepresentativeRows']==11988 and set(fixture['actualAllFieldFixtures'])==set(PAIR)
 if parent['stage']=='root-refined':assert fixture['actualFreshNativeSHA256']==INPUT_SHA and fixture['actualFreshNativeStockSHA256']==STOCK_SHA
 else:assert auth['actualFreshFourSectorNativeSource']['actualFreshCurrentRootParentSHA256']==fixture['actualFreshNativeSHA256'] and auth['actualFreshFourSectorNativeSource']['actualFreshCurrentRootStockSHA256']==fixture['actualFreshNativeStockSHA256'] and auth['actualFreshFourSectorNativeSource']['actualAllOtherEditableSourceFieldsExact']
 # Native terrain and wind control are the exact already stock-passed source.
 actual_terrain=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'].data
 terrain=X['actualOriginalTrueNativeTerrainMeshSource'];assert h(coords(actual_terrain.vertices,len(actual_terrain.vertices)))==terrain['actualNativeOriginalTerrainVerticesSHA256']
 assert hashlib.sha256(np.asarray([j for p in actual_terrain.polygons for j in p.vertices],dtype='<i4').tobytes()).hexdigest()==terrain['actualNativeOriginalTerrainCornerVerticesSHA256']
 assert hashlib.sha256(np.r_[0,np.cumsum([len(p.vertices) for p in actual_terrain.polygons])].astype('<i4').tobytes()).hexdigest()==terrain['actualNativeOriginalTerrainFaceOffsetsSHA256']
 ref=bpy.data.objects['Measured distal wind reference points'];stored(ref,fixture['actualOriginalWindControlPoseHashes'])
 before=snapshot();status('exact_existing_native_source_inventory_ready',elapsedSeconds=round(time.monotonic()-start,3),originalMeshes=len(before['meshes']),originalObjects=len(before['objects']),originalNodeGraphs=len(before['nodes']))
 changed={};proof={}
 for group,parent_group in sorted(PAIR.items()):
  e=fixture['actualAllFieldFixtures'][group];x=X['actualSourceAndRealExistingBladeReleaseFields'][group];assert e['actualOriginalParentAnnualGroup']==parent_group
  o=bpy.data.objects['Attachment cloud • '+group];m=o.data;assert len(m.vertices)==e['actualOriginalDetachedRepresentativeCount'] and len(o.modifiers)==1 and o.modifiers[0].show_viewport and o.modifiers[0].show_render
  assert all(h(field(m,k))==v for k,v in e['actualOriginalNativeScalarFieldHashes'].items())
  stored(o,e['actualOriginalNativeDetachedPoseHashesByDate'])
  assert h(field(m,'Actual leader release attachment','FLOAT_VECTOR'))==e['actualOriginalNativeDetachedHistoricalFrozenSourceAnchorSHA256'] and h(field(m,'Drift and true grade','FLOAT_VECTOR'))==e['actualOriginalNativeDetachedHistoricalGradeSHA256']
  po=bpy.data.objects['Attachment cloud • '+parent_group];pm=po.data
  assert all(h(field(pm,k))==v for k,v in e['actualExactOriginalPairedAnnualScalarFieldHashes'].items()) and h(field(pm,'Station attitude','FLOAT_VECTOR'))==e['actualExactOriginalPairedAnnualStationAttitudeSHA256']
  stored(po,e['actualExactOriginalPairedAnnualPoseHashesByDate']);transfer=donor_geometry(parent_group,auth,e)
  f=a.fixture.parent/e['actualFixtureSourcePath'];assert f.parent==a.fixture.parent/'field-fixtures' and H(f)==e['actualFixtureSourceSHA256'] and f.stat().st_size==e['actualFixtureSourceBytes']
  table=np.loadtxt(f,dtype='<f4',delimiter=',',ndmin=2);assert table.shape[0]==len(m.vertices) and h(table)==e['actualFullFloat32TableSHA256']
  added=[];readback={}
  for v in e['actualColumns']:
   name=v['name'];i=v['firstColumn'];c=v['columnCount'];z=table[:,i:i+c]
   assert name not in m.attributes and c in (1,3) and h(z)==v['nativeFloat32BytesSHA256']==x['actualExactNativeSourceClockFieldHashes'][name]
   attr=m.attributes.new(name,v['type'],'POINT');attr.data.foreach_set('vector' if c==3 else 'value',z.ravel());readback[name]=h(field(m,name,v['type']));assert readback[name]==v['nativeFloat32BytesSHA256'];added.append(name)
  assert readback==x['actualExactNativeSourceClockFieldHashes'] and len(added)==22
  old=o.modifiers[0];old.show_render=False;old.show_viewport=False
  ng=NG('C2102 exact existing detached transfer • '+group);ng.actual_detached_transfer(o,transfer)
  new=o.modifiers[-1];assert new.node_group==ng.t and new.show_render and new.show_viewport and len(o.modifiers)==2 and not old.show_render and not old.show_viewport
  assert sum(v.bl_idname=='GeometryNodeInstanceOnPoints' for v in ng.t.nodes)==10
  changed['mesh:'+m.name_full]=added;changed['object:'+o.name_full]=True
  proof[group]={**x,'actualNativeExactAllStoredTransferFieldsReadbackSHA256':readback,'actualOriginalLegacyDetachedGraphPreservedDisabled':True,'actualNativeNewPhysicalGraph':ng.t.name_full,'actualIndependentExactSourceEnvelopeProof':{k:v for k,v in x['physicalRealGroundSourceVertexEnvelope'].items() if k!='allPerRowMeasuredContactClearanceFloat32'}}
  status('exact_existing_detached_source_graph_ready',group=group,rows=len(m.vertices),fields=len(added),elapsedSeconds=round(time.monotonic()-start,3))
 assert sum(x['originalDetachedRepresentativeRows'] for x in proof.values())==11988 and len(changed)==10
 inventory=verify(before,changed);status('all_untouched_native_parent_source_inventory_verified',elapsedSeconds=round(time.monotonic()-start,3),**inventory)
 # Source report inherits exact actual parent source construction record,
 # but current added fields have been read directly from native scene.
 model=auth['model'];model['actualExactDetachedPetioleTransfers']=proof;model['actualExactNativeC29DetachedDonorSourceBinding']={'actualPriorIndependentlyPassedNativeStockSHA256':STOCK_SHA,'actualExactOldNeutralNativeSourceSHA256':fixture['actualDecodedLocalNativeRawSHA256'],'actualPreviouslyFailedC210BindingDiagnosisSHA256':X['actualFailedC210SourceBindingDiagnosisSHA256'],'allExactNativeParentStationAttitudesAndNodePivotsVerified':True,'allExactNativeParentOriginalSingleDonorBasisAndAlternateVerified':True,'actualNewSourceVerifiedChangedSelectedRows':X['actualOriginalSourceDetachedRepresentativesTotals']['actualPreciseParentDonorAffectedRowsRechecked']}
 model['actualComposableExactParentSceneNativePatch']={**inventory,'actualExactInputCompactSHA256':INPUT_SHA,'actualExactOriginalParentNativeAuthorSHA256':AUTHOR_SHA,'actualExactOriginalParentIndependentStockSHA256':STOCK_SHA,'actualCompleteCurrentTransferFixturesSHA256':H(a.fixture),'actualOriginalSceneRegenerationAvoided':True,'actualNewOriginalPhysicalRepresentativeGraphCount':len(proof),'actualNewOriginalRepresentativeRows':11988,'actualOriginalSceneSavedFileUnaffected':True}
 sc['selective autumn blade abscission']='Exact original annual sprays and mutually exclusive leaf loss. Same old detached representative at actual original petiole, exact source donor/flight/contact; original old graph is retained disabled.'
 sc['real existing detached leaf transfer']='Same 11,988 original representative rows, all exact independently measured field values. No rebuilt tree or substituted donor. Original old field storage and original legacy graph retained.'
 sc['exact existing source local transfer']='Additive original C2.9 stock-passed scene; original source geometry, clock, cameras, root, habitat, materials and all other graph inventory verified unchanged.'
 assert H(PARENT)==INPUT_SHA and H(PARENT_AUTHOR)==AUTHOR_SHA and H(PARENT_STOCK)==STOCK_SHA
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 assert H(PARENT)==INPUT_SHA
 sha=H(a.out);r={**auth,'sourceRig':'Fresh Copper root reconstruction with complete original actual native detached transfer fields and physical graphs; all previous historical native bytes distinct','model':model,'nativeSceneSHA256':sha,'nativeSceneBytes':a.out.stat().st_size,'runtimeSeconds':round(time.monotonic()-start,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0,'note':'Actual composable native author save and all original scene source inventory readback; independent new native stock and visual acceptance still pending.'}
 with a.report.open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write(chr(10))
 status('saved_actual_local_native_patch',elapsedSeconds=round(time.monotonic()-start,3),sceneSHA256=sha,bytes=a.out.stat().st_size)
if __name__=='__main__':main()
