"""Compose actual independent early root source contact chunk receipts.
Mixed V1/V2 allowed only because exact 11-date receipt bytes are identical,
including all original true triangle witness classifications.
"""
from pathlib import Path
import json,hashlib,sys
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(out):
    assert not out.exists()
    a=D/'actual-jac-grounded-early-six-roots-all-wood-focal-v2/actual-source-focal.json'
    b=D/'actual-jac-grounded-early-six-roots-all-wood-focal-v3/actual-source-focal.json'
    assert sha(a)==sha(b)=='5b9f05f1dfe9126949fc8f72e130d0a9d25a6ac78c102e18a8e010de55a51c0b'
    p0=D/'verify_actual_jac_grounded_early_six_roots_all_wood_halfdate_chunk_v1.py';p1=D/'verify_actual_jac_grounded_early_six_roots_all_wood_halfdate_chunk_v2.py'
    assert sha(p0)=='cf612ce5e345aeddb631ed62c86ee9f4eb620229488605de13ef7350bb3ddca9' and sha(p1)=='3ba17abd162cda9722b067631b2fce96250102a2d9210db2a96ce2b2ce0b3d33'
    pieces=[];missing=[];held=[];seen=[]
    for first in range(0,439,40):
        last=min(438,first+39);name=f'{first:03d}-{last:03d}.json'
        p=D/('actual-jac-grounded-early-six-roots-all-wood-halfdate-chunks-v1' if first==0 else 'actual-jac-grounded-early-six-roots-all-wood-halfdate-chunks-v2')/name
        if not p.exists() or not p.stat().st_size:missing.append([first,last]);continue
        r=json.loads(p.read_bytes());assert r['species']=='jac' and len(r['rows'])==last-first+1
        assert [x['frame']for x in r['rows']]==[1+i*.5 for i in range(first,last+1)]
        assert r['actual_source_focal_dates']==len(r['rows'])
        n=sum(x['actual_new_possible_contacts']for x in r['rows']);permitted=sum(len(x['actual_strict_permitted_basal_root_collar_contacts'])for x in r['rows']);fail=sum(len(x['actual_held_unrelated_or_exposed_triangle_contacts'])for x in r['rows'])
        assert n==permitted+fail
        if r['actual_held_focal_dates']or not r['actual_all_six_early_root_focal_old_wood_source_pass']:held.extend(r['actual_held_focal_dates'])
        seen.extend(x['frame']for x in r['rows'])
        pieces.append(dict(path=str(p.relative_to(D)),sha256=sha(p),bytes=p.stat().st_size,actual_checked_range=[first,last],actual_source_halfdates=len(r['rows']),actual_pair_fans=r['actual_all_wood_pair_fan_checks'],actual_original_organ_station_checks=r['actual_all_organic_material_anchor_checks'],actual_new_possible_touched_pairs=n,actual_strict_permitted_contacts=permitted,actual_held_contacts=fail))
    q=D/'actual-jac-early-roots-continuous-unrelated-v1.json';assert sha(q)=='d515cb09d1ceb5aa9d3dd7a2d4b25020b4640ffe15eaf43dd3bf61dc3368d738'
    result=dict(scope='Exact mixed acceleration actual early Jac six root source all old wood and parent-collar halfdate contact witness composition. Continuous unrelated non-root separation source proof separate. Native art not claimed.',species='jac',actual_exact_acceleration_focal_differential_sha256=sha(a),actual_continuous_non_root_source_separation_sha256=sha(q),actual_halfdates_checked=len(seen),actual_expected_halfdates=439,actual_pair_fans=sum(x['actual_pair_fans']for x in pieces),actual_new_possible_contacts=sum(x['actual_new_possible_touched_pairs']for x in pieces),actual_strict_permitted_contacts=sum(x['actual_strict_permitted_contacts']for x in pieces),actual_held_contacts=sum(x['actual_held_contacts']for x in pieces),actual_held_dates=held,actual_missing_chunks=missing,actual_complete_halfdate_source_proof_pass=not held and not missing,pieces=pieces)
    out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='pieces'}))
    if held or missing:raise SystemExit(3)
if __name__=='__main__':run(Path(sys.argv[1]))
