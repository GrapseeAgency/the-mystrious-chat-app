"""Fine, short-lived guard hairs on the living leaflet surface.
Use each actual leaf calendar and evaluated render positions, not an emitter
detached from the animation. Recedes as individual leaves open."""
import bpy,math
def nap():
    mat=bpy.data.materials.new('Sprig · Silver on the first leaves')
    mat.use_nodes=True;mat.diffuse_color=(.655,.564,.348,1)
    b=mat.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=mat.diffuse_color
    b.inputs['Roughness'].default_value=.64;b.inputs['Sheen Weight'].default_value=.36
    b.inputs['Specular IOR Level'].default_value=.255
    g=bpy.data.node_groups.new('Sprig · A brief coat of down','GeometryNodeTree')
    g.is_modifier=True
    ports={}
    for n in ['Leaf','First','Second','Third','Youth','Origin','Density','Reach','Lean']:
        p=g.interface.new_socket(name=n,in_out='INPUT',socket_type=('NodeSocketGeometry' if n=='Leaf' else 'NodeSocketFloat'))
        ports[n]=p.identifier
    g.interface.new_socket(name='Result',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(id,x,y,name):
        n=g.nodes.new(id);n.label=name;n.location=(x,y);return n
    def connect(v,d):
        if hasattr(v,'node'):g.links.new(v,d)
        else:d.default_value=v
    def feed(n,values):
        for i,v in values.items():connect(v,n.inputs[i])
        return n
    def calc(op,a,b,x,y,name):
        n=node('ShaderNodeMath',x,y,name);n.operation=op
        feed(n,{0:a,1:b});return n.outputs[0]
    def vector(op,a,b,x,y,name):
        n=node('ShaderNodeVectorMath',x,y,name);n.operation=op
        feed(n,{0:a,3 if op=='SCALE'else 1:b});return n.outputs[0]
    def random(kind,a,b,seed,x,y,tag):
        n=node('FunctionNodeRandomValue',x,y,tag);n.data_type=kind
        pick=lambda sockets,key:next(i for i in sockets if i.name==key and i.enabled)
        for key,value in [('Min',a),('Max',b),('Seed',seed)]:connect(value,pick(n.inputs,key))
        return pick(n.outputs,'Value')
    ip=node('NodeGroupInput',-2170,530,'Individual clocks').outputs
    out=node('NodeGroupOutput',1685,484,'Same leaf with juvenile down')
    clock=node('GeometryNodeInputSceneTime',-2100,1080,'Living timeline').outputs['Frame']
    gates=[]
    for i,t in enumerate(['First','Second','Third']):
        y=1810-i*343
        dt=calc('SUBTRACT',clock,ip[t],-1850,y,'Days of growth')
        f=calc('DIVIDE',dt,ip['Youth'],-1640,y,'Age per flush')
        curve=node('ShaderNodeMapRange',-1430,y,'Fine hair wears away')
        curve.interpolation_type='SMOOTHERSTEP';curve.clamp=True
        feed(curve,{'Value':f,'From Min':.425,'From Max':1.,'To Min':1.,'To Max':0.})
        live=calc('GREATER_THAN',dt,-.002,-1210,y,'After budbreak')
        gates.append(calc('MULTIPLY',live,curve.outputs[0],-990,y,'Current only'))
    stage=calc('MAXIMUM',gates[0],gates[1],-760,1750,'First return')
    stage=calc('MAXIMUM',stage,gates[2],-540,1670,'Second return')
    amount=calc('MULTIPLY',stage,ip['Reach'],-280,1640,'Length fades with age')
    enabled=calc('GREATER_THAN',stage,.005,-280,1230,'Active tissue')
    # The same index always sees the same orientation, even on windy days.
    normal=node('GeometryNodeInputNormal',-1760,-236,'Growing surface').outputs[0]
    noise=random('FLOAT_VECTOR',(-.76,-.82,-.68),(.71,.88,.62),17,-1500,-419,'Soft variation')
    n1=vector('ADD',normal,noise,-1240,-235,'Divergent ends')
    sign=random('FLOAT',-.83,1.,23,-1460,-921,'Two sides')
    tip=calc('GREATER_THAN',sign,0.,-1230,-797,'Side')
    tip=calc('MULTIPLY_ADD',tip,2.,-976,-779,'Polarity')
    tip.node.inputs[2].default_value=-1.
    n2=vector('SCALE',n1,tip,-731,-251,'Under and over')
    orient=node('FunctionNodeAlignEulerToVector',-424,-250,'Outward')
    orient.axis='Z';connect(n2,orient.inputs['Vector'])
    near=node('GeometryNodeInputMeshVertexNeighbors',-1760,370,'Margin or interior')
    rim=calc('LESS_THAN',near.outputs['Vertex Count'],3.5,-1540,366,'Blade edge')
    border=calc('MULTIPLY',rim,.617,-1320,334,'Edge weighting')
    threshold=calc('ADD',border,ip['Density'],-1100,334,'Interior flecks')
    rank=random('FLOAT',0.,1.,109,-1290,694,'Stable roots')
    chosen=calc('LESS_THAN',rank,threshold,-887,519,'Selected sites')
    chosen=calc('MULTIPLY',enabled,chosen,-607,540,'Young tissue only')
    variation=random('FLOAT',.41,1.14,207,-270,837,'Individual length')
    span=calc('MULTIPLY',variation,amount,-30,790,'Actual length')
    cone=node('GeometryNodeMeshCone',-1862,-1480,'Slender fibre')
    feed(cone,{'Vertices':5,'Side Segments':3,'Radius Top':.0000027,'Radius Bottom':.000041,'Depth':.00099})
    # Lean grows along a fibre. No particle cache, handler, or per-frame RNG.
    p=node('GeometryNodeInputPosition',-1605,-1670,'Fibre coordinates')
    sep=node('ShaderNodeSeparateXYZ',-1424,-1680,'Height')
    connect(p.outputs[0],sep.inputs[0])
    z=sep.outputs['Z'];bend=calc('MULTIPLY',z,z,-1210,-1690,'Curve')
    x=calc('MULTIPLY',bend,ip['Lean'],-964,-1610,'Sunward bend')
    v=node('ShaderNodeCombineXYZ',-740,-1610,'Lean')
    feed(v,{'X':x,'Z':ip['Origin']})
    roll=node('GeometryNodeSetPosition',-546,-1420,'Curved tapered shaft')
    feed(roll,{'Geometry':cone.outputs['Mesh'],'Offset':v.outputs[0]})
    shade=node('GeometryNodeSetShadeSmooth',-304,-1401,'Soft round edge')
    feed(shade,{'Geometry':roll.outputs[0]})
    layer=node('GeometryNodeSetMaterial',-101,-1418,'Pale hairs')
    feed(layer,{'Geometry':shade.outputs[0],'Material':mat})
    inst=node('GeometryNodeInstanceOnPoints',300,186,'Sprout from current surface')
    feed(inst,{'Points':ip['Leaf'],'Selection':chosen,'Instance':layer.outputs[0],'Rotation':orient.outputs[0],'Scale':span})
    real=node('GeometryNodeRealizeInstances',590,190,'Native render geometry')
    connect(inst.outputs[0],real.inputs['Geometry'])
    join=node('GeometryNodeJoinGeometry',907,478,'Keep the original blade')
    connect(real.outputs[0],join.inputs[0]);connect(ip['Leaf'],join.inputs[0])
    switch=node('GeometryNodeSwitch',1325,488,'Rest is the untouched leaf');switch.input_type='GEOMETRY'
    feed(switch,{'Switch':enabled,'False':ip['Leaf'],'True':join.outputs[0]})
    connect(switch.outputs[0],out.inputs['Result'])
    return g,ports
def coat(o,graph,ports,clocks,time,reach,density,lean=371.):
    mod=o.modifiers.new('Sprig · Growing down','NODES')
    mod.node_group=graph;mod.show_viewport=False
    dates=(list(clocks)+[5000.,5000.,5000.])[:3]
    for name,value in zip(['First','Second','Third','Youth','Origin','Density','Reach','Lean'],dates+[time,-.000014,density,reach,lean]):
        mod[ports[name]]=float(value)
    o.update_tag()
    return mod
