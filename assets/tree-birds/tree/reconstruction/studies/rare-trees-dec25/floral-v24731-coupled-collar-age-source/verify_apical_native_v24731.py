"""Future independent V2421 stock geometry verification extension.
No native run here. Uses exact authored source functions for deterministic
finite source donor/plan reconstruction, then reads real Blender objects,
curve tracks, stored ledger, evaluated subdivision, soil contact, actual
mesh positions, and independent real phenology. No tolerance/cap change or
image claims. Call only from a separately reviewed native reopen recipe.
"""
import hashlib,json,math
from mathutils import Vector,Quaternion
from apical_node_plan import plan_leader_nodes,surface_plan,sample_curve
from limit_support_track import native_limit_tracks
from apical_native_organs_v244 import make_leaf_donor,make_vegetative_meristem
from animation_plan import pioneer_rows,scale_rows,visibility_rows
from branch_flush_plan import target as is_branch_flush_target,candidate_rows as branch_flush_rows
from organs_traced import pioneer_geo
from surface_floor import MeshGrade

def need(x,msg):
 if not x:raise RuntimeError(msg)

# Blender 4.3 bNode.label is SDNA char[64] (63 UTF-8 payload bytes + NUL).
# Exact actual native Cam data proved this literal truncates to the string
# below, with all six real material link graphs intact. Require the exact
# stored truncated label AND the entire actual color graph, not a fuzzy
# prefix check or weakened label/linked-input-only condition.
FULL_GROW_LABEL='Actual new leaf unfolds pale and matures to original dark source leaf'
STORED_GROW_LABEL='Actual new leaf unfolds pale and matures to original dark sourc'
assert len(FULL_GROW_LABEL)==69 and FULL_GROW_LABEL[:63]==STORED_GROW_LABEL and len(STORED_GROW_LABEL)==63

def color_layer_proof(actual,original,young):
 nd=actual.node_tree.nodes;old=original.node_tree.nodes
 grows=[x for x in nd if x.label==STORED_GROW_LABEL]
 need(len(grows)==2 and all(n.bl_idname=='ShaderNodeMixRGB' and n.blend_type=='MIX' for n in grows),'actual two real recent-growth native color layers absent')
 expected_young=tuple(float(v)for v in young.diffuse_color)
 rgb=(0x6d,0x8b,0x3b);vals=[v/255 for v in rgb];source_young=tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals)+(1.,)
 need(max(abs(a-b)for a,b in zip(source_young,expected_young))<3e-6,'actual original young leaf source RGB differs')
 def input_source(s):
  need(s.is_linked and len(s.links)==1,'actual native color input link missing/ambiguous')
  a=s.links[0];need(a.to_socket==s and a.is_valid,'actual native input link points to wrong socket');return a.from_node,a.from_socket
 def output_destination(s):
  need(s.is_linked and len(s.links)==1,'actual native shader output missing/ambiguous')
  a=s.links[0];need(a.from_socket==s and a.is_valid,'actual native shader output link invalid');return a.to_node,a.to_socket
 def original_color_socket(which,port):
  n=[v for v in old if v.bl_idname==which];need(len(n)==1,'original mature donor actual color source missing');return n[0].inputs[port]
 result=[]
 for grow in grows:
  rgb,gs=input_source(grow.inputs[0]);need(rgb.bl_idname=='ShaderNodeSeparateColor' and rgb.mode=='RGB' and gs==rgb.outputs['Green'],'actual growth factor not exact native chronological Green socket')
  oi,os=input_source(rgb.inputs['Color']);need(oi.bl_idname=='ShaderNodeObjectInfo' and oi.label=='Juvenile leaf chronological tissue age' and os==oi.outputs['Color'],'actual chronological Green source not native object age color')
  need(not grow.inputs[1].is_linked and max(abs(float(a)-b)for a,b in zip(grow.inputs[1].default_value,source_young))<3e-6,'actual pale source leaf color material differs')
  sen,ss=output_destination(grow.outputs['Color']);need(sen.bl_idname=='ShaderNodeMixRGB' and sen.blend_type=='MIX' and sen.label=='Gradual low-shade evergreen leaf senescence' and ss==sen.inputs[1],'actual young material layer not correctly connected to original senescent color input')
  rr,rs=input_source(sen.inputs[0]);need(rr==rgb and rs==rr.outputs['Red'],'actual senescence factor is not native Red of same object color')
  surface,port=output_destination(sen.outputs['Color']);pair=(surface.bl_idname,port.name)
  need(pair in (('ShaderNodeBsdfPrincipled','Base Color'),('ShaderNodeBsdfTranslucent','Color')) and port==surface.inputs[port.name],'actual age color not connected to real surface shader input')
  donor=original_color_socket(*pair)
  if donor.is_linked:
   old_node,old_socket=input_source(donor);new_node,new_socket=input_source(grow.inputs[2])
   need(new_node.bl_idname==old_node.bl_idname=='ShaderNodeValToRGB' and new_node.label==old_node.label and new_node.name==old_node.name and new_socket.name==old_socket.name=='Color','actual original mature native texture source not retained under local age blend')
   aa,bb=new_node.color_ramp,old_node.color_ramp
   need(aa.interpolation==bb.interpolation and len(aa.elements)==len(bb.elements) and all(abs(float(x.position)-float(y.position))<2e-6 and max(abs(float(a)-float(b))for a,b in zip(x.color,y.color))<3e-6 for x,y in zip(aa.elements,bb.elements)),'actual original mature native texture colors/positions changed')
   mode='actual original mature color ramp retained'
  else:
   need(not grow.inputs[2].is_linked and max(abs(float(a)-float(b))for a,b in zip(grow.inputs[2].default_value,donor.default_value))<3e-6,'actual original transmitted mature color default not retained')
   mode='actual original mature transmitted default retained'
  result.append(dict(actual_stored_node_label=grow.label,actual_native_green_juvenile_color_factor=True,actual_native_red_senescence_factor=True,actual_pale_source_rgba=list(source_young),actual_native_surface_type=pair[0],actual_native_surface_color_input=pair[1],original_mature_color_source=mode))
 need({(x['actual_native_surface_type'],x['actual_native_surface_color_input'])for x in result}=={('ShaderNodeBsdfPrincipled','Base Color'),('ShaderNodeBsdfTranslucent','Color')},'actual genuine reflected and transmitted chronological color layers both required')
 return result

from physical_apical_emergence_pitch_v24731 import display_node,exact_new_opening_source

def verify_actual_apical_nodes(bpy,scene,cfg,axes,sites,slug,skin,core,soil,terrain_model,grid):
 rho=slug.startswith('rho');planned,old=plan_leader_nodes(cfg,axes,sites,slug);nodes,omitted=surface_plan(skin,planned);source={n['id']:n for n in nodes};legacy={i for i,q in old}
 expected_count=100 if rho else 44
 need(len(legacy)==18 and len(source)==expected_count and len(omitted)==(12 if rho else 3),'measured species leaf-node/collar counts changed')
 wanted=dict(species=slug,old_main_leader_pioneer_sites=sorted(legacy),active_nodes=nodes,omitted_collar_nodes=omitted)
 text=bpy.data.texts['V242 apical emergence node ledger.json']
 canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
 actual=json.loads(text.as_string());digest=hashlib.sha256(canon(wanted).encode()).hexdigest()
 need(canon(actual)==canon(wanted) and scene['v242_apical_node_ledger_sha256']==digest and not text.use_module,'complete independent measured apical ledger differs')
 # Original exact source ledger preserved; this actual source revision
 # changes only three explicitly evidenced early Cam display opening angles.
 source={i:display_node(n,slug)for i,n in source.items()}
 need(scene.get('v246_actual_early_apical_display_pose_overlay') is True and scene['v246_actual_early_pose_overlay_count']==(0 if rho else 3),'actual original V246 source pose-only emergence marker differs')
 need(scene.get('v24731_actual_early_pose_overlay') is True and scene['v24731_new_early_pose_overlay_count']==(0 if rho else 5),'actual new coupled-cambium early species physical opening source marker absent')
 if not rho:exact_new_opening_source()

 owner={int(o.name.split()[2]):o for o in scene.objects if o.name.startswith('Shoot seat ')}
 old_display={int(o.name.split()[-1]):o for o in scene.objects if o.name.startswith('Juvenile pioneer foliage ')}
 need(set(old_display)=={i for i,q in enumerate(sites) if q.get('interim')}-legacy and all(owner[i].get('v242_legacy_leader_pioneer_display_replaced') for i in legacy),'old main-axis display identity/retained nonleader pioneer mismatch')
 supports={int(o['v242_actual_apical_node']):o for o in scene.objects if o.get('v242_actual_apical_node') is not None}
 leaves={int(o['v242_leaf_id']):o for o in scene.objects if o.name.startswith('V242 attached actual leader leaf ')}
 fallen={int(o['v242_leaf_id']):o for o in scene.objects if o.name.startswith('V242 fallen actual leader leaf ')}
 need(set(supports)==set(leaves)==set(fallen)==set(source),'real new native support/leaf/fallen objects not exactly the measured intact-node set')
 need(sum(o.name.startswith('V242 apical real node ') for o in scene.objects)==sum(o.name.startswith('V242 attached actual leader leaf ') for o in scene.objects)==sum(o.name.startswith('V242 fallen actual leader leaf ') for o in scene.objects)==expected_count,'duplicate/missing actual source node objects')
 # Native old foliage donor material order is the exact same author list.
 donor=bpy.data.meshes[slug+' | shoot foliage 0'];materials=list(donor.materials);M={m.name:i for i,m in enumerate(materials)}
 validated_color_materials={}
 def mesh_proof(mesh,geo,aged):
  need(len(mesh.vertices)==len(geo.v) and len(mesh.polygons)==len(geo.f),'native organ surface topology count differs')
  err=max(math.dist(tuple(v.co),q) for v,q in zip(mesh.vertices,geo.v))
  need(err<3e-7 and all(tuple(p.vertices)==f and p.material_index==m and p.use_smooth for p,f,m in zip(mesh.polygons,geo.f,geo.mi)),'native leaf surface/source equality differs')
  for i in set(geo.mi):
   actual=mesh.materials[i]
   need(actual and (actual.get('v24_juvenile_aging_source_material')==materials[i].name and actual.get('v242_new_leaf_maturation') if aged else actual==materials[i]),'real native tissue material identity differs')
   if aged and materials[i].name in ('leaf_dark','leaf_green','leaf_deep'):
    k=actual.name
    if k not in validated_color_materials:
     validated_color_materials[k]=dict(native_material_name=k,original_mature_material_name=materials[i].name,actual_native_layers=color_layer_proof(actual,materials[i],bpy.data.materials['leaf_new']))
  return err
 def fc(o,prop,i):
  a=[f for f in o.animation_data.action.fcurves if f.data_path==prop and f.array_index==i];need(len(a)==1,'native action channel missing '+prop);return a[0]
 def ev(o,prop,f,n):return tuple(float(fc(o,prop,i).evaluate(f)) for i in range(n))
 def hidden(o,f):return fc(o,'hide_render',0).evaluate(f)>.5
 frames=list(core['shape_source_frames']);keys=core.data.shape_keys.key_blocks
 corrected_tracks,corrected_proof=native_limit_tracks(core,skin,nodes,axes)
 need(scene.get('v244_actual_limit_surface_seats') is True and scene.get('v244_physical_support_sample_count')==sum(x['source_support_samples'] for x in corrected_proof.values()),'native physical stock-limit support source proof missing')
 errs=dict(max_body_support_track_error_m=0.,max_native_leaf_vertex_error_m=0.,max_native_leaf_scale_track_error=0.,max_native_detached_position_error_m=0.,max_native_handoff_orientation_track_error_rad=0.)
 # Existing native nonleader cohorts are still the same exact real finite
 # pioneer donor geometry and actual owner source sites. Only the explicit
 # eligible early expansion schedule changes; every other original track,
 # old prebirth and mature/fade behavior remains independently checked.
 legacy_donor_errors={}
 for variant in range(8):
  gm=bpy.data.meshes[slug+' | pioneer leaf %d'%variant];geo=pioneer_geo(rho,cfg,variant,M)
  legacy_donor_errors[variant]=mesh_proof(gm,geo,False)
 changed_branch_source={}
 for i,q in enumerate(sites):
  if i not in old_display:continue
  o=old_display[i];axis=axes[q['axis']];changed=is_branch_flush_target(axis,q);prior=scale_rows(pioneer_rows(q));sc=scale_rows(branch_flush_rows(axis,q,rho)) if changed else prior
  need(o.parent==owner[i] and o.data==bpy.data.meshes[slug+' | pioneer leaf %d'%q['variant']] and all(max(abs(v-t)for v in ev(o,'scale',f,3))<3e-6 for f,t in sc) and all(hidden(o,f)==bool(h)for f,h in visibility_rows(sc)),'nonleader actual pioneer donor identity or native exact source schedule differs')
  if changed:
   need(o.get('v243_existing_branch_flush_source_site')==i and all(sample_curve(sc,f)==sample_curve(prior,f)for f in (1,q['birth']-1,q['birth']+30,q['fade_start'],q['fade_end'],720)),'actual changed original branch leaf clock outside intended earlier expansion')
   changed_branch_source[i]=sc
  else:need(o.get('v243_existing_branch_flush_source_site') is None,'non-target legacy branch cohort changed')
 need(len(changed_branch_source)==(1623 if rho else 1555),'actual native targeted original branch flush site population mismatch')
 branch_native_stage_counts={}
 # Actual leaf/rested tissue identity and all native key curves are verified
 # without stepping through thousands of full native dependency-graph states.
 for i,n in sorted(source.items()):
  sup=supports[i];at=leaves[i];fall=fallen[i];drop=n['abscission_frame'];land=int(fall['v242_landing_frame'])
  need(sup.parent is None and at.parent==sup and fall.parent is None and at.data==fall.data and tuple(at.location)==(0.,0.,0.) and sup['source_axis_id']==0 and abs(sup['source_arc_station']-n['station'])<1e-7 and sup['v242_original_leader_pioneer_site']==(-1 if n['original_leader_pioneer_site'] is None else n['original_leader_pioneer_site']),'actual surface support source identity differs')
  need(tuple(sup['v242_triangle_indices'])==tuple(n['triangle_indices']) and max(abs(x-y) for x,y in zip(sup['v242_triangle_weights'],n['barycentric_weights']))<1e-8,'native support barycentric identity mismatch')
  need((sup.rotation_quaternion@Vector((1,0,0))-Vector(n['actual_radial_direction'])).length<2e-6,'native support radial basis mismatch')
  proof=corrected_proof[i];track=corrected_tracks[i]
  need(sup.get('v244_actual_limit_surface_seat') is True and sup.get('v244_source_tissue_track_samples')==len(track) and abs(sup.get('v244_source_limit_body_inset_min_m')-proof['minimum_local_true_bark_inset_m'])<1e-10 and abs(sup.get('v244_source_limit_body_inset_max_m')-proof['maximum_local_true_bark_inset_m'])<1e-10,'native exact corrected physical support identity differs')
  # All new true measured native tissue keys at each visible integer frame
  # plus the unchanged original hidden/keyframe schedule are compared.
  # Retain exact 3um curve equality; independent physical actual evaluated
  # ray gates below remain 0.1–18mm and true leaf exterior reach >2.5mm.
  for j in range(3):
   pts=fc(sup,'location',j).keyframe_points
   need(len(pts)==len(track) and all(abs(float(k.co.x)-f)<1e-6 and abs(float(k.co.y)-q[j])<3e-6 and k.interpolation=='LINEAR' for k,(f,q) in zip(pts,track)),'native physical limit support key schedule/coordinates differ')
  for f,q in track:
   e=math.dist(ev(sup,'location',f,3),q);need(e<3e-6,'native actual support differs from independent exact smoothed physical tissue source');errs['max_body_support_track_error_m']=max(errs['max_body_support_track_error_m'],e)
  g=make_leaf_donor(cfg,rho,n,M);e=mesh_proof(at.data,g,True);errs['max_native_leaf_vertex_error_m']=max(errs['max_native_leaf_vertex_error_m'],e)
  # All true leaf pivots are actual first petiole ring means at the
  # source node, and their finite blade/vein surfaces are not float planes.
  need(max(abs(sum(v.co[k] for v in at.data.vertices[:6])/6) for k in range(3))<2e-7,'first petiole insertion geometry not centered at support')
  need(at['v242_leaf_emergence_frame']==n['emergence_frame'] and at['v242_leaf_full_frame']==n['full_frame'] and at['v242_abscission_frame']==fall['v242_abscission_frame']==drop and fall['v242_source_support_name']==sup.name and n['emergence_frame']<=axes[0].end and drop<365 and drop+10<land<365,'source emergence/abscission/landing source clock changed')
  sc=scale_rows(n['attached_scale_rows'])
  for f,w in sc:
   e=max(abs(x-w) for x in ev(at,'scale',f,3));need(e<3e-6,'native individual real blade expansion track differs');errs['max_native_leaf_scale_track_error']=max(errs['max_native_leaf_scale_track_error'],e)
  for f,h in visibility_rows(sc):need(hidden(at,f)==bool(h),'native individual attached state differs')
  for f,p in n['attached_pitch_rows']:need(abs(ev(at,'rotation_euler',f,3)[1]-p)<2e-6,'native real leaf opening orientation track differs')
  need(not hidden(at,drop-1) and hidden(at,drop) and hidden(fall,drop-1) and not hidden(fall,drop) and not hidden(fall,720) and hidden(at,365) and hidden(at,648) and hidden(at,720),'native genuine staggered full-size handoff state differs')
  need(all(abs(x-1)<2e-6 for x in ev(at,'scale',drop-1,3)+ev(fall,'scale',drop,3)+ev(fall,'scale',720,3)),'real leaf shrinks or reappears at handoff')
  need(ev(at,'color',n['emergence_frame'],4)[1]<.01 and ev(at,'color',n['full_frame'],4)[1]>.99 and ev(at,'color',drop-1,4)[0]>.58 and ev(fall,'color',720,4)[0]>.9,'real pale expanding mature/senescent tissue clock differs')
  tr=math.dist(ev(sup,'location',drop,3),ev(fall,'location',drop,3));need(tr<3e-6 and max(abs(x) for x in ev(at,'rotation_euler',drop,3)+ev(at,'delta_rotation_euler',drop,3))<2e-6,'native attached/detached world pose source mismatch')
  rot=sup.rotation_quaternion.normalized().rotation_difference(Quaternion(ev(fall,'rotation_quaternion',drop,4)).normalized()).angle;rot=min(rot,2*math.pi-rot)
  need(rot<5e-5,'native detached source orientation mismatch');errs['max_native_detached_position_error_m']=max(errs['max_native_detached_position_error_m'],tr);errs['max_native_handoff_orientation_track_error_rad']=max(errs['max_native_handoff_orientation_track_error_rad'],rot)
  need(math.dist(ev(fall,'location',land,3),ev(fall,'location',720,3))<3e-6,'actual fallen native leaf does not retain grounded location')
 # Exact native meristem real finite scales and leaf sheaths vs source; verify
 # native active timing and independent actual advancement source geometry.
 bud=scene.objects['Advancing main apical vegetative bud'];budgeo=make_vegetative_meristem(cfg,rho,M,Vector)
 need(bud['attached_axis']==0 and budgeo.leaf_count==(3 if rho else 2),'native actual species bud structure missing')
 bud_err=mesh_proof(bud.data,budgeo,False)
 need(all(not hidden(bud,f) for f in (1,85,180,205)) and hidden(bud,365) and hidden(bud,720),'actual active apical bud lifecycle changed')
 # Independent source and actual native evaluated early visible anatomy.
 # At f180 specifically witness real inserted petioles against actual native
 # subdivided living surface, plus source-vs-native visible leaf census.
 witnesses=[];counts={}
 from plant_graph import ArcPath,length_fraction
 arc=ArcPath(axes[0].points,axes[0].radii)
 for f in (140,180,205):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c=core.evaluated_get(dg);im=c.matrix_world.inverted();visible=[]
  for i,n in source.items():
   e=leaves[i].evaluated_get(dg);p=sample_curve(scale_rows(n['attached_scale_rows']),f)
   need(abs(e.scale.x-p)<3e-6,'actual evaluated native apical scale differs')
   if e.hide_render or e.scale.x<=.05:continue
   visible.append(i);sup=supports[i].evaluated_get(dg);origin=sup.matrix_world.translation;need((e.matrix_world.translation-origin).length<3e-6,'native leaf separated from actual growing support')
   rad=Vector(n['actual_radial_direction']).normalized();loc=im@(origin+rad*.04);direction=(im.to_3x3()@(-rad)).normalized()
   ok,co,no,fi=c.ray_cast(loc,direction,distance=.078);need(ok,'actual visible petiole has no native subdivided bark intersection')
   bark=c.matrix_world@co;depth=(bark-origin).dot(rad)
   # Same physical tolerance as preceding independently verified V241
   # lateral model. Do not accept an exposed floating source pivot.
   need(.0001<=depth<=.018,('actual visible leaf insertion depth unsafe',i,f,depth))
   # Verify actual blade/petiole exterior reach rather than empty anchor.
   g=leaves[i].data;tip=max(((e.matrix_world@v.co-bark).dot(rad) for v in g.vertices),default=0.)
   need(tip>.0025,('actual leaf remains buried/degenerate',i,f,tip))
   witnesses.append(dict(node_id=i,frame=f,native_inserted_depth_m=depth,native_exterior_leaf_extent_m=tip))
  expected={i for i,n in source.items() if sample_curve(scale_rows(n['attached_scale_rows']),f)>.05}
  need(set(visible)==expected,'actual evaluated apical leaf census differs')
  substantial=[source[i]['station'] for i in visible if leaves[i].evaluated_get(dg).scale.x>.45]
  old_substantial=[q['station'] for i,q in old if sample_curve(scale_rows(pioneer_rows(q)),f)>.45]
  need(substantial and old_substantial,'native early apical coverage measurement unavailable')
  front=length_fraction(axes[0],f);gap=(front-max(substantial))*arc.length;oldgap=(front-max(old_substantial))*arc.length
  need(gap>=-1e-7 and gap<oldgap,'actual new emerging source ape​x did not improve over measured old leaf gap')
  counts[str(f)]=dict(actual_individual_visible=len(visible),actual_individual_substantial_count=len(substantial),measured_current_source_front=front,actual_native_highest_substantial_arc_gap_m=gap,old_exact_source_gap_m=oldgap)
  # Actual complete native new early clock and visible substantial source
  # census on existing nonleader sections, evaluated at same real stage.
  branch_actual=0;branch_expected=0
  for j,track in changed_branch_source.items():
   ev0=old_display[j].evaluated_get(dg);want=sample_curve(track,f);need(abs(float(ev0.scale.x)-want)<3e-6,'actual evaluated native early branch source scale differs')
   if want>.45:need(not ev0.hide_render,'actual reached substantial branch leaf hidden unexpectedly')
   branch_expected+=want>.45;branch_actual+=not ev0.hide_render and ev0.scale.x>.45
  need(branch_actual==branch_expected,'actual native existing early branch foliage count differs from exact candidate source')
  if f==180:need(branch_actual==(272 if rho else 396),'actual f180 branch source substantial cohort improvement differs from earlier pure proof')
  branch_native_stage_counts[str(f)]=dict(actual_existing_substantial_native_branch_cohorts=branch_actual,exact_expected_source_cohorts=branch_expected,new_leaf_instances=0)
 # Additional actual first-emergence physical witnesses: no reduced
 # insertion/exterior gate, no hidden/source angle-only success.
 earliest=[];new_earliest=[]
 if not rho:
  for i in (1,25,40,5,13,16,32,36):
   n=source[i];f=n['emergence_frame'];scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c=core.evaluated_get(dg);im=c.matrix_world.inverted()
   e=leaves[i].evaluated_get(dg);sup=supports[i].evaluated_get(dg);origin=sup.matrix_world.translation
   need(not e.hide_render and e.scale.x>.05 and (e.matrix_world.translation-origin).length<3e-6,'actual new first leaf emergence pose absent')
   rad=Vector(n['actual_radial_direction']).normalized();loc=im@(origin+rad*.04);direction=(im.to_3x3()@(-rad)).normalized()
   ok,co,no,fi=c.ray_cast(loc,direction,distance=.078);need(ok,'actual new first native leaf emergence no stock wood surface');
   bark=c.matrix_world@co;depth=(bark-origin).dot(rad)
   tip=max(((e.matrix_world@v.co-bark).dot(rad)for v in leaves[i].data.vertices),default=0.)
   need(.0001<=depth<=.018 and tip>.0025,('actual new first real opening physical native leaf unsupported or buried',i,f,depth,tip))
   (earliest if i in (1,25,40) else new_earliest).append(dict(node_id=i,source_frame=f,actual_early_individual_pose_rad=ev(leaves[i],'rotation_euler',f,3)[1],actual_native_inserted_depth_m=depth,actual_native_exterior_leaf_extent_m=tip))
 # Real full world transformation at two separated abscission events; all
 # pairs already verified by independent exact native FCurve evaluation.
 choices=(min(source.values(),key=lambda n:(n['abscission_frame'],n['id'])),max(source.values(),key=lambda n:(n['abscission_frame'],n['id'])))
 hands=[]
 for n in choices:
  i=n['id'];f=n['abscission_frame'];scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();a=leaves[i].evaluated_get(dg);b=fallen[i].evaluated_get(dg)
  e=(a.matrix_world.translation-b.matrix_world.translation).length;rot=a.matrix_world.to_quaternion().rotation_difference(b.matrix_world.to_quaternion()).angle;rot=min(rot,2*math.pi-rot)
  need(a.hide_render and not b.hide_render and e<5e-6 and rot<5e-5,'actual evaluated native abscission pose discontinuity')
  hands.append(dict(node_id=i,frame=f,native_world_translation_error_m=e,native_world_orientation_error_rad=rot))
 # Each real native landed leaf checked against independent native mesh-grade
 # and actual evaluated terrain ray intersection (not just authored location).
 scene.frame_set(365);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 grade=MeshGrade(grid,[tuple(v.co) for v in soil.data.vertices]);so=soil.evaluated_get(dg);im=so.matrix_world.inverted();down=(im.to_3x3()@Vector((0,0,-1))).normalized()
 contacts=[]
 for i,fall in sorted(fallen.items()):
  a=leaves[i].evaluated_get(dg);e=fall.evaluated_get(dg);need(a.hide_render and not e.hide_render and abs(e.scale.x-1.)<1e-6,'actual adult leaf handoff state incorrect')
  rows=[]
  for v in e.data.vertices:
   p=e.matrix_world@v.co;lo,hi=grade.pair(p.x,p.y);rows.append((p.z-lo,p.z-hi,p))
  need(min(x[1] for x in rows)>-.003,'actual native dropped leaf buries blade')
  clear=[]
  for lo,hi,p in sorted(rows,key=lambda t:t[0])[:5]:
   hit,co,no,k=so.ray_cast(im@Vector((p.x,p.y,20)),down);need(hit,'actual dropped leaf no local native ground');clear.append(p.z-(so.matrix_world@co).z)
  best=min(clear);need(-.003<=best<=.0009,'actual native landed leaf lacks soil contact')
  contacts.append(dict(node_id=i,actual_native_ground_ray_samples=len(clear),minimum_actual_soil_clearance_m=best))
 need({v['original_mature_material_name']for v in validated_color_materials.values()}=={'leaf_dark','leaf_green','leaf_deep'},'actual original three native leaf-tone chronological tissue materials not all independently checked')
 return dict(actual_v246_early_cam_emergence_physical_witnesses=earliest,actual_v24731_new_early_cam_emergence_physical_witnesses=new_earliest,actual_native_existing_branch_flush_source_count=len(changed_branch_source),actual_native_original_pioneer_donor_source_max_vertex_errors_m=legacy_donor_errors,actual_native_existing_branch_flush_stage_counts=branch_native_stage_counts,actual_native_chronological_color_materials=sorted(validated_color_materials.values(),key=lambda v:v['native_material_name']),scope='Actual stock-native scene topology, source curves, physical growing petiole insertion, real abscission and ground contact; not a render or optical claim.',exact_apical_ledger_sha256=digest,source_legacy_main_display_count=len(legacy),real_native_nodes=len(source),actual_attached_leaf_objects=len(leaves),actual_fallen_leaf_objects=len(fallen),omitted_collar_source_nodes=len(omitted),native_meristem_vertices=len(bud.data.vertices),native_meristem_max_source_vertex_error_m=bud_err,actual_visible_native_stage_counts=counts,actual_native_inserted_petiole_witnesses=witnesses,actual_native_abscission_witnesses=hands,actual_native_grounded_leaf_contacts=contacts,errors=errs)
