"""Pure exact composition of successful distinct V611 actual native static
domain artifacts, not using original timed-out late output. Supply guard
exit-zero verified exact receipt hashes for all three independent scopes."""
import argparse,hashlib,json
from pathlib import Path
def H(x):return hashlib.sha256(x).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('lineage_sha');p.add_argument('shell_sha');p.add_argument('material_sha');p.add_argument('out',type=Path);p.add_argument('--permit',required=True);a=p.parse_args();assert a.permit=='ROOT_COORDINATED_V611_STATIC_DOMAIN_EXIT_ZERO_COMPOSE_ONLY' and not a.out.exists()
 master=a.root/'eucalyptus-author-v61/fresh-source-native.blend';h=hashlib.file_digest(master.open('rb'),'sha256').hexdigest();assert h=='bb91aa852331a356f2d78c11b53b8c0590ee4e08639518a6b31f18bcce11d8af';old=(a.root/'eucalyptus-stock-static-v49/stock.json').read_bytes();assert H(old)=='f59b759a9d992a3affd0a1414a6118c03418ab1ed05b0dddc441347dd5e18354';old=json.loads(old)
 docs={};merged={};expected={'lineage':a.lineage_sha,'physical-shell':a.shell_sha,'material-clock':a.material_sha}
 for name,want in expected.items():
  d=a.root/f'eucalyptus-v61-static-domain-{name}-v611';f=d/'stock.json';log=d/'native.log';b=f.read_bytes();assert H(b)==want;note=log.read_text();assert f'V611 independently verified actual native domain {name} {want}'in note and 'Traceback (most recent'not in note and 'Error in PyDriver'not in note and 'BPY_driver_exec: restricted'not in note
  q=json.loads(b);assert q['actual_native_master_sha256']==h and q['actual_independent_static_scope']==name and q['actual_independent_static_scope_candidate_ready'];docs[name]=dict(actual_scope_receipt_sha256=want,actual_scope_native_log_sha256=H(log.read_bytes()))
  for k,v in q.items():
   if k in ('actual_independent_static_scope','actual_independent_static_scope_candidate_ready'):continue
   if k in merged:assert merged[k]==v,k
   merged[k]=v
 for k in ['actual_literal_six_bole_key_rows_sha256','actual_literal_nine_geometric_cortex_day_keys_sha256','actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact','actual_additional_source_native_rows','actual_secondary_native_source_rows','actual_broad_primary_native_source_rows','actual_source_inputs','actual_new_source_receipt_sha256','actual_secondary_source_receipt_sha256','actual_broad_primary_source_receipt_sha256','actual_root_flank_source_receipt_sha256','actual_geometric_cortex_source_receipt_sha256','actual_geometric_cortex_separation_sha256','actual_exact_original_and_new_source_image_rows','actual_wood_source_topology_and_26_hooks_exact']:assert merged[k]==old[k],k
 assert merged['actual_v50_palette_source_ramps_exact'] and merged['actual_cohort_material_source_receipt_sha256']=='d7f477f6fbac817570faa848a6fe82008cf4cc532b6b9a3470a60d200ffaad4c' and len(merged['actual_all_15_physical_paper_role_graphs'])==15 and merged['actual_v61_source_literal_host_fields_exact'] and merged['actual_v61_source_clock_intervals_exact'] and merged['actual_v61_closed_source_shell_count']==45 and merged['actual_v61_native_raw_vertices']==10710 and merged['actual_v61_native_raw_faces']==10620 and merged['actual_v61_evaluated_bole_host_sample_nodes']==8 and merged['actual_v611_physical_paper_material_roles_and_opacity_graph_exact'] and merged['actual_v61_source_receipt_sha256']=='43f60a5f871d802fdf92c03c902f7a90c05d558896d8c24c1ba5b91c9757800f'
 merged.update(scope='Actual V61 independent native static domains completed and composed with exact prior V49 source lineage and strictly new V50/V61 native physical checks. Original timed-out late artifact excluded; no optic or date acceptance.',actual_composed_v611_static_domains=docs,actual_all_old_v49_literal_source_geometry_and_packed_images_exact=True,actual_original_timedout_static_excluded=True,actual_candidate_ready=True);a.out.parent.mkdir(mode=0o700);a.out.write_text(json.dumps(merged,sort_keys=True,indent=2)+'\n');print(H(a.out.read_bytes()))
if __name__=='__main__':main()
