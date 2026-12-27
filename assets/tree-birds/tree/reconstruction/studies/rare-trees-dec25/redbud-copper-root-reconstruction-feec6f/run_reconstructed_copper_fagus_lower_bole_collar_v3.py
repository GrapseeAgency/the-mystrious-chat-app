#!/usr/bin/env python3
"""One root-coordinated physical mature bark native author. No execution
on import. Requires exact published complete contact+actor and official
source parity proofs, explicit root permit, old independent bark stock."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'copper-beech'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FAGUS_BOLE_COLLAR_V3_AUTHOR_ONLY'
PINS={'patch_reconstructed_copper_fagus_lower_bole_collar_v3.py': 'aab014575acb643a538405978b732e92412ceff193e869a484f7c7951c8a1b2b', 'copper_beech_lower_bole_collar_source_v3.py': 'f423d05b0391470a3ef13e04fc42a70acafe96c2be9f1ccf3f279b52678d42af', 'audit_copper_fagus_lower_bole_collar_axis_v3.py': '8ebf5f53274dcde2e458e2123695c5a3907771962fd4d68907b4d8eb719012ef', 'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V1.json': 'dd9872eb3acd2c04d2c1578e5f9006c0d7d236315d5e197e887cf0f4a94b0c44', 'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V2.json': '376725a44129c0c41be29cd232a5f24429cc10bc2c92f5745b0475e4663ba90f'}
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
 need(a.proof==HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V3.json' and a.axis_proof==HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-AXIS-V3-PROOF.json','explicit exact current source proof roster')
 base=S/'revision-c2-9-persistent-spray-wood-node-leaves/src';gp=base/'bounded_native_entry.py';exact(gp,'d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab')
 sp=importlib.util.spec_from_file_location('original_bounded_source',gp);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY)
  for q,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha),(a.proof,a.proof_sha),(a.axis_proof,a.axis_proof_sha)):exact(q,h)
  for q,h in PINS.items():exact(HERE/q,h)
  exact(S/'revision-c2-11-1-physical-root-aperture-receipt-key-fix/src/parent_scene_source_inventory.py','4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650')
  exact(ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py','5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4')
  exact(ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py','d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9')
  need(a.proof_sha=='e893175de3ceac11598e3bf0cb4a558a2621711bd4a73dea736c5f8de2d5c932' and a.axis_proof_sha=='118aeb9a880d06204c8601484b3a9f5d27945c0446f87cef0fec77abbd003187','published complete exact V3 contact/actor and official axis proofs')
  q=json.loads(a.proof.read_text());r=json.loads(a.axis_proof.read_text())
  need(q['actualAllAffectedRestWindGradeAndContactClear'] and q['actualMaximumMaterialSeatErrorM']<=2e-7 and q['actualMaximumMaterialOrientationComponentError']<=1e-5 and not q['held'] and r['actualPhysicalSourceProofSHA256']==a.proof_sha and r['actualAll23OriginalSourceKeyHashesExact'] and r['actualMaximumMaterialSeatErrorM']<=2e-7 and r['actualMaximumOrientationComponentError']<=1e-5,'actual complete source and official parity gate')
 pins();stem='Copper-Beech-Fresh-Fagus-Lower-Bole-Collar';M=a.out/(stem+'.blend');A=a.out/(stem+'.author.json');log=a.out/(stem+'.author.log')
 need(all(not p.exists() and not p.is_symlink() for p in (M,A,log)),'fresh native output');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_copper_fagus_lower_bole_collar_v3.py'),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--proof',str(a.proof),'--proof-sha',a.proof_sha,'--axis-proof',str(a.axis_proof),'--axis-proof-sha',a.axis_proof_sha,'--out',str(M),'--report',str(A)]
  rc=g.run(cmd,165,log,'copper-fagus-physical-bole-collar-v3-author',A);return rc if rc or M.is_file() else 77
if __name__=='__main__':sys.exit(main())
