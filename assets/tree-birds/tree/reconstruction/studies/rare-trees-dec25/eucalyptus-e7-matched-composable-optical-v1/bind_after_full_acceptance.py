"""Pure exact plan binder for one new native E7 f261 matched physical bark
and root shot. Requires accepted saved native + all9 date scopes, root ray
and full native restore. Old E61 rejected pixels and identical camera/read
settings remain the comparison. Never launches render, no transfer.
"""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;R=BASE/'rainbow-eucalyptus/native-author-guarded-e7-cortex-id-fixed';M='1e233178ce1561956447e27c445671e06092bb552bbd13473a8fd4087b0975b0';A='db5968f8a77a8407105c9058a91b400b5097a8fafb634027b6d65dbae2bac342';P='3f220b3533d53a94f8d2dbc8a5f8e22273e7f1454ca7d968ad37da813adc7463';E61='62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262';MAN='a3e964cfae4e20ded72cc8425e3cef17d63fb65b00d8c1be1367880e3d524b98';FRAMES=(43,85,241,261,423,506,593,672,696);COM=R/'restore-composable-v1';FINAL='196fe8eb1f07d1b621aed15b44678eb01fdb43e2a3125c827da788d2fb61133c';RESTORE='c6932901ca0d0009d2246024a352d8e0df27840c43e3e9fef69e65124d7cc5b5';INPUT='9c9363dfb255d1eee6e1621c88f4c0d52a1f086f940cc006b92daf86d12640fa';FAILED='6815f3ad6d9a952f439f66205bc40efa4029feae0a2933ec3b2bbb3f4a408f32'
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rel(p):return str(p.relative_to(BASE))
def composite(q,ar):
    # Distinct five-scope chronological native proof, never relabel old
    # timed-out scope as accepted. All native scope receipts and actual
    # local canonical streams are independently verified here.
    assert q['actual_distinct_composable_restore']and not(R/'restore/proof.json').exists()
    fail=R/'restore/native.log';assert H(fail)==FAILED
    final=COM/'complete-native-restore.json';assert H(final)==RESTORE==q['actual_exact_chronological_restore_sha256'];r=json.loads(final.read_bytes());assert r['mode']=='restore-composable' and r['complete']and r['native_sha256']==M and r['source_author_sha256']==A and r['previous_receipt_sha256']==INPUT and r['source_E61_sha256']==E61
    a=r['actual_native_restore'];assert a==q['actual_final_native_restore']and a['actual_complete_original_6416_world_source_and_20_scar_geometry_exact_restoration']and a['actual_no_world_basis_hidden_exception'] and a['actual_exact_original_chronological_frames']==list(FRAMES)
    x=a['actual_native_restored'];w=ar['actual_source_and_world_baseline'];assert {k:v for k,v in x.items()if k!='only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names'}=={k:v for k,v in w.items()if k!='only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names'}
    modes=a['actual_exact_all_5_distinct_same_master_full_chronology_scope_receipts'];expected=['world','source-0','source-1','source-2','source-3'];assert [x['mode']for x in modes]==expected
    pins=['e6cfa03a07623f716677e6f42d90e9b23ddce08ef2d5c942cb8652bf236b230a','6069bb43728d5f31afaabef7cd66a4390592b5196622e46289cee80501f6c2d5','6b2128d088dd3ef41306bc914341daa350f0c27f33817e123eba53d00cb93d94','a798ce32b9b64aaf1ad477e8f8722c0ef776daf8b76277ceedce1932d7c6e219','9d74f719c45bab8122a7a03299ee10c3f19bd2b07d4bfb7b49cdab15d16c9704'];assert [x['sha256']for x in modes]==pins
    prov={rel(fail):FAILED,rel(final):RESTORE};streams={n:hashlib.sha256()for n in ('raw','source','persistent','mesh')};names=[]
    for i,(mode,h)in enumerate(zip(expected,pins)):
        p=COM/mode/'proof.json';assert p.is_file()and not p.is_symlink()and H(p)==h;z=json.loads(p.read_bytes());assert z['complete']and z['mode']==mode and z['native_sha256']==M and z['source_author_sha256']==A and z['previous_receipt_sha256']==(INPUT if i==0 else pins[0]) and z['source_exact_all_nine_date_inputs_sha256']==INPUT and z['actual_exact_chronological_frames']==list(FRAMES);prov[rel(p)]=h
        if i==0:
            w0=z['actual_native_world_restore'];assert w0['actual_all_6416_world_basis_parent_condition_before_after_exact']and w0['actual_all_20_scar_geometry_and_render_chronology_before_after_exact']and len(w0['actual_all_6416_world_row_hashes'])==6416 and len(w0['actual_20_scar_geometry_before_after'])==20
        else:
            v=z['actual_native_source_restore_section'];assert v['actual_all_section_source_and_persistent_rows_exact']and v['actual_source_row_interval']==[(i-1)*1604,i*1604]and len(v['actual_source_row_digests'])==1604 and v['actual_exact_prior_world_restore_sha256']==pins[0];names.extend(v['actual_source_section_names']);assert len(v['actual_local_canonical_streams'])==4
            for q0 in v['actual_local_canonical_streams']:
                n=q0['kind'];assert q0['name']==n+'.canonical-source'and n in streams;p0=COM/mode/q0['name'];assert p0.is_file()and not p0.is_symlink()and p0.stat().st_size==q0['bytes']and H(p0)==q0['sha256'];prov[rel(p0)]=q0['sha256']
                with p0.open('rb')as f:
                    while True:
                        b=f.read(1<<20)
                        if not b:break
                        streams[n].update(b)
    assert len(names)==6416 and names==sorted(w0['actual_all_6416_world_row_hashes']) and {k:v.hexdigest()for k,v in streams.items()}==a['actual_composed_original_canonical_native_aggregate_sha256']
    return final,prov
def build():
    m=R/'Rainbow-Eucalyptus-Native-E7.blend';a=R/'author-proof.json';assert H(m)==M and H(a)==A;ar=json.loads(a.read_bytes());assert ar['native_sha256']==M and ar['native_bytes']==m.stat().st_size and ar['source_pure_sha256']==P
    f=COM/'final-native-source-acceptance.json';assert f.is_file()and not f.is_symlink()and H(f)==FINAL;q=json.loads(f.read_bytes());assert q['actual_final_native_source_acceptance']and q['native_sha256']==M and q['author_sha256']==A and not q['actual_artistic_acceptance']and q['source_E61_sha256']==E61
    prov={rel(m):M,rel(a):A,rel(f):H(f)};old=BASE/'eucalyptus-e61-matched-optical-v1/visual-plan.json';assert H(old)=='06840e36ff439355dc2a87f89a456f1be2aeee926435eb62109f4cd6b4951809';plan=json.loads(old.read_bytes());prov[rel(old)]=H(old)
    for row in q['actual_independent_scopes']:
        p=R/row['scope']/'proof.json';assert H(p)==row['sha256'];z=json.loads(p.read_bytes());assert z['complete']and z['native_sha256']==M and z['source_author_sha256']==A;prov[rel(p)]=row['sha256']
    expected={'baseline','static','root-ray-261'}|{f'date-{f:03d}'for f in FRAMES};assert {x['scope']for x in q['actual_independent_scopes']}==expected
    final,composite_provenance=composite(q,ar);assert not set(prov)&set(composite_provenance);prov.update(composite_provenance)
    ip=R/'scope-inputs.json';assert H(ip)==INPUT==q['actual_scope_input_receipt_sha256'];prov[rel(ip)]=H(ip)
    n=BASE/'eucalyptus-e7-cortex-id-fixed-v1/NATIVE_INPUTS.sha256';assert H(n)==MAN;prov[rel(n)]=MAN
    for e in n.read_text().splitlines():
        h,r=e.split('  ',1);p=BASE/r;assert p.is_file()and not p.is_symlink()and H(p)==h;prov[r]=h
    for r in ('no_network_official_blender_432_exec.py','eucalyptus-d-grounded-film-first-v1/safe_native_png.py','eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py','rainbow-eucalyptus/native-structural-scout-e2-portable-v2/bark-root-before/native-exposures.jsonl'):
        assert H(BASE/r)==plan['provenance'][r];prov[r]=plan['provenance'][r]
    ref=BASE/'rainbow-eucalyptus/native-structural-scout-e61-matched-v1/matched-bark-root-f261/native-exposures.jsonl';assert H(ref)=='1845d4192c4bdbac938c7ecc6499b033b8972a856d12e8465323b20ea6876b0e';prov[rel(ref)]=H(ref)
    source=dict(native_path=rel(m),native_sha256=M,native_bytes=m.stat().st_size,author=rel(a),acceptance=rel(f),static=rel(R/'static/proof.json'),independent_reopen=rel(final),date261=rel(R/'date-261/proof.json'),root_ray=rel(R/'root-ray-261/proof.json'),old_E61_date261='rainbow-eucalyptus/native-e61-scar-continuity/date-261/proof.json',e2_reference_receipt='rainbow-eucalyptus/native-structural-scout-e2-portable-v2/bark-root-before/native-exposures.jsonl',e61_reference_receipt=rel(ref))
    codes={n:H(HERE/n)for n in ('render_e7_matched.py','archive_e7_matched.py','guarded_e7_matched.sh','bind_after_full_acceptance.py')}
    return dict(kind='eucalyptus',scope='Exactly one new E7 actual same-camera bark/root f261 after all independent native source and actual root ray/restore proof. No changed visual settings from E61, no art acceptance.',output_root='rainbow-eucalyptus/native-structural-scout-e7-matched-composable-v1',source=source,code=codes,provenance=prov,archive=plan['archive'],guard=plan['guard'],settings=plan['settings'],official_runtime=plan['official_runtime'],shots=plan['shots'])
if __name__=='__main__':
    assert len(sys.argv)==1;out=HERE/'visual-plan.json';assert not out.exists();q=build()
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
    print(out,H(out),out.stat().st_size)
