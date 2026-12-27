#!/usr/bin/env python3
"""Distinct read-only root-lane diagnostic for actual V10 axis proof failure.
No mesh/material/key writes, no Blender save/render. Reconstruct exact
mature V10 geometry in memory from actual known parent; export only bounded
private numeric arrays and separate actual compound-predicate witnesses.
"""
import argparse,hashlib,json,os,resource,sys,time
from pathlib import Path
import numpy as np,bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
sys.path.insert(0,str(HERE));from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief
from redbud_v10_axis_float_provenance import collect
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def coords(key,n):
 q=np.empty((n,3),dtype='<f4');key.data.foreach_get('co',q.ravel());return q
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','stock','proof','axis-proof','failure-log','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','proof-sha','axis-proof-sha','failure-log-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and np.__version__=='1.24.3' and Path(bpy.data.filepath)==a.master and a.out.is_dir() and a.out.resolve().is_relative_to(S),'actual exact native diagnostic runtime/output')
 for q,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha),(a.proof,a.proof_sha),(a.axis_proof,a.axis_proof_sha),(a.failure_log,a.failure_log_sha)):need(H(q)==h,'actual exact source diagnostic input '+q.name)
 need(a.failure_log_sha=='6fd070ddc8a045d104428beac5aa1efd80635b894db83ce3f8d9f5bb31d40677' and 'actual measured official pure material coordinate proof' in a.failure_log.read_text() and '"exit": 19' in a.failure_log.read_text(),'actual exact V10 negative preserved')
 st=J(a.stock);au=J(a.author);q=J(a.proof);ax=J(a.axis_proof);need(st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['stage']=='species-bark-finish' and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha and au['nativeSceneSHA256']==a.master_sha,'actual exact preceding stock')
 need(a.proof_sha=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd' and a.axis_proof_sha=='d32264c9b643e853a9051b2cc985b38b6cec8b6bda5ca849358355093f2627b3' and q['actualGeometryAllAffectedRestWindAndGradeClear'] and q['actualAllOriginalActorSeatCheckClear'] and not q['held'] and ax['actualAllOriginal35KeyHashesExact'],'actual exact source proof preserved')
 sys.path.insert(0,str(S/'revision-c3-9-true-root-collar-continuity/src'));sys.path.insert(0,str(S/'revision-c3-10-1-aperture-root-crest/src'));sys.path.insert(0,str(S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'));sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'))
 import cambial_wood as cw
 import bark_axis_texture as bt
 import parent_scene_source_inventory as I
 need(H(Path(cw.__file__))=='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38' and H(Path(bt.__file__))=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','actual exact canonical module imports')
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);m=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'].data;n=len(m.vertices);ks=m.shape_keys
 need(n==99506==len(meta) and len(ks.key_blocks)==35 and len(m.polygons)==len(faces),'actual original exact indexed wood roster')
 old={f:coords(k,n) for f,k in zip(st['wood']['dates'],ks.key_blocks)};expected={r['frame']:r for r in q['newShapeKeyHashes']};need(list(old)==list(expected) and all(F(x)==expected[f]['old']==st['wood']['coordinates'][str(f)] for f,x in old.items()),'actual all35 exact source parent shape keys')
 before=I.snapshot();need(I.jhash(before)==st['actualInventorySHA256'],'actual complete source parent reopened inventory')
 # Previous actual author passed all35 key writes before axis gate. This
 # read-only diagnostic evaluates mature source only; no shape-key edit.
 shape=PhysicalRelief(tree,L,org,old,cw);mature,_=shape.apply(old[282],282)
 need(F(mature)==expected[282]['new']==ax['actualMatureGeometrySHA256'],'actual same exact V10 mature source geometry')
 v,w=bt.bark_axis_coordinates(tree,L,mature);provenance,roster=collect(cw,tree,L,mature)
 gates={'actualMatureGeometrySHA256':F(mature),'expectedMatureGeometrySHA256':ax['actualMatureGeometrySHA256'],'actualNativeAxisFloat32SHA256':F(v),'expectedOfficialAxisFloat32SHA256':ax['actualMatureAxialFieldSHA256'],'actualNativeSharedSocketCount':len(w),'expectedOfficialSharedSocketCount':ax['actualSharedSocketCoordinateWitnesses'],'actualNativeMatureGeometryPredicate':F(mature)==ax['actualMatureGeometrySHA256'],'actualNativeAxisHashPredicate':F(v)==ax['actualMatureAxialFieldSHA256'],'actualNativeSharedSocketPredicate':len(w)==ax['actualSharedSocketCoordinateWitnesses']}
 print('ACTUAL_V10_NATIVE_AXIS_SEPARATE_FACTORS '+json.dumps(gates,sort_keys=True),flush=True)
 need(v.shape==mature.shape and np.isfinite(v).all(),'actual native material field numeric finite')
 for name in ('actual-native-v10-mature.npy','actual-native-v10-axis.npy','actual-native-v10-axis-provenance.npz','ACTUAL-REDBUD-V10-NATIVE-AXIS-FLOAT-DIAGNOSTIC.json'):need(not (a.out/name).exists(),'fresh private diagnostic fixture')
 np.save(a.out/'actual-native-v10-mature.npy',mature,allow_pickle=False);np.save(a.out/'actual-native-v10-axis.npy',v,allow_pickle=False);np.savez(a.out/'actual-native-v10-axis-provenance.npz',**provenance)
 after=I.snapshot();need(after==before and H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.stock)==a.stock_sha,'actual diagnostic source/file/scene unchanged')
 files={name:{'sha256':H(a.out/name),'bytes':(a.out/name).stat().st_size} for name in ('actual-native-v10-mature.npy','actual-native-v10-axis.npy','actual-native-v10-axis-provenance.npz')}
 out={'kind':'Actual read-only native diagnostic for V10 separate geometry/axis/witness predicates and exact branch path, basis, centroid and arc provenance; no native author or render','actualParentNativeSHA256':a.master_sha,'actualParentStockSHA256':a.stock_sha,'actualPriorFailureLogSHA256':a.failure_log_sha,'actualPhysicalSourceProofSHA256':a.proof_sha,'actualOfficialAxisProofSHA256':a.axis_proof_sha,'actualOriginalInventorySHA256':I.jhash(before),'actualAllOriginal35ParentPoseHashesExact':True,'actualSourceModules':{'cambial_wood':H(Path(cw.__file__)),'bark_axis_texture':H(Path(bt.__file__))},'actualNumericRuntime':{'numpy':np.__version__,'python':sys.version.split()[0],'OpenBLASThreads':os.environ.get('OPENBLAS_NUM_THREADS'),'OMPThreads':os.environ.get('OMP_NUM_THREADS'),'numpyErrorModes':np.geterr()},'actualBranchProvenanceRoster':roster,'actualDiagnosticFixtureFiles':files,'actualNativeSourceUnchanged':True,'nativeRendered':False,'nativeAuthorStarted':False,'wallSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,**gates}
 p=a.out/'ACTUAL-REDBUD-V10-NATIVE-AXIS-FLOAT-DIAGNOSTIC.json';p.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(p),flush=True)
if __name__=='__main__':main()
