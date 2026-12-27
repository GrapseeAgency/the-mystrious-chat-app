"""Direct editable source patch on actual verified V61 native master.
Genuine low juvenile root and distinct older paper shape/metric fibres;
their age ranges are disjoint. Author only; no render."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','prior_static','prior_date','prior_optic','root','source','refined','fibres','out')];a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_EUC_V65_NEW_DIRECT_SOURCE_PATCH_ONLY'and not q.out.exists()
    import bpy
    assert not bpy.context.preferences.filepaths.use_scripts_auto_execute and bpy.data.filepath==str(q.master.resolve())
    mh='bb91aa852331a356f2d78c11b53b8c0590ee4e08639518a6b31f18bcce11d8af';assert H(q.master)==mh and H(q.prior_static)=='cc33f9d03ddfe5a9488d18ff284eb597f3228bfbe2ef010893db76f469adad96' and H(q.prior_date)=='7fd9ae1f1cd6ab0a12b5418a7ef6bc12fd1d32bab17f3b129a72f73eacf41e1a' and H(q.prior_optic)=='cd1263c23177841e9a49e88cb539ac5631219b0088b338c17df36a19c70d340f'
    st=json.load(open(q.prior_static));dt=json.load(open(q.prior_date));op=json.load(open(q.prior_optic));assert st['actual_candidate_ready'] and st['actual_original_timedout_static_excluded'] and st['actual_native_master_sha256']==dt['actual_native_master_sha256']==op['actual_native_master_sha256']==mh and dt['actual_frame']==423 and op['actual_frame']==423 and op['actual_v61_native_visible_clock_conflict_count']==0
    from native_install_v62_young_root_foot import install_young_root_foot,points
    from native_install_v631_v641_exact_inset_cortex_and_metric_fibres import install_refined_paper
    S=bpy.context.scene;D=bpy.data;C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));trunk=D.objects['Wood continuous bole · shared annual rings'];old=[hashlib.sha256(points(k)).hexdigest()for k in trunk.data.shape_keys.key_blocks];assert old==st['actual_literal_six_bole_key_rows_sha256']+st['actual_literal_nine_geometric_cortex_day_keys_sha256']
    r=install_young_root_foot(bpy,S,D,C,q.root);print('V65 exact young root source applied',flush=True)
    f=install_refined_paper(bpy,S,D,C,q.source,q.refined,q.fibres);print('V65 exact older shell source applied',flush=True)
    assert [hashlib.sha256(points(k)).hexdigest()for k in trunk.data.shape_keys.key_blocks[:15]]==old
    S.name='Rainbow Eucalyptus | V65 natural young root and truly torn old paper source';S.frame_set(43);bpy.context.view_layer.update()
    receipt={'actual_previous_v61_native_master_sha256':mh,'actual_previous_v611_static_sha256':H(q.prior_static),'actual_previous_v61_date423_sha256':H(q.prior_date),'actual_previous_v611_optic_receipt_sha256':H(q.prior_optic),'actual_young_root_source_native_receipt':r,'actual_older_paper_source_native_receipt':f,'actual_prior_all_fifteen_bole_keys_preserved':True,'actual_native_candidate_only':True}
    D.texts.new('V65 exact previous native lineage and real physical source custody').write(json.dumps(receipt,sort_keys=True));bpy.ops.wm.save_as_mainfile(filepath=str(q.out.resolve()),compress=True,check_existing=False);assert H(q.master)==mh
    receipt.update(actual_new_native_master_sha256=H(q.out),actual_new_native_master_bytes=q.out.stat().st_size);print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':main()
