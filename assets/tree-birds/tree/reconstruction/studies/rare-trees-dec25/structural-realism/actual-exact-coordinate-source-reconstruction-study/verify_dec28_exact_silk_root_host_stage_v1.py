"""Verify original exact numerical root-host stage I/O, no geometry execution."""
from pathlib import Path
import hashlib,sys,json,shutil
D=Path(__file__).resolve().parent; BASE=D.parent.parent
from prepare_dec28_silk_exact_root_host_chain_v1 import PINS,stages
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(p,h):
    assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h)
def gate(stage):
    for name,h in PINS.items():require(D/name,h)
    for k,path,h,ih in (
      ('ring','structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a','db53015508eb3359e5208c100351e39e09ec3023287c10bb5da3cfbab72bf5ee'),
      ('owner','structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz','8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486','2b806ea2582f1e0763ee1b83f7991db0696b173920f36bb0082199a2f469d25a')):
        p=D/('dec28-system-corrected-ring-source-silk-v1' if k=='ring' else 'dec28-system-owner-curve-source-silk-v1')/('exact-'+k+'-archive-install-receipt.json')
        require(p,ih);v=json.loads(p.read_bytes());assert v['exact_local_path']==path and v['sha256']==h
        require(BASE/path,h)
        assert (BASE/path).stat().st_size==v['bytes']
    for _,d,f,h,j,k in stages[:stage]:
        require(D/d/f,h); require(D/d/j,k)
    return stages[stage]
def post(stage,out):
    x,d,f,h,j,k=gate(stage)
    require(out/f,h);require(out/j,k)
    report=dict(status='EXACT_HISTORICAL_NUMERIC_STAGE_REPLAY_PASS',unchanged_generator=x,archive=f,sha256=h,bytes=(out/f).stat().st_size,receipt=j,receipt_sha256=k,native_and_art_held=True)
    target=out/'dec28-exact-historical-root-host-stage-receipt.json';assert not target.exists()
    target.write_text(json.dumps(report,indent=2)+'\n')
    print('PASS',sha(target))
def install(stage,out):
    x,d,f,h,j,k=gate(stage)
    require(out/f,h);require(out/j,k)
    proof=out/'dec28-exact-historical-root-host-stage-receipt.json'
    v=json.loads(proof.read_bytes());assert v['status']=='EXACT_HISTORICAL_NUMERIC_STAGE_REPLAY_PASS'and v['sha256']==h and v['receipt_sha256']==k
    dst=D/d
    if not dst.exists():dst.mkdir()
    assert dst.is_dir()and not dst.is_symlink()
    for name,digest in ((f,h),(j,k)):
        p=dst/name
        if p.exists():require(p,digest)
        else:
            assert not p.is_symlink()
            with (out/name).open('rb')as q,p.open('xb')as stream:shutil.copyfileobj(q,stream)
            require(p,digest)
    p=out/'dec28-exact-historical-root-host-install-receipt.json';assert not p.exists()
    p.write_text(json.dumps(dict(status='EXACT_HISTORICAL_NUMERIC_STAGE_LOCAL_INSTALL_PASS',path=str(dst.relative_to(BASE)),archive_sha256=h,source_receipt_sha256=k,stage_receipt_sha256=sha(proof),native_and_art_held=True),indent=2)+'\n')
    print('PASS',sha(p))
if __name__=='__main__':
    assert len(sys.argv)==4 and sys.argv[1]in('gate','post','install')and sys.argv[2]in('0','1','2','3')
    mode,stage,out=sys.argv[1],int(sys.argv[2]),Path(sys.argv[3]).resolve()
    assert out.parent==D and out.name==f'dec28-exact-silk-root-host-stage-{stage}-v1'
    if mode=='gate':gate(stage)
    elif mode=='post':post(stage,out)
    else:install(stage,out)
