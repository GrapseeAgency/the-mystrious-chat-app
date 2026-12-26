"""Future native V256 mature shell geometry source adapter. Genuine
metric old original outer shell positions/faces preserved at closed
endpoint, rigid basal valve movement, true original source material
drying and exact live-to-fallen same original actor geometry handoff.
Seed release source/math separately V256.1/2; root future native/optics
required. No worker bpy/native launch, not whole combined production.
"""
import sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
D=Path(__file__).resolve().parent;ROOT=D.parent;V256=ROOT/'floral-v256-true-species-fruit-dehiscence-source';V2561=ROOT/'floral-v2561-true-seed-release-corridor-source';sys.path.insert(0,str(V256));sys.path.insert(0,str(V2561));sys.path.insert(0,str(ROOT/'floral-v258-native-fixed-renewal-prep'))
from species_capsule_dehiscence import complete_source_capsule
from seed_exit_calendar import verified_seed_calendar
from native_fixed_renewal import pure_org,exact_keys,replace_keys,new_modifier_channel,bind_action,actual_slot,channel,mesh_digest
from exact_age_shader_source import age_material
from animation_plan import scale_rows,visibility_rows,smooth_rows
from chronological_flower_bud_source import corrected_flower_rows
from apical_node_plan import sample_curve
from source_seed_shell_handoff import physical_fall_pose,physical_pose_vertices,rotate
MOD='V256 true woody capsule valve hinge';DRY='V256 genuine woody capsule desiccation'
A={'pivot':'V256 original basal valve pivot','axis':'V256 true original hinge axis','angle':'V256 original rigid valve angle','source_v':'V256 actual old outer vertex id','source_f':'V256 actual old donor face id','valve':'V256 true capsule valve id'}
PINS={'camellia-japonica':'a22f71dc31fd0f168653db0ea12a8b2c0e6b4e56a1d6d355c13b5dac7a0ecdf0','rhododendron-arboreum':'ee223e8e3f1f6783ddd4c58cd72211775754dcba7dd980436cd8ba881f567051'}
CPINS={'camellia-japonica':'626fb4da9c8151aee002e28570e30d1c7052f7ee7abb385f5c9055de4072dbea','rhododendron-arboreum':'5621e9ee5d960a148ae8f869253585334efc05cd6fac8529f73521ba21fc1b0f'}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def shell_nodes(bpy):
 g=bpy.data.node_groups.new('V256 actual rigid woody pericarp valve dehiscence','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');f=g.interface.new_socket(name='True valve angle fraction',in_out='INPUT',socket_type='NodeSocketFloat');f.min_value=0.;f.max_value=1.;m=g.interface.new_socket(name='True woody shell dryness',in_out='INPUT',socket_type='NodeSocketFloat');m.min_value=0.;m.max_value=1.;n=g.nodes;l=g.links;i=n.new('NodeGroupInput');o=n.new('NodeGroupOutput')
 def attr(k,typ):
  q=n.new('GeometryNodeInputNamedAttribute');q.data_type=typ;q.inputs['Name'].default_value=A[k];return q.outputs['Attribute']
 pos=n.new('GeometryNodeInputPosition');a=n.new('ShaderNodeMath');a.operation='MULTIPLY';l.new(attr('angle','FLOAT'),a.inputs[0]);l.new(i.outputs['True valve angle fraction'],a.inputs[1]);r=n.new('ShaderNodeVectorRotate');r.rotation_type='AXIS_ANGLE';r.invert=False;l.new(pos.outputs['Position'],r.inputs['Vector']);l.new(attr('pivot','FLOAT_VECTOR'),r.inputs['Center']);l.new(attr('axis','FLOAT_VECTOR'),r.inputs['Axis']);l.new(a.outputs[0],r.inputs['Angle']);setp=n.new('GeometryNodeSetPosition');l.new(i.outputs['Geometry'],setp.inputs['Geometry']);l.new(r.outputs['Vector'],setp.inputs['Position']);d=n.new('GeometryNodeStoreNamedAttribute');d.domain='POINT';d.data_type='FLOAT';d.inputs['Name'].default_value=DRY;l.new(setp.outputs['Geometry'],d.inputs['Geometry']);l.new(i.outputs['True woody shell dryness'],d.inputs['Value']);l.new(d.outputs['Geometry'],o.inputs['Geometry']);return g,{'open':f.identifier,'dry':m.identifier}
def make_shell_mesh(bpy,old,shell,source_old,rho,v):
 # Exact old native donor float32 positions reused for every exterior
 # original source vertex, including split duplicates and fixed pedicel.
 p=[tuple(old.vertices[j].co)if j>=0 else q for j,q in zip(shell.source_vertices,shell.v)];me=bpy.data.meshes.new(old.name+' | V256 true woody valves');me.from_pydata(p,[],shell.faces);me.update()
 for m in old.materials:me.materials.append(m)
 inner=bpy.data.materials['capsule_suture'];me.materials.append(inner)
 me.polygons.foreach_set('material_index',shell.mi);me.polygons.foreach_set('use_smooth',[True]*len(shell.mi))
 piv=[];axis=[];angles=[]
 for i in shell.valve_id:
  h,z,a=shell.valve_hinges[i]if i>=0 else((0.,0.,0.),(0.,0.,1.),0.);piv.extend(h);axis.extend(z);angles.append(a)
 for name,typ,domain,values,prop in ((A['pivot'],'FLOAT_VECTOR','POINT',piv,'vector'),(A['axis'],'FLOAT_VECTOR','POINT',axis,'vector'),(A['angle'],'FLOAT','POINT',angles,'value'),(A['source_v'],'INT','POINT',shell.source_vertices,'value'),(A['source_f'],'INT','FACE',shell.source_faces,'value'),(A['valve'],'INT','POINT',shell.valve_id,'value')):
  q=me.attributes.new(name,typ,domain);q.data.foreach_set(prop,values)
 # All original exterior face vertex order and material mapping exact
 # before applying a separate true drying shader age. Old mesh retained.
 for oi,ni in shell.original_face_to_new.items():
  oldp=old.polygons[oi];np=me.polygons[ni];need(tuple(shell.source_vertices[i]for i in np.vertices)==tuple(oldp.vertices)and np.material_index==oldp.material_index and all(tuple(me.vertices[i].co)==tuple(old.vertices[j].co)for i,j in zip(np.vertices,oldp.vertices)),'actual original true capsule closed exterior float32 face changed')
 old.use_fake_user=True;return me
def dry_material_source(bpy,old,mesh,groups,mats):
 # Use actual original native material shader group blend. Cam old green
 # capsule goes to the actual old source woody brown suture shader;
 # Rhodo older capsule already has brown woody source, dries gradually.
 target=bpy.data.materials['capsule_suture'];ix={m.name:i for i,m in enumerate(old.materials)};mi=[p.material_index for p in mesh.polygons]
 for original in ('cam_capsule','rho_capsule'):
  if original not in ix or ix[original]not in mi:continue
  if original not in mats:
   mats[original]=age_material(bpy,old.materials[ix[original]],target,DRY,groups);mats[original].name='V256 real woody capsule dry phase '+original
  ma=mats[original];dest=len(mesh.materials);mesh.materials.append(ma);mi=[dest if j==ix[original]else j for j in mi]
 mesh.polygons.foreach_set('material_index',mi);mesh.update()
def make_native_shell_sources(bpy,scene,cfg,axes,sites,slug):
 rho=slug.startswith('rho');pp=V256/('actual-prior-'+slug+'-v256-true-capsule-dehiscence-proof.json');cp=V2561/('v2561-source-swept-seed-exit-'+slug+'.json');need(sha(pp)==PINS[slug]and sha(cp)==CPINS[slug],'exact prior true original source capsule/seed proof pins differ')
 pr=json.loads(pp.read_text());corridors=json.loads(cp.read_text());org=pure_org();act={int(o.name.split()[-1]):o for o in scene.objects if o.name.startswith('Fruit capsule ')};allf={i:s for i,s in enumerate(sites)if s['flower']};chosen={i:s for i,s in allf.items()if s['phase']<.32};need(set(act)==set(allf)and len(chosen)==pr['source_exact_previous_fruiting_site_id_count'],'actual old exact fruit actor identities differ')
 group,sids=shell_nodes(bpy);donors={};oldacts={};rows=[];mats={};groups={}
 for v in range(8):
  old=bpy.data.meshes[slug+' | capsule %d'%v];M={x.name:i for i,x in enumerate(old.materials)};og=org.fruit_geo(rho,cfg,v,M);shell,seeds,gp=complete_source_capsule(org,cfg,v,rho,M,len(M));vp=pr['source_true_per_variant_capsule_topology_and_seed_physics'][v];need(gp['source_exact_new_closed_and_open_geometry_sha256']==vp['source_exact_new_closed_and_open_geometry_sha256'] and gp['source_exact_seed_geometry_sha256']==vp['source_exact_seed_geometry_sha256'],'actual pinned old capsule donor geometry proof differs')
  need(len(old.vertices)==len(og.v)and len(old.polygons)==len(og.f)and max(math.dist(tuple(x.co),y)for x,y in zip(old.vertices,og.v))<3e-7 and all(tuple(p.vertices)==f and p.material_index==m for p,f,m in zip(old.polygons,og.f,og.mi)),'actual original native fruit donor geometry not same source')
  oldhash=mesh_digest(old);mesh=make_shell_mesh(bpy,old,shell,og,rho,v);dry_material_source(bpy,old,mesh,groups,mats);need(mesh_digest(old)==oldhash,'actual original old capsule donor mutated')
  donors[v]=dict(data=mesh,original=old,shell=shell,seeds=seeds,oldhash=oldhash,corridor=corridors['source_variant_actual_true_local_metric_clearance_proofs'][v])
 newcal={}
 for i,s in chosen.items():
  o=act[i];v=s['variant'];prior=donors[v];need(o.data==prior['original']and o.parent==scene.objects['Open flower %04d'%i].parent and not o.modifiers,'actual original old fruiting native source actor differs')
  b,c,f,e=corrected_flower_rows(s,rho);w=scale_rows(f);old=o.animation_data.action;name=old.name;slot=actual_slot(o)
  for k in range(3):exact_keys(channel(o,'scale',k),w,'LINEAR')
  exact_keys(channel(o,'hide_render'),visibility_rows(w),'CONSTANT')
  oldacts.setdefault(name,dig([[(x.data_path,x.array_index),[(float(k.co.x),float(k.co.y),k.interpolation)for k in x.keyframe_points]]for x in old.fcurves]));old.use_fake_user=True
  q=verified_seed_calendar(s,rho);newcal[i]=q;sc=q['source_capsule_metric_scale_keys'];de=q['source_shell_physical_abscission_frame']
  new=old.copy();new.name='V256 actual original fruit site clock %04d'%i;bind_action(o,new,slot);o.data=prior['data'];mod=o.modifiers.new(MOD,'NODES');mod.node_group=group
  mod[sids['open']]=0.;mod[sids['dry']]=0.
  for k in range(3):replace_keys(channel(o,'scale',k),sc,o,'LINEAR')
  # Exact true takeover at physical abscission: original donor still
  # holds metric size and existing actor retains local source transform;
  # world actor receives exact same native evaluated shape at same frame.
  vis=[(f,vis)for f,vis in visibility_rows(sc)if f<de]+[(de,1.),(720,1.)];replace_keys(channel(o,'hide_render'),vis,o,'CONSTANT')
  new_modifier_channel(o,mod,sids['open'],q['source_true_rigid_valve_angle_fraction_keys']);new_modifier_channel(o,mod,sids['dry'],q['source_true_wood_desiccation_keys'])
  o['v256_original_true_fruiting_site']=i;o['v256_true_original_shell_abscission_frame']=de;o['v256_native_true_valve_socket']=sids['open'];o['v256_native_true_dry_socket']=sids['dry']
  rows.append(dict(source_site=i,variant=v,source_actual_shell_detach_frame=de,source_exact_old_action_name=name,actual_new_woody_shell_source_modifier=True))
 for name,d in oldacts.items():
  a=bpy.data.actions[name];need(dig([[(x.data_path,x.array_index),[(float(k.co.x),float(k.co.y),k.interpolation)for k in x.keyframe_points]]for x in a.fcurves])==d,'actual original old source action changed')
 return dict(actors=act,chosen=chosen,calendar=newcal,donors=donors,node_group=group,sockets=sids,source_actor_receipts=rows,original_action_digests=oldacts)

def vector_rows(obj,prop,rows,n,mode='LINEAR'):
 setattr(obj,prop,rows[0][1]);need(obj.keyframe_insert(data_path=prop,frame=rows[0][0]),'cannot establish actual world native shell fall source channel')
 for k in range(n):replace_keys(channel(obj,prop,k),[(f,p[k])for f,p in rows],obj,mode)
def create_actual_fallen_shells(bpy,scene,plan,actual_grade,coll):
 # Actual scene grade supplied from same independent native soil
 # mesh. Capture original evaluated real full-open shell geometry at
 # exact handoff frame from original actor, not guessed source position.
 soil=scene.objects['Rooted terrain • shade soil'];need(not soil.modifiers,'unmodified actual terrain source needed for exact ceiling');ground_ceiling=max((soil.matrix_world@v.co).z for v in soil.data.vertices)
 by={}
 for i,q in plan['calendar'].items():by.setdefault(q['source_shell_physical_abscission_frame'],[]).append(i)
 launch={};sids=plan['sockets'];g=plan['node_group']
 for f,ids in sorted(by.items()):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for i in ids:
   o=plan['actors'][i];ev=o.evaluated_get(dg);m=ev.to_mesh()
   try:
    need(float(ev.modifiers[MOD][sids['open']])>.9999 and float(ev.modifiers[MOD][sids['dry']])>.9999,'actual old true full-open/dry shell not at original abscission')
    mat=ev.matrix_world.copy();origin=mat.translation.copy();q=mat.to_quaternion();scale=mat.to_scale();need(max(scale)-min(scale)<3e-6,'actual source capsule original owner scale not uniform');rebuilt=Matrix.Translation(origin)@q.to_matrix().to_4x4()@Matrix.Diagonal((*scale,1.));need(max(abs(a-b)for row,z in zip(mat,rebuilt)for a,b in zip(row,z))<3e-6,'actual original source fruit owner matrix not safely preserved by world rigid transport')
    pts=[tuple(mat@v.co)for v in m.vertices];relative=[tuple(Vector(p)-origin)for p in pts];need(len(relative)==len(o.data.vertices),'actual native old shell valve vertex count changed')
    launch[i]=dict(frame=f,origin=tuple(origin),relative=relative,quat=q.copy(),scale=tuple(scale),points=pts)
   finally:ev.to_mesh_clear()
 receipts=[]
 for i,s in sorted(plan['chosen'].items()):
  L=launch[i];f=L['frame'];old=plan['actors'][i];q=plan['calendar'][i];v=s['variant'];data=plan['donors'][v]['data'];name='V256 fallen true original woody capsule %04d'%i;ob=bpy.data.objects.new(name,data);coll.objects.link(ob);ob.rotation_mode='QUATERNION';mod=ob.modifiers.new(MOD,'NODES');mod.node_group=g;mod[sids['open']]=1.;mod[sids['dry']]=1.;ob.scale=L['scale']
  ob['v256_fallen_original_fruit_site']=i;ob['v256_true_abscission_frame']=f
  # Staggered compact gravity fall from actual original real world
  # height, with true per-vertex final terrain contact, no fake shrink.
  C=L['origin'];axis=Vector((.7,.31,.6)).normalized();angle=1.05+.8*(.5+.5*math.sin(i*2.19));land=(C[0]+.085*math.sin(i*2.1),C[1]+.10*math.cos(i*1.7));duration=max(12,min(30,round(10+max(0.,C[2])*3.5)));end=f+duration;loc=[];rot=[];shape_radius=max(math.sqrt(sum(x*x for x in q))for q in L['relative']);term=[rotate(q,tuple(axis),angle)for q in L['relative']];terminal_z=max(actual_grade(land[0]+p[0],land[1]+p[1])-p[2]for p in term)
  for fr in range(f,end+1):
   t=(fr-f)/duration;c,z,a=physical_fall_pose(C,L['relative'],t,land,actual_grade,tuple(axis),angle,wind=(.013,-.019),terminal_z=terminal_z,actual_ground_ceiling=ground_ceiling,shape_radius=shape_radius);loc.append((fr,c));rot.append((fr,tuple(Quaternion(axis,a)@L['quat'])))
  need(math.dist(loc[0][1],C)<1e-9,'same actual original world shell transfer moved at first frame')
  vector_rows(ob,'location',[(1,C),*loc,(720,loc[-1][1])],3);vector_rows(ob,'rotation_quaternion',[(1,tuple(L['quat'])),*rot,(720,rot[-1][1])],4)
  ob.hide_render=True;need(ob.keyframe_insert(data_path='hide_render',frame=1),'actual shell hide state key failed');replace_keys(channel(ob,'hide_render'),[(1,1.),(f-1,1.),(f,0.),(720,0.)],ob,'CONSTANT')
  final=physical_pose_vertices(loc[-1][1],L['relative'],tuple(axis),angle);clear=min(p[2]-actual_grade(p[0],p[1])for p in final);need(abs(clear)<1e-8,'actual native-derived source fallen shell failed final true grade')
  receipts.append(dict(source_site=i,actual_original_abscission_frame=f,actual_native_original_world_shell_vertex_count=len(L['points']),actual_source_launch_world_position_m=C,source_actual_final_per_vertex_grade_calibrated_contact_m=clear,source_native_future_independent_evaluated_world_handoff_required=True,actual_original_seed_world_release_adapter_still_required=True))
 return receipts
