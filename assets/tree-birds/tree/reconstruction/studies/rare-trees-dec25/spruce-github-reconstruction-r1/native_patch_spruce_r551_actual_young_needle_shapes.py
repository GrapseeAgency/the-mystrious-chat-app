"""Distinct direct physical young needle variation patch on actual R54
native master, after exact actual stock. No render, only author."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','static','date','source','packed_needle_proof','out')];a.add_argument('static_sha');a.add_argument('date_sha');a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_SPRUCE_R551_DIRECT_NATIVE_PATCH_ONLY'and not q.out.exists()
    import bpy
    mh='52cc02874ba546351337dfc3567746f6701c71ff2915363e141987d3e1567465';assert H(q.master)==mh and H(q.static)==q.static_sha and H(q.date)==q.date_sha and bpy.data.filepath==str(q.master.resolve()) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    st=json.load(open(q.static));dt=json.load(open(q.date));p=json.load(open(q.packed_needle_proof));assert st['actual_native_master_sha256']==dt['actual_native_master_sha256']==mh and st['actual_all_direct_station_fields_exact_count']==1570 and st['actual_old_distal_spray_count']==5488 and st['actual_all_1570_true_evaluated_needle_edge_bindings']==1570 and len(st['actual_r54_native_literal_packed_source_keys'])==157 and dt['actual_frame']==43 and dt['actual_f43_native_base_radius_m']<.008 and dt['actual_f43_native_apical_radius_m']<.002 and dt['actual_maximum_native_edge_seat_error_m']<4e-5 and p['actual_candidate_ready']
    from native_install_spruce_r55_young_needle_variant_wax import install
    D=bpy.data;S=bpy.context.scene;fact=install(bpy,S,D,q.source);assert fact['actual_all_1570_original_young_station_fields_unchanged'] and fact['actual_original_5488_mature_linked_sprays_unchanged'];S.name='Colorado Blue Spruce | R551 young physical needle anatomy and real wax';S.frame_set(43);bpy.context.view_layer.update()
    receipt={'scope':'Actual distinct R551 native direct physical young needle source candidate, original R54 geometry untouched; independent stock and visual not accepted.','actual_previous_native_master_sha256':mh,'actual_previous_native_static_sha256':q.static_sha,'actual_previous_native_date43_sha256':q.date_sha,'actual_actual_young_needle_variant_source':fact,'actual_source_packed_whorl_proof_sha256':H(q.packed_needle_proof)}
    D.texts.new('R551 exact prior native ledger and physical needle receipt').write(json.dumps(receipt,sort_keys=True));bpy.ops.wm.save_as_mainfile(filepath=str(q.out.resolve()),compress=True,check_existing=False);assert H(q.master)==mh;receipt.update(actual_native_master_sha256=H(q.out),actual_native_master_bytes=q.out.stat().st_size);print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':main()
