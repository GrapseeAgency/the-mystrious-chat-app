"""Actual direct source patch on verified V1752 native master after
independent V17522 stock and matched optical review. Two existing true
leaf actors refine geometry and grounded existing habitat material
only; root, actual other leaves, old soil and clocks preserved."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','static','date','optic','leaf','oldhabitat','loam','out')];a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_MAPLE_V178_DIRECT_SOURCE_PATCH_ONLY'and not q.out.exists()
    import bpy
    mh='bc78c6a11e570484d96579e93e829c3fad9cd5678916bb0a58e7ff0e6d39e3ef';assert H(q.master)==mh and H(q.static)=='dd9166585c8f36652030cbcefa6784bd7c6fbfb16fc1637f78951c7d6e7fc203' and H(q.date)=='694b5c47af3ee8544ae27268c959e3889fea2ebaa51c68582319925df0aec218' and H(q.optic)=='1e6f6002381bd45ad1c4c3d5adb8b5bffe664245f0bc2d052a3c7e6ef0701283'
    assert bpy.data.filepath==str(q.master.resolve())and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    p=json.load(open(q.static));d=json.load(open(q.date));op=json.load(open(q.optic));assert p['actual_native_master_sha256']==d['actual_native_master_sha256']==op['actual_native_master_sha256']==mh and p['actual_all_2648_literal_physical_leaf_meshes_exact']and p['actual_v1752_all_old560_literal_native_keys_exact'] and p['actual_native_shape_key_count']==596 and d['actual_frame']==43 and d['actual_v1751_true_actual_welded_visible_edge_pairing']
    from native_install_maple_v176_two_real_veined_leaves import install as leaf
    from native_install_maple_v177_coherent_existing_seedling_loam import install as habitat
    S=bpy.context.scene;D=bpy.data
    x=leaf(bpy,S,D,q.leaf);print('V178 two genuine original physical leaf actors',flush=True)
    y=habitat(bpy,S,D,q.oldhabitat,q.loam);print('V178 existing coherent terrain actor materials',flush=True)
    S.name='Independent Japanese Maple | V178 real veins and cohesive damp loam';S.frame_set(43);bpy.context.view_layer.update()
    receipt={'scope':'Direct V178 existing root and two first leaf actors with physical veins and existing terrain materials only. No native stock or artistic acceptance.','actual_previous_native_master_sha256':mh,'actual_previous_static_sha256':H(q.static),'actual_previous_date43_sha256':H(q.date),'actual_previous_optic_receipt_sha256':H(q.optic),'actual_two_new_physical_leaf_source_receipt':x,'actual_existing_habitat_coherent_loam_source_receipt':y}
    D.texts.new('V178 actual original native lineage receipt').write(json.dumps(receipt,sort_keys=True));bpy.ops.wm.save_as_mainfile(filepath=str(q.out.resolve()),compress=True,check_existing=False);assert H(q.master)==mh;receipt.update(actual_native_master_sha256=H(q.out),actual_native_master_bytes=q.out.stat().st_size);print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':main()
