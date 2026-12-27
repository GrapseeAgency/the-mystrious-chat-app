#!/usr/bin/env python3
"""Native fresh Redbud derivative of independent adaptive primary stock.
Original source organ seats/clock unchanged; apply source-proven indexed
four-buttress shapes only. No native render or geometry rebuilding here.
"""
import argparse,copy,hashlib,json,resource,sys,time
from pathlib import Path
import numpy as np,bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
sys.path.insert(0,str(HERE));from redbud_integrated_four_buttress_source_v3 import Buttress
sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'));import parent_scene_source_inventory as I
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def coords(key,n):
 a=np.empty((n,3),dtype='<f4');key.data.foreach_get('co',a.ravel());return a
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','stock','out','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','source-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master,'actual current source')
 for q,w in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(q.resolve().is_relative_to(S) and H(q)==w,'exact independently reopened source')
 st=J(a.stock);au=J(a.author)
 need(st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['stage']=='redbud-primary-adaptive' and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha and au['nativeSceneSHA256']==a.master_sha,'actual independently reopened current adaptive primary source')
 receipt=HERE/'REDBUD-FOUR-BUTTRESS-SOURCE-V3.json';need(H(receipt)==a.source_sha,'exact new physical source contact proof')
 proof=J(receipt);need(proof['actualAllAffectedHalfFrameNoNewContactsOrGradeLoss'] and not proof['held'] and not proof['nativeStarted'] and proof['originalBuriedRingWholeShaftsSinkerAndAerialHostSocketsExact'],'full actual source gate')
 need(proof['actualLowStemLivingReleaseLastFrame']<proof['maturityStartSourceFrame'],'no new physical low stem live seat movement')
 need(all(not q.exists() and q.parent.resolve().is_relative_to(S) for q in (a.out,a.report)),'fresh additive output only')
 base=S/'revision-c3-9-true-root-collar-continuity/src';rdir=S/'revision-c3-10-1-aperture-root-crest/src'
 sys.path.insert(0,str(base));sys.path.insert(0,str(rdir));import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);G=RootCollarGeometry(tree,L,faces)
 obj=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=obj.data;ks=m.shape_keys;n=len(m.vertices)
 need(n==99506==len(meta) and len(m.polygons)==len(faces) and len(ks.key_blocks)==35,'actual original complete indexed native topology')
 native=np.empty(len(m.loops),dtype='<i4');m.loops.foreach_get('vertex_index',native);need(np.array_equal(native,np.asarray([p for face in faces for p in face[:-1]],dtype='<i4')),'actual indexed topology unchanged')
 rows={r['frame']:r for r in proof['bodyShapeDates']};dates=list(rows);need(dates==st['wood']['dates'],'original source key dates')
 old={f:coords(k,n) for f,k in zip(dates,ks.key_blocks)}
 need(all(F(x)==rows[f]['old']==st['wood']['coordinates'][str(f)] for f,x in old.items()),'actual exact adaptive primary physical source poses')
 shape=Buttress(tree,L,G,old);before=I.snapshot();expected=copy.deepcopy(before);changed=set()
 for i,(f,x) in enumerate(old.items()):
  y,_=shape.apply(x,f);row=rows[f];ids=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ids))
  need(F(y)==row['new'] and len(ids)==row['changed'],'exact physically source-proven native key f'+str(f))
  if len(ids):need(i>0,'basis unchanged');ks.key_blocks[i].data.foreach_set('co',y.ravel())
  need(F(coords(ks.key_blocks[i],n))==row['new'],'independent stored shape key readback')
  expected['meshes'][m.name_full]['shape_keys']['blocks'][i]['coordinates']=row['new']
 need(len(changed)==proof['actualUniqueChangedVertices'] and int(shape.outside.sum())==proof['outsideScopeVerticesExact'],'exact all source scope unchanged')
 after=I.snapshot();need(after==expected,'all non-buttress editable scene inventory exact')
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 for q,w in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(H(q)==w,'original inputs untouched')
 report={**au,'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'sourceRig':'Fresh adaptive parent plus actual source-proven asymmetric four-buttress cambium refinement','actualFourButtressNativeSource':{'actualSourceProofSHA256':H(receipt),'nativeParentSHA256':a.master_sha,'nativeParentStockSHA256':a.stock_sha,'uniqueChangedWoodVertices':len(changed),'outsideWoodScopeExact':int(shape.outside.sum()),'originalOtherNativeSceneInventoryExact':True,'beforeInventorySHA256':I.jhash(before),'afterInventorySHA256':I.jhash(after),'actualNativeRootOpticPending':True},'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0}
 a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_FOUR_BUTTRESS_AUTHOR',H(a.out),H(a.report),flush=True)
if __name__=='__main__':main()
