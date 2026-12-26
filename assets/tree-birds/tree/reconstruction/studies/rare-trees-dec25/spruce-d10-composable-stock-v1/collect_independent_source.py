"""Pure composable exact D10 source acceptance from three actual native gates.
Recompute original full hash streams, mesh identities and all material/graph
maps across exactly ordered original object ranges. No Blender launch/write.
"""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
ROOT=BASE/'colorado-blue-spruce/native-reopen-d10-source-composable-v1';OLD=BASE/'colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1'
MP='8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66';AP='6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e';DP='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541';BP='fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff';PURE='b1499c9c562d6e8da0a83c3689192d696a0277af3a2e192a5736df6c31bb16ac';D9='6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60'
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def H(b):return hashlib.sha256(b).hexdigest()
def check(p,h):assert p.is_file()and not p.is_symlink()and disk(p)==h
def merge(a,b):
    for k,v in b.items():
        if k in a:assert a[k]==v
        else:a[k]=v
def main(pins):
    assert len(pins)==3 and all(len(x)==64 for x in pins);out=ROOT/'verify-source/proof.json';assert not out.parent.exists()
    check(OLD/'Colorado-Blue-Spruce-Native-D10.blend',MP);check(OLD/'author-proof.json',AP);check(OLD/'baseline-raw/proof.json',BP);check(BASE/'colorado-blue-spruce/native-d10-material-canonical-diagnostic-v1/proof.json',DP)
    a=json.loads((OLD/'author-proof.json').read_bytes());before=a['actual_original_D9_full_normalized_scene'];assert json.loads((OLD/'baseline-raw/proof.json').read_bytes())['actual_exact_full_raw_D9_ledger_with_roster']==before
    scopes={};wholeO=hashlib.sha256();wholeM=hashlib.sha256();roster=[];unique={};mats={};groups={}
    for i,(mode,pin) in enumerate(zip(('scene-a','scene-b','new-source'),pins)):
        p=ROOT/mode/'proof.json';check(p,pin);q=json.loads(p.read_bytes());assert q['complete']and q['mode']==mode and q['native_sha256']==MP and q['author_sha256']==AP and q['actual_material_canonical_diagnostic_sha256']==DP and q['actual_original_independent_raw_baseline_sha256']==BP and q['source_pure_sha256']==PURE and q['original_D9_native_sha256']==D9
        scopes[mode]=pin
        if mode=='new-source':
            for k in ('actual_all_old_D9_linked_5488_60_native_carriers_exact_through_existing_checks','actual_all_new_native_twig_meshes_and_driver_source_exact','actual_all_16_exact_new_taper_key_shapes_and_drivers','actual_all_18_new_native_twigs_and_501_source_needles_exact','actual_all_5_actual_shader_materials_and_canonical_driver_rows_exact','actual_old_source_roster_and_full_parent_clock_exact'):assert q[k]
            assert q['actual_exact_original_timing_sha256']==a['actual_exact_original_timing'];continue
        assert q['actual_full_original_scene_roster_matches_baseline']
        r=q['actual_exact_old_scene_row_chunk'];lo,hi=((0,11000),(11000,17555))[i];assert r['actual_row_range']==[lo,hi]and r['scene_object_count']==hi-lo and len(roster)==lo
        rows=ROOT/mode/'exact-canonical-rows.jsonl';check(rows,r['actual_record_file_sha256']);assert rows.stat().st_size==r['actual_record_file_bytes']
        chunkO=hashlib.sha256();chunkM=hashlib.sha256();local=[];u={}
        with rows.open('rb')as f:
            for line in f:
                ii,mm=json.loads(line);assert line==js([ii,mm])+b'\n'and isinstance(ii,list)and len(ii)>=24
                name=ii[0];assert isinstance(name,str) and (not roster or name>roster[-1]);roster.append(name);local.append(name)
                raw=js(ii);wholeO.update(raw);chunkO.update(raw)
                if ii[1]=='MESH' and ii[5] is not None:
                    assert len(mm)==3 and mm[0]==name and mm[1]==ii[5] and len(mm[2])==64
                    raw=js(mm);wholeM.update(raw);chunkM.update(raw);merge(u,{mm[1]:mm[2]});merge(unique,{mm[1]:mm[2]})
                else:assert mm is None
        assert len(roster)==hi and len(local)==r['scene_object_count'] and H(js(local))==r['actual_all_original_object_names_sha256'] and len(u)==r['actual_inherited_unique_mesh_count']
        assert chunkO.hexdigest()==r['actual_all_inherited_object_source_sha256'] and chunkM.hexdigest()==r['actual_all_inherited_mesh_source_sha256']
        merge(mats,r['actual_original_material_graphs']);merge(groups,r['actual_original_native_modifier_groups'])
    ledger=dict(scene_object_count=len(roster),actual_all_inherited_object_source_sha256=wholeO.hexdigest(),actual_all_inherited_mesh_source_sha256=wholeM.hexdigest(),actual_inherited_unique_mesh_count=len(unique),actual_original_material_graphs=mats,actual_original_native_modifier_groups=groups,actual_all_original_object_names_sha256=H(js(roster)))
    assert len(roster)==17555 and len(unique)==8813 and ledger==before
    z=dict(scope='Exact source acceptance composed from 3 independently loaded actual native source scopes; full old scene canonical hashes reconstructed in original global row order and exactly match prior unmodified D9 actual raw baseline, full new source/taper/twig/material/timing checked separately. No artwork acceptance.',complete=True,mode='verify-source',native_sha256=MP,author_sha256=AP,original_D9_native_sha256=D9,source_pure_sha256=PURE,previous_source_sha256='-',actual_material_canonical_diagnostic_sha256=DP,actual_independent_original_raw_D9_baseline_sha256=BP,actual_all_old_D9_source_normalized_exact=True,actual_all_new_native_twig_meshes_and_driver_source_exact=True,actual_old_source_roster_and_full_parent_clock_exact=True,actual_full_old_exact_source_ledger=ledger,actual_all_original_17555_objects_8813_unique_meshes_complete=True,actual_independent_composable_native_scope_receipts=scopes,actual_all_three_native_source_scopes_exact=True)
    out.parent.mkdir(mode=0o700)
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
    print(out,disk(out),out.stat().st_size)
if __name__=='__main__':main(sys.argv[1:])
