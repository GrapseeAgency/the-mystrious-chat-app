"""D10 matched optic plan only after actual five native independent scopes.
Pure source preflight, input checks, no Blender launch or old file mutation.
"""
import json,hashlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;ROOT=BASE/'colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1';STOCK=BASE/'colorado-blue-spruce/native-reopen-d10-material-canonical-v1'
D9='6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60';PURE='b1499c9c562d6e8da0a83c3689192d696a0277af3a2e192a5736df6c31bb16ac';D9RGB='da0c5d050bd0ed29d9a639ff3056926ec60af2371ceb29e75fd3f47bb74babab';D9REF='45bf178c143d475e22172244aebdedead20b66580822542f15e0d1b3c1265c00';NPIN='1a4353ada024eb2842aec9d8d764cff1a3b0f21c18bb622fdddebd3b67cfa4c9';MODES=('verify-source','verify-young','verify-mature','verify-original-needle','verify-original-root')
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
    assert p.is_file()and not p.is_symlink();z=H(p);assert h is None or z==h;return json.loads(p.read_bytes()),z
def rel(p):return str(p.relative_to(BASE))
def build():
    p=BASE/'spruce-d10-canonical-stock-v1/NATIVE_INPUTS.sha256';assert H(p)==NPIN;prov={rel(p):NPIN}
    for row in p.read_text().splitlines():
        h,n=row.split('  ',1);n=Path(n);assert len(h)==64
        v=BASE/n if not n.is_absolute()else n;assert v.is_file()and not v.is_symlink()and H(v)==h
        if not n.is_absolute():prov[str(n)]=h
    old,oh=read(BASE/'spruce-d9-young-structural-scout-v1/visual-plan.json','c511dbf53d2a7f66cb54956c631a3625932a8ffc72a511ca74b5a5f167cea5d6');prov['spruce-d9-young-structural-scout-v1/visual-plan.json']=oh
    for n,h in old['provenance'].items():assert H(BASE/n)==h;prov[n]=h
    # Exact old native rendering gate for original direct needle geometry.
    for n in ('spruce_d9_optical_gate.py',):
        p=BASE/'spruce-d9-young-structural-scout-v1'/n;h=old['code'][n];assert H(p)==h;prov[rel(p)]=h
    opt=BASE/'colorado-blue-spruce/native-structural-scout-d9/young-root-neck-needle-matched-d9-f43';assert H(opt/'native-exposures.jsonl')==D9REF;rr=json.loads((opt/'safe-archive/archive-receipt.json').read_bytes());assert rr['native_pixel_sha256']==D9RGB and rr['source_native_sha256']==D9
    master=ROOT/'Colorado-Blue-Spruce-Native-D10.blend';ap=ROOT/'author-proof.json';files=[master,ap,*[STOCK/m/'proof.json'for m in MODES]]
    if any(not p.is_file()for p in files):raise SystemExit('D10 actual matched artwork held pending independent native acceptance; missing: '+', '.join(rel(p)for p in files if not p.is_file()))
    assert master.is_file()and not master.is_symlink();mh=H(master);a,ah=read(ap);assert a['native_sha256']==mh and a['native_bytes']==master.stat().st_size and a['source_D9_sha256']==D9 and a['source_D10_pure_sha256']==PURE and len(a['actual_new_native_twigs'])==18 and a['actual_new_individual_needle_count']==501
    bp=ROOT/'baseline-raw/proof.json';baseline,bh=read(bp,'fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff');assert a['actual_independent_full_raw_D9_baseline_sha256']==bh and baseline['complete'] and baseline['actual_exact_full_raw_D9_ledger_with_roster']==a['actual_original_D9_full_normalized_scene'];prov[rel(bp)]=bh
    dp=BASE/'colorado-blue-spruce/native-d10-material-canonical-diagnostic-v1/proof.json';dr,dh=read(dp,'f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541');assert dr['actual_native_material_and_driver_canonical_exact_tuple_list_only'];prov[rel(dp)]=dh
    prov[rel(master)]=mh;prov[rel(ap)]=ah;proof_paths={};prev=None;proofs={}
    for m in MODES:
        p=STOCK/m/'proof.json';q,h=read(p);assert q['complete']and q['mode']==m and q['native_sha256']==mh and q['author_sha256']==ah and q['actual_material_canonical_diagnostic_sha256']=='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541' and q['original_D9_native_sha256']==D9 and q['source_pure_sha256']==PURE and q['previous_source_sha256']==('-'if m=='verify-source'else prev)
        if m=='verify-source':prev=h;assert q['actual_all_old_D9_source_normalized_exact']and q['actual_all_new_native_twig_meshes_and_driver_source_exact']
        proof_paths[m]=rel(p);prov[rel(p)]=h;proofs[m]=q
    y=proofs['verify-young'];q=next(x for x in y['actual_native_young_interwhorl']if x['frame']==43);assert q['actual_real_small_wood_shoot_count']==6 and q['actual_individual_new_open_needles']==139
    assert all(x['actual_original_mature_geometry_exact']for x in proofs['verify-mature']['actual_native_mature_taper']) and all(x['actual_real_small_wood_shoot_count']==0 for x in proofs['verify-mature']['actual_native_mature_new_geometry_physically_absent'])
    assert proofs['verify-original-needle']['actual_all_2379_source_sites_retained']and proofs['verify-original-root']['actual_original_D9_f43_root']['actual_old_visible_root_rod_rays_no_longer_hit_exposed_root']==7
    src=dict(native_path=rel(master),native_bytes=master.stat().st_size,native_sha256=mh,author=rel(ap),independent_reopen=proof_paths['verify-source'],proof_paths=proof_paths,material_diagnostic=rel(dp),d9_actual_reference=rel(opt/'native-exposures.jsonl'))
    code={n:H(HERE/n)for n in ('spruce_d10_optical_gate.py','render_structural_scout.py','archive_structural_scout.py','guarded_structural_scout.sh','bind_after_full_acceptance.py')}
    shot={'young-interwhorl-taper-matched-d10-f43':old['shots']['young-root-neck-needle-matched-d9-f43']}
    return dict(scope='One native D10 actual f43 young tree including all new short source-support interwhorl shoots. Exact D9 lens/size/quality, prior native source preserved. No art acceptance.',kind='spruce',output_root='colorado-blue-spruce/native-structural-scout-d10-interwhorl-canonical-v1',source=src,provenance=prov,code=code,shots=shot,settings=old['settings'],guard=old['guard'],archive=old['archive'],official_runtime=old['official_runtime'])
if __name__=='__main__':
    assert len(sys.argv)==1;p=HERE/'visual-plan.json';assert not p.exists()and not p.is_symlink();z=build()
    with p.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
    print(H(p),p.stat().st_size)
