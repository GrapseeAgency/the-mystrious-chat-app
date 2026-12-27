#!/usr/bin/env python3
"""Read-only actual native input, in-memory reproduction of the original
282 exact relative source paths using already sorted explicit point data without Blender FCurve.update() deduplication.
Observe actual failed points and actual evaluation, no render/master save.
This is a diagnostic only, not an adaptive author or stock acceptance."""
import argparse,hashlib,json,sys,time,resource
from pathlib import Path
import bpy,numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'));import parent_scene_source_inventory as I
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','stock','adaptive','prior-diagnostic','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','prior-diagnostic-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master,'actual exact native input')
 for q,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(q.resolve().is_relative_to(S) and H(q)==h,'actual current independent native custody')
 st=J(a.stock);au=J(a.author);need(st['stage']=='root-leaf-transfer' and st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha and au['nativeSceneSHA256']==a.master_sha,'actual independent root+leaf parent')
 need(a.prior_diagnostic.resolve().is_relative_to(S) and H(a.prior_diagnostic)==a.prior_diagnostic_sha,'actual observed prior native key insertion and update failure')
 prev=J(a.prior_diagnostic);need(prev['actualParentMasterSHA256']==a.master_sha and prev['actualParentIndependentStockSHA256']==a.stock_sha and prev['actualSourceProofSHA256']=='7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b' and len(prev['actualOriginalInsertionMismatches'])==3 and len(prev['actualDirectExactKeyPointMismatches'])==3 and not prev['actualDirectPointAndEvaluationPass'] and not prev['nativeSaved'] and not prev['nativeRendered'],'actual same-parent deduplicating insertion and update failure retained')
 need(not a.report.exists() and a.report.parent.resolve().is_relative_to(S),'actual fresh diagnostic receipt')
 proof=a.adaptive/'NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json';csv=a.adaptive/'NEW-JUVENILE-ADAPTIVE-MATERIAL-KEYS.csv';need(H(proof)=='7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b' and H(csv)=='7965072f5654e82b9e41e0ad1f2a7cde74b98d2baa0012ce9c182a70bbc2b7da','exact 282 original adaptive source keys')
 V=J(proof);times=np.asarray(V['actualRelativeCorrectionKeyTimes'],dtype='<f4');ii=np.asarray(V['actualChangedOriginalRows'],int);v=np.loadtxt(csv,dtype='<f4',delimiter=',',ndmin=2).reshape(len(times),len(ii),3)
 need(len(times)==282 and np.all(np.diff(times)>0) and times[0]==1,'exact source adaptive times')
 o=bpy.data.objects['Attachment cloud • juvenile node leaf'];m=o.data;ks=m.shape_keys;need(len(m.vertices)==439 and ks.use_relative and len(ks.key_blocks)==35,'actual original actor shape source');basis=np.empty((len(m.vertices),3),dtype='<f4');ks.key_blocks[0].data.foreach_get('co',basis.ravel());need(F(basis)==V['actualOriginalPointBasisSHA256'],'original actual relative basis')
 action=ks.animation_data.action;old=I.animation(ks.animation_data);base=ks.key_blocks[0];paths={};blocks=[]
 for j,fr in enumerate(times):
  xy=basis.copy();xy[ii]=v[j];need(F(xy)==V['actualFullRelativeKeyCoordinateHashes'][j],'exact actual new source material key')
  k=o.shape_key_add(name=f'Primary living material station {j:03d}',from_mix=False);k.relative_key=base;k.data.foreach_set('co',xy.ravel());blocks.append(k)
  witness=([(float(times[j-1]),0.)] if j else [])+[(float(fr),1.)]+([(float(times[j+1]),0.)] if j+1<len(times) else [])
  paths[k.path_from_id('value')]=witness
 bad=prev['actualOriginalInsertionMismatches'];beforecurves=prev['actualOriginalInsertionCurveCount']
 need(I.animation(ks.animation_data)==old,'actual existing source curves exact after adding unanimated relative keys')
 bad_direct=[];curves={}
 for path,wanted in paths.items():
  c=action.fcurves.new(data_path=path,index=0);c.keyframe_points.add(len(wanted));arr=np.asarray(wanted,dtype='<f4');c.keyframe_points.foreach_set('co',arr.ravel())
  for k in c.keyframe_points:k.interpolation='LINEAR'
  # Source positions are already strictly sorted. update() is deliberately
  # not called: actual prior native evidence shows it deduplicates close
  # points. LINEAR evaluation uses the point co, not Bezier handles.
  got=np.asarray([tuple(map(float,k.co)) for k in c.keyframe_points],dtype='<f4')
  if not np.array_equal(got,arr) or not all(k.interpolation=='LINEAR' for k in c.keyframe_points):bad_direct.append({'path':path,'expected':arr.tolist(),'actual':got.tolist(),'interpolation':[k.interpolation for k in c.keyframe_points]})
  curves[path]=c
 need(len(curves)==282,'all new actual independent explicit FCurve entries')
 exact_evals=[];maximum=0.;samples=np.sort(np.r_[times,(times[:-1]+times[1:])*.5])
 for path,wanted in paths.items():
  w=np.asarray(wanted,dtype=float);e=np.interp(samples,w[:,0],w[:,1]);v0=np.asarray([curves[path].evaluate(float(f)) for f in samples]);err=float(np.max(abs(v0-e)));maximum=max(maximum,err)
  if err>2e-6:
   badidx=np.flatnonzero(abs(v0-e)>2e-6)
   exact_evals.append({'path':path,'maximum_error':err,'bad_samples':[{'frame':float(samples[i]),'actual':float(v0[i]),'expected':float(e[i])} for i in badidx[:16]]})
 # Actual scene frame evaluation of near-key clusters without a save.
 # Source key value controls directly read from the loaded actor datablock.
 close=np.flatnonzero(np.diff(times)<.01);frame_witnesses=[];sc=bpy.context.scene
 for i in sorted(set(z for i in close for z in (int(i),int(i)+1))):
  for fr in (float(times[i]),float((times[i]+times[min(i+1,len(times)-1)])*.5)):
   sc.frame_set(int(fr),subframe=fr-int(fr));vals=np.asarray([float(k.value) for k in blocks]);expected=np.asarray([np.interp(fr,np.asarray(paths[k.path_from_id('value')])[:,0],np.asarray(paths[k.path_from_id('value')])[:,1]) for k in blocks])
   frame_witnesses.append({'frame':fr,'actual_nonzero_keys':[(j,float(v)) for j,v in enumerate(vals) if abs(v)>1e-6],'expected_nonzero_keys':[(j,float(v)) for j,v in enumerate(expected) if abs(v)>1e-6],'actual_max_error':float(abs(vals-expected).max())})
 old_after=[v for v in I.animation(ks.animation_data)['curves'] if v['path'] not in paths];need(old_after==old['curves'],'all original old source animation curves exact')
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.stock)==a.stock_sha,'original files untouched')
 out={'kind':'Actual current native in-memory source relative insertion diagnostic only, no native save or render','actualParentMasterSHA256':a.master_sha,'actualParentIndependentStockSHA256':a.stock_sha,'actualSourceProofSHA256':H(proof),'actualSourceRelativeKeyCount':len(times),'actualOriginalInsertionCurveCount':beforecurves,'actualOriginalInsertionMismatches':bad,'actualPriorFailedDiagnosticSHA256':H(a.prior_diagnostic),'actualConstructionMethod':'sorted explicit point co and LINEAR, no FCurve.update() or deduplicating insert','actualDirectExactKeyPointMismatches':bad_direct,'actualDirectFCurveEvaluationSamplesPerCurve':len(samples),'actualDirectFCurveMaximumEvaluationError':maximum,'actualDirectFCurveEvaluationViolations':exact_evals,'actualNearKeyClusterSceneValueWitnesses':frame_witnesses,'actualDirectPointAndEvaluationPass':not bad_direct and not exact_evals and all(v['actual_max_error']<=2e-6 for v in frame_witnesses),'actualOriginalCurveInventoryExact':True,'originalSourceUnchanged':True,'nativeSaved':False,'nativeRendered':False,'wallSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_ADAPTIVE_NO_DEDUP_DIAGNOSTIC',H(a.report),out['actualDirectPointAndEvaluationPass'],flush=True)
if __name__=='__main__':main()
