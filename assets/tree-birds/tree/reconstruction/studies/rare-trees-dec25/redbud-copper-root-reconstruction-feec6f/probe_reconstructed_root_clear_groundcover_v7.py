#!/usr/bin/env python3
"""Independent current native grass/wood scene inventory reopen. No render."""
import argparse,hashlib,json,sys,time,resource,copy
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
INV={'rising-sun-redbud':'revision-c3-10-l-exact-c39-local-leaf-transfer','copper-beech':'revision-c2-11-1-physical-root-aperture-receipt-key-fix'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(INV),required=True)
 for n in ('master','author','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);s=ROOT/a.species
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master and H(a.master)==a.master_sha and H(a.author)==a.author_sha,'actual exact fresh native source')
 need(not a.report.exists() and a.report.parent.resolve().is_relative_to(s),'fresh output')
 au=json.loads(a.author.read_text());q=au['actualNewRootClearGroundcover'];need(au['nativeSceneSHA256']==a.master_sha and q['all_original_native_inventory_unchanged'],'actual source author linkage')
 sys.path.insert(0,str(s/INV[a.species]/'src'));import parent_scene_source_inventory as I
 stock=I.snapshot();need(I.jhash(stock)==q['actual_new_inventory_sha256'],'entire actual saved scene inventory independent readback')
 name=q['actual_new_object'];need(stock['meshes'][name]==q['actual_new_mesh_inventory'],'actual grass mesh source topology/pigment/material')
 n=q['actual_new_blades'];obj=bpy.data.objects[name];need(len(obj.data.vertices)==7*n and len(obj.data.polygons)==3*n,'actual individual grass source')
 trimmed=copy.deepcopy(stock);del trimmed['meshes'][name];del trimmed['objects'][name];need(I.jhash(trimmed)==q['actual_parent_inventory_sha256'],'all original actual scene geometry and material source remains exact')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'].data;blocks=stock['meshes'][wood.name_full]['shape_keys']['blocks'];dates=[1]+[int(k['name'].split()[0]) for k in blocks[1:]]
 w={'vertices':len(wood.vertices),'dates':dates,'all_exact':True,'coordinates':{str(f):k['coordinates'] for f,k in zip(dates,blocks)},'shape_keys':len(blocks)}
 burial=au.get('actualRoot03NaturalCrestBurial');taper=au.get('actualRoot03CrestTaper');physical=au.get('actualPhysicalBarkRelief');fagus=au.get('actualFagusAerialCollarContactV9') or au.get('actualFagusPhysicalBoleCollar');expected=burial['actualNewMatureGeometrySHA256'] if burial else (taper['actualNewMatureGeometrySHA256'] if taper else (physical['actual_new_mature_geometry_sha256'] if physical else (fagus['actualNewMatureGeometrySHA256'] if fagus else au['actualSpeciesBarkFinishSource']['mature_geometry_sha256'])))
 need(w['coordinates']['282']==expected,'actual mature physical parent wood unchanged')
 if physical and not taper:need(q['actualUpdatedPhysicalBarkGrassCompatibilityProofSHA256']=={'84d09bccdf736659338897e1f68def7988a92e2926079e52c9f0fe0b5ea7e73c':'7926c1dae29c0f69dd8fd801177673def85f69234083acd55817fb7a985c2607','0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd':'49c91e4fe9bde995b542bbdf59b8da741ca2e5be997d63f098093ad8e899e9f2'}[physical['actual_source_contact_proof_sha256']],'actual exact new physical bark compatibility proof linkage')
 if burial:need(q['actualUpdatedPhysicalBarkGrassCompatibilityProofSHA256']=='390cf297b13d76f4b784a9a60dca5cfcb983473c7bf3a77db67b23812ea76f79' and burial['sourceProofSHA256']=='bcb39501510817320ed05e4063d092c01953396c865a0e9882facff54c73496a','actual root crest burial grass compatibility proof linkage')
 elif taper:need(q['actualUpdatedPhysicalBarkGrassCompatibilityProofSHA256']=='67b15a6573b19ca62d9a7fd5494d5c64723a962dd11fde57317eb0dc256886de' and taper['sourceProofSHA256']=='511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52','actual exact latest root taper original grass compatibility')
 if fagus:need(q['actualUpdatedPhysicalBarkGrassCompatibilityProofSHA256']=={'e893175de3ceac11598e3bf0cb4a558a2621711bd4a73dea736c5f8de2d5c932':'99a192635aabba953b60af9a33e6d17e1bafa59f49e44c02ec82d375f0e1a731','45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56':'ecd4ec2da31603d019834cd875b5246738c5d1b49365057f2f31356bb25a0a6c','bae1ed86f41156385598d77305e879e8d33e495316e29ba218238342a3fbfe88':'17780ed50f7183e581e09de5154b44a16209452c7552c41b651508cb8b7f1a14'}[fagus['actualSourceProofSHA256']],'actual exact new Fagus physical bark compatibility proof linkage')
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha,'actual old input unchanged')
 out={'kind':'Actual independent native groundcover/wood inventory stock only; optical acceptance pending','species':a.species,'stage':'root-clear-groundcover','actualNativeLoaded':True,'sourceUnchanged':True,'nativeRendered':False,'actualSceneSHA256':a.master_sha,'actualNewAuthorSHA256':a.author_sha,'actualInventorySHA256':I.jhash(stock),'actual_new_grass_blades':n,'actualNewGrassMeshSHA256':q['actual_new_mesh_vertex_sha256'],'wood':w,'all_original_inventory_exact':True,'wallSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ROOT_CLEAR_GROUNDCOVER_STOCK',H(a.report),flush=True)
if __name__=='__main__':main()
