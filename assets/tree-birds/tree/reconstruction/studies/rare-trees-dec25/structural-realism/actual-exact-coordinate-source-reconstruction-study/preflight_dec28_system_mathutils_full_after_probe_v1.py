"""Read only: conditional gate for new current-runtime full source reconstruction.
No new result is synthesized from an old probe. Requires the actual distinct
18-axis compatibility postflight and original historical full receipt.
"""
from pathlib import Path
import json,hashlib,sys
D=Path(__file__).resolve().parent
PROBE={'jac':'0428e1bd4969bd59afad9e22ec217e3a58929e6fc00f057977f37956ce0de596','silk':'03c67622ab14537adcd95572d856e12e8f007acbe0984b0c73ae37947e97e77b'}
FULL={'jac':('75b5f9574f55d7fa5f57ffbe764ba177f526c109db635d3620b9c76441b6298e','3a90241427b189fde12f43c9c9b321691753b0c858cbb6ee2772ac549108ab0f',25881062,802,31427),'silk':('efcaf7792ead96e8f89d174111d38aa34e2e4ee97f78b06827e914ea62aa3f25','f3e25d88fd66e76d753cca04336eff43d95bcac31f1ca0cfdda62ac93cd531f5',19016638,576,22731)}
SYSTEM='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
SOURCE='0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def actual_probe_gate(sp,provided_compatibility_sha):
 assert sp in PROBE and len(provided_compatibility_sha)==64
 out=D/f'dec28-system-mathutils-coordinate-probe-{sp}-v1';state=D/(out.name+'-state')
 old=D/f'actual-stock-mathutils-recipe-coordinate-probe-{sp}-v1'/'coordinate-reconstruction-receipt.json'
 cur=out/'coordinate-reconstruction-receipt.json';obs=state/'current-runtime-observation.json';log=state/'native.log';exitcode=state/'exit-code.txt';compat=state/'current-system-probe-compatibility-receipt.json'
 assert sha(old)==PROBE[sp] and sha(compat)==provided_compatibility_sha and int(exitcode.read_text())==0
 assert list(out.iterdir())==[cur]
 X=json.loads(compat.read_bytes());A=json.loads(old.read_bytes());C=json.loads(cur.read_bytes());R=json.loads(obs.read_bytes())
 pin,raw,nbytes,n,k=FULL[sp]
 assert X['species']==sp and X['actual_all_18_current_historical_raw_axis_rows_exact'] and X['actual_current_exit_code']==0 and X['actual_full_numeric_archive_held'] and X['actual_native_or_visual_recovery_held']
 assert X['actual_original_owner_identity_count']==n and X['historical_exact_probe_receipt_sha256']==PROBE[sp]
 assert X['actual_current_probe_receipt_sha256']==sha(cur) and X['actual_current_guard_log_sha256']==sha(log) and X['actual_current_runtime_observation_sha256']==sha(obs)
 assert R['actual_system_blender_sha256']==SYSTEM and R['exact_original_source_sha256']==SOURCE and R['species']==sp and not R['original_native_master_recovered']
 assert A['raw_original_coordinate_axis_results']==C['raw_original_coordinate_axis_results']
 for J in (A,C):
  assert J['species']==sp and J['mode']=='probe' and J['expected_total_axes']==n and J['original_key_count']==k
  assert J['requested_coordinate_axes']==J['exact_coordinate_axes_matched']==18 and J['all_requested_coordinate_axes_exact'] and not J['exact_native_parent_binary_recovered'] and not J['full_original_input_coordinate_archive_reconstructed']
  assert all(x['reconstructed_raw_float32_sha256']==x['expected_original_raw_float32_sha256'] and x['exact_coordinate_hash_match'] for x in J['raw_original_coordinate_axis_results'])
 old_full=D/f'actual-stock-mathutils-recipe-coordinate-full-{sp}-v1'/'coordinate-reconstruction-receipt.json'
 assert sha(old_full)==pin
 F=json.loads(old_full.read_bytes())
 assert F['mode']=='full' and F['species']==sp and F['requested_coordinate_axes']==F['exact_coordinate_axes_matched']==n and F['original_key_count']==k
 assert F['raw_reconstruction_archive_local_sha256']==raw and F['raw_reconstruction_archive_local_bytes']==nbytes and F['full_original_input_coordinate_archive_reconstructed'] and not F['exact_native_parent_binary_recovered']
 return R,F
if __name__=='__main__':
 sp,h=sys.argv[1:];R,F=actual_probe_gate(sp,h)
 print(json.dumps(dict(scope='Actual current probe and full historical receipt conditional read-only gate',species=sp,actual_current_probe_compatibility_sha256=h,actual_full_historical_axes=F['expected_total_axes'],expected_raw_archive_sha256=F['raw_reconstruction_archive_local_sha256'],full_numeric_archive_not_yet_run=True),indent=2))
