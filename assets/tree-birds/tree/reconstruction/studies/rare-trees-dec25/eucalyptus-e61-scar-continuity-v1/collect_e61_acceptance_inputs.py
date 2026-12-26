"""Build only an exact input manifest for E6.1's final strict chronological native restore.
Does not assert final acceptance or write any native scene."""
import json,hashlib,sys
from pathlib import Path
root=Path('/workspace/shared/rare-trees-dec25/rainbow-eucalyptus/native-e61-scar-continuity')
FRAMES=(43,85,241,261,423,506,593,672,696)
def disk(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    assert p.is_file()and not p.is_symlink()
    return json.loads(p.read_bytes()),disk(p)
assert len(sys.argv)==3
m,a=sys.argv[1:];au,ap=read(root/'author-proof.json');assert ap==a and au['native_sha256']==m and disk(root/'Rainbow-Eucalyptus-Native-E6-1.blend')==m
b,bh=read(root/'baseline/proof.json');s,sh=read(root/'static/proof.json')
assert b['complete']and b['mode']=='baseline'and b['native_sha256']==m and b['source_author_sha256']==a and s['complete']and s['mode']=='static'and s['native_sha256']==m and s['source_author_sha256']==a and s['previous_receipt_sha256']==bh
out={};references={}
for f in FRAMES:
    rr,rh=read(root/f'reference-{f:03d}/proof.json');r,h=read(root/f'date-{f:03d}/proof.json')
    assert rr['complete']and r['complete']and rr['mode']==f'reference-{f:03d}'and r['mode']==f'date-{f:03d}'and rr['frame']==r['frame']==f and rr['native_sha256']=='98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d' and r['source_author_sha256']==a and r['native_sha256']==m and r['previous_receipt_sha256']==rh and r['source_actual_E6_reference_sha256']==rh
    assert r['actual_all_scars_rooted_through_ages_and_exact_render_chronology']and r['actual_unchanged_other_6396_world_against_exact_actual_old']and len(r['actual_all_6416_world_row_hashes'])==6416 and r['actual_6396_other_world_basis_parent_condition_sha256']==rr['actual_6396_other_world_basis_parent_condition_sha256']
    assert len(r['actual_scar_physical_and_visible_geometry'])==20 and all(v['actual_max_world_parent_product_error']<2e-5 and not v['actual_viewport_hidden']for v in r['actual_scar_physical_and_visible_geometry'].values())
    out[str(f)]=h;references[str(f)]=rh
p=root/'acceptance-inputs.json';assert not p.exists()and not p.is_symlink()
q=dict(scope='Input closure for strict final chronological restore only; not final native acceptance.',master_sha256=m,author_sha256=a,baseline_sha256=bh,static_sha256=sh,date_receipts=out,old_independent_reference_receipts=references)
with p.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
print(disk(p),flush=True)
