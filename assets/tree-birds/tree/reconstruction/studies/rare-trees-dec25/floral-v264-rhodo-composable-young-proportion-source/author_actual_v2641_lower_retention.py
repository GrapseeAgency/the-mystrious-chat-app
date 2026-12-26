"""Root-only V264 stage1 actual original 135 lower evergreen leaf pairs.
Small composable author: preserve original immutable accepted source, all
56 actual raw body keys and static owner inventory. Only true original
lower leaf calendars/actual same-source world fall trajectories and full
metric visibility handoff held. No full scene evaluation, no other leaf
actors, retiming, geometry changes, bark, optical or full derivative claim."""
import sys,time,json
T0=time.monotonic()
def stage(name,**kw):print('AUTHOR_STAGE '+json.dumps(dict(stage=name,elapsed_seconds=round(time.monotonic()-T0,3),**kw)),flush=True)
stage('v2641_native_entry_before_imports')
import argparse,ast,hashlib,math
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;V263=ROOT/'floral-v263-rhododendron-living-juvenile-proportions-source';V24731=ROOT/'floral-v24731-coupled-collar-age-source';ENGINE=ROOT/'floral-pair-engine-v2.3-root-ribs'
for x in (ENGINE,ROOT/'floral-v24-juvenile-persistence',ROOT/'floral-v241-juvenile-surface-seats',ROOT/'floral-v2421-apical-runtime-source',ROOT/'floral-v243-branch-flush-bark-source',ROOT/'floral-v244-apical-evaluated-skin-source',ROOT/'floral-v244-integrated-physical-candidate',ROOT/'floral-v245-young-branch-anatomy-source',ROOT/'floral-v246-mature-cambial-union-source',V24731,V263,D):sys.path.insert(0,str(x))
from plant_graph import graph
from body_native_contract_v24731 import verify_all_native_body_keys
from native_real_low_leaf_retention import apply_actual_low_retention
from juvenile_living_organs_v241 import root_position,root_rotation
from exact_metric_handoff_by_scope import apply_metric_hold,curve,need,digest
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from mathutils import Vector,Quaternion
import bpy
SPEC='rhododendron-arboreum';BASE=ROOT/SPEC;OLD='Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend';P=BASE/'native-v24731-living-cambium-owner-clean'/OLD;RP=BASE/'native-v24731-living-cambium-owner-clean-dual-dialect-composed-reopen/native-reopen-receipt.json';GP=RP.with_name('guard-receipt.json');PH='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d';RH='fd8f869db020a71587b3509417a2a2be0e89414e87fb650ff1e648bcb5cac716';GH='357b8d5523d2417773dd07b08251b20facde8cd5a08bee7b288e0f9f572c9c15';NAME='Rhododendron-Arboreum-2641-Actual-Lower-Evergreen-Pairs.blend';STEM='native-v2641-actual-lower-evergreen-pairs-author'
stage('v2641_exact_required_imports_complete')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def oldpins():
 need(all(x.is_file()and not x.is_symlink()and sha(x)==h for x,h in ((P,PH),(RP,RH),(GP,GH))),'exact accepted old local master and complete stock custody changed');old=json.loads(GP.read_text());need(old['actual_full_original_physical_assertion_coverage']is True and old['full_single_native_process_claim']is False and old['actual_core_original_supervisor_exact_numeric_metrics_missing']is True,'original full composed scope and specific caveat changed')
def inventory(s):
 # Simple unevaluated independent source datablock identity only. No
 # old/current scene.frame_set, evaluated mesh, or full pose snapshot.
 r=[(o.name,o.type,o.data.name if o.data else None,o.parent.name if o.parent else None,o.animation_data.action.name if o.animation_data and o.animation_data.action else None)for o in s.objects]
 return dict(actual_object_source_count=len(r),actual_original_static_source_object_roster_sha256=digest(sorted(r)),actual_scene_object_action_membership_count=sum(x[-1]is not None for x in r),actual_original_named_native_data_counts={k:len(getattr(bpy.data,k))for k in ('objects','meshes','shape_keys','curves','materials','actions','collections')})
def materials():
 names=[];src=V24731/'author_v24731_candidate.py'
 for x in ast.parse(src.read_text()).body:
  if isinstance(x,(ast.Expr,ast.Assign))and isinstance(x.value,ast.Call)and isinstance(x.value.func,ast.Name)and x.value.func.id=='material':names.append(ast.literal_eval(x.value.args[0]))
 need(len(names)==len(set(names))and all(bpy.data.materials.get(n) for n in names),'exact old original native material roster differs')
 return {n:i for i,n in enumerate(names)}
def vec(o,p,f,n):return tuple(curve(o,p,i).evaluate(f)for i in range(n))
def actual_low_world(s,retained,grade):
 # Actual FCurve values at each original calendar event, genuine stored
 # parent/pivot/rotation rather than evaluating full dependency graph.
 # Independently prove no physical handoff or original soil contact loss.
 results=[]
 for r in retained['actual_new_source_low_handoff_and_ground_rows']:
  i,j=r['site'],r['leaf'];a=s.objects['V24 attached juvenile leaf %04d-%02d'%(i,j)];p=s.objects['V24 fallen juvenile leaf %04d-%02d'%(i,j)];f=int(a['abscission_frame']);land=int(p['ground_contact_frame']);need(a.data==p.data and p.parent is None and a.parent and a.parent.parent is None and f==p['abscission_frame']==r['actual_new_biological_abscission_frame'] and land==r['actual_new_biological_landing_frame'] and f>r['actual_old_native_abscission_frame'],'actual native same-source revised low leaf event/actor invalid')
  loc=Vector(vec(a,'location',f,3));pivot=Vector(a['v24_pivot_m']);need((loc-pivot).length<3e-7,'actual retained mature lower leaf not full native woody pivot at detach');q=root_rotation(a.parent,f,Quaternion);start=root_position(a.parent,f,Vector)+q@loc;ps=Vector(vec(p,'location',f,3));pq=Quaternion(vec(p,'rotation_quaternion',f,4)).normalized();err=(start-ps).length;ang=pq.rotation_difference(q).angle;ang=min(abs(ang),abs(2*math.pi-ang));need(err<3e-6 and ang<.008 and math.dist(tuple(start),r['actual_source_new_world_start_m'])<3e-6,'actual revised same physical old metric lower leaf original world start mismatch')
  end=Vector(vec(p,'location',land,3));eq=Quaternion(vec(p,'rotation_quaternion',land,4)).normalized();need(math.dist(tuple(end),r['actual_source_new_world_end_m'])<3e-6,'actual same native leaf saved ground location differs');pts=[end+eq@v.co for v in p.data.vertices];lo=min(v.z-grade.pair(v.x,v.y)[0]for v in pts);hi=min(v.z-grade.pair(v.x,v.y)[1]for v in pts);need(hi>=-.003 and lo<=.0009,'actual revised real old metric low leaf ground contact differs')
  results.append(dict(site=i,leaf=j,actual_new_native_old_clock_detach=f,actual_new_native_old_clock_land=land,actual_real_same_pair_handoff_error_m=err,actual_real_world_rotation_error_rad=ang,actual_ground_min_lower_m=lo,actual_ground_min_upper_m=hi))
 need(len(results)==135,'actual exact scope true low world pair count')
 return dict(actual_physical_oldclock_low_world_pair_count=135,actual_native_max_same_leaf_handoff_gap_m=max(x['actual_real_same_pair_handoff_error_m']for x in results),actual_native_max_same_leaf_handoff_rotation_rad=max(x['actual_real_world_rotation_error_rad']for x in results),actual_native_max_ground_lower_m=max(x['actual_ground_min_lower_m']for x in results),actual_native_min_ground_upper_m=min(x['actual_ground_min_upper_m']for x in results),actual_native_real_world_evidence_sha256=digest(results),actual_native_real_world_evidence=results)
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=[SPEC],required=True)
 for n in ('prior-master-sha256','prior-stock-sha256','prior-guard-sha256','output'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.output).absolute();need((a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256)==(PH,RH,GH)and out==BASE/STEM and not out.exists()and not out.is_symlink(),'exact original prior source and one fresh stage path only');oldpins();stage('v2641_original_master_and_stock_byte_pins_at_native_entry');bpy.ops.wm.open_mainfile(filepath=str(P),load_ui=False,use_scripts=False);stage('v2641_actual_native_source_open_complete');s=bpy.context.scene;core=s.objects['Connected cambial wood | roots and scaffold'];need(s['taxon']=='Rhododendron arboreum Sm.'and s['v24731_actual_native_body_all_shape_keys_exact_source']and s.frame_start==1 and s.frame_end==720,'actual earlier source scene identity differs');frame=(int(s.frame_current),float(s.frame_subframe));keys=verify_all_native_body_keys(core,SPEC);stage('v2641_original_56_body_float32_keys_verified');before=inventory(s);stage('v2641_unevaluated_source_id_roster_recorded',source_objects=before['actual_object_source_count'])
 cfg,axes,sites=graph(SPEC);M=materials();stage('v2641_exact_current_species_graph_and_material_source')
 old=apply_actual_low_retention(bpy,s,cfg,axes,sites,M,stage);need(old['actual_original_low_leaf_pair_count']==135,'actual native exact old lower leaf roster');stage('v2641_true_old_135_existing_leaf_retention_and_world_paths_complete')
 hold=apply_metric_hold(s,'135-existing-low',stage);need(hold['actual_native_genuine_same_metric_pair_count']==135 and hold['actual_native_scope_only_not_full319']is True and hold['actual_native_same_metric_visible_size_min']>.99999,'actual native lower metric handoff scope');stage('v2641_exact_real_135_lower_leaf_pair_metric_handoff_held')
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);world=actual_low_world(s,old,grade);stage('v2641_actual_native_source_low_world_handoff_and_ground_verified')
 need(verify_all_native_body_keys(core,SPEC)==keys and before==inventory(s)and frame==(int(s.frame_current),float(s.frame_subframe)),'actual unchanged original body/raw source roster/current frame differs');s['v2641_actual_original_lower_leaf_scope_count']=135;s['v2641_exact_original_local_master_sha256']=PH;s['v2641_real_metric_pair_scope_verified']=hold['actual_stable_physical_source_witness_sha256'];s['v2641_original_developmental_clock_unchanged']=True
 oldpins();stage('v2641_original_source_custody_exact_before_save');out.mkdir(mode=0o700);target=out/NAME;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True);need(target.is_file()and sha(P)==PH,'actual immutable old native master changed or derivative not saved');stage('v2641_distinct_local_editable_native_save_complete')
 rec=dict(species=SPEC,scope='Partial actual native author only:135 existing lower leaf retained/physical whole-metric handoff. Old clock preserved; no new 20, no other 164, no retime, no bark, no optical or native full verification claim.',file=target.name,size_bytes=target.stat().st_size,sha256=sha(target),actual_prior_native_master_sha256=PH,actual_prior_composed_stock_sha256=RH,actual_prior_composed_guard_sha256=GH,actual_prior_original_core_numeric_metrics_missing=True,actual_original_full_raw_body_key_contract=keys,actual_original_static_identity_inventory=before,actual_original_body_and_native_static_ids_unchanged=True,actual_original_scene_frame_unchanged=frame,actual_retained_lower_leaf_source=old,actual_partial_metric_handoff={k:v for k,v in hold.items()if k!='actual_evidence'},actual_partial_native_world_and_ground=world,actual_no_global_clock_or_body_retime=True,local_only=True,remote_readback_verified=False)
 (out/'native-source-receipt.json').write_text(json.dumps(rec,indent=2)+'\n');print('SEALED_EDITABLE_NATIVE_SOURCE '+json.dumps(rec,separators=(',',':')),flush=True)
if __name__=='__main__':main()
