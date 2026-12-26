"""Pure prerequisite binder: exact independently reopened D10 young source
must precede any D11 older leader author. No native process or transfer.
"""
import sys,json,hashlib
from pathlib import Path
NAMES=('verify-source','verify-young','verify-mature','verify-original-needle','verify-original-root');D9='6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60';D10PURE='b1499c9c562d6e8da0a83c3689192d696a0277af3a2e192a5736df6c31bb16ac';D11PURE='8a33da221032d6b41a0f59517a527ccc52a83046f20b5ef880a45183c3b14831'
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(base,mp,ap):
    base=Path(base);r=base/'colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1';stockr=base/'colorado-blue-spruce/native-reopen-d10-material-canonical-v1';m=r/'Colorado-Blue-Spruce-Native-D10.blend';a=r/'author-proof.json';assert H(m)==mp and H(a)==ap;z=json.loads(a.read_bytes());assert z['native_sha256']==mp and z['native_bytes']==m.stat().st_size and z['actual_orig_D9_roots_2379_needle_sites_3110_axes_5488_adult_sprays_remain_exact'] and z['actual_new_individual_needle_count']==501
    bp=r/'baseline-raw/proof.json';assert H(bp)=='fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff' and z['actual_independent_full_raw_D9_baseline_sha256']==H(bp)
    baseline=json.loads(bp.read_bytes());assert baseline['complete'] and baseline['actual_exact_full_raw_D9_ledger_with_roster']==z['actual_original_D9_full_normalized_scene']
    dp=base/'colorado-blue-spruce/native-d10-material-canonical-diagnostic-v1/proof.json';assert H(dp)=='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541' and json.loads(dp.read_bytes())['actual_native_material_and_driver_canonical_exact_tuple_list_only']
    rows=[]
    for k in NAMES:
        p=stockr/k/'proof.json';assert p.is_file()and not p.is_symlink();q=json.loads(p.read_bytes());assert q['complete']and q['native_sha256']==mp and q['mode']==k and q['author_sha256']==ap and q['actual_material_canonical_diagnostic_sha256']=='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541'
        if k=='verify-source':assert q['actual_all_old_D9_source_normalized_exact'] and q['actual_all_new_native_twig_meshes_and_driver_source_exact'] and q['actual_old_source_roster_and_full_parent_clock_exact']
        rows.append(dict(scope=k,sha256=H(p)))
    m0=json.loads((stockr/'verify-mature/proof.json').read_bytes());assert all(a['actual_original_mature_geometry_exact']for a in m0['actual_native_mature_taper']) and all(a['actual_real_small_wood_shoot_count']==0 for a in m0['actual_native_mature_new_geometry_physically_absent']);src=base/'colorado-blue-spruce/d11-mature-leader-physical-expectations-v1/source-proof.json';assert H(src)==D11PURE
    out=src.parent/'d10-canonical-accepted-inputs.json';assert not out.exists();v=dict(scope='Exact complete D10 source/young/mature/old roots/needle independent acceptance prerequisite; D11 physical upper leader separate.',source_D10_native_sha256=mp,source_D10_author_sha256=ap,source_D10_pure_sha256=D10PURE,source_D9_sha256=D9,source_D11_pure_sha256=D11PURE,actual_exact_D10_independent_scope_receipts=rows,actual_exact_D10_material_canonical_diagnostic_sha256='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541',actual_exact_D10_independent_original_raw_baseline_sha256=H(bp),actual_D10_mature_geometry_and_earlier_source_retained=True)
    with out.open('x')as f:json.dump(v,f,sort_keys=True,indent=2);f.write('\n')
    print(out,H(out),out.stat().st_size)
if __name__=='__main__':assert len(sys.argv)==4;main(*sys.argv[1:])
