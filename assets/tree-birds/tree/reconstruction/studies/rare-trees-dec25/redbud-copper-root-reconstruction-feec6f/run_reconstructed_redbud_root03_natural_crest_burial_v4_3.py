#!/usr/bin/env python3
"""One root-coordinated physical mature bark native author. No execution
on import. Requires exact published complete contact+actor and official
source parity proofs, explicit root permit, old independent bark stock."""
import argparse,fcntl,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'rising-sun-redbud'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
TOKEN='ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_ROOT03_NATURAL_CREST_BURIAL_V4_3_AUTHOR_ONLY'
PINS={'patch_reconstructed_redbud_root03_natural_crest_burial_v4_3.py': 'd50a636bf15d3ada7fb31cbb77e160dd485358baed6599aa5ea782e50ddf0cdd', 'redbud_root03_cambial_crest_natural_burial_age_source_v4_3.py': '7b0780015ff72649f369342787234c5d8361ef19a1d2b149402e085ee1c0e1a1', 'redbud_root03_cambial_crest_natural_burial_search_v4_2.py': 'b79aebce40f21c4d9d7f36c9cc8b11866bc8b0048cbc2b9ac442c98f208c3b2e', 'audit_redbud_root03_natural_crest_burial_axis_and_grass_v4_3.py': 'a46b36996ad14530208d0bb50fd9cf83f2f3a503ce146845f1d258814ba8db17', 'REDBUD-ROOT03-CAMBIAL-CREST-NATURAL-BURIAL-SEARCH-V4-2.json': '7d76d06f384c32c6f5ef8166201e127d7c49355a79c1f610970ac373ed7a1db5', 'redbud_physical_bark_relief_source_v10_collar_candidate.py': '241e847a27d9d6ae34afc876c7c051d793693d4a763a177569e9f4a89a0315a9', 'redbud_root03_crest_taper_source_v3_candidate.py': 'bcbd016c1425ec602d6ef997319f516538937f672329ed5424db980bab5372ce', 'redbud_physical_bark_relief_source.py': '0a127429a466bb45194c276f402cbf332ef67095aed99be96e540b361a8304ae'}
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
 need(a.proof==HERE/'REDBUD-ROOT03-CAMBIAL-CREST-NATURAL-BURIAL-AGE-SOURCE-V4-3.json' and a.axis_proof==HERE/'REDBUD-ROOT03-NATURAL-CREST-BURIAL-AXIS-V4-3-PROOF.json','explicit exact current source proof roster')
 base=S/'revision-c3-9-true-root-collar-continuity/src';gp=base/'bounded_native_entry.py';exact(gp,'0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e')
 sp=importlib.util.spec_from_file_location('original_bounded_source',gp);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 def pins():
  g.pin_all();exact(a.blender,BINARY)
  for q,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha),(a.proof,a.proof_sha),(a.axis_proof,a.axis_proof_sha)):exact(q,h)
  for q,h in PINS.items():exact(HERE/q,h)
  exact(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src/parent_scene_source_inventory.py','f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804')
  exact(S/'revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py','5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4')
  exact(S/'revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py','d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9')
  exact(S/'revision-c3-10-1-aperture-root-crest/src/leaf_mass_contact.py','ed3a17e77c81ed09ba1a09b39c64e1cf2197d7e03cc78ac8594af36ef39f770a')
  need(a.proof_sha=='bcb39501510817320ed05e4063d092c01953396c865a0e9882facff54c73496a' and a.axis_proof_sha=='cdde81130a4a67c40dbe68761ae27c9e1dbf09a4eb5203b4ea2adb4937abadc5','actual published exact stronger measured Redbud source and official parity')
  q=json.loads(a.proof.read_text());r=json.loads(a.axis_proof.read_text())
  need(q['actualAllAffectedRestWindContactsAndNoNewEmergenceClear'] and q['actualAllAttachedBuriedRootChildAperturesAndOneHopFanExact'] and q['actualRoot03NoLivingOrganOwnership'] and q['actualHalfFrameSamples']==1039 and not q['held'] and r['actualNaturalCrestBurialSourceProofSHA256']==a.proof_sha and r['actualAll35SourceKeysExact'] and r['actualAllAttachedChildApertureAndFanSourcePointsExact'] and r['actualNoLivingRootOrganOwnership'] and r['actualIntentionallyNewlyBuriedRootPoints']==24 and r['actualOnlySelectedRoot03ShaftPointsChanged']==190,'actual complete source and official parity gate')
 pins();stem='Redbud-Fresh-Root03-Natural-Crest-Burial';M=a.out/(stem+'.blend');A=a.out/(stem+'.author.json');log=a.out/(stem+'.author.log')
 need(all(not p.exists() and not p.is_symlink() for p in (M,A,log)),'fresh native output');g.OUTPUT=a.out
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  pins();cmd=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(a.master),'-P',str(HERE/'patch_reconstructed_redbud_root03_natural_crest_burial_v4_3.py'),'--','--master',str(a.master),'--master-sha',a.master_sha,'--author',str(a.author),'--author-sha',a.author_sha,'--stock',str(a.stock),'--stock-sha',a.stock_sha,'--proof',str(a.proof),'--proof-sha',a.proof_sha,'--axis-proof',str(a.axis_proof),'--axis-proof-sha',a.axis_proof_sha,'--out',str(M),'--report',str(A)]
  rc=g.run(cmd,165,log,'redbud-root03-natural-crest-burial-v4-3-author',A);return rc if rc or M.is_file() else 77
if __name__=='__main__':sys.exit(main())
