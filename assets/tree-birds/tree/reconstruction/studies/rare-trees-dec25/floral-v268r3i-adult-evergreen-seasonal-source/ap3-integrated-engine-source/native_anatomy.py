"""Blender-native author adapters; importing this module does not execute bpy.
The author passes the real Blender API and explicit fresh-scene constructors.
"""
from array import array

def shape_frames():
 return sorted({1,36,65,85,100,115,130,140,160,180,205,235,258,263,321,322,365,407,430,533,648,720,*range(9,336,8)})

def make_connected_wood(bpy,skin,materials,material_index,obj,collection,stage,flake_material_index=None,metric_cache=None):
 frames=shape_frames();flake=None;plan=None
 if metric_cache is None:first=skin.positions(frames[0])
 else:
  q=metric_cache.shape(frames[0]);first=list(zip(q[0::3],q[1::3],q[2::3]))
 if flake_material_index is not None:
  if metric_cache is None:
   from physical_bark_flakes import FlakePlan
   plan=FlakePlan(skin,skin.rho);p,_=plan.positions(first,frames[0]);faces=plan.shell_faces;flake_count=len(plan.flakes)
  else:
   q=metric_cache.bark_shape(frames[0]);p=list(zip(q[0::3],q[1::3],q[2::3]));faces=metric_cache.bark_topology['faces'];flake_count=metric_cache.bark_topology['actual_flake_count']
  fm=bpy.data.meshes.new('Actual thin attached mature bark shell plates');fm.from_pydata(p,[],faces);fm.update()
  fm.materials.append(materials[flake_material_index]);fm.polygons.foreach_set('use_smooth',[False]*len(fm.polygons))
  flake=obj('Real small species bark flakes | attached cambial shell',fm,collection)
  flake['actual_species_flake_count']=flake_count;flake['physical_juvenile_mature_shell']=True
  flake.shape_key_add(name='Basis | no juvenile exfoliation',from_mix=False)
  ff=sorted(set(frames)|{(x+y)/2 for x,y in zip(frames,frames[1:]) if y>=230 and y-x>=2})
  flake['actual_shell_shape_source_frames']=[float(x)for x in ff]
  def add_flake_key(date,points):
   if metric_cache is None:
    q,_=plan.positions(points,date);raw=array('f',(x for v in q for x in v))
   else:raw=metric_cache.bark_shape(date)
   fb=flake.shape_key_add(name='Actual bark shell growth frame %07.2f'%date,from_mix=False)
   fb.data.foreach_set('co',raw);i=ff.index(date)
   fb.value=0.;fb.keyframe_insert(data_path='value',frame=ff[i-1]);fb.value=1.;fb.keyframe_insert(data_path='value',frame=date)
   if i+1<len(ff):fb.value=0.;fb.keyframe_insert(data_path='value',frame=ff[i+1])
   fb.value=0. if i+1<len(ff) else 1.
 mesh=bpy.data.meshes.new('Welded cambial tissue | root to scaffold');mesh.from_pydata(first,[],skin.faces);mesh.update()
 mesh.materials.append(materials[material_index]);mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
 attr=mesh.attributes.new('source_axis_id','INT','POINT');attr.data.foreach_set('value',[i for i,k,j in skin.descriptors]);mesh.update()
 # Exact durable growth station on the actual shared cambial vertex. The
 # material uses this local tissue age, not a single flat young pole colour.
 from plant_graph import reach_frame
 birth=mesh.attributes.new('living_tissue_birth','FLOAT','POINT')
 birth.data.foreach_set('value',[float(reach_frame(skin.axes[i],skin.plans[i]['us'][k])) for i,k,j in skin.descriptors]);mesh.update()
 if not skin.rho:
  from camellia_wood_surface import camellia_collar_fields
  collar,tangents,counts=camellia_collar_fields(skin)
  at=mesh.attributes.new('cam_collar_tissue','FLOAT','POINT');at.data.foreach_set('value',collar)
  at=mesh.attributes.new('cam_bark_axis_tangent','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',[v for q in tangents for v in q])
  mesh['actual_camellia_welded_branch_collar_fields']=len(counts);mesh['actual_camellia_living_collar_vertices']=sum(w>0 for w in collar)
  mesh.update()
 from juvenile_emergence_surface import emergence_fields
 w,born,distal,metrics=emergence_fields(skin)
 for name,values in (('juvenile_emerging_collar',w),('juvenile_branch_birth',born),('juvenile_distal_tissue',distal)):
  at=mesh.attributes.new(name,'FLOAT','POINT');at.data.foreach_set('value',values)
 for k,v in metrics.items():mesh[k]=v
 mesh.update()
 o=obj('Connected cambial wood | roots and scaffold',mesh,collection);o['integrated_axis_count']=skin.proof['integrated_axes'];o['welded_child_junctions']=skin.proof['welded_child_junctions'];o['root_contact']='Root terminal rings below soil; root flare shares parent edges'
 o['shape_source_frames']=frames;o['source_core_axis_ids']=sorted(skin.plans)
 o.shape_key_add(name='Basis | human-visible rooted seedling',from_mix=False)
 lastpts=first
 for i,f in enumerate(frames[1:],1):
  b=o.shape_key_add(name='Cambial tissue growth frame %04d'%f,from_mix=False)
  if metric_cache is None:
   pts=skin.positions(f);raw=array('f',(x for v in pts for x in v))
  else:pts=None;raw=metric_cache.shape(f)
  b.data.foreach_set('co',raw)
  if flake is not None:
   mid=(frames[i-1]+f)/2
   if mid in ff and mid!=f and mid!=frames[i-1]:
    midpts=[tuple((x+y)*.5 for x,y in zip(u,v))for u,v in zip(lastpts,pts)] if metric_cache is None else None
    add_flake_key(mid,midpts)
   add_flake_key(f,pts)
  lastpts=pts
  # Relative shape weights crossfade between consecutive full metric tissue
  # states, not object scale. Each vertex remains on the same topological skin.
  b.value=0.;b.keyframe_insert(data_path='value',frame=frames[i-1]);b.value=1.;b.keyframe_insert(data_path='value',frame=f)
  if i+1<len(frames):b.value=0.;b.keyframe_insert(data_path='value',frame=frames[i+1])
  b.value=0. if i+1<len(frames) else 1.
  if i%10==0:stage('connected_cambial_shape_block',complete=i,required=len(frames)-1)
 keys=mesh.shape_keys;assert keys and len(keys.key_blocks)==len(frames) and keys.animation_data and keys.animation_data.action
 for fc in keys.animation_data.action.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
 if flake is not None:
  for fc in flake.data.shape_keys.animation_data.action.fcurves:
   for pt in fc.keyframe_points:pt.interpolation='LINEAR'
  # Hide completely until local plate emergence. Shape size is zero before
  # that; after emergence all shell vertices follow actual host subdivision.
  flake.hide_render=True;flake.keyframe_insert(data_path='hide_render',frame=1)
  start=232 if skin.rho else 307;flake.keyframe_insert(data_path='hide_render',frame=start-1)
  flake.hide_render=False;flake.keyframe_insert(data_path='hide_render',frame=start)
  flake.keyframe_insert(data_path='hide_render',frame=720)
  stage('physical_species_bark_shells_ready',actual_flakes=flake_count,actual_mesh_vertices=len(flake.data.vertices))
 # One genuine welded surface, softened across the actual stitched branch
 # patches. No decorative collar overlays or duplicate visible source curves.
 sub=o.modifiers.new('Continuous bark and collar surface refinement','SUBSURF');sub.subdivision_type='CATMULL_CLARK';sub.levels=1;sub.render_levels=1;sub.show_only_control_edges=False
 stage('connected_cambial_skin_ready',**skin.proof,metric_shape_samples=len(frames))
 return o

def make_bloom_geometry(bpy,camellia_smooth=False):
 group=bpy.data.node_groups.new('V2 living petal surface | folded to open','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Open fraction',in_out='INPUT',socket_type='NodeSocketFloat');sock.default_value=1.;sock.min_value=0.;sock.max_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');pos=n.new('GeometryNodeInputPosition');closed=n.new('GeometryNodeInputNamedAttribute');closed.data_type='FLOAT_VECTOR';closed.inputs['Name'].default_value='closed_bud_position'
 delta=n.new('ShaderNodeVectorMath');delta.operation='SUBTRACT';scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';add=n.new('ShaderNodeVectorMath');add.operation='ADD';setp=n.new('GeometryNodeSetPosition')
 onset=n.new('GeometryNodeInputNamedAttribute');onset.data_type='FLOAT';onset.inputs['Name'].default_value='actual_local_anthesis_onset'
 finish=n.new('GeometryNodeInputNamedAttribute');finish.data_type='FLOAT';finish.inputs['Name'].default_value='actual_local_anthesis_finish'
 t=n.new('ShaderNodeMath');t.operation='SUBTRACT';l.new(inp.outputs['Open fraction'],t.inputs[0]);l.new(onset.outputs['Attribute'],t.inputs[1])
 span=n.new('ShaderNodeMath');span.operation='SUBTRACT';l.new(finish.outputs['Attribute'],span.inputs[0]);l.new(onset.outputs['Attribute'],span.inputs[1])
 frac=n.new('ShaderNodeMath');frac.operation='DIVIDE';frac.use_clamp=True;l.new(t.outputs[0],frac.inputs[0]);l.new(span.outputs[0],frac.inputs[1])
 blend=frac.outputs[0]
 if camellia_smooth:
  square=n.new('ShaderNodeMath');square.operation='MULTIPLY';l.new(blend,square.inputs[0]);l.new(blend,square.inputs[1])
  twice=n.new('ShaderNodeMath');twice.operation='MULTIPLY';l.new(blend,twice.inputs[0]);twice.inputs[1].default_value=2.
  cubic=n.new('ShaderNodeMath');cubic.operation='SUBTRACT';cubic.inputs[0].default_value=3.;l.new(twice.outputs[0],cubic.inputs[1])
  eased=n.new('ShaderNodeMath');eased.operation='MULTIPLY';l.new(square.outputs[0],eased.inputs[0]);l.new(cubic.outputs[0],eased.inputs[1]);blend=eased.outputs[0]
 l.new(pos.outputs['Position'],delta.inputs[0]);l.new(closed.outputs['Attribute'],delta.inputs[1]);l.new(delta.outputs[0],scale.inputs[0]);l.new(blend,scale.inputs['Scale']);l.new(closed.outputs['Attribute'],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1]);l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position']);l.new(setp.outputs['Geometry'],out.inputs['Geometry'])
 # Actual linked native Blender geometry; no scripted driver or network calls.
 return group,sock.identifier

def bloom_modifier(o,group,socket_id):
 mod=o.modifiers.new('Botanical petal unfold','NODES');mod.node_group=group;mod[socket_id]=0.;o['corolla_open_socket']=socket_id;o['native_corolla_morph']=True;return mod

def make_fixed_renewal_geometry(bpy):
 group=bpy.data.node_groups.new('V268R3b living individual fixed petiole spring expansion','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Renewal growth',in_out='INPUT',socket_type='NodeSocketFloat');sock.min_value=0.;sock.max_value=1.;sock.default_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput')
 pos=n.new('GeometryNodeInputPosition');base=n.new('GeometryNodeInputNamedAttribute');base.data_type='FLOAT_VECTOR';base.inputs['Name'].default_value='fixed_renewal_leaf_base'
 sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';add=n.new('ShaderNodeVectorMath');add.operation='ADD';p=n.new('GeometryNodeSetPosition')
 l.new(pos.outputs['Position'],sub.inputs[0]);l.new(base.outputs['Attribute'],sub.inputs[1]);l.new(sub.outputs[0],mul.inputs[0]);l.new(inp.outputs['Renewal growth'],mul.inputs['Scale']);l.new(mul.outputs[0],add.inputs[0]);l.new(base.outputs['Attribute'],add.inputs[1]);l.new(add.outputs[0],p.inputs['Position']);l.new(inp.outputs['Geometry'],p.inputs['Geometry'])
 # Actual spring leaf matures alongside its independent real petiole
 # expansion. No global material age and no reset of retained old leaves.
 onset=n.new('ShaderNodeMath');onset.operation='SUBTRACT';onset.inputs[1].default_value=.35;l.new(inp.outputs['Renewal growth'],onset.inputs[0])
 frac=n.new('ShaderNodeMath');frac.operation='DIVIDE';frac.use_clamp=True;frac.inputs[1].default_value=.65;l.new(onset.outputs[0],frac.inputs[0])
 store=n.new('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='native_leaf_maturity'
 l.new(p.outputs['Geometry'],store.inputs['Geometry']);l.new(frac.outputs[0],store.inputs['Value']);l.new(store.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier


def make_native_tissue_senescence(bpy):
 # Exact actual mesh fields: one attached leaf/corolla undergoes a modest
 # shape change and is subsequently removed at its own abscission time.
 # All non-selected points, including woody host/calyx/stamens, unchanged.
 group=bpy.data.node_groups.new('Native fixed tissue wilt and member abscission','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Senescence progress',in_out='INPUT',socket_type='NodeSocketFloat');sock.default_value=0.;sock.min_value=0.;sock.max_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');pos=n.new('GeometryNodeInputPosition')
 def att(name,data):
  a=n.new('GeometryNodeInputNamedAttribute');a.data_type=data;a.inputs['Name'].default_value=name;return a.outputs['Attribute']
 wilt=att('native_tissue_wilt_target','FLOAT_VECTOR');threshold=att('native_abscission_threshold','FLOAT');selected=att('native_tissue_selected','FLOAT')
 amount=n.new('ShaderNodeMath');amount.operation='DIVIDE';amount.use_clamp=True;l.new(inp.outputs['Senescence progress'],amount.inputs[0]);l.new(threshold,amount.inputs[1])
 chosen=n.new('ShaderNodeMath');chosen.operation='MULTIPLY';l.new(amount.outputs[0],chosen.inputs[0]);l.new(selected,chosen.inputs[1])
 sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';l.new(wilt,sub.inputs[0]);l.new(pos.outputs['Position'],sub.inputs[1])
 mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';l.new(sub.outputs[0],mul.inputs[0]);l.new(chosen.outputs[0],mul.inputs['Scale'])
 add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(pos.outputs['Position'],add.inputs[0]);l.new(mul.outputs[0],add.inputs[1])
 setp=n.new('GeometryNodeSetPosition');l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position'])
 store=n.new('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='native_senescence_amount';l.new(setp.outputs['Geometry'],store.inputs['Geometry']);l.new(chosen.outputs[0],store.inputs['Value'])
 detach=n.new('ShaderNodeMath');detach.operation='GREATER_THAN';l.new(inp.outputs['Senescence progress'],detach.inputs[0]);l.new(threshold,detach.inputs[1])
 keep=n.new('ShaderNodeMath');keep.operation='MULTIPLY';l.new(detach.outputs[0],keep.inputs[0]);l.new(selected,keep.inputs[1])
 delete=n.new('GeometryNodeDeleteGeometry');delete.domain='POINT';l.new(store.outputs['Geometry'],delete.inputs['Geometry']);l.new(keep.outputs[0],delete.inputs['Selection']);l.new(delete.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier

def make_native_fruit_maturity(bpy):
 group=bpy.data.node_groups.new('Native actual capsule ripening field','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Capsule maturity',in_out='INPUT',socket_type='NodeSocketFloat');sock.default_value=0.;sock.min_value=0.;sock.max_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput')
 store=n.new('GeometryNodeStoreNamedAttribute');store.domain='POINT';store.data_type='FLOAT';store.inputs['Name'].default_value='native_capsule_maturity'
 l.new(inp.outputs['Geometry'],store.inputs['Geometry']);l.new(inp.outputs['Capsule maturity'],store.inputs['Value']);l.new(store.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier


def make_native_capsule_dehiscence(bpy):
 group=bpy.data.node_groups.new('Native actual woody valve opening and seed release','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Dehiscence progress',in_out='INPUT',socket_type='NodeSocketFloat');sock.default_value=0.;sock.min_value=0.;sock.max_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');pos=n.new('GeometryNodeInputPosition')
 def att(name,typ):
  a=n.new('GeometryNodeInputNamedAttribute');a.data_type=typ;a.inputs['Name'].default_value=name;return a.outputs['Attribute']
 target=att('native_capsule_open_position','FLOAT_VECTOR');delay=att('native_valve_open_delay','FLOAT');seeds=att('native_capsule_seed','FLOAT')
 start=n.new('ShaderNodeMath');start.operation='SUBTRACT';l.new(inp.outputs['Dehiscence progress'],start.inputs[0]);l.new(delay,start.inputs[1])
 span=n.new('ShaderNodeMath');span.operation='SUBTRACT';span.inputs[0].default_value=1.;l.new(delay,span.inputs[1])
 frac=n.new('ShaderNodeMath');frac.operation='DIVIDE';frac.use_clamp=True;l.new(start.outputs[0],frac.inputs[0]);l.new(span.outputs[0],frac.inputs[1])
 sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';l.new(target,sub.inputs[0]);l.new(pos.outputs['Position'],sub.inputs[1])
 mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';l.new(sub.outputs[0],mul.inputs[0]);l.new(frac.outputs[0],mul.inputs['Scale'])
 add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(pos.outputs['Position'],add.inputs[0]);l.new(mul.outputs[0],add.inputs[1])
 setp=n.new('GeometryNodeSetPosition');l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position'])
 release=n.new('ShaderNodeMath');release.operation='GREATER_THAN';l.new(inp.outputs['Dehiscence progress'],release.inputs[0]);release.inputs[1].default_value=.90
 choose=n.new('ShaderNodeMath');choose.operation='MULTIPLY';l.new(release.outputs[0],choose.inputs[0]);l.new(seeds,choose.inputs[1])
 delete=n.new('GeometryNodeDeleteGeometry');delete.domain='POINT';l.new(setp.outputs['Geometry'],delete.inputs['Geometry']);l.new(choose.outputs[0],delete.inputs['Selection']);l.new(delete.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier
