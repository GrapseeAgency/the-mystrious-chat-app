"""Create the exact E6.1 one-shot f261 optical plan only after real full native
baseline/static/nine paired dates/restore. Pure preflight; never launches.
Original source/render/receipts untouched. No intermediate accepted claim.
"""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
ROOT=BASE/'rainbow-eucalyptus/native-e61-scar-continuity'
MASTER='62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262';AUTHOR='0a992caee31afb64c323bd67cbc9228dbef39e358e5b170e29d47b7c6eedc443';OLD='98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d';OLD_AUTH='9c2734d0fb9e8033f9c05df8ead9996ed364f37f8cb92f558ddb3c55a4ab8e38'
BASELINE='8f034f3606fc3a939786edc26ffeeabb3a83f56fb576b9575097317dfcded3bf';STATIC='408358323f4c579b741d9a1793546d7b40c47dd1f9d6ff12b7e9f20b1367d603';DATE43='9637db80bd9f8c42a9ca0ba8ed7a29bdb723b2b2bfbf72fed06e531594a9ce3f';REF43='af50b4d1ef1a0076c9187cbf0c68d91b03116b8c89067ae0fef6d3e62ecb638c'
FRAMES=(43,85,241,261,423,506,593,672,696);PIN='1397f426da3f5ce32fb8ee5349f138fdcb9ee48e469428e6a1c2405356283e24'
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
    assert p.is_file()and not p.is_symlink();q=H(p);assert h is None or q==h;return json.loads(p.read_bytes()),q
def rel(p):return str(p.relative_to(BASE))
def build():
    manifest=HERE/'SOURCE_INPUTS.sha256';assert H(manifest)==PIN;prov={rel(manifest):PIN}
    for row in manifest.read_text().splitlines():
        h,p=row.split('  ',1);p=Path(p);assert len(h)==64 and not p.is_absolute()and '..'not in p.parts and (BASE/p).is_file()and not(BASE/p).is_symlink()and H(BASE/p)==h;prov[str(p)]=h
    oldplan,oh=read(BASE/'e5-structural-scout-v1/visual-plan.json','d71b037d37e725e49cae800f9eec8e6a1f4c0a882f14aca3032e43dbcae587f0');assert oldplan['settings']['samples']==16 and oldplan['shots']['matched-bark-root-f261']['width']==432 and oldplan['shots']['matched-bark-root-f261']['height']==832
    baseline,bh=read(ROOT/'baseline/proof.json',BASELINE);static,sh=read(ROOT/'static/proof.json',STATIC);assert baseline['complete']and static['complete']and baseline['native_sha256']==static['native_sha256']==MASTER and static['actual_exact_prior_driver_ledger_and_geometry_group_reference']==BASELINE
    ref0,_=read(ROOT/'reference-043/proof.json',REF43);d0,_=read(ROOT/'date-043/proof.json',DATE43);assert ref0['native_sha256']==OLD and d0['native_sha256']==MASTER
    absent=[rel(p)for p in [ROOT/'acceptance-inputs.json',ROOT/'restore/proof.json',*[ROOT/f'{m}-{f:03d}/proof.json'for f in FRAMES for m in ('reference','date')]]if not p.is_file()]
    if absent:raise SystemExit('E6.1 artwork scope remains held pending real complete stock proof: '+', '.join(absent))
    inp,ih=read(ROOT/'acceptance-inputs.json');assert inp['baseline_sha256']==BASELINE and inp['static_sha256']==STATIC and set(inp['date_receipts'])=={str(f)for f in FRAMES};prov[rel(ROOT/'acceptance-inputs.json')]=ih
    for f in FRAMES:
        oldpath=BASE/f'rainbow-eucalyptus/native-e6-per-date-reopen-v1/f{f:03d}/proof.json';o,oh=read(oldpath);assert o['complete']and o['native_sha256']==OLD
        p=ROOT/f'reference-{f:03d}/proof.json';r,rh=read(p);assert r['complete']and r['mode']==f'reference-{f:03d}'and r['native_sha256']==OLD and r['source_author_sha256']==OLD_AUTH and r['previous_receipt_sha256']==oh and r['actual_old_accepted_date_receipt_sha256']==oh
        p1=ROOT/f'date-{f:03d}/proof.json';d,dh=read(p1,inp['date_receipts'][str(f)]);assert d['complete']and d['mode']==f'date-{f:03d}'and d['native_sha256']==MASTER and d['source_author_sha256']==AUTHOR and d['source_actual_E6_reference_sha256']==rh and d['previous_receipt_sha256']==rh and d['actual_all_scars_rooted_through_ages_and_exact_render_chronology']and d['actual_unchanged_other_6396_world_against_exact_actual_old']and d['actual_root_peel_lifecycle_physical']==r['actual_root_peel_lifecycle_physical']
        for k,h in ((oldpath,oh),(p,rh),(p1,dh)):prov[rel(k)]=h
    final,fh=read(ROOT/'restore/proof.json');assert final['complete']and final['mode']=='restore'and final['native_sha256']==MASTER and final['source_author_sha256']==AUTHOR and final['previous_receipt_sha256']==ih and final['actual_all_6416_world_and_basis_parent_condition_exact_after_chronology']and final['actual_20_scar_world_geometry_exact_after_restore']and final['actual_full_source_persistent_mesh_group_and_action_values_exact']and final['actual_prior_all_nine_date_proofs_retained']and final['actual_chronological_frames']==list(FRAMES);prov[rel(ROOT/'restore/proof.json')]=fh
    q,p5h=read(BASE/'rainbow-eucalyptus/native-structural-scout-e5/matched-bark-root-f261/safe-archive/archive-receipt.json','ea6724d11df4dbb210dbe345598cc855fd150c9d13548e29316f29672c9f9ff9');assert q['native_pixel_sha256']=='a287747ddde670300e60991a5995d8bf1355ed6fb89d914497f6d83914c32474';assert H(ROOT/'Rainbow-Eucalyptus-Native-E6-1.blend')==MASTER and (ROOT/'Rainbow-Eucalyptus-Native-E6-1.blend').stat().st_size==23860227
    code={n:H(HERE/n)for n in ('render_e61_matched.py','archive_e61_matched.py','guarded_e61_matched.sh','bind_after_full_acceptance.py')}
    source=dict(native_path=rel(ROOT/'Rainbow-Eucalyptus-Native-E6-1.blend'),native_sha256=MASTER,native_bytes=23860227,author=rel(ROOT/'author-proof.json'),static=rel(ROOT/'static/proof.json'),independent_reopen=rel(ROOT/'restore/proof.json'),date261=rel(ROOT/'date-261/proof.json'),old_E6_author='rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1/author-proof.json',old_E6_static='rainbow-eucalyptus/native-e6-reopen-composable-v1/static/proof.json',e2_reference_receipt='rainbow-eucalyptus/native-structural-scout-e2-portable-v2/bark-root-before/native-exposures.jsonl',e5_reference_receipt='rainbow-eucalyptus/native-structural-scout-e5/matched-bark-root-f261/native-exposures.jsonl')
    v=dict(kind='eucalyptus',scope='Exactly one new actual E6.1 matched f261 lower-bole/root/peeling optic after complete stock acceptance. Exact earlier camera, native raster/quality and original immutable E6.1 source. No source changes or art acceptance claim.',output_root='rainbow-eucalyptus/native-structural-scout-e61-matched-v1',source=source,code=code,provenance=prov,archive=oldplan['archive'],guard=oldplan['guard'],settings=oldplan['settings'],official_runtime=oldplan['official_runtime'],shots=oldplan['shots'])
    return v
if __name__=='__main__':
    assert len(sys.argv)==1;out=HERE/'visual-plan.json';assert not out.exists()and not out.is_symlink();v=build()
    with out.open('x')as f:json.dump(v,f,sort_keys=True,indent=2);f.write('\n')
    print(H(out),out.stat().st_size)
