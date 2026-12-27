"""Deterministic actual native shader graph readback, including physically
meaningful ramp values, node options and linked socket identity (not just
labels). Used by artist independent native stock."""
import hashlib,json
def material_graph(m):
 t=m.node_tree;rows=[]
 fields=('operation','data_type','blend_type','use_clamp','clamp','interpolation_type','feature','distance','voronoi_dimensions','noise_dimensions','distribution','subsurface_method','attribute_name','attribute_type','space','invert')
 def value(x):
  try:x=tuple(x)
  except TypeError:pass
  return x if isinstance(x,(int,float,bool,str,tuple))else None
 for n in t.nodes:
  options={k:value(getattr(n,k))for k in fields if hasattr(n,k)}
  sockets=[]
  for typ,ss in (('input',n.inputs),('output',n.outputs)):
   for s in ss:
    if not hasattr(s,'default_value'):continue
    x=value(s.default_value)
    if x is not None:sockets.append((typ,s.identifier,x))
  ramp=None
  if hasattr(n,'color_ramp'):
   r=n.color_ramp;ramp=dict(interpolation=r.interpolation,hue_interpolation=r.hue_interpolation,color_mode=r.color_mode,elements=[(float(e.position),tuple(e.color))for e in r.elements])
  rows.append(dict(name=n.name,type=n.bl_idname,options=options,actual_socket_defaults=sockets,actual_color_ramp=ramp))
 links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links)
 mfields={k:value(getattr(m,k))for k in ('diffuse_color','use_backface_culling','surface_render_method')if hasattr(m,k)}
 x=dict(actual_material=m.name,material_options=mfields,nodes=sorted(rows,key=lambda x:x['name']),links=links)
 return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
