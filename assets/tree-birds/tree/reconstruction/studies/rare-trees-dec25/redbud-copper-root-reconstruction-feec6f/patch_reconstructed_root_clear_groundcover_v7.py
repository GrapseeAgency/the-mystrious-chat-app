#!/usr/bin/env python3
"""One additive grass object on a stock-passed bark/native parent.
Original mesh/wood/soil/material/litter/seasonal graph inventory exact.
Source cache is measured actual-root-clear V3 geometry with known hashes.
No native render or source master overwrite."""
import argparse,hashlib,json,sys,time,resource,copy
from pathlib import Path
import numpy as np,bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
INV={'rising-sun-redbud':'revision-c3-10-l-exact-c39-local-leaf-transfer','copper-beech':'revision-c2-11-1-physical-root-aperture-receipt-key-fix'}
PROOF={'rising-sun-redbud':'bb60d7dcfd7e3d33dd7c016447f1652e7d4a63e5ef8f9f79e732ad5351e35fa1','copper-beech':'6c0b8ccee3b4ffe96a188b8b750772c911861cc2e8c5ee842a3a56e061623922'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x,d='<f4'):return hashlib.sha256(np.asarray(x,dtype=d).tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def srgb(s):
 v=[int(s[i:i+2],16)/255. for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.,)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(INV),required=True)
 for n in ('master','author','stock','cache','out','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);s=ROOT/a.species
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master,'actual current native')
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(p.resolve().is_relative_to(s) and H(p)==h,'actual stock parent pin')
 st=J(a.stock);au=J(a.author);need(st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['species']==a.species and st['stage'] in ('species-bark-finish','redbud-physical-bark-relief','copper-fagus-physical-bole-collar','redbud-root03-crest-taper','copper-fagus-aerial-collar-contact-v9','redbud-root03-natural-crest-burial') and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha and au['nativeSceneSHA256']==a.master_sha,'actual independently reopened exact material-finish native')
 proof=a.cache/'ROOT-CLEAR-GROUNDCOVER-SOURCE.json';need(a.cache.resolve().is_relative_to(s) and H(proof)==PROOF[a.species],'exact root-clear pure source proof')
 q=J(proof);need(q['actual_all_blade_footprints_clear'] and q['actual_all_base_edge_seats_within_1micrometer_of_target'] and not q['nativeStarted'],'actual original physical grass source clearance')
 compat=None
 if st['stage']=='redbud-root03-natural-crest-burial':
  need(a.species=='rising-sun-redbud','actual specific root03 taper physical parent')
  cp=HERE/'REDBUD-ROOT03-NATURAL-CREST-BURIAL-GROUNDCOVER-V4-3-PROOF.json';need(H(cp)=='390cf297b13d76f4b784a9a60dca5cfcb983473c7bf3a77db67b23812ea76f79','exact independent latest root taper grass compatibility')
  z=J(cp);need(z['actual_candidate_grass_blade_clearance_all_exact'] and not z['actual_new_intersecting_conservative_footprint_rows'] and z['original_grass_source_proof_sha256']==H(proof) and z['physical_relief_source_proof_sha256']==au['actualRoot03NaturalCrestBurial']['sourceProofSHA256'] and z['actual_new_mature_wood_sha256']==st['wood']['coordinates']['282'] and z['actual_original_grass_mesh_source_sha256']==q['cache_files']['blade-vertices.npy']['sha256'],'actual updated root taper same original grass clearance')
  compat=H(cp)
 elif st['stage']=='redbud-root03-crest-taper':
  need(a.species=='rising-sun-redbud','actual specific root03 taper physical parent')
  cp=HERE/'REDBUD-ROOT03-CREST-TAPER-V3-GROUNDCOVER-COMPATIBILITY-PROOF.json';need(H(cp)=='67b15a6573b19ca62d9a7fd5494d5c64723a962dd11fde57317eb0dc256886de','exact independent latest root taper grass compatibility')
  z=J(cp);need(z['actual_candidate_grass_blade_clearance_all_exact'] and not z['actual_new_intersecting_conservative_footprint_rows'] and z['original_grass_source_proof_sha256']==H(proof) and z['physical_relief_source_proof_sha256']==au['actualRoot03CrestTaper']['sourceProofSHA256'] and z['actual_new_mature_wood_sha256']==st['wood']['coordinates']['282'] and z['actual_original_grass_mesh_source_sha256']==q['cache_files']['blade-vertices.npy']['sha256'],'actual updated root taper same original grass clearance')
  compat=H(cp)
 elif st['stage']=='redbud-physical-bark-relief':
  need(a.species=='rising-sun-redbud','actual specific Redbud physical bark stage')
  rpin=au['actualPhysicalBarkRelief']['actual_source_contact_proof_sha256'];rmap={'84d09bccdf736659338897e1f68def7988a92e2926079e52c9f0fe0b5ea7e73c':('REDBUD-PHYSICAL-BARK-V9-GROUNDCOVER-COMPATIBILITY-PROOF.json','7926c1dae29c0f69dd8fd801177673def85f69234083acd55817fb7a985c2607'),'0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd':('REDBUD-PHYSICAL-BARK-V10-GROUNDCOVER-COMPATIBILITY-PROOF.json','49c91e4fe9bde995b542bbdf59b8da741ca2e5be997d63f098093ad8e899e9f2')};need(rpin in rmap,'actual approved source Redbud physical geometry scope')
  cp=HERE/rmap[rpin][0];need(H(cp)==rmap[rpin][1],'exact independent matching grass/physical bark compatibility source')
  z=J(cp);need(z['actual_candidate_grass_blade_clearance_all_exact'] and not z['actual_new_intersecting_conservative_footprint_rows'] and z['original_grass_source_proof_sha256']==H(proof) and z['physical_relief_source_proof_sha256']==au['actualPhysicalBarkRelief']['actual_source_contact_proof_sha256'] and z['actual_new_mature_wood_sha256']==st['wood']['coordinates']['282'] and z['actual_original_grass_mesh_source_sha256']==q['cache_files']['blade-vertices.npy']['sha256'],'actual updated physical bark same-grass clearance')
  compat=H(cp)
 elif st['stage']=='copper-fagus-aerial-collar-contact-v9':
  need(a.species=='copper-beech','actual specific Fagus physical bole/collar stage')
  rpin=au['actualFagusAerialCollarContactV9']['actualSourceProofSHA256'];rmap={'bae1ed86f41156385598d77305e879e8d33e495316e29ba218238342a3fbfe88': ('COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-GROUNDCOVER-V9-PROOF.json', '17780ed50f7183e581e09de5154b44a16209452c7552c41b651508cb8b7f1a14')};need(rpin in rmap,'actual approved Fagus physical geometry scope')
  cp=HERE/rmap[rpin][0];need(H(cp)==rmap[rpin][1],'exact independent matching Fagus physical and grass compatibility source')
  z=J(cp);need(z['actual_candidate_grass_blade_clearance_all_exact'] and not z['actual_new_intersecting_conservative_footprint_rows'] and z['original_grass_source_proof_sha256']==H(proof) and z['physical_relief_source_proof_sha256']==au['actualFagusAerialCollarContactV9']['actualSourceProofSHA256'] and z['actual_new_mature_wood_sha256']==st['wood']['coordinates']['282'] and z['actual_original_grass_mesh_source_sha256']==q['cache_files']['blade-vertices.npy']['sha256'],'actual updated Fagus physical same-grass clearance')
 elif st['stage']=='copper-fagus-physical-bole-collar':
  need(a.species=='copper-beech','actual specific Fagus physical bole/collar stage')
  rpin=au['actualFagusPhysicalBoleCollar']['actualSourceProofSHA256'];rmap={'e893175de3ceac11598e3bf0cb4a558a2621711bd4a73dea736c5f8de2d5c932':('COPPER-FAGUS-PHYSICAL-V3-GROUNDCOVER-COMPATIBILITY-PROOF.json','99a192635aabba953b60af9a33e6d17e1bafa59f49e44c02ec82d375f0e1a731'),'45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56':('COPPER-FAGUS-PHYSICAL-V4-GROUNDCOVER-COMPATIBILITY-PROOF.json','ecd4ec2da31603d019834cd875b5246738c5d1b49365057f2f31356bb25a0a6c')};need(rpin in rmap,'actual approved Fagus physical geometry scope')
  cp=HERE/rmap[rpin][0];need(H(cp)==rmap[rpin][1],'exact independent matching Fagus physical and grass compatibility source')
  z=J(cp);need(z['actual_candidate_grass_blade_clearance_all_exact'] and not z['actual_new_intersecting_conservative_footprint_rows'] and z['original_grass_source_proof_sha256']==H(proof) and z['physical_relief_source_proof_sha256']==au['actualFagusPhysicalBoleCollar']['actualSourceProofSHA256'] and z['actual_new_mature_wood_sha256']==st['wood']['coordinates']['282'] and z['actual_original_grass_mesh_source_sha256']==q['cache_files']['blade-vertices.npy']['sha256'],'actual updated Fagus physical same-grass clearance')
  compat=H(cp)
 else:need(q['actual_source_mature_wood_sha256']==st['wood']['coordinates']['282'],'actual same original mature source geometry')
 for f,rec in q['cache_files'].items():
  pp=a.cache/f;need(pp.is_file() and not pp.is_symlink() and pp.stat().st_size==rec['bytes'] and H(pp)==rec['sha256'],'actual source-generated cache '+f)
 need(all(not x.exists() and x.parent.resolve().is_relative_to(s) for x in (a.out,a.report)),'fresh additive output')
 sys.path.insert(0,str(s/INV[a.species]/'src'));import parent_scene_source_inventory as I
 before=I.snapshot();need(I.jhash(before)==st['actualInventorySHA256'],'complete independent parent inventory')
 original=bpy.data.objects['C2 fine curved meadow blades • rooted gradients'];need(original.type=='MESH' and len(original.data.materials)==4 and len(original.users_collection)==1,'actual original grass mesh and four materials')
 n=q['actual_real_blades'];v=np.load(a.cache/'blade-vertices.npy',allow_pickle=False);mi=np.load(a.cache/'blade-material.npy',allow_pickle=False);need(v.shape==(n,7,3) and mi.shape==(n,) and np.isfinite(v).all() and mi.max()<4,'complete individual blade source')
 name='D27 root-clear curved near-field understory';need(name not in bpy.data.objects and name not in bpy.data.meshes,'fresh additive grass name')
 m=bpy.data.meshes.new(name);verts=v.reshape(-1,3);faces=[]
 for i in range(n):
  k=i*7;faces.extend(((k,k+1,k+2,k+3),(k+3,k+2,k+4,k+5),(k+5,k+4,k+6)))
 m.from_pydata(verts.tolist(),[],faces);m.update();need(len(m.vertices)==7*n and len(m.polygons)==3*n,'actual native source grass blade mesh roster')
 for mat in original.data.materials:m.materials.append(mat)
 m.polygons.foreach_set('material_index',np.repeat(mi,3).astype('<i4'));m.polygons.foreach_set('use_smooth',np.ones(3*n,bool))
 c=m.color_attributes.new(name='Body tint',type='FLOAT_COLOR',domain='POINT')
 # Existing meadow material responds to actual per-point blade pigment;
 # retain species-specific shaded base, brighter middle and weathered tip.
 base=srgb('3c4c32');mid=srgb('657748');tip=srgb('909b65')
 if a.species=='copper-beech':base=srgb('3c4a35');mid=srgb('64724a');tip=srgb('8d986b')
 palette=np.tile(np.asarray([base,base,mid,mid,mid,mid,tip],dtype='<f4'),(n,1));c.data.foreach_set('color',palette.ravel())
 obj=bpy.data.objects.new(name,m);original.users_collection[0].objects.link(obj)
 actual=np.empty((n*7,3),dtype='<f4');m.vertices.foreach_get('co',actual.ravel());need(F(actual)==F(verts),'actual saved source grass geometry readback')
 actualmi=np.empty(n*3,dtype='<i4');m.polygons.foreach_get('material_index',actualmi);need(np.array_equal(actualmi,np.repeat(mi,3)),'actual source each individual blade material index')
 new=I.snapshot();trim=copy.deepcopy(new);del trim['meshes'][name];del trim['objects'][name];need(trim==before,'all original inventory remains exact')
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(H(p)==h,'actual old source untouched')
 out={**au,'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'sourceRig':'Fresh exact stock material parent plus measured root-safe near-field curved groundcover object','actualNewRootClearGroundcover':{'source_proof_sha256':H(proof),'actualUpdatedPhysicalBarkGrassCompatibilityProofSHA256':compat,'native_parent_sha256':a.master_sha,'native_parent_stock_sha256':a.stock_sha,'actual_new_object':name,'actual_new_blades':n,'actual_new_mesh_vertex_sha256':F(actual),'actual_new_mesh_inventory':new['meshes'][name],'actual_parent_inventory_sha256':I.jhash(before),'actual_new_inventory_sha256':I.jhash(new),'all_original_native_inventory_unchanged':True,'native_optic_pending':True},'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ROOT_CLEAR_GROUNDCOVER_AUTHOR',H(a.out),H(a.report),flush=True)
if __name__=='__main__':main()
