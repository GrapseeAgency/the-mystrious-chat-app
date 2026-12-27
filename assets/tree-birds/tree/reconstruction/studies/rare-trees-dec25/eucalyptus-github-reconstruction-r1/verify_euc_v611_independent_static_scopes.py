"""Distinct actual V61 static domains independently useful after timed-out
combined invocation. No render/save, never accepts timed-out late receipt."""
import argparse,sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE.parent/'rainbow-eucalyptus/revision-e5/Source'))
from verify_fresh_replayed_native_source_v61 import load,new_static,secondary_static,primary_static,H,sha
from verify_euc_v611_static_lineage_and_material_domains import old_geometry,material_domain
from verify_native_v611_actual_host_bound_cortex_cached import static as shellstatic
def main():
 p=argparse.ArgumentParser();p.add_argument('master',type=Path);p.add_argument('master_sha');[p.add_argument(x,type=Path)for x in ('cache','chart','late','peel','fields','clearance','cohorts','secondary','broad','rootflank','relief','separation','materialproof','shell')];p.add_argument('scope',choices=('lineage','physical-shell','material-clock'));p.add_argument('receipt',type=Path);p.add_argument('--permit',required=True);u=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert u.permit=='ROOT_COORDINATED_V611_DISTINCT_STATIC_DOMAIN_STOCK_ONLY'and not u.receipt.exists() and sha(u.master)==u.master_sha=='bb91aa852331a356f2d78c11b53b8c0590ee4e08639518a6b31f18bcce11d8af'
 import bpy
 assert bpy.data.filepath==str(u.master.resolve())and not bpy.context.preferences.filepaths.use_scripts_auto_execute;S=bpy.context.scene;D=bpy.data;print('V611 actual native opened independent domain',u.scope,flush=True)
 if u.scope=='lineage':
  q,blobs,receipt=load(u.cache,u.chart,u.late,u.peel)
  clear=json.loads((u.clearance/'source-proof.json').read_bytes());cr=(u.clearance/'paired-host-normal-correction.f32').read_bytes();assert clear['actual_candidate_ready'] and clear['actual_new_violation_count']==0 and H(cr)==clear['actual_paired_correction_sha256'] and len(cr)==48*451*12
  assert clear['actual_late_source_receipt_sha256']==receipt['adult_bole_sha256'] and clear['actual_roll_source_receipt_sha256']==receipt['paper_roll_sha256'];receipt['mature_paired_sheet_clearance_gate_sha256']=sha(u.clearance/'source-proof.json')
  c=json.loads((u.cohorts/'source-proof.json').read_bytes());b=(u.cohorts/'new-accepted-peel-source.json').read_bytes();assert c['actual_candidate_ready'] and c['actual_accepted_sheet_count']==14 and H(b)==c['actual_new_source_cache_sha256'];rows=json.loads(b)
  c2=json.loads((u.secondary/'source-proof.json').read_bytes());b2=(u.secondary/'new-accepted-secondary-flake-source.json').read_bytes();assert c2['actual_candidate_ready'] and c2['actual_accepted_sheet_count']>=20 and H(b2)==c2['actual_accepted_geometry_sha256'];rows2=json.loads(b2)
  c3=json.loads((u.broad/'source-proof.json').read_bytes());b3=(u.broad/'new-accepted-broad-primary-lamina-source.json').read_bytes();assert c3['actual_candidate_ready'] and c3['actual_accepted_sheet_count']>=12 and H(b3)==c3['actual_accepted_geometry_sha256'];rows3=json.loads(b3)
  c4=json.loads((u.rootflank/'source-proof.json').read_bytes());root=(u.rootflank/'new-root-tube-crest-target.f32').read_bytes();assert c4['actual_candidate_ready'] and H(root)==c4['actual_source_new_root_target_sha256'] and H(blobs[1])==c4['actual_prior_adult_source_sha256']
  c5=json.loads((u.relief/'source-proof.json').read_bytes());relief=(u.relief/'new-cortex-day-relief-poses.f32').read_bytes();c6=json.loads((u.separation/'source-proof.json').read_bytes());assert H(relief)==c5['actual_source_day_relief_sha256']==c6['actual_source_relief_sha256']=='3c3698277120ea2181ff2dcd128c0b8a68e468399da0df96915674805045ab45' and c5['actual_candidate_ready'] and c6['actual_candidate_ready'] and c6['actual_total_aabb_overlap_pairs']==0
  q0=old_geometry(bpy,S,D,q,blobs,u,root,relief);print('V611 exact old six bole+9 cortex+48 paper source rows verified',flush=True);q0['actual_additional_source_native_rows']=new_static(bpy,D,rows);q0['actual_secondary_native_source_rows']=secondary_static(bpy,D,rows2);q0['actual_broad_primary_native_source_rows']=primary_static(bpy,D,rows3)
  q0.update(actual_source_inputs=receipt,actual_new_source_receipt_sha256=sha(u.cohorts/'source-proof.json'),actual_secondary_source_receipt_sha256=sha(u.secondary/'source-proof.json'),actual_broad_primary_source_receipt_sha256=sha(u.broad/'source-proof.json'),actual_root_flank_source_receipt_sha256=sha(u.rootflank/'source-proof.json'),actual_geometric_cortex_source_receipt_sha256=sha(u.relief/'source-proof.json'),actual_geometric_cortex_separation_sha256=sha(u.separation/'source-proof.json'))
 elif u.scope=='physical-shell':
  p0=(u.shell/'source-proof.json').read_bytes();assert H(p0)=='43f60a5f871d802fdf92c03c902f7a90c05d558896d8c24c1ba5b91c9757800f';q0=shellstatic(S,D,u.shell);q0['actual_v61_source_receipt_sha256']=H(p0)
 else:
  b=(u.materialproof/'source-proof.json').read_bytes();M=json.loads(b);assert H(b)=='d7f477f6fbac817570faa848a6fe82008cf4cc532b6b9a3470a60d200ffaad4c'and M['actual_candidate_ready'];q0=material_domain(bpy,S,D,u,M);q0['actual_cohort_material_source_receipt_sha256']=H(b)
 q0.update(actual_native_master_sha256=u.master_sha,actual_independent_static_scope=u.scope,actual_independent_static_scope_candidate_ready=True);u.receipt.write_text(json.dumps(q0,sort_keys=True,indent=2)+'\n');assert sha(u.master)==u.master_sha;print('V611 independently verified actual native domain',u.scope,sha(u.receipt),flush=True)
if __name__=='__main__':main()
