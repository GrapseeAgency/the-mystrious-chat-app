"""Native source-only exact endpoint material mix for same-site fruit.
Use the existing complete unripe and ripe optical graphs, not a replacement
color palette. Clone active dry endpoint nodes into a copy of original
green material, preserve original slots/graphs and seam assignment. New
Object custom scalar supplies continuous ripening, switch at factor1.
No native execution, image, dehiscence or new physical geometry here.
"""
import hashlib,json
PROP='Existing_fruit_ripening_maturity'
PREFIX='Existing dry source • '
SUPPORTED=('ShaderNodeBsdfPrincipled','ShaderNodeTexCoord','ShaderNodeVectorMath','ShaderNodeTexNoise','ShaderNodeValToRGB','ShaderNodeBump','ShaderNodeMixRGB','ShaderNodeMath','ShaderNodeRGB','ShaderNodeValue','ShaderNodeSeparateColor','ShaderNodeTexVoronoi')
PROPS=('distribution','subsurface_method','operation','noise_dimensions','noise_type','noise_dimensions','normalize','noise_dimensions','invert','blend_type','clamp','use_clamp','use_alpha','from_instancer','voronoi_dimensions','feature','distance','attribute_name','attribute_type','mode')
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def hs(x):return hashlib.sha256(canon(x)).hexdigest()
def val(v):
 if isinstance(v,(float,int,str,bool)):return v
 if v is None:return None
 if hasattr(v,'name')and hasattr(v,'as_pointer'):return v.name
 try:return tuple(v)
 except TypeError:return None
def props(n):
 q={k:val(getattr(n,k))for k in set(PROPS)if hasattr(n,k)}
 if n.bl_idname=='ShaderNodeTexCoord':q['object']=val(n.object)
 if hasattr(n,'texture_mapping'):
  t=n.texture_mapping;q['texture_mapping']={k:val(getattr(t,k))for k in ('translation','rotation','scale','vector_type','mapping_x','mapping_y','mapping_z','min','max','use_min','use_max')if hasattr(t,k)}
 if hasattr(n,'color_mapping'):
  t=n.color_mapping;q['color_mapping']={k:val(getattr(t,k))for k in ('blend_type','blend_factor','blend_color','brightness','contrast','saturation','use_color_ramp')if hasattr(t,k)}
 if hasattr(n,'color_ramp'):
  c=n.color_ramp;q['color_ramp']=[c.interpolation,c.color_mode,c.hue_interpolation,[(float(e.position),tuple(e.color))for e in c.elements]]
 return q
def socket_rows(seq):
 return [(i,s.identifier,s.bl_idname,val(s.default_value)if hasattr(s,'default_value')else None)for i,s in enumerate(seq)]
def active(m):
 N=m.node_tree.nodes;out=[n for n in N if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output];assert len(out)==1
 o=out[0];assert o.inputs['Surface'].is_linked and len(o.inputs['Surface'].links)==1 and not o.inputs['Volume'].is_linked and not o.inputs['Displacement'].is_linked
 l=o.inputs['Surface'].links[0];root=l.from_node;so=l.from_socket
 active={};todo=[root]
 while todo:
  n=todo.pop()
  if n.name in active:continue
  assert n.bl_idname in SUPPORTED,n.bl_idname
  active[n.name]=n
  for s in n.inputs:
   for x in s.links:todo.append(x.from_node)
 return o,root,so,active
def idx(a,s):
 return next(i for i,x in enumerate(a)if x.as_pointer()==s.as_pointer())
def branch(m,root,so,active,normalize=lambda s:s):
 rows=sorted((normalize(n.name),n.bl_idname,socket_rows(n.inputs),socket_rows(n.outputs),props(n))for n in active.values())
 links=[]
 for l in m.node_tree.links:
  if l.from_node.name in active and l.to_node.name in active:
   links.append((normalize(l.from_node.name),idx(l.from_node.outputs,l.from_socket),normalize(l.to_node.name),idx(l.to_node.inputs,l.to_socket)))
 return dict(nodes=rows,links=sorted(links),root=[normalize(root.name),idx(root.outputs,so)])
def exact_prop_copy(old,new):
 # Set node modes before socket defaults. Unknown active node types
 # are explicitly rejected, never replaced with approximate data.
 for p in set(PROPS):
  if hasattr(old,p):
   assert hasattr(new,p)
   setattr(new,p,getattr(old,p))
 if old.bl_idname=='ShaderNodeTexCoord':new.object=old.object
 for a,plist in [('texture_mapping',('translation','rotation','scale','vector_type','mapping_x','mapping_y','mapping_z','min','max','use_min','use_max')),('color_mapping',('blend_type','blend_factor','blend_color','brightness','contrast','saturation','use_color_ramp'))]:
  if hasattr(old,a):
   o=getattr(old,a);n=getattr(new,a)
   for p in plist:
    if hasattr(o,p):setattr(n,p,getattr(o,p))
 if hasattr(old,'color_ramp'):
  oc=old.color_ramp;nc=new.color_ramp
  nc.interpolation=oc.interpolation;nc.color_mode=oc.color_mode;nc.hue_interpolation=oc.hue_interpolation
  while len(nc.elements)>2:nc.elements.remove(nc.elements[-1])
  assert len(oc.elements)>=2
  nc.elements[0].position=oc.elements[0].position;nc.elements[0].color=oc.elements[0].color
  nc.elements[1].position=oc.elements[-1].position;nc.elements[1].color=oc.elements[-1].color
  for e in list(oc.elements)[1:-1]:x=nc.elements.new(e.position);x.color=e.color
 assert len(old.inputs)==len(new.inputs)and len(old.outputs)==len(new.outputs)
 for a,b in zip(old.inputs,new.inputs):
  assert a.identifier==b.identifier and a.bl_idname==b.bl_idname
  if hasattr(a,'default_value'):
   assert hasattr(b,'default_value')
   av=a.default_value;bv=b.default_value
   if val(av)!=val(bv):b.default_value=av
 # No inactive output-value override or missing defaults. If a future
 # node has driven/nondefault outputs not copied here this gate stops.
 assert socket_rows(old.inputs)==socket_rows(new.inputs)and socket_rows(old.outputs)==socket_rows(new.outputs)and props(old)==props(new)
def build(D,green,dry,slug):
 assert green.use_nodes and dry.use_nodes and green!=dry
 name=('Provisional Jac'if slug=='jac'else'Silk')+' • same-site ripening one shell'
 assert name not in D.materials
 go,gr,gs,gset=active(green);do,dr,ds,dset=active(dry)
 og=branch(green,gr,gs,gset);od=branch(dry,dr,ds,dset)
 m=green.copy();m.name=name;N=m.node_tree.nodes;L=m.node_tree.links
 out,root,src,gclone=active(m);assert branch(m,root,src,gclone)==og
 clone={}
 for n0 in dset.values():
  x=N.new(n0.bl_idname);x.name=PREFIX+n0.name;assert x.name==PREFIX+n0.name;x.label=x.name;exact_prop_copy(n0,x);clone[n0.name]=x
 for l in dry.node_tree.links:
  if l.from_node.name in dset and l.to_node.name in dset:
   a=clone[l.from_node.name];b=clone[l.to_node.name];L.new(a.outputs[idx(l.from_node.outputs,l.from_socket)],b.inputs[idx(l.to_node.inputs,l.to_socket)])
 droot=clone[dr.name];dsocket=droot.outputs[idx(dr.outputs,ds)]
 assert branch(m,droot,dsocket,{n.name:n for n in clone.values()},lambda s:s[len(PREFIX):])==od
 attr=N.new('ShaderNodeAttribute');attr.name='Exact fruit source maturity object scalar';attr.label=attr.name;attr.attribute_type='OBJECT';attr.attribute_name=PROP
 mix=N.new('ShaderNodeMixShader');mix.name='Exact old green to exact old dry endpoint';mix.label=mix.name;L.new(attr.outputs['Fac'],mix.inputs[0]);L.new(src,mix.inputs[1]);L.new(dsocket,mix.inputs[2])
 L.remove(out.inputs['Surface'].links[0]);L.new(mix.outputs[0],out.inputs['Surface'])
 assert not out.inputs['Volume'].is_linked and not out.inputs['Displacement'].is_linked
 r=verify(green,dry,m)
 return m,r
def verify(green,dry,m):
 _,gr,gs,gset=active(green);_,dr,ds,dset=active(dry);oa=branch(green,gr,gs,gset);ob=branch(dry,dr,ds,dset)
 n=m.node_tree.nodes;mix=n['Exact old green to exact old dry endpoint'];attr=n['Exact fruit source maturity object scalar'];out=[x for x in n if x.bl_idname=='ShaderNodeOutputMaterial'and x.is_active_output][0]
 assert mix.bl_idname=='ShaderNodeMixShader' and attr.bl_idname=='ShaderNodeAttribute'and attr.attribute_type=='OBJECT'and attr.attribute_name==PROP
 assert mix.inputs[0].links[0].from_node==attr and mix.inputs[0].links[0].from_socket.name=='Fac' and out.inputs['Surface'].links[0].from_node==mix and not out.inputs['Volume'].is_linked and not out.inputs['Displacement'].is_linked
 p1=mix.inputs[1].links[0];p2=mix.inputs[2].links[0]
 gclone={x:n[x]for x in gset};dclone={PREFIX+x:n[PREFIX+x]for x in dset}
 assert branch(m,p1.from_node,p1.from_socket,gclone)==oa and branch(m,p2.from_node,p2.from_socket,dclone,lambda s:s[len(PREFIX):])==ob
 return dict(exact_old_green_endpoint_source_graph_sha256=hs(oa),exact_old_dry_endpoint_source_graph_sha256=hs(ob),actual_new_shader_endpoints_node_defaults_and_links_exact=True,actual_object_numeric_maturity_attribute=PROP,actual_output_surface_exact_shader_mix=True,actual_no_geometry_displacement=True)
