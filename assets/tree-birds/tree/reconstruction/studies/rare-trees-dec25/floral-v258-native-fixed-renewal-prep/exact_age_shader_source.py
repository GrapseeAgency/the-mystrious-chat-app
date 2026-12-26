"""Blend the COMPLETE original native young and mature leaf surface
graphs driven by real per-leaf age. No constant generic substitute or
painted leaf. Original source material nodes, values, ramps and links
remain untouched. Future native execution only.
"""
def need(x,m):
 if not x:raise RuntimeError(m)
PROPS={
 'ShaderNodeTexNoise':('noise_dimensions','noise_type','normalize'),
 'ShaderNodeTexCoord':('from_instancer','object'),
 'ShaderNodeVectorMath':('operation',),
 'ShaderNodeBump':('invert',),
 'ShaderNodeBsdfPrincipled':('distribution','subsurface_method'),
 'ShaderNodeBsdfTranslucent':(),
 'ShaderNodeMixShader':(),
 'ShaderNodeValToRGB':()
}
def defval(x):
 if isinstance(x,(str,int,float,bool)) or x is None:return x
 try:return tuple(x)
 except TypeError:return x
def actual_shader_group(bpy,source):
 g=bpy.data.node_groups.new('V258 exact complete leaf tissue shader '+source.name,'ShaderNodeTree');g.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
 nd=g.nodes;ln=g.links;out=nd.new('NodeGroupOutput');old=source.node_tree;outs=[x for x in old.nodes if x.bl_idname=='ShaderNodeOutputMaterial' and x.is_active_output];need(len(outs)==1,'actual original single active leaf shader output missing');end=outs[0]
 need(not end.inputs['Volume'].is_linked and not end.inputs['Displacement'].is_linked and len(end.inputs['Surface'].links)==1,'actual old leaf material source unexpected other shader outputs')
 copied={}
 for a in old.nodes:
  if a.bl_idname=='ShaderNodeOutputMaterial':continue
  need(a.bl_idname in PROPS,'unreviewed original leaf shader node '+a.bl_idname)
  n=nd.new(a.bl_idname);n.name=a.name;n.label=a.label;n.location=a.location;n.width=a.width;n.mute=a.mute
  for k in PROPS[a.bl_idname]:
   if hasattr(a,k):
    need(hasattr(n,k),'actual new source node property missing');setattr(n,k,getattr(a,k));need(getattr(n,k)==getattr(a,k),'actual exact copied native shader source property differs')
  if a.bl_idname=='ShaderNodeValToRGB':
   A=a.color_ramp;B=n.color_ramp;B.color_mode=A.color_mode;B.hue_interpolation=A.hue_interpolation;B.interpolation=A.interpolation
   need(len(A.elements)==len(B.elements)==2,'actual original exact two-stop leaf ramp expected')
   # These old source ramps retain exact positions, color and interpolation.
   for x,y in zip(B.elements,A.elements):x.position=y.position;x.color=y.color
   need(all(abs(x.position-y.position)<1e-6 and max(abs(a-b)for a,b in zip(x.color,y.color))<1e-6 for x,y in zip(B.elements,A.elements)),'actual exact original leaf ramp mismatch')
  need(len(n.inputs)==len(a.inputs)and len(n.outputs)==len(a.outputs),'actual native node exact socket source structure differs')
  for i,(x,y)in enumerate(zip(n.inputs,a.inputs)):
   need(x.name==y.name and x.bl_idname==y.bl_idname,'actual native source input socket differs')
   if not hasattr(y,'default_value')or y.is_linked:continue
   v=defval(y.default_value);x.default_value=v;w=defval(x.default_value)
   if isinstance(v,tuple):need(len(v)==len(w)and all(abs(a-b)<1e-6 for a,b in zip(v,w)),'actual original exact leaf shader vector/color default differs')
   elif isinstance(v,float):need(abs(v-w)<1e-6,'actual original exact leaf shader scalar default differs')
   else:need(v==w,'actual original exact leaf shader default differs')
  copied[a.name]=n
 for k in old.links:
  if k.to_node==end:
   need(k.to_socket==end.inputs['Surface'],'old output has unexpected active input');to=out.inputs['Surface']
  else:
   need(k.to_node.name in copied,'actual old source link target missing');index=next(i for i,s in enumerate(k.to_node.inputs)if s==k.to_socket);to=copied[k.to_node.name].inputs[index]
  need(k.from_node.name in copied,'actual old source link source missing');index=next(i for i,s in enumerate(k.from_node.outputs)if s==k.from_socket);fr=copied[k.from_node.name].outputs[index];ln.new(fr,to)
 need(len(ln)==len(old.links)and out.inputs['Surface'].is_linked,'actual complete cloned original leaf shader link count differs')
 return g
def age_material(bpy,young,mature,attribute,groups):
 for src in (young,mature):
  if src.name not in groups:groups[src.name]=actual_shader_group(bpy,src)
 name='V258 true individual age | '+mature.name;m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=young.diffuse_color;t=m.node_tree;t.nodes.clear();n=t.nodes;l=t.links
 y=n.new('ShaderNodeGroup');y.node_tree=groups[young.name];o=n.new('ShaderNodeGroup');o.node_tree=groups[mature.name];f=n.new('ShaderNodeAttribute');f.attribute_type='GEOMETRY';f.attribute_name=attribute;mix=n.new('ShaderNodeMixShader');out=n.new('ShaderNodeOutputMaterial')
 l.new(f.outputs['Fac'],mix.inputs[0]);l.new(y.outputs['Surface'],mix.inputs[1]);l.new(o.outputs['Surface'],mix.inputs[2]);l.new(mix.outputs['Shader'],out.inputs['Surface']);m['v258_actual_original_young_material']=young.name;m['v258_actual_original_mature_material']=mature.name;m['v258_actual_per_leaf_geometry_age_attribute']=attribute;m['v258_actual_complete_original_leaf_shader_groups_retained']=True;return m
def bind_mesh_age(bpy,mesh,old,leaf_proof,attribute,material_cache,group_cache):
 names={x.name:i for i,x in enumerate(old.materials)};young=old.materials[names['leaf_new']];indices=[p.material_index for p in old.polygons];oldm=list(indices);rows=[]
 for leaf in leaf_proof:
  j=leaf['source_original_actual_leaf_range'];target=leaf['source_future_genuine_mature_leaf_material_name'];mature=old.materials[names[target]]
  if target not in material_cache:material_cache[target]=age_material(bpy,young,mature,attribute,group_cache)
  mat=material_cache[target];idx=next((i for i,x in enumerate(mesh.materials)if x==mat),None)
  if idx is None:idx=len(mesh.materials);mesh.materials.append(mat)
  n=0
  for i in range(j['first_face'],j['last_face']):
   if indices[i]!=names['leaf_new']:continue
   indices[i]=idx;n+=1
  need(n>0,'actual original native young visible upper leaf faces absent');rows.append(dict(leaf=leaf['j'],actual_original_front_faces=n,actual_original_young_material=young.name,actual_mature_shader_source=mature.name,actual_aged_native_material=mat.name))
 mesh.polygons.foreach_set('material_index',indices);mesh.update()
 need(all(indices[i]==m for i,m in enumerate(oldm)if m!=names['leaf_new'])and all(indices[i]!=m for i,m in enumerate(oldm)if m==names['leaf_new']),'actual renewal source accidentally changed original non-upper material assignment')
 return rows
