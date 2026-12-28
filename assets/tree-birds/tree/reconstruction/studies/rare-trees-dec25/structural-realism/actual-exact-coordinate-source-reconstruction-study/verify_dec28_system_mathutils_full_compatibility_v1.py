"""Independent actual full RAW archive readback, after distinct probe gate.
Requires every original source per-axis hash plus whole historical ZIP SHA.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
from preflight_dec28_system_mathutils_full_after_probe_v1 import actual_probe_gate,FULL,sha
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
def main(sp,h):
 old_runtime,old=actual_probe_gate(sp,h)
 out=D/f'dec28-system-mathutils-coordinate-full-{sp}-v1';state=D/(out.name+'-state')
 cur=out/'coordinate-reconstruction-receipt.json';arc=out/'reconstructed-original-coordinate-arrays.npz';obs=state/'current-runtime-observation.json';log=state/'native.log';code=state/'exit-code.txt'
 assert int(code.read_text())==0 and set(out.iterdir())=={cur,arc}
 q=json.loads(cur.read_bytes());r=json.loads(obs.read_bytes())
 assert q['species']==sp and q['mode']=='full' and q['full_original_input_coordinate_archive_reconstructed'] and not q['exact_native_parent_binary_recovered']
 pin,expected,nbytes,n,k=FULL[sp]
 assert q['expected_total_axes']==q['actual_source_owner_history_all_identity_checks']==q['requested_coordinate_axes']==q['exact_coordinate_axes_matched']==n
 assert q['original_key_count']==k and q['all_requested_coordinate_axes_exact']
 assert q['raw_reconstruction_archive_local_sha256']==expected and q['raw_reconstruction_archive_local_bytes']==nbytes and sha(arc)==expected and arc.stat().st_size==nbytes
 assert q['raw_original_coordinate_axis_results']==old['raw_original_coordinate_axis_results']
 assert all(x['exact_coordinate_hash_match'] and x['reconstructed_raw_float32_sha256']==x['expected_original_raw_float32_sha256']for x in q['raw_original_coordinate_axis_results'])
 assert r['actual_current_probe_compatibility_sha256']==h and r['actual_expected_raw_archive_sha256']==expected
 runtime_fields=('actual_system_blender_sha256','historical_official_runtime_sha256','actual_python','actual_numpy_version','actual_mathutils_module','actual_numpy_module','actual_numpy_array_extension','exact_original_source_sha256','species','original_native_master_recovered')
 assert all(r[x]==old_runtime[x]for x in runtime_fields)
 _,historical=source.preflight(ROOT,sp)
 assert historical['original_axes']==n and historical['original_stored_key_blocks']==k
 count=0
 with np.load(arc,allow_pickle=False)as z:
  assert len(z.files)==2*n
  for i,x in enumerate(historical['axes']):
   a=z[f'axis_{i:04d}_dates'];b=z[f'axis_{i:04d}_rings']
   assert a.dtype==np.dtype('<i4') and b.dtype==np.dtype('<f4')
   assert list(b.shape)==x['shape'] and a.tolist()==x['frames']
   assert source.hd(a)==x['date_bytes_sha256'] and source.hd(b)==x['exact_old_coordinate_bytes_sha256']
   count+=len(a)
 assert count==k
 result=dict(scope='Actual original RAW coordinate archive from distinct compatible current mathutils; full current/historical row identity and entire historical ZIP SHA verified; not corrected array archive, owner curves, native or optical acceptance.',species=sp,actual_current_probe_compatibility_sha256=h,actual_current_full_receipt_sha256=sha(cur),actual_current_runtime_observation_sha256=sha(obs),actual_current_guard_log_sha256=sha(log),actual_raw_archive_sha256=expected,actual_raw_archive_bytes=nbytes,actual_independent_exact_axis_count=n,actual_independent_exact_source_key_count=k,actual_all_original_raw_coordinate_archive_exact=True,actual_corrected_and_owner_archives_held=True,actual_native_or_visual_held=True)
 dest=state/'current-system-full-raw-coordinate-compatibility-receipt.json';assert not dest.exists();dest.write_text(json.dumps(result,indent=2)+'\n')
 print(sha(dest),dest.stat().st_size)
if __name__=='__main__':main(*sys.argv[1:])
