"""Install only independently proven low young root annulus on a separately
root-authorized V61 native master. No execution, save, or render here."""
from pathlib import Path
import json,hashlib
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def points(k):
    q=np.empty(len(k.data)*3,'<f4');k.data.foreach_get('co',q);return q.tobytes()
def install_young_root_foot(bpy,S,D,C,variant):
    variant=Path(variant);p=json.load(open(variant/'source-proof.json'));a=json.load(open(variant/'independent-3d-proof.json'));raw=(variant/'young-root-foot-target.f32').read_bytes()
    assert p['actual_candidate_ready'] and a['actual_candidate_ready'] and a['actual_source_receipt_sha256']==H((variant/'source-proof.json').read_bytes()) and H(raw)==p['actual_target_sha256']==a['actual_target_sha256'] and p['actual_no_change_after_age']==12.
    assert a['actual_changed_original_root_only_vertices']==p['actual_changed_vertices']==832 and len(p['actual_age_rows'])==len(a['actual_age_rows'])==92
    o=D.objects['Wood continuous bole · shared annual rings'];K=o.data.shape_keys.key_blocks;assert len(K)==15
    old=[points(k)for k in K];assert H(old[3])==p['actual_relative_key_sha256'];f=np.frombuffer(raw,'<f4').reshape(-1,3);r=np.frombuffer(old[3],'<f4').reshape(-1,3);ids=np.flatnonzero(np.any(f!=r,axis=1));assert len(ids)==832 and max(ids)<len(f) and min(ids)>21000
    assert len(o.modifiers)==26
    k=o.shape_key_add(name='V62 young eight living root low collar',from_mix=False);k.relative_key=K[3];k.data.foreach_set('co',f.ravel())
    u='min(1,max(0,(a-.78)/2.02))';v='min(1,max(0,(a-4.4)/7.6))';expr=f'({u}*{u}*(3-2*{u}))*(1-{v}*{v}*(3-2*{v}))';assert len(expr)<256
    fc=k.driver_add('value');dr=fc.driver;dr.type='SCRIPTED';dr.expression=expr;var=dr.variables.new();var.name='a';var.type='SINGLE_PROP';var.targets[0].id=C;var.targets[0].data_path='["Years"]'
    assert dr.is_simple_expression and points(k)==raw and [points(x)for x in K[:15]]==old and k.relative_key==K[3]
    S['actual_v62_young_root_source_candidate_only']=True
    fact={'scope':'V62 independent source young root only; exact prior15 keys retained, original26 hooks unchanged, no native stock or optical claim.','actual_prior_15_source_key_sha256':[H(x)for x in old],'actual_young_root_key_sha256':H(raw),'actual_relative_key_index':3,'actual_clock_expression':expr,'actual_new_changed_source_root_vertices':len(ids),'actual_source_proof_sha256':H((variant/'source-proof.json').read_bytes()),'actual_independent_source_proof_sha256':H((variant/'independent-3d-proof.json').read_bytes())}
    D.texts.new('V62 actual young eight root source custody').write(json.dumps(fact,sort_keys=True));return fact
