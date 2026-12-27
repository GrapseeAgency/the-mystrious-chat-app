#!/usr/bin/env python3
"""Distinct practical Redbud actual C3.10 source implementation.
Exact old C3.9 independently stock-passed native scene; only ten existing
direct leaf actors' complete physical source fields and active graphs.
All other actual source scene, original roots/wood/donors/cameras unchanged."""
from pathlib import Path
import argparse,hashlib,json,resource,sys,time
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
Q=ROOT/'rising-sun-redbud/revision-c3-10-l-exact-c39-local-leaf-transfer/src'
S=ROOT/'rising-sun-redbud'
# Actual first native attempt failed importing the immutable leaf-mass
# source because it lives in the sibling root-crest source directory.
# Keep the exact pre-existing module; verify its byte pin before import.
ROOT_CREST=S/'revision-c3-10-1-aperture-root-crest/src'
LC=ROOT_CREST/'leaf_mass_contact.py'
assert LC.is_file() and not LC.is_symlink() and hashlib.sha256(LC.read_bytes()).hexdigest()=='ed3a17e77c81ed09ba1a09b39c64e1cf2197d7e03cc78ac8594af36ef39f770a'
sys.path.insert(0,str(ROOT_CREST));sys.path.insert(0,str(Q));from exact_preserved_leaf_native_graph import NG
from parent_scene_source_inventory import snapshot,verify
def H(p):
 assert p.is_file() and not p.is_symlink()
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def h(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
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
   fc=[x for x in k.animation_data.action.fcurves if x.data_path==q.path_from_id('value')];w=[(d[j-1],0.),(f,1.)]+([(d[j+1],0.)] if j+1<len(d) else [])
   assert len(fc)==1 and [(float(x.co.x),float(x.co.y)) for x in fc[0].keyframe_points]==w and all(x.interpolation=='LINEAR' for x in fc[0].keyframe_points)
def donor(proto,x):
 m=proto.data;ks=m.shape_keys;assert len(m.vertices)==290 and len(m.polygons)==254 and ks and len(ks.key_blocks)==2
 k0,k1=ks.key_blocks;assert h(coords(k0.data,290))==x['actualOldExactOriginalDonorBasisSHA256'] and h(coords(k1.data,290))==x['actualOldExactOriginalDonorFoldedSHA256']
 fc=[c for c in ks.animation_data.action.fcurves if c.data_path==k1.path_from_id('value')];assert len(fc)==1
 arr=np.asarray([[k.handle_left[:],k.co[:],k.handle_right[:]] for k in fc[0].keyframe_points],dtype='<f4');assert np.array_equal(arr,np.asarray(x['actualParentNativeFoldBezierCoords'],dtype='<f4')[:,:,:2])
def status(stage,**kw):print('RARE_TREE_V1 '+json.dumps({'stage':stage,**kw},sort_keys=True),flush=True)
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for name in ('out','report','master','author','stock','fixture'):p.add_argument('--'+name,type=Path,required=True)
 for name in ('master-sha','author-sha','stock-sha','fixture-sha'):p.add_argument('--'+name,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 INPUT,AUTHOR,STOCK,INPUT_SHA,AUTHOR_SHA,STOCK_SHA=a.master,a.author,a.stock,a.master_sha,a.author_sha,a.stock_sha
 assert bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==INPUT and H(INPUT)==INPUT_SHA and H(AUTHOR)==AUTHOR_SHA and H(STOCK)==STOCK_SHA and H(a.fixture)==a.fixture_sha
 assert all(not x.exists() and not x.is_symlink() and x.parent.resolve().is_relative_to(S) for x in (a.out,a.report))
 auth=J(AUTHOR);parent=J(STOCK);assert parent['actualNativeLoaded'] and parent['sourceUnchanged'] and not parent['nativeRendered'] and parent['actualSceneSHA256']==INPUT_SHA and parent['actualNewAuthorSHA256']==AUTHOR_SHA and parent['stage']=='root-refined'
 sc=bpy.context.scene;assert sc.frame_current==1 and sc.frame_start==1 and sc.frame_end==672 and sc.camera.name=='Main lifecycle portrait' and not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images)
 expect=S/'revision-c3-10-actual-leaf-flight-and-soil/src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json';assert H(expect)=='4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3';X=J(expect)
 fixture=J(a.fixture);assert fixture['all14870OriginalDirectLeafActorFieldsRecreated'] and fixture['actualFreshNativeSHA256']==INPUT_SHA and fixture['actualCurrentNativeStockSHA256']==STOCK_SHA and not fixture['nativeStarted'] and set(fixture['actualLocalNumericTables'])==set(X['actualAllOriginalDirectLeafSourceActorTransfers'])
 # Exact actual current original habitat and plant source remain present.
 soil=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'].data;v=X['actualOriginalTrueNativeTerrainSource'];assert h(coords(soil.vertices,len(soil.vertices)))==v['actualOriginalNativeSoilPositionsSHA256']
 assert hashlib.sha256(np.asarray([i for p in soil.polygons for i in p.vertices],dtype='<i4').tobytes()).hexdigest()==v['actualOriginalNativeSoilCornerVertexSHA256'] and hashlib.sha256(np.r_[0,np.cumsum([len(p.vertices) for p in soil.polygons])].astype('<i4').tobytes()).hexdigest()==v['actualOriginalNativeSoilFaceOffsetSHA256']
 before=snapshot();status('exact_original_native_scene_inventory_ready',elapsedSeconds=round(time.monotonic()-start,3),meshes=len(before['meshes']),objects=len(before['objects']),nodeGraphs=len(before['nodes']))
 info={v['group']:v for v in auth['organAssets']};changed={};reports={}
 for group,e in sorted(fixture['actualLocalNumericTables'].items()):
  x=X['actualAllOriginalDirectLeafSourceActorTransfers'][group];actor=bpy.data.objects['Attachment cloud • '+group];m=actor.data
  assert len(m.vertices)==e['actualOriginalDirectLeafRows']==x['actualOriginalSameDirectLeafActorRows'] and len(actor.modifiers)==1 and actor.modifiers[0].show_viewport and actor.modifiers[0].show_render
  assert all(h(field(m,k))==v for k,v in e['actualOriginalNativeScalarFieldHashes'].items());stored(actor,e['actualOriginalNativePointPoseHashesByDate'])
  assert h(field(m,'Actual release attachment','FLOAT_VECTOR'))==e['actualOriginalNativeHistoricalFrozenAnchorSHA256'] and h(field(m,'Drift and true grade','FLOAT_VECTOR'))==e['actualOriginalNativeHistoricalGradeSHA256'] and h(field(m,'Natural ground resting attitude','FLOAT_VECTOR'))==e['actualOriginalNativeRestEulerSHA256'] and h(field(m,'Station attitude','FLOAT_VECTOR'))==e['actualOriginalNativeStationEulerSHA256']
  proto=bpy.data.objects[info[group]['prototype']];donor(proto,x)
  old=actor.modifiers[0];old_nodes=old.node_group.nodes;infos=[q for q in old_nodes if q.bl_idname=='GeometryNodeObjectInfo'];assert any(q.inputs['Object'].default_value==proto for q in infos)
  p=a.fixture.parent/e['actualFixtureSourcePath'];assert p.parent==a.fixture.parent/'field-fixtures' and H(p)==e['actualFixtureSourceSHA256'] and p.stat().st_size==e['actualFixtureSourceBytes'];table=np.loadtxt(p,dtype='<f4',delimiter=',',ndmin=2);assert len(table)==len(m.vertices) and h(table)==e['actualFullFloat32TableSHA256']
  added=[];readback={}
  for col in e['actualColumns']:
   name=col['name'];i=col['firstColumn'];c=col['columnCount'];z=table[:,i:i+c]
   assert name not in m.attributes and c in (1,3) and h(z)==col['nativeFloat32BytesSHA256']==x['actualSourceFieldsSHA256'][name]
   at=m.attributes.new(name,col['type'],'POINT');at.data.foreach_set('vector' if c==3 else 'value',z.ravel());readback[name]=h(field(m,name,col['type']));assert readback[name]==col['nativeFloat32BytesSHA256'];added.append(name)
  assert readback==x['actualSourceFieldsSHA256'] and len(added)==30
  old.show_render=False;old.show_viewport=False
  ng=NG('C310L exact same original direct leaf flight • '+group);ng.perform_preserved_leaf_flight(actor,proto)
  new=actor.modifiers[-1];assert len(actor.modifiers)==2 and new.node_group==ng.t and new.show_viewport and new.show_render and not old.show_viewport and not old.show_render
  assert sum(q.bl_idname=='GeometryNodeInstanceOnPoints' for q in ng.t.nodes)==1
  changed['mesh:'+m.name_full]=added;changed['object:'+actor.name_full]=True
  reports[group]={**x,'actualNativeExactAllStoredTransferFieldsReadbackSHA256':readback,'actualOriginalLegacyDirectLeafGraphPreservedDisabled':True,'actualNativeNewPhysicalGraph':ng.t.name_full,'actualIndependentPriorSourceSoilContactProof':{k:v for k,v in x['actualSoilSourceFoldAndSettleContact'].items() if k!='actualPerRowContactClearanceFloat32'}}
  status('exact_original_leaf_physical_transfer_graph_ready',group=group,originalRows=len(m.vertices),fields=len(added),elapsedSeconds=round(time.monotonic()-start,3))
 assert sum(v['actualOriginalSameDirectLeafActorRows'] for v in reports.values())==14870 and len(changed)==20
 inventory=verify(before,changed);assert inventory['actualTenOriginalSourceRepresentativeVisualGraphsOnlyReplaced'];status('all_original_native_source_inventory_verified',elapsedSeconds=round(time.monotonic()-start,3),**inventory)
 model=auth['model'];model['actualDirectLeafReleaseMassAndSoilContinuity']=reports;model['actualComposableExactParentSceneNativePatch']={**inventory,'actualExactInputCompactSHA256':INPUT_SHA,'actualExactOriginalParentNativeAuthorSHA256':AUTHOR_SHA,'actualExactOriginalParentIndependentStockSHA256':STOCK_SHA,'actualCompleteCurrentTransferFixturesSHA256':H(a.fixture),'actualOriginalSceneRegenerationAvoided':True,'actualNewOriginalPhysicalLeafGraphCount':len(reports),'actualNewOriginalDirectLeafRows':14870,'actualOriginalSceneSavedFileUnaffected':True}
 sc['direct original leaf mass contact']='Same original direct leaf through its attached life, physical release, frozen visible blade size and true local grade. All exact existing native actor fields/donor anatomy retained; original old graph remains disabled.'
 sc['exact existing source local transfer']='Fresh actual exact root-refined native reconstruction with direct-leaf source physics. All historical current native binary bytes are distinct; no old tree/habitat/camera/root redraw.'
 assert H(INPUT)==INPUT_SHA and H(AUTHOR)==AUTHOR_SHA and H(STOCK)==STOCK_SHA
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True);assert H(INPUT)==INPUT_SHA
 sha=H(a.out);report={**auth,'model':model,'sourceRig':'Fresh independently reopened root-refined native reconstruction with complete original C3.10 same-source direct leaf field and active graph composition; historical native bytes not restored','nativeSceneSHA256':sha,'nativeSceneBytes':a.out.stat().st_size,'runtimeSeconds':round(time.monotonic()-start,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0,'note':'Actual native fresh root-refined direct-leaf composition, original source inventory readback; historical bytes not restored. Independent new stock and optical acceptance pending.'}
 with a.report.open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write(chr(10))
 status('saved_exact_native_composable_redbud_leaf_source',elapsedSeconds=round(time.monotonic()-start,3),sceneSHA256=sha,bytes=a.out.stat().st_size)
if __name__=='__main__':main()
