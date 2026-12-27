"""Add one independently proven actual root-flank source key, preserving
all five prior native source bole keys, source paper hosts and hooks."""
import hashlib,json
import numpy as np
from pathlib import Path
def H(b):return hashlib.sha256(b).hexdigest()
def points(k):
    a=np.empty(len(k.data)*3,'<f4');k.data.foreach_get('co',a);return a.tobytes()
def add_root_flanks(bpy,S,D,C,driver,VA,source):
    p=json.loads((source/'source-proof.json').read_bytes());raw=(source/'new-root-tube-crest-target.f32').read_bytes();assert p['actual_candidate_ready'] and H(raw)==p['actual_source_new_root_target_sha256'] and len(raw)==22913*12
    assert len(p['actual_original_root_axis_ids'])==8 and p['actual_only_eligible_inner_root_chart_vertices']==1344 and p['actual_exact_unmodified_other_wood_vertices']==21569 and all(x['actual_valid']for x in p['actual_age_rows'])
    o=D.objects['Wood continuous bole · shared annual rings'];K=o.data.shape_keys.key_blocks;assert len(K)==5 and K[4].name=='Replayed mature root-supported basal taper';old=[points(k)for k in K];assert H(old[-1])==p['actual_prior_adult_source_sha256']
    # Actual literal new root chart changes height only and leaves source
    # all other wood and every physical bark host ring invariant.
    a=np.frombuffer(old[-1],'<f4').reshape(22913,3);b=np.frombuffer(raw,'<f4').reshape(22913,3);assert np.array_equal(a[:,:2],b[:,:2]);changed=np.flatnonzero(np.any(a!=b,axis=1));assert len(changed)<=1344 and len(changed)>0
    assert np.all(b[changed,2]<=a[changed,2]) and np.max(a[changed,2]-b[changed,2])<.033
    k=o.shape_key_add(name='V46 true individual root crest preserved, broad flanks tapered',from_mix=False);k.relative_key=K[4];k.data.foreach_set('co',np.frombuffer(raw,'<f4'))
    u='min(1,max(0,(a-12)/6))';v='min(1,max(0,a/27.5))';g=f'({v}*(.60+.40*{v}))';sm=f'({u}*{u}*(3-2*{u}))';expr=f'{g}*{sm}';assert len(expr)<256;driver(k,'value',expr,VA)
    assert [points(x)for x in K[:5]]==old and points(k)==raw and all(x.driver.is_simple_expression for x in o.data.shape_keys.animation_data.drivers)
    fact=dict(actual_root_v46_source_receipt_sha256=H((source/'source-proof.json').read_bytes()),actual_original_5_bole_shape_keys_sha256=[H(x)for x in old],actual_new_exact_root_shape_key_sha256=H(points(k)),actual_changed_root_inner_chart_vertices=len(changed),actual_unchanged_xy=True,actual_new_simple_clock=expr)
    S['actual_root_v46_source_candidate_only']=True
    D.texts.new('V46 actual source root flank crest receipt').write(json.dumps(fact,sort_keys=True));return fact
