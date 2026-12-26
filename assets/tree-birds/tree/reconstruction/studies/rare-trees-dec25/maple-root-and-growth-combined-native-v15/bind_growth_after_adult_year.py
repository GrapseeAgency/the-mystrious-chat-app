"""No-native exact V12 adult-year acceptance prerequisite binder for the
separate persistent growth continuation. Do not bind partial author/static
alone. Preserve all original native and source files; root runs this only
once all actual annual and 398 physical flight proof scopes have passed.
"""
import sys,json,hashlib
from pathlib import Path
V12='f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693';AUTH='0012c9254b8eb28d90d691f54753a93748a61c471b39fc0a274db63cc9c548b6';STOCK='d1b9629f883de650a280bd88fe2dd9d4d3bb64c0ba0f6b54d9cfa7c437d95a65'
YEAR={'verify-year-43-720':[43,484,720],'verify-year-721-770':[721,750,770],'verify-year-810-880':[810,845,880],'verify-year-930-1085':[930,970,1085]};FLIGHT={'verify-flight-937-943':[937,943],'verify-flight-944-950':[944,950],'verify-flight-951-957':[951,957],'verify-flight-958-963':[958,963]}
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(base,out,raypin):
    base=Path(base);out=Path(out);r=base/'japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed';m=r/'Japanese-Maple-Adult-Year-V12.blend';a=r/'author-proof.json';s=r/'verify-source/proof.json';assert H(m)==V12 and H(a)==AUTH and H(s)==STOCK
    ar=json.loads(a.read_bytes());assert ar['native_sha256']==V12 and ar['native_bytes']==m.stat().st_size and ar['source_V11_sha256']=='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54'
    records=[];date_rows=[];flight=[]
    for n in ['verify-source',*YEAR,*FLIGHT]:
        p=r/n/'proof.json';assert p.is_file()and not p.is_symlink();q=json.loads(p.read_bytes());assert q['independent_reopen']and q['actual_original_and_new_source_full_static_ledger_valid']and q['native_sha256']==V12 and q['exact_author_sha256']==AUTH
        if n=='verify-source':assert q['scope']==n and H(p)==STOCK
        elif n in YEAR:
            assert q['scope']=='verify-year';rows=q['actual_clock_and_organic_seat_dates'];assert [x['frame']for x in rows]==YEAR[n];date_rows+=rows
        else:
            assert q['scope']=='verify-flight';rr=q['actual_all_native_wing_member_release_rows'];assert all(FLIGHT[n][0]<=x['release']<=FLIGHT[n][1]for x in rr);flight+=rr
        records.append(dict(scope=n,sha256=H(p)))
    assert len(date_rows)==12 and len(flight)==398 and len({x['object']for x in flight})==398 and all(x['actual_no_renderable_or_evaluated_geometry_before_release']and x['actual_exact_real_size_mesh_on_release']and x['actual_Evaluated_world_release_support_error_m']<3e-6 for x in flight)
    q=next(x for x in date_rows if x['frame']==845);assert q['actual_native_new_leaf_instances']>=3304
    for f in (43,484,720,721):
        x=next(q for q in date_rows if q['frame']==f);assert x['actual_native_new_leaf_instances']==0 and x['actual_native_new_leaf_faces']==0 and all(y['actual_native_active_instance_count']==0 for y in x['actual_native_organ_instances'])
    z=dict(scope='Exact previous V12 independent source, all12 annual dates and all398 physical separate wing release rows accepted; prerequisite for isolated first-growth refinement only.',native_sha256=V12,author_sha256=AUTH,static_sha256=STOCK,actual_independent_adult_year_and_release_scope_receipts=records,actual_12_annual_dates=[x['frame']for x in date_rows],actual_all_398_wing_release_rows_preserved=True,actual_exact_original_adult_year_and_flight_dynamic_prerequisite=True)
    ray=base/'japanese-maple/native-v11-root-fork-anatomy-diagnostic-v1/ray-proof.json';assert ray.is_file()and not ray.is_symlink()and H(ray)==raypin
    q=json.loads(ray.read_bytes());assert q['native_sha256']=='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54'and q['stock_sha256']=='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20'and q['actual_native_RGB_sha256']=='67a756614a02e30d99fc883876a7e1fe4434278dd4a56920f3d11b5913579f90'and q['actual_scene_and_source_restored']and q['actual_all_53505_world_vertex_sha256']=='b09e1ca321bee9f2d10668b95b23891799c2e9f69e282b877ee4ceb59b31cb28' and len(q['actual_pixel_rows'])==32
    assert q['actual_root_continuous_surface_samples']>0 and q['actual_exact_root_selected_lateral_sections']
    z['actual_V11_native_root_fork_diagnostic_sha256']=raypin
    assert out==base/'japanese-maple/root-and-growth-combined-source-v15-expectations/v12-and-root-accepted-inputs.json'and not out.exists()
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
    print(out,H(out),out.stat().st_size)
if __name__=='__main__':assert len(sys.argv)==4;main(*sys.argv[1:])
