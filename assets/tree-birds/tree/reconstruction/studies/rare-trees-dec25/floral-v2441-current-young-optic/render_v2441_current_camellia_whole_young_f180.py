"""Distinct Camellia whole-current f180 optical source after actual previous
exact historical framing could not contain new genuine geometry. Fit ALL
actual rooted current geometry with original 51mm lens, original aim, same
.10 margin. Strong original biological/physical and source custody gates,
no crop, geometry hiding or source save. Never claim exact old framing.
Record actual prior camera coverage extremes and their source actor names.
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
SPECS={'camellia-japonica':dict(taxon='Camellia japonica L.',name='Camellia-Japonica-Winter-Rose-v2.4.4.1-Limit-Surface-Branch-Tissue-Floor.blend',master='ad8001168de181f2e68ed6227d50794c405507fcbe7731b4107169d3f517e6ee',stock='d766dabef9e8b4c14e3895c58c64d9acec03bbad85ec55b0158463015f076fe1',ledger='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644',nodes=44,axes=2608,sites=3739,samples=7255,apical=27,substantial=25,branches=396,near=663,old_im='1408a0cc68e7b307edc130b69439b7e06de68ddb363c1d19c40c7416eb027e2e'),
'rhododendron-arboreum':dict(taxon='Rhododendron arboreum Sm.',name='Rhododendron-Arboreum-Crimson-Corymb-v2.4.4.1-Limit-Surface-Branch-Tissue-Floor.blend',master='3077b198f732429fc1384a2e3819d81f65d1a3b7ecac8bd5f9282edf3a399bae',stock='e144b2393243b2eeb969f1c085da29b211709bff2c6aea33d3489af148ce88d5',ledger='c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda',nodes=100,axes=3446,sites=4618,samples=16730,apical=58,substantial=53,branches=272,near=843,old_im='1fcd743772f941b7de669df5b9c21cea9bde5941ec378205c3ab4cb839c2485d')}
CAM_PRIOR=ROOT/'camellia-japonica/native-v241-matched-local-whole-young-f0180/complete.json'
CAM_PRIOR_SHA='cbb29aa78e6ba6434afd39b727e2b678c30623d4a97d5785f73af5b141d55b43'
CAM_PRIOR_SIG='19c9c313a9b2e81d609067cdad9996b6b7005df16d6cca3aa4624366624d9d96'
RHO_CONTEXT=ROOT/'rhododendron-arboreum/native-v1f-scout-early-peak/complete.json'
RHO_CONTEXT_SHA='62e9e23ac81fdfa4e20aa490ef6978c871ed1a939cbef8948b966c835779d3cb'
# No broad catch-all for unrelated environment; exact genuine actor types.
PREFIXES=('Initial juvenile true leaves','Juvenile pioneer foliage','Evergreen leaf cohort','Advancing main apical vegetative bud','V24 durable juvenile twig ','V24 attached juvenile leaf ','V242 attached actual leader leaf ','New flush ','Resting bud ','Open flower ','Fruit capsule ')
def whole_young(scene,core,soil,stored,spec,slug,stock):
 dg=scene_at(scene,F);soil=soil.evaluated_get(dg);g=ground_height(soil,0,0)
 wood=[p for p in evaluated_points(core,dg) if p.z>=g-.003];need(wood,'actual exposed evaluated connected young body absent')
 # Exact original projection/aim/lens design, with actual new organs added
 # to coverage. All exposed connected-body points are checked, not only
 # a silhouette sample; each visible native leaf cohort includes real
 # evaluated transformed bound points. Distal growing curve meshes use
 # the exact old real evaluated extrema sample rather than adult bounds.
 points=[];point_actors=[];instances=0;minor=0;apical=[];substantial=0;branch_sub=0;meristem=0;counts={}
 for o in scene.objects:
  if o.name.startswith(PREFIXES):
   e=o.evaluated_get(dg)
   if e.hide_render or e.scale.x<=.05:continue
   native=bbox(e);need(len(native)==8 and all(math.isfinite(x)for p in native for x in p),'actual visible organ geometry bounds differ')
   points+=native;point_actors += [o.name]*len(native);instances+=1;prefix=next(p for p in PREFIXES if o.name.startswith(p));counts[prefix]=counts.get(prefix,0)+1
   if prefix=='V242 attached actual leader leaf ':
    ix=int(o['v242_leaf_id']);sup=o.parent
    need(sup and int(sup['v242_actual_apical_node'])==ix and o.get('v242_leaf_source_axis')==0,'actual attached individual has no exact biological seat')
    loc=sup.evaluated_get(dg).matrix_world.translation
    need((e.matrix_world.translation-loc).length<3e-6,'actual visible individual separated from supported living stem')
    substantial+=e.scale.x>.45
    apical.append(dict(node_id=ix,actual_native_scale=float(e.scale.x),actual_source_surface_seat_m=vtuple(loc),actual_world_bounds=bounds(native)))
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
    native=sample(sorted(qs,key=lambda p:p.x),8)+sample(sorted(qs,key=lambda p:p.y),8)+sample(sorted(qs,key=lambda p:p.z),10);points+=native;point_actors += [o.name]*len(native);minor+=1
   finally:e.to_mesh_clear()
 need(len(apical)==len({n['node_id']for n in apical})==spec['apical'] and substantial==spec['substantial'] and branch_sub==spec['branches'] and meristem==1 and instances>0 and minor>0,'actual native f180 living foliage/wood census differs from independent stock')
 oldstock=stock['v2421_native_apical_emergence'];q=oldstock['actual_visible_native_stage_counts']['180']
 w={x['node_id']:x for x in oldstock['actual_native_inserted_petiole_witnesses'] if x['frame']==F}
 need(set(w)=={n['node_id']for n in apical} and q['actual_individual_visible']==len(apical) and q['actual_individual_substantial_count']==substantial and oldstock['actual_native_existing_branch_flush_stage_counts']['180']['actual_existing_substantial_native_branch_cohorts']==branch_sub,'actual optical individual differs from verified physical source seats')
 for n in apical:
  n['independent_stock_actual_wood_insertion_depth_m']=w[n['node_id']]['native_inserted_depth_m'];n['independent_stock_actual_exterior_leaf_extent_m']=w[n['node_id']]['native_exterior_leaf_extent_m']
 points.append(V((0,0,g)));point_actors.append('Actual rooted terrain origin');points+=wood;point_actors+=['Connected cambial wood | roots and scaffold']*len(wood);need(len(points)==len(point_actors),'actual projection provenance count')
 lens=51;direction=V((.39,-1,.18)).normalized()
 need(slug=='camellia-japonica','separate exact Camellia scope only')
 need(sha(CAM_PRIOR)==CAM_PRIOR_SHA,'actual previous same age Cam frame receipt changed')
 prior=json.loads(CAM_PRIOR.read_text());old=prior['composition'];op=old['projection'];need(old['camera_signature']==CAM_PRIOR_SIG and op['camera_lens_mm']==lens and prior['source_frame']==F and prior['outputs'][0]['sha256']==spec['old_im'],'actual old camera source differs')
 # Previous actual exact old-camera attempt failed; demonstrate the same
 # mismatch without creating another old-camera render or changing optics.
 failure=Path(__file__).resolve().parent/'actual-old-camera-coverage-failure.json'
 need(sha(failure)=='f2135ef458521393d6d081b62e6aa2f6f542b7d8a131f5179dbef2165471395e','exact prior sanitized optical stop evidence');fail=json.loads(failure.read_text())
 oldloc=V(op['camera_location_m']);oldrot=(-direction.normalized()).to_track_quat('-Z','Y');inv=oldrot.inverted()
 # Analytic prior camera projection with its original 24mm vertical gate.
 # Record each outlying real native actor, not an inferred expanded shape.
 fy=12/lens;fx=fy*360/640
 extrema={};oldxy=[];totals={}
 for j,p in enumerate(points):
  co=inv@(p-oldloc);z=-float(co.z);need(z>0,'prior camera depth must remain positive')
  x=.5+float(co.x)/(2*fx*z);y=.5+float(co.y)/(2*fy*z)
  oldxy.append((x,y,z));actor=point_actors[j]
  if y>.975 or y<.025 or x>.975 or x<.025:
   totals[actor]=totals.get(actor,0)+1
  for field,val,sign in (('min_x',x,-1),('max_x',x,1),('min_y',y,-1),('max_y',y,1),('max_world_z',float(p.z),1)):
   if field not in extrema or sign*val>sign*extrema[field]['value']:
    extrema[field]=dict(actor=actor,value=val,actual_world_point_m=vtuple(p))
 historic=[min(v[0]for v in oldxy),max(v[0]for v in oldxy),min(v[1]for v in oldxy),max(v[1]for v in oldxy)]
 actual=fail['actual_old_projection_ranges']['x']+fail['actual_old_projection_ranges']['y']
 need(max(abs(a-b)for a,b in zip(historic,actual))<4e-6 and historic[3]>.975 and totals,'old actual camera coverage failure not reproduced analytically from same genuine source')
 del oldxy
 b=bounds(wood);need(max(abs(a-v)for k in ('min_m','max_m')for a,v in zip(b[k],old['actual_live_body_wood_bounds'][k]))<3e-6,'same actual young connected body differs')
 # This is a distinct, truthfully reframed current image. Same source
 # optics, unchanged nominal fit margin .10, all actual plant data included.
 tp=center(points);loc,rot,dist=fit(points,tp,direction,lens,.10)
 cam=new_cam(scene,loc,rot,lens,'V2441 distinct current f180 Camellia whole young camera');bpy.context.view_layer.update()
 need(camera_signature(cam)!=CAM_PRIOR_SIG,'current whole-tree view must not claim historical exact camera')
 compare='Current whole actual young f180 after exact previous camera could not contain new geometry. Same original 51mm vertical film gate, aim, nominal .10 fit margin. Current complete geometry fit; NOT same historical camera.'
 original_receipt=CAM_PRIOR_SHA;old_sig=CAM_PRIOR_SIG;matched=False
 projection=record_projection(scene,cam,points)
 mat=core.data.materials[0];bark=mat.node_tree.nodes['V22 cambial tissue maturity'].outputs[0].default_value
 local=mat.node_tree.nodes['V243 local developmental frame'].outputs[0].default_value
 need(0<float(bark)<=1 and abs(float(local)-F)<2e-5,'actual bark age and local biological clock missing')
 return cam,dict(shot='whole-young',same_age_whole_camera_mode=compare,exact_historical_camera_matched=matched,old_contextual_actual_image_sha256=spec['old_im'],old_source_receipt_sha256=original_receipt,old_expected_camera_signature=old_sig,camera_signature=camera_signature(cam),actual_live_body_wood_bounds=bounds(wood),actual_exposed_connected_body_points_in_projection=len(wood),actual_rooted_terrain_grade_m=float(g),actual_young_organ_instances_in_fit=instances,actual_minor_wood_meshes_in_fit=minor,actual_native_visible_counts_by_type=counts,actual_native_f180_individual_apical_count=len(apical),actual_native_f180_substantial_apical_count=substantial,actual_native_f180_substantial_retimed_existing_branch_count=branch_sub,actual_native_apical_individuals=sorted(apical,key=lambda n:n['node_id']),native_bark_age=float(bark),actual_local_cambial_clock=float(local),prior_actual_coverage_failed=True,prior_camera_calculated_projection_extrema=extrema,prior_camera_calculated_x_y_ranges=historic,actual_prior_view_actor_outside_coverage_counts=totals,actual_prior_failure_receipt_sha256=sha(failure),nominal_current_fit_margin=.10,projection=projection)
def main():
 p=argparse.ArgumentParser()
 for arg in ('input','sha256','output','stock-receipt'):p.add_argument('--'+arg,required=True)
 p.add_argument('--species',required=True,choices=('camellia-japonica',));p.add_argument('--shot',required=True,choices=('whole-young',));p.add_argument('--frames',type=int,choices=(F,),required=True);p.add_argument('--samples',type=int,choices=(24,),required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);spec=SPECS[a.species];q=Path(a.input);r=Path(a.stock_receipt);out=Path(a.output)
 need(q.is_absolute()and not q.is_symlink()and q.name==spec['name']and sha(q)==spec['master']==a.sha256 and r.is_absolute()and not r.is_symlink()and sha(r)==spec['stock']and not out.exists(),'exact actual independent local input/stock/fresh output required')
 stock=json.loads(r.read_text());need(stock['sha256']==spec['master'] and stock['editor_native'] and stock['axis_count']==spec['axes'] and stock['native_shoot_count']==spec['sites'] and stock['v244_actual_limit_surface_support_verification'] is True and stock['actual_native_corrected_limit_support_track_receipt']['actual_location_rows_per_axis_total']==spec['samples'],'actual independent native physical source proof differs')
 bpy.ops.wm.open_mainfile(filepath=str(q),load_ui=False,use_scripts=False);scene=bpy.context.scene
 need(scene['taxon']==spec['taxon'] and str(scene['revision']).startswith('V2.4.4.1 actual limit-surface insertion metadata codec candidate') and scene.get('v244_actual_limit_surface_seats') and scene['v244_physical_support_sample_count']==spec['samples'] and scene.get('v243_existing_branch_flush_source') and scene.get('v243_local_cambial_tissue_source') and scene.get('v243_ground_source') and scene.get('v241_surface_seat_model')and scene.get('v24_juvenile_persistence_model')and scene.get('v23_root_rib_model'),'exact stored native source model absent')
 need((scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(360,640,100) and scene.render.engine=='CYCLES','exact native portrait source')
 stored=json.loads(bpy.data.texts['Living tree axial graph.json'].as_string());need(len(stored['axes'])==spec['axes']and len(stored['sites'])==spec['sites'],'exact source axial identity')
 ledger=json.loads(bpy.data.texts['V242 apical emergence node ledger.json'].as_string());dig=hashlib.sha256(json.dumps(ledger,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 need(dig==spec['ledger']==scene['v242_apical_node_ledger_sha256'] and len(ledger['active_nodes'])==spec['nodes'],'exact calibrated same-runtime actual biological ledger differs')
 core=scene.objects['Connected cambial wood | roots and scaffold'];soil=scene.objects['Rooted terrain • shade soil'];scene_at(scene,F)
 visibility={o.name:bool(o.hide_render)for o in scene.objects}
 cam,proof=whole_young(scene,core,soil,stored,spec,a.species,stock)
 need(scene.frame_current==F and all(scene.objects[n].hide_render==v for n,v in visibility.items())and set(scene.objects.keys())==set(visibility)|{cam.name} and not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images),'existing native scene geometry/visibility/asset identity changed')
 scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.render.threads_mode='FIXED';scene.render.threads=2
 out.mkdir(mode=0o700);png=out/'frame-0180.png';scene.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 need(png.is_file()and png.stat().st_size>1000 and sha(q)==a.sha256 and sha(r)==spec['stock'],'actual render absent or original source/stock changed')
 result=dict(scene_sha256=a.sha256,species=spec['taxon'],source_frame=F,shot=a.shot,camera=cam.name,composition=proof,original_visibility_unchanged=True,no_scene_save=True,original_local_stock_receipt_sha256=spec['stock'],samples=24,denoiser='OPENIMAGEDENOISE',width=360,height=640,outputs=[dict(frame=F,file=png.name,size_bytes=png.stat().st_size,sha256=sha(png))],scope='One genuine local current native f180 growing whole-tree optical image; direct visual review still required. No binary transfer, remote source readback, full film, app integration or photoreal claim.')
 (out/'complete.json').write_text(json.dumps(result,indent=2)+'\n');print('SEALED_NATIVE_FRAMES 1',flush=True)
if __name__=='__main__':main()
