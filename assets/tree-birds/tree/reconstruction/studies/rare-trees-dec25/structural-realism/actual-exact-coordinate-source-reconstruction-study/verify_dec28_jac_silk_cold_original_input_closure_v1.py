"""After cloud reset, prove exact readable original Jac/Silk input chain.
No archive-generation, mathutils runtime, Blender scene author or native optics.
"""
from pathlib import Path
import sys,json,hashlib
import reconstruct_archived_prior_wood_key_coordinates_v1 as ring
import reconstruct_archived_owner_curves_from_exact_ring_archive_v1 as owner
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(out):
 assert not out.exists()
 pins={ring.BASE_AUTHOR[0]:ring.BASE_AUTHOR[1]}
 for sp in ('jac','silk'):
  for key in ('recipe','adapt','author','receipt'):
   p,h=ring.PINS[sp][key];pins[p]=h
  for key in ('owner','author'):
   p,h=owner.PINS[sp][key];pins[p]=h
 members=[]
 for p,h in sorted(pins.items()):
  f=ROOT/p;assert sha(f)==h;members.append(dict(path=p,sha256=h,bytes=f.stat().st_size))
 for p,h in [('reconstruct_archived_prior_wood_key_coordinates_v1.py','0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635'),('reconstruct_archived_owner_curves_from_exact_ring_archive_v1.py','b097e7627136a7cb9fe1174c113a34df57fd84fa9ac5ee28788e53f0e9e96b39'),('ACTUAL-JAC-SILK-EXACT-NUMERICAL-RECOVERY-AND-MERGE-SEAL-v1.json','cbb96a6be61b6d0d9c13615211a841d519d9efcf00b5ea012e01f102918b37c8')]:
  f=D/p;assert sha(f)==h;members.append(dict(path=str(f.relative_to(ROOT)),sha256=h,bytes=f.stat().st_size))
 oldargv=sys.argv.copy()
 sys.argv=['verify_dec28_cold','--preflight']
 poses=[]
 try:
  for sp in ('jac','silk'):
   a,r=ring.preflight(ROOT,sp);o=owner.preflight(ROOT,sp)
   poses.append(dict(species=sp,actual_old_author_axes=len(a['stable_axis_history']),actual_old_precompute_stored_keys=sum(len(x['frames'])for x in r['axes']),expected_corrected_archive_sha256=ring.PINS[sp]['expected_ring_archive'],expected_owner_archive_sha256=owner.PINS[sp]['owner_archive_sha'],actual_owner_preflight=o))
 finally:sys.argv=oldargv
 runtime=Path('/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender')
 original=Path('/usr/bin/blender')
 held={
  'pinned_official_runtime_present':runtime.is_file(),
  'system_blender_present_not_approved_as_equivalent':original.is_file(),
  'silk_opened_finegrain_master_present':(D/'actual-silk-root-noncellular-cortex-native-v1/Persian-Silk-Root-Noncellular-Cortex-v1.blend').is_file(),
  'silk_opened_ecology_master_present':(D/'actual-silk-root-cortex-ground-ecology-native-v1/Persian-Silk-Root-Cortex-Ground-Ecology-v1.blend').is_file(),
  'exact_silk_old_owner_archive_present':(ROOT/'structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz').is_file(),
  'exact_jac_old_owner_archive_present':(ROOT/'structural-realism/jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz').is_file(),
 }
 result=dict(scope='Current readable original source closure preflight after cloud reset. All 13 historical inputs restored from GitHub main 9c34115ae2722fca7a66640d63c0547e462189b1 and actual digest/identity checked. No mathutils numeric archive, Blender scene, historical master or visual output reconstructed.',actual_source_input_binding_pass=True,actual_source_input_members=members,actual_source_preflights=poses,observed_local_custody=held,actual_native_execution_performed=False,actual_old_archive_recovery_performed=False)
 out.write_text(json.dumps(result,indent=2)+'\n');print(sha(out),out.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
