"""Exact local, no-native source receipt assembly for E7 independent restore.
No full art acceptance or output transfer. Run only after each actual native
scope succeeded and all exact master bytes and source proofs still match.
"""
import sys,json,hashlib
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
FRAMES=(43,85,241,261,423,506,593,672,696)
E61='62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262';PURE='3f220b3533d53a94f8d2dbc8a5f8e22273e7f1454ca7d968ad37da813adc7463'
def main(base,mode,mp,ap):
    r=Path(base)/'rainbow-eucalyptus/native-author-guarded-e7-cortex-id-fixed';m=r/'Rainbow-Eucalyptus-Native-E7.blend';a=r/'author-proof.json';assert disk(m)==mp and disk(a)==ap;ar=json.loads(a.read_bytes());assert ar['native_sha256']==mp and ar['native_bytes']==m.stat().st_size and ar['source_E61_sha256']==E61 and ar['source_pure_sha256']==PURE
    names=['baseline','static']+[f'date-{f:03d}'for f in FRAMES]+['root-ray-261'];obs=[];rows=[]
    for n in names:
        p=r/n/'proof.json';assert p.is_file()and not p.is_symlink();q=json.loads(p.read_bytes());h=disk(p);assert q['complete']and q['mode']==n and q['native_sha256']==mp and q['source_author_sha256']==ap and q['source_E61_sha256']==E61
        prev='-'if n=='baseline'else rows[0]['sha256']if n=='static'else rows[1]['sha256'];assert q['previous_receipt_sha256']==prev
        if n=='baseline':assert q['actual_source_baseline']['actual_all_6416_source_persistent_world_and_basis_exact']
        elif n=='static':assert q['actual_native_independent_geometry_and_cortex']==ar['actual_source_geometry_and_cortex_static'] and q['actual_native_original_and_new_driver_inventory']==ar['actual_original_and_new_driver_inventory']
        elif n.startswith('date-'):
            d=q['actual_native_date'];assert d['frame']==int(n[5:]) and d['actual_6416_world_basis_parent_condition_exact']and d['actual_all_20_scar_mesh_geometry_and_render_chronology_exact_with_only_declared_bark_material_name_substitution']and d['actual_identical_peel_visibility_day_age_and_buried_root_endpoints'];obs.append(d)
        else:assert q['actual_native_root_ray']['actual_evaluated_native_root_triangle_ground_ray_samples']==11264
        rows.append(dict(scope=n,sha256=h))
    z=dict(scope='E7 independently reopened exact native source, all original age/world/seasonal date checks and focused actual root rays. Art acceptance pending same-camera native optics.',native_sha256=mp,author_sha256=ap,source_E61_sha256=E61,source_pure_sha256=PURE,actual_independent_scopes=rows,actual_real_native_date_measurements=obs,actual_root_face_ray_witness=q['actual_native_root_ray'],actual_artistic_acceptance=False)
    if mode=='inputs':out=r/'scope-inputs.json'
    else:
        assert mode=='final';inp=r/'scope-inputs.json';assert json.loads(inp.read_bytes())==z;rest=r/'restore/proof.json';p=json.loads(rest.read_bytes());assert p['complete']and p['mode']=='restore'and p['native_sha256']==mp and p['source_author_sha256']==ap and p['source_E61_sha256']==E61 and p['previous_receipt_sha256']==disk(inp)and p['actual_native_restore']['actual_complete_original_6416_world_source_and_20_scar_geometry_exact_restoration'];z.update(actual_final_native_source_acceptance=True,actual_exact_chronological_restore_sha256=disk(rest),actual_scope_input_receipt_sha256=disk(inp),actual_final_native_restore=p['actual_native_restore'],native_bytes=m.stat().st_size);out=r/'final-native-source-acceptance.json'
    assert not out.exists()
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
    print(out,disk(out),out.stat().st_size)
if __name__=='__main__':assert len(sys.argv)==5;main(*sys.argv[1:])
