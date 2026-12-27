"""Exact, additive checkpointed replay of original structural ring kernel.
V1 actual 180-second whole-archive replay exited124 with no correction
output. Keep old failure; no change to original arithmetic. Each completed
axis compares its exact historic per-key source digest before committing a
small local checkpoint, then later resume only from exact verified axes. The
final reconstructed original NPZ must match whole SHA/size; native parent not
recovered. Worker never launches Blender here.
"""
from pathlib import Path
import hashlib,json,sys,time,os
import numpy as np
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
from reconstruct_corrected_ring_archive_from_exact_values_v1 import KERNEL
def main(root,sp,raw,raw_receipt,out,seconds):
    start=time.monotonic();P=source.PINS[sp];A,R=source.preflight(root,sp)
    rr=json.loads(raw_receipt.read_bytes())
    assert rr['mode']=='full' and rr['species']==sp and rr['full_original_input_coordinate_archive_reconstructed']
    assert rr['exact_coordinate_axes_matched']==P['total_axes'] and not rr['exact_native_parent_binary_recovered']
    rawsha=source.sha(raw);assert rawsha==rr['raw_reconstruction_archive_local_sha256']
    p=source.bound(root,KERNEL);assert source.sha(p)==R['source_kernel_sha256']
    E={};exec(compile(p.read_bytes(),str(p),'exec'),E)
    assert out.is_dir() and not out.is_symlink()
    nodes={};old={};new={};rows=[];children={}
    with np.load(raw,allow_pickle=False)as zz:
        assert len(zz.files)==2*P['total_axes']
        for i,(w,r,q) in enumerate(zip(A['stable_axis_history'],R['axes'],rr['raw_original_coordinate_axis_results'])):
            assert i==w['id']==r['axis']==q['axis'] and q['exact_coordinate_hash_match']
            d=zz[f'axis_{i:04d}_dates'];v=zz[f'axis_{i:04d}_rings']
            assert source.hd(d)==r['date_bytes_sha256'] and source.hd(v)==r['exact_old_coordinate_bytes_sha256']==q['reconstructed_raw_float32_sha256']
            assert list(v.shape)==r['shape'] and d.tolist()==r['frames']
            parent=w['parent'];depth=0 if parent is None else nodes[parent]['depth']+1
            nodes[i]=dict(id=i,parent=parent,parent_station=w['parent_station'],born=w['born'],root='root toe' in w['native_object'],depth=depth)
            old[i]=(d,v);children[i]=[]
            if parent is not None:
                assert parent<i;children[parent].append(i)
    new_count=0;resumed=0;held_at=None
    for i,n in nodes.items():
        filename=out/f'axis-{i:04d}.npz';d,v=old[i];record=R['axes'][i]
        if filename.exists():
            assert filename.is_file() and not filename.is_symlink()
            with np.load(filename,allow_pickle=False)as z:
                assert set(z.files)=={'d','v'};dd=z['d'];yy=z['v']
            assert np.array_equal(dd,d) and source.hd(yy)==record['corrected_coordinate_bytes_sha256']
            assert yy.shape==v.shape and yy.dtype==np.dtype('<f4')
            resumed+=1
        else:
            # Finish the current full axis under original exact arithmetic
            # only if time remains; external timeout backs this up.
            if time.monotonic()-start>seconds:held_at=i;break
            yy=np.asarray([E['corrected_ring_pose'](x.astype('f8'),int(f),n,nodes,old,new,children,sp=='silk')for f,x in zip(d,v)],dtype='<f4')
            dd=d
            assert source.hd(yy)==record['corrected_coordinate_bytes_sha256'],(sp,i,'exact archived corrected float32 mismatch')
            temp=out/f'axis-{i:04d}.pending-{os.getpid()}.npz'
            with temp.open('xb')as f:np.savez(f,d=dd,v=yy);f.flush();os.fsync(f.fileno())
            with np.load(temp,allow_pickle=False)as z:
                assert np.array_equal(z['d'],dd) and np.array_equal(z['v'],yy)
            assert not filename.exists()
            temp.rename(filename)
            new_count+=1
        new[i]=(dd,yy);rows.append(dict(axis=i,corrected_raw_float32_sha256=source.hd(yy),expected_corrected_raw_float32_sha256=record['corrected_coordinate_bytes_sha256'],actual_native_date_count=len(dd)))
    partial=dict(scope='Exact ordinary structural source numerical replay with per-axis SHA-verified checkpoint; not native scene.',species=sp,previous_whole_replay_exit_code=124 if sp=='jac' else None,
        exact_original_raw_archive_sha256=rawsha,original_corrected_source_receipt_sha256=P['receipt'][1],
        original_kernel_sha256=KERNEL[1],verified_corrected_axes=len(rows),this_run_new_axes=new_count,previous_resume_axes=resumed,
        expected_total_axes=P['total_axes'],held_before_axis=held_at,elapsed_s=round(time.monotonic()-start,3))
    print(json.dumps(partial),flush=True)
    if len(new)!=P['total_axes']:return
    assert sum(len(d)for d,v in new.values())==P['total_keys']
    arrays={}
    for i,(d,v) in new.items():
        arrays[f'axis_{i:04d}_dates']=d;arrays[f'axis_{i:04d}_rings']=v
    target=out/'corrected-coordinate-reconstruction-candidate.npz';assert not target.exists()
    with target.open('xb')as f:np.savez(f,**arrays)
    with np.load(target,allow_pickle=False)as chk:
        assert set(chk.files)==set(arrays) and all(np.array_equal(chk[k],arrays[k])for k in arrays)
    digest=source.sha(target);size=target.stat().st_size
    isexact=digest==P['expected_ring_archive']==R['array_archive_sha256'] and size==R['array_archive_bytes']
    result=dict(partial,corrected_axis_results=rows,actual_axis_count=len(rows),actual_key_count=P['total_keys'],each_corrected_axis_byte_match_count=len(rows),
       all_corrected_axis_bytes_exact=True,exact_original_npz_archive_reconstructed=isexact,original_native_scene_recovered=False,
       reconstructed_archive_sha256=digest,reconstructed_archive_bytes=size,expected_original_archive_sha256=R['array_archive_sha256'])
    result_path=out/'corrected-coordinate-reconstruction-receipt.json';assert not result_path.exists()
    result_path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='corrected_axis_results'}),flush=True)
    if not isexact:raise SystemExit(3)
if __name__=='__main__':
    sp,raw,rec,out,sec=sys.argv[1:]
    assert sp in source.PINS and 1<=int(sec)<=125
    main(Path(__file__).resolve().parents[2],sp,Path(raw).resolve(),Path(rec).resolve(),Path(out).resolve(),int(sec))
