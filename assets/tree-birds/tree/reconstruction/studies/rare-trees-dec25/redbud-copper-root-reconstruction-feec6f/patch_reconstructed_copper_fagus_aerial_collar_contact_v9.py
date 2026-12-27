#!/usr/bin/env python3
"""Fresh actual Copper native Fagus lower bole/collar physical refinement.
After exact species-bark material stock, apply proven V4 geometry and
measured new axial field only; all four-sector roots, organ fields,
route reference geometry/clock and material graphs unchanged. No render."""
import argparse,copy,hashlib,importlib.util,json,resource,sys,time
from pathlib import Path
import bpy,numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'copper-beech'
sys.path.insert(0,str(HERE));from copper_fagus_aerial_collar_local_contact_source_v9_subset import FagusCollarContactRemoval
sys.path.insert(0,str(S/'revision-c2-11-1-physical-root-aperture-receipt-key-fix/src'));import parent_scene_source_inventory as I
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def coords(k,n):
 v=np.empty((n,3),dtype='<f4');k.data.foreach_get('co',v.ravel());return v
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','stock','proof','axis-proof','out','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','proof-sha','axis-proof-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and np.__version__=='1.24.3' and Path(bpy.data.filepath)==a.master,'actual exact current native runtime')
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(p.resolve().is_relative_to(S) and H(p)==h,'actual current independent native species custody')
 au=J(a.author);st=J(a.stock);need(st['species']=='copper-beech' and st['stage']=='copper-fagus-physical-bole-collar' and st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha and au['nativeSceneSHA256']==a.master_sha,'actual independently reopened Fagus V4 physical stock parent')
 need(H(a.proof)==a.proof_sha and H(a.axis_proof)==a.axis_proof_sha,'exact complete V4 geometry and official field proof')
 P=J(a.proof);axis=J(a.axis_proof);need(P['actualAllAffectedRestWindAndGradeClear'] and not P['held'] and not P['nativeStarted'] and axis['actualPhysicalSourceProofSHA256']==a.proof_sha and axis['actualAll23OriginalSourceKeyHashesExact'] and P['actualHalfFrameSamples']==895 and P['actualSelectedTransitionVerticesChanged']==2 and axis['actualUniqueChangedVertices']==2 and axis['actualAllOriginalOwnerGeometryExact'] and not axis['nativeStarted'],'actual full geometry/actor/contact and official source parity')
 need(all(not q.exists() and q.parent.resolve().is_relative_to(S) for q in (a.out,a.report)),'fresh additive output only')
 base=S/'revision-c2-9-persistent-spray-wood-node-leaves/src';sys.path.insert(0,str(base));import cambial_wood as cw
 sys.path.insert(0,str(ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T
 search=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SEARCH-V6-1.json';need(H(search)==P['actualMatureSearchSourceProofSHA256']=='ae8aa576ab063a9ad02fc41c27b50c5192268cec66f21d701c018b0be0a89744','actual source local search');z=J(search);allowed={i for r in P['actualSubsetSteps'] if r['candidateRetained'] for i in r['vertices']};need(allowed=={213069,213049},'actual exact two source arm01 vertices')
 need(au['actualFagusPhysicalBoleCollar']['actualSourceProofSHA256']==P['actualParentV4SourceProofSHA256']=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual prior passed Fagus physical V4 source')
 m=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'].data;n=len(m.vertices);ks=m.shape_keys
 need(n==221272==len(meta) and len(m.polygons)==len(faces)==205257 and len(ks.key_blocks)==23,'actual exact cell/pose topology')
 topo=np.empty(len(m.loops),dtype='<i4');m.loops.foreach_get('vertex_index',topo);need(np.array_equal(topo,np.asarray([v for f in faces for v in f[:-1]],dtype='<i4')),'original actual complete indexed native topology')
 rows={r['frame']:r for r in P['newShapeKeyHashes']};dates=list(rows);need(dates==st['wood']['dates'],'original exact source key dates')
 old={fr:coords(k,n) for fr,k in zip(dates,ks.key_blocks)};need(all(F(x)==rows[fr]['old']==st['wood']['coordinates'][str(fr)] for fr,x in old.items()),'actual exact original current four-sector wood data')
 before=I.snapshot();need(I.jhash(before)==st['actualInventorySHA256'],'independently verified complete source inventory current')
 shape=FagusCollarContactRemoval(L,z,old,allowed);expected=copy.deepcopy(before);changed=set();mature=None
 for j,(fr,x) in enumerate(old.items()):
  y,w=shape.apply(x,fr);r=rows[fr];ii=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ii));need(F(y)==r['new'] and len(ii)==r['actualChangedRows'],'actual exact V4 physical source pose f'+str(fr))
  if len(ii):need(j>0,'original native basis unchanged');ks.key_blocks[j].data.foreach_set('co',y.ravel())
  need(F(coords(ks.key_blocks[j],n))==r['new'],'actual stored new native physical coordinates');expected['meshes'][m.name_full]['shape_keys']['blocks'][j]['coordinates']=r['new']
  if fr==282:mature=y
 need(changed==allowed and len(changed)==P['actualSelectedTransitionVerticesChanged']==axis['actualUniqueChangedVertices'],'exact lower-bole and collar actual changed wood scope')
 axispath=ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py';need(H(axispath)=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','exact generic native ring-local material mapping helper')
 spec=importlib.util.spec_from_file_location('actual_generic_axial_field',axispath);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);values,w=mod.bark_axis_coordinates(tree,L,mature)
 need(F(mature)==axis['actualNewMatureGeometrySHA256'] and F(values)==axis['actualNewMatureLocalBarkFieldSHA256'] and len(w)==axis['actualSharedSocketCoordinateWitnessCount'],'actual independently proven official exact mature measured axis')
 attr=m.attributes['Bark local axial grain coordinates'];need(attr.domain=='POINT' and attr.data_type=='FLOAT_VECTOR' and len(attr.data)==n,'actual original species bark field source')
 st0=np.empty_like(values);attr.data.foreach_get('vector',st0.ravel());need(F(st0)==axis['actualOriginalMatureLocalBarkFieldSHA256'],'actual V4 local bark axis exact');attr.data.foreach_set('vector',values.ravel());attr.data.foreach_get('vector',st0.ravel());need(F(st0)==F(values),'actual stored complete local material coordinates')
 expected['meshes'][m.name_full]['attributes'][attr.name]['sha256']=F(values)
 after=I.snapshot();need(after==expected,'all original editable scene inventory outside declared actual wood/coordinate scope exact')
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(H(p)==h,'actual prior native input unaffected')
 out={**au,'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'sourceRig':'Fresh independently reopened Fagus V4 physical source, V9 two-point primary arm01 contact reduction no new contact in 895 source samples, complete four-sector roots and original owners preserved','actualFagusAerialCollarContactV9':{'actualSourceProofSHA256':a.proof_sha,'actualIndependentOfficialAxisProofSHA256':a.axis_proof_sha,'actualNativeParentSHA256':a.master_sha,'actualNativeParentStockSHA256':a.stock_sha,'actualUniqueChangedWoodPoints':len(changed),'actualNewShapeKeyHashes':rows,'actualNewMatureGeometrySHA256':F(mature),'actualNewMatureLocalBarkAxisSHA256':F(values),'actualBeforeInventorySHA256':I.jhash(before),'actualAfterInventorySHA256':I.jhash(after),'actualAllOriginalOtherEditableInventoryExact':True,'actualNativeRootAndVisualReviewPending':True},'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('COPPER_FAGUS_AERIAL_COLLAR_CONTACT_V9_AUTHOR',H(a.out),H(a.report),flush=True)
if __name__=='__main__':main()
