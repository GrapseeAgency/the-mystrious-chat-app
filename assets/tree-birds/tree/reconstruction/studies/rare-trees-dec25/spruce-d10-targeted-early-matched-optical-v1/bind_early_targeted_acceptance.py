"""Pure conditional targeted D10 same-lens f43 low-sample art diagnostic.
Requires exact three new targeted native readbacks, does not enable
missing full original independent source gate or claim final acceptance."""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;B=BASE/'colorado-blue-spruce';ROOT=B/'native-author-guarded-d10-interwhorl-optimized-v1';R=B/'native-d10-targeted-early-art-readiness-v1';MP='8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66';AP='6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e';DIAG='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541';NP='ce60ed33b1208cd7b7e895fcaf0648069e3547399b78a367dbe8fb20c61a3271'
MODES=('local-source','f43-physical','f43-original-needles')
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert p.is_file()and not p.is_symlink()and H(p)==h;return json.loads(p.read_bytes())
def authority(pins):
    assert set(pins)==set(MODES);a=read(ROOT/'author-proof.json',AP);master=ROOT/'Colorado-Blue-Spruce-Native-D10.blend';assert H(master)==MP and a['native_sha256']==MP and a['native_bytes']==master.stat().st_size
    Q={}
    for n in MODES:
        p=R/n/'proof.json';q=read(p,pins[n]);assert q['mode']==n and q['complete']and q['native_sha256']==MP and q['source_author_sha256']==AP and q['source_material_diagnostic_sha256']==DIAG and q['previous_receipt_sha256']==('-'if n=='local-source'else pins['local-source']) and not q['actual_complete_original_D10_independent_source_acceptance'];Q[n]=q
    assert Q['local-source']['actual_exact_targeted_source']['actual_all_18_new_native_wood_source_meshes_groups_and_501_needle_source_sites_exact'] and Q['local-source']['actual_exact_targeted_source']['actual_exact_all16_new_taper_native_shape_keys']
    y=Q['f43-physical']['actual_f43_native_physical'];t=y['actual_current_D10_f43_real_interwhorl_twigs'];assert t['actual_real_small_wood_shoot_count']==6 and t['actual_individual_new_open_needles']==139 and y['actual_all_old_7_rods_still_removed']
    z=Q['f43-original-needles']['actual_f43_native_original_needle_physical'];assert z['actual_direct_active']==z['actual_direct_opened']==[166,367]and z['actual_terminal_buds']==[2]
    return master,a
def main(pins,out):
    assert not out.exists();master,a=authority(pins);p=BASE/'spruce-d10-targeted-early-art-readiness-v1/NATIVE_INPUTS.sha256';assert H(p)==NP;prov={str(p.relative_to(BASE)):NP}
    for x in p.read_text().splitlines():h,n=x.split('  ',1);y=BASE/n;assert y.is_file()and not y.is_symlink()and H(y)==h;prov[n]=h
    d9=BASE/'spruce-d9-young-structural-scout-v1/visual-plan.json';old=read(d9,'c511dbf53d2a7f66cb54956c631a3625932a8ffc72a511ca74b5a5f167cea5d6');prov[str(d9.relative_to(BASE))]=H(d9)
    for n,h in old['provenance'].items():assert H(BASE/n)==h;prov[n]=h
    direct=BASE/'spruce-d9-young-structural-scout-v1/spruce_d9_optical_gate.py';assert H(direct)==old['code'][direct.name];prov[str(direct.relative_to(BASE))]=H(direct)
    ref=B/'native-structural-scout-d9/young-root-neck-needle-matched-d9-f43/native-exposures.jsonl';assert H(ref)=='45bf178c143d475e22172244aebdedead20b66580822542f15e0d1b3c1265c00';prov[str(ref.relative_to(BASE))]=H(ref)
    for n in MODES:
        q=R/n/'proof.json';prov[str(q.relative_to(BASE))]=pins[n]
    src=dict(native_path=str(master.relative_to(BASE)),native_bytes=master.stat().st_size,native_sha256=MP,author=str((ROOT/'author-proof.json').relative_to(BASE)),independent_reopen=str((R/'local-source/proof.json').relative_to(BASE)),proof_paths={n:str((R/n/'proof.json').relative_to(BASE))for n in MODES},material_diagnostic=str((B/'native-d10-material-canonical-diagnostic-v1/proof.json').relative_to(BASE)),d9_actual_reference=str(ref.relative_to(BASE)))
    settings=dict(old['settings']);settings['samples']=8;settings['prior_same_lens_16spp']=16;settings['lower_sample_art_diagnostic_only']=True
    z=dict(scope='Earlier D10 targeted actual juvenile source art diagnostic only; same D9 native lens and frame f43,8spp official CPU OIDN. Full original D10 scene independent acceptance remains held.',actual_complete_D10_independent_source_acceptance=False,kind='spruce',output_root='colorado-blue-spruce/native-structural-scout-d10-early-targeted-v1',source=src,provenance=prov,code={n:H(HERE/n)for n in ('spruce_d10_optical_gate.py','render_structural_scout.py','archive_structural_scout.py','guarded_structural_scout.sh','bind_early_targeted_acceptance.py')},shots={'young-interwhorl-taper-early-d10-f43':old['shots']['young-root-neck-needle-matched-d9-f43']},settings=settings,guard=old['guard'],archive=old['archive'],official_runtime=old['official_runtime'])
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
    print(H(out),out.stat().st_size,flush=True)
if __name__=='__main__':
    assert len(sys.argv)==5;main(dict(zip(MODES,sys.argv[1:4])),Path(sys.argv[4]))
