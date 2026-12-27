"""Custody-preserving local installation of regenerated exact historical numeric archives.
Only when fully byte-identical SHA/size and every array shape hash checked by
previous reconstruction receipt. No external transfer, historical native .blend
not recovered, no overwrites. A hardlink or byte-copy to original source
canonical path restores the exact numeric dependency for old source proofs.
"""
from pathlib import Path
import os,json,shutil,sys
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
from reconstruct_archived_owner_curves_from_exact_ring_archive_v1 import PINS as OWN
def same_or_install(p,out,sha,size):
    assert p.is_file()and not p.is_symlink()and source.sha(p)==sha and p.stat().st_size==size
    assert out.parent.is_dir()
    if out.exists():
        assert out.is_file()and not out.is_symlink()and source.sha(out)==sha and out.stat().st_size==size
        return "already exactly restored"
    with p.open('rb')as f,out.open('xb')as g:shutil.copyfileobj(f,g)
    assert source.sha(out)==sha and out.stat().st_size==size
    return "exact local byte-copy"
def ring(root,sp,p,receipt):
    o=json.loads(receipt.read_bytes());R=json.loads(source.bound(root,source.PINS[sp]['receipt']).read_bytes())
    assert o['species']==sp and o['all_corrected_axis_bytes_exact'] and o['exact_original_npz_archive_reconstructed'] and not o['original_native_scene_recovered']
    assert o['reconstructed_archive_sha256']==R['array_archive_sha256']==source.PINS[sp]['expected_ring_archive']
    assert o['reconstructed_archive_bytes']==R['array_archive_bytes']
    assert o['each_corrected_axis_byte_match_count']==source.PINS[sp]['total_axes']
    out=(root/source.PINS[sp]['receipt'][0]).parent/R['array_archive_filename']
    result=same_or_install(p,out,R['array_archive_sha256'],R['array_archive_bytes'])
    return dict(species=sp,kind='corrected native source coordinate array archive',mode=result,exact_local_path=str(out.relative_to(root)),sha256=R['array_archive_sha256'],bytes=R['array_archive_bytes'],actual_reconstruction_receipt_sha256=source.sha(receipt),original_native_scene_not_recovered=True)
def owner(root,sp,p,receipt):
    o=json.loads(receipt.read_bytes());d=OWN[sp]
    assert o['species']==sp and o['original_owner_transform_archive_exactly_reconstructed'] and not o['original_native_scene_recovered']
    assert o['reconstructed_archive_sha256']==d['owner_archive_sha'] and o['reconstructed_archive_bytes']==d['owner_archive_bytes']
    names={'jac':'structural-realism/jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz','silk':'structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz'}
    out=root/names[sp];out.parent.mkdir(exist_ok=True)
    mode=same_or_install(p,out,d['owner_archive_sha'],d['owner_archive_bytes'])
    return dict(species=sp,kind='exact historical numeric owner transform curve archive',mode=mode,exact_local_path=str(out.relative_to(root)),sha256=d['owner_archive_sha'],bytes=d['owner_archive_bytes'],actual_reconstruction_receipt_sha256=source.sha(receipt),original_native_scene_not_recovered=True)
if __name__=='__main__':
    mode,sp,p,r,out=sys.argv[1:];root=Path(__file__).resolve().parents[2]
    q=(ring if mode=='ring' else owner)(root,sp,Path(p).resolve(),Path(r).resolve())
    a=Path(out);assert not a.exists();a.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(q,indent=2))
