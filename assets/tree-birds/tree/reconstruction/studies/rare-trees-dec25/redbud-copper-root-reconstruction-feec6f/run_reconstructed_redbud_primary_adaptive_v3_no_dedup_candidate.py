#!/usr/bin/env python3
"""One bounded native fresh primary cambium+source adaptive material author.
Native parent must independently reopen fresh root+leaf composition.
"""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
PATCH='85f16802b4fa249ceff790ce54155c451ee501ee8e3ef59cbdbadd411a2ed192'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PRIMARY_ADAPTIVE_V3_NO_DEDUP_AUTHOR_ONLY'
PINS={
 'revision-c3-10-l-exact-c39-local-leaf-transfer/src/parent_scene_source_inventory.py':'f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804',
 'revision-c3-10-1-aperture-root-crest/src/ROOT03-EXPOSED-CREST-POLICY.json':'c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5',
 'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json':'f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba',
 'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json':'4d8e96b29825ba2075d38d7c7750c22b7b5840f036328a5216626b275893ba80',
 'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/PRIMARY-EXACT-JUVENILE-LEAF-MATERIAL-TRANSFER-ROWS.csv':'538e49f6630802b6a1cc49c0c990fbe9e7b843c36d338563b3bc4c789bd86e9b',
 'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/PRIMARY-EXACT-flower-cluster-0.csv':'b5829445dbe9f432f8f9444b2a5dfdcda0e4abea00d3b71ac2845496589ecfec',
 'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/PRIMARY-EXACT-flower-cluster-1.csv':'468933039810a1485a4dd9173a6bffbc5af83f984443f8a3f9a7120faa50acfd',
 'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/PRIMARY-EXACT-flower-cluster-2.csv':'329368146c5ebe1e5db2231ac281c5da559f9db2b741ff51be93869f47ca028a'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact current source pin '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser()
 for k in ('master','author','stock','wood-fixture-root','adaptive-fixture-root','diagnostic','blender','out'):p.add_argument('--'+k,type=Path,required=True)
 for k in ('master-sha','author-sha','stock-sha','diagnostic-sha'):p.add_argument('--'+k,required=True)
 p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and a.out.resolve().is_relative_to(S) and not a.out.is_symlink(),'fresh Redbud local output')
 for q in (a.master,a.author,a.stock,a.wood_fixture_root,a.adaptive_fixture_root,a.diagnostic):need(q.resolve().is_relative_to(S),'actual source outside species')
 gpath=S/'revision-c3-9-true-root-collar-continuity/src/bounded_native_entry.py';exact(gpath,'0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e')
 spec=importlib.util.spec_from_file_location('original_bounded_source',gpath);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 patch=HERE/'patch_reconstructed_redbud_primary_adaptive_v3_no_dedup_candidate.py'
 def pins():
  g.pin_all();exact(patch,PATCH);exact(a.blender,BINARY);exact(a.master,a.master_sha);exact(a.author,a.author_sha);exact(a.stock,a.stock_sha)
  for path,h in PINS.items():exact(S/path,h)
  exact(a.wood_fixture_root/'PRIMARY-EXACT-PER-DATE-WOOD-ROWS.csv','7d00b8884a819135b76ef890ded9e2091d1e2be84dde30e2a3e6b13b045ae43b')
  exact(a.wood_fixture_root/'PRIMARY-EXACT-LOCAL-BARK-COORDINATES.csv','2f6f20431b78268a847f910d8111c2c8f58db40588aa2b1878f192ba45607cb0')
  exact(a.adaptive_fixture_root/'NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json','7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b')
  exact(a.adaptive_fixture_root/'NEW-JUVENILE-ADAPTIVE-MATERIAL-KEYS.csv','7965072f5654e82b9e41e0ad1f2a7cde74b98d2baa0012ce9c182a70bbc2b7da')
  exact(a.adaptive_fixture_root/'NEW-JUVENILE-PRIMARY-DETACHED-FIELDS.csv','5f6a4af2a702e70c8f460f96aa0fa6d5fe82b7f0b22fd4c15f45415250e8030a')
  exact(a.diagnostic,a.diagnostic_sha);d=json.loads(a.diagnostic.read_text());need(d['actualParentMasterSHA256']==a.master_sha and d['actualParentIndependentStockSHA256']==a.stock_sha and d['actualSourceProofSHA256']=='7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b' and len(d['actualOriginalInsertionMismatches'])==3 and d['actualConstructionMethod']=='sorted explicit point co and LINEAR, no FCurve.update() or deduplicating insert' and d['actualPriorFailedDiagnosticSHA256'] and not d['actualDirectExactKeyPointMismatches'] and not d['actualDirectFCurveEvaluationViolations'] and d['actualDirectFCurveEvaluationSamplesPerCurve']==563 and d['actualDirectPointAndEvaluationPass'] and not d['nativeSaved'] and not d['nativeRendered'] and d['originalSourceUnchanged'],'actual same-parent native mismatch diagnosis and direct evaluation must pass before author')
 pins();stem='Rising-Sun-Redbud-Fresh-Primary-Cambial-Adaptive-Material';native=a.out/(stem+'.blend');report=a.out/(stem+'.author.json');log=a.out/(stem+'.author.log')
 need(all(not q.exists() and not q.is_symlink() for q in (native,report,log)),'fresh output')
 g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  pins()
  cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(patch),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--wood-fixture-root',str(a.wood_fixture_root),'--adaptive-fixture-root',str(a.adaptive_fixture_root),'--diagnostic',str(a.diagnostic),'--diagnostic-sha',a.diagnostic_sha,'--out',str(native),'--report',str(report)]
  rc=g.run(cmd,165,log,'fresh-redbud-primary-adaptive-material-author-v3-no-dedup',report);return rc if rc or native.is_file() else 77
if __name__=='__main__':sys.exit(main())
