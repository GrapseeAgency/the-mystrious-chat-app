#!/usr/bin/env python3
"""Distinct V10.1 root-coordinated exact official-axis-fixture native author.
Requires actual native failure factors and independent exact pure source field.
No native execution on import or tolerance change."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PHYSICAL_BARK_RELIEF_V10_1_EXACT_AXIS_AUTHOR_ONLY'
PINS={'patch_reconstructed_redbud_physical_bark_relief_v10_1_exact_axis_fixture.py': 'e2e26c4d732ad0183ae15e305fed85bf5b33046aae800593ce7b6e4e14d3751c', 'redbud_physical_bark_relief_source_v10_collar_candidate.py': '241e847a27d9d6ae34afc876c7c051d793693d4a763a177569e9f4a89a0315a9', 'redbud_physical_bark_relief_source.py': '0a127429a466bb45194c276f402cbf332ef67095aed99be96e540b361a8304ae', 'audit_redbud_physical_bark_axis_and_grass_v10.py': 'ac4e7f597c5a48d958268f94e5b97961edb03bb0ed6efc92ccffcfecaa5b49ea', 'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V8-SPARSE-LANES.json': 'd40a7eaee2641b640c4c6f46152447dff5885137216723419e6f9be7c6ca1b69'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact source '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','blender','proof','axis-proof','diagnostic','comparison','axis-fixture','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','proof-sha','axis-proof-sha','diagnostic-sha','comparison-sha','axis-fixture-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and not a.out.is_symlink() and a.out.resolve().is_relative_to(S),'fresh species output')
 for q in (a.master,a.author,a.stock,a.diagnostic,a.comparison,a.axis_fixture):need(q.resolve().is_relative_to(S),'current species custody')
 need(a.proof==HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json' and a.axis_proof==HERE/'REDBUD-PHYSICAL-BARK-RELIEF-AXIS-V10-PROOF.json','explicit exact current source proof roster')
 base=S/'revision-c3-9-true-root-collar-continuity/src';gp=base/'bounded_native_entry.py';exact(gp,'0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e')
 sp=importlib.util.spec_from_file_location('original_bounded_source',gp);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY)
  for q,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha),(a.proof,a.proof_sha),(a.axis_proof,a.axis_proof_sha),(a.diagnostic,a.diagnostic_sha),(a.comparison,a.comparison_sha),(a.axis_fixture,a.axis_fixture_sha)):exact(q,h)
  for q,h in PINS.items():exact(HERE/q,h)
  exact(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src/parent_scene_source_inventory.py','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804')
  exact(S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1/primary_attachment_material.py','76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6')
  need(a.proof_sha=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd' and a.axis_proof_sha=='d32264c9b643e853a9051b2cc985b38b6cec8b6bda5ca849358355093f2627b3','actual published exact stronger measured Redbud source and official parity')
  d=json.loads(a.diagnostic.read_text());c=json.loads(a.comparison.read_text());need(d['actualParentNativeSHA256']==a.master_sha and d['actualParentStockSHA256']==a.stock_sha and d['actualNativeSourceUnchanged'] and d['actualNativeMatureGeometryPredicate'] and d['actualNativeSharedSocketPredicate'] and not d['actualNativeAxisHashPredicate'] and d['actualPriorFailureLogSHA256']=='6fd070ddc8a045d104428beac5aa1efd80635b894db83ce3f8d9f5bb31d40677','actual axis-only failure factor diagnosed with exact original geometry/topology')
  need(c['actualNativeDiagnosticSHA256']==a.diagnostic_sha and c['actualOriginalOfficialAxisProofSHA256']==a.axis_proof_sha and c['actualExactPureOfficialFieldRecovered'] and c['actualExactAuthorRepairEligibility'] and not c['held'] and c['actualPureOfficialFixture']['sha256']==a.axis_fixture_sha and a.axis_fixture==a.comparison.parent/c['actualPureOfficialFixture']['name'],'actual exact independent pure original-axis fixture gate')
  q=json.loads(a.proof.read_text());r=json.loads(a.axis_proof.read_text())
  need(q['actualGeometryAllAffectedRestWindAndGradeClear'] and q['actualAllOriginalActorSeatCheckClear'] and not q['held'] and r['actualPhysicalReliefSourceProofSHA256']==a.proof_sha and r['actualAllOriginal35KeyHashesExact'] and r['actualAdditionalMaximumSeatErrorM']<=2e-7 and r['actualAdditionalMaximumRotationComponentError']<=1e-5,'actual complete source and official parity gate')
 pins();stem='Redbud-Fresh-Physical-Bark-Relief';M=a.out/(stem+'.blend');A=a.out/(stem+'.author.json');log=a.out/(stem+'.author.log')
 need(all(not p.exists() and not p.is_symlink() for p in (M,A,log)),'fresh native output');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_redbud_physical_bark_relief_v10_1_exact_axis_fixture.py'),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--proof',str(a.proof),'--proof-sha',a.proof_sha,'--axis-proof',str(a.axis_proof),'--axis-proof-sha',a.axis_proof_sha,'--diagnostic',str(a.diagnostic),'--diagnostic-sha',a.diagnostic_sha,'--comparison',str(a.comparison),'--comparison-sha',a.comparison_sha,'--axis-fixture',str(a.axis_fixture),'--axis-fixture-sha',a.axis_fixture_sha,'--out',str(M),'--report',str(A)]
  rc=g.run(cmd,165,log,'redbud-physical-mature-bark-relief-v10-1-exact-axis-author',A);return rc if rc or M.is_file() else 77
if __name__=='__main__':sys.exit(main())
