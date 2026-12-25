"""Blender-native author adapters; importing this module does not execute bpy.
The author passes the real Blender API and explicit fresh-scene constructors.
"""
from array import array

def shape_frames():
 return sorted({1,36,85,140,180,205,258,263,321,322,365,407,430,533,648,720,*range(9,336,8)})

def make_connected_wood(bpy,skin,materials,material_index,obj,collection,stage):
 frames=shape_frames();first=skin.positions(frames[0]);mesh=bpy.data.meshes.new('Welded cambial tissue | root to scaffold');mesh.from_pydata(first,[],skin.faces);mesh.update()
 mesh.materials.append(materials[material_index]);mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
 attr=mesh.attributes.new('source_axis_id','INT','POINT');attr.data.foreach_set('value',[i for i,k,j in skin.descriptors]);mesh.update()
 o=obj('Connected cambial wood | roots and scaffold',mesh,collection);o['integrated_axis_count']=skin.proof['integrated_axes'];o['welded_child_junctions']=skin.proof['welded_child_junctions'];o['root_contact']='Root terminal rings below soil; root flare shares parent edges'
 o['shape_source_frames']=frames;o['source_core_axis_ids']=sorted(skin.plans)
 o.shape_key_add(name='Basis | human-visible rooted seedling',from_mix=False)
 for i,f in enumerate(frames[1:],1):
  b=o.shape_key_add(name='Cambial tissue growth frame %04d'%f,from_mix=False);pts=skin.positions(f)
  b.data.foreach_set('co',array('f',(x for v in pts for x in v)))
  # Relative shape weights crossfade between consecutive full metric tissue
  # states, not object scale. Each vertex remains on the same topological skin.
  b.value=0.;b.keyframe_insert(data_path='value',frame=frames[i-1]);b.value=1.;b.keyframe_insert(data_path='value',frame=f)
  if i+1<len(frames):b.value=0.;b.keyframe_insert(data_path='value',frame=frames[i+1])
  b.value=0. if i+1<len(frames) else 1.
  if i%10==0:stage('connected_cambial_shape_block',complete=i,required=len(frames)-1)
 keys=mesh.shape_keys;assert keys and len(keys.key_blocks)==len(frames) and keys.animation_data and keys.animation_data.action
 for fc in keys.animation_data.action.fcurves:
  for pt in fc.keyframe_points:pt.interpolation='LINEAR'
 # One genuine welded surface, softened across the actual stitched branch
 # patches. No decorative collar overlays or duplicate visible source curves.
 sub=o.modifiers.new('Continuous bark and collar surface refinement','SUBSURF');sub.subdivision_type='CATMULL_CLARK';sub.levels=1;sub.render_levels=1;sub.show_only_control_edges=False
 stage('connected_cambial_skin_ready',**skin.proof,metric_shape_samples=len(frames))
 return o

def make_bloom_geometry(bpy):
 group=bpy.data.node_groups.new('V2 living petal surface | folded to open','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 sock=group.interface.new_socket(name='Open fraction',in_out='INPUT',socket_type='NodeSocketFloat');sock.default_value=1.;sock.min_value=0.;sock.max_value=1.
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');pos=n.new('GeometryNodeInputPosition');closed=n.new('GeometryNodeInputNamedAttribute');closed.data_type='FLOAT_VECTOR';closed.inputs['Name'].default_value='closed_bud_position'
 delta=n.new('ShaderNodeVectorMath');delta.operation='SUBTRACT';scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';add=n.new('ShaderNodeVectorMath');add.operation='ADD';setp=n.new('GeometryNodeSetPosition')
 l.new(pos.outputs['Position'],delta.inputs[0]);l.new(closed.outputs['Attribute'],delta.inputs[1]);l.new(delta.outputs[0],scale.inputs[0]);l.new(inp.outputs['Open fraction'],scale.inputs['Scale']);l.new(closed.outputs['Attribute'],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1]);l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position']);l.new(setp.outputs['Geometry'],out.inputs['Geometry'])
 # Actual linked native Blender geometry; no scripted driver or network calls.
 return group,sock.identifier

def bloom_modifier(o,group,socket_id):
 mod=o.modifiers.new('Botanical petal unfold','NODES');mod.node_group=group;mod[socket_id]=0.;o['corolla_open_socket']=socket_id;o['native_corolla_morph']=True;return mod
