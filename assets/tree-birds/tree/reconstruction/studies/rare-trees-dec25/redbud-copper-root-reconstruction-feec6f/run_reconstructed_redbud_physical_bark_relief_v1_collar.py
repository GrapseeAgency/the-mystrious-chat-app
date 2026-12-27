#!/usr/bin/env python3
"""One root-coordinated physical mature bark native author. No execution
on import. Requires exact published complete contact+actor and official
source parity proofs, explicit root permit, old independent bark stock."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PHYSICAL_BARK_RELIEF_V1_COLLAR_AUTHOR_ONLY'
PINS={'patch_reconstructed_redbud_physical_bark_relief_v1_collar.py':'a090e8e617ab9ea3ee695582cf40003c03e95150b24b21748c70d882d7038f4b',
 'redbud_physical_bark_relief_source.py':'0a127429a466bb45194c276f402cbf332ef67095aed99be96e540b361a8304ae',
 'audit_redbud_physical_bark_axis_v1_collar.py':'1dcc14fca18fc0fce223f6298545f4aa4ba44a590eb94be621e147c936e5da0c'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise SystemExit('HELD: '+m)
def exact(p,h):need(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact source '+str(p))
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python3 -I -B')
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','blender','proof','axis-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','proof-sha','axis-proof-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--permit',choices=(TOKEN,),required=True);a=p.parse_args()
 need(a.out.is_absolute() and a.out.is_dir() and not a.out.is_symlink() and a.out.resolve().is_relative_to(S),'fresh species output')
 for q in (a.master,a.author,a.stock):need(q.resolve().is_relative_to(S),'current species custody')
 need(a.proof==HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V1.json' and a.axis_proof==HERE/'REDBUD-PHYSICAL-BARK-RELIEF-AXIS-V1-COLLAR-PROOF.json' and a.proof_sha=='efc6b0361fe85629b94d6b1e278e1fe0586b4cf023c9181b790419661d1f1ebb' and a.axis_proof_sha=='8ce9bdc4a84b9530aec742cea82e7a8ace3fc76ae3a10dcf58d7cc0ef4e91052','explicit exact current source proof roster')
 base=S/'revision-c3-9-true-root-collar-continuity/src';gp=base/'bounded_native_entry.py';exact(gp,'0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e')
 sp=importlib.util.spec_from_file_location('original_bounded_source',gp);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY)
  for q,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha),(a.proof,a.proof_sha),(a.axis_proof,a.axis_proof_sha)):exact(q,h)
  for q,h in PINS.items():exact(HERE/q,h)
  exact(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src/parent_scene_source_inventory.py','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804')
  exact(S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1/primary_attachment_material.py','76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6')
  q=json.loads(a.proof.read_text());r=json.loads(a.axis_proof.read_text())
  need(q['actualGeometryAllAffectedRestWindAndGradeClear'] and all(v==0 for v in q['actualChangedStemAndPrimaryAxisPointCounts'].values()) and not q['held'] and r['actualPhysicalReliefSourceProofSHA256']==a.proof_sha and r['actualAllOriginal35KeyHashesExact'] and r['actualAllOriginalActorAxisRingGeometryExact'],'actual complete source and official parity gate')
 pins();stem='Redbud-Fresh-Physical-Bark-Relief';M=a.out/(stem+'.blend');A=a.out/(stem+'.author.json');log=a.out/(stem+'.author.log')
 need(all(not p.exists() and not p.is_symlink() for p in (M,A,log)),'fresh native output');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_redbud_physical_bark_relief_v1_collar.py'),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--proof',str(a.proof),'--proof-sha',a.proof_sha,'--axis-proof',str(a.axis_proof),'--axis-proof-sha',a.axis_proof_sha,'--out',str(M),'--report',str(A)]
  rc=g.run(cmd,165,log,'redbud-physical-mature-bark-relief-v1-collar-author',A);return rc if rc or M.is_file() else 77
if __name__=='__main__':sys.exit(main())
