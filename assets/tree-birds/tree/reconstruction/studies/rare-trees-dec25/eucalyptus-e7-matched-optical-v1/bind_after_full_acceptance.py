"""Pure exact plan binder for one new native E7 f261 matched physical bark
and root shot. Requires accepted saved native + all9 date scopes, root ray
and full native restore. Old E61 rejected pixels and identical camera/read
settings remain the comparison. Never launches render, no transfer.
"""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;R=BASE/'rainbow-eucalyptus/native-author-guarded-e7-cortex-id-fixed';M='1e233178ce1561956447e27c445671e06092bb552bbd13473a8fd4087b0975b0';A='db5968f8a77a8407105c9058a91b400b5097a8fafb634027b6d65dbae2bac342';P='3f220b3533d53a94f8d2dbc8a5f8e22273e7f1454ca7d968ad37da813adc7463';E61='62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262';MAN='a3e964cfae4e20ded72cc8425e3cef17d63fb65b00d8c1be1367880e3d524b98';FRAMES=(43,85,241,261,423,506,593,672,696)
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rel(p):return str(p.relative_to(BASE))
def build():
    m=R/'Rainbow-Eucalyptus-Native-E7.blend';a=R/'author-proof.json';assert H(m)==M and H(a)==A;ar=json.loads(a.read_bytes());assert ar['native_sha256']==M and ar['native_bytes']==m.stat().st_size and ar['source_pure_sha256']==P
    f=R/'final-native-source-acceptance.json';assert f.is_file()and not f.is_symlink();q=json.loads(f.read_bytes());assert q['actual_final_native_source_acceptance']and q['native_sha256']==M and q['author_sha256']==A and not q['actual_artistic_acceptance']and q['source_E61_sha256']==E61
    prov={rel(m):M,rel(a):A,rel(f):H(f)};old=BASE/'eucalyptus-e61-matched-optical-v1/visual-plan.json';assert H(old)=='06840e36ff439355dc2a87f89a456f1be2aeee926435eb62109f4cd6b4951809';plan=json.loads(old.read_bytes());prov[rel(old)]=H(old)
    for row in q['actual_independent_scopes']:
        p=R/row['scope']/'proof.json';assert H(p)==row['sha256'];z=json.loads(p.read_bytes());assert z['complete']and z['native_sha256']==M and z['source_author_sha256']==A;prov[rel(p)]=row['sha256']
    expected={'baseline','static','root-ray-261'}|{f'date-{f:03d}'for f in FRAMES};assert {x['scope']for x in q['actual_independent_scopes']}==expected
    final=R/'restore/proof.json';assert H(final)==q['actual_exact_chronological_restore_sha256'];rr=json.loads(final.read_bytes());assert rr['actual_native_restore']['actual_complete_original_6416_world_source_and_20_scar_geometry_exact_restoration'];prov[rel(final)]=H(final)
    ip=R/'scope-inputs.json';assert H(ip)==q['actual_scope_input_receipt_sha256'];prov[rel(ip)]=H(ip)
    n=BASE/'eucalyptus-e7-cortex-id-fixed-v1/NATIVE_INPUTS.sha256';assert H(n)==MAN;prov[rel(n)]=MAN
    for e in n.read_text().splitlines():
        h,r=e.split('  ',1);p=BASE/r;assert p.is_file()and not p.is_symlink()and H(p)==h;prov[r]=h
    for r in ('no_network_official_blender_432_exec.py','eucalyptus-d-grounded-film-first-v1/safe_native_png.py','eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py','rainbow-eucalyptus/native-structural-scout-e2-portable-v2/bark-root-before/native-exposures.jsonl'):
        assert H(BASE/r)==plan['provenance'][r];prov[r]=plan['provenance'][r]
    ref=BASE/'rainbow-eucalyptus/native-structural-scout-e61-matched-v1/matched-bark-root-f261/native-exposures.jsonl';assert H(ref)=='1845d4192c4bdbac938c7ecc6499b033b8972a856d12e8465323b20ea6876b0e';prov[rel(ref)]=H(ref)
    source=dict(native_path=rel(m),native_sha256=M,native_bytes=m.stat().st_size,author=rel(a),acceptance=rel(f),static=rel(R/'static/proof.json'),independent_reopen=rel(final),date261=rel(R/'date-261/proof.json'),root_ray=rel(R/'root-ray-261/proof.json'),old_E61_date261='rainbow-eucalyptus/native-e61-scar-continuity/date-261/proof.json',e2_reference_receipt='rainbow-eucalyptus/native-structural-scout-e2-portable-v2/bark-root-before/native-exposures.jsonl',e61_reference_receipt=rel(ref))
    codes={n:H(HERE/n)for n in ('render_e7_matched.py','archive_e7_matched.py','guarded_e7_matched.sh','bind_after_full_acceptance.py')}
    return dict(kind='eucalyptus',scope='Exactly one new E7 actual same-camera bark/root f261 after all independent native source and actual root ray/restore proof. No changed visual settings from E61, no art acceptance.',output_root='rainbow-eucalyptus/native-structural-scout-e7-matched-v1',source=source,code=codes,provenance=prov,archive=plan['archive'],guard=plan['guard'],settings=plan['settings'],official_runtime=plan['official_runtime'],shots=plan['shots'])
if __name__=='__main__':
    assert len(sys.argv)==1;out=HERE/'visual-plan.json';assert not out.exists();q=build()
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
    print(out,H(out),out.stat().st_size)
