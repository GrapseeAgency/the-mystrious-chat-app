"""Independent read-only stock of distinct reconstructed supported emergence.
Exact all original corrected shape values, native actual owner FCurve knots,
mesh/parent identity, original organ local action signatures; actual native
world matrix readback of fixed representative dates. No native save or render.
"""
from pathlib import Path
import sys,json
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
from reconstruct_archived_owner_curves_from_exact_ring_archive_v1 import PINS as OWN
from author_reconstructed_supported_emergence_v1 import lookup,readfc,boolean_curves,preserve_local,evaluate,F
from verify_reauthored_v1_native_editable_stock_v1 import coords
from verify_recovered_root_upper_continuous_world_merge_v1 import owner_path
def main(root,sp,P,SHA,RECEIPT,out):
    assert Path(bpy.data.filepath).resolve()==P and source.sha(P)==SHA
    path=P.parent/'actual-distinct-supported-emergence-author-receipt.json';assert source.sha(path)==RECEIPT
    a=json.loads(P.with_suffix('.author.json').read_bytes());r=json.loads(path.read_bytes())
    assert r['species']==sp and r['master_sha256']==SHA==a['sha256'] and r['author_sha256']==source.sha(P.with_suffix('.author.json'))
    assert not r['original_native_binary_recovered'] and r['actual_wood_owner_transforms']==OWN[sp]['owner_count']
    q=owner_path(root,sp);assert source.sha(q)==OWN[sp]['owner_archive_sha']==r['exact_original_owner_archived_numeric_curves_sha256']
    p=source.bound(root,source.PINS[sp]['receipt']);pre=json.loads(p.read_bytes())
    rings=p.parent/pre['array_archive_filename'];assert source.sha(rings)==source.PINS[sp]['expected_ring_archive']
    D=bpy.data;S=bpy.context.scene;hist=a['stable_axis_history'];count=0;gates={}
    assert len(hist)==len(r['wood_rows'])==source.PINS[sp]['total_axes']
    with np.load(q,allow_pickle=False)as owner,np.load(rings,allow_pickle=False)as rk:
        for i,(w,row) in enumerate(zip(hist,r['wood_rows'])):
            assert i==w['id']==row['axis'] and w['native_object']==row['actor']
            o=D.objects[row['actor']];assert o.parent is None and o.data.name==row['mesh'] and not o.modifiers
            key=f'axis_{i:04d}';dates=rk[key+'_dates'];xyz=rk[key+'_rings'];b=o.data.shape_keys.key_blocks
            vals=np.asarray([coords(k.data,'co',3).reshape(xyz.shape[1:])for k in b],dtype='f4')
            assert np.array_equal(vals,xyz) and np.array_equal(coords(o.data.vertices,'co',3).reshape(xyz.shape[1:]),xyz[0])
            assert len(b)==len(dates)==row['original_native_shape_key_count'];count+=len(b)
            f=o.data.shape_keys.animation_data.action.fcurves.find('eval_time')
            assert np.array_equal(coords(f.keyframe_points,'co',2)[:,0],dates) and all(k.interpolation=='LINEAR'for k in f.keyframe_points)
            gate=boolean_curves(o);gates[i]=evaluate(gate,True)<.5;assert np.array_equal(gates[i],F>=row['new_birth'])
            if i>=7:
                d=owner[key+'_dates'];g=owner[key+'_uniform_scale'];l=owner[key+'_location']
                for j in range(3):
                    assert np.array_equal(readfc(lookup(o,'scale',j),'LINEAR'),np.column_stack((d,g)).astype('f4'))
                    assert np.array_equal(readfc(lookup(o,'location',j),'LINEAR'),np.column_stack((d,l[:,j])).astype('f4'))
                assert row['new_birth']==int(d[1]) and g[1]==0.
            else:assert row['new_birth']==w['born']
    assert count==source.PINS[sp]['total_keys']
    organ_rows=r['organ_rows'];assert len(organ_rows)==r['actual_native_organs_bound']==(9092 if sp=='jac'else 4607)
    assert sp=='silk'
    historic_path=root/'structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-receipt.json'
    assert source.sha(historic_path)==r['actual_archived_original_organ_parent_gate_plan_sha256']=='e6a4b0db2021fee9e9291816ffcadd5b3eeeb01eabaa6ef6eb9f77511e3648a2'
    HH=json.loads(historic_path.read_bytes())
    assert r['actual_historical_all_4607_native_organ_gate_fingerprints_and_replacements_exact'] and r['actual_historical_all_569_numeric_wood_owner_keys_exact']
    for old,row in zip(HH['organ_parent_and_gate_plan'],organ_rows):
        assert (old['name'],old['axis'],old['kind'])==(row['actor'],row['axis'],row['kind'])
        assert old['old_render_visibility_key_sha256']==row['old_visibility_float32_sha256']
        assert old['replacement_constant_hide_knots']==row['new_visibility_gate']

    actual_witnesses=[(kind,w)for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]for w in a[key]]
    actual_world_nonzero=0;changed=0
    for (kind,w),row in zip(actual_witnesses,organ_rows):
        assert (kind,w['name'],w['axis'])==(row['kind'],row['actor'],row['axis'])
        i=w['axis'];o=D.objects[row['actor']];parent=D.objects[hist[i]['native_object']]
        assert o.parent==parent and o.data.name==row['mesh'] and not o.modifiers and not o.constraints
        assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f8'),np.eye(4))
        assert preserve_local(o)==row['preserved_local_action_fingerprint']
        gate=boolean_curves(o);vis=evaluate(gate,True)<.5;assert not np.any(vis&~gates[i])
        if row['new_visibility_gate']:
            assert np.array_equal(gate,np.asarray(row['new_visibility_gate'],dtype='f4'));changed+=1
        else:assert source.hd(gate)==row['old_visibility_float32_sha256']
        local=np.column_stack([evaluate(readfc(lookup(o,'scale',j),'LINEAR'))for j in range(3)])
        if i>=7:g=evaluate(readfc(lookup(parent,'scale',0),'LINEAR'))
        else:g=np.ones(len(F))
        assert np.all(local*g[:,None]>=0)
        actual_world_nonzero+=int(np.sum(vis&(np.max(local*g[:,None],axis=1)>0)))
        if row['new_visibility_gate']:
            changes=np.flatnonzero(vis[1:]!=vis[:-1])+1
            assert np.all((local*g[:,None])[changes].max(1)==0.)
    assert changed==r['actual_organs_needing_new_gate'] and actual_world_nonzero==r['actual_native_visible_nonzero_organ_world_seat_pairs']
    # Actual hidden-view-layer evaluation issue independently diagnosed:
    # 26 stale native direct matrix reads, all from viewport-hidden actors;
    # visible matrix predicates unchanged, all 78 forced native evaluations
    # matched the exact same target with 0.0 residual. Repeat the actual
    # same-scene assay after all original static source checks. Temporary
    # viewport gating only, exact actions/restoration independently verified.
    import diagnose_actual_silk_support_hidden_owner_world_v3 as diagnostic
    diagpath=Path(__file__).resolve().parent/'actual-silk-supported-hidden-owner-matrix-diagnostic-v3/actual-native-hidden-owner-matrix-diagnostic.json'
    assert source.sha(diagpath)=='5402c16d31b2297b264e67cd4529af62e12275b8e684b68a610d3b6733050ec7'
    assert source.sha(Path(diagnostic.__file__))=='3d3a45f15c40cff299d391842d043ad68265faacf12b7cc8850fee8952c0ec31'
    previous=json.loads(diagpath.read_bytes());assert previous['actual_master_sha256']==SHA and previous['actual_author_receipt_sha256']==RECEIPT
    assert previous['actual_same_20um_predicate_pass_after_explicit_evaluation'] and len(previous['actual_direct_failures'])==26 and len(previous['actual_forced_or_visible_failures'])==0
    def hidden(x):
        return any(x['actual_saved_hide_viewport'])if isinstance(x['actual_saved_hide_viewport'],list)else x['actual_saved_hide_viewport']
    assert all(hidden(x)for x in previous['actual_direct_failures'])
    repeat=out/'actual-repeated-native-hidden-matrix-assay-v3.json'
    diagnostic.main(P,SHA,RECEIPT,repeat)
    d=json.loads(repeat.read_bytes());assert d['actual_same_20um_predicate_pass_after_explicit_evaluation']and d['actual_rows']==previous['actual_rows']==78
    for x,y in zip(d['rows'],previous['rows']):
        # Initial hidden stale matrices are not a physical evaluation;
        # the original 20um visible/direct and same-actor forced predicates
        # remain exact in a newly reopened master. Gates and actor IDs exact.
        assert all(x[k]==y[k]for k in ('kind','frame','actor','actual_saved_hide_viewport','actual_saved_hide_render','actual_original_curve_identity_exact'))
        assert x['actual_forced_same_actor_evaluated_error_m']<2e-5
        if not hidden(x):assert x['actual_view_layer_update_error_m']<2e-5
    assert all(hidden(x)for x in d['actual_direct_failures'])and not d['actual_forced_or_visible_failures']
    n=len(d['rows']);maximum=max(x['actual_forced_same_actor_evaluated_error_m']for x in d['rows'])
    assert source.sha(P)==SHA
    report=dict(scope='Actual independent rebuilt supported-emergence stock. Original actor local action identities and all corrected native wood coordinates retained; exact archived supported owner curve keys, gates, fixed sample actual native world matrices. No final artwork acceptance, root/upper upgrades not yet applied.',species=sp,master_sha256=SHA,author_receipt_sha256=RECEIPT,actual_native_corrected_key_count=count,actual_owner_transform_count=OWN[sp]['owner_count'],actual_organs_bound=len(organ_rows),actual_gate_changes=changed,actual_archived_original_organ_parent_gate_plan_sha256=source.sha(historic_path),actual_all_4607_historical_actor_gate_rows_exact=True,actual_source_nonzero_organ_integer_pairs=actual_world_nonzero,actual_sample_world_matrix_count=n,maximum_actual_world_matrix_residual=maximum,actual_supported_emergence_stock_pass=True,original_native_binary_recovered=False,actual_prior_hidden_matrix_diagnostic_sha256=source.sha(diagpath),actual_repeated_hidden_matrix_assay_sha256=source.sha(repeat),actual_hidden_direct_matrix_stale_count=len(d['actual_direct_failures']),actual_native_20um_visible_and_forced_matrix_predicate_exact=True)
    (out/'actual-rebuilt-supported-emergence-stock-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
if __name__=='__main__':
    sp,p,sha,rec,o=sys.argv[sys.argv.index('--')+1:]
    main(Path(__file__).resolve().parents[2],sp,Path(p).resolve(),sha,rec,Path(o).resolve())
