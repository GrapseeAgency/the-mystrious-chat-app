"""Independent exact mixed V2/V3 source receipt composition.
A partial roster is explicitly not completion. Validate actual source roots,
all exact source pins, active topology gates, actual per-date root and cross-
added contact counts, continuous pair bounds, and exact V3 byte differential.
Native and unrelated continuous between sampled old wood contact still held.
"""
from pathlib import Path
import json,hashlib,sys
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(d,out):
    assert not out.exists()
    v2=d/'actual-jac-four-active-wood-halfdate-chunks-v2';v3=d/'actual-jac-four-active-wood-halfdate-chunks-v3';v5=d/'actual-jac-four-active-wood-halfdate-chunks-v5'
    reference=v2/'0000-0079.json';f=json.loads(reference.read_bytes())
    diff=d/'ACTUAL-JAC-FOUR-ROOT-ACTIVE-SWEPT-ROSTER-V3-EXACT-DIFFERENTIAL-v1.json'
    assert h(diff)=='10c687ef2fe80b010ed9299f1adeee9659842dd643eb93611320c1b9f45c310f';r=json.loads(diff.read_bytes())
    assert h(reference)==r['actual_original_result_sha256']==r['actual_accelerated_result_sha256']=='64a435f2201599d1f6a562a4bb067c585720c7797ff9f46cb011ea5096554eaf'
    assert r['actual_full_serialized_receipt_byte_equality']
    for path,key in [(d/'verify_actual_jac_four_repaired_lateral_roots_active_halfdate_chunk_v2.py','original_v2_source_sha256'),(d/'verify_actual_jac_four_repaired_lateral_roots_active_halfdate_chunk_v3.py','accelerated_v3_source_sha256')]:assert h(path)==r[key]
    diff5=d/'ACTUAL-JAC-FOUR-ROOT-ACTIVE-V5-SUBSET-EXACT-DIFFERENTIAL-v1.json'
    assert h(diff5)=='c2a665fddaa07194bf7aa31c0ecc0bb4dac890c1e108d2c64bb6ae7c65483bea'
    r5=json.loads(diff5.read_bytes());assert r5['actual_both_active_topology_subset_differential_pass']
    assert r5['exact_original_full_first80_receipt_sha256']==h(reference)
    assert h(d/'verify_actual_jac_four_repaired_lateral_roots_active_halfdate_chunk_v5.py')==r5['source_v5_sha256']
    for row in r5['actual_source_subset_differential_rows']:
        a,b=row['halfdate_index_range'];p=d/'actual-jac-four-active-wood-v5-subset-differential'/f'{a:04d}-{b:04d}.json'
        assert h(p)==row['exact_current_source_subset_receipt_sha256']
        assert json.loads(p.read_bytes())['rows']==f['rows'][a:b+1]
    keys=('species','actual_root_tip_source_pins','actual_focal_proof_pins','actual_hidden_switch_proof_pins','actual_full_socket_body_continuous_pair_bounds')
    assert all(x['all_source_intervals_strictly_separated']for x in f[keys[-1]])
    records=[];missing=[];held=[];found=0;total=0
    ranges=[(a,a+79)for a in range(0,320,80)]+[(a,min(a+39,1240))for a in range(320,1241,40)]
    for a,b in ranges:
        name=f'{a:04d}-{b:04d}.json'
        p0=v2/name;p1=v3/name;p5=v5/name
        options=[p for p in ((p0,p1)if a<320 else(p5,))if p.exists()]
        if not options:missing.append([a,b]);continue
        if len(options)>1:assert all(x.read_bytes()==options[0].read_bytes()for x in options)
        p=options[0];assert p.is_file()and not p.is_symlink()
        x=json.loads(p.read_bytes());assert all(x[k]==f[k]for k in keys)
        assert x['actual_halfdate_index_range']==[a,b] and x['actual_halfdate_range']==[220+a/2,220+b/2]
        rows=x['rows'];assert len(rows)==x['actual_source_halfdates']==b-a+1 and x['actual_root_halfdate_pairs']==4*len(rows)
        assert [q['frame']for q in rows]==[220+i/2 for i in range(a,b+1)]
        bad=[];nc=0
        for q in rows:
            assert [i['root_axis']for i in q['actual_root_rows']]==[1,2,5,6]
            assert all(i['actual_active_rounded']==(q['frame']>=245)for i in q['actual_root_rows'])
            if q['actual_held_cross_added_contacts']or any(i['actual_candidate_full_host_contact_count']or i['actual_candidate_body_other_old_wood_contact_count']or i['held_contacts']for i in q['actual_root_rows']):bad.append(q['frame'])
            nc+=sum(i['actual_narrow_checks']for i in q['actual_root_rows'])+q['actual_cross_added_socket_body_narrow_checks']
        assert bad==x['held_halfdates'] and x['actual_all_four_active_source_halfdate_chunk_pass']==(not bad)
        assert nc==x['actual_narrow_checks'];total+=nc;found+=len(rows);held.extend(bad)
        records.append(dict(path=str(p.relative_to(d)),sha256=h(p),actual_halfdate_count=len(rows),actual_narrow_checks=nc,actual_held_halfdates=bad))
    complete=found==1241 and not missing and not held
    result=dict(scope='Actual independent mixed exact source receipt composition over consecutive Jac four repaired old root host, added socket/body and all old wood halfdate collision proofs. Native, dormant pre-f220 source, unrelated continuous between samples, and optics not accepted.',
        species='jac',actual_source_halfdates_checked=found,actual_source_halfdate_count_expected=1241,actual_four_root_date_pairs_checked=4*found,actual_narrow_checks=total,actual_missing_halfdate_chunks=missing,actual_held_contact_dates=held,
        actual_complete_active_four_root_source_halfdate_pass=complete,actual_exact_v3_differential_sha256=h(diff),actual_exact_v5_subset_differential_sha256=h(diff5),actual_full_socket_body_continuous_pair_bounds=f[keys[-1]],actual_chunk_receipts=records)
    out.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result),flush=True)
    if not complete:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
