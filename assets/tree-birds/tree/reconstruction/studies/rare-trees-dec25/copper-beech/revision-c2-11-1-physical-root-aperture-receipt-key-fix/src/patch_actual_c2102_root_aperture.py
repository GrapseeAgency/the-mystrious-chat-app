#!/usr/bin/env python3
"""Distinct local native root-material refinement of exact C2.10.2 parent.
Original full current native scene, same actor/donor, ground, camera,
motion, source dates and all 220,564 outside local root vertices exact.
Only source-proven 708 local root01/03/04 physical material positions.
"""
from pathlib import Path
import argparse,hashlib,json,resource,sys,time,copy
import numpy as np
import bpy
Q=Path(__file__).resolve().parent;D=Q.parent;B=D.parent
P=B/'revision-c2-10-2-exact-c29-local-transfer-patch'
STEM='Copper-Beech-Cambial-Rootplate-C2-10-2-Exact-C29-Local-Transfer-Patch'
INPUT=P/'compressed-portable-v1'/(STEM+'.portable.blend')
INPUT_SHA='b305bafb1d6052acca3a32419475aa42fe94a4e44a7185377c10f7b752feb020'
AUTHOR=P/'deliver'/(STEM+'.author.json');AUTHOR_SHA='3c03b237398b58521b9089b7b7f6ca6aded47fa29fedf5aa71a7f58b97bcd4a8'
STOCK=P/'proof-native-local-transfer-patch-v10'/(STEM+'.compact.inspect.json');STOCK_SHA='25742cfb6192134716fa708be34856aa12cdf16d93313878f533c18a76a87e4b'
sys.path.insert(0,str(Q));from parent_scene_source_inventory import snapshot,verify,jhash
def H(p):
 assert p.is_file() and not p.is_symlink()
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def f(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def coords(k,n):
 v=np.empty(n*3,dtype='<f4');k.data.foreach_get('co',v);return v.reshape(n,3)
def status(stage,**kw):print('RARE_TREE_V1 '+json.dumps({'stage':stage,**kw},sort_keys=True),flush=True)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=('BOUNDED_EXACT_C2102_LOCAL_PHYSICAL_ROOT_AUTHOR_ONLY',),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 assert D.name=='revision-c2-11-1-physical-root-aperture-receipt-key-fix' and bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==INPUT and H(INPUT)==INPUT_SHA and H(AUTHOR)==AUTHOR_SHA and H(STOCK)==STOCK_SHA
 assert all(q.parent==D/'deliver' and not q.exists() and not q.is_symlink() for q in (a.out,a.report))
 s=J(STOCK);assert s['nativeLoaded'] and s['sourceUnchanged'] and not s['nativeRendered'] and s['actualAllNewSourceTransferClockFieldsAndExactRealNativeDonorGraphs'] and s['actualOldOriginalWoodStoredDeck']['actualStoredCoordinateHashesExact']
 policy=J(Q/'PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json')
 assert policy['actualExactCurrentNativeParentStockSHA256']==STOCK_SHA and policy['actualAllActualSourceNewUnintendedContactSampleCount']==0 and policy['actualAllOutsidePhysicalRootSourceRowsPreserved'] and not policy['nativeStarted']
 # Current normalized scene clock and camera are inherited intact.
 sc=bpy.context.scene;assert sc.camera.name=='Main lifecycle portrait' and sc.frame_start==1 and sc.frame_end==672 and sc.render.fps==24 and sc.frame_current==1 and not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images)
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;ks=m.shape_keys;N=policy['actualNativeSourceOriginalWoodPointCount'];dates=policy['actualOriginalDates'];idx=np.asarray(policy['actualSourceLocalOriginalVertexIndices'],int)
 assert N==221272 and len(m.vertices)==N and len(ks.key_blocks)==len(dates)==23 and len(idx)==708 and len(set(idx))==len(idx) and len(m.polygons)>0
 fi=Q/'ROOT-LOCAL-EXACT-PHYSICAL-COORDINATES.csv';assert H(fi)==policy['actualSparseLocalSourceCSVSHA256'];v=np.loadtxt(fi,dtype='<f4',delimiter=',',ndmin=2)
 assert v.shape==(23,708*3) and f(v)==policy['actualSparseSourceFloat32CoordinateSHA256'];v=v.reshape(23,708,3)
 terrain=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'].data;x=np.empty(len(terrain.vertices)*3,dtype='<f4');terrain.vertices.foreach_get('co',x);assert f(x)==policy['actualExactPriorNativeTerrainVerticesSHA256']
 orig=snapshot();orig_sha=jhash(orig);expected=copy.deepcopy(orig);oldkeys=orig['meshes'][m.name_full]['shape_keys']['blocks'];exp_keys=expected['meshes'][m.name_full]['shape_keys']['blocks']
 status('exact_existing_native_root_parent_inventory_ready',elapsedSeconds=round(time.monotonic()-t,3),nativeOriginalObjects=len(orig['objects']),nativeOriginalMeshes=len(orig['meshes']))
 outside=np.ones(N,bool);outside[idx]=False;newhash={};count=0;row_witness=[]
 for j,frame in enumerate(dates):
  k=ks.key_blocks[j];old=coords(k,N);assert f(old)==oldkeys[j]['coordinates']==policy['actualOriginalNativeWoodSourceSHA256ByDate'][str(frame)]
  new=old.copy();new[idx]=v[j];expected_hash=policy['actualNewFullSourceGeometrySHA256ByDate'][str(frame)]
  assert f(new)==expected_hash and np.array_equal(new[outside],old[outside])
  changed=int(np.count_nonzero(np.any(new!=old,axis=1)))
  if changed:
   assert j>0 and frame>1;k.data.foreach_set('co',new.ravel());assert f(coords(k,N))==expected_hash
  else:assert f(old)==expected_hash
  exp_keys[j]['coordinates']=expected_hash;newhash[str(frame)]=expected_hash;count+=changed
  row_witness.append({'actualOriginalSourceFrame':frame,'actualOriginalSourceShapeKeySHA256':f(old),'actualNewNativeShapeKeySHA256':expected_hash,'actualChangedOriginalLocalVertexCount':changed,'actualOutsideOriginalLocalRootCoordinatesByteExact':int(outside.sum())})
 # The first stored mesh Basis remains original (no new root change
 # before its actual real radius gate); actions and source attributes
 # stay exact, no root source reindex or new polygon.
 assert row_witness[0]['actualChangedOriginalLocalVertexCount']==0
 proof=verify(expected,{})
 proof.pop('actualFiveOriginalSourceRepresentativeVisualGraphsOnlyReplaced');proof.pop('actualLegacyOriginalGraphsAndModifiersPreservedDisabled')
 assert H(INPUT)==INPUT_SHA and H(AUTHOR)==AUTHOR_SHA and H(STOCK)==STOCK_SHA
 proof.update({'actualUnchangedParentNativeSourceInventorySHA256':orig_sha,'actualCurrentExpectedPhysicalRootNativeInventorySHA256':proof['actualOriginalSourceInventorySHA256'],'actualOriginalAllOtherSourceGraphAndObjectFieldsExact':True,'actualThreeOriginalRootSourceAxes':sorted(policy['actualOriginalSourceLocalVertexIndicesByRoot']),'actualOriginalRootSourceVertexScope':len(idx),'actualAllOutsideOriginalRootSourceVerticesExact':int(outside.sum()),'actualAllOriginalNativeWoodSourceShapeKeysReadbackExact':True,'actualOriginalSourceDatesAndTopologyPreserved':True,'actualSourceChangedActualVertexPoseRows':count,'actualOldNewSourceShapePoseReadback':row_witness,'actualFullSourcePhysicalRootContinuousRestWindProofSHA256':policy['actualFinalContinuousSourceProofSHA256'],'actualOriginalRealSoilSourceSHA256':policy['actualExactPriorNativeTerrainVerticesSHA256'],'actualExactCurrentParentIndependentNativeStockSHA256':STOCK_SHA,'actualNativePhysicalTriangleAndRootGradeActualEvaluationStillPending':True})
 status('current_exact_native_root_source_keys_and_original_scene_inventory_verified',elapsedSeconds=round(time.monotonic()-t,3),actualSourceLocalOriginalVertices=len(idx),actualOriginalOutsideGeometryVertices=int(outside.sum()))
 oldauth=J(AUTHOR);model=oldauth['model'];model['historicalParentConstructionReceiptsScope']='Earlier model records are actual inherited parent construction receipts, before this distinct new explicitly measured root aperture shape adjustment. The current source only updates the stated three root local geometry scopes; no changes to original actors, physical wind controls or clock.'
 model['actualCurrentThreePhysicalRootApertureContinuity']=proof
 wood['collar topology']='Original continuous indexed source topology and old other root/aerial source preserved. Three actual root-plate apertures locally mapped to measured parent material, age-radius activation physically bounded. Original buried child and outer endpoints fixed.'
 sc['true proximal root collar continuum']='Three selected existing original root apertures follow independently measured actual expanding root radius, same current tree, exact prior true soil and original wind/owner/camera. Original roots outside local correction remain unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True);assert H(INPUT)==INPUT_SHA and H(AUTHOR)==AUTHOR_SHA and H(STOCK)==STOCK_SHA
 sha=H(a.out);report={**oldauth,'sourceRig':'Distinct measured local native root aperture patch of exact independently stock-passed C2.10.2 source, no tree rebuild','model':model,'nativeSceneSHA256':sha,'nativeSceneBytes':a.out.stat().st_size,'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0,'note':'Actual saved native root shape-key local author and all other existing source inventory readback. Independent actual native evaluated root contact/terrain, optical source proof remain separate.'}
 with a.report.open('x') as h:json.dump(report,h,sort_keys=True,indent=2);h.write(chr(10))
 status('saved_actual_native_root_aperture_patch',sceneSHA256=sha,bytes=a.out.stat().st_size)
if __name__=='__main__':main()
