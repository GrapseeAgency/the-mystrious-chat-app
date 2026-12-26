"""Real old source V24731 at actual biological age frame115, direct
current-fit art context for future display f180 same physical age
115.607. Native scene is unchanged earlier source, NOT V2633 derivative,
never label as new authored footage. Actual source f180 direct rejected
5m pole and sparse leaves; this demonstrates earlier real size/crown
before expensive action-clock author. Existing optical safety and
true coverage exact, no crop/hide/source save. Root native only.
"""
def whole_young(scene,core,soil,stored,spec,slug,stock):
 dg=scene_at(scene,F);soil=soil.evaluated_get(dg);g=ground_height(soil,0,0);wood=[p for p in evaluated_points(core,dg)if p.z>=g-.003];need(wood,'actual exposed old living body absent');pts=[];instances=0;minor=0;apical=[];newbranch=[];counts={};meristem=0
 for o in scene.objects:
  if o.name.startswith(PREFIXES):
   e=o.evaluated_get(dg)
   if e.hide_render or e.scale.x<=.05:continue
   native=bbox(e);need(len(native)==8 and all(math.isfinite(x)for p in native for x in p),'actual old genuine visible geometry bounds differ');pts+=native;instances+=1;pre=next(p for p in PREFIXES if o.name.startswith(p));counts[pre]=counts.get(pre,0)+1
   if pre=='V242 attached actual leader leaf ':
    ix=int(o['v242_leaf_id']);sup=o.parent;need(sup and int(sup['v242_actual_apical_node'])==ix and o.get('v242_leaf_source_axis')==0,'actual original illuminated true leaf support not genuine');loc=sup.evaluated_get(dg).matrix_world.translation;need((e.matrix_world.translation-loc).length<3e-6,'actual original old leaf has lost real native seat');apical.append(dict(node_id=ix,actual_old_native_scale=float(e.scale.x),actual_world_bounds=bounds(native)))
   if pre=='V245 attached true branch flush leaf ':
    ix=int(o['v245_branch_leaf_id']);sup=o.parent;need(sup and sup['v245_actual_branch_node']==ix and sup['v245_source_axis']==o['v245_leaf_source_axis'],'actual old real branch leaf source mismatch');loc=sup.evaluated_get(dg).matrix_world.translation;need((e.matrix_world.translation-loc).length<3e-6,'actual native visible old branch leaf separated');newbranch.append(dict(node_id=ix,actual_old_native_scale=float(e.scale.x),actual_world_bounds=bounds(native)))
   if pre=='Juvenile pioneer foliage' and o.get('v243_existing_branch_flush_source_site')is not None:need(int(o['v243_existing_branch_flush_source_site'])==int(o.name.split()[-1]),'actual original real pioneer source differs')
   if pre=='Advancing main apical vegetative bud':meristem+=1
  elif 'axis_id'in o and o.type=='CURVE'and not o.hide_render:
   e=o.evaluated_get(dg)
   if e.data.bevel_factor_end<=.005:continue
   me=e.to_mesh()
   try:
    if not me or not me.vertices:continue
    qs=[e.matrix_world@v.co for v in me.vertices];pts+=sample(sorted(qs,key=lambda p:p.x),8)+sample(sorted(qs,key=lambda p:p.y),8)+sample(sorted(qs,key=lambda p:p.z),10);minor+=1
   finally:e.to_mesh_clear()
 need(instances>0 and meristem==1 and len(set(n['node_id']for n in apical))==len(apical)and len(set(n['node_id']for n in newbranch))==len(newbranch)and counts.get('Resting bud ',0)==0,'actual direct old young source not genuinely living/no future buds')
 pts.append(V((0,0,g)));pts+=wood;lens=51;direction=V((.39,-1,.18)).normalized();prior=ROOT/slug/'native-v24731-composed-local-whole-young-f0180/complete.json';need(sha(prior)=='5a649d525d51cf86da4adebdd2786e79b518138ecf943e016d657d65f705c173'and sha(prior.with_name('frame-0180.png'))=='0a06d95515465a29a55b520bbcec004332ba0b5a9292f473d7a15aafcc774429','exact actual rejected previous f180 visual context changed');old=json.loads(prior.read_text());need(old['source_frame']==180 and old['scene_sha256']==spec['master']and old['composition']['projection']['camera_lens_mm']==lens,'actual contextual old source identity');tp=center(pts);loc,rot,dist=fit(pts,tp,direction,lens,.10);cam=new_cam(scene,loc,rot,lens,'Actual biological age 115 source complete fit');bpy.context.view_layer.update();projection=record_projection(scene,cam,pts);mat=core.data.materials[0];bark=mat.node_tree.nodes['V22 cambial tissue maturity'].outputs[0].default_value;local=mat.node_tree.nodes['V243 local developmental frame'].outputs[0].default_value;need(abs(float(local)-F)<2e-5,'actual direct age source local clock mismatch');return cam,dict(shot='whole-young',exact_historical_camera_matched=False,actual_same_source_old_age=F,source_future_young_display_age_context=180,source_future_exact_old_age_prediction=115.60700623265758,actual_rejected_prior_same_master_f180_png_sha256=old['outputs'][0]['sha256'],actual_rejected_prior_same_master_f180_receipt_sha256=sha(prior),actual_live_body_wood_bounds=bounds(wood),old_native_prior_f180_live_body_wood_bounds=old['composition']['actual_live_body_wood_bounds'],actual_exposed_connected_body_points_in_projection=len(wood),actual_rooted_terrain_grade_m=float(g),actual_young_organ_instances_in_fit=instances,actual_minor_wood_meshes_in_fit=minor,actual_native_visible_counts_by_type=counts,actual_native_old_apical_individuals=sorted(apical,key=lambda n:n['node_id']),actual_native_old_branch_individuals=sorted(newbranch,key=lambda n:n['node_id']),actual_native_old_meristem_count=meristem,actual_visible_resting_buds=counts.get('Resting bud ',0),native_bark_age=float(bark),actual_local_cambial_clock=float(local),projection=projection,camera_signature=camera_signature(cam),scope='Actual direct old source age115 same-physical-source optical evidence, no revised V263 clock/art/native author claim.')
