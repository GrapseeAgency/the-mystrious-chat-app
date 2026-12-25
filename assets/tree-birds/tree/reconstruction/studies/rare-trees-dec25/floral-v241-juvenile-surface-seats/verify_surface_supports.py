"""Independent actual subdivided cambial contact verification for V2.4.1."""
from mathutils import Vector
from surface_seats import plan_surface_seats,seat_from_shape

def verify_actual_surface_supports(bpy,scene,cfg,axes,sites,slug,skin,core):
 assert scene.get('v241_surface_seat_model')
 plans={p['site_index']:p for p in plan_surface_seats(skin,sites,slug)}
 supports={int(o['juvenile_site']):o for o in scene.objects if o.get('v241_actual_surface_support')}
 wood={int(o['juvenile_site']):o for o in scene.objects if o.get('v241_true_surface_seated_shoot')}
 assert set(supports)==set(wood)==set(plans) and len(supports)==6
 keys=core.data.shape_keys.key_blocks;frames=list(core['shape_source_frames']);maxloc=0.
 for i,p in plans.items():
  supp=supports[i];twig=wood[i];source=scene.objects[supp['v241_original_graph_seat_name']]
  assert source.name.startswith('Shoot seat %04d |'%i) and source['parent_axis_id']==0
  assert (Vector(source.location)-Vector(sites[i]['point'])).length<2e-6
  assert supp.parent is None and twig.parent==supp and tuple(twig.location)==(0.,0.,0.)
  assert tuple(supp['v241_triangle_indices'])==p['triangle_indices'] and max(abs(a-b) for a,b in zip(supp['v241_triangle_weights'],p['barycentric_weights']))<1e-8
  assert (supp.rotation_quaternion@Vector((0,0,1))-Vector(p['ascending_lateral_direction'])).length<2e-6
  fcurves=[next(fc for fc in supp.animation_data.action.fcurves if fc.data_path=='location' and fc.array_index==j) for j in range(3)]
  assert all(len(fc.keyframe_points)==len(frames) for fc in fcurves)
  for f in frames:
   key=keys[0 if f==1 else 'Cambial tissue growth frame %04d'%f]
   class C:
    def __getitem__(self,k):return key.data[k].co
   q,_,_=seat_from_shape(p,C(),axes,f);actual=Vector(tuple(fc.evaluate(f) for fc in fcurves));err=(actual-Vector(q)).length;maxloc=max(maxloc,err);assert err<3e-6
 witnesses=[]
 for f in (85,180,365,720):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();actual_core=core.evaluated_get(dg)
  im=actual_core.matrix_world.inverted()
  for i,p in plans.items():
   supp=supports[i].evaluated_get(dg);twig=wood[i].evaluated_get(dg)
   if twig.hide_render or twig.scale.x<.02:continue
   origin=supp.matrix_world.translation;assert (twig.matrix_world.translation-origin).length<3e-6
   rad=Vector(p['radial_direction']).normalized()
   # True stock evaluated Catmull-Clark surface. Cast from outside toward
   # the actual seat on its known radial axis. The origin must be within
   # the physical cambium, not floating above the trunk or deep centerline.
   exterior=origin+rad*.035;loc=im@exterior;d=(im.to_3x3()@(-rad)).normalized()
   ok,co,no,fi=actual_core.ray_cast(loc,d,distance=.065);assert ok,('actual twig seat lacks trunk surface intersection',i,f)
   bark=actual_core.matrix_world@co;depth=(bark-origin).dot(rad)
   assert .0001<=depth<=.018,('actual twig physical insertion depth unsafe',i,f,depth)
   # Exact central donor terminal on the actually visible ascending twig
   # direction. The persisted mature shoot has true exterior branch travel.
   tip=twig.matrix_world@Vector((0,0,float(wood[i]['v241_shoot_length_m'])))
   extension=(tip-bark).dot(rad)
   if f>=180:assert extension>.045,('mature juvenile wood remains buried in trunk',i,f,extension)
   witnesses.append(dict(site_index=i,frame=f,physical_inserted_depth_m=depth,exterior_radial_tip_extension_m=extension,actual_visible_wood_scale=float(twig.scale.x),actual_native_trunk_surface_witness=True))
 assert sum(x['frame']==365 for x in witnesses)==6 and sum(x['frame']==720 for x in witnesses)==6 and sum(x['frame']==85 for x in witnesses)>=3
 scene.frame_set(365);bpy.context.view_layer.update()
 return dict(exact_existing_source_face_plans=len(plans),actual_native_cambial_support_track_max_error_m=maxloc,actual_subdivided_surface_contact_witnesses=witnesses,scope='Actual independent native shape-key support track and true stock evaluated subdivided cambial surface insertion; no image/photorealism/app claim.')
