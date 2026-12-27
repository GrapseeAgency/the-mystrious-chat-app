"""Literal independent V49 geometric age/local day living cortex source keys.
Nine real cycle targets relative to V46 physical root/wood source key; old
six source shape keys and all 109 sheet/branch hosts remain intact."""
import hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def points(k):
    a=np.empty(len(k.data)*3,'<f4');k.data.foreach_get('co',a);return a.tobytes()
def install_relief(bpy,S,D,C,driver,VA,VD,source,separation):
    p=Path(source);q=(p/'source-proof.json').read_bytes();raw=(p/'new-cortex-day-relief-poses.f32').read_bytes();P=json.loads(q);r=(Path(separation)/'source-proof.json').read_bytes();R=json.loads(r)
    assert H(q)=='cb8d73348fa7f7e8c91023573e264b5ac8554282761fe6106f31aba526ecb533' and H(r)=='6704c5611d7886a16c4273519c84af2fe919b212d72b72edcbdf5ea1cf8f4e36' and H(raw)==P['actual_source_day_relief_sha256']==R['actual_source_relief_sha256']=='3c3698277120ea2181ff2dcd128c0b8a68e468399da0df96915674805045ab45'
    assert P['actual_candidate_ready'] and R['actual_candidate_ready'] and R['actual_total_aabb_overlap_pairs']==0 and R['actual_min_separating_axis_interval_m']>.012 and P['actual_source_day_cycle_closed_exact']
    o=D.objects['Wood continuous bole · shared annual rings'];K=o.data.shape_keys.key_blocks;assert len(K)==6 and K[5].name.startswith('V46 true individual root crest');old=[points(x)for x in K];assert H(old[-1])==P['actual_root_flank_target_sha256']
    n=len(K[5].data);a=np.frombuffer(raw,'<f4').reshape(9,n,3);assert np.array_equal(a[0],a[-1]);days=[x['day']for x in P['actual_source_day_rows']];assert days==[0.,45.,90.,135.,180.,225.,270.,315.,365.]
    g='min(1,max(0,a/27.5))';u='min(1,max(0,(a-12)/5))';w=f'({g}*(.60+.40*{g}))*({u}*{u}*(3-2*{u}))';actual=[]
    for i,d in enumerate(days):
        expr0=f'max(0,min(1,({days[i+1]:.1f}-d)/{days[i+1]-d:.1f}))' if i==0 else f'max(0,min(1,(d-{days[i-1]:.1f})/{d-days[i-1]:.1f}))' if i==len(days)-1 else f'max(0,min(1,(d-{days[i-1]:.1f})/{d-days[i-1]:.1f},({days[i+1]:.1f}-d)/{days[i+1]-d:.1f}))'
        expr=f'({w})*({expr0})';assert len(expr)<256;k=o.shape_key_add(name=f'V49 true local day cortex relief {int(d):03d}',from_mix=False);k.relative_key=K[5];k.data.foreach_set('co',a[i].ravel());driver(k,'value',expr,VA+VD)
        x=points(k);assert x==a[i].tobytes() and H(x)==P['actual_source_day_rows'][i]['actual_day_shape_sha256'];actual.append(dict(day=d,actual_key_sha256=H(x),driver=expr))
    assert [points(k)for k in K[:6]]==old and len(K)==15 and all(x.driver.is_simple_expression for x in o.data.shape_keys.animation_data.drivers)
    fact=dict(actual_source_relief_receipt_sha256=H(q),actual_independent_paper_separation_sha256=H(r),actual_exact_original_six_wood_keys=[H(b)for b in old],actual_new_relief_exact_key_rows=actual,actual_local_day_cycle_exact=True,actual_candidate_only=True)
    D.texts.new('V49 actual physical living-cortex source relief').write(json.dumps(fact,sort_keys=True));return fact
