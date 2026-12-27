#!/usr/bin/env python3
"""Native same-tree derivative: true physical exterior mature relief
and recalculated measured axial material field, on already stock-reopened
species bark parent. Geometry proof plus official pure parity gate required.
Original living organ fields, shader clocks, all other source inventory exact.
No render or original scene write."""
import argparse,copy,hashlib,json,resource,sys,time
from pathlib import Path
import bpy,numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
sys.path.insert(0,str(HERE));from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief
sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'));import parent_scene_source_inventory as I
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def coords(key,n):
 v=np.empty((n,3),dtype='<f4');key.data.foreach_get('co',v.ravel());return v
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','stock','proof','axis-proof','diagnostic','count-correction','out','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','proof-sha','axis-proof-sha','diagnostic-sha','count-correction-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and np.__version__=='1.24.3' and Path(bpy.data.filepath)==a.master,'exact actual native stock runtime')
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(p.resolve().is_relative_to(S) and H(p)==h,'exact independently reopened current species bark source')
 au=J(a.author);st=J(a.stock);need(st['species']=='rising-sun-redbud' and st['stage']=='species-bark-finish' and st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha and au['nativeSceneSHA256']==a.master_sha,'actual current species bark parent')
 need(H(a.proof)==a.proof_sha and H(a.axis_proof)==a.axis_proof_sha,'exact physical relief and official parity proof')
 proof=J(a.proof);axis=J(a.axis_proof);need(proof['actualGeometryAllAffectedRestWindAndGradeClear'] and proof['actualAllOriginalActorSeatCheckClear'] and proof['maturePhysicalReliefStartsAtSourceFrame']==250 and proof['actualCollarFairnessStartsAtSourceFrame']==210 and proof['earlyJuvenileSkinPreserved'] and not proof['held'] and not proof['nativeStarted'] and axis['actualPhysicalReliefSourceProofSHA256']==a.proof_sha and axis['actualCollarMeasuredOutwardShoulderCorrection']["('arm/02', 1)"]['new']['positiveResidualMaxM']<axis['actualCollarMeasuredOutwardShoulderCorrection']["('arm/02', 1)"]['old']['positiveResidualMaxM'] and axis['actualAllOriginal35KeyHashesExact'] and axis['actualAdditionalBoundaryAndFractionalOriginalActorWitnesses']==730 and axis['actualFirstNonzeroCollarSourceKeyFrame']==216 and axis['actualOriginalLinearInterpolationStartBoundFrame']==205 and axis['actualAdditionalMaximumSeatErrorM']<=2e-7 and axis['actualAdditionalMaximumRotationComponentError']<=1e-5 and not axis['nativeStarted'],'actual complete physical source contacts/actor/pure parity')
 need(H(a.diagnostic)==a.diagnostic_sha and H(a.count_correction)==a.count_correction_sha and a.diagnostic.resolve().is_relative_to(S) and a.count_correction.resolve().is_relative_to(S),'actual exact independent read-only diagnosis and corrected source count witness')
 d=J(a.diagnostic);c=J(a.count_correction)
 need(c['actualOriginalProofSHA256']==a.axis_proof_sha and c['actualOriginalAuditSourceSHA256']=='ac4e7f597c5a48d958268f94e5b97961edb03bb0ed6efc92ccffcfecaa5b49ea' and c['actualNativeDiagnosticSHA256']==a.diagnostic_sha and c['actualOnlyReceiptCountBindingCorrected'] and c['actualAllOriginalPredicatesRetained'] and c['nativeAuthorEligibility'] and not c['held'] and c['actualOriginalMisreportedCount']==axis['actualSharedSocketCoordinateWitnesses']==22 and c['actualCorrectedExactOriginalSocketCount']==c['actualNativeSocketCount']==191 and c['actualPureOriginalGeometrySHA256']==axis['actualMatureGeometrySHA256'] and c['actualPureOriginalAxisFloat32SHA256']==c['actualNativeOriginalAxisFloat32SHA256']==axis['actualMatureAxialFieldSHA256'],'actual exact direct source receipt bookkeeping correction, all original geometry and axis gates retained')
 need(d['actualNativeMatureGeometryPredicate'] and d['actualNativeAxisHashPredicate'] and not d['actualNativeSharedSocketPredicate'] and d['actualNativeSharedSocketCount']==191 and d['actualPriorFailureLogSHA256']==c['actualPriorNativeFailureLogSHA256'],'actual prior native failure isolated to wrong count label')
 need(all(not q.exists() and q.parent.resolve().is_relative_to(S) for q in (a.out,a.report)),'fresh native output only')
 sys.path.insert(0,str(S/'revision-c3-9-true-root-collar-continuity/src'));sys.path.insert(0,str(S/'revision-c3-10-1-aperture-root-crest/src'));sys.path.insert(0,str(S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'))
 import cambial_wood as cw
 from bark_axis_texture import bark_axis_coordinates
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);m=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'].data;n=len(m.vertices);ks=m.shape_keys
 need(n==99506==len(meta) and len(m.polygons)==len(faces) and len(ks.key_blocks)==35,'actual original complete indexed wood source roster')
 top=np.empty(len(m.loops),dtype='<i4');m.loops.foreach_get('vertex_index',top);need(np.array_equal(top,np.asarray([p for face in faces for p in face[:-1]],dtype='<i4')),'original actual indexed wood topology')
 rows={r['frame']:r for r in proof['newShapeKeyHashes']};dates=list(rows);need(dates==st['wood']['dates'],'original source dates exact')
 old={f:coords(k,n) for f,k in zip(dates,ks.key_blocks)};need(all(F(x)==rows[f]['old']==st['wood']['coordinates'][str(f)] for f,x in old.items()),'actual current native shape hashes match source proof')
 before=I.snapshot();need(I.jhash(before)==st['actualInventorySHA256'],'entire actual independent stock parent inventory');expected=copy.deepcopy(before);shape=PhysicalRelief(tree,L,org,old,cw);changed=set();mature=None
 for i,(f,x) in enumerate(old.items()):
  y,_=shape.apply(x,f);row=rows[f];ii=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ii));need(F(y)==row['new'] and len(ii)==row['actualChangedRows'],'exact source proven mature physical relief key f'+str(f))
  if len(ii):need(i>0,'original basis exact');ks.key_blocks[i].data.foreach_set('co',y.ravel())
  need(F(coords(ks.key_blocks[i],n))==row['new'],'actual stored native geometry readback')
  expected['meshes'][m.name_full]['shape_keys']['blocks'][i]['coordinates']=row['new']
  if f==282:mature=y
 need(len(changed)==proof['actualUniqueChangedVertices']==axis['actualUniqueChangedVertices'],'exact physical exterior scope')
 values,witness=bark_axis_coordinates(tree,L,mature);need(F(mature)==axis['actualMatureGeometrySHA256'] and F(values)==axis['actualMatureAxialFieldSHA256'] and len(witness)==len(L.sockets)==len(set(r[0] for r in witness))==c['actualCorrectedExactOriginalSocketCount']==191 and [r[0] for r in witness]==c['actualCompleteSocketNames'] and set(c['actualCompleteSocketNames'])==set(L.sockets),'actual measured official pure material coordinate proof')
 attr=m.attributes['Bark local axial grain coordinates'];need(attr.domain=='POINT' and attr.data_type=='FLOAT_VECTOR' and len(attr.data)==n,'original native axial attribute roster')
 attr.data.foreach_set('vector',values.ravel());st0=np.empty_like(values);attr.data.foreach_get('vector',st0.ravel());need(F(st0)==F(values),'actual stored native axial field readback')
 expected['meshes'][m.name_full]['attributes'][attr.name]['sha256']=F(values)
 after=I.snapshot();need(after==expected,'all other editable original source inventory remains exact, including actor fields/age shader/camera')
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(H(p)==h,'actual parent remains unchanged')
 out={**au,'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'sourceRig':'Actual stock-reopened species bark plus physically irregular mature lower bole and measured excessive arm02 collar shoulder correction, measured material axis updated','actualPhysicalBarkRelief':{'native_parent_sha256':a.master_sha,'native_parent_stock_sha256':a.stock_sha,'actual_source_contact_proof_sha256':a.proof_sha,'actual_pure_official_axis_proof_sha256':a.axis_proof_sha,'actual_unique_changed_original_wood_vertices':len(changed),'actual_new_mature_geometry_sha256':F(mature),'actual_mature_local_axis_sha256':F(values),'actual_new_shape_key_hashes':rows,'actual_before_inventory_sha256':I.jhash(before),'actual_after_inventory_sha256':I.jhash(after),'actual_all_other_editable_inventory_exact':True,'actual_native_optic_pending':True,'actual_source_socket_count_correction_sha256':a.count_correction_sha,'actual_native_count_diagnostic_sha256':a.diagnostic_sha,'actual_original_misreported_socket_count':22,'actual_exact_native_socket_count':len(witness),'actual_original_axis_field_hash_retained':True},'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('REDBUD_PHYSICAL_BARK_RELIEF_AUTHOR',H(a.out),H(a.report),flush=True)
if __name__=='__main__':main()
