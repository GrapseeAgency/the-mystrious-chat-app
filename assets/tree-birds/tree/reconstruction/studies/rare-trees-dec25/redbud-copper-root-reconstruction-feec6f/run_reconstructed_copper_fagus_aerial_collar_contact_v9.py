#!/usr/bin/env python3
"""One root-coordinated physical mature bark native author. No execution
on import. Requires exact published complete contact+actor and official
source parity proofs, explicit root permit, old independent bark stock."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'copper-beech'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FAGUS_AERIAL_COLLAR_CONTACT_V9_AUTHOR_ONLY'
PINS={'patch_reconstructed_copper_fagus_aerial_collar_contact_v9.py': '1e657851b0e083ba4e04579be6843b77871273781b47481f54316d82da0333be', 'copper_fagus_aerial_collar_local_contact_source_v9_subset.py': '52014432af07036182dd4bdecbabd37737171d8432fb532c08786e6ee2ac7fcc', 'audit_copper_fagus_aerial_collar_contact_axis_and_grass_v9.py': '078288d26db90b2f4d0b9c4db2dbfea7c7b7db0478d13081e4b7aa70fc1e2fe8', 'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SEARCH-V6-1.json': 'ae8aa576ab063a9ad02fc41c27b50c5192268cec66f21d701c018b0be0a89744', 'copper_fagus_aerial_collar_surface_search_v5.py': 'e8de5a6179883c39a55cf4b93e3273ca44d5d8c7b42503cb7b853cdf58cb8b38', 'copper_fagus_aerial_collar_local_contact_search_v6.py': 'ee4b8d7c16c7487919827d4e641bd77012af27e86613ada156408003d7a91d1a', 'copper_beech_lower_bole_collar_source_v4_candidate.py': '81305e2fa4d73119baf179a4668c431300bce31eac8535deef4199809f1b65a3'}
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
 need(a.proof==HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SOURCE-V9-SUBSET-CANDIDATE.json' and a.axis_proof==HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-AXIS-V9-PROOF.json','explicit exact current source proof roster')
 base=S/'revision-c2-9-persistent-spray-wood-node-leaves/src';gp=base/'bounded_native_entry.py';exact(gp,'d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab')
 sp=importlib.util.spec_from_file_location('original_bounded_source',gp);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY)
  for q,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha),(a.proof,a.proof_sha),(a.axis_proof,a.axis_proof_sha)):exact(q,h)
  for q,h in PINS.items():exact(HERE/q,h)
  exact(S/'revision-c2-11-1-physical-root-aperture-receipt-key-fix/src/parent_scene_source_inventory.py','4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650')
  exact(ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py','5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4')
  exact(ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py','d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9')
  need(a.proof_sha=='bae1ed86f41156385598d77305e879e8d33e495316e29ba218238342a3fbfe88' and a.axis_proof_sha=='2b69b6a1ca9d9a3f56266661052ae56e94c9e9d1a874ccd73d4b3fcc5529e0ff','published complete exact V4 contact/actor and official axis proofs')
  q=json.loads(a.proof.read_text());r=json.loads(a.axis_proof.read_text())
  need(q['actualAllAffectedRestWindAndGradeClear'] and q['actualHalfFrameSamples']==895 and q['actualSelectedTransitionVerticesChanged']==2 and not q['held'] and r['actualPhysicalSourceProofSHA256']==a.proof_sha and r['actualAll23OriginalSourceKeyHashesExact'] and r['actualAllOriginalOwnerGeometryExact'] and r['actualUniqueChangedVertices']==2,'actual complete source and official parity gate')
 pins();stem='Copper-Beech-Fresh-Fagus-Aerial-Collar-Contact-V9';M=a.out/(stem+'.blend');A=a.out/(stem+'.author.json');log=a.out/(stem+'.author.log')
 need(all(not p.exists() and not p.is_symlink() for p in (M,A,log)),'fresh native output');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_copper_fagus_aerial_collar_contact_v9.py'),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--proof',str(a.proof),'--proof-sha',a.proof_sha,'--axis-proof',str(a.axis_proof),'--axis-proof-sha',a.axis_proof_sha,'--out',str(M),'--report',str(A)]
  rc=g.run(cmd,165,log,'copper-fagus-aerial-collar-contact-v9-author',A);return rc if rc or M.is_file() else 77
if __name__=='__main__':sys.exit(main())
