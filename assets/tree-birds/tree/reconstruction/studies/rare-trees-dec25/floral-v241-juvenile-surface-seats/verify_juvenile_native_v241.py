"""Independent V2.4 juvenile addition verification, called only from native
read-only verifier under a subsequently reviewed guard. Existing V2.3
canonical geometry and phenology checks remain outside this addition.
"""
import math
from mathutils import Vector,Quaternion
from organs_traced import Geo,foliage_geo
from juvenile_living_organs_v241 import split_donor,leaf_plan,wood_growth
from animation_plan import scale_rows
from surface_floor import MeshGrade

def verify_native_juvenile(bpy,scene,cfg,axes,sites,slug,soil,terrain_model,grid):
 rho=slug.startswith('rhodo');juvs={i:q for i,q in enumerate(sites) if q.get('juvenile')}
 assert len(juvs)==6 and scene.get('v24_juvenile_persistence_model')
 wo={int(o['juvenile_site']):o for o in scene.objects if o.get('v24_persistent_juvenile_wood')}
 aa={(int(o['juvenile_site']),int(o['juvenile_leaf'])):o for o in scene.objects if o.name.startswith('V24 attached juvenile leaf ')}
 ff={(int(o['juvenile_site']),int(o['juvenile_leaf'])):o for o in scene.objects if o.name.startswith('V24 fallen juvenile leaf ')}
 assert set(wo)==set(juvs) and set(aa)==set(ff) and len(aa)==(135 if rho else 56)
 def data_error(mesh,geo,materials,age=False):
  assert len(mesh.vertices)==len(geo.v) and len(mesh.polygons)==len(geo.f)
  err=max(math.dist(tuple(v.co),q) for v,q in zip(mesh.vertices,geo.v));assert err<3e-7
  assert all(tuple(p.vertices)==f and p.material_index==m and p.use_smooth for p,f,m in zip(mesh.polygons,geo.f,geo.mi))
  for index in set(geo.mi):
   actual=mesh.materials[index]
   assert actual and (actual.get('v24_juvenile_aging_source_material')==materials[index].name if age else actual==materials[index]),'wrong real source material slot'
  return err
 models={}
 for variant in sorted({q['variant'] for q in juvs.values()}):
  donor=bpy.data.meshes[slug+' | shoot foliage %d'%variant]
  mats=list(donor.materials);M={m.name:i for i,m in enumerate(mats)}
  source,L=foliage_geo(rho,cfg,variant,M)
  donor_error=data_error(donor,source,mats)
  wg,leaves=split_donor(source,Geo,M,rho)
  models[variant]=(wg,leaves,L,mats,donor_error)
 def fcurve(o,prop,i):
  fs=[fc for fc in o.animation_data.action.fcurves if fc.data_path==prop and fc.array_index==i];assert len(fs)==1
  return fs[0]
 def ev(o,prop,f,n):return tuple(float(fcurve(o,prop,i).evaluate(f)) for i in range(n))
 def hidden(o,f):return fcurve(o,'hide_render',0).evaluate(f)>.5
 def matsource(o):return tuple(m.name if m else None for m in o.data.materials)
 grid_values=[tuple(v.co) for v in soil.data.vertices];grade=MeshGrade(grid,grid_values)
 errors=dict(max_original_donor_vertex_error_m=0.,max_partition_native_vertex_error_m=0.,max_native_pivot_track_error_m=0.,max_native_wood_growth_track_error=0.,max_handoff_source_fcurve_world_error_m=0.,max_actual_handoff_pose_error_m=0.,max_actual_landing_min_clearance_m=0.)
 proof=[];handoffs=[]
 for i,q in juvs.items():
  w=wo[i];wg,pieces,L,mats,donor_error=models[q['variant']]
  assert w.parent and w.parent.name=='V241 true juvenile surface seat %04d'%i and w.parent.get('v241_actual_surface_support') and tuple(w.location)==(0.,0.,0.)
  assert w.animation_data and w.animation_data.action and w.parent.animation_data
  errors['max_original_donor_vertex_error_m']=max(errors['max_original_donor_vertex_error_m'],donor_error)
  errors['max_partition_native_vertex_error_m']=max(errors['max_partition_native_vertex_error_m'],data_error(w.data,wg,mats))
  wrows=scale_rows(wood_growth(q))
  for f,v in wrows:
   e=max(abs(x-v) for x in ev(w,'scale',f,3));errors['max_native_wood_growth_track_error']=max(errors['max_native_wood_growth_track_error'],e);assert e<3e-6
  assert not hidden(w,720) and all(abs(x-1.)<1e-6 for x in ev(w,'scale',720,3))
  assert {x[1] for x in aa if x[0]==i}==set(range(len(pieces)))
  for j,p in enumerate(pieces):
   at=aa[(i,j)];fall=ff[(i,j)];plan=leaf_plan(q,p,j,len(pieces),L);drop=plan['drop'];land=int(fall['ground_contact_frame'])
   assert at.parent==w.parent and fall.parent is None and at.data==fall.data and matsource(at)==matsource(fall)
   assert int(at['abscission_frame'])==int(fall['abscission_frame'])==drop and int(at['complete_expansion_frame'])==plan['full']
   assert tuple(at['v24_pivot_m'])==tuple(fall['v24_source_local_pivot_m'])
   assert math.dist(tuple(at['v24_pivot_m']),p.pivot)<2e-7
   errors['max_partition_native_vertex_error_m']=max(errors['max_partition_native_vertex_error_m'],data_error(at.data,p.geo,mats,age=True))
   # Actual native action evaluated on every authored wood key and its
   # midpoint. Expected scaled pivot independent of the authored position track.
   fs=sorted({f for f,v in wrows}|{(x[0]+y[0])/2 for x,y in zip(wrows,wrows[1:])})
   for k in fs:
    current=ev(w,'scale',k,3);actual=ev(at,'location',k,3);e=math.dist(actual,tuple(current[n]*p.pivot[n] for n in range(3)))
    assert e<3e-6;errors['max_native_pivot_track_error_m']=max(errors['max_native_pivot_track_error_m'],e)
   assert not hidden(at,drop-1) and hidden(at,drop) and hidden(fall,drop-1) and not hidden(fall,drop)
   assert all(abs(x-1.)<2e-6 for x in ev(at,'scale',drop-1,3)) and all(abs(x-1.)<2e-6 for x in ev(fall,'scale',drop,3))
   assert all(abs(x-1.)<2e-6 for x in ev(fall,'scale',720,3)) and not hidden(fall,720)
   assert ev(at,'color',drop-1,4)[0]>.58 and ev(fall,'color',drop,4)[0]>.58 and ev(fall,'color',720,4)[0]>.90
   # The known native action's delta quaternion precedes base quaternion;
   # compare actual native falling FCurve world handoff to actual parent
   # source action, not only author metadata. A representative below checks
   # the real dependency-graph transform rather than this expected formula.
   base=w.parent.rotation_quaternion.normalized()
   dq=Quaternion(ev(w.parent,'delta_rotation_quaternion',drop,4)).normalized()
   theoretical=Vector(ev(w.parent,'location',drop,3))+(dq@base)@Vector(p.pivot)
   err=math.dist(ev(fall,'location',drop,3),theoretical)
   assert err<3e-6;errors['max_handoff_source_fcurve_world_error_m']=max(errors['max_handoff_source_fcurve_world_error_m'],err)
   assert land>drop+10 and land<=720
   handoffs.append((drop,i,j,at,fall))
  proof.append(dict(site_index=i,source_birth=q['birth'],native_wood_retained_at_frame720=True,actual_individual_leaf_count=len(pieces),source_variant=q['variant']))
 # Actual dependency-graph native handoff of one early and one late leaf,
 # entire native scene. The attached leaf is intentionally hidden at drop,
 # but the actual world position/rotation at that frame still exists exactly.
 witnesses=[]
 for drop,i,j,at,fall in (min(handoffs,key=lambda r:(r[0],r[1],r[2])),max(handoffs,key=lambda r:(r[0],r[1],r[2]))):
  scene.frame_set(drop);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  av=at.evaluated_get(dg);fv=fall.evaluated_get(dg)
  assert av.hide_render and not fv.hide_render
  err=(av.matrix_world.translation-fv.matrix_world.translation).length
  rot_err=av.matrix_world.to_quaternion().rotation_difference(fv.matrix_world.to_quaternion()).angle
  # Attached leaf hidden at precisely abscission with tiny scale; translation
  # and orientation, not its hidden miniature size, define the handoff.
  rot_err=min(rot_err,2*math.pi-rot_err)
  assert err<5e-6 and rot_err<5e-5
  errors['max_actual_handoff_pose_error_m']=max(errors['max_actual_handoff_pose_error_m'],err)
  witnesses.append(dict(site_index=i,leaf_index=j,actual_frame=drop,actual_world_translation_error_m=err,actual_orientation_error_rad=rot_err,attached_hidden_fallen_visible=True))
 # At 365 all fallen blades visible, full size, grounded in the existing
 # actual native soil. Test every blade's entire mesh against both source
 # triangle envelopes, then ray-witness its nearest actual contact vertices
 # using the independently checked actual native terrain.
 scene.frame_set(365);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 so=soil.evaluated_get(dg);im=so.matrix_world.inverted();down=(im.to_3x3()@Vector((0,0,-1))).normalized()
 def actual_ground(x,y):
  hit,co,no,k=so.ray_cast(im@Vector((x,y,20)),down);assert hit
  return (so.matrix_world@co).z
 assert all(not w.hide_render and abs(w.scale.x-1.)<1e-6 for w in wo.values())
 assert all(a.hide_render for a in aa.values()) and all(not x.hide_render and abs(x.scale.x-1.)<1e-6 for x in ff.values())
 native_contacts=[]
 for ident,fall in sorted(ff.items()):
  e=fall.evaluated_get(dg);rows=[]
  for v in e.data.vertices:
   p=e.matrix_world@v.co;lo,hi=grade.pair(p.x,p.y);rows.append((p.z-lo,p.z-hi,p))
  assert min(q[1] for q in rows)>-.003,'actual blade below source mesh-grade tolerance'
  cands=sorted(rows,key=lambda v:v[0])[:5]
  clear=[p.z-actual_ground(p.x,p.y) for lo,hi,p in cands];best=min(clear)
  assert -.003<=best<=.0009,('actual landed blade lacks soil contact',ident,clear)
  errors['max_actual_landing_min_clearance_m']=max(errors['max_actual_landing_min_clearance_m'],best)
  native_contacts.append(dict(site_index=ident[0],leaf_index=ident[1],native_contact_vertices_tested=len(clear),minimum_actual_soil_clearance_m=best))
 return dict(scope='Actual native juvenile wood, real individual source mesh & pivot tracks, staggered visibility handoff, two real evaluated poses and each fallen native actual soil contact. No rendered or app claim.',persistent_lower_wood_count=len(wo),native_attached_leaf_count=len(aa),native_fallen_leaf_count=len(ff),sites=proof,actual_handoff_witnesses=witnesses,actual_ground_contacts=native_contacts,errors=errors)
