"""Provisional Jacaranda V3.3 efficient exact offline neutral-native identity proof.

Only the already pinned pure SDNA helper definitions are evaluated.
Inspect mode reads only. Materialize mode creates a fresh byte-for-byte
independent copy of the source and exact author receipt; never changes the
original or any decoded data. No Blender execution or network access.
"""
from pathlib import Path
import ast,hashlib,json,math,os,re,shutil,struct,sys
import zstandard as z
W=Path(__file__).resolve().parent;B=W.parent.parent
P=B/'cerrado-jacaranda-study'
src=P/'v33-supported-gradual-decline-efficient-author-attempt2/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend'
author=src.with_suffix('.author.json')
dest=P/'v33-supported-gradual-decline-efficient-clean-native-source'
helper=B/'neutral_factory_ui.py'
MASTER='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369'
AUTHOR='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f'
RAW='534a6e8ec9ddc91bb369f4ae19218e061ab15bafdf1823cb4a5cedffbf63dea1'
DNA='26245ba53e256375178f5cd806cdcfdbed9a3b1d40e3a5f7f525afefd6eeceaa'
FIELD='69863f92c97b81c25611418b62f7acf019f2624aa06189ffa6f12b54591f7850'
assert len(sys.argv)==2 and sys.argv[1]in ('--inspect-only','--materialize')
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)==MASTER and src.stat().st_size==79377437
assert sha(author)==AUTHOR and author.stat().st_size==1814434
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
PAT=re.compile(rb'(?:/(?:workspace|home|tmp|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
author_bytes=author.read_bytes();assert not PAT.search(author_bytes)
a=json.loads(author_bytes);assert a['sha256']==MASTER and a['nbytes']==79377437 and a['master']==src.name
assert a['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in a['status']
rev=a['supported_juvenile_emergence_revision']
assert rev['revision']=='V3.1 Provisional Jacaranda supported juvenile emergence and dependency-graph-correct native audit'
assert rev['exact_prior_v3_master_sha256']=='ffccd2e16132754516d596684e26619b93ca3931b4434980eb7c567f0c10255f'
assert rev['exact_prior_v3_author_sha256']=='965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220'
assert rev['exact_prior_v3_keys_reopen_sha256']=='a74fe73854e3dbe470a8a0e1bdf0d6930a952d50b08dcb09a3fbd72d935d93e6'
assert rev['exact_pure_precompute_receipt_sha256']=='35bb3618ff67414ee7f360b8ef86c33091c00d2e18e4c8d7bcc401a98e860d7b'
assert rev['exact_transform_archive_sha256']=='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'
assert rev['all_existing_native_absolute_wood_key_payloads_byte_identical_count']==31427 and rev['actual_organ_native_parent_bindings']==9092
assert rev['actual_adult_matrix_rows_matched']==rev['actual_adult_float32_exact_matrix_rows']==29682
assert rev['maximum_actual_adult_world_matrix_difference']==rev['maximum_actual_adult_visible_depsgraph_matrix_difference']==rev['maximum_actual_adult_forced_hidden_depsgraph_matrix_difference']==0.
assert rev['original_all_organ_local_meshes_and_nonvisibility_actions_preserved'] and rev['all_existing_scene_object_names_preserved']
crop=a['first_displayed_reproductive_crop_revision']
assert crop['exact_supported_predecessor_master_sha256']=='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb'
assert crop['exact_supported_predecessor_author_sha256']=='f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e'
assert crop['exact_supported_predecessor_neutral_proof_sha256']=='3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb'
assert crop['actual_native_capsule_pairs']==160 and crop['original_prior_unshown_dry_crop_actors_zeroed']==118
assert crop['direct_bearing_axis_has_real_prior_flower_count']==157 and len(crop['actual_nearest_flowering_ancestor_only_sites'])==3
assert crop['actual_later_native_world_matrix_max_difference']==0.
assert all(crop[k] for k in ('all_existing_green_actor_actions_and_meshes_unchanged','all_existing_later_dry_runs_exact','all_native_flower_actor_actions_meshes_and_parents_unchanged','all_existing_scene_actor_names_and_parent_bindings_preserved','old_source_camera_and_clock_unchanged'))
new=a['gradual_dry_leaf_decline_revision']
assert new['exact_supported_first_life_predecessor_master_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert new['exact_supported_first_life_predecessor_author_sha256']=='5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b'
assert new['exact_neutral_identity_sha256']=='3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658'
assert new['exact_actual_v32_leaf_wood_stock_sha256']=='cd0df2c940ade0633dda5f7792d4edbf5a86349a95d0d5da6f776f63ec388cc6'
assert new['exact_actual_v32_crop_stock_sha256']=='4a86fb0b1866e85d19eea55b2ccbb54216043e4c3a64a253a2ce03327387144e'
assert new['exact_actual_v31_v32_source_comparison_sha256']=='3a28609bf75d76db4e612e9d659b2786311834cc45dcb1d2288f3b84bf368d0e'
assert new['exact_actual_parent_aware_forecast_sha256']=='f9b73e3c1ec4d48ad12d08fa598b48419ccaea02c6f5a6fd8017cf095a21584d'
assert new['actual_owner_aware_forecast_counts_and_dates_reproduced_from_native_written_knots'] and new['all_source_wood_and_leaf_owner_gates_and_outside_window_aggregate_dates_exact']
assert new['existing_actual_leaf_actor_count']==6128 and new['actual_native_local_scale_and_rotation_source_knots_preserved_outside_dry_windows']==281888 and new['new_sparse_individual_leaf_dates']==179297 and new['actual_modified_leaf_visibility_gate_count']==5033
eff=new['native_curve_write_efficiency_proof']
assert eff['fcurves_retained_and_updated_in_place']==46834 and eff['new_native_keyframe_points']==1075782
assert eff['full_actual_native_written_point_value_checks']==eff['actual_native_written_interpolation_checks']==3138422
assert eff['bulk_rna_interpolation_enum_read'] and eff['bulk_rna_interpolation_enum_write'] and eff['all_updated_original_native_fcurve_identity_and_settings_preserved']
assert eff['separate_fresh_native_compressed_save_under_original_512MiB_file_cap']
# The pinned helper also contains a historic top-level author loop; do not
# import or execute it. Only these seven pure read-only definitions are used.
names={'sha','blocks','dnabytes','sdna','seek_unpack','textpath','audit_paths'}
sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
assert {n.name for n in sel}==names and len(sel)==7
env=dict(hashlib=hashlib,struct=struct,re=re,math=math,z=z,PAT=PAT)
exec(compile(ast.Module(body=sel,type_ignores=[]),'pure-pinned-sdna-helper','exec'),env)
raw,ch=env['seek_unpack'](src.read_bytes());bs=env['blocks'](raw)
dna=env['dnabytes'](raw,bs);types=env['sdna'](dna);rawhash=env['sha'](raw)
assert len(raw)==539540789 and len(ch)==270 and len(bs)==523216
assert rawhash==RAW and env['sha'](dna)==DNA
scene=next(t for t in types if t['type']=='Scene');ren=next(t for t in types if t['type']=='RenderData')
assert scene['sum']==scene['sdna_size'] and ren['sum']==ren['sdna_size']
pic_relative=scene['fields']['r']['offset']+ren['fields']['pic[1024]']['offset'];assert pic_relative==1028
paths=env['audit_paths'](raw,bs,types);assert paths==[dict(path='/tmp/',type='Scene',block_relative=pic_relative)]
browser=next(v for v in types if v['type']=='FileSelectParams');assert browser['sdna_size']==browser['sum']==2088
assert browser['fields']['dir[1090]']==dict(offset=96,bytes=1090,ctype='char')
x=[v for v in bs if v['index']==browser['index']];assert len(x)==1 and x[0]['count']==1 and x[0]['length']==2088
off=x[0]['off']+96;assert off==171624
field=bytes(raw[off:off+1090]);assert field==b'//'+bytes(1088) and env['sha'](field)==FIELD
# An exact copy is the clean derivative; no recompression, field patch or
# author receipt rewrite. Native author already contains neutral browser data.
q=dict(derivation='Identity handoff: native author already preserved neutral browser data. No raw patch or recompression necessary.',
 original_exact_authored_master_sha256=MASTER,clean_master_sha256=MASTER,
 clean_master_bytes=79377437,author_receipt_sha256=AUTHOR,author_receipt_bytes=1814434,
 decoded_raw_sha256=RAW,decoded_raw_bytes=539540789,exact_SDna_sha256=DNA,native_BHead_records=523216,all_compression_frames_byte_identical=270,
 pinned_SDna_field='FileSelectParams.dir[1090]',browser_field_sha256=FIELD,neutral_browser_value='//',browser_field_uncompressed_offset=171624,
 actual_private_browser_path_count=0,actual_private_author_receipt_path_pattern_count=0,neutral_generic_render_output_default_retained='/tmp/',
 matching_source_and_clean_bytes=True,matching_source_and_clean_author_receipts=True,unchanged_original=True,
 source_authored_but_not_stock_reopened_or_visually_reviewed=True,
 clean_materialization='Fresh independent exact byte copies, no hard links; no source rewrite or art change.',
 species_scope='Provisional Jacaranda cuspidifolia reference interpretation only; actual photographed accession not certified.')
body=(json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
assert len(body)==1634 and hashlib.sha256(body).hexdigest()=='e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85'

print('PROVISIONAL JAC V3.3 EFFICIENT EXPECTED NEUTRAL EXACT IDENTITY PROOF',len(body),hashlib.sha256(body).hexdigest(),flush=True)
if sys.argv[1]=='--materialize':
 assert P.is_dir()and not P.is_symlink()
 assert not dest.exists()and not dest.is_symlink()
 assert shutil.disk_usage(P).free>=536870912
 dest.mkdir(mode=0o700)
 for original,expected in ((src,MASTER),(author,AUTHOR)):
  target=dest/original.name
  with original.open('rb')as source,target.open('xb')as output:
   shutil.copyfileobj(source,output,length=1024**2);output.flush();os.fsync(output.fileno())
  assert not target.is_symlink()and sha(target)==sha(original)==expected
  assert target.stat().st_size==original.stat().st_size and not os.path.samestat(target.stat(),original.stat())
 proof=dest/'neutral-factory-ui-identity-proof.json'
 with proof.open('xb')as f:f.write(body);f.flush();os.fsync(f.fileno())
 assert sha(proof)==hashlib.sha256(body).hexdigest()
 print('EXACT CLEAN NATIVE MASTER',src.name,MASTER,src.stat().st_size,flush=True)
 print('EXACT CLEAN AUTHOR',author.name,AUTHOR,author.stat().st_size,flush=True)
assert sha(src)==MASTER and sha(author)==AUTHOR
print(body.decode('utf-8'),end='')
