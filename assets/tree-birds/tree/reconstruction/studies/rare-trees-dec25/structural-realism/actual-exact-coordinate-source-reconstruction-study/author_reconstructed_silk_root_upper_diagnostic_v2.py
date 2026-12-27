"""Distinct additive native exact merged root/upper diagnostic author.
Prior actual supported-emergence stock and source focal and continuous merge
receipts mandatory. A new provisional editable master only; no optical/full-date acceptance.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_reauthored_v1_native_editable_stock_v1 import coords

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(base,P,SHA,ST,out):
    assert sha(P)==SHA and Path(bpy.data.filepath).resolve()==P and not out.exists() and not out.with_suffix(".author.json").exists() and out!=P
    D=Path(__file__).resolve().parent
    s=P.parent.parent/'actual-rebuilt-supported-emergence-silk-stock-v3/actual-rebuilt-supported-emergence-stock-receipt.json'
    assert sha(s)==ST
    r=json.loads(s.read_bytes());assert r['species']=='silk'and r['master_sha256']==SHA and r['actual_supported_emergence_stock_pass'] and r['actual_native_20um_visible_and_forced_matrix_predicate_exact']and not r['original_native_binary_recovered']
    w=json.loads(P.with_suffix('.author.json').read_bytes());assert w['sha256']==SHA
    p=D/'actual-silk-reconstructed-root-upper-combined-f738-v2.json';q=D/'actual-silk-root-upper-continuous-world-merge-v2.json'
    assert sha(p)=='827ac510653306419c89f70c7ce5fc70fb2d3f56d11d5ee5b0e9d5f418ede1b7' and sha(q)=='7c0b8e49f5d9b05bab6cee754506ad2cd3dcd09d39630341858af80bc494711a'
    focal=json.loads(p.read_bytes());assert focal['actual_combined_source_focal_pass']
    seal=D/'ACTUAL-SILK-RECONSTRUCTED-ROOT-UPPER-FOCAL-SEAL-v2.json';assert sha(seal)=='7e9f16b6e0abe05939bea7d6983d4e2748fd617e61b12d6cb4252d57eb3704e9'
    Q=json.loads(seal.read_bytes());assert Q['actual_all_ten_source_focal_dates_pass'] and Q['actual_focal_dates_checked']==10
    M=json.loads(q.read_bytes());assert M['exact_source_merge_pass'] and M['minimum_actual_conservative_world_axis_separation_m']>1.32
    E=original.binding(base,'silk');assert sha(E['arr'])==original.RING_PINS['silk']['expected_ring_archive']
    hist=w['stable_axis_history'];assert len(hist)==len(w['stable_axis_history'])==576
    count=changes=0;targets=E['combined'];nodes={};action0={};source_rows=[]
    with np.load(E['arr'],allow_pickle=False)as z:
        for i,h in enumerate(hist):
            assert i==h['id']
            o=bpy.data.objects[h['native_object']];nodes[i]=o;assert not o.modifiers and not o.constraints and o.parent is None
            key=f'axis_{i:04d}';d=z[key+'_dates'];raw=z[key+'_rings'];t=targets.get(i,raw);blocks=o.data.shape_keys.key_blocks
            assert len(blocks)==len(d) and not o.data.shape_keys.use_relative and np.array_equal(raw[0],t[0])
            assert np.array_equal(coords(o.data.vertices,'co',3),raw[0].reshape(-1,3))
            fc=o.data.shape_keys.animation_data.action.fcurves.find('eval_time')
            assert np.array_equal(coords(fc.keyframe_points,'co',2)[:,0],d)and all(k.interpolation=='LINEAR'for k in fc.keyframe_points)
            action0[i]=coords(fc.keyframe_points,'co',2).copy()
            if i in targets:source_rows.append(dict(axis=i,old_key_sha256=hashlib.sha256(np.ascontiguousarray(raw).tobytes()).hexdigest(),target_key_sha256=hashlib.sha256(np.ascontiguousarray(t).tobytes()).hexdigest(),actual_changed_keys=int(np.any(raw!=t,axis=(1,2,3)).sum())))
            for b,a,c in zip(blocks,raw,t):
                assert np.array_equal(coords(b.data,'co',3),a.reshape(-1,3))
                if not np.array_equal(a,c):
                    b.data.foreach_set('co',c.reshape(-1));assert np.array_equal(coords(b.data,'co',3),c.reshape(-1,3));changes+=1
                count+=1
            if i in targets:o.data.update()
    assert count==original.RING_PINS['silk']['total_keys'] and changes==sum(x['actual_changed_keys']for x in source_rows)
    after=0
    with np.load(E['arr'],allow_pickle=False)as z:
        for i,o in nodes.items():
            raw=z[f'axis_{i:04d}_rings'];t=targets.get(i,raw);k=o.data.shape_keys;assert np.array_equal(coords(k.animation_data.action.fcurves.find('eval_time').keyframe_points,'co',2),action0[i])
            for b,c in zip(k.key_blocks,t):assert np.array_equal(coords(b.data,'co',3),c.reshape(-1,3));after+=1
            assert np.array_equal(coords(o.data.vertices,'co',3),raw[0].reshape(-1,3))
    assert after==count
    S=bpy.context.scene;frame0=S.frame_current;S.frame_set(738);dg=bpy.context.evaluated_depsgraph_get()
    rows=[];owner=original.owner_path(base,'silk')
    with np.load(owner,allow_pickle=False)as z:
        for i,t in sorted(targets.items()):
            o=nodes[i];d=E['original'][i][0];p0=E['sample'](d,t,738).reshape(-1,3)
            e=o.evaluated_get(dg);mesh=e.to_mesh()
            try:
                native=coords(mesh.vertices,'co',3).astype('f8')
                M=np.asarray(e.matrix_world,dtype='f8')
                world=native@M[:3,:3].T+M[:3,3]
                if i<7:g=1.;l=np.zeros(3)
                else:
                    key=f'axis_{i:04d}';dd=z[key+'_dates'];g=float(np.interp(738,dd,z[key+'_uniform_scale']));l=np.array([np.interp(738,dd,z[key+'_location'][:,j])for j in range(3)])
                expected=p0*g+l
                err=float(np.linalg.norm(world-expected,axis=1).max())
                assert err<2.e-5,(i,err)
                rows.append(dict(axis=i,actual_native_evaluated_vertices=len(native),maximum_actual_native_world_vertex_error_m=err))
            finally:e.to_mesh_clear()
    S.frame_set(frame0)
    assert sha(P)==SHA and sha(s)==ST
    report=dict(scope='Distinct provisional native reconstructed Silk root-foot/crest + upper cambial actual source author. Ten actual developmental source focal dates passed and continuous root/upper changed-region source separation passed; actual f738 evaluated native world-coordinate source match. No full between-date unrelated collision/optical acceptance.',species='silk',actual_parent_master_sha256=SHA,actual_parent_supported_emergence_stock_sha256=ST,actual_complete_focal_source_seal_sha256=sha(seal),actual_exact_source_continuous_merge_receipt_sha256=sha(q),actual_exact_original_source_wood_key_checks=count,actual_complete_after_source_wood_key_checks=after,actual_exact_source_keys_edited=changes,actual_source_axis_rows=source_rows,actual_candidate_f738_native_world_axes=rows,actual_native_f738_source_eval_pass=True,actual_optical_and_full_age_acceptance_held=True)
    assert 'distinct_reconstructed_root_upper_diagnostic'not in w
    w['distinct_reconstructed_root_upper_diagnostic']=report;w['master']=out.name
    bpy.data.texts.new('Distinct reconstructed root upper focal candidate author').write(json.dumps(report,indent=2))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    assert out.exists()and sha(P)==SHA
    w['sha256']=sha(out);w['nbytes']=out.stat().st_size
    out.with_suffix('.author.json').write_text(json.dumps(w,ensure_ascii=False,indent=2)+'\n')
    (out.parent/'actual-root-upper-diagnostic-author-receipt.json').write_text(json.dumps(dict(**report,actual_saved_master_sha256=w['sha256'],actual_saved_master_bytes=w['nbytes'],actual_saved_author_sha256=sha(out.with_suffix('.author.json'))),indent=2)+'\n')
if __name__=='__main__':
    p,h,s,o,permit=sys.argv[sys.argv.index('--')+1:]
    assert permit=='ROOT_COORDINATED_SILK_ROOT_UPPER_DIAGNOSTIC_EVALUATED_SUPPORT_AUTHOR_V2_ONLY'
    run(Path(__file__).resolve().parents[2],Path(p).resolve(),h,s,Path(o).resolve())
