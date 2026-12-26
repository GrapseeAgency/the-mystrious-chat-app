"""Future V249 exactly three additional genuine source-fixed leaves on
actual originally accepted V248 Cam body/ground. Real f180 native
comparison using exactly same original camera, all original and three
new true leaf physical bounds included, actual independent full stock
required. No predicted native hash, refit, scene edits, hiding or transfer.
"""
import argparse,bpy,hashlib,json,math,sys
from pathlib import Path
from mathutils import Vector
V=Vector
ROOT=Path(__file__).resolve().parent.parent
PREP=ROOT/'floral-v241-matched-optical-prep';OLD=ROOT/'floral-v23-anatomy-scout-prep'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
need(sha(PREP/'render_v241_matched_scout.py')=='2849d60f92a1dc702494d5257aad40ecfdc4ea50b1e61c700d3e587b8fbeee1e' and sha(OLD/'render_v23_anatomy_scout.py')=='6555393ed06767b2df1ecf4f5b39c17bcece89b55e648118095ca831692f0b4d','exact original optical source')
sys.path.insert(0,str(PREP))
from render_v241_matched_scout import evaluated_points,scene_at,camera_signature,record_projection,fit,new_cam,ground_height,bbox,bounds,center,sample,vtuple
F=180
SPECS={'camellia-japonica': {'taxon': 'Camellia japonica L.', 'name': 'Camellia-Japonica-Winter-Rose-v2.4.9-Selective-True-Distal-Leaves.blend', 'master': None, 'stock': None, 'ledger': '1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644', 'nodes': 44, 'axes': 2608, 'sites': 3739, 'samples': 7255, 'apical': 27, 'substantial': 25, 'branches': 396, 'near': 663, 'old_im': '3f323f9d908efc026d34a727d4d4a9eef6a0670f13067ee71f88876584b20b91', 'new_branch_ledger': '35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174', 'new_branch_nodes': 17, 'new_branch_keys': 2935, 'new_visible': 7, 'new_substantial': 7}}
CAM_PRIOR=ROOT/'camellia-japonica/native-v248-exact-local-whole-young-f0180-stockfieldfix/complete.json'
CAM_PRIOR_SHA='fb6e6cb5da245baa6fb2715e799bc167fe11fa1d464efad27198826e9e2edda7'
CAM_PRIOR_SIG='19c9c313a9b2e81d609067cdad9996b6b7005df16d6cca3aa4624366624d9d96'
RHO_CONTEXT=ROOT/'rhododendron-arboreum/native-v1f-scout-early-peak/complete.json'
RHO_CONTEXT_SHA='62e9e23ac81fdfa4e20aa490ef6978c871ed1a939cbef8948b966c835779d3cb'
# No broad catch-all for unrelated environment; exact genuine actor types.
PREFIXES=('Initial juvenile true leaves','Juvenile pioneer foliage','Evergreen leaf cohort','Advancing main apical vegetative bud','V24 durable juvenile twig ','V24 attached juvenile leaf ','V242 attached actual leader leaf ','V245 attached true branch flush leaf ','V249 attached true distal leaf ','New flush ','Resting bud ','Open flower ','Fruit capsule ')
def whole_young(scene,core,soil,stored,spec,slug,stock):
 dg=scene_at(scene,F);soil=soil.evaluated_get(dg);g=ground_height(soil,0,0)
 wood=[p for p in evaluated_points(core,dg) if p.z>=g-.003];need(wood,'actual exposed evaluated connected young body absent')
 # Exact original projection/aim/lens design, with actual new organs added
 # to coverage. All exposed connected-body points are checked, not only
 # a silhouette sample; each visible native leaf cohort includes real
 # evaluated transformed bound points. Distal growing curve meshes use
 # the exact old real evaluated extrema sample rather than adult bounds.
 points=[];instances=0;minor=0;apical=[];substantial=0;branch_sub=0;newbranch=[];newsub=0;new249=[];sub249=0;meristem=0;counts={}
 for o in scene.objects:
  if o.name.startswith(PREFIXES):
   e=o.evaluated_get(dg)
   if e.hide_render or e.scale.x<=.05:continue
   native=bbox(e);need(len(native)==8 and all(math.isfinite(x)for p in native for x in p),'actual visible organ geometry bounds differ')
   points+=native;instances+=1;prefix=next(p for p in PREFIXES if o.name.startswith(p));counts[prefix]=counts.get(prefix,0)+1
   if prefix=='V242 attached actual leader leaf ':
    ix=int(o['v242_leaf_id']);sup=o.parent
    need(sup and int(sup['v242_actual_apical_node'])==ix and o.get('v242_leaf_source_axis')==0,'actual attached individual has no exact biological seat')
    loc=sup.evaluated_get(dg).matrix_world.translation
    need((e.matrix_world.translation-loc).length<3e-6,'actual visible individual separated from supported living stem')
    substantial+=e.scale.x>.45
    apical.append(dict(node_id=ix,actual_native_scale=float(e.scale.x),actual_source_surface_seat_m=vtuple(loc),actual_world_bounds=bounds(native)))
   if prefix=='V245 attached true branch flush leaf ':
    i=int(o['v245_branch_leaf_id']);sup=o.parent
    need(sup and sup['v245_actual_branch_node']==i and sup['v245_source_axis']==o['v245_leaf_source_axis'],'actual new tree branch seat identity differs')
    loc=sup.evaluated_get(dg).matrix_world.translation
    need((e.matrix_world.translation-loc).length<3e-6,'actual new branch leaf separated from stock supported stem')
    newsub+=e.scale.x>.45
    newbranch.append(dict(node_id=i,actual_source_axis=int(o['v245_leaf_source_axis']),actual_native_scale=float(e.scale.x),actual_source_surface_seat_m=vtuple(loc),actual_world_bounds=bounds(native)))
   if prefix=='V249 attached true distal leaf ':
    i=int(o['v249_branch_leaf_id']);sup=o.parent
    need(sup and sup['v249_actual_branch_node']==i and sup['v249_source_axis']==o['v249_leaf_source_axis'] and i in (20000,20001,20002),'actual extra distal leaf exact source and biological same parent seat absent')
    loc=sup.evaluated_get(dg).matrix_world.translation;need((e.matrix_world.translation-loc).length<3e-6,'new true distal leaf separated from actual source branch')
    sub249+=e.scale.x>.45;new249.append(dict(node_id=i,actual_source_axis=int(o['v249_leaf_source_axis']),actual_native_scale=float(e.scale.x),actual_source_surface_seat_m=vtuple(loc),actual_world_bounds=bounds(native)))
   if prefix=='Juvenile pioneer foliage' and o.get('v243_existing_branch_flush_source_site') is not None:
    ix=int(o['v243_existing_branch_flush_source_site']);need(ix==int(o.name.split()[-1]) and stored['sites'][ix]['axis']!=0,'actual existing nonleader cohort lineage differs')
    branch_sub+=e.scale.x>.45
   if prefix=='Advancing main apical vegetative bud':meristem+=1
  elif 'axis_id' in o and o.type=='CURVE' and not o.hide_render:
   e=o.evaluated_get(dg)
   if e.data.bevel_factor_end<=.005:continue
   me=e.to_mesh()
   try:
    if not me or not me.vertices:continue
    qs=[e.matrix_world@v.co for v in me.vertices]
    points+=sample(sorted(qs,key=lambda p:p.x),8)+sample(sorted(qs,key=lambda p:p.y),8)+sample(sorted(qs,key=lambda p:p.z),10);minor+=1
   finally:e.to_mesh_clear()
 need(len(apical)==len({n['node_id']for n in apical})==spec['apical'] and substantial==spec['substantial'] and branch_sub==spec['branches'] and meristem==1 and instances>0 and minor>0,'actual native f180 living foliage/wood census differs from independent stock')
 need(len(newbranch)==len({n['node_id']for n in newbranch})==spec['new_visible'] and newsub==spec['new_substantial'] and counts.get('Resting bud ',0)==0,'actual V245 physical new branch leaves or zero true juvenile floral bud gate absent')
 newstock=stock['v245_actual_native_branch_leaf_proof'];nw={x['node_id']:x for x in newstock['actual_native_physical_branch_leaf_witnesses']if x['frame']==F}
 need(set(nw)=={n['node_id']for n in newbranch}and newstock['actual_native_young_branch_leaf_counts']['180']=={'actual_visible_branch_leaves':len(newbranch),'actual_substantial_branch_leaves':newsub},'actual optical new branch individuals differ from positive physical stock source')
 for n in newbranch:
  n['independent_stock_actual_wood_insertion_depth_m']=nw[n['node_id']]['actual_native_inserted_depth_m'];n['independent_stock_actual_exterior_leaf_extent_m']=nw[n['node_id']]['actual_native_exterior_leaf_extent_m']
 newstock249=stock['v249_actual_new_three_distal_leaf_native_stock'];w249={z['node_id']:z for z in newstock249['actual_native_physical_branch_leaf_witnesses']if z['frame']==F}
 need(len(new249)==3 and set(w249)=={z['node_id']for z in new249}=={20000,20001,20002}and newstock249['actual_native_young_branch_leaf_counts']['180']=={'actual_visible_branch_leaves':3,'actual_substantial_branch_leaves':sub249},'all three exact physically verified additional distal leaf actors must be present in actual historical camera')
 for z in new249:
  n=w249[z['node_id']];need(z['actual_source_axis']==n['source_axis']and .0001<=n['actual_native_inserted_depth_m']<=.018 and n['actual_native_exterior_leaf_extent_m']>.0025,'actual added visible distal leaf lacks true source native support');z['independent_stock_actual_wood_insertion_depth_m']=n['actual_native_inserted_depth_m'];z['independent_stock_actual_exterior_leaf_extent_m']=n['actual_native_exterior_leaf_extent_m']
 oldstock=stock['v2421_native_apical_emergence'];q=oldstock['actual_visible_native_stage_counts']['180']
 w={x['node_id']:x for x in oldstock['actual_native_inserted_petiole_witnesses'] if x['frame']==F}
 need(set(w)=={n['node_id']for n in apical} and q['actual_individual_visible']==len(apical) and q['actual_individual_substantial_count']==substantial and oldstock['actual_native_existing_branch_flush_stage_counts']['180']['actual_existing_substantial_native_branch_cohorts']==branch_sub,'actual optical individual differs from verified physical source seats')
 for n in apical:
  n['independent_stock_actual_wood_insertion_depth_m']=w[n['node_id']]['native_inserted_depth_m'];n['independent_stock_actual_exterior_leaf_extent_m']=w[n['node_id']]['native_exterior_leaf_extent_m']
 points.append(V((0,0,g)));points+=wood
 lens=51;direction=V((.39,-1,.18)).normalized()
 if slug=='camellia-japonica':
  need(sha(CAM_PRIOR)==CAM_PRIOR_SHA,'actual previous matched Cam frame receipt changed')
  prior=json.loads(CAM_PRIOR.read_text());old=prior['composition'];op=old['projection'];need(old['camera_signature']==CAM_PRIOR_SIG and op['camera_lens_mm']==lens and prior['source_frame']==F and prior['outputs'][0]['sha256']==spec['old_im'],'actual existing older Cam optical source differs')
  # Previous original fit() normalizes the already-normalized direction and
  # computes rotation with the same exact aim() expression. Stored float32
  # previous location is reused, never changing the camera to fit new organs.
  loc=V(op['camera_location_m']);rot=(-direction.normalized()).to_track_quat('-Z','Y')
  cam=new_cam(scene,loc,rot,lens,'V249 exact historical f180 Camellia whole young camera')
  bpy.context.view_layer.update();need(camera_signature(cam)==CAM_PRIOR_SIG,'exact prior camera matrix mismatch; no alternate fit or refit')
  compare='actual prior V248 f180 exact same historical camera matrix, lens, previous actual tree and rooted grass; three additional physical true distal leaf actors only'
  original_receipt=CAM_PRIOR_SHA;old_sig=CAM_PRIOR_SIG;matched=True
  # Existing actual V24731 young wood has NOT changed in the true additive
  # ground derivative. Same prior real camera and rooted body bounds required.
  b=bounds(wood);oldbody=old['actual_live_body_wood_bounds'];body_delta={k:[a-v for a,v in zip(b[k],oldbody[k])]for k in ('min_m','max_m')};need(max(abs(v)for xs in body_delta.values()for v in xs)<3e-6,'actual previous woody anatomy changed rather than adding only three genuine distal leaves')
 else:raise RuntimeError('only exact prior same-camera Camellia source supported')
 projection=record_projection(scene,cam,points)
 newgrass=scene.objects['Actual shade-sedge understory | rooted living blades'];dg=bpy.context.evaluated_depsgraph_get();ge=newgrass.evaluated_get(dg);mesh=ge.data
 need(not ge.hide_render and len(mesh.vertices)==90200 and len(mesh.polygons)==41000 and newgrass['v248_actual_new_real_blades']==8200 and newgrass['v248_original_native_root_floor_grass_unchanged'],'actual distinct real rooted understory geometry absent')
 from bpy_extras.object_utils import world_to_camera_view
 potential=0;root_outer=0.;height=[]
 for i in range(8200):
  q=[ge.matrix_world@mesh.vertices[11*i+j].co for j in (0,1,4,5,10)];view=[world_to_camera_view(scene,cam,v)for v in q];potential+=any(0<=v.x<=1 and 0<=v.y<=1 and v.z>0 for v in view);root_outer=max(root_outer,*[math.hypot(v.x,v.y)for v in q]);height.append(max(v.z for v in q)-(q[0].z+q[1].z)/2)
 need(potential>0 and root_outer>.41 and sum(height)/len(height)>.025,'actual same historical camera has no genuine rooted young vegetation candidate')
 new_ground=dict(actual_native_new_real_blades=8200,actual_native_new_physical_vertices=len(mesh.vertices),actual_native_new_real_faces=len(mesh.polygons),actual_potential_new_grass_blade_count_in_camera_frustum_not_occlusion=potential,actual_f180_true_average_blade_vertical_extent_m=sum(height)/len(height),actual_new_rooted_plant_outer_radius_m=root_outer,actual_no_grass_added_to_tree_projection_fit=True)
 mat=core.data.materials[0];bark=mat.node_tree.nodes['V22 cambial tissue maturity'].outputs[0].default_value
 local=mat.node_tree.nodes['V243 local developmental frame'].outputs[0].default_value
 need(0<float(bark)<=1 and abs(float(local)-F)<2e-5,'actual bark age and local biological clock missing')
 return cam,dict(shot='whole-young',same_age_whole_camera_mode=compare,exact_historical_camera_matched=matched,old_contextual_actual_image_sha256=spec['old_im'],old_source_receipt_sha256=original_receipt,old_expected_camera_signature=old_sig,camera_signature=camera_signature(cam),actual_live_body_wood_bounds=bounds(wood),prior_actual_v248_live_body_wood_bounds=oldbody,actual_v249_minus_v248_body_bounds_delta_m=body_delta,actual_new_real_understory_in_matched_camera=new_ground,actual_exposed_connected_body_points_in_projection=len(wood),actual_rooted_terrain_grade_m=float(g),actual_young_organ_instances_in_fit=instances,actual_minor_wood_meshes_in_fit=minor,actual_native_visible_counts_by_type=counts,actual_native_f180_individual_apical_count=len(apical),actual_native_f180_substantial_apical_count=substantial,actual_native_f180_substantial_retimed_existing_branch_count=branch_sub,actual_native_apical_individuals=sorted(apical,key=lambda n:n['node_id']),actual_native_v245_branch_individuals=sorted(newbranch,key=lambda n:n['node_id']),actual_native_v245_branch_visible=len(newbranch),actual_native_v245_branch_substantial=newsub,actual_native_v249_branch_individuals=sorted(new249,key=lambda z:z['node_id']),actual_native_v249_branch_visible=len(new249),actual_native_v249_branch_substantial=sub249,actual_f180_visible_resting_buds=counts.get('Resting bud ',0),native_bark_age=float(bark),actual_local_cambial_clock=float(local),projection=projection)
def main():
 p=argparse.ArgumentParser()
 for arg in ('input','sha256','output','stock-receipt','stock-sha256'):p.add_argument('--'+arg,required=True)
 p.add_argument('--species',required=True,choices=sorted(SPECS));p.add_argument('--shot',required=True,choices=('whole-young',));p.add_argument('--frames',type=int,choices=(F,),required=True);p.add_argument('--samples',type=int,choices=(24,),required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);spec=dict(SPECS[a.species]);spec['stock']=a.stock_sha256;spec['master']=a.sha256;q=Path(a.input);r=Path(a.stock_receipt);out=Path(a.output)
 need(q.is_absolute()and not q.is_symlink()and q.name==spec['name']and sha(q)==spec['master']==a.sha256 and r.is_absolute()and not r.is_symlink()and sha(r)==spec['stock']and not out.exists(),'exact actual independent local input/stock/fresh output required')
 stock=json.loads(r.read_text());need(stock['sha256']==spec['master'] and stock['editor_native'] and stock['axis_count']==spec['axes'] and stock['native_shoot_count']==spec['sites'] and stock['v244_actual_limit_surface_support_verification'] is True and stock['actual_native_corrected_limit_support_track_receipt']['actual_location_rows_per_axis_total']==spec['samples'],'actual independent native physical source proof differs')
 actual=stock['v24731_actual_native_independent_body_and_owner_motion'];body=actual['actual_independent_native_all_body_float32_keys_verified'];need(body['actual_native_all_shape_coord_bytes_equal_exact_source']and body['actual_native_full_body_shape_frame_count']==56 and actual['actual_native_unique_owner_track_count']==60 and actual['actual_native_original_curve_actor_count']==65 and actual['actual_native_original_shoot_seat_actor_count']==79 and actual['actual_native_original_source_axes_count']==122 and stock['v24731_actual_new_early_pose_overlay_count']==5 and stock['v24731_actual_native_source_mature_root_identity'],'current actual full native age-coupled body and original moving owner verification absent')
 ground=stock['v249_actual_previous_native_roots_ground_readback'];n=stock['v249_actual_new_three_distal_leaf_native_stock'];need(stock['v249_actual_prior_all_original_tree_native_physical_witnesses_identical']and stock['v249_actual_prior_all_rooted_ground_native_physical_witnesses_identical']and stock['v249_actual_prior_whole_native_scene_inventory_identical']and stock['v249_actual_prior_source_native_master_sha256']=='41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128'and stock['v249_actual_prior_source_native_stock_sha256']=='0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981'and stock['v249_actual_prior_source_native_stock_guard_sha256']=='33d597af897cfe49f77c5facc2f13f48fb17db5dd96e50df6b2c9cf08b49747f' and ground['actual_native_all_six_shape_coordinate_bytes_match'] and ground['actual_native_new_true_blades']==8200 and ground['actual_native_exact_growth_senescence_shape_key_times'] and ground['actual_native_selected_evaluated_physical_witnesses']['actual_native_intermediate_frame']==132 and n['actual_branch_individual_count']==3 and n['actual_branch_support_location_rows_per_channel_total']==546 and n['actual_branch_all_visible_integer_support_rows']==449,'actual new three fixed distal leaves and full original body/native grass independent stock proof missing')
 bpy.ops.wm.open_mainfile(filepath=str(q),load_ui=False,use_scripts=False);scene=bpy.context.scene
 need(scene['taxon']==spec['taxon'] and str(scene['revision']).startswith('V2.4.7.3.1 actual coupled living juvenile cambium and source owner continuity candidate') and scene.get('v244_actual_limit_surface_seats') and scene['v244_physical_support_sample_count']==spec['samples'] and scene.get('v243_existing_branch_flush_source') and scene.get('v243_local_cambial_tissue_source') and scene.get('v243_ground_source') and scene.get('v241_surface_seat_model')and scene.get('v24_juvenile_persistence_model')and scene.get('v23_root_rib_model'),'exact stored native source model absent')
 need(scene['v24731_actual_native_body_all_shape_keys_exact_source']and scene['v24731_actual_native_body_float32_source_contract_sha256']==body['actual_same_bundled_source_contract_sha256'] and scene['v24731_actual_native_owner_group_count']==60 and scene['v24731_new_early_pose_overlay_count']==5,'actual current native young physical body and owner source not exact')
 need(scene['v248_actual_additive_groundcover_source'] and scene['v248_actual_prior_verified_clean_source_sha256']=='39c27e4a53e2aa0879774c47078cc479b0ef89c277501bd84560a12cb663bccb' and scene['v248_actual_original_root_soil_grass_camera_preserved'] and scene['v248_actual_new_rooted_grass_blade_count']==8200,'actual same prior source new physical ground mesh not attached')
 need(scene['v249_actual_selective_distal_leaf_source']and scene['v249_actual_prior_source_sha256']=='41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128'and scene['v249_actual_new_distal_node_count']==3 and scene['v249_actual_new_distal_support_sample_count']==546 and scene['v249_actual_new_distal_ledger_sha256']==n['exact_actual_branch_source_ledger_sha256'],'actual new exact physical distal foliage metadata source missing')
 need((scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(360,640,100) and scene.render.engine=='CYCLES','exact native portrait source')
 stored=json.loads(bpy.data.texts['Living tree axial graph.json'].as_string());need(len(stored['axes'])==spec['axes']and len(stored['sites'])==spec['sites'],'exact source axial identity')
 ledger=json.loads(bpy.data.texts['V242 apical emergence node ledger.json'].as_string());dig=hashlib.sha256(json.dumps(ledger,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 need(dig==spec['ledger']==scene['v242_apical_node_ledger_sha256'] and len(ledger['active_nodes'])==spec['nodes'],'exact calibrated same-runtime actual biological ledger differs')
 need(scene['v245_actual_terminal_branch_leaf_source']is True and scene['v245_chronological_bud_source']is True and scene['v245_branch_node_count']==spec['new_branch_nodes'] and scene['v245_branch_support_sample_count']==spec['new_branch_keys'],'exact current V245 native source marker absent')
 branch_ledger=json.loads(bpy.data.texts['V245 true branch flush node ledger.json'].as_string())
 need(hashlib.sha256(json.dumps(branch_ledger,sort_keys=True,separators=(',',':')).encode()).hexdigest()==spec['new_branch_ledger']==scene['v245_branch_node_ledger_sha256'] and stock['v245_actual_native_chronological_bud_proof']['actual_native_young_bud_census']['180']['actual_visible_buds']==0,'actual corrected physical stock and V245 source ledger differs')
 core=scene.objects['Connected cambial wood | roots and scaffold'];soil=scene.objects['Rooted terrain • shade soil'];scene_at(scene,F)
 visibility={o.name:bool(o.hide_render)for o in scene.objects}
 cam,proof=whole_young(scene,core,soil,stored,spec,a.species,stock)
 need(scene.frame_current==F and all(scene.objects[n].hide_render==v for n,v in visibility.items())and set(scene.objects.keys())==set(visibility)|{cam.name} and not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images),'existing native scene geometry/visibility/asset identity changed')
 scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.render.threads_mode='FIXED';scene.render.threads=2
 out.mkdir(mode=0o700);png=out/'frame-0180.png';scene.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 need(png.is_file()and png.stat().st_size>1000 and sha(q)==a.sha256 and sha(r)==spec['stock'],'actual render absent or original source/stock changed')
 result=dict(scene_sha256=a.sha256,species=spec['taxon'],source_frame=F,shot=a.shot,camera=cam.name,composition=proof,original_visibility_unchanged=True,no_scene_save=True,original_local_stock_receipt_sha256=spec['stock'],samples=24,denoiser='OPENIMAGEDENOISE',width=360,height=640,outputs=[dict(frame=F,file=png.name,size_bytes=png.stat().st_size,sha256=sha(png))],scope='One genuine local native V249 f180 three additional genuine fixed distal leaf source image; exact same original V248 whole tree, rooted understory and historical camera; direct visual review still required. No binary transfer, remote source readback, full film, app integration or photoreal claim.')
 (out/'complete.json').write_text(json.dumps(result,indent=2)+'\n');print('SEALED_NATIVE_FRAMES 1',flush=True)
if __name__=='__main__':main()
