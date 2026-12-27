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
    # Fixed actual world readback at biologically meaningful original dates;
    # include expected hidden owners and earliest persistent branches.
    selected=[hist[i]['native_object']for i in sorted(set([0,1,6,7,8,19,42,len(hist)-1]))]
    organ_ids=sorted(set([0,len(organ_rows)//4,len(organ_rows)//2,3*len(organ_rows)//4,len(organ_rows)-1]))
    maximum=0.;n=0
    for f in (1,115,231,OWN[sp]['mature'],738,840):
        S.frame_set(f)
        for name in selected:
            o=D.objects[name];target=np.eye(4)
            i=next(w['id']for w in hist if w['native_object']==name)
            if i>=7:
                g=float(lookup(o,'scale',0).evaluate(f));target[:3,:3]*=g
                target[:3,3]=[lookup(o,'location',j).evaluate(f)for j in range(3)]
            err=float(np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-target)));maximum=max(maximum,err);assert err<2e-5
            n+=1
        for i in organ_ids:
            o=D.objects[organ_rows[i]['actor']]
            expected=np.asarray(o.parent.matrix_world,dtype='f8')@np.asarray(o.matrix_basis,dtype='f8')
            err=float(np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-expected)));maximum=max(maximum,err);assert err<2e-5
            n+=1
    assert source.sha(P)==SHA
    report=dict(scope='Actual independent rebuilt supported-emergence stock. Original actor local action identities and all corrected native wood coordinates retained; exact archived supported owner curve keys, gates, fixed sample actual native world matrices. No final artwork acceptance, root/upper upgrades not yet applied.',species=sp,master_sha256=SHA,author_receipt_sha256=RECEIPT,actual_native_corrected_key_count=count,actual_owner_transform_count=OWN[sp]['owner_count'],actual_organs_bound=len(organ_rows),actual_gate_changes=changed,actual_source_nonzero_organ_integer_pairs=actual_world_nonzero,actual_sample_world_matrix_count=n,maximum_actual_world_matrix_residual=maximum,actual_supported_emergence_stock_pass=True,original_native_binary_recovered=False)
    (out/'actual-rebuilt-supported-emergence-stock-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
if __name__=='__main__':
    sp,p,sha,rec,o=sys.argv[sys.argv.index('--')+1:]
    main(Path(__file__).resolve().parents[2],sp,Path(p).resolve(),sha,rec,Path(o).resolve())
