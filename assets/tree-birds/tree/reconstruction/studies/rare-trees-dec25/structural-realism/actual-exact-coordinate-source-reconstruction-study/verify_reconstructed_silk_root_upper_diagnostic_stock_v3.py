"""Independent read-only stock of distinct reconstructed root/upper diagnostic.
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
import verify_recovered_root_upper_continuous_world_merge_v1 as merge
from verify_recovered_root_upper_continuous_world_merge_v1 import owner_path
def main(root,sp,P,SHA,RECEIPT,out):
    assert Path(bpy.data.filepath).resolve()==P and source.sha(P)==SHA
    path=P.parent/'actual-root-upper-diagnostic-author-receipt.json';assert source.sha(path)==RECEIPT
    a=json.loads(P.with_suffix('.author.json').read_bytes());new=json.loads(path.read_bytes())
    assert sp=='silk' and new['species']==sp and new['actual_saved_master_sha256']==SHA==a['sha256'] and new['actual_saved_author_sha256']==source.sha(P.with_suffix('.author.json'))
    parent=P.parent.parent/'actual-rebuilt-supported-emergence-silk-v1/Persian-Silk-Rebuilt-Supported-Emergence-v1.blend'
    assert source.sha(parent)==new['actual_parent_master_sha256']
    priorstock=P.parent.parent/'actual-rebuilt-supported-emergence-silk-stock-v3/actual-rebuilt-supported-emergence-stock-receipt.json'
    assert source.sha(priorstock)==new['actual_parent_supported_emergence_stock_sha256']
    prior=json.loads(priorstock.read_bytes());assert prior['actual_supported_emergence_stock_pass'] and prior['actual_native_20um_visible_and_forced_matrix_predicate_exact']and prior['master_sha256']==source.sha(parent)
    prior_receipt=parent.parent/'actual-distinct-supported-emergence-author-receipt.json';assert source.sha(prior_receipt)==prior['author_receipt_sha256']
    r=json.loads(prior_receipt.read_bytes())
    assert r['species']==sp and r['master_sha256']==source.sha(parent) and r['author_sha256']==source.sha(parent.with_suffix('.author.json'))
    assert new['actual_complete_focal_source_seal_sha256']=='7e9f16b6e0abe05939bea7d6983d4e2748fd617e61b12d6cb4252d57eb3704e9' and new['actual_exact_source_continuous_merge_receipt_sha256']=='7c0b8e49f5d9b05bab6cee754506ad2cd3dcd09d39630341858af80bc494711a'
    E=merge.binding(root,sp);targets=E['combined'];assert source.sha(E['arr'])==source.PINS[sp]['expected_ring_archive']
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
            want=targets.get(i,xyz);assert np.array_equal(vals,want) and np.array_equal(coords(o.data.vertices,'co',3).reshape(xyz.shape[1:]),xyz[0])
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
    # Exact same proven actual hidden viewport matrix assay on the newly
    # physically edited master. Gate metadata unchanged, original 20um
    # matrix threshold retained; actual forced eval if source-hidden.
    original_diag=Path(__file__).resolve().parent/'actual-silk-supported-hidden-owner-matrix-diagnostic-v3/actual-native-hidden-owner-matrix-diagnostic.json'
    assert source.sha(original_diag)=='5402c16d31b2297b264e67cd4529af62e12275b8e684b68a610d3b6733050ec7'
    prior_diag=json.loads(original_diag.read_bytes());assert prior_diag['actual_same_20um_predicate_pass_after_explicit_evaluation']
    ids=sorted(set([0,1,6,7,8,19,42,len(hist)-1]));org=organ_rows;oi=sorted(set([0,len(org)//4,len(org)//2,3*len(org)//4,len(org)-1]));rows=[];fails=[]
    objects=[D.objects[hist[i]['native_object']]for i in ids]
    organs=[D.objects[org[j]['actor']]for j in oi]
    allactors={x.name:x for x in objects+organs+[o.parent for o in organs]}
    for f in (1,115,231,OWN['silk']['mature'],738,840):
        S.frame_set(f)
        gates={n:bool(o.hide_viewport)for n,o in allactors.items()}
        render={n:bool(o.hide_render)for n,o in allactors.items()}
        actions={n:preserve_local(o)for n,o in allactors.items()};vis={n:boolean_curves(o).copy()for n,o in allactors.items()}
        targets={}
        for i,o in zip(ids,objects):
            target=np.eye(4)
            if i>=7:
                g=float(lookup(o,'scale',0).evaluate(f));target[:3,:3]*=g
                target[:3,3]=[lookup(o,'location',j).evaluate(f)for j in range(3)]
            targets[o.name]=target
        def errors(evaluated=False):
            dg=bpy.context.evaluated_depsgraph_get()if evaluated else None
            def ob(o):return o.evaluated_get(dg)if evaluated else o
            r={}
            for o in objects:r[o.name]=float(np.max(np.abs(np.asarray(ob(o).matrix_world,dtype='f8')-targets[o.name])))
            for o in organs:
                t=ob(o);p=ob(o.parent);target=np.asarray(p.matrix_world,dtype='f8')@np.asarray(t.matrix_basis,dtype='f8')
                r[o.name]=float(np.max(np.abs(np.asarray(t.matrix_world,dtype='f8')-target)))
            return r
        before=errors();bpy.context.view_layer.update();post=errors()
        for n,o in allactors.items():
            if gates[n]:o.hide_viewport=False
        bpy.context.view_layer.update();forced=errors(True)
        for n,o in allactors.items():o.hide_viewport=gates[n]
        bpy.context.view_layer.update()
        assert all(o.hide_viewport==gates[n] and o.hide_render==render[n] and preserve_local(o)==actions[n] and np.array_equal(boolean_curves(o),vis[n])for n,o in allactors.items())
        for i,o in zip(ids,objects):
            n=o.name;row=dict(kind='wood',frame=f,axis=i,actor=n,actual_saved_hide_viewport=gates[n],actual_saved_hide_render=render[n],actual_direct_error_m=before[n],actual_view_layer_update_error_m=post[n],actual_forced_same_actor_evaluated_error_m=forced[n],actual_original_curve_identity_exact=True)
            if forced[n]>=2e-5 or (not gates[n] and post[n]>=2e-5):fails.append(row)
            rows.append(row)
        for o in organs:
            n=o.name;gn=[gates[o.parent.name],gates[n]];rn=[render[o.parent.name],render[n]]
            row=dict(kind='organ',frame=f,actor=n,actual_saved_hide_viewport=gn,actual_saved_hide_render=rn,actual_direct_error_m=before[n],actual_view_layer_update_error_m=post[n],actual_forced_same_actor_evaluated_error_m=forced[n],actual_original_curve_identity_exact=True)
            if forced[n]>=2e-5 or (not any(gn) and post[n]>=2e-5):fails.append(row)
            rows.append(row)
    assert len(rows)==len(prior_diag['rows'])==78 and not fails
    for x,y in zip(rows,prior_diag['rows']):
        assert all(x[k]==y[k]for k in ('kind','frame','actor','actual_saved_hide_viewport','actual_saved_hide_render','actual_original_curve_identity_exact'))
        assert x['actual_forced_same_actor_evaluated_error_m']<2e-5
    n=len(rows);maximum=max(x['actual_forced_same_actor_evaluated_error_m']for x in rows)
    native_world=[];S.frame_set(738);dg=bpy.context.evaluated_depsgraph_get()
    with np.load(q,allow_pickle=False)as z:
        for i,t in sorted(targets.items()):
            o=D.objects[hist[i]['native_object']];e=o.evaluated_get(dg);mesh=e.to_mesh()
            try:
                v=coords(mesh.vertices,'co',3).astype('f8');M=np.asarray(e.matrix_world,dtype='f8');world=v@M[:3,:3].T+M[:3,3]
                d=E['original'][i][0];p=E['sample'](d,t,738).reshape(-1,3)
                if i<7:g=1.;l=np.zeros(3)
                else:
                    k=f'axis_{i:04d}';dd=z[k+'_dates'];g=float(np.interp(738,dd,z[k+'_uniform_scale']));l=np.array([np.interp(738,dd,z[k+'_location'][:,j])for j in range(3)])
                error=float(np.linalg.norm(world-(p*g+l),axis=1).max());assert error<2.e-5
                native_world.append(dict(axis=i,actual_native_evaluated_vertices=len(v),maximum_actual_native_world_vertex_error_m=error))
            finally:e.to_mesh_clear()
    assert native_world==new['actual_candidate_f738_native_world_axes']
    assert source.sha(P)==SHA
    report=dict(scope='Independent actual reconstructed root/upper physical diagnostic stock. Exact prior and merged keys, all historical organ action identities and owner curves, actual f738 evaluated world geometry exact within declared tolerance. No full age/optical acceptance.',species=sp,master_sha256=SHA,author_receipt_sha256=RECEIPT,actual_native_corrected_key_count=count,actual_owner_transform_count=OWN[sp]['owner_count'],actual_organs_bound=len(organ_rows),actual_gate_changes=changed,actual_archived_original_organ_parent_gate_plan_sha256=source.sha(historic_path),actual_all_4607_historical_actor_gate_rows_exact=True,actual_source_nonzero_organ_integer_pairs=actual_world_nonzero,actual_sample_world_matrix_count=n,maximum_actual_world_matrix_residual=maximum,actual_root_upper_diagnostic_stock_pass=True,actual_same_native_20um_hidden_and_visible_matrix_predicate_exact=True,actual_prior_hidden_matrix_diagnostic_sha256=source.sha(original_diag),actual_f738_native_world_axes=native_world,actual_optical_and_full_age_acceptance_held=True,original_native_binary_recovered=False)
    (out/'actual-root-upper-diagnostic-native-stock-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
if __name__=='__main__':
    sp,p,sha,rec,o=sys.argv[sys.argv.index('--')+1:]
    main(Path(__file__).resolve().parents[2],sp,Path(p).resolve(),sha,rec,Path(o).resolve())
