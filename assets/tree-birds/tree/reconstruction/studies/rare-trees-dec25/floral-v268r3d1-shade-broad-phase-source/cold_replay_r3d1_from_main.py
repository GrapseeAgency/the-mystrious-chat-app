"""Authorized GitHub runner ordinary-source cold replay only. Exact native
author, read-only reopen, optionally one retained local diagnostic image.
Fresh native binary hashes are independent of the earlier local files."""
import argparse,hashlib,json,re,subprocess,sys,platform
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p,h):assert p.is_file() and not p.is_symlink() and sha(p)==h,str(p)
def run(*args):subprocess.run([sys.executable,'-B',*map(str,args)],check=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--rare-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--source-commit',required=True);p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--closure',type=Path,required=True);p.add_argument('--permit',required=True);p.add_argument('--young-optic',action='store_true');a=p.parse_args()
 assert a.permit=='ROOT_COORDINATED_FLORAL_R3D1_GITHUB_ORDINARY_REPLAY_ONLY' and re.fullmatch('[0-9a-f]{40}',a.source_commit)
 root=a.rare_root.resolve(strict=True);output=a.output.absolute();assert not output.exists() and root not in output.parents and output not in root.parents
 closure=json.loads(a.closure.read_text())
 for name,h in closure['ordinary_source_sha256'].items():pin(root/name,h)
 stage=root/'floral-v268r3d-native-ready-source';pack=root/'floral-v268r3d1-shade-broad-phase-source'
 output.mkdir(parents=True)
 cold=output/'cold-source';receipt=output/'fresh-r3d-source-receipt.json'
 run(stage/'cold_replay_r3d.py','--rare-root',root,'--output',cold,'--receipt',receipt,'--closure',stage/'r3d-exact-ordinary-closure.json')
 rd=json.loads(receipt.read_text());prior=cold/rd['final_stage_dir'];engine=output/'fresh-r3d1-engine';manifest=output/'fresh-r3d1-source-manifest.json'
 run(pack/'prepare_shade_query_optimization.py','--previous',prior,'--previous-manifest',root/'floral-v268r3d-woodland-shade-floor-source/prepared-shade-floor-source-hashes.json','--output',engine,'--manifest',manifest)
 pin(manifest,sha(pack/'prepared-shade-query-hashes.json'));m=json.loads(manifest.read_text())
 for n,h in m['prepared_source_sha256'].items():pin(engine/n,h)
 author=output/'author';author_state=output/'author-state';stock=output/'stock';stock_state=output/'stock-state'
 run(pack/'guard_r3d1_native_author.py','--permit','ROOT_GRANTED_FLORAL_V268R3D1_EXACT_FRESH_AUTHOR_ONLY','--species',a.species,'--engine',engine,'--output',author,'--state',author_state)
 name=('Rhododendron-Arboreum' if a.species.startswith('rho') else 'Camellia-Japonica')+'-Grounded-Young-V268R3d1.blend'
 native=author/name;ns=sha(native);ar=author/'native-source-receipt.json';ag=author_state/'V268R3d1-native-guard-receipt.json'
 run(stage/'guard_r3d_native_reopen.py','--permit','ROOT_GRANTED_FLORAL_V268R3D_EXACT_READONLY_REOPEN_ONLY','--revision','r3d1','--species',a.species,'--engine',engine,'--input',native,'--sha256',ns,'--author-receipt-sha256',sha(ar),'--guard-receipt',ag,'--guard-receipt-sha256',sha(ag),'--output',stock,'--state',stock_state)
 sr=stock/'native-reopen-receipt.json';sg=stock_state/'V268R3d-native-reopen-guard.json'
 actual=json.loads(ar.read_text());st=json.loads(sr.read_text())
 assert actual['source_sha256']==st['source_sha256']==m['prepared_source_sha256']
 # Remote native byte identity is not the release criterion. Compare actual
 # independent structural stock measurements, geometry counts and canonical
 # embedded graph against the exact local passed Rhodo author/stock receipts.
 local=closure['actual_local_native_anchor'].get(a.species);comparison=None
 if local:
  la=json.loads((root/local['author_receipt_relative_path']).read_text());ls=json.loads((root/local['stock_receipt_relative_path']).read_text())
  field=('connected_cambial_skin','editable_axes','editable_organs','pioneer_leaf_instances','open_flower_instances','bud_instances','fruit_instances','root_contact_grid_nodes','new_shade_real_blades','new_shade_real_tufts','actual_terminal_spray_leaf_counts','mature_leaf_blade_geometry_instances','stored_axial_graph_text_proof','external_image_count')
  checks={k:actual[k]==la[k]for k in field};assert all(checks.values())
  checks.update(leaf_actor_ids=[x['site']for x in st['actual_fixed_recovery_leaf_sites']]==[x['site']for x in ls['actual_fixed_recovery_leaf_sites']],root_axis_ids=[x['actual_native_root_axis']for x in st['actual_root_terminal_ring_native_grade_rays_f115']]==[x['actual_native_root_axis']for x in ls['actual_root_terminal_ring_native_grade_rays_f115']],welded_ids=st['actual_welded_new_branch_ids']==ls['actual_welded_new_branch_ids'],corolla_member_weight_count=st['actual_corolla_distinct_member_weights']==ls['actual_corolla_distinct_member_weights']);assert all(checks.values())
  comparison=dict(local_reference_native_sha256=local['native_sha256'],exact_structural_checks=checks,remote_bytes_equal_local=ns==local['native_sha256'],remote_byte_equality_required=False)
 optic=None
 if a.young_optic:
  o=output/'young-f115-optic';os=output/'young-f115-optic-state'
  run(stage/'guard_r3d_native_one_optic.py','--permit','ROOT_GRANTED_FLORAL_V268R3D_ACTUAL_ONE_OPTICAL_SHOT_ONLY','--revision','r3d1','--species',a.species,'--shot','young-whole','--frame','115','--input',native,'--sha256',ns,'--author-receipt',ar,'--author-receipt-sha256',sha(ar),'--author-guard',ag,'--author-guard-sha256',sha(ag),'--stock-receipt',sr,'--stock-sha256',sha(sr),'--stock-guard',sg,'--stock-guard-sha256',sha(sg),'--output',o,'--state',os)
  optic=dict(receipt_sha256=sha(o/'complete.json'),png_sha256=sha(o/'frame-0115.png'),local_binary_pixel_identity_required=False,scope='Actual fresh remote native single optical diagnostic only; visual approval pending')
 evidence=dict(scope='Fresh remote independently authored native equivalent from exact ordinary source, not recovery or byte-identical historical local binary. No deploy or app acceptance.',source_commit=a.source_commit,species=a.species,source_sha256=m['prepared_source_sha256'],fresh_source_receipt_sha256=sha(receipt),source_manifest_sha256=sha(manifest),runtime_python=platform.python_version(),native_file=name,native_bytes=native.stat().st_size,native_sha256=ns,actual_native_author_receipt_sha256=sha(ar),actual_native_author_guard_sha256=sha(ag),actual_independent_stock_sha256=sha(sr),actual_independent_stock_guard_sha256=sha(sg),actual_stock_visual_evidence=optic,local_equivalence=comparison)
 (output/'fresh-native-equivalence.json').write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n');print('SEALED FRESH REMOTE NATIVE EQUIVALENCE',sha(output/'fresh-native-equivalence.json'))
if __name__=='__main__':main()
