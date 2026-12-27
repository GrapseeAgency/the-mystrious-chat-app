"""Actual native direct artistic refinement of immutable independently
verified maple V174. Old 560 key/native leaf fields preserved, lower root
crown, truly welded curved internode, visible bud and damp fine habitat."""
import argparse,sys,json,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from native_maple_v1752_additive_low_root_fields import install as root_install
from native_maple_v1751_actual_curved_first_internode_fields import install as curve_install
from native_maple_v175_actual_apical_bud_fields import install as bud_install
from native_maple_v175_physical_loam_grass_root_color import soil_and_root_material,install_microhabitat,install_grass
def H(b):return hashlib.sha256(b).hexdigest()
def sha(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def main():
 import bpy
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('master','static','date','out','face','root','curve','bud','habitat','grass')];p.add_argument('--permit',required=True);q=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_INDEPENDENT_MAPLE_V1752_NATIVE_PATCH_ONLY'and not q.out.exists()and bpy.data.filepath==str(q.master.resolve()) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
 old='cd3a56e50acc7ab2526b0f21afb18f0a6bc2caa529dfe47d0d6f68a62da09d7e';assert sha(q.master)==old and sha(q.static)=='ae7d6653cb6a748e9ea88623ede87abe221186c68e9a8a3b0412e7c377e08264' and sha(q.date)=='2f2b253fc7d7477736921b7b309df479e0541f411de9698525bfb00a3ecda570';S=bpy.context.scene;D=bpy.data
 oldstock=json.loads(q.static.read_bytes());raw=D.objects['Source welded age chart exact raw coordinates'];visible=D.objects['Visible continuous wood with actual event caps'];clock=D.objects['Independent Acer local yearly clock'];wood=visible.data.materials[0] if len(visible.data.materials)else raw.data.materials[0];face=json.loads((q.face/'temporal-face-schedule.json').read_bytes());assert len(face)==34805
 # Direct new source keeps old literal source geometry objects/assets intact.
 leaf=D.objects['Independent maple actual serrated physical palmate leaf cohorts'];a=np.empty(len(leaf.data.vertices)*3,'f4');leaf.data.vertices.foreach_get('co',a);oldleaf=H(a.tobytes())
 keys=root_install(raw,clock,q.root);assert keys==oldstock['actual_native_shape_key_hashes']+oldstock['actual_native_v173_sparse_key_hashes'];print('V1752 exact old560 source keys preserved; new root physical keys installed',flush=True)
 curve_install(bpy,S,clock,raw,visible,q.curve,len(face),wood);oldbud=D.objects['V171 real terminal pointed apical buds on visible exact cap'];oldbud.hide_render=True;oldbud.hide_set(True);bud_install(bpy,S,clock,raw,q.bud);soil_and_root_material(bpy,S,clock);install_microhabitat(bpy,S,clock,q.habitat);install_grass(bpy,S,clock,q.grass)
 leaf.data.vertices.foreach_get('co',a);assert H(a.tobytes())==oldleaf;S['independent_maple_source_scope']='Actual V1752 independent Acer root burial, true refined curved internode above exact first opposite leaf node, slightly larger live bud, damp loam mineral/litter and fine curved young meadow; V174 exact native old shape/leaf sources preserved. Not final art acceptance.'
 fact=dict(actual_previous_native_master_sha256=old,actual_previous_native_static_sha256=sha(q.static),actual_previous_native_date43_sha256=sha(q.date),actual_old_native560_shape_source_key_hashes=keys,actual_old_native_physical_leaf_mesh_coordinate_sha256=oldleaf,actual_new_root_low_crown_source_sha256=sha(q.root/'source-proof.json'),actual_new_closed_curved_internode_source_sha256=sha(q.curve/'source-proof.json'),actual_new_actual_bud_source_sha256=sha(q.bud/'source-proof.json'),actual_new_exact_ground_microhabitat_source_sha256=sha(q.habitat/'source-proof.json'),actual_new_curved_grass_source_sha256=sha(q.grass/'source-proof.json'));D.texts.new('V1752 literal native lineage and physical artistic source receipt').write(json.dumps(fact,sort_keys=True));S.frame_set(43);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(q.out),compress=True,check_existing=False);assert sha(q.master)==old;print('INDEPENDENT_MAPLE_V1752_ACTUAL_NATIVE_PATCH',q.out.stat().st_size,sha(q.out),flush=True)
if __name__=='__main__':main()
