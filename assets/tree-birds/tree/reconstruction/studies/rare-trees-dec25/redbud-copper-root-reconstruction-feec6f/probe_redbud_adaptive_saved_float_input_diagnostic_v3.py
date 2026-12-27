#!/usr/bin/env python3
"""Read-only actual saved V3 Redbud adaptive source. Diagnose native
FCurve frame input representation against original exact source knots
and author's representable midpoint test, without changing any source
clock, tolerance or saved artist asset. No render or native save.
"""
import argparse,hashlib,json,resource,sys,time
from pathlib import Path
import bpy,numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'));import parent_scene_source_inventory as I
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(v):return hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','failed-log','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','failed-log-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and np.__version__=='1.24.3' and Path(bpy.data.filepath)==a.master,'actual exact current native runtime')
 for f,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.failed_log,a.failed_log_sha)):need(f.resolve().is_relative_to(S) and H(f)==h,'exact actual saved source and actual failed stock log')
 need('actual reopened full exact adaptive FCurve evaluation Primary living material station 136' in a.failed_log.read_text(),'actual specific stock failure reproduced as evidence')
 au=J(a.author);model=au['model']['actualFreshPrimaryCambialAdaptiveMaterial'];need(au['nativeSceneSHA256']==a.master_sha and model['actualAdaptiveConstructionMethod']=='sorted explicit point co and LINEAR, no FCurve.update() or deduplicating insert' and model['actualDirectAdaptiveFCurveEvaluationSamplesPerCurve']==563 and model['actualDirectAdaptiveFCurveMaximumEvaluationError']<=2e-6,'actual exact author candidate with no-update source clock')
 proof=HERE/'REDBUD-NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json';need(H(proof)=='7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b','actual exact original adaptive source schedule')
 V=J(proof);times=np.asarray(V['actualRelativeCorrectionKeyTimes'],dtype='<f4');need(len(times)==282 and np.array_equal(times.astype(float),np.asarray(V['actualRelativeCorrectionKeyTimes'],float)),'all original source knots exactly representable as authored')
 # V6.2 stock computed a float64 theoretical midpoint, whereas the
 # original native author used exactly representable float32 test times.
 # Observe the actual persisted curve responses to BOTH requests.
 t64=times.astype(float);samples64=np.sort(np.r_[t64,(t64[:-1]+t64[1:])*.5]);samples32=np.sort(np.r_[times,(times[:-1]+times[1:])*.5]);need(len(samples64)==len(samples32)==563 and np.array_equal(samples64.astype('<f4'),samples32),'same source samples and actual native representable input domain')
 o=bpy.data.objects['Attachment cloud • juvenile node leaf'];m=o.data;ks=m.shape_keys;oldcount=len(ks.key_blocks)-282;need(oldcount==35 and ks.use_relative,'actual original relative actor source topology')
 inv=I.jhash(I.snapshot());action=ks.animation_data.action;blocks=list(ks.key_blocks)[oldcount:];tables=[];bad64=[];bad32=[];parity=[];max64=max32=maxreturn=0.;keys=[]
 for j,k in enumerate(blocks):
  need(k.name==f'Primary living material station {j:03d}' and k.relative_key==ks.key_blocks[0],'actual original adaptive station source identity')
  v=np.empty((len(m.vertices),3),dtype='<f4');k.data.foreach_get('co',v.ravel());need(F(v)==V['actualFullRelativeKeyCoordinateHashes'][j],'actual saved adaptive coordinates exact')
  cs=[c for c in action.fcurves if c.data_path==k.path_from_id('value')];need(len(cs)==1,'original actual saved FCurve source path')
  c=cs[0];w=([(float(times[j-1]),0.)] if j else [])+[(float(times[j]),1.)]+([(float(times[j+1]),0.)] if j+1<len(times) else [])
  w=np.asarray(w,dtype=float);tables.append(w);got=np.asarray([tuple(map(float,q.co)) for q in c.keyframe_points],dtype='<f4');need(np.array_equal(got,w.astype('<f4')) and all(q.interpolation=='LINEAR' for q in c.keyframe_points),'actual persisted exact source points and interpolation')
  e64=np.interp(samples64,w[:,0],w[:,1]);e32=np.interp(samples32.astype(float),w[:,0],w[:,1]);g64=np.asarray([c.evaluate(float(x)) for x in samples64]);g32=np.asarray([c.evaluate(float(x)) for x in samples32]);d64=float(np.max(abs(g64-e64)));d32=float(np.max(abs(g32-e32)));dreturn=float(np.max(abs(g64-g32)));max64=max(max64,d64);max32=max(max32,d32);maxreturn=max(maxreturn,dreturn)
  def rows(g,e):
   return [{'requestedTheoreticalFrame':float(samples64[i]),'actualRepresentableFrame':float(samples32[i]),'actualNativeReturned':float(g[i]),'expectedValue':float(e[i]),'actualError':float(abs(g[i]-e[i]))} for i in np.flatnonzero(abs(g-e)>2e-6)]
  if d64>2e-6:bad64.append({'path':c.data_path,'station':j,'maxError':d64,'actualSourcePoints':w.tolist(),'samples':rows(g64,e64)})
  if d32>2e-6:bad32.append({'path':c.data_path,'station':j,'maxError':d32,'actualSourcePoints':w.tolist(),'samples':rows(g32,e32)})
  if dreturn!=0.:parity.append({'station':j,'maxActualReturnDifference':dreturn})
  keys.append({'station':j,'actualCurvePointCount':len(c.keyframe_points),'actualAllPointsAndLinearExact':True})
 scene=bpy.context.scene;frames=set()
 for item in bad64:
  for z in item['samples']:frames.add(z['requestedTheoreticalFrame'])
 # Always include the exact three close knots and their midpoints, and
 # the actual failing station 136 theoretical midpoint.
 for i in (136,176,177,178):
  frames.add(float(t64[i]));frames.add(float((t64[i]+t64[i+1])*.5))
 # Bound live scene checks at representative actual violating inputs;
 # full 282×563 curve readback above is exhaustive.
 scene_samples=[]
 for f in sorted(frames)[:24]:
  scene.frame_set(int(f),subframe=f-int(f));actual=float(scene.frame_current_final);vals=np.asarray([float(k.value) for k in blocks]);e=np.asarray([np.interp(actual,w[:,0],w[:,1]) for w in tables]);err=float(np.max(abs(vals-e)));scene_samples.append({'requestedTheoreticalFrame':f,'actualNativeSceneFinalFrame':actual,'actualRepresentableFloat32Frame':float(np.float32(f)),'actualMaximumSceneValueErrorAtNativeFrame':err,'actualNonzeroKeys':[(i,float(v)) for i,v in enumerate(vals) if abs(v)>1e-6],'expectedNonzeroKeys':[(i,float(v)) for i,v in enumerate(e) if abs(v)>1e-6]})
 scene.frame_set(1,subframe=0.);need(H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.failed_log)==a.failed_log_sha,'actual original persisted files remain untouched')
 out={'kind':'Actual read-only persisted adaptive native FCurve source diagnostic: exact points and interpolation, exact native representable midpoint domain versus V6.2 unrepresentable theoretical request, same 2e-6 threshold; no native save/render','actualMasterSHA256':a.master_sha,'actualAuthorSHA256':a.author_sha,'actualFailedV62StockLogSHA256':a.failed_log_sha,'actualSourceProofSHA256':H(proof),'actualAll282SavedPointsAndLinearSourceExact':True,'actualSavedCurveSourceRows':keys,'actualSavedFullInventorySHA256':inv,'actualAuthorFullInventorySHA256':model['actualCurrentSourceInventorySHA256'],'actualSavedInventoryMatchesAuthor':inv==model['actualCurrentSourceInventorySHA256'],'actualAll563SampleRequestsSameAfterFloat32Representation':True,'actualTheoreticalFloat64SampleViolations':bad64,'actualAuthorNativeRepresentableSampleViolations':bad32,'actualNativeReturnParityViolations':parity,'actualMaximumTheoreticalExpectedError':max64,'actualMaximumAuthorRepresentableExpectedError':max32,'actualMaximumNativeReturnDifferenceBothRequests':maxreturn,'actualRealSceneFrameWitnesses':scene_samples,'actualNativeRepresentationDiagnosisPass':bool(bad64) and any(x['station']==136 for x in bad64) and not bad32 and not parity and all(x['actualMaximumSceneValueErrorAtNativeFrame']<=2e-6 for x in scene_samples),'originalSourceUnchanged':True,'nativeSaved':False,'nativeRendered':False,'wallSeconds':round(time.monotonic()-start,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 need(not a.report.exists() and a.report.parent.resolve().is_relative_to(S),'fresh actual diagnostic receipt');a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_REDBUD_SAVED_FLOAT_INPUT_DIAGNOSTIC',H(a.report),out['actualNativeRepresentationDiagnosisPass'],flush=True)
if __name__=='__main__':main()
