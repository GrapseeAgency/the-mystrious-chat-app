"""Construct a new recovery contract from the exact surviving execution DAG.
No historical contract/gate changes; two missing provenance-only drafts
remain explicitly missing. This is a new independently reviewed lineage.
"""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent.parent
D=R/'fresh-replay-native-root-lane-v1'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    old=D/'euc_v65_v67_exact_ordinary_source_replay_contract.json'
    audit=D/'euc-dec28-restored-ordinary-execution-dag-audit.json'
    assert h(old)=='6838882becded1ef0c408a0233766ce3a55b0f8de1dcea8a6c86ff24df2975da'
    assert h(audit)=='951b2b40db55e4df70b185f9ad1b3384aa52b76dc4bac4c02c49612b13d99dd1'
    a=json.loads(old.read_bytes());r=json.loads(audit.read_bytes())
    assert r['original_exact_gate_passed'] is False and r['actual_missing_named_execution_dependency'] is False
    missing={x['path']:x for x in r['actually_missing_original_provenance']}
    exact=[x for x in a['inputs'] if x['path'] not in missing]
    assert len(exact)==142 and len(missing)==2
    for x in exact:
        p=R/x['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==x['bytes']and h(p)==x['sha256']
    for x in missing:
        assert not (R/x).exists()
    # Stage order, arguments, runtime versions, expected output identities
    # and all original stage time bounds remain byte-equivalent JSON values.
    out={'schema':'Dec28 fresh ordinary-source reconstruction contract v1',
         'scope':'New recovery lineage from 142 exact surviving original ordinary inputs; historical 144-input exact gate is not passed or replaced.',
         'original_contract_sha256':h(old),'recovery_read_only_audit_sha256':h(audit),
         'original_source_remote_main':'9c34115ae2722fca7a66640d63c0547e462189b1',
         'original_required_input_count':144,'missing_historical_provenance':list(missing.values()),
         'original_exact_gate_passed':False,
         'surviving_original_inputs':exact,
         'required_python':a['required_python'],'required_numpy':a['required_numpy'],'required_scipy':a['required_scipy'],
         'steps':a['steps'],'generated_exact_expected':a['generated_exact_expected'],
         'actual_named_stage_count':len(a['steps']),'actual_expected_generated_file_count':len(a['generated_exact_expected']),
         'full_actual_source_reconstruction_completed':False,'native_eligible':False,
         'new_execution_requires_root_permit':True,
         'runtime_protection':{'max_threads':1,'minimum_available_mem_kib':8000000,'watchdog_floor_kib':7430000,
         'one_source_process_at_a_time':True,'nonblocking_shared_native_lane_lock':True,
         'preserve_original_per_stage_wall_seconds':True,'no_network_or_native':True}}
    p=D/'euc_dec28_fresh_ordinary_source_reconstruction_contract.json';assert not p.exists()
    p.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
    print(h(p),p.stat().st_size)
if __name__=='__main__':main()
