"""Independent postflight against exact stored historical 18-axis probe rows."""
from pathlib import Path
import json,hashlib,sys
D=Path(__file__).resolve().parent
OLD={'jac':'0428e1bd4969bd59afad9e22ec217e3a58929e6fc00f057977f37956ce0de596','silk':'03c67622ab14537adcd95572d856e12e8f007acbe0984b0c73ae37947e97e77b'}
PINS={'jac':(802,31427),'silk':(576,22731)}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(sp):
 assert sp in OLD
 out=D/f'dec28-system-mathutils-coordinate-probe-{sp}-v1'
 state=D/(out.name+'-state')
 old=D/f'actual-stock-mathutils-recipe-coordinate-probe-{sp}-v1'/'coordinate-reconstruction-receipt.json'
 cur=out/'coordinate-reconstruction-receipt.json';obs=state/'current-runtime-observation.json';log=state/'native.log';code=state/'exit-code.txt'
 assert sha(old)==OLD[sp] and int(code.read_text())==0
 assert list(out.iterdir())==[cur] # probe is not permitted to generate a binary archive or native scene.
 a=json.loads(old.read_bytes());b=json.loads(cur.read_bytes());r=json.loads(obs.read_bytes())
 n,k=PINS[sp]
 for o in (a,b):
  assert o['species']==sp and o['mode']=='probe'
  assert o['expected_total_axes']==o['actual_source_owner_history_all_identity_checks']==n
  assert o['original_key_count']==k and o['requested_coordinate_axes']==o['exact_coordinate_axes_matched']==18
  assert o['all_requested_coordinate_axes_exact'] and not o['full_original_input_coordinate_archive_reconstructed'] and not o['exact_native_parent_binary_recovered']
  assert o['max_source_owner_tip_error_m']<2e-6
  assert len(o['raw_original_coordinate_axis_results'])==18
  assert all(x['exact_coordinate_hash_match'] and x['reconstructed_raw_float32_sha256']==x['expected_original_raw_float32_sha256'] for x in o['raw_original_coordinate_axis_results'])
 # Candidate original script independently compared every source raw hash;
 # additionally require byte-identical per-axis receipt values to historic.
 assert a['raw_original_coordinate_axis_results']==b['raw_original_coordinate_axis_results']
 assert r['species']==sp and not r['original_native_master_recovered']
 assert r['actual_system_blender_sha256']=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
 assert r['historical_official_runtime_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
 assert r['exact_original_source_sha256']=='0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635'
 info=dict(scope='Distinct current installed mathutils source numeric compatibility at exact archived 18 original coordinate axes; no full archive, native scene, or optical equivalence.',species=sp,actual_current_runtime_observation_sha256=sha(obs),actual_current_probe_receipt_sha256=sha(cur),historical_exact_probe_receipt_sha256=sha(old),actual_current_guard_log_sha256=sha(log),actual_current_exit_code=0,actual_all_18_current_historical_raw_axis_rows_exact=True,actual_original_owner_identity_count=n,actual_full_numeric_archive_held=True,actual_native_or_visual_recovery_held=True)
 dest=state/'current-system-probe-compatibility-receipt.json';assert not dest.exists();dest.write_text(json.dumps(info,indent=2)+'\n')
 print(sha(dest),dest.stat().st_size)
if __name__=='__main__':main(sys.argv[1])
