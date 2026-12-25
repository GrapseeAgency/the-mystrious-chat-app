"""Compare D7 independent native discharge with the exact D6 base and
juvenile receipts. Only recorded root-specific change and the two file
identity fields may differ; every other old source measurement is retained.
"""
from pathlib import Path
import sys,json,hashlib
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def only(d,ignore):return {k:v for k,v in d.items()if k not in ignore}
def main(base,new):
    old=base/'colorado-blue-spruce/native-reopen-clean-d6'
    a0=old/'native-reopen-base.json';j0=old/'juvenile-native-proof.json';m0=base/'colorado-blue-spruce/native-author-d6-neutral/Colorado-Blue-Spruce-Native-D6.blend'
    assert disk(a0)=='205f66469e1fa6a65aef7f5f193ac854f161b52daef01859000f3b5e592d7e30'
    assert disk(j0)=='78909eb16c17d81b04f03dfbe937ea6239529c5f87d3bc621733adcb56823bda'
    assert disk(m0)=='75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c'
    m=new/'Colorado-Blue-Spruce-Native-D7.blend';n=new/'native-reopen-base.json';j=new/'juvenile-native-proof.json';q=new/'author-proof.json'
    auth=read(q);A,B=read(a0),read(n);J,K=read(j0),read(j)
    assert A['verified']and B['verified']and J['verified']and K['verified']
    assert B['sha256']==K['native_sha256']==auth['native_sha256']==disk(m)
    assert B['exact_bytes']==K['native_bytes']==auth['native_bytes']==m.stat().st_size
    assert only(A,('sha256','exact_bytes','structural_realism'))==only(B,('sha256','exact_bytes','structural_realism'))
    assert only(J,('native_sha256','native_bytes'))==only(K,('native_sha256','native_bytes'))
    U,V=A['structural_realism'],B['structural_realism'];assert only(U,('native_time_observations','actual_reopened_root_terrain'))==only(V,('native_time_observations','actual_reopened_root_terrain','D7_actual_root_grade'))
    X,Y=U['actual_reopened_root_terrain'],V['actual_reopened_root_terrain'];assert only(X,('native_evaluated_root_grade_over_growth_and_season',))==only(Y,('native_evaluated_root_grade_over_growth_and_season',))
    for x,y in zip(X['native_evaluated_root_grade_over_growth_and_season'],Y['native_evaluated_root_grade_over_growth_and_season']):
        assert x['frame']==y['frame']and y['max_evaluated_root_tip_above_real_terrain_m']<.006
        if x['frame']in (43,85):assert y['max_evaluated_root_tip_above_real_terrain_m']<x['max_evaluated_root_tip_above_real_terrain_m']-.04
        else:assert x==y
    assert len(U['native_time_observations'])==len(V['native_time_observations'])==11
    for x,y in zip(U['native_time_observations'],V['native_time_observations']):
        assert only(x,('D5.1_actual_live_skin_radius_and_age',))==only(y,('D5.1_actual_live_skin_radius_and_age',))
        if 'D5.1_actual_live_skin_radius_and_age'not in x:
            assert 'D5.1_actual_live_skin_radius_and_age'not in y;continue
        a,b=x['D5.1_actual_live_skin_radius_and_age'],y['D5.1_actual_live_skin_radius_and_age']
        if x['frame']in (241,423):assert a==b;continue
        assert x['frame']in (43,85)
        fields=('actual_live_radius_reconstruction_max_error_m','actual_radius_and_age_witnesses')
        assert only(a,fields)==only(b,fields)and a['actual_live_radius_reconstruction_max_error_m']<3e-5 and b['actual_live_radius_reconstruction_max_error_m']<3e-5
        assert len(a['actual_radius_and_age_witnesses'])==len(b['actual_radius_and_age_witnesses'])
        count=0
        for u,v in zip(a['actual_radius_and_age_witnesses'],b['actual_radius_and_age_witnesses']):
            if u.get('axis')==32 and u['kind']=='actual_existing_support':
                assert only(u,('measured_live_radius_m',))==only(v,('measured_live_radius_m',))
                assert abs(v['measured_live_radius_m']-v['live_radius_m'])<3e-5 and abs(u['measured_live_radius_m']-v['measured_live_radius_m'])<3e-5
                count+=1
            else:assert u==v
        assert count==3
    R=V['D7_actual_root_grade'];T=auth['actual_author_root_grade'];rows={x['frame']:x for x in R['actual_age_grade_observations']};oldrows={x['frame']:x for x in T['actual_age_grade_observations']}
    assert only(R,('actual_age_grade_observations',))==only(T,('actual_age_grade_observations',))
    assert set(rows)=={1,43,85,135,241,338,423,506,593,672,696} and set(oldrows)=={1,43,85,135,170,200,239,241,423,593}
    assert all(rows[f]==oldrows[f]for f in set(rows)&set(oldrows))
    assert rows[43]['actual_exposed_root_radius_m']<.10 and rows[43]['actual_camera_selection_with_old_grade_margin_radius_m']<.12
    assert all(x['actual_root_burial_shape_value']==0. and x['mature_old_root_shape_exact_when_no_correction']for x in rows.values()if x['age_years']>=19.5)
    result=dict(scope='Exact old D6 base and juvenile observations remain, except explicitly age-specific root grade and its radius measurement; no artistic acceptance.',old_D6_native_sha256=disk(m0),D7_native_sha256=disk(m),D7_author_sha256=disk(q),D7_independent_base_sha256=disk(n),D7_independent_juvenile_sha256=disk(j),D6_all_original_nonroot_receipt_fields_exact=True,D6_entire_juvenile_receipt_exact_except_native_identity=True,D6_mature_root_tip_and_radius_receipts_exact=True,actual_early_changed_root_tip_grade=[x for x in Y['native_evaluated_root_grade_over_growth_and_season']if x['frame']in (43,85)],author_and_independent_common_root_samples_exact=sorted(set(rows)&set(oldrows)),actual_f43_root_grade=rows[43])
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':
    assert len(sys.argv)==3;main(*map(Path,sys.argv[1:]))
