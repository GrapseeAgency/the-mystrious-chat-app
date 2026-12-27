"""Independent V44 source native stock, inherits full V42+V43 literal
keys/clock/dependency-graph predicates and adds variable-lived true V44
secondary older sheet literal keys, Hook owners and actual visible pose."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
from verify_fresh_replayed_native_source_v43 import load,points,H,sha,saved,smooth,new_static,new_date
from verify_fresh_replayed_native_v65_date_core import date
from verify_fresh_replayed_native_source_v61 import secondary_date,primary_date
def main():
    a=argparse.ArgumentParser();a.add_argument('master',type=Path);a.add_argument('master_sha');a.add_argument('cache',type=Path);a.add_argument('chart',type=Path);a.add_argument('late',type=Path);a.add_argument('peel',type=Path);a.add_argument('fields',type=Path);a.add_argument('clearance',type=Path);a.add_argument('cohorts',type=Path);a.add_argument('secondary',type=Path);a.add_argument('broad',type=Path);a.add_argument('rootflank',type=Path);a.add_argument('relief',type=Path);a.add_argument('separation',type=Path);a.add_argument('materialproof',type=Path);a.add_argument('shell',type=Path);a.add_argument('young',type=Path);a.add_argument('refined',type=Path);a.add_argument('fibres',type=Path);a.add_argument('old_static',type=Path);a.add_argument('mode',choices=('lineage','physical','date'));a.add_argument('receipt',type=Path);a.add_argument('--frame',type=int);a.add_argument('--permit',required=True);u=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert u.permit=='ROOT_COORDINATED_EUC_V65_INDEPENDENT_STOCK_ONLY' and not u.receipt.exists() and sha(u.master)==u.master_sha
    import bpy
    assert bpy.data.filepath==str(u.master.resolve())and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    sys.path.insert(0,str(HERE.parent/'rainbow-eucalyptus/revision-e5/Source'));q,blobs,receipt=load(u.cache,u.chart,u.late,u.peel);S=bpy.context.scene;D=bpy.data
    clear=json.loads((u.clearance/'source-proof.json').read_bytes());cr=(u.clearance/'paired-host-normal-correction.f32').read_bytes();assert clear['actual_candidate_ready'] and clear['actual_new_violation_count']==0 and H(cr)==clear['actual_paired_correction_sha256'] and len(cr)==48*451*12
    assert clear['actual_late_source_receipt_sha256']==receipt['adult_bole_sha256'] and clear['actual_roll_source_receipt_sha256']==receipt['paper_roll_sha256'];receipt['mature_paired_sheet_clearance_gate_sha256']=sha(u.clearance/'source-proof.json')
    c=json.loads((u.cohorts/'source-proof.json').read_bytes());b=(u.cohorts/'new-accepted-peel-source.json').read_bytes();assert c['actual_candidate_ready'] and c['actual_accepted_sheet_count']==14 and H(b)==c['actual_new_source_cache_sha256'];rows=json.loads(b)
    c2=json.loads((u.secondary/'source-proof.json').read_bytes());b2=(u.secondary/'new-accepted-secondary-flake-source.json').read_bytes();assert c2['actual_candidate_ready'] and c2['actual_accepted_sheet_count']>=20 and H(b2)==c2['actual_accepted_geometry_sha256'];rows2=json.loads(b2)
    c3=json.loads((u.broad/'source-proof.json').read_bytes());b3=(u.broad/'new-accepted-broad-primary-lamina-source.json').read_bytes();assert c3['actual_candidate_ready'] and c3['actual_accepted_sheet_count']>=12 and H(b3)==c3['actual_accepted_geometry_sha256'];rows3=json.loads(b3)
    c4=json.loads((u.rootflank/'source-proof.json').read_bytes());root=(u.rootflank/'new-root-tube-crest-target.f32').read_bytes();assert c4['actual_candidate_ready'] and H(root)==c4['actual_source_new_root_target_sha256'] and H(blobs[1])==c4['actual_prior_adult_source_sha256']
    c5=json.loads((u.relief/'source-proof.json').read_bytes());relief=(u.relief/'new-cortex-day-relief-poses.f32').read_bytes();c6=json.loads((u.separation/'source-proof.json').read_bytes());m0=(u.materialproof/'source-proof.json').read_bytes();material=json.loads(m0);assert H(relief)==c5['actual_source_day_relief_sha256']==c6['actual_source_relief_sha256']=='3c3698277120ea2181ff2dcd128c0b8a68e468399da0df96915674805045ab45' and c5['actual_candidate_ready'] and c6['actual_candidate_ready'] and c6['actual_total_aabb_overlap_pairs']==0 and H(m0)=='d7f477f6fbac817570faa848a6fe82008cf4cc532b6b9a3470a60d200ffaad4c' and material['actual_candidate_ready']
    from verify_native_euc_v65_preserved_lineage_and_root import static as lineage
    from verify_native_euc_v65_actual_refined_shell_stock import static as physical,date as shelldate
    yp=json.load(open(u.young/'source-proof.json'));young=(u.young/'young-root-foot-target.f32').read_bytes();assert yp['actual_candidate_ready']and H(young)==yp['actual_target_sha256']
    assert sha(u.old_static)=='cc33f9d03ddfe5a9488d18ff284eb597f3228bfbe2ef010893db76f469adad96'
    if u.mode=='lineage':p=lineage(S,D,u.old_static,u.cache,u.young,u.shell)
    elif u.mode=='physical':p=physical(S,D,u.shell,u.refined,u.fibres)
    else:
        assert u.frame in (43,423);p=date(bpy,S,D,q,blobs,u.frame,root,relief,young);p.update(new_date(bpy,S,D,rows,u.frame));p.update(secondary_date(bpy,S,D,rows2,u.frame));p.update(primary_date(bpy,S,D,rows3,u.frame));p.update(shelldate(bpy,S,D,u.shell,u.refined,u.fibres,q['blueprint'],rows,rows2,rows3))
    p.update(actual_v65_scope=u.mode,actual_candidate_ready=True)
    p.update(actual_native_master_sha256=u.master_sha,actual_source_inputs=receipt,actual_new_source_receipt_sha256=sha(u.cohorts/'source-proof.json'),actual_secondary_source_receipt_sha256=sha(u.secondary/'source-proof.json'),actual_broad_primary_source_receipt_sha256=sha(u.broad/'source-proof.json'),actual_root_flank_source_receipt_sha256=sha(u.rootflank/'source-proof.json'),actual_geometric_cortex_source_receipt_sha256=sha(u.relief/'source-proof.json'),actual_geometric_cortex_separation_sha256=sha(u.separation/'source-proof.json'),actual_cohort_material_source_receipt_sha256=H(m0));u.receipt.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');assert sha(u.master)==u.master_sha;print(json.dumps({k:v for k,v in p.items()if k not in ('actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact','actual_original_and_new_curl_driver_rows','actual_additional_source_native_rows','actual_new_source_clock_and_shape_rows','actual_secondary_native_source_rows','actual_secondary_native_source_clock_rows')},sort_keys=True),flush=True)
if __name__=='__main__':main()
