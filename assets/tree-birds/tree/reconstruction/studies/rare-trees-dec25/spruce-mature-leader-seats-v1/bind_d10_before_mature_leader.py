"""Pure prerequisite binder: exact independently reopened D10 young source
must precede any D11 older leader author. No native process or transfer.
"""
import sys,json,hashlib
from pathlib import Path
NAMES=('verify-source','verify-young','verify-mature','verify-original-needle','verify-original-root');D9='6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60';D10PURE='b1499c9c562d6e8da0a83c3689192d696a0277af3a2e192a5736df6c31bb16ac';D11PURE='8a33da221032d6b41a0f59517a527ccc52a83046f20b5ef880a45183c3b14831'
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(base,mp,ap):
    base=Path(base);r=base/'colorado-blue-spruce/native-author-guarded-d10-interwhorl-v1';m=r/'Colorado-Blue-Spruce-Native-D10.blend';a=r/'author-proof.json';assert H(m)==mp and H(a)==ap;z=json.loads(a.read_bytes());assert z['native_sha256']==mp and z['native_bytes']==m.stat().st_size and z['actual_orig_D9_roots_2379_needle_sites_3110_axes_5488_adult_sprays_remain_exact'] and z['actual_new_individual_needle_count']==501
    rows=[]
    for k in NAMES:
        p=r/k/'proof.json';assert p.is_file()and not p.is_symlink();q=json.loads(p.read_bytes());assert q['complete']and q['native_sha256']==mp and q['mode']==k and q['author_sha256']==ap
        rows.append(dict(scope=k,sha256=H(p)))
    m0=json.loads((r/'verify-mature/proof.json').read_bytes());assert all(a['actual_original_mature_geometry_exact']for a in m0['actual_native_mature_taper']) and all(a['actual_real_small_wood_shoot_count']==0 for a in m0['actual_native_mature_new_geometry_physically_absent']);src=base/'colorado-blue-spruce/d11-mature-leader-physical-expectations-v1/source-proof.json';assert H(src)==D11PURE
    out=src.parent/'d10-accepted-inputs.json';assert not out.exists();v=dict(scope='Exact complete D10 source/young/mature/old roots/needle independent acceptance prerequisite; D11 physical upper leader separate.',source_D10_native_sha256=mp,source_D10_author_sha256=ap,source_D10_pure_sha256=D10PURE,source_D9_sha256=D9,source_D11_pure_sha256=D11PURE,actual_exact_D10_independent_scope_receipts=rows,actual_D10_mature_geometry_and_earlier_source_retained=True)
    with out.open('x')as f:json.dump(v,f,sort_keys=True,indent=2);f.write('\n')
    print(out,H(out),out.stat().st_size)
if __name__=='__main__':assert len(sys.argv)==4;main(*sys.argv[1:])
