"""Independent receipt composition over actual 1241 consecutive source half-dates.
No missing or held chunk is treated as pass. Exact shared old and new full
payloads and original active buried schedule must be identical in every run.
No native acceptance and no claims about continuous between-sample time.
"""
from pathlib import Path
import json,hashlib,sys
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(folder,out):
    assert not out.exists()
    exact={
      'species':'silk','axis':3,'source_case':'separate_crest_and_cap_source',
      'exact_original_host_143_archive_sha256':'3e9bb71ea4aa1b000ae857d10a3efc040ea4a4950cdc9b895aa7e55961e955fe',
      'exact_original_complete_199_archive_sha256':'eb6ac29354f4488cb6270acc689f538d81e728689def25896379119fbc4e7ac4',
      'new_complete_247_archive_sha256':'a4dffb83551dd0243e26acbe4c6dd0869e8efde8b1b3169bd931ad2cfce77ac7',
      'source_focal_v2_sha256':'ad3f7ff45f58551e9e1564788e5c506b149c7f23482525fd29376cea32909a87',
      'source_focal_proof_sha256':'fa087b15f2794bdb22c10eb7c40acf25c72d004757bf8518813a07da0ed47586',
      'exact_original_active_ground_schedule_sha256':'5cb62e5e7c791130f9b3a7e57979bf3821777d4f0e8ce64621c96fe4aeafccdb',
      'preserved_held_premature_rounded_source_sha256':'2d2ff65deffc3dc7c548aa8d9d4f5b7120a885b446854e3d4c546cb57fcca83c',
      'actual_existing_two_stage_hidden_switch_frame':245}
    chunks=[];rows=[];missing=[];seen=set();fail=[]
    for a in range(0,1241,160):
        b=min(a+159,1240);name=f'{a:04d}-{b:04d}.json';p=folder/name
        if not p.is_file():missing.append([a,b]);continue
        assert not p.is_symlink();seen.add(name);r=json.loads(p.read_bytes())
        assert all(r[k]==v for k,v in exact.items())
        assert r['actual_halfdate_index_range']==[a,b]
        assert r['actual_halfdate_range']==[220+a/2,220+b/2]
        assert r['actual_halfdate_count']==r['actual_source_landmark_count']==len(r['rows'])==b-a+1
        assert [x['frame']for x in r['rows']]==[220+i/2 for i in range(a,b+1)]
        held=[x['frame']for x in r['rows']if x['actual_retained_host_and_rounded_full_self_contact_count'] or x['actual_rounded_socket_body_other_wood_contact_count']]
        assert held==r['held_contact_landmarks']
        assert r['exact_active_halfdate_chunk_all_pass']==(not held)
        assert r['actual_narrow_checks']==sum(x['actual_narrow_checks']for x in r['rows'])
        assert all(x['actual_active_rounded_topology']==(x['frame']>=245)for x in r['rows'])
        chunks.append(dict(path=name,sha256=sha(p),actual_halfdates=len(r['rows']),actual_narrow_checks=r['actual_narrow_checks'],held_contact_dates=held))
        rows.extend(r['rows']);fail.extend(held)
    assert seen=={p.name for p in folder.iterdir()if p.is_file()}
    full=not missing and not fail and len(rows)==1241
    result=dict(exact,scope="Independent actual active schedule full host and all old wood source halfdate collision receipt seal. Candidate actual old shape coordinates and all archived owner action curves are exact numerical reconstructions; not original historical native binary or optical acceptance.",active_halfdates_checked=len(rows),actual_full_halfdate_count_expected=1241,actual_missing_chunk_ranges=missing,held_contact_dates=fail,
        actual_narrow_checks=sum(x['actual_narrow_checks']for x in rows),actual_active_8_sided_halfdates=sum(not x['actual_active_rounded_topology']for x in rows),actual_active_16_sided_halfdates=sum(x['actual_active_rounded_topology']for x in rows),
        actual_full_active_socket_host_and_other_old_wood_halfdate_pass=full,actual_between_sample_and_native_acceptance_not_claimed=True,actual_chunk_receipts=chunks)
    if full:assert result['actual_active_8_sided_halfdates']==50 and result['actual_active_16_sided_halfdates']==1191
    out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
    if not full:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
