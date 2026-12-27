"""Meaningful standalone provisional Jacaranda living wood/cambium stage.
Exact original frozen artist wood radius/taper, young cortex and 209 actual
subordinate branchlets only; all original foliage, flowering, fruit and
terrain retained, no canopy actor replay. Independent native stock of every
wood coordinate, all original organ actions/donors and clock must pass.
Previous complete living-crown timeout untouched; not historical identity."""
from pathlib import Path
import ast,json,sys,hashlib
import bpy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
import reauthor_living_crown_from_verified_reconstructed_v1_v2 as old
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(master,ms,ss,out,permit):
 assert permit=='ROOT_COORDINATED_ACTUAL_JAC_LIVING_WOOD_STAGE_AUTHOR_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 base=D.parents[1];raw=D/'actual-stock-mathutils-recipe-coordinate-full-jac-v1/reconstructed-original-coordinate-arrays.npz';rawsha=sha(raw);assert rawsha=='3a90241427b189fde12f43c9c9b321691753b0c858cbb6ee2772ac549108ab0f'
 S,R=old.bind_new_parent(base,'jac',master,ms,ss,raw,rawsha)
 fail=D/'actual-rebuilt-living-crown-jac-v1-state';assert sha(fail/'native.log')=='feb30d2cc5dbd2a8cc88ecef0a94eab1356337e45526905bd556c9eebea54503'and (fail/'exit-code.txt').read_text().strip()=='124'
 P=source.PINS['jac'];artist=source.bound(base,P['adapt']);historical=source.bound(base,P['author']);a0=json.loads(master.with_suffix('.author.json').read_bytes())
 prov=dict(scope='Distinct Jac living wood/cambium source from actual independent original V1, prior complete native living-crown timeout preserved. Only actual original artist wood anatomy/cortex and genuine branchlets replayed, not foliage/reproductive or historical native binary identity.',source_original_artist_sha256=sha(artist),actual_original_master_sha256=ms,actual_original_author_sha256=sha(master.with_suffix('.author.json')),actual_original_stock_sha256=ss,actual_original_raw_living_geometry_sha256=rawsha,actual_prior_complete_author_timeout_log_sha256=sha(fail/'native.log'))
 T=old.rewrite_pinned_artist_author(artist,'jac',ms,prov['actual_original_author_sha256'],prov);n=T.body
 assert len(n)==187 and n[70].lineno==80 and n[71].lineno==92 and n[74].lineno==102 and n[75].lineno==113 and n[84].lineno==167
 # Actual original artist wood-only anatomical nodes. Leaf donor width
 # correction / first leaf opening are reserved for separate foliage stage.
 nodes=n[:71]+n[75:85];tree=ast.Module(body=nodes,type_ignores=[]);ast.fix_missing_locations(tree)
 env={'__name__':'distinct_actual_jac_living_wood_stage','__file__':str(artist),'PROVENANCE':prov}
 argv=sys.argv;sys.argv=[str(artist),'--',str(out)]
 try:exec(compile(tree,str(artist),'exec'),env)
 finally:sys.argv=argv
 A=env['A'];oldA=json.loads(historical.read_bytes());assert env['nkeys']==23484 and len(env['extra'])==209 and A['stable_axis_history']==oldA['stable_axis_history']
 for k in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','real_leaf_traits','physical_pose_frames','life_camera_rows','full_profile_camera','native_macro_optics'):assert A[k]==a0[k]
 assert len(A['stable_axis_history'])==802 and len(A['leaf_anchor_witnesses'])==2822 and len(A['flower_anchor_witnesses'])==725 and len(A['fruit_anchor_witnesses'])==236
 A['summary']['owned_wood_axis_count']=802;A['status']=a0['status']+' Distinct provisional living wood anatomy stage only; original foliage and reproduction retained.'
 A['master']=out.name
 row=dict(scope='Actual standalone native Jac living wood stage: existing 23,484 source keys radially corrected, added 209 true subordinate branchlets; all historical complete V2 wood lineage metadata exact. No foliage/reproductive authoring, no final art.',actual_original_wood_axes=593,actual_new_wood_axes=802,actual_existing_wood_keys_corrected=env['nkeys'],actual_original_historical_wood_metadata_exact=True,actual_added_true_branchlets=len(env['extra']),actual_max_existing_ring_center_translation_m=env['center_max'],actual_nominal_live_tip_diameter_plan=env['diameter_plan'],actual_original_leaf_actor_count=2822,actual_original_flower_actor_count=725,actual_original_fruit_actor_count=236,actual_original_foliage_reproductive_metadata_exact=True,actual_original_clock_camera_metadata_exact=True,provenance=prov)
 A['distinct_living_wood_stage']=row
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms
 A['sha256']=sha(out);A['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
 (out.parent/'actual-jac-living-wood-stage-author-receipt.json').write_text(json.dumps(dict(**row,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_wood_stage_native_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 p,h,s,o,t=sys.argv[sys.argv.index('--')+1:];main(Path(p).resolve(),h,s,Path(o).resolve(),t)
