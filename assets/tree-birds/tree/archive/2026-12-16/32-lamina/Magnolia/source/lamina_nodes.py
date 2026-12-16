"""Editable first-leaf finishing layer. Never replaces the inherited donor surface."""
import bpy
BODY='Lamina • established blade displacement'
TENDER='Lamina • early-edge displacement'
LAYER='Leaf expansion on the old petiole'
def layer():
    G=bpy.data.node_groups.new('Lamina | same vein and petiole, softer blade','GeometryNodeTree')
    i=G.interface.new_socket
    i(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    opts=('First visible','Original release','Expansion weight','Tender weight')
    for k in opts:i(name=k,in_out='INPUT',socket_type='NodeSocketFloat')
    i(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N,L=G.nodes,G.links
    def n(t,name,x,y):
        p=N.new(t);p.name=p.label=name;p.location=x,y;return p
    def put(v,s):
        if isinstance(v,bpy.types.NodeSocket):L.new(v,s)
        else:s.default_value=v
    def m(t,name,a,b,x,y):
        q=n('ShaderNodeMath',name,x,y);q.operation=t
        put(a,q.inputs[0]);put(b,q.inputs[1]);return q.outputs[0]
    def s(a,b,name,x,y):
        q=n('ShaderNodeVectorMath',name,x,y);q.operation='SCALE'
        put(a,q.inputs[0]);put(b,q.inputs['Scale']);return q.outputs[0]
    def ramp(name,phase,fa,fb,ta,tb,x,y):
        q=n('ShaderNodeMapRange',name,x,y);q.interpolation_type='SMOOTHSTEP';q.clamp=True
        for k,a in zip(('Value','From Min','From Max','To Min','To Max'),(phase,fa,fb,ta,tb)):put(a,q.inputs[k])
        return q.outputs['Result']
    def attr(name,p,x,y):
        a=n('GeometryNodeInputNamedAttribute',name,x,y);a.data_type='FLOAT_VECTOR';put(p,a.inputs['Name']);return a.outputs['Attribute']
    src=n('NodeGroupInput','Existing first blade after its original fold',-1070,290).outputs
    fr=n('GeometryNodeInputSceneTime','Use the one existing timeline',-1060,-25).outputs['Frame']
    age=m('SUBTRACT','Time since the actual leaf first showed',fr,src['First visible'],-840,190)
    late=m('SUBTRACT','Time relative to the actual original leaf fall',fr,src['Original release'],-835,-130)
    rise=ramp('Surface unfolds onto the same stem',age,2,23,0.,1.,-609,221)
    dry=ramp('Drying easing stops before the old release',late,-18.,-2.,1.,0.,-614,-140)
    a=ramp('Soft margins begin to move',age,1.,9.,0.,1.,-615,-506)
    b=ramp('The blade holds itself as it hardens',age,10.,28.,1.,0.,-614,-849)
    t=m('MULTIPLY','Soft-edge phase, not another leaf',a,b,-390,-639)
    aa=m('MULTIPLY','Existing late rest has priority',rise,dry,-371,213)
    aa=m('MULTIPLY','Restraint, set per original blade',aa,src['Expansion weight'],-172,191)
    bb=m('MULTIPLY','Tender variation per blade',t,src['Tender weight'],-177,-569)
    w=s(attr('Baked from the same surface chart',BODY,-166,433),aa,'Entire broad blade: growing then drying',64,340)
    q=s(attr('The short rolled transition',TENDER,-168,-197),bb,'Tender camber across the continuous lamina',63,-167)
    g=n('ShaderNodeVectorMath','Shape overlay, not a new mesh',315,205);g.operation='ADD'
    put(w,g.inputs[0]);put(q,g.inputs[1])
    A=n('GeometryNodeSetPosition','Leave the original petiole and point indices in place',549,285)
    put(src['Geometry'],A.inputs['Geometry']);put(g.outputs[0],A.inputs['Offset'])
    Z=n('NodeGroupOutput','Same leaf by the time it falls',794,283);put(A.outputs[0],Z.inputs['Geometry'])
    return G
