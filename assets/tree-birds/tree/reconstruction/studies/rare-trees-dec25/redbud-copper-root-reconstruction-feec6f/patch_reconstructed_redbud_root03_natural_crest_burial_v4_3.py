#!/usr/bin/env python3
"""Fresh actual Redbud measured physical root03 intermediate taper after
independently reopened exact V10. Same root body, child apertures/fan,
all living organs and original terrain source untouched. No render."""
import argparse,copy,hashlib,json,resource,sys,time
from pathlib import Path
import bpy,numpy as np
from mathutils import Matrix
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
sys.path.insert(0,str(HERE));from redbud_root03_cambial_crest_natural_burial_age_source_v4_3 import NaturalCrestBurialAge
sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'));import parent_scene_source_inventory as I
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def coords(k,n):
 v=np.empty((n,3),dtype='<f4');k.data.foreach_get('co',v.ravel());return v
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','stock','proof','axis-proof','out','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','proof-sha','axis-proof-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and np.__version__=='1.24.3' and Path(bpy.data.filepath)==a.master,'actual exact current native runtime')
 for q,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(q.resolve().is_relative_to(S) and H(q)==h,'actual independently reopened native V10 master custody')
 au=J(a.author);st=J(a.stock);parent=au['actualRoot03CrestTaper'];need(st['species']=='rising-sun-redbud' and st['stage']=='redbud-root03-crest-taper' and st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha and au['nativeSceneSHA256']==a.master_sha and parent['sourceProofSHA256']=='511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52','actual latest exact independently reopened Redbud V10 physical art parent')
 need(H(a.proof)==a.proof_sha and H(a.axis_proof)==a.axis_proof_sha,'actual exact independent root taper source proof and official parity');P=J(a.proof);axis=J(a.axis_proof)
 need(P['actualAllAffectedRestWindContactsAndNoNewEmergenceClear'] and P['actualRootFirstCollarAndAllDistalEndsExact'] and P['actualAllAttachedBuriedRootChildAperturesAndOneHopFanExact'] and P['actualRoot03NoLivingOrganOwnership'] and P['actualParentRoot03TaperSourceProofSHA256']==parent['sourceProofSHA256'] and P['actualHalfFrameSamples']==1039 and not P['held'] and not P['nativeStarted'] and axis['actualNaturalCrestBurialSourceProofSHA256']==a.proof_sha and axis['actualAll35SourceKeysExact'] and axis['actualAllAttachedChildApertureAndFanSourcePointsExact'] and axis['actualNoLivingRootOrganOwnership'] and not axis['nativeStarted'],'actual complete candidate geometry contact and official material parity')
 need(all(not q.exists() and q.parent.resolve().is_relative_to(S) for q in (a.out,a.report)),'fresh additive native output')
 base=S/'revision-c3-9-true-root-collar-continuity/src';rdir=S/'revision-c3-10-1-aperture-root-crest/src';sys.path.insert(0,str(base));sys.path.insert(0,str(rdir));import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry
 from leaf_mass_contact import exact_terrain_grid,ActualPolarGround
 from bark_axis_texture import bark_axis_coordinates
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);need(not any(r['owner']=='root/03' for rows in org.values() for r in rows),'actual selected root has no living organ ownership')
 G=RootCollarGeometry(tree,L,faces);T=G.T;terrain,soilfaces,radii=exact_terrain_grid();grade=ActualPolarGround(terrain,soilfaces,radii)
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];ground=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'];need(wood.matrix_world==Matrix.Identity(4) and ground.matrix_world==Matrix.Identity(4),'actual aligned original root and soil object transforms')
 actual=np.empty((len(ground.data.vertices),3),dtype='<f4');ground.data.vertices.foreach_get('co',actual.ravel());need(F(actual)==F(terrain),'actual same original native soil mesh used by source grade')
 m=wood.data;n=len(m.vertices);ks=m.shape_keys;need(n==99506==len(meta) and len(m.polygons)==len(faces) and len(ks.key_blocks)==35,'actual original complete body topology')
 ix=np.empty(len(m.loops),dtype='<i4');m.loops.foreach_get('vertex_index',ix);need(np.array_equal(ix,np.asarray([v for f in faces for v in f[:-1]],dtype='<i4')),'actual exact indexed complete body topology')
 rows={r['frame']:r for r in P['newShapeKeyHashes']};dates=list(rows);need(dates==st['wood']['dates'],'actual exact original shape key dates')
 old={f:coords(k,n) for f,k in zip(dates,ks.key_blocks)};need(all(F(x)==rows[f]['old']==st['wood']['coordinates'][str(f)] for f,x in old.items()),'actual exact current V10 physical parent shape source')
 selected=HERE/'REDBUD-ROOT03-CAMBIAL-CREST-NATURAL-BURIAL-SEARCH-V4-2.json';need(H(selected)==P['actualMatureCrestBurialSearchSHA256']=='7d76d06f384c32c6f5ef8166201e127d7c49355a79c1f610970ac373ed7a1db5','actual exact selected crest source');shape=NaturalCrestBurialAge(L,G,old,grade,J(selected)['actualSelected']);before=I.snapshot();need(I.jhash(before)==st['actualInventorySHA256'],'actual complete independently reopened current source inventory');expected=copy.deepcopy(before);changed=set();mature=None
 for i,(f,x) in enumerate(old.items()):
  y,w=shape.apply(x,f);r=rows[f];ii=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ii));need(F(y)==r['new'] and len(ii)==r['actualChangedRows'] and np.array_equal(x[shape.protected],y[shape.protected]) and np.array_equal(x[shape.outside],y[shape.outside]),'actual proven root taper source key with all old outside and child aperture exact '+str(f))
  if len(ii):need(i>0,'actual original source basis unchanged');ks.key_blocks[i].data.foreach_set('co',y.ravel())
  need(F(coords(ks.key_blocks[i],n))==r['new'],'actual stored new root source geometry readback');expected['meshes'][m.name_full]['shape_keys']['blocks'][i]['coordinates']=r['new']
  if f==282:mature=y
 need(len(changed)==P['actualOnlySelectedUpperCrestVerticesChanged']==axis['actualOnlySelectedRoot03ShaftPointsChanged']==190 and axis['actualIntentionallyNewlyBuriedRootPoints']==24,'actual exact root taper scope and child aperture fan protection')
 values,witness=bark_axis_coordinates(tree,L,mature);need(F(mature)==axis['actualMatureGeometrySHA256'] and F(values)==axis['actualMatureLocalBarkAxisSHA256'] and len(witness)==axis['actualSharedSocketCoordinateWitnesses'],'actual source-proven measured complete local bark field')
 attr=m.attributes['Bark local axial grain coordinates'];need(attr.domain=='POINT' and attr.data_type=='FLOAT_VECTOR' and len(attr.data)==n,'actual original local material coordinate attribute')
 got=np.empty_like(values);attr.data.foreach_get('vector',got.ravel());need(F(got)==axis['actualOriginalMatureLocalBarkAxisSHA256'],'actual prior root03 taper local bark field exact');attr.data.foreach_set('vector',values.ravel());attr.data.foreach_get('vector',got.ravel());need(F(got)==F(values),'actual exact native updated local material field');expected['meshes'][m.name_full]['attributes'][attr.name]['sha256']=F(values)
 after=I.snapshot();need(after==expected,'all old scene inventory outside declared selected root shaft and actual measured bark field exact')
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(H(p)==h,'actual original files untouched')
 out={**au,'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'sourceRig':'Fresh actual Redbud root03 taper plus source-proven upper root crest naturally sinking into exact original terrain, no new woody contacts or buried point emergence, all child apertures and other scene exact','actualRoot03NaturalCrestBurial':{'sourceProofSHA256':a.proof_sha,'officialIndependentAxisProofSHA256':a.axis_proof_sha,'actualNativeParentSHA256':a.master_sha,'actualNativeParentStockSHA256':a.stock_sha,'actualNewShapeKeyHashes':rows,'actualUniqueChangedRootPoints':len(changed),'actualNewMatureGeometrySHA256':F(mature),'actualNewMatureLocalBarkAxisSHA256':F(values),'actualChildApertureAndOneHopFanExact':True,'actualAllOtherEditableInventoryExact':True,'actualBeforeInventorySHA256':I.jhash(before),'actualAfterInventorySHA256':I.jhash(after),'actualVisualAcceptancePending':True},'runtimeSeconds':round(time.monotonic()-start,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_REDBUD_ROOT03_NATURAL_CREST_BURIAL_AUTHOR',H(a.out),H(a.report),flush=True)
if __name__=='__main__':main()
