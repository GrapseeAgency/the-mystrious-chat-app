"""Consolidated exact readable/local-only dependency inventory for the
two real tree root/upper candidates. Run read-only and print JSON.
No native launch, lane acquire, future output creation, Git write or
binary transport. Existing sources are not rewritten.
"""
from pathlib import Path
import hashlib,json,sys,re
assert len(sys.argv)==2
base=Path(sys.argv[1]);root=base/'structural-realism';low=root/'native-root-safe-trunk-cap-study';up=root/'native-upper-cambium-source-study'
def sha(p):
 assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def rp(p):return p.relative_to(base).as_posix()
pat=re.compile(rb'(?:/(?:workspace|home|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
readable={};local={}
def add(p,expected=None,role='readable source or proof',local_only=False):
 p=Path(p);k=rp(p);d=sha(p);assert expected is None or d==expected,(k,d,expected)
 row=dict(relative_path=k,bytes=p.stat().st_size,sha256=d,role=role)
 if not local_only:
  assert p.suffix in ('.json','.py','.sh','.md','.txt')
  if p.suffix=='.json':
   read(p)
   if pat.search(p.read_bytes()):
    row['role']='exact prior local-only receipt with host path; not included in publication payload'
    local_only=True
 if local_only:
  if k in local:assert d==local[k]['sha256']
  else:local[k]=row
 else:
  if k in readable:assert d==readable[k]['sha256']
  else:readable[k]=row
 return d
def manifest(p,pin):
 assert add(p,pin,'exact existing source manifest')==pin
 q=read(p)
 for r in q['files']:
  x=p.parent/r['path'];assert x.stat().st_size==r['bytes'];add(x,r['sha256'],'current exact manifest member')
manifest(low/'actual-root-crest-and-merge-readable-source-manifest-v4.json','beecb8b30d5573f3ccc07e02d3f6a90ada7a4493ac1c17879b209f0547cfc6e7')
manifest(up/'actual-stagger-v5-exact-source-manifest.json','164cce7cd7c34e7dd94cd23180e747c0badb3cce7c40b519e322a0dbce6a2624')
# Separate modest lower valley probe preserved, not a production input.
manifest(low/'actual-root-aligned-basal-flare-focal-source-manifest.json','29c2bc703bf020c3e52274bf1460431e081fb91bd35aa080b0c1b3b05edbfb5a')
# Existing prior V3/V4 geometry and exact gate source, so all negative
# critical evidence stays reproducible, not just the new PASS.
prior_upper=['upper_cambial_staggered_growth_kernel_v3.py','plan_verify_actual_upper_cambium_stagger_v3.py','upper_cambial_staggered_growth_kernel.py','plan_verify_actual_upper_cambium_stagger_v2.py','upper_cambial_source_geometry_kernel.py','plan_verify_actual_upper_cambium.py','actual_closed_native_wood_topology_census.py','actual_trunk_organ_visibility_gate_census.py','actual_upper_cambial_support_and_proximal_taper_focal.py','jacaranda-v33-f362-stagger-v2-failed-source-proof.json','persian-v42-f425-stagger-v2-failed-source-proof.json','jacaranda-v33-f401-cambium-first-ramp-failed-source-proof.json','persian-v42-f401-cambium-first-ramp-failed-source-proof.json','jacaranda-v33-cambium-stagger-v3-actual-source-landmark-proof.json','persian-v42-cambium-stagger-v3-actual-source-landmark-proof.json']
for p in prior_upper:add(up/p,role='prior source and negative/landmark proof retained')
# The exact immediate upper V5 and root V2 geometry/topology gates.
for p,d in [('native_changed_triangle_collision_kernel.py','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'),('jacaranda-v33-actual-all-wood-topology.json','7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7'),('persian-v42-actual-all-wood-topology.json','9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b'),('jacaranda-v33-actual-trunk-organ-gate-census.json','c4793862a452ecdad252c52944fb05b4e42fcc30a76c26adfe5a578c34b5f318'),('persian-v42-actual-trunk-organ-gate-census.json','91088187fb2b2afb6ba9851d1de790dc753c78eca9681314d530711d035c2187')]:add(up/p,d,'exact native-derived source dependency')
for rel,d in [
('persian-v42-bare-union-source-audit/actual_bare_primary_union_shell_audit.py','eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'),
('persian-v42-bare-union-source-audit/verify_primary_cap_seating_all_integer_interstage.py','a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8'),
('persian-v42-trunk-foot-cap-source-study/conservative_trunk_foot_cap_source_bulk_candidate.py','6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'),
('actual-root-lateral-source-audit/actual_root_collar_and_lateral_structure_audit.py','6799c2df5dcbd0d9492513deaf29c1dc5d5765a205e08026a6bc715c2904eed3'),
('jacaranda-v33-opaque-continued-bed-study/audit_actual_bed_and_camera_rays.py','72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c'),
('jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py','1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'),
('jacaranda-v33-opaque-continued-bed-study/author_jac_v33_opaque_continued_bed_study_rna_v2.py','05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b'),
('jacaranda-v32-first-real-crop/verify_jac_v32_independent_stock.py','ef5d0910cfeca8982cf84284ac745290a3d12361d64c8163d80138d2d5105453'),
('jacaranda-v33-opaque-bed-actual-readback/verify_actual_jac_opaque_bed_stock.py','8f561849a9b86e2237310c6999b867d43959de07ede51d9c31f93b7cdeb4a86f'),
('jacaranda-v33-opaque-continued-bed-study/jacaranda-v33-actual-opaque-bed-candidate-proof.json','b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4'),
('jacaranda-v33-opaque-continued-bed-study/persian-v42-actual-bed-and-camera-limit-proof.json','a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad'),
('jacaranda-v33-trunk-foot-cap-source-study/jacaranda-v33-trunk-foot-cap-actual-root-safe-proof.json','6d06c859beeb40767707b8232be375e6bc92ac951a2ae60c7d4074386ae5015f'),
('persian-v42-trunk-foot-cap-source-study/persian-v42-trunk-foot-cap-bulk-feasibility-not-passed.json','5d52654b5488345defd0e1409e6b07135292ecb72b54db3c354b33cefe45ed23'),
('persian-v42-trunk-foot-cap-source-study/persian-v42-trunk-foot-cap-actual-root-safe-corrected-interval-proof.json','bfc0e48ff8bb2e0c1c4201c78eec4d6b72c49653e64868736906643f728a2973'),
('native-root-safe-trunk-cap-study/jacaranda-v33-root-safe-trunk-cap-readable-patch.json','4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c'),
('native-root-safe-trunk-cap-study/persian-v42-root-safe-trunk-cap-readable-patch.json','36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666'),
('native-root-safe-trunk-cap-study/author_native_root_safe_trunk_foot_cap.py','9d68099d6bfb012811df832c29264f3824b3dbf9aca2c4324b538bbfd357cd73'),
('actual-root-lateral-source-audit/jacaranda-v33-f474-actual-root-lateral-proof.json',None),
('actual-root-lateral-source-audit/persian-v42-f738-actual-root-lateral-proof.json',None)]:
 add(root/rel,d,'exact existing source/ground/contact dependency')
add(base/'neutral_factory_ui.py','61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d','exact prior SDNA helper')
add(base/'no_network_official_blender_432_exec.py','63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd','unchanged official native no-network resource guard')
species={
'jac':dict(original='cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient',M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f',I='e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85',archive='jacaranda-v3-offline-precompute-attempt1',R='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',transform='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz',T='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b',parent='cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2/cerrado-jacaranda-native-v33-opaque-continued-bed-study',NM='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f',NA='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf',stock='cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2/independent-stock-opaque-bed-attempt1/native-opaque-bed-reopen.json',S='1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60',date=474,axes=802,keys=31427,organs=9092),
'silk':dict(original='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence',M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',I='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4',archive='persian-v4-offline-precompute-attempt1',R='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',transform='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz',T='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486',parent='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence',NM='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',NA='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',stock='structural-realism/persian-v42-supported-emergence/actual-four-phase-native-audit.json',S='a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4',date=738,axes=576,keys=22731,organs=4607)}
for slug,q in species.items():
 stem=base/q['original'];p=stem.parent;parent=base/q['parent']
 add(stem.with_suffix('.blend'),q['M'],'exact original native master, local-only',True)
 add(stem.with_suffix('.author.json'),q['A'],'exact native source author receipt')
 add(p/'neutral-factory-ui-identity-proof.json',q['I'],'exact local-neutral native identity')
 add(root/'persian-jacaranda-reviewed-v4-v3'/q['archive']/'corrected-native-ring-arrays.npz',q['R'],'exact existing native ring archive, local-only',True)
 add(root/q['transform'],q['T'],'exact existing native owner transform archive, local-only',True)
 add(parent.with_suffix('.blend'),q['NM'],'exact actual native author parent, local-only',True)
 add(parent.with_suffix('.author.json'),q['NA'],'exact actual native parent author receipt')
 add(base/q['stock'],q['S'],'actual parent stock proof before this author')
 if slug=='jac':
  add(p/'independent-stock-v33-leaf-wood-attempt1/native-v33-leaf-wood-reopen.json','e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e','actual previous full native wood and leaf receipt')
  add(p/'actual-matched-fixed-profile-first-decline-attempt1/actual-matched-fixed-profile-plan.json','f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981','exact previous optical camera plan')
  r=p/'native-shared-match-v33-first-decline-f0474-attempt1/frames'
  add(r/'v33-first-decline-f0474-source-geometry.json','13a41cf554db126f2afe303d4c9cd22bf99995946dfc112f5a9df5d21f9080c3','old actual native optics geometry proof')
  add(r/'v33-first-decline-f0474.png','1f2f5674fc4efbb157194f5a93b8d8fa90c211cabf57ba8c26b2388bebe1d43a','old actual raw native optics PNG, local-only metadata',True)
 else:
  for ph,d in [('keys','7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2'),('young','e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715'),('emergence','49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627'),('season','2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')]:
   add(p/('independent-stock-v42-'+ph+'-attempt1')/('native-v42-'+ph+'-reopen.json'),d,'actual original V42 independent stock phase')
  a=read(stem.with_suffix('.author.json'))
  add(root/'persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-receipt.json',a['supported_juvenile_emergence_revision']['exact_pure_precompute_receipt_sha256'],'actual exact prior native owner transform plan')
# The official binary and Python executable are runtime dependencies,
# not content uploads. No attempt to copy or bundle them.
runtime=[dict(role='managed stock Blender executable, prior native guard exact',relative_shared_path='magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender',sha256='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'),dict(role='managed pinned pure Python runtime, exact existing guard',runtime_path_label='codex-primary-runtime python3.12 executable',sha256='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796')]
b=base.parent/runtime[0]['relative_shared_path'];assert sha(b)==runtime[0]['sha256'];runtime[0]['bytes']=b.stat().st_size
p=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12');assert sha(p)==runtime[1]['sha256'];runtime[1]['bytes']=p.stat().st_size
roots=[(221,283),(284,346),(347,409),(410,472),(473,535),(536,598),(599,661),(662,724),(725,787),(788,840)]
upp=[(339,401),(402,464),(465,527),(528,590),(591,653),(654,716),(717,779),(780,840)]
assert [f for a,b in roots for f in range(a,b+1)]==list(range(221,841))
assert [f for a,b in upp for f in range(a,b+1)]==list(range(339,841))
pending=[]
for slug,q in species.items():
 for variant,folder,ranges,stem,cmd in [('root_v2',low,roots,'root-crest-v2-'+slug+'-integer-',rp(low/'run_root_crest_relief_v2_pure_chunk_guarded.sh')+' '+slug),('upper_v5',up,upp,'stagger-v5-'+slug+'-integer-',rp(up/'run_upper_cambium_stagger_v5_pure_guarded.sh')+' '+slug+' chunk')]:
  for a,b in ranges:
   x=folder/(stem+f'{a}-{b}-attempt1')/'actual-source-proof.json'
   row=dict(species=slug,gate=variant,source_dates_inclusive=[a,b],exact_expected_receipt_relative_path=rp(x),single_root_guard_invocation='bash '+cmd+f' {a} {b}',actual_receipt_exists=x.is_file())
   if x.is_file():
    r=read(x);row.update(actual_sha256=sha(x),actual_failure_count=r['actual_failure_count'],actual_pure_slice_passed=r['actual_all_integer_root_crest_source_checks_passed'if variant=='root_v2'else'actual_all_integer_source_checks_passed'])
   pending.append(row)
 parent=(base/q['parent']).parent
 original_macro=parent/'native-original-root-crest-macro-attempt1'
 q['native_original_fixed_root_macro_output']=rp(original_macro)
 q['actual_original_macro_receipt_exists']=(original_macro/'frames'/(slug+'-original-root-crest-macro.json')).is_file()
 q['original_macro_command']='bash '+rp(low/'render_actual_original_root_crest_macro_guarded_slot.sh')+' '+slug
 q['future_complete_source_receipt_path_root']=rp(low/'verified-root-crest-source-input'/(slug+'-root-full-integer-proof.json'))
 q['future_complete_source_receipt_path_combined']=rp(low/'verified-root-crest-source-input'/(slug+'-combined-full-integer-proof.json'))
 q['future_root_author_cmd_template']='bash '+rp(low/'author_native_root_crest_and_optional_upper_cambium_guarded_slot.sh')+' '+slug+' '+q['S']+' <root|combined> <actual_complete_integer_receipt_sha256>'
 q['future_stock_reopen_cmd_template']='bash '+rp(low/'reopen_native_root_crest_and_optional_upper_guarded_slot.sh')+' '+slug+' <root|combined> <actual_master_sha256> <actual_author_sha256> <actual_complete_integer_receipt_sha256>'
 q['future_candidate_macro_cmd_template']='bash '+rp(low/'render_actual_candidate_root_crest_macro_guarded_slot.sh')+' '+slug+' <root|combined> <actual_master_sha256> <actual_author_sha256> <actual_stock_sha256> <actual_baseline_render_receipt_sha256> <actual_baseline_geometry_sha256>'
res=dict(scope='Exact real two-species root/upper full-input closure only. Current actual complete candidate collision/contact gates still pending if receipts absent. Root owns all shared lane execution, native write and Git main. No opaque transport, original source changes, new native scene or artistic acceptance. Separate radial-valley probe is retained negative/limited diagnostic and not author input.',provisional_jacaranda_taxon='Jacaranda cuspidifolia Mart. provisional study, no species-certification claim',existing_readable_payload_paths=sorted(readable.values(),key=lambda r:r['relative_path']),existing_local_only_exact_inputs=sorted(local.values(),key=lambda r:r['relative_path']),existing_exact_runtime_dependencies=runtime,species_exact_parent_and_future_gate=species,required_next_pure_root_and_upper_integer_slots=pending,actual_slot_receipts_present=sum(x['actual_receipt_exists']for x in pending),actual_required_pure_slot_count=len(pending),strict_scope='Each unchanged guarded single CPU pure slot; stop on first guard/geometry failure; no automatic chain/retry. Actual all relevant collision and contact receipts required before corresponding native author. Original fixed native macro and strict RGB need actual successful root-owned slots; candidate native stock and macro remain future. All source proofs are integer/reference geometry, not photorealism or complete subframe support.')
print(json.dumps(res,ensure_ascii=False,sort_keys=True,indent=2))
