#!/usr/bin/env python3
"""New local source lineage, exact stock-passed C3.10-L geometry and leaf
mass/ground graph; only same 260 source root03 positions + historically
measured bark axial field, no redraw or original edits."""
from pathlib import Path
import argparse,json,resource,sys,time,copy
import numpy as np
import bpy
Q=Path(__file__).resolve().parent;D=Q.parent;sys.path.insert(0,str(Q))
from actual_parent_binding import H,J,need,check_parent,STEM,HIST
from parent_scene_source_inventory import snapshot,verify,jhash
import hashlib
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def C(seq,n):
 x=np.empty(n*3,dtype='<f4');seq.foreach_get('co',x);return x.reshape(n,3)
def attr(m,name,n):
 a=m.attributes[name];need(a.domain=='POINT' and a.data_type=='FLOAT_VECTOR' and len(a.data)==n,'original physical bark local coordinate field');v=np.empty(n*3,dtype='<f4');a.data.foreach_get('vector',v);return a,v.reshape(n,3)
def status(stage,**kw):print('RARE_TREE_V1 '+json.dumps({'stage':stage,**kw},sort_keys=True),flush=True)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--parent-binding-sha256',required=True);p.add_argument('--parent-stock-sha256',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=('BOUNDED_EXACT_C310L_LOCAL_ROOT03_CREST_AUTHOR_ONLY',),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 FILE,A,S,b,s=check_parent(a.parent_binding_sha256,a.parent_stock_sha256)
 need(D.name=='revision-c3-10-1-l-exact-c310l-local-root-crest' and bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==FILE and all(x.parent==D/'deliver' and not x.exists() and not x.is_symlink() for x in (a.out,a.report)),'exact distinct local source and fresh output')
 f=J(Q/'EXACT-LOCAL-ROOT03-CREST-FIXTURES.json');pol=J(HIST/'src/ROOT03-EXPOSED-CREST-POLICY.json')
 need(H(HIST/'SOURCE-CHECKPOINT-C3-10-1.json')==f['priorFullC3101SourceManifestSHA256'] and H(HIST/'src/ROOT03-EXPOSED-CREST-POLICY.json')==f['priorFullC3101RootPolicySHA256'] and pol['actualAffectedSourceNewContacts']==f['actualPriorHalfFrameNewSourceContacts']==0 and pol['actualAffectedSourceInterkeyHalfFrameContactProofSHA256']==f['actualPriorHalfFrameContactProofSHA256'] and f['actualAllOriginalAerialOrganOwnersAndClocksUnchanged'],'historical exact all-life source proof retained')
 sc=bpy.context.scene;need(sc.camera.name=='Main lifecycle portrait' and sc.frame_start==1 and sc.frame_end==672 and sc.frame_current==1 and sc.render.fps==24 and not bpy.data.libraries and not any(x.source=='FILE' for x in bpy.data.images),'same original native clock camera and offline source')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;ks=m.shape_keys;N=99506;idx=np.asarray(f['actualOriginalRootSourceVertexIndices'],int);dates=f['actual35OriginalSourceDates'];need(len(m.vertices)==N and len(idx)==260 and len(ks.key_blocks)==35 and len(dates)==35 and len(set(idx))==len(idx),'actual same original indexed rooted wood scope')
 xyz=Q/f['actualSparseSourceCSV'];bk=Q/f['actualBarkSparseCSV'];need(H(xyz)==f['actualSparseSourceCSVsha256'] and H(bk)==f['actualBarkSparseCSVsha256'],'exact measured source sparse coordinate fields')
 v=np.loadtxt(xyz,dtype='<f4',delimiter=',',ndmin=2).reshape(35,260,3);w=np.loadtxt(bk,dtype='f8',delimiter=',',ndmin=2);bi=w[:,0].astype(int);bn=w[:,1:].astype('<f4');need(F(v)==f['actualExactSparseSourceCoordinateSHA256'] and bi.tolist()==f['actualBarkChangedOriginalVertices'] and F(bn)==f['actualBarkSparseCoordinatesSHA256'],'exact measured source float32 geometry and bark field')
 before=snapshot();expect=copy.deepcopy(before);oldhash=jhash(before);oldkeys=expect['meshes'][m.name_full]['shape_keys']['blocks'];outside=np.ones(N,bool);outside[idx]=False;records=[]
 for j,date in enumerate(dates):
  k=ks.key_blocks[j];old=C(k.data,N);oldh=F(old);need(oldh==oldkeys[j]['coordinates']==f['actualOldFullOriginalWoodHashes'][str(date)],'current actual old source geometry exact')
  out=old.copy();out[idx]=v[j];newh=F(out);need(newh==f['actualNewFullOriginalWoodHashes'][str(date)] and np.array_equal(old[outside],out[outside]),'new historical exact actual local root03 geometry source')
  count=int(np.count_nonzero(np.any(old!=out,axis=1)))
  if count:
   need(j>0 and date>1,'original native initial mesh geometry unchanged');k.data.foreach_set('co',out.ravel());need(F(C(k.data,N))==newh,'actual native shape source readback')
  oldkeys[j]['coordinates']=newh;records.append({'actualSourceDate':date,'actualOldNativeShapeSHA256':oldh,'actualNewNativeShapeSHA256':newh,'actualChangedLocalRows':count,'actualOutsideWoodSourceRowsExact':int(outside.sum())})
 name='Bark local axial grain coordinates';attr0,prior=attr(m,name,N);need(F(prior)==f['actualOldBarkFieldSHA256'],'exact old native local axial bark field')
 new=prior.copy();new[bi]=bn;need(F(new)==f['actualNewBarkFieldSHA256'],'exact previously physically measured compatible root crest bark field')
 attr0.data.foreach_set('vector',new.ravel());need(F(attr(m,name,N)[1])==f['actualNewBarkFieldSHA256'],'actual new stored exact local axial bark field');expect['meshes'][m.name_full]['attributes'][name]['sha256']=f['actualNewBarkFieldSHA256']
 proof=verify(expect,{});proof.pop('actualFiveOriginalSourceRepresentativeVisualGraphsOnlyReplaced');proof.pop('actualLegacyOriginalGraphsAndModifiersPreservedDisabled')
 proof.update({'actualExactParentNativeInventorySHA256':oldhash,'actualCurrentExpectedNativeInventorySHA256':proof['actualOriginalSourceInventorySHA256'],'actualOriginalOtherSourceModelExact':True,'actualRootScope':'root/03','actualOriginalChangedRootRotationVertexScope':260,'actualAllOtherWoodSourceRowsExact':99246,'actualAll35NewExactNativeSourceKeys':records,'actualNewNativeBarkSourceSHA256':f['actualNewBarkFieldSHA256'],'actualOldNativeBarkSourceSHA256':f['actualOldBarkFieldSHA256'],'actualBarkChangedLocalSourceRows':len(bi),'actualHistoricalRootOnlySourceProofSHA256':f['actualPriorHalfFrameContactProofSHA256'],'actualExactCurrentC310LParentStockSHA256':a.parent_stock_sha256,'actualExactCurrentC310LParentBindingSHA256':a.parent_binding_sha256,'actualExactCurrentC310LParentCompactSHA256':b['compactSHA256'],'actualOriginalLeafTransferGraphsAndSoilCameraPreserved':True,'nativeIndependentCurrentRootOpticalAndEvaluationPending':True})
 auth=J(A);model=auth['model'];model['historicalParentConstructionReceiptsScope']='Inherited historical actual C3.10-L leaf source/wood receipts are before this exact local root03 crest geometry and bark axial-field change. Current physical scope and native source inventory are explicitly recorded.'
 model['actualComposablePhysicalRoot03CrestContinuity']=proof
 # New metadata describes actual current geometry; old material system stays.
 wood['collar topology']='Original real indexed welded roots and aerial scaffold preserved. Root03 only follows independently measured host aperture and soil crest, with original buried outer shaft fixed. Existing physical living/fallen leaf graphs untouched.'
 sc['true local root03 crest']='C3.10.1-L existing exact stocked tree with the same actual measured root03 crest geometry and exact bark axis field. Root03 original contact proof and complete existing leaf source retained.'
 need(H(FILE)==b['compactSHA256'] and H(S)==a.parent_stock_sha256 and H(A)==b['actualAuthorReceiptSHA256'],'original current native parent remains unchanged')
 status('actual_exact_local_root03_geometry_and_bark_readback',elapsedSeconds=round(time.monotonic()-t,3),rootScope=260,barkRows=len(bi))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 sha=H(a.out);report={**auth,'model':model,'sourceRig':'Exact C3.10-L actual stock-passed native same tree, composable historically source-proven C3.10.1 physical root03 crest; no redraw','nativeSceneSHA256':sha,'nativeSceneBytes':a.out.stat().st_size,'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0,'note':'Actual local root and bark source with exact original other native data. New stock and optical still pending.'}
 with a.report.open('x') as h:json.dump(report,h,sort_keys=True,indent=2);h.write(chr(10))
 status('saved_exact_local_root03_crest',sceneSHA256=sha,bytes=a.out.stat().st_size,elapsedSeconds=round(time.monotonic()-t,3))
if __name__=='__main__':main()
