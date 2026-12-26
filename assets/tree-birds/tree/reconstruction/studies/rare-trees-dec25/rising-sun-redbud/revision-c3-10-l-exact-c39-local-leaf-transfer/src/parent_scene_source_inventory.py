"""Bounded local native source inventory, before/after additive graph patch.
No render or original source mutation; actual source arrays hash in chunks."""
import hashlib,json
import numpy as np
import bpy

def H(v):return hashlib.sha256(np.asarray(v).tobytes()).hexdigest()
def jhash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def array(seq,prop,dtype='<f4',n=1):
 x=np.empty(len(seq)*n,dtype=dtype)
 if len(x):seq.foreach_get(prop,x)
 return H(x)
def token(v):
 if v is None or isinstance(v,(str,int,float,bool)):return v
 if isinstance(v,bpy.types.ID):return [v.bl_rna.identifier,v.name_full]
 if isinstance(v,(set,frozenset)):return sorted(map(token,v))
 try:return [token(x) for x in v]
 except TypeError:raise RuntimeError('unrecognized original source value type '+type(v).__name__)
def attrhash(x):
 t=x.data_type;data=x.data;n=len(data)
 if t=='BOOLEAN':return H(np.asarray([v.value for v in data],dtype='u1'))
 if t=='STRING':return jhash([str(v.value) for v in data])
 prop,dt,c={'FLOAT':('value','<f4',1),'INT':('value','<i4',1),'INT8':('value','<i4',1),'FLOAT_VECTOR':('vector','<f4',3),'FLOAT2':('vector','<f4',2),'FLOAT_COLOR':('color','<f4',4),'BYTE_COLOR':('color','<f4',4),'QUATERNION':('value','<f4',4),'INT32_2D':('value','<i4',2)}[t]
 return array(data,prop,dt,c)
def animation(a):
 if not a or not a.action:return None
 ac=a.action
 return {'action':ac.name_full,'curves':[{'path':c.data_path,'index':c.array_index,'extrapolation':c.extrapolation,'keys':[[token(k.co),token(k.handle_left),token(k.handle_right),k.interpolation,k.handle_left_type,k.handle_right_type] for k in c.keyframe_points]} for c in ac.fcurves]}
def mesh(m,only=None):
 attrs={}
 for x in m.attributes:
  if only is not None and x.name not in only:continue
  attrs[x.name]={'domain':x.domain,'type':x.data_type,'count':len(x.data),'sha256':attrhash(x)}
 ks=m.shape_keys;keys=None
 if ks:keys={'use_relative':ks.use_relative,'blocks':[{'name':k.name,'relative':k.relative_key.name if k.relative_key else None,'coordinates':array(k.data,'co','<f4',3),'slider_min':k.slider_min,'slider_max':k.slider_max} for k in ks.key_blocks],'animation':animation(ks.animation_data)}
 return {'positions':array(m.vertices,'co','<f4',3),'edge_vertices':array(m.edges,'vertices','<i4',2),'corner_vertices':array(m.loops,'vertex_index','<i4',1),'material_index':array(m.polygons,'material_index','<i4'),'face_loop_start':array(m.polygons,'loop_start','<i4'),'face_loop_count':array(m.polygons,'loop_total','<i4'),'polygon_smooth':H(np.asarray([p.use_smooth for p in m.polygons],dtype='u1')),'material_slots':[x.name_full if x else None for x in m.materials],'shape_keys':keys,'attributes':attrs}
def node_graph(g):
 nodes=[]
 for n in g.nodes:
  f={k:token(getattr(n,k)) for k in ('operation','data_type','domain','transform_space','rotation_type','input_type','mode','clamp','is_clamped','blend_type','use_clamp','vector_type','attribute_name','distribution','interpolation_type','extension') if hasattr(n,k)}
  sockets=[(x.identifier,token(x.default_value)) for x in n.inputs if hasattr(x,'default_value')]
  outputs=[(x.identifier,token(x.default_value)) for x in n.outputs if hasattr(x,'default_value')]
  # Some material shader gradient state lives in ColorRamp, not sockets.
  for key in ('color_ramp',):
   if hasattr(n,key):
    z=getattr(n,key);f[key]={'mode':z.color_mode,'interpolation':z.interpolation,'hue_interpolation':z.hue_interpolation,'elements':[[x.position,token(x.color)] for x in z.elements]}
  nodes.append({'name':n.name,'type':n.bl_idname,'label':n.label,'source':f,'inputs':sockets,'outputs':outputs})
 links=[(v.from_node.name,v.from_socket.identifier,v.to_node.name,v.to_socket.identifier,int(getattr(v,'multi_input_sort_id',0))) for v in g.links]
 return {'nodes':nodes,'links':links,'animation':animation(g.animation_data)}
def obj(o,old_only=None):
 mods=[]
 for m in o.modifiers:
  if old_only is not None and m.name not in old_only:continue
  mods.append({'name':m.name,'type':m.type,'node':m.node_group.name_full if m.type=='NODES' and m.node_group else None,'render':bool(m.show_render),'viewport':bool(m.show_viewport)})
 out={'type':o.type,'data':o.data.name_full if o.data else None,'parent':o.parent.name_full if o.parent else None,'location':token(o.location),'rotation_mode':o.rotation_mode,'rotation_euler':token(o.rotation_euler),'rotation_quaternion':token(o.rotation_quaternion),'scale':token(o.scale),'hide_render':bool(o.hide_render),'modifiers':mods,'animation':animation(o.animation_data),'collections':sorted(x.name_full for x in o.users_collection)}
 if o.type=='CAMERA':
  d=o.data;out['camera']={k:token(getattr(d,k)) for k in ('lens','sensor_fit','sensor_height','sensor_width','clip_start','clip_end','type','ortho_scale')};out['dof']={k:token(getattr(d.dof,k)) for k in ('use_dof','focus_distance','aperture_fstop','focus_object')}
 if o.type=='LIGHT':
  d=o.data;out['light']={k:token(getattr(d,k)) for k in ('type','energy','color','shadow_soft_size','shape','size','size_y','angle') if hasattr(d,k)}
 return out
def snapshot():
 sc=bpy.context.scene
 return {'meshes':{m.name_full:mesh(m) for m in bpy.data.meshes},'objects':{o.name_full:obj(o) for o in bpy.data.objects},'nodes':{g.name_full:jhash(node_graph(g)) for g in bpy.data.node_groups},'materials':{m.name_full:{'use_nodes':m.use_nodes,'nodes':jhash(node_graph(m.node_tree)) if m.use_nodes and m.node_tree else None,'diffuse':token(m.diffuse_color)} for m in bpy.data.materials},'scene':{'name':sc.name,'camera':sc.camera.name_full,'frame_start':sc.frame_start,'frame_end':sc.frame_end,'frame_current':sc.frame_current,'fps':sc.render.fps,'render_resolution':[sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage],'world':sc.world.name_full if sc.world else None,'world_nodes':jhash(node_graph(sc.world.node_tree)) if sc.world and sc.world.use_nodes and sc.world.node_tree else None}}
def verify(before,changed):
 """Every existing data source field, topology, shape, old node graph,
 material, camera and scene clock remains exact. Only selected new attrs
 and active modifier change permitted. Original legacy node group stays."""
 assert set(before['meshes'])==set(x.name_full for x in bpy.data.meshes)
 assert set(before['objects'])==set(x.name_full for x in bpy.data.objects)
 assert set(before['materials'])==set(x.name_full for x in bpy.data.materials)
 assert set(before['nodes']).issubset(set(x.name_full for x in bpy.data.node_groups))
 for name,x in before['meshes'].items():
  m=bpy.data.meshes[name];additional=changed.get('mesh:'+name,[])
  assert set(a.name for a in m.attributes)==set(x['attributes'])|set(additional)
  assert mesh(m,set(x['attributes']))==x,('original mesh source changed',name)
 for name,x0 in before['objects'].items():
  o=bpy.data.objects[name];x={**x0,'modifiers':[dict(v) for v in x0['modifiers']]}
  if 'object:'+name in changed:
   old=x['modifiers'];assert len(old)==1;old[0]['render']=False;old[0]['viewport']=False
   assert len(o.modifiers)==2 and sum(m.show_viewport and m.show_render for m in o.modifiers)==1
  assert obj(o,set(v['name'] for v in x['modifiers']))==x,('original object source changed',name)
 for name,sha in before['nodes'].items():assert jhash(node_graph(bpy.data.node_groups[name]))==sha,('original editable node graph changed',name)
 for name,x in before['materials'].items():
  m=bpy.data.materials[name];assert {'use_nodes':m.use_nodes,'nodes':jhash(node_graph(m.node_tree)) if m.use_nodes and m.node_tree else None,'diffuse':token(m.diffuse_color)}==x,('original source material changed',name)
 sc=bpy.context.scene;s={'name':sc.name,'camera':sc.camera.name_full,'frame_start':sc.frame_start,'frame_end':sc.frame_end,'frame_current':sc.frame_current,'fps':sc.render.fps,'render_resolution':[sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage],'world':sc.world.name_full if sc.world else None,'world_nodes':jhash(node_graph(sc.world.node_tree)) if sc.world and sc.world.use_nodes and sc.world.node_tree else None};assert s==before['scene']
 return {'actualAllOriginalMeshDataAndSourceAttributesVerified':len(before['meshes']),'actualAllOriginalObjectsAndCameraTransformsVerified':len(before['objects']),'actualAllOriginalNodeGraphsIntact':len(before['nodes']),'actualAllOriginalMaterialsVerified':len(before['materials']),'actualOriginalWorldCameraClockExact':True,'actualOriginalSourceInventorySHA256':jhash(before),'actualTenOriginalSourceRepresentativeVisualGraphsOnlyReplaced':sum(k.startswith('object:') for k in changed)==10,'actualLegacyOriginalGraphsAndModifiersPreservedDisabled':True}
