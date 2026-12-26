"""Separate actual source cohort redistribution candidate: preserve the
actual old native identity/endpoint/return schedule, replace only held
worsened decline timing with new source-mass forecast selected on both
one-frame and 12-frame collective rates. Full source replay pending.
"""
from pathlib import Path
import hashlib,json,sys
assert len(sys.argv)==2
folder=Path(sys.argv[1]);p=folder/'actual-jac-late-leaf-cohort-plan-attempt1/jac.json';f=folder/'actual-jac-late-decline-redistributed-forecast-v2-attempt1/forecast.json';neg=folder/'actual-jac-late-leaf-complete-source-attempt1/receipt.json'
def sha(p):
 with p.open('rb')as fi:return hashlib.file_digest(fi,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
assert sha(f)=='43afe9413140d2c96532a95ff4de1404c94b9c0f7acffa7842e91ddb837cecc9'and sha(neg)=='e6a9ee0f1828c525e8e7012d765531164c8b9d941fb5c61a88b821ee2b1d25e8'
q=read(p);r=read(f);n=read(neg);assert r['exact_original_late_plan_sha256']==sha(p)==n['exact_actual_source_cohort_plan_sha256'] and r['forecast_may_become_candidate']
assert len(r['actual_candidate_actor_start_end_rows'])==len(q['actual_each_existing_leaf_site_plan'])==6128
for x,y in zip(q['actual_each_existing_leaf_site_plan'],r['actual_candidate_actor_start_end_rows']):
 assert y['actor']==x['actor'];d=x['actual_two_existing_site_plan'][0];lo,hi=d['window'];assert lo==702 and hi==774 and 702<=y['begin']<y['end']<=774
 if d['unchanged']:assert y['begin']==lo and y['end']==hi
 else:assert y['end']-y['begin']>=18.-1.e-9
 d['new_begin']=y['begin'];d['new_end']=y['end']
q['scope']='Actual exact-source adjusted late cohort plan V2: redistribution of only old negative candidate decline schedule, source endpoint-weighted forecast improves both aggregate one-frame and 12-frame rates. Return schedule remains byte-exact previous plan, no source actor/geometry or before/current source change. Requires independent full changed half-date replay and exact outside knot equivalence.'
q['exact_previous_held_actual_cohort_plan_sha256']=sha(p);q['exact_previous_held_negative_collective_proof_sha256']=sha(neg);q['exact_new_forecast_sha256']=sha(f);q['actual_decline_only_schedule_changed']=True
print(json.dumps(q,ensure_ascii=False,separators=(',',':')))
