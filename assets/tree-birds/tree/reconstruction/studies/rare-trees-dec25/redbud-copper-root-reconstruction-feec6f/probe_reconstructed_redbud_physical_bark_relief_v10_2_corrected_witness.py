#!/usr/bin/env python3
"""Independent actual saved Redbud physical bark relief readback, no render.
Validates full authored scene inventory, exact original/source shape key
date hashes, new measured material field and unchanged other scene fields."""
import argparse,hashlib,json,sys,time,resource
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent;S=HERE.parent/'rising-sun-redbud'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','diagnostic','count-correction','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','diagnostic-sha','count-correction-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master and H(a.master)==a.master_sha and H(a.author)==a.author_sha,'actual exact fresh native source')
 need(not a.report.exists() and a.report.parent.resolve().is_relative_to(S),'fresh source stock output')
 au=json.loads(a.author.read_text());q=au['actualPhysicalBarkRelief'];need(au['nativeSceneSHA256']==a.master_sha and q['actual_all_other_editable_inventory_exact'] and q['actual_source_contact_proof_sha256']=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd' and q['actual_pure_official_axis_proof_sha256']=='d32264c9b643e853a9051b2cc985b38b6cec8b6bda5ca849358355093f2627b3' and q['actual_unique_changed_original_wood_vertices']==240,'actual current author custody')
 need(H(a.diagnostic)==a.diagnostic_sha==q['actual_native_count_diagnostic_sha256'] and H(a.count_correction)==a.count_correction_sha==q['actual_source_socket_count_correction_sha256'],'actual immutable native count diagnosis and strict independent source receipt')
 d=json.loads(a.diagnostic.read_text());c=json.loads(a.count_correction.read_text());need(c['actualOriginalProofSHA256']==q['actual_pure_official_axis_proof_sha256'] and c['actualNativeDiagnosticSHA256']==a.diagnostic_sha and c['actualCorrectedExactOriginalSocketCount']==c['actualNativeSocketCount']==q['actual_exact_native_socket_count']==191 and len(set(c['actualCompleteSocketNames']))==191 and c['actualOriginalMisreportedCount']==q['actual_original_misreported_socket_count']==22 and q['actual_original_axis_field_hash_retained'] and c['actualPureOriginalAxisFloat32SHA256']==c['actualNativeOriginalAxisFloat32SHA256']==d['actualNativeAxisFloat32SHA256']==q['actual_mature_local_axis_sha256']=='112b1150d632ca2dabec619266e9c34fcf1172678e627105264f09bbf2a1e96e' and c['actualPureOriginalGeometrySHA256']==d['actualMatureGeometrySHA256']==q['actual_new_mature_geometry_sha256']=='24ec90f3d446f268a0adec82d8b9bf95ea98931c486eabd8d6c4506287b1cb64' and d['actualNativeMatureGeometryPredicate'] and d['actualNativeAxisHashPredicate'] and not d['actualNativeSharedSocketPredicate'] and c['actualOnlyReceiptCountBindingCorrected'] and not c['held'],'actual exact corrected count, original official geometry/axis bytes, original independent diagnosis')
 sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'));import parent_scene_source_inventory as I
 stock=I.snapshot();need(I.jhash(stock)==q['actual_after_inventory_sha256'],'independent actual complete saved scene inventory exact')
 m=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'].data;row=stock['meshes'][m.name_full];blocks=row['shape_keys']['blocks'];dates=[1]+[int(k['name'].split()[0]) for k in blocks[1:]]
 w={'vertices':len(m.vertices),'dates':dates,'all_exact':True,'coordinates':{str(f):k['coordinates'] for f,k in zip(dates,blocks)},'shape_keys':len(blocks)}
 expected={str(f):r['new'] for f,r in q['actual_new_shape_key_hashes'].items()};need(w['coordinates']==expected and w['coordinates']['282']==q['actual_new_mature_geometry_sha256'],'actual all 35 indexed geometry keys exact')
 need(row['attributes']['Bark local axial grain coordinates']['sha256']==q['actual_mature_local_axis_sha256'],'actual measured material field exact')
 scene=bpy.context.scene;need(scene.frame_current==1 and scene.frame_end==672 and scene.render.fps==24,'original scene clock exact')
 for r in au['actualSpeciesBarkFinishSource']['material_graphs']:
  mat=bpy.data.materials[r['material']];graph=I.node_graph(mat.node_tree);need(I.jhash(graph)==r['new_graph_sha256'] and I.jhash(graph['animation'])==r['age_clock_sha256'],'actual unchanged original species finish shader and local age clock')
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha,'actual source remains untouched')
 out={'kind':'Independent actual physical bark relief native saved scene stock; no optical acceptance','species':'rising-sun-redbud','stage':'redbud-physical-bark-relief','actualNativeLoaded':True,'sourceUnchanged':True,'nativeRendered':False,'actualSceneSHA256':a.master_sha,'actualNewAuthorSHA256':a.author_sha,'actualInventorySHA256':I.jhash(stock),'actualSourceCountCorrectionSHA256':a.count_correction_sha,'actualNativeCountDiagnosticSHA256':a.diagnostic_sha,'actualExactNativeSocketCount':191,'actualOriginalAxisFieldHashRetained':True,'actualUniqueChangedWoodPoints':q['actual_unique_changed_original_wood_vertices'],'actualMatureLocalAxisSHA256':q['actual_mature_local_axis_sha256'],'wood':w,'wallSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_PHYSICAL_BARK_RELIEF_STOCK',H(a.report),flush=True)
if __name__=='__main__':main()
