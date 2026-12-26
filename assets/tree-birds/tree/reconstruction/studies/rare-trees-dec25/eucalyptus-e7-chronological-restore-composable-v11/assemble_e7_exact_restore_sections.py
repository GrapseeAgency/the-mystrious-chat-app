"""Pure compose exact actual completed native restore sections. No Blender.
All four independently replayed same nine date chronology before actual
source digest computed, actual world leg independently compares 6416 and
20 scars before/after. Concatenate actual canonical section streams, not a
substitute derived hash list, and compare all original aggregate checks."""
import sys,json,hashlib,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
ROOT=BASE/'rainbow-eucalyptus/native-author-guarded-e7-cortex-id-fixed';NEW=ROOT/'restore-composable-v1'
E61ROOT=BASE/'rainbow-eucalyptus/native-e61-scar-continuity'
MP='1e233178ce1561956447e27c445671e06092bb552bbd13473a8fd4087b0975b0';AP='db5968f8a77a8407105c9058a91b400b5097a8fafb634027b6d65dbae2bac342';PP='9c9363dfb255d1eee6e1621c88f4c0d52a1f086f940cc006b92daf86d12640fa';FAILED='6815f3ad6d9a952f439f66205bc40efa4029feae0a2933ec3b2bbb3f4a408f32';B='8f034f3606fc3a939786edc26ffeeabb3a83f56fb576b9575097317dfcded3bf';FRAMES=[43,85,241,261,423,506,593,672,696]
RANGES=((0,1604),(1604,3208),(3208,4812),(4812,6416))
def H(b):return hashlib.sha256(b).hexdigest()
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def disk(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rd(p,h):assert p.is_file()and not p.is_symlink()and disk(p)==h;return json.loads(p.read_bytes())
def main(out,pins):
    assert out==NEW/'complete-native-restore.json' and not out.exists()and len(pins)==5 and not (ROOT/'restore/proof.json').exists()and disk(ROOT/'restore/native.log')==FAILED
    assert disk(ROOT/'Rainbow-Eucalyptus-Native-E7.blend')==MP;author=rd(ROOT/'author-proof.json',AP);inp=rd(ROOT/'scope-inputs.json',PP);baseline=rd(E61ROOT/'baseline/proof.json',B);prior=baseline['actual_new_full_source_and_world_row_digests'];names=sorted(prior);assert len(names)==6416
    def proof(mode,pin,prev):
        p=rd(NEW/mode/'proof.json',pin);assert p['complete'] and p['mode']==mode and p['native_sha256']==MP and p['source_author_sha256']==AP and p['previous_receipt_sha256']==prev and p['source_exact_all_nine_date_inputs_sha256']==PP and p['source_exact_prior_restore_timeout_log_sha256']==FAILED and p['actual_exact_chronological_frames']==FRAMES and p['actual_restored_frame']==43;return p
    W=proof('world',pins[0],PP)['actual_native_world_restore'];assert W['actual_all_6416_world_basis_parent_condition_before_after_exact']and W['actual_all_20_scar_geometry_and_render_chronology_before_after_exact'] and W['actual_initial_and_restored_world_phase']==baseline['actual_all_6416_world_phase'] and W['actual_6396_other_world_hash']==baseline['actual_6396_unchanged_world_sha256']and W['actual_20_scar_geometry_before_after']==baseline['actual_initial_20_scar_world_and_geometry'];rh=W['actual_all_6416_world_row_hashes'];assert rh=={k:v[2]for k,v in prior.items()}
    streams={n:hashlib.sha256()for n in ('raw','source','persistent','mesh')};rows={};mesh={};ng={};cnt=collections.Counter();nm=0;diff=[]
    for i,(a,b) in enumerate(RANGES):
        mode=f'source-{i}';q=proof(mode,pins[i+1],pins[0])['actual_native_source_restore_section'];assert q['actual_all_section_source_and_persistent_rows_exact'] and q['actual_source_row_interval']==[a,b] and q['actual_source_section_names']==names[a:b] and q['actual_exact_prior_world_restore_sha256']==pins[0]
        assert q['actual_frame_current']==43 and q['actual_timeline']==baseline['actual_new_full_raw_ledger']['timeline']and q['actual_camera']==baseline['actual_new_full_raw_ledger']['camera']and q['actual_objects']==6416
        assert set(q['actual_source_row_digests'])==set(names[a:b]) and not set(rows)&set(q['actual_source_row_digests'])
        for n,v in q['actual_source_row_digests'].items():
            assert v[:2]==prior[n][:2];rows[n]=[v[0],v[1],rh[n],v[2],v[3]]
        d=[n for n in names[a:b]if rows[n][3:]!=prior[n][3:]];assert d==q['actual_only_prior_known_dormant_derived_matrix_difference_names'];diff.extend(d)
        for old,new0 in ((mesh,q['actual_unique_original_native_mesh_digests']),(ng,q['actual_original_native_modifier_group_sha256'])):
            assert all(old[n]==new0[n]for n in set(old)&set(new0));old.update(new0)
        cnt.update(q['actual_modifier_RNA_IDProperties_census']);nm+=q['actual_source_native_mesh_count']
        fs=q['actual_local_canonical_streams'];assert set(x['kind']for x in fs)==set(streams)and len(fs)==4
        for f in fs:
            k=f['kind'];assert f['name']==k+'.canonical-source';p=NEW/mode/f['name'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==f['bytes']and disk(p)==f['sha256']
            with p.open('rb')as h:
                while True:
                    t=h.read(1<<20)
                    if not t:break
                    streams[k].update(t)
    rawbase=baseline['actual_new_full_raw_ledger'];assert set(rows)==set(prior)and len(rows)==6416 and nm==rawbase['mesh_objects']and len(mesh)==rawbase['unique_meshes']and dict(cnt)==rawbase['actual_modifier_RNA_IDProperties_census'] and ng==rawbase['actual_original_native_modifier_group_sha256']
    hashes={k:h.hexdigest()for k,h in streams.items()};assert hashes['source']==baseline['actual_source_excluding_only_derived_matrix_local_sha256']and hashes['persistent']==baseline['actual_persistent_transform_sha256']and hashes['mesh']==rawbase['all_original_mesh_source_data_ledger_sha256']
    assert set(diff)<=set(W['actual_real_native_dormant_or_hidden_names']);oldrestore=rd(E61ROOT/'restore/proof.json','16d6b07d3e56f6aeeea51e198afdd5bc66829371b1b23d1799f57fa8243e45f4');assert set(diff)<=set(oldrestore['actual_known_nonpersisted_derived_matrix_local_rows'])
    q=dict(actual_all_6416_source_persistent_world_and_basis_exact=True,actual_exact_unchanged_original_full_mesh_source_group_action_geometry_ledger=hashes['mesh'],actual_source_sha256=hashes['source'],actual_persistent_transform_sha256=hashes['persistent'],actual_world_phase=W['actual_initial_and_restored_world_phase'],actual_old_6416_unchanged_first_three_row_hashes_sha256=H(js({k:v[:3]for k,v in rows.items()})),only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names=diff)
    want=author['actual_source_and_world_baseline'];assert {k:v for k,v in q.items()if k!='only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names'}=={k:v for k,v in want.items()if k!='only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names'}
    restore=dict(actual_complete_original_6416_world_source_and_20_scar_geometry_exact_restoration=True,actual_exact_original_chronological_frames=FRAMES,actual_native_restored=q,actual_exact_all_5_distinct_same_master_full_chronology_scope_receipts=[dict(mode=m,sha256=h)for m,h in zip(['world','source-0','source-1','source-2','source-3'],pins)],actual_composed_original_canonical_native_aggregate_sha256=hashes,actual_actual_original_world_and_complete_source_row_digests_sha256=H(js(rows)),actual_no_world_basis_hidden_exception=True)
    z=dict(scope='E7 distinct composable exact full chronological native restore completion',complete=True,mode='restore-composable',native_sha256=MP,source_author_sha256=AP,previous_receipt_sha256=PP,source_E61_sha256=author['source_E61_sha256'],actual_native_restore=restore)
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
    # Preserve old timed-out scope; write independent final receipt at a
    # separate new path. Bind all original source and date witnesses.
    acceptance=dict(inp,actual_final_native_source_acceptance=True,actual_exact_chronological_restore_sha256=disk(out),actual_scope_input_receipt_sha256=PP,actual_final_native_restore=restore,native_bytes=(ROOT/'Rainbow-Eucalyptus-Native-E7.blend').stat().st_size,actual_distinct_composable_restore=True)
    w=NEW/'final-native-source-acceptance.json'
    with w.open('x')as f:json.dump(acceptance,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(out),disk(w),flush=True)
if __name__=='__main__':assert len(sys.argv)==7;main(Path(sys.argv[1]),sys.argv[2:])
