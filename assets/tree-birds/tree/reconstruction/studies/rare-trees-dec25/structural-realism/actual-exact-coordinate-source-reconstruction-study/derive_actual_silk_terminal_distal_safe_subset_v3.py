"""Do not promote failed V2 distal geometry. Exact actual full integer source
failures identify 41 unsafe terminal axes. Retain only 21 candidate axes with
no implicated source failure; restore every rejected original axis exactly.
Distinct new plan requires independent full-contact replay before author.
"""
from pathlib import Path
import json,hashlib,sys,collections
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(out):
    p=D/'actual-rebuilt-silk-distal-old-plan-v2.json';assert sha(p)=='b9ff3483d254fea0ce0b39bfccb9327494fb90922d06d16aec3c19cc2376e464'
    r=json.loads(p.read_bytes());assert r['actual_eligible_selected_axis_count']==62
    chunks=[];bad=set();reasons=collections.Counter();fail=[]
    for a in (381,444,507,570,633,696,759,822):
        b=min(840,a+62);q=D/f'actual-rebuilt-silk-distal-all-integer-v2/{a}-{b}.json';x=json.loads(q.read_bytes())
        assert x['actual_source_candidate_plan_sha256']==sha(p) and x['actual_source_integer_range']==[a,b]and x['actual_source_integer_frames']==b-a+1
        assert x['actual_failure_count']==len(x['actual_failure_rows'])
        chunks.append(dict(path=str(q.relative_to(D)),sha256=sha(q),source_range=[a,b],actual_failure_count=x['actual_failure_count']))
        for w in x['actual_failure_rows']:
            ids=[w['axis']]if 'axis'in w else w['axis_pair'];bad.update(ids);reasons[w['reason']]+=1;fail.append(w)
    ids={x['axis']for x in r['actual_local_source_candidate_axis_rows']};safe=ids-bad
    assert len(ids&bad)==41 and len(safe)==21 and len(fail)==790
    rows=[x for x in r['actual_local_source_candidate_axis_rows']if x['axis']in safe]
    r['scope']='Distinct conservative terminal woody support subset V3. Failed original rebuilt V2 all-age correction not propagated; 21 axes with no implicated actual full integer source failure retained, 41 affected axes restored exact original. Independent complete selected-source replay required before actual native author.'
    r['actual_prior_failed_distal_v2_plan_sha256']=sha(p);r['actual_prior_failed_distal_v2_complete_source_receipts']=chunks
    r['actual_prior_failed_distal_v2_failure_count']=len(fail);r['actual_prior_failed_distal_v2_failure_reasons']=dict(reasons)
    r['actual_prior_failed_distal_v2_implicated_axes']=sorted(ids&bad);r['actual_safe_subset_axes']=sorted(safe)
    r['actual_eligible_selected_axis_count']=len(rows);r['actual_touched_stored_key_count']=sum(x['actual_changed_stored_keys']for x in rows);r['actual_local_source_candidate_axis_rows']=rows
    r['actual_focal_old_candidate_organ_support_rows']=[x for x in r['actual_focal_old_candidate_organ_support_rows']if x['axis']in safe]
    r['actual_all_full_physical_and_visual_checks_pending']=True
    assert not out.exists();out.write_text(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
    print('actual',len(rows),r['actual_touched_stored_key_count'],'safe source, prior full failure',len(fail),'SHA',sha(out))
if __name__=='__main__':main(Path(sys.argv[1]))
