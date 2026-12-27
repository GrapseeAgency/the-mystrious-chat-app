"""Compose exactly ten actual recovered-source developmental focal receipts.
Do not label a focal composition as complete source/native/optical acceptance.
"""
import json,hashlib,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(out):
    assert not out.exists()
    s=D/'verify_actual_reconstructed_root_upper_combined_focal_v2.py';assert sha(s)=='b8c1020fb77224e23d492a0885451ea23a8c2e7c934f85dfe1fead1c0f06932b'
    p=D/'actual-silk-root-upper-continuous-world-merge-v2.json';assert sha(p)=='7c0b8e49f5d9b05bab6cee754506ad2cd3dcd09d39630341858af80bc494711a'
    frames=(1,221,245,338,401,451,474,506,738,840);rows=[];held=[]
    for f in frames:
        q=D/f'actual-silk-reconstructed-root-upper-combined-f{f}-v2.json';r=json.loads(q.read_bytes())
        assert r['species']=='silk' and r['archived_original_structural_author_sha256']=='0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe'
        assert r['actual_gate_source_sha256']=='91088187fb2b2afb6ba9851d1de790dc753c78eca9681314d530711d035c2187'
        assert len(r['rows'])==r['actual_focal_source_dates']==1
        a=r['rows'][0];assert a['frame']==f and r['actual_changed_pair_fan_checks']==a['actual_changed_pair_fans']
        if a['failures'] or not r['actual_combined_source_focal_pass'] or r['actual_held_focal_dates']:held.append(f)
        rows.append(dict(frame=f,path=q.name,sha256=sha(q),actual_changed_axes=a['actual_changed_axes'],actual_min_changed_triangle_area_ratio=a['actual_min_changed_triangle_area_ratio'],actual_root_underside_ring_checks=a['actual_root_underside_ring_checks'],actual_child_parent_bracket_checks=a['actual_child_parent_bracket_checks'],actual_old_organ_anchor_checks=a['actual_old_organ_anchor_checks'],actual_changed_pair_fans=a['actual_changed_pair_fans'],actual_candidate_possible_touched_pairs=a['actual_candidate_possible_touched_pairs'],actual_intentional_or_concealed_parent_contacts=len(a['actual_permitted_intentional_or_concealed_parent_contacts']),actual_unresolved_failures=a['failures']))
    sums={k:sum(r[k]for r in rows)for k in ('actual_root_underside_ring_checks','actual_child_parent_bracket_checks','actual_old_organ_anchor_checks','actual_changed_pair_fans','actual_candidate_possible_touched_pairs','actual_intentional_or_concealed_parent_contacts')}
    res=dict(scope='Exact reconstructed Silk root foot/crest + V5 upper actual source ten-date focal proof and continuous changed-region separation; unrelated between-date and full visible/native optical acceptance not claimed.',species='silk',source_sha256=sha(s),continuous_region_separation_receipt_sha256=sha(p),actual_focal_dates_checked=len(rows),actual_held_dates=held,actual_all_ten_source_focal_dates_pass=not held,actual_minimum_changed_triangle_area_ratio=min(r['actual_min_changed_triangle_area_ratio']for r in rows),actual_native_optical_full_age_acceptance_held=True,aggregate=sums,rows=rows)
    out.write_text(json.dumps(res,indent=2)+'\n')
    print(json.dumps({k:v for k,v in res.items()if k!='rows'}))
    if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]))
