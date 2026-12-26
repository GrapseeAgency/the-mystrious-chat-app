"""Pure second stage, only after all actual source raw coordinate hashes match.

Replay the original pinned cambial correction kernel and its exact source-dates
and canonical array order. Validate every corrected float32 array against the
original published per-axis receipt before saving. An exact whole NPZ SHA is
the stronger custody gate; if a serialization differs, hold original guard
binding and label the coordinate-only reconstruction separately. Never writes
to original archive path or claims an original native scene recovery.
"""
from pathlib import Path
import hashlib,json,sys,time
import numpy as np
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
KERNEL=("structural-realism/persian-jacaranda-reviewed-v4-v3/living_structural_axes.py","3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4")
def main(root,sp,raw,raw_receipt,out):
    start=time.time()
    P=source.PINS[sp];A,R=source.preflight(root,sp)
    P0=json.loads(raw_receipt.read_bytes())
    assert P0['mode']=='full' and P0['species']==sp and P0['full_original_input_coordinate_archive_reconstructed'] and P0['exact_coordinate_axes_matched']==P['total_axes']
    assert source.sha(raw)==P0['raw_reconstruction_archive_local_sha256']
    assert not P0['exact_native_parent_binary_recovered']
    assert len(P0['raw_original_coordinate_axis_results'])==P['total_axes']
    K={};p=source.bound(root,KERNEL);assert source.sha(p)==R['source_kernel_sha256']
    exec(compile(p.read_bytes(),str(p),'exec'),K)
    assert out.is_dir() and not any(out.iterdir())
    arrays={};nodes={};keys={}
    with np.load(raw,allow_pickle=False)as bundle:
        assert len(bundle.files)==2*P['total_axes']
        for i,(w,r,q) in enumerate(zip(A['stable_axis_history'],R['axes'],P0['raw_original_coordinate_axis_results'])):
            assert r['axis']==q['axis']==w['id']==i and q['exact_coordinate_hash_match']
            d=np.asarray(bundle[f"axis_{i:04d}_dates"],dtype='<i4');v=np.asarray(bundle[f"axis_{i:04d}_rings"],dtype='<f4')
            assert source.hd(d)==r['date_bytes_sha256'] and source.hd(v)==r['exact_old_coordinate_bytes_sha256']==q['reconstructed_raw_float32_sha256']
            assert list(v.shape)==r['shape'] and d.tolist()==r['frames']
            depth=0 if w['parent']is None else nodes[w['parent']]['depth']+1
            nodes[i]=dict(id=i,parent=w['parent'],parent_station=w['parent_station'],born=w['born'],root='root toe' in w['native_object'],depth=depth)
            keys[i]=(d,v)
    new,count=K['correct_tree'](nodes,keys,sp=='silk');assert count==P['total_keys']
    rows=[]
    for i in sorted(nodes):
        D,V=new[i];D=np.asarray(D,dtype='<i4');V=np.asarray(V,dtype='<f4')
        match=source.hd(V)==R['axes'][i]['corrected_coordinate_bytes_sha256']
        rows.append(dict(axis=i,native_actor=R['axes'][i]['native_object'],actual_corrected_raw_float32_sha256=source.hd(V),expected_corrected_raw_float32_sha256=R['axes'][i]['corrected_coordinate_bytes_sha256'],actual_matches_archived_native_coordinate_sha256=match))
        assert np.array_equal(D,keys[i][0]) and source.hd(D)==R['axes'][i]['date_bytes_sha256']
        if match:
            arrays[f"axis_{i:04d}_dates"]=D;arrays[f"axis_{i:04d}_rings"]=V
    n=sum(x['actual_matches_archived_native_coordinate_sha256'] for x in rows)
    result=dict(scope="Coordinate values, not original Blender scene. Source archived numerical key values compared against every genuine published prior native-axis hash; full NPZ SHA required before old archive guard binding.",species=sp,exact_raw_archive_sha256=source.sha(raw),exact_raw_reconstruction_receipt_sha256=source.sha(raw_receipt),kernel_sha256=KERNEL[1],archived_corrected_source_receipt_sha256=P['receipt'][1],actual_axis_count=len(rows),actual_key_count=count,each_corrected_axis_byte_match_count=n,all_corrected_axis_bytes_exact=n==P['total_axes'],exact_original_npz_archive_reconstructed=False,original_native_scene_recovered=False,expected_original_archive_sha256=R['array_archive_sha256'],corrected_axis_results=rows)
    if n==P['total_axes']:
        p=out/'corrected-coordinate-reconstruction-candidate.npz'
        with p.open('xb')as f:np.savez(f,**arrays)
        with np.load(p,allow_pickle=False)as check:
            assert set(check.files)==set(arrays)
            for k,v in arrays.items(): assert np.array_equal(check[k],v)
        result["reconstructed_archive_sha256"]=source.sha(p);result["reconstructed_archive_bytes"]=p.stat().st_size
        result["exact_original_npz_archive_reconstructed"]=source.sha(p)==R['array_archive_sha256'] and p.stat().st_size==R['array_archive_bytes']
    result['elapsed_seconds']=round(time.time()-start,3)
    (out/'corrected-coordinate-reconstruction-receipt.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='corrected_axis_results'},ensure_ascii=False),flush=True)
    if not result['exact_original_npz_archive_reconstructed']:raise SystemExit(3)
if __name__=='__main__':
    sp,raw,rp,out=sys.argv[1:]
    main(Path(__file__).resolve().parents[2],sp,Path(raw).resolve(),Path(rp).resolve(),Path(out).resolve())
