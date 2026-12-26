"""Future exact native V256 capsule and seed source amendment. Actual
world source/terrain must come from independently verified local master,
root-only. All old original fruit actor IDs kept, unaffected source
unchanged; new actual fruit scale/handoff truth replaces only removed
old fruit scale-erasure semantics in future separate native gates.
No native execution or art claim.
"""
import json,math,hashlib
from mathutils import Vector
from pathlib import Path
import actual_native_capsule_shell_geometry as shell
import actual_native_seed_exit_transport as seeds
from seed_exit_calendar import verified_seed_calendar
from animation_plan import scale_rows,visibility_rows
from apical_node_plan import sample_curve
from native_fixed_renewal import channel,exact_keys
from source_seed_shell_handoff import actual_source_seed_world_launch,rotate,actual_local_seed_at
from species_capsule_dehiscence import complete_source_capsule
from verify_native_fixed_renewal import exact_source_shader_clone
def need(x,m):
 if not x:raise RuntimeError(m)
def stage(name,**kw):print('V256_NATIVE_SOURCE_STAGE '+json.dumps(dict(stage=name,**kw)),flush=True)
def apply(bpy,scene,cfg,axes,sites,slug,actual_grade,collection):
 plan=shell.make_native_shell_sources(bpy,scene,cfg,axes,sites,slug);stage('actual_true_woody_shell_fields',source_fruit_actor_count=len(plan['chosen']))
 actual_seed=seeds.make_actual_seed_transport(bpy,scene,plan,actual_grade,collection,slug.startswith('rho'));stage('actual_true_seed_local_world_handoffs',true_seed_count=actual_seed['source_actual_total_true_representative_original_seed_count'])
 fallen=shell.create_actual_fallen_shells(bpy,scene,plan,actual_grade,collection);stage('actual_same_source_fallen_shell_world_actors',actual_shell_count=len(fallen))
 result=dict(species=slug,scope='Future actual native source capsule amendment, exact original old actor identities and true original closed donor preserved; actual derived shell and seed local/world handoff source. Independent native re-open geometry/material/world/terrain, external obstacle checks and direct optics needed, no final production claim.',actual_original_woody_source_receipts=plan['source_actor_receipts'],actual_old_original_capsule_action_digests=plan['original_action_digests'],actual_true_local_world_seed_source=actual_seed,actual_original_source_fallen_shell_source_receipts=fallen,actual_original_nonfruit_actor_ids_unchanged=True)
 scene['v256_actual_true_original_capsule_dehiscence_source']=True;scene['v256_actual_native_capsule_source_contract_sha256']=shell.dig(result);return result

def actual_world_points(obj,bpy):
 eo=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=eo.to_mesh()
 try:return [tuple(eo.matrix_world@v.co)for v in me.vertices]
 finally:eo.to_mesh_clear()
def verify_actual_capsule_source(bpy,scene,cfg,axes,sites,slug,receipt,actual_grade):
 rho=slug.startswith('rho');need(scene['v256_actual_native_capsule_source_contract_sha256']==shell.dig(receipt),'actual source capsule contract changed')
 old={int(o.name.split()[-1]):o for o in scene.objects if o.name.startswith('Fruit capsule ')};sel={i:s for i,s in enumerate(sites)if s['flower']and s['phase']<.32};fallen={int(o['v256_fallen_original_fruit_site']):o for o in scene.objects if o.get('v256_fallen_original_fruit_site')is not None};local_seed={int(o['v256_native_original_seed_source_site']):o for o in scene.objects if o.get('v256_native_original_seed_source_site')is not None};world_seed={(int(o['v256_actual_original_seed_site']),int(o['v256_actual_original_seed_source_release_frame'])):o for o in scene.objects if o.get('v256_actual_original_seed_site')is not None}
 need(set(old)=={i for i,s in enumerate(sites)if s['flower']}and set(sel)==set(fallen)==set(local_seed),'actual original capsule/true physical fallen/seed source identity mismatch')
 # Exact original old native source action datablocks remain intact;
 # new source retains actual per-site existing mature time and true
 # physical dry angle/seed release/handoff instead of old scale-erasure.
 for name,d in receipt['actual_old_original_capsule_action_digests'].items():
  a=bpy.data.actions[name];need(shell.dig([[(f.data_path,f.array_index),[(float(k.co.x),float(k.co.y),k.interpolation)for k in f.keyframe_points]]for f in a.fcurves])==d,'actual original old native fruit growth action changed')
 for i,s in sel.items():
  q=verified_seed_calendar(s,rho);o=old[i];fr=fallen[i];sc=q['source_capsule_metric_scale_keys'];de=q['source_shell_physical_abscission_frame']
  need(o['v256_true_original_shell_abscission_frame']==de and fr['v256_true_abscission_frame']==de and local_seed[i].parent==o,'actual same old fruit source abscission/local seeds mismatch')
  for k in range(3):exact_keys(channel(o,'scale',k),sc,'LINEAR')
  vis=[(f,v)for f,v in visibility_rows(sc)if f<de]+[(de,1.),(720,1.)];exact_keys(channel(o,'hide_render'),vis,'CONSTANT')
  need(channel(fr,'hide_render').evaluate(de-1)>.5,'fallen source prematurely visible')
  need(channel(fr,'hide_render').evaluate(de)<.5 and channel(o,'hide_render').evaluate(de)>.5,'actual same-source native ownership handoff has visible duplicate or gap')
  for sid,clock in ((o['v256_native_true_valve_socket'],q['source_true_rigid_valve_angle_fraction_keys']),(o['v256_native_true_dry_socket'],q['source_true_wood_desiccation_keys'])):exact_keys(channel(o,'modifiers["%s"]["%s"]'%(shell.MOD,sid)),clock,'LINEAR')
 # All eight actual original old outer native float32 face maps and
 # new genuine closed valve-source mesh retained exactly by identity.
 mesh_w=[];seed_donors={};proved_dry=set();pure=shell.pure_org();cp=json.loads((shell.V2561/('v2561-source-swept-seed-exit-'+slug+'.json')).read_text())
 for v in range(8):
  prior=bpy.data.meshes[slug+' | capsule %d'%v];new=bpy.data.meshes[prior.name+' | V256 true woody valves'];a=new.attributes[shell.A['source_v']].data;b=new.attributes[shell.A['source_f']].data;ids={q.value:i for i,q in enumerate(b)if q.value>=0};need(set(ids)==set(range(len(prior.polygons))),'actual original closed outer capsule face source map incomplete')
  for oi,ni in ids.items():
   p=prior.polygons[oi];q=new.polygons[ni];need(tuple(a[j].value for j in q.vertices)==tuple(p.vertices)and all(tuple(new.vertices[j].co)==tuple(prior.vertices[k].co)for j,k in zip(q.vertices,p.vertices)),'actual original old native closed shell source vertex mapping differs')
  M={x.name:i for i,x in enumerate(prior.materials)};sg,seed0,p0=complete_source_capsule(pure,cfg,v,rho,M,len(M));paths={(q['original_real_capsule_id'],q['source_locule_id'],q['source_seed_id']):[tuple(p)for p in q['source_true_seed_metric_swept_path_centers_m']]for q in cp['source_variant_actual_true_local_metric_clearance_proofs'][v]['source_seed_path_witnesses']};seed_donors[v]=dict(seeds=seed0,paths=paths)
  # True original per-valve field identity; source native attribute
  # geometry is directly bound to the exact canonical donor geometry.
  af=new.attributes[shell.A['angle']].data;vi=new.attributes[shell.A['valve']].data;pv=new.attributes[shell.A['pivot']].data;ax=new.attributes[shell.A['axis']].data
  need(len(af)==len(vi)==len(pv)==len(ax)==len(sg.v),'actual original source valve field count differs')
  for j,k in enumerate(sg.valve_id):
   h,z,a=sg.valve_hinges[k]if k>=0 else((0.,0.,0.),(0.,0.,1.),0.)
   need(vi[j].value==k and math.dist(tuple(pv[j].vector),h)<3e-7 and math.dist(tuple(ax[j].vector),z)<3e-7 and abs(af[j].value-a)<3e-7,'actual true original native hinge/pivot angle field differs')
  for mat in new.materials:
   if not mat.name.startswith('V256 real woody capsule dry phase ')or mat.name in proved_dry:continue
   nd=mat.node_tree.nodes;at=[x for x in nd if x.bl_idname=='ShaderNodeAttribute'];mix=[x for x in nd if x.bl_idname=='ShaderNodeMixShader'];need(len(at)==len(mix)==1 and at[0].attribute_name==shell.DRY and mix[0].inputs[0].links[0].from_node==at[0],'actual native real true woody dry factor missing')
   young=mix[0].inputs[1].links[0].from_node;mature=mix[0].inputs[2].links[0].from_node;need(young.bl_idname==mature.bl_idname=='ShaderNodeGroup','actual complete original dry shader group pair missing')
   exact_source_shader_clone(bpy.data.materials[mat['v258_actual_original_young_material']],young.node_tree);exact_source_shader_clone(bpy.data.materials['capsule_suture'],mature.node_tree);proved_dry.add(mat.name)
  mesh_w.append(dict(variant=v,actual_original_outer_face_count=len(ids),actual_closed_outer_source_float32_mapping_exact=True,actual_true_original_hinge_fields_exact=True))
 # Actual representative old source shell and visible fallen object
 # world launch and final physical terrain contact. All site clocks
 # independently checked above; source actual optics separate.
 witness=[]
 for v in (0,7):
  i=next(i for i,s in sel.items()if s['variant']==v);o=old[i];fo=fallen[i];de=o['v256_true_original_shell_abscission_frame'];q=verified_seed_calendar(sel[i],rho);pose=[]
  for f in (q['source_actual_valve_split_start_frame'],(q['source_actual_valve_split_start_frame']+q['source_actual_valve_full_open_frame'])//2,q['source_actual_valve_full_open_frame']):
   scene.frame_set(f);bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
   try:
    t=sample_curve(q['source_true_rigid_valve_angle_fraction_keys'],f);angle=o.data.attributes[shell.A['angle']].data;axis=o.data.attributes[shell.A['axis']].data;pv=o.data.attributes[shell.A['pivot']].data;need(len(me.vertices)==len(o.data.vertices),'actual native woody valve topology changed')
    expect=[tuple(a.co)if angle[j].value==0. else tuple(Vector(pv[j].vector)+Vector(rotate(tuple(a.co-Vector(pv[j].vector)),tuple(axis[j].vector),angle[j].value*t)))for j,a in enumerate(o.data.vertices)]
    err=max(math.dist(tuple(x.co),y)for x,y in zip(me.vertices,expect));need(err<3e-6,'actual native rigid true woody valve rotation differs');pose.append(dict(source_frame=f,actual_true_valve_fraction=t,actual_metric_native_vertex_rotation_error_m=err))
   finally:ev.to_mesh_clear()
  scene.frame_set(de);bpy.context.view_layer.update();pa=actual_world_points(o,bpy);pb=actual_world_points(fo,bpy);need(len(pa)==len(pb)and max(math.dist(a,b)for a,b in zip(pa,pb))<4e-6,'actual original shell exact world handoff differs')
  err=max(math.dist(a,b)for a,b in zip(pa,pb));scene.frame_set(720);bpy.context.view_layer.update();tail=actual_world_points(fo,bpy);clear=min(q[2]-actual_grade(q[0],q[1])for q in tail);need(-3e-6<=clear<3e-6 and all(q[2]>=actual_grade(q[0],q[1])-3e-6 for q in tail),'actual physical fallen shell terrain contact differs')
  witness.append(dict(original_site=i,variant=v,actual_world_shell_handoff_error_m=err,actual_world_shell_landed_clearance_m=clear,actual_native_rigid_valve_geometry_witnesses=pose))
 # All original true seed calendar batch source identities verified,
 # plus actual representative world seed launched geometry and material
 # source ring counts. Exact comprehensive external scene collision
 # remains distinct from this actual native source/contact proof.
 sr=receipt['actual_true_local_world_seed_source'];need(set(world_seed)=={(x['source_site'],x['exact_original_source_local_exit_clear_frame'])for x in sr['source_real_seed_local_and_world_batch_receipts']},'actual real source world seed batch identity differs')
 per_site={}
 for x in sr['source_real_seed_local_and_world_batch_receipts']:
  key=x['source_site'],x['exact_original_source_local_exit_clear_frame'];ob=world_seed[key];ids={a.value for a in ob.data.attributes[seeds.B['seed']].data};need(ids==set(x['source_batch_true_original_seed_ids'])and len(ob.data.vertices)==x['actual_source_world_launch_mesh_vertex_count'],'actual true individual seed batch source identity/metric mesh differs')
  oldids=per_site.setdefault(key[0],set());need(not oldids.intersection(ids),'same true source seed transported twice');oldids.update(ids)
 need(all(len(x)==(135 if rho else 3)for x in per_site.values())and len(per_site)==len(sel),'actual old real representative seed counts differ')
 seedw=[]
 for i in (next(iter(sel)),next(reversed(sel))):
  x=next(z for z in sr['source_real_seed_local_and_world_batch_receipts']if z['source_site']==i);f=x['exact_original_source_local_exit_clear_frame'];ob=world_seed[i,f];v=sel[i]['variant'];p=seed_donors[v];scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();M=tuple(tuple(a for a in row)for row in old[i].evaluated_get(dg).matrix_world);need(max(abs(a-b)for r0,r1 in zip(M,x['actual_original_native_owner_world_matrix'])for a,b in zip(r0,r1))<3e-6,'actual old original fruit donor native release world transform differs');pts=actual_world_points(ob,bpy)
  expect=[]
  for j in x['source_batch_true_original_seed_ids']:
   seed=p['seeds'][j];key=(seed.get('source_original_capsule_id',0),seed['source_locule_id'],seed['source_seed_id']);C,P,pp=actual_source_seed_world_launch(seed,p['paths'][key],M);expect.extend(pp)
  need(len(pts)==len(ob.data.vertices)==len(expect)and max(math.dist(p,q)for p,q in zip(pts,expect))<3e-6 and max(math.dist(p,tuple(q.co))for p,q in zip(pts,ob.data.vertices))<3e-6,'actual real seed source local exit to world initial handoff shape changed')
  ae=local_seed[i].evaluated_get(dg);am=ae.to_mesh()
  try:
   attached={q.value for q in am.attributes[seeds.A['seed']].data}if am.vertices else set();need(not attached.intersection(x['source_batch_true_original_seed_ids']),'actual local/world original seed duplicate at exact clearance frame')
  finally:ae.to_mesh_clear()
  scene.frame_set(720);bpy.context.view_layer.update();parts=actual_world_points(ob,bpy);clear=min(q[2]-actual_grade(q[0],q[1])for q in parts);need(-3e-6<=clear<3e-6 and all(q[2]>=actual_grade(q[0],q[1])-3e-6 for q in parts),'actual true source seed ground contact differs');seedw.append(dict(original_site=i,source_actual_world_seed_mesh_coinitial_and_landed=True,actual_ground_contact_m=clear))
 return dict(species=slug,actual_new_woody_shell_original_source_actor_sites=len(sel),actual_all_original_intact_source_shell_closed_exterior_maps=mesh_w,actual_native_same_original_world_shell_handoff_and_ground_witnesses=witness,actual_whole_original_seed_batch_id_count=len(world_seed),actual_all_real_representative_seed_source_site_counts_verified=True,actual_representative_native_world_seed_initial_and_ground_witnesses=seedw,external_native_collision_and_direct_visual_still_required=True)
