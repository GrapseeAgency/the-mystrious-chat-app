#!/usr/bin/env python3
"""Exact future stock proof binding; one explicit native grant at a time."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';TOKEN='ROOT_GRANTED_EXACT_SEASONAL_NEUTRAL_INSPECT_OR_ONE_BEAUTY'
EXPECT={'revision-c3-7-cultivar-lamina-pigment': 'c63ececc36658ec33e50eb0f09d2f6c1766c8c98c48505473485613b97a8b066'}
PROBE=Q/'probe_seasonal_stock.py';BIND=Q/'NATIVE-REOPEN-PINS.json';GUARD=R/'src/bounded_native_entry.py';EXP=Q/'EXPECTED-STOCK-SEASONAL-READBACK.json'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(p):
 need(p.is_file() and not p.is_symlink(),'exact regular file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check(pin):
 need(R.name in EXPECT and sha(EXP)==EXPECT[R.name] and sha(BIND)==pin,'exact source expected+actual binding')
 e=json.loads(EXP.read_text());need(sha(Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json')==e['juvenileCambiumSupplementSHA256'] and sha(Q/'juvenile_native_checks.py')==e['juvenileNativeChecksSHA256'],'exact source-only additional stock checks');b=json.loads(BIND.read_text());n=e['nativeFileStem'];scene=R/'compressed-portable-v1'/(n+'.portable.blend');meta=R/'sanitized-v1'/(n+'.metadata-only.json');pack=R/'compressed-portable-v1'/(n+'.compression-only.json')
 need(e['sourceManifestSHA256']==b['sourceManifestSHA256'] and e['guardSHA256']==b['sourceGuardSHA256'] and e['executionClosureSHA256']==b['executionClosureSHA256'] and b['stockBlenderSHA256']==STOCK and b['expectedStockProofSHA256']==EXPECT[R.name] and b['localOnlyNoOpaqueTransfer'],'exact native source and local-only binding')
 need(sha(R/e['sourceManifestName'])==e['sourceManifestSHA256'] and sha(GUARD)==e['guardSHA256'] and sha(R/'EXECUTION-PINS.json')==e['executionClosureSHA256'] and sha(PROBE)==b['probeSHA256'] and sha(Path(__file__).resolve())==b['wrapperSHA256'] and sha(Q/'prepare_local_seasonal.py')==b['helperSHA256'],'exact source executable closure')
 need(sha(meta)==b['metadataOnlyReceiptSHA256'] and sha(pack)==b['compressionOnlyReceiptSHA256'] and sha(scene)==b['compactSHA256'] and scene.stat().st_size==b['compactBytes'],'exact local native portable chain')
 mm=json.loads(meta.read_text());pp=json.loads(pack.read_text());need(mm['sealedOriginalSHA256']==b['originalNativeSHA256'] and mm['candidateUncompressedNativeSHA256']==b['neutralRawSHA256'] and mm['bytesOutsideFieldUnchanged'] and pp['compressedSHA256']==b['compactSHA256'] and pp['fullDecodedBytesEqualNeutralRaw'] and pp['localOnlyNoPartsOrUpload'],'actual exact metadata/codec safety evidence')
 spec=importlib.util.spec_from_file_location('exact_guard',GUARD);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);w.pin_all();return e,b,scene,w
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','inspect','beauty'));p.add_argument('--pins-sha256',required=True);p.add_argument('--inspect-sha256');p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('whole','young-apex','anatomy','late-root','fruit-node'));a=p.parse_args()
 e,b,scene,w=check(a.pins_sha256);n=e['nativeFileStem'];out=R/'proof-native-seasonal'
 if a.operation=='preflight':
  need(all(v is None for k,v in vars(a).items() if k not in ('operation','pins_sha256')),'only read-only exact local preflight')
  print(json.dumps({'actualBindingSHA256':a.pins_sha256,'sourcePinsMatched':True,'nativeStarted':False,'compactSHA256':b['compactSHA256']},sort_keys=True));return 0
 need(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==STOCK and w.STOCK==STOCK,'separately coordinated same stock exact guard')
 need(out.is_dir() and not out.is_symlink(),'fresh exact isolated output')
 if a.operation=='inspect':
  need(a.inspect_sha256 is None and a.frame is None and a.shot is None,'independent native inspect never renders')
  stem=n+'.compact.inspect';budget=165;img=None
 else:
  need((a.frame,a.shot) in {(q['frame'],q['shot']) for q in e['nativeOpticalScopesAfterActualStockReadback']},'one exact source-linked optical scope; no previous full Copper root retry')
  ip=out/(n+'.compact.inspect.json');need(sha(ip)==a.inspect_sha256,'actual separate inspect proof exact');v=json.loads(ip.read_text())
  need(v['sourceSHA256']==b['compactSHA256'] and v['sourceUnchanged'] and v['allOriginalAndNewNativeStoredPoseFieldsExact'] and not v['actualRendered'] and a.frame in [q['frame'] for q in v['actualEvaluatedNativeFrames']]+[q['frame'] for q in v['actualSeasonalNativeInstanceFrames']]+[q['frame'] for q in v['actualNewJuvenileInstanceFrames']],'actual stock readback contains exact requested date')
  if e['species']=='copper-beech':need(len(v['actualRetainedSprayNativeDonors'])==4 and all(len(q['actualExactRetainedSprayInstances'])==4 for q in v['actualSeasonalNativeInstanceFrames'] if q['frame']>=470),'actual fully independently validated new retained spray native output')
  else:need(v['actualFruitNodeContinuity']['actualUniqueOriginalFlowerNodes']==99 and v['actualFruitNodeContinuity']['actualAllNativeFruitAndFlowerPointBasesExact'],'actual exact previous flower and current fruit native point fields')
  need({q['frame'] for q in v['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651} and all(q['actualCorrectOpenOrPreservedCurl'] for q in v['actualNativeLeafFoldFrameWitnesses']),'actual prior independent leaf fold geometry across source phases')
  stem=n+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')
 report=out/(stem+'.json');log=out/(stem+'.log')
 for q in (report,log,*([img] if img else [])):need(not q.exists() and not q.is_symlink(),'fresh exact proof path, no retry')
 argv=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(scene),'-P',str(PROBE),'--',a.operation,'--pins-sha256',a.pins_sha256,'--report',str(report),'--execution','BOUNDED_EXACT_SEASONAL_STOCK_PROBE']
 if img:argv+=['--inspect-sha256',a.inspect_sha256,'--frame',str(a.frame),'--shot',a.shot,'--out',str(img)]
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: original sole native lane occupied')
  e,b,scene,w=check(a.pins_sha256);need(sha(a.blender)==STOCK,'stock changed inside original sole lock');w.OUTPUT=out
  rc=w.run(argv,budget,log,'beauty-leader-neutral' if img else 'inspect-leader-neutral',report)
  if rc==0:
   z=json.loads(report.read_text());need(z['sourceSHA256']==b['compactSHA256'] and z['nativeLoaded'] and z['sourceUnchanged'] and sha(scene)==b['compactSHA256'],'exact actual native proof source')
   if img:need(z['actualRendered'] and z['pngSHA256']==sha(img) and z['renderedFrame']==a.frame and z['shot']==a.shot,'exact actual output PNG and scope')
   else:need(not z['actualRendered'] and z['allOriginalAndNewNativeStoredPoseFieldsExact'] and len(z['actualEvaluatedNativeFrames'])==len(e['nativeTopologyInspectFrames']) and len(z['actualSeasonalNativeInstanceFrames'])==len(e['nativeSeasonInstanceInspectFrames']) and z['actualCurrentNativeSeasonalFields']['actualChangedSeasonRowsVerified']==len(e['expectedCurrentSeasonalChangedRows']) and (e['species']=='copper-beech' or 'actualMatchedLateRootStage' in z),'actual all independent readback evidence')
  if rc==0 and not img:
   sq=json.loads((Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json').read_text());need(z['actualNewJuvenileStoredProof']['actualNewIndividualLeafRows']==sq['newJuvenileGroup']['pointCount'] and z['actualNewJuvenileStoredProof']['actualNativeNewSharedOriginalNurseryMesh'] and [q['frame'] for q in z['actualNewJuvenileInstanceFrames']]==sq['nativeJuvenileInspectFrames'] and len(z['actualStoredLocalCambialWitnesses'])==2 and len(next(q['actualLocalNativeContactWitnesses'] for q in z['actualEvaluatedNativeFrames'] if q['frame']==282))==2,'actual new localized juvenile and old connected root/fine branch evidence')
   if e['species']=='copper-beech':need(len(z['actualJuvenileRetainedDonors'])==6 and z['actualSelectiveJuvenileNativeInstanceProof']['actualRealSurvivingNativeBlades']==sq['actualYoungSpraySubsets']['sourceF267ExpectedRealBlades'],'actual juvenile selectively retained original leaf geometry')
   else:need(len(z['actualCultivarMatureNativeMaterial'])==4 and all(q['actualAllNativeSourceKeyValuesAndWiringExact'] for q in z['actualCultivarMatureNativeMaterial']),'actual mature cultivar pigment material curves and graph')
   need({q['frame'] for q in z['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651} and all(q['actualCorrectOpenOrPreservedCurl'] for q in z['actualNativeLeafFoldFrameWitnesses']),'actual independently evaluated all leaf fold stage donor meshes')
   if e['species']=='copper-beech':need(len(z['actualRetainedSprayNativeDonors'])==4 and all(len(q['actualExactRetainedSprayInstances'])==4 for q in z['actualSeasonalNativeInstanceFrames'] if q['frame']>=470),'actual native every selected retained donor and mature instance match')
   else:need(z['actualFruitNodeContinuity']['actualUniqueOriginalFlowerNodes']==99 and z['actualFruitNodeContinuity']['actualAllNativeFruitAndFlowerPointBasesExact'],'actual 99 physical paired fruit/bloom native base equality')
  return rc
if __name__=='__main__':sys.exit(main())
