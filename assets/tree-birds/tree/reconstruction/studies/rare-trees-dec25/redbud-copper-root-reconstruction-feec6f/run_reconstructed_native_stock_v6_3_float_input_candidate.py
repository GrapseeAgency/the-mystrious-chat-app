#!/usr/bin/env python3
"""Root-coordinated one native stock slot for a newly rebuilt specimen.
Uses the previously reviewed, exact original independent offline child and
original limits unchanged, does not launch anything on import.
"""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
PROBE='5e35c44d54dda72a4e8516ea0847340ed55ff580ea27362156bfc005ea593852'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_NATIVE_STOCK_ONLY'
BASE={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e'),
      'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab')}
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):
 need(p.is_absolute() and p.is_file() and not p.is_symlink() and digest(p)==h,'exact source missing/mismatch: '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('species',choices=BASE);p.add_argument('--master',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--author',type=Path,required=True);p.add_argument('--author-sha',required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--stage',choices=('base','root-refined','four-sector','root-leaf-transfer','root-detached-transfer','four-sector-detached-transfer','redbud-primary-adaptive','redbud-four-buttress'),default='base');p.add_argument('--float-input-diagnostic',type=Path);p.add_argument('--float-input-diagnostic-sha');p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and not a.out.is_symlink() and a.out.resolve().is_relative_to(ROOT/a.species),'isolated fresh stock output')
 need(a.master.resolve().is_relative_to(ROOT/a.species) and a.author.resolve().is_relative_to(ROOT/a.species),'current source outside species')
 need(a.master.suffix=='.blend' and a.author.suffix=='.json','current source type')
 guard=ROOT/a.species/BASE[a.species][0]/'src/bounded_native_entry.py';exact(guard,BASE[a.species][1])
 spec=importlib.util.spec_from_file_location('original_bounded_source',guard);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.pin_all()
 probe=HERE/'probe_reconstructed_native_stock_v6_3_float_input_candidate.py'
 exact(probe,PROBE);exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha)
 if a.stage=='redbud-primary-adaptive':
  need(a.float_input_diagnostic and a.float_input_diagnostic_sha and a.float_input_diagnostic.resolve().is_relative_to(ROOT/a.species),'actual same saved source diagnosis required');exact(a.float_input_diagnostic,a.float_input_diagnostic_sha);d=json.loads(a.float_input_diagnostic.read_text());need(d['actualMasterSHA256']==a.master_sha and d['actualAuthorSHA256']==a.author_sha and d['actualNativeRepresentationDiagnosisPass'] and d['actualSavedInventoryMatchesAuthor'] and d['actualAll282SavedPointsAndLinearSourceExact'] and not d['actualAuthorNativeRepresentableSampleViolations'] and not d['actualNativeReturnParityViolations'] and d['originalSourceUnchanged'] and not d['nativeSaved'] and not d['nativeRendered'],'actual exact same-source saved native diagnostic pass')
 else:need(not a.float_input_diagnostic and not a.float_input_diagnostic_sha,'diagnosis only for primary adaptive current saved scene')

 if a.stage in ('root-refined','root-leaf-transfer','root-detached-transfer'):
  if a.species=='rising-sun-redbud':p0=ROOT/a.species/'revision-c3-10-1-aperture-root-crest/src/ROOT03-EXPOSED-CREST-POLICY.json';h0='c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5'
  else:p0=ROOT/a.species/'revision-c2-11-1-physical-root-aperture-receipt-key-fix/src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json';h0='65e23145a80e0b91d4b8e0e8d22742eeb458547c1505f6c27d4942ff8ed2dbbf'
  exact(p0,h0)
 if a.stage in ('four-sector','four-sector-detached-transfer'):
  need(a.species=='copper-beech','four-sector actual specific Copper source');exact(HERE/'COPPER-FOUR-SECTOR-BASAL-SOURCE.json','60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2')
 if a.stage in ('root-leaf-transfer','redbud-primary-adaptive','redbud-four-buttress'):
  need(a.species=='rising-sun-redbud','same-source direct leaf Redbud');exact(HERE/'REDBUD-LEAF-FIELD-REPLAY.json','48a9dc3915f1d7efe5fad6018985856ae68c64870d6eeb72fe15c059e2f267fa');exact(ROOT/a.species/'revision-c3-10-actual-leaf-flight-and-soil/src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json','4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3')
 if a.stage in ('root-detached-transfer','four-sector-detached-transfer'):
  need(a.species=='copper-beech','same-source direct petiole Copper');exact(HERE/'COPPER-DETACHED-FIELD-REPLAY.json','cf4090072e5dbd50532954c7c8f343147b595188b96529996ad26f694eb0385b');exact(ROOT/a.species/'revision-c2-10-2-exact-c29-local-transfer-patch/src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json','fb7aebb8572c75c4141ab8b999b81ff33d01643865e987ba05d3457feebb4483')
 if a.stage in ('redbud-primary-adaptive','redbud-four-buttress'):
  need(a.species=='rising-sun-redbud','actual primary source Redbud');exact(HERE/'REDBUD-NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json','7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b');exact(ROOT/a.species/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json','f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba')
 if a.stage=='redbud-four-buttress':exact(HERE/'REDBUD-FOUR-BUTTRESS-SOURCE-V3.json','f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449')
 receipt=a.out/'actual-native-stock.json';log=a.out/'actual-native-stock.log'
 need(not receipt.exists() and not log.exists(),'fresh output only')
 g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  g.pin_all();exact(probe,PROBE);exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha)
  cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(probe),'--','--species',a.species,'--stage',a.stage,'--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--report',str(receipt)]
  if a.float_input_diagnostic:exact(a.float_input_diagnostic,a.float_input_diagnostic_sha);cmd+=['--float-input-diagnostic',str(a.float_input_diagnostic),'--float-input-diagnostic-sha',a.float_input_diagnostic_sha]
  return g.run(cmd,165,log,'reconstructed-independent-native-stock-v6.3-actual-float-input-representation',receipt)
if __name__=='__main__':sys.exit(main())
