"""Future exact V24731 local actual author and neutral derivative custody.
No native execution, binary upload/transfer or source writes. All actual
master/source/guard/neutral receipt hashes must be supplied after actual
guarded author success; none are guessed or hard-coded as future results.
"""
import ast,hashlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
AUTHOR_GUARD=ROOT/'floral-v24731-native-author-prep/guard_v24731_author_only.py'
AUTHOR_GUARD_SHA='65262eb19bcff8ff65d1217921bf1260f4ce62b8c40bc174e9771c4982009023'
NATIVE_SHA='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
MAX_RAW=256*1024**2
NAMES={'camellia-japonica':'Camellia-Japonica-Winter-Rose-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend','rhododendron-arboreum':'Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend'}
MODEL={'camellia-japonica':dict(planned=47,nodes=44,omitted=3,legacy=18,ledger='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644',support_keys=7255,juvenile=56,axes=2608,sites=3739,flowers=559,branch_flush=1555,vertices=32184,field=10663,local=255,grass=10918,near=663),
'rhododendron-arboreum':dict(planned=112,nodes=100,omitted=12,legacy=18,ledger='c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda',support_keys=16730,juvenile=135,axes=3446,sites=4618,flowers=524,branch_flush=1623,vertices=34265,field=10702,local=228,grass=10930,near=843)}
for slug,m in MODEL.items():
 rho=slug.startswith('rho');m.update(v245_nodes=64 if rho else 17,v245_keys=10878 if rho else 2935,v245_axes=18 if rho else 14,v245_ledger='6c8468f6c563353a4bc44239b6c8c7d8902125e92a49a13df07f48e4eadcbe6c' if rho else '35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174')
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hexsha(v):return isinstance(v,str)and bool(re.fullmatch('[0-9a-f]{64}',v))
def fileinfo(p):
 return dict(bytes=p.stat().st_size,sha256=sha(p))
def exact_path(p,q):
 need(p.is_absolute()and not p.is_symlink()and not p.parent.is_symlink()and p.resolve(strict=True)==q.resolve(strict=True),'exact local custody path differs')
def pinned_read(p,h,limit):
 need(hexsha(h)and p.is_file()and not p.is_symlink()and 0<p.stat().st_size<limit and sha(p)==h,'actual receipt/source hash differs')
 return json.loads(p.read_bytes())
def source_pins():
 need(AUTHOR_GUARD.is_file()and not AUTHOR_GUARD.is_symlink()and sha(AUTHOR_GUARD)==AUTHOR_GUARD_SHA,'exact V24731 author guard source changed')
 t=ast.parse(AUTHOR_GUARD.read_text())
 x=[ast.literal_eval(a.value)for a in t.body if isinstance(a,ast.Assign)and any(isinstance(y,ast.Name)and y.id=='PINS'for y in a.targets)]
 need(len(x)==1 and len(x[0])==142,'exact native author source closure count differs')
 for n,d in x[0].items():
  p=AUTHOR_GUARD.parent/n;need(p.is_file()and not p.is_symlink()and sha(p)==d,'exact native source closure changed: '+n)
 return x[0]
def actual_author(species,master_sha,author_receipt_sha,author_guard_receipt_sha):
 need(species in MODEL and all(hexsha(v)for v in (master_sha,author_receipt_sha,author_guard_receipt_sha)),'actual future author source/receipt SHA arguments required')
 pin=source_pins();m=MODEL[species];root=ROOT/species
 original=root/'native-v24731-living-cambium-owner-author'/NAMES[species];rp=original.parent/'native-source-receipt.json';gp=original.parent/'guard-receipt.json'
 exact_path(original,original);need(original.is_file()and 0<original.stat().st_size<96*1024**2 and sha(original)==master_sha,'actual V24731 original master hash/size differs')
 r=pinned_read(rp,author_receipt_sha,131072);g=pinned_read(gp,author_guard_receipt_sha,131072);proof=g['guard_proof'];w=proof['guard']
 need(set(x.name for x in original.parent.iterdir())=={original.name,rp.name,gp.name},'actual guarded original exact artifact set changed')
 need(g['species']==species and g['mode']=='author' and g['native_binary_sha256']==NATIVE_SHA and g['source_pins']==pin and g['output_files']=={original.name:{'bytes':original.stat().st_size,'sha256':master_sha},rp.name:{'bytes':rp.stat().st_size,'sha256':author_receipt_sha}} and g['model_expected_same_bundled_interpreter_ledger_sha256']==m['ledger']and g['corrected_source_support_sample_count']==m['support_keys'] and g['author_only_not_independent_native_physical_reopen'] is True and g['local_only']is True and g['remote_readback_verified']is False,'actual original guarded author source/receipt/lineage mismatch')
 need(proof['rc']==0 and 0<proof['seconds']<240 and proof['peak_rss_kib']<2800*1024 and proof['min_host_kib']>=4608*1024 and len(w['cpus'])==len(set(w['cpus']))==2 and w['as_bytes']==6*1024**3 and w['file_bytes']==96*1024**2 and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'actual native author resource/network receipt differs')
 need(r['file']==original.name and r['size_bytes']==original.stat().st_size and r['sha256']==master_sha and r['editable_axes']==m['axes']and r['sites']==m['sites']and r['open_flower_instances']==m['flowers']and r['nonroot_axes_site_and_clock_exact'] and r['connected_cambial_skin']['connected_components']==1 and r['connected_cambial_skin']['boundary_edges']==0,'actual authored original axial/root/flower proof differs')
 need(r['v24_native_juvenile_wood_count']==r['v241_native_surface_support_count']==6 and r['v241_actual_surface_seat_source']and r['v24_same_adult_crown_and_root_source']and r['v24_native_individual_attached_leaf_count']==r['v24_native_individual_fallen_leaf_count']==m['juvenile'],'actual authored original lower juvenile persistence differs')
 need(r['v242_apical_node_ledger_sha256']==m['ledger']and r['v242_legacy_main_leader_display_count']==m['legacy']and r['v242_apical_plan_count']==m['planned']and r['v242_source_actual_control_face_plan_count']==m['nodes']and r['v242_omitted_collar_plan_count']==m['omitted']and r['v242_native_support_object_count']==r['v242_native_attached_leaf_object_count']==r['v242_native_fallen_leaf_object_count']==r['v244_native_corrected_physical_supports']==m['nodes']and r['v244_native_corrected_source_support_samples']==m['support_keys']and .0002999999<=r['v244_minimum_native_support_tissue_inset_m']<=r['v244_maximum_native_support_tissue_inset_m']<=.0007500001,'actual authored corrected physical support topology/clock differs')
 need(r['v2441_bark_metadata_json_scalar_codec']is True and r['v2441_bark_metadata_source_sha256']==pin['../floral-v2441-runtime-metadata-candidate/local_cambial_tissue_codec_v2441.py']and r['v243_existing_branch_flush_site_count']==m['branch_flush']and r['v243_added_leaf_instances']==0 and r['v243_actual_local_cambial_field_vertices']==m['vertices']and r['v243_exact_outer_floor_vertices']==2560 and r['v243_exact_outer_floor_faces']==2048 and r['v243_exact_outer_perimeter_vertices']==512 and r['v243_actual_existing_field_blade_count']==m['field']and r['curved_local_grass_blades']==m['local']and r['v243_actual_existing_grass_population']==m['grass']and r['v243_actual_existing_near_blades_converted']==m['near'],'actual V244.1 authored metadata and earlier physical ground source identity differs')
 for name,d in (('author_v2441_candidate.py','floral-v2441-runtime-metadata-candidate'),('local_cambial_tissue_codec_v2441.py','floral-v2441-runtime-metadata-candidate'),('apical_native_organs_v244.py','floral-v244-integrated-physical-candidate'),('limit_support_track.py','floral-v244-integrated-physical-candidate'),('limit_apical_seats.py','floral-v244-apical-evaluated-skin-source')):
  need(r['source_sha256'][name]==pin['../'+d+'/'+name],'actual authored source code pin differs')
 need(g['exact_v245_branch_source_ledger_sha256']==m['v245_ledger']and g['actual_v245_branch_source_nodes']==m['v245_nodes']and g['actual_v245_branch_support_keys']==m['v245_keys']and g['actual_v245_f180_visible_future_buds']==0,'actual V245 original author guard branch/bud proof differs')
 need(r['v245_chronological_bud_source']is True and r['v245_source_bud_clock_sha256']==pin['../floral-v245-young-branch-anatomy-source/chronological_flower_bud_source.py']and r['v245_branch_node_ledger_sha256']==m['v245_ledger']and r['v245_source_branch_node_count']==r['v245_native_branch_supports']==r['v245_native_branch_attached_leaves']==r['v245_native_branch_fallen_leaves']==m['v245_nodes']and r['v245_native_branch_support_track_samples']==m['v245_keys']and r['v245_source_existing_branch_axes_count']==m['v245_axes']and r['v245_f180_visible_future_buds']==0 and r['v245_exact_old_adult_axial_graph_source_preserved'],'actual V245 authored chronology / genuine branch source mismatch')
 for name in ("chronological_flower_bud_source.py","terminal_branch_leaf_nodes.py","branch_limit_support_tracks.py","native_branch_leaf_nodes.py","author_v245_candidate.py"):
  need(r['source_sha256'][name]==pin['../floral-v245-young-branch-anatomy-source/'+name],'actual V245 new source pin differs')
 rho=species.startswith('rho');seams=14 if rho else 20;buds=142 if rho else 199;pose=0 if rho else 3
 patch=pin['../floral-v246-mature-cambial-union-source/v246-exact-readable-seam-patches.json']
 topology=next(x['source_optimized_topology']for x in json.loads((ROOT/'floral-v246-mature-cambial-union-source/v246-exact-readable-seam-patches.json').read_text())['species']if x['species']==species)
 need(r['v246_actual_optimized_mixed_source_seam_count']==g['actual_v246_exact_mixed_seam_source_count']==seams and r['v246_exact_cambial_union_patch_sha256']==patch and r['connected_cambial_skin']==topology and r['v246_exact_original_metric_wood_point_states_retained'] is False and r['v24731_original_root_and_mature_point_source_exact'],'actual exact existing V246 topology lineage and new real V24731 prior root/mature point identity differs')
 need(r['v246_actual_growing_bud_support_source']and r['v246_actual_dynamic_bud_support_count']==g['actual_v246_exact_growing_bud_support_source_count']==buds and len(r['v246_actual_dynamic_bud_source_sites'])==buds and len(set(r['v246_actual_dynamic_bud_source_sites']))==buds and r['v246_actual_early_apical_display_pose_overlay'] and r['v246_actual_early_pose_overlay_count']==g['actual_v246_exact_early_pose_overlay_count']==pose and r['v246_exact_original_adult_flower_fruit_and_foliage_actors_retained'],'actual V246 native author developmental position/source evidence differs')
 for name in ('sealed_cambial_skin_v246.py','v246-exact-readable-seam-patches.json','physical_apical_emergence_pitch_v246.py','growing_floral_bud_support.py','author_v246_candidate.py'):
  need(r['source_sha256'][name]==pin['../floral-v246-mature-cambial-union-source/'+name],'actual V246 new exact source pin differs')
 # New whole native body shape-byte/true original source owner gates.
 new=ROOT/'floral-v24731-coupled-collar-age-source';bc=json.loads((new/'v24731-exact-bundled-body-owner-contract.json').read_text())['species'][species]
 b=r['v24731_actual_full_native_body_float32_proof'];groups=64 if rho else 60;axis=206 if rho else 122;curves=145 if rho else 65;seats=83 if rho else 79;extra=0 if rho else 5
 need(r['v24731_actual_coupled_living_cambium_source']and r['v24731_exact_original_adult_and_root_point_source_unchanged'] and b['actual_native_all_shape_coord_bytes_equal_exact_source'] and b['actual_native_full_body_shape_frame_count']==g['actual_v24731_full_body_float32_keys_verified']==56 and b['actual_native_control_vertex_count']==m['vertices']and b['actual_native_full_float32_body_key_hashes']==bc['source_full_actual_expected_float32_body_key_sha256']and b['actual_same_bundled_source_contract_sha256']==pin['../floral-v24731-coupled-collar-age-source/v24731-exact-bundled-body-owner-contract.json'],'actual V24731 original exact body float32 source identity differs')
 need(r['v24731_actual_early_pose_overlay']and r['v24731_new_early_pose_overlay_count']==g['actual_v24731_new_early_pose_overlay_count']==extra and r['v24731_actual_native_original_owner_source_ledger_sha256']==bc['source_exact_actual_owner_motion_ledger_sha256']==b['exact_source_owner_motion_ledger_sha256'] and r['v24731_actual_native_owner_group_count']==g['actual_v24731_native_original_owner_group_count']==groups and r['v24731_actual_original_minor_curve_parent_actor_count']==g['actual_v24731_native_original_minor_curves']==curves and r['v24731_actual_original_shoot_parent_actor_count']==g['actual_v24731_native_original_shoot_seats']==seats and r['v24731_actual_original_owner_source_axis_count']==g['actual_v24731_native_original_owner_source_axes']==axis,'actual original native true owner motion/early pose source evidence differs')
 ownername=('rhododendron'if rho else 'camellia')+'-v24731-exact-source-owner-motion-ledger.json'
 for name in ("coupled_collar_age_skin_v24731.py","native_owner_motion_v24731.py","physical_apical_emergence_pitch_v24731.py","body_native_contract_v24731.py","v24731-exact-bundled-body-owner-contract.json","author_v24731_candidate.py",ownername):
  need(r['source_sha256'][name]==pin['../floral-v24731-coupled-collar-age-source/'+name],'actual V24731 new source pin differs')
 return original,r,g
def known_factory_value(species):
 return str(ROOT/species/'native-v24731-living-cambium-owner-author-state'/'home').encode()
def actual_neutral(species,original_sha,author_receipt_sha,author_guard_receipt_sha,src,neutral_sha,metadata_sha):
 original,r,g=actual_author(species,original_sha,author_receipt_sha,author_guard_receipt_sha)
 expect=ROOT/species/'native-v24731-living-cambium-owner-clean'/NAMES[species];exact_path(src,expect)
 need(hexsha(neutral_sha)and src.is_file()and 0<src.stat().st_size<96*1024**2 and sha(src)==neutral_sha,'actual future neutral master hash/size differs')
 rec=src.parent/'metadata-neutralization-receipt.json';m=pinned_read(rec,metadata_sha,16384)
 need(set(x.name for x in src.parent.iterdir())=={src.name,rec.name},'actual neutral source exact set changed')
 need(m['species']==species and m['source_file']==m['derivative_file']==src.name and m['source_sha256']==original_sha and m['source_bytes']==original.stat().st_size and m['derivative_sha256']==neutral_sha and m['derivative_bytes']==src.stat().st_size and m['source_raw_bytes']==m['derivative_raw_bytes']<=MAX_RAW and hexsha(m['source_raw_sha256'])and hexsha(m['derivative_raw_sha256'])and m['raw_equal_outside_exact_value']and m['original_retained']and m['private_path_scan_clear']and m['sdna_structure']=='FileSelectParams'and m['sdna_field']=='char dir[1090]'and m['field_offset']==96 and m['field_size']==1090 and m['cleared_value_bytes']==len(known_factory_value(species))and m['native_reopen_pending']and m['local_only']is True and m['remote_readback_verified']is False and m['original_author_guard_passed']and m['original_author_receipt_sha256']==author_receipt_sha and m['original_author_guard_receipt_sha256']==author_guard_receipt_sha and m['accepted_actual_apical_ledger_sha256']==MODEL[species]['ledger']and m['actual_corrected_source_support_sample_count']==MODEL[species]['support_keys']and m['native_source_guard_sha256']==AUTHOR_GUARD_SHA,'actual exact local neutral metadata custody differs')
 need(m['accepted_actual_v245_branch_ledger_sha256']==MODEL[species]['v245_ledger']and m['actual_v245_branch_support_sample_count']==MODEL[species]['v245_keys']and m['actual_v245_native_f180_future_buds']==0,'actual original V245 novel physical source custody receipt differs')
 need(m['actual_v246_exact_cambial_union_patch_sha256']==r['v246_exact_cambial_union_patch_sha256']and m['actual_v246_mixed_seam_source_count']==r['v246_actual_optimized_mixed_source_seam_count']and m['actual_v246_growing_bud_support_actor_count']==r['v246_actual_dynamic_bud_support_count']and m['actual_v246_early_pose_overlay_count']==r['v246_actual_early_pose_overlay_count'],'actual V246 neutral metadata custody lost source evidence')
 need(m['actual_v24731_body_contract_sha256']==r['v24731_actual_full_native_body_float32_proof']['actual_same_bundled_source_contract_sha256'] and m['actual_v24731_full_float32_body_key_count']==56 and m['actual_v24731_exact_owner_motion_ledger_sha256']==r['v24731_actual_native_original_owner_source_ledger_sha256']and m['actual_v24731_native_owner_group_count']==r['v24731_actual_native_owner_group_count']and m['actual_v24731_extra_pose_count']==r['v24731_new_early_pose_overlay_count'],'actual V24731 neutral metadata exact living body/owner custody differs')
 return original,m
def independent_stream_compare(species,original,neutral,m):
 # Read-only independent raw stream comparison, outside native execution.
 # No whole raw copy, output, opaque transfer or path value disclosure.
 import zstandard as z
 start=int(m['absolute_raw_offset']);expected=known_factory_value(species);end=start+len(expected)
 need(12<start<end<m['source_raw_bytes'] and m['cleared_value_bytes']==len(expected),'actual metadata value boundary')
 def grab(f,n):
  v=bytearray()
  while len(v)<n:
   b=f.read(n-len(v))
   if not b:break
   v.extend(b)
  return bytes(v)
 h1=hashlib.sha256();h2=hashlib.sha256();off=0;seen=0;value=bytearray()
 with original.open('rb')as aa,neutral.open('rb')as bb,z.ZstdDecompressor().stream_reader(aa)as a,z.ZstdDecompressor().stream_reader(bb)as b:
  while True:
   x=grab(a,1024**2);y=grab(b,1024**2);need(len(x)==len(y),'actual original vs neutral raw streams differ in length')
   if not x:break
   if off==0:need(x[:12]==y[:12]==b'BLENDER-v403','actual native raw format')
   h1.update(x);h2.update(y);lo=max(0,start-off);hi=min(len(x),end-off)
   if lo<hi:
    value.extend(x[lo:hi]);need(x[:lo]==y[:lo]and x[hi:]==y[hi:]and not any(y[lo:hi]),'actual raw source differs outside metadata or metadata not neutral');seen+=hi-lo
   else:need(x==y,'actual raw source geometry/data bytes unexpectedly differ')
   off+=len(x);need(off<=MAX_RAW,'actual native raw bound crossed')
 need(off==m['source_raw_bytes']==m['derivative_raw_bytes']and seen==len(expected)and bytes(value)==expected and h1.hexdigest()==m['source_raw_sha256']and h2.hexdigest()==m['derivative_raw_sha256'],'actual independent raw neutralization identity failed')
 return dict(local_independent_raw_byte_equality_outside_exact_ui_value=True,raw_bytes=off,cleared_value_bytes=seen,original_raw_sha256=h1.hexdigest(),neutral_raw_sha256=h2.hexdigest(),remote_readback_verified=False)
