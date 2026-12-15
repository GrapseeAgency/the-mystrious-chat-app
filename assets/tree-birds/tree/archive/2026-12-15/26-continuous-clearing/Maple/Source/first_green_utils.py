"""First Green: native Blender node, geometry and keyframe helpers."""
import bpy,numpy as np
from mathutils import Vector as V
D=bpy.data
def first(items,prefix):return next(o for o in items if o.name.startswith(prefix))
def attach(g,n,k,value):
    if hasattr(value,'node'):g.links.new(value,n.inputs[k])
    elif value is not None:n.inputs[k].default_value=value
def new(g,kind,name,x,y):
    n=g.nodes.new(kind);n.name=n.label=name;n.location=(x,y);return n
def op(g,kind,a,b,name,x,y):
    n=new(g,'ShaderNodeMath',name,x,y);n.operation=kind
    attach(g,n,0,a);attach(g,n,1,b);return n.outputs[0]
def vec(g,kind,a,b,name,x,y):
    n=new(g,'ShaderNodeVectorMath',name,x,y);n.operation=kind
    attach(g,n,0,a);attach(g,n,'Scale' if kind=='SCALE' else 1,b);return n.outputs[0]
def combo(g,v,name,x,y):
    n=new(g,'ShaderNodeCombineXYZ',name,x,y)
    for k,q in enumerate(v):attach(g,n,k,q)
    return n.outputs[0]
def ramp(g,a,lo,hi,start,end,name,x,y):
    n=new(g,'ShaderNodeMapRange',name,x,y);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
    for ix,q in enumerate([a,lo,hi,start,end]):attach(g,n,ix,q)
    return n.outputs[0]
def blend(g,t,lo,hi,name,x,y,mode='MIX'):
    n=new(g,'ShaderNodeMixRGB',name,x,y);n.blend_type=mode
    for ix,q in enumerate([t,lo,hi]):attach(g,n,ix,q)
    return n.outputs[0]
def attr(g,tag,mode,x,y):
    n=new(g,'GeometryNodeInputNamedAttribute',tag,x,y);n.data_type=mode;n.inputs['Name'].default_value=tag
    return n.outputs['Attribute']
def read(o,k):
    v=o.data.attributes[k]
    name,m,dt=('vector',3,'f')if v.data_type=='FLOAT_VECTOR'else('value',1,'i'if v.data_type=='INT'else'f')
    a=np.empty(len(o.data.vertices)*m,dt);v.data.foreach_get(name,a);return a if m==1 else a.reshape(-1,3)
def stamp(o,k,p):
    p=np.asarray(p);isvector=p.ndim>1;integer=k in ('variant','shoot_id','fg_socket','fg_line')
    t='FLOAT_VECTOR' if isvector else ('INT' if integer else 'FLOAT')
    o.data.attributes.new(k,t,'POINT')
    o.data.attributes[k].data.foreach_set('vector'if isvector else'value',np.asarray(p,'i'if integer else'f').ravel())
def raw(ob,j=0):
    d=ob.data.shape_keys.key_blocks[j].data
    v=np.empty(len(d)*3,'f');d.foreach_get('co',v);return v.reshape(-1,3)
def paint(nt,key,x,y,kind='GEOMETRY'):
    p=new(nt,'ShaderNodeAttribute',key,x,y);p.attribute_type=kind;p.attribute_name=key;return p
def group(label,inputs,outputs,x,y):
    g=D.node_groups.new(label,'GeometryNodeTree')
    for kind,items in [('INPUT',inputs),('OUTPUT',outputs)]:
        for name,t in items:g.interface.new_socket(name=name,in_out=kind,socket_type='NodeSocket'+t)
    a=new(g,'NodeGroupInput','At the node',x,1550)
    b=new(g,'NodeGroupOutput','Further along',y,1590)
    return g,a,b
def keys(b,path,points):
    for t,v in points:setattr(b,path,v);b.keyframe_insert(data_path=path,frame=t)
    ad=b.id_data.animation_data
    for ch in ad.action.fcurves:
        if ch.data_path==b.path_from_id(path):
            for pt in ch.keyframe_points:pt.interpolation='LINEAR'
def obj(col,name,points,faces,materials,ix=None):
    m=D.meshes.new(name);m.from_pydata([tuple(z)for z in points],[],faces)
    for mat in materials:m.materials.append(mat)
    if faces:
        m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        if ix is not None:m.polygons.foreach_set('material_index',np.asarray(ix,'i'))
    m.update();o=D.objects.new(name,m);col.objects.link(o);return o
def active(o,start):
    for typ in ('hide_viewport','hide_render'):
        for t,v in ((1,True),(start-1,True),(start,False)):
            setattr(o,typ,v);o.keyframe_insert(data_path=typ,frame=t)

