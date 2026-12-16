"""An editable distal Z-flex over the original leaf skin; X/Y width and seat stay old."""
import bpy
LAYER='Draw of Air | distal leaf flex'
STIFF='Draw of Air | marked blade following its old branch'
ARMS=('First living frame','Original release frame','Protected stock X','Source tip X','Source half span',
      'Slow branch rate','Soft blade rate','Original branch phase','Original surface phase','Distal amplitude','Different neighbours')
def build():
    G=bpy.data.node_groups.new(LAYER,'GeometryNodeTree')
    def socket(n,io,k):G.interface.new_socket(name=n,in_out=io,socket_type=k)
    socket('Geometry','INPUT','NodeSocketGeometry')
    for k in ARMS:socket(k,'INPUT','NodeSocketFloat')
    socket('Geometry','OUTPUT','NodeSocketGeometry')
    N,L=G.nodes,G.links
    def node(t,n,x,y):
        p=N.new(t);p.name=p.label=n;p.location=x,y;return p
    def put(a,b):
        if isinstance(a,bpy.types.NodeSocket):L.new(a,b)
        else:b.default_value=a
    def m(t,n,a,b=None,x=0,y=0):
        q=node('ShaderNodeMath',n,x,y);q.operation=t;put(a,q.inputs[0])
        if b is not None:put(b,q.inputs[1])
        return q.outputs[0]
    def remap(n,v,li,hi,a,b,x,y):
        q=node('ShaderNodeMapRange',n,x,y);q.interpolation_type='SMOOTHSTEP';q.clamp=True
        for k,u in zip(('Value','From Min','From Max','To Min','To Max'),(v,li,hi,a,b)):put(u,q.inputs[k])
        return q.outputs['Result']
    z=node('NodeGroupInput','Retain the same local leaf coordinates',-1340,630).outputs
    w=node('GeometryNodeInputPosition','Original donor dimensions',-1340,250)
    u=node('ShaderNodeSeparateXYZ','Midrib, entire margin, and surface',-1125,275)
    put(w.outputs['Position'],u.inputs['Vector']);x,y=u.outputs['X'],u.outputs['Y']
    t=remap('No movement at the proximal blade or petiole',x,z['Protected stock X'],z['Source tip X'],0.,1.,-888,477)
    dist=m('POWER','A smooth rise towards the freely moving tip',t,1.31,-662,488)
    fr=node('GeometryNodeInputSceneTime','Same archived seasonal time',-1320,-83).outputs['Frame']
    age=m('SUBTRACT','Age from the actual visible leaf',fr,z['First living frame'],-1145,-72)
    fall=m('SUBTRACT','Frames until its exact old release',z['Original release frame'],fr,-1143,-300)
    warm=remap('Emerge and open on their existing attachments',age,5.,16.,0.,1.,-881,-4)
    dry=remap('Tissue is quiet before the original leaf fall',fall,8.,21.,0.,1.,-884,-410)
    work=m('MULTIPLY','Only attached, live tissue',warm,dry,-644,-43)
    s=m('MULTIPLY','Inherit the slower branch rhythm',fr,z['Slow branch rate'],-1106,-645)
    v=m('MULTIPLY','And the original softer surface rhythm',fr,z['Soft blade rate'],-1106,-906)
    s=m('ADD','Existing branch phase',s,z['Original branch phase'],-877,-633)
    v=m('ADD','Existing surface phase',v,z['Original surface phase'],-874,-886)
    lag=m('MULTIPLY','Distal tissue follows a fraction later',t,.68,-647,-627)
    lead=m('SUBTRACT','Slow flex trails the old stem motion',s,lag,-417,-630)
    slow=m('SINE','The outside of the blade gives gently',lead,None,-210,-632)
    w=m('DIVIDE','Cross-blade location',y,z['Source half span'],-647,-879)
    w=m('MULTIPLY','The two margins do not lift identically',w,1.62,-441,-894)
    w0=m('ADD','Original, stable leaf-to-leaf differences',v,z['Different neighbours'],-648,-1092)
    roll=m('ADD','Small ripple spreading across the existing blade',w0,w,-213,-898)
    ripple=m('SINE','Local margin ripple without a moving socket',roll,None,18,-906)
    slow=m('MULTIPLY','Main displacement',slow,.78,6,-632)
    ripple=m('MULTIPLY','Subordinate edge softness',ripple,.22,239,-887)
    total=m('ADD','Continuous pressure response',slow,ripple,432,-632)
    F=m('MULTIPLY','Laminar stiffness, no additional petiole rotation',work,z['Distal amplitude'],-218,-78)
    F=m('MULTIPLY','Untouched inside the protected edge',F,dist,221,357)
    Z=m('MULTIPLY','Local Z only; planform span is exact',F,total,532,315)
    V=node('ShaderNodeCombineXYZ','Offset through the cuticle, without altering length or width',737,308);put(Z,V.inputs['Z'])
    modify=node('GeometryNodeSetPosition','Same editable vertices, gently flexed',944,403)
    put(z['Geometry'],modify.inputs['Geometry']);put(V.outputs[0],modify.inputs['Offset'])
    end=node('NodeGroupOutput','Original released leaves unaffected',1168,400)
    put(modify.outputs['Geometry'],end.inputs['Geometry'])
    return G
def give(o,g,coord,d):
    keys={k.name:k.identifier for k in g.interface.items_tree if getattr(k,'in_out',None)=='INPUT'}
    m=o.modifiers.new(LAYER,'NODES');m.node_group=g
    for k,v in d.items():m[keys[k]]=float(v)
    return m
