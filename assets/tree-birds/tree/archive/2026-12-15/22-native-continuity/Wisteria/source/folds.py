"""A shared, editable native valve modifier on the previous 68 pod objects."""
def add_attribute(m,key,values,kind='FLOAT_VECTOR'):
    a=m.attributes.new(name=key,type=kind,domain='POINT')
    a.data.foreach_set(('vector' if kind=='FLOAT_VECTOR' else 'value'),np.ascontiguousarray(values,dtype='f').ravel())
def blank(c,v,count,mat):
    # Not a second visible harvest. The templates hold rest coordinates
    # and pose samples in local metres for the linked native modifiers.
    ps,faces,slots,nap=bridges(*grid(v,count),v,count)
    m=D.meshes.new(f'Grain · three seats {v}')
    m.from_pydata(ps[0].tolist(),[],faces)
    for a in mat[:3]:m.materials.append(a)
    m.polygons.foreach_set('material_index',np.asarray(slots,dtype='i'))
    m.polygons.foreach_set('use_smooth',np.ones(len(slots),dtype=bool))
    add_attribute(m,'Grain · rest',ps[1])
    add_attribute(m,'Grain · outside',nap,'FLOAT')
    for i,arr in enumerate(ps):add_attribute(m,'Grain · pose '+str(i),arr)
    m.update()
    o=D.objects.new(m.name,m);c.objects.link(o);o.hide_render=True;o.hide_viewport=True
    o['Grain · children']=count;o['Grain · variation']=v
    return o
def make_valves(source,nap):
    g=D.node_groups.new('Grain · Two valves from one seam','GeometryNodeTree');g.is_modifier=True
    ports={}
    for name,t in [('Pod','Geometry'),('Form','Object'),('At stalk','Vector'),('Direction','Vector'),('Size','Vector'),('Fill','Float'),('Dry','Float'),('Split','Float'),('Speed','Float'),('Pile','Float'),('Transfer','Float')]:
        p=g.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+t);ports[name]=p.identifier
        if name=='Direction':p.subtype='EULER'
    g.interface.new_socket(name='Fruit',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def wire(a,b):
        if hasattr(a,'node'):g.links.new(a,b)
        else:b.default_value=a
    def row(n,ins):
        for k,v in ins.items():wire(v,n.inputs[k])
        return n
    def node(kind,x,y,title,**ins):
        n=g.nodes.new(kind);n.label=title;n.location=(x,y)
        return row(n,ins)
    def math(op,x,y,a,b,name):
        n=node('ShaderNodeMath',x,y,name);n.operation=op
        return row(n,{0:a,1:b}).outputs[0]
    def phase(x,y,f,a,b,name):
        n=node('ShaderNodeMapRange',x,y,name);n.interpolation_type='SMOOTHSTEP';n.clamp=True
        return row(n,{'Value':f,'From Min':a,'From Max':b}).outputs[0]
    def read(name,x,y,kind='FLOAT_VECTOR'):
        n=node('GeometryNodeInputNamedAttribute',x,y,name);n.data_type=kind
        return row(n,{'Name':name}).outputs['Attribute']
    def put(geo,name,data,x,y):
        n=node('GeometryNodeStoreNamedAttribute',x,y,name);n.domain='POINT';n.data_type='FLOAT'
        return row(n,{'Name':name,'Geometry':geo,'Value':data}).outputs['Geometry']
    def rand(kind,a,b,seed,x,y,tag):
        n=node('FunctionNodeRandomValue',x,y,tag);n.data_type=kind
        live=lambda inputs,key:next(v for v in inputs if v.name==key and v.enabled)
        for k,v in [('Min',a),('Max',b),('Seed',seed)]:wire(v,live(n.inputs,k))
        return live(n.outputs,'Value')
    ip=node('NodeGroupInput',-2390,820,'Per-fruit dates').outputs
    clock=node('GeometryNodeInputSceneTime',-2390,1210,'Vine timeline').outputs['Frame']
    mesh=node('GeometryNodeObjectInfo',-1770,1540,'A linked folding table',Object=ip['Form'])
    mesh.transform_space='ORIGINAL'
    after=math('SUBTRACT',-1920,1132,clock,ip['Fill'],'Since green fruit')
    shade=math('SUBTRACT',-1920,864,clock,ip['Dry'],'Ripening')
    split=math('SUBTRACT',-1920,590,clock,ip['Split'],'Seam onset')
    speed=math('MULTIPLY',-1675,590,split,ip['Speed'],'Individual clock')
    t=read('Grain · pose 0',-1440,88)
    labels=['Filling','First hairline','Parting tips','Unlatch','Recoil','Full curl','Spring back']
    for j,(a,b) in enumerate([(0.,46.),(0.,2.),(2.,3.5),(3.5,5.),(5.,6.5),(6.5,8.5),(8.5,12.)]):
        x=-1170+266*j
        fac=phase(x,-260,after if not j else speed,a,b,labels[j])
        pos=read('Grain · pose '+str(j+1),x,50)
        n=node('ShaderNodeMix',x+16,450,labels[j]);n.data_type='VECTOR';n.clamp_factor=True
        sockets=lambda inputs,key:next(v for v in inputs if v.name==key and v.enabled)
        for k,v in [('Factor',fac),('A',t),('B',pos)]:wire(v,sockets(n.inputs,k))
        t=sockets(n.outputs,'Result')
    ripe=phase(-1092,1143,shade,0.,48.,'Green through leather')
    geo=put(mesh.outputs['Geometry'],'Grain · season',ripe,-752,1360)
    skin=node('GeometryNodeSetPosition',910,1310,'Flex the two sides',Geometry=geo,Position=t)
    rot=node('FunctionNodeEulerToRotation',869,767,'Stalk axis',Euler=ip['Direction'])
    transformed=node('GeometryNodeTransform',1170,1302,'Seat on native stalk',Geometry=skin.outputs[0],Translation=ip['At stalk'],Rotation=rot.outputs[0],Scale=ip['Size'])
    smooth=node('GeometryNodeSubdivisionSurface',1446,1310,'Tension rounds the lips',Mesh=transformed.outputs[0],Level=1)
    # Native tapered fibres, not camera-facing cards. Use fixed vertex indices.
    m=read('Grain · outside',1050,-78,'FLOAT')
    choose=math('GREATER_THAN',1355,-76,m,.7,'Outside only')
    rank=rand('FLOAT',0.,1.,135,1045,-385,'Stable fibres')
    accept=math('LESS_THAN',1355,-362,rank,ip['Pile'],'Density')
    mask=math('MULTIPLY',1601,-5,accept,choose,'Outer velvet')
    dirs=rand('FLOAT_VECTOR',(-.84,-.84,-.84),(.84,.84,.84),117,1071,-985,'Lean')
    n=node('GeometryNodeInputNormal',1050,-723,'Dry face').outputs[0]
    off=node('ShaderNodeVectorMath',1368,-752,'Brush with the surface');off.operation='ADD'
    row(off,{0:n,1:dirs})
    rise=node('FunctionNodeAlignEulerToVector',1687,-785,'With the valve',Vector=off.outputs[0]);rise.axis='Z'
    cone=node('GeometryNodeMeshCone',1035,-1609,'Tapered hair')
    row(cone,{'Vertices':4,'Radius Top':.0000017,'Radius Bottom':.000032,'Depth':.00057})
    sunk=node('GeometryNodeSetPosition',1356,-1594,'Into the nap',Geometry=cone.outputs['Mesh'],Offset=(0.,0.,-.000012))
    shade=node('GeometryNodeSetShadeSmooth',1657,-1595,'Soft tips',Geometry=sunk.outputs[0])
    layer=node('GeometryNodeSetMaterial',1914,-1378,'Short pile',Geometry=shade.outputs[0],Material=nap)
    span=rand('FLOAT',.38,1.15,67,1989,-369,'Uneven tips')
    fibre=node('GeometryNodeInstanceOnPoints',2330,250,'Velour',Points=smooth.outputs[0],Selection=mask,Instance=layer.outputs[0],Rotation=rise.outputs[0],Scale=span)
    realized=node('GeometryNodeRealizeInstances',2604,269,'Small shafts',Geometry=fibre.outputs[0])
    # Only the obsolete single skin is superseded. The tip of the
    # native pedicel and the complete animation are the original object's.
    ip2=node('NodeGroupInput',1685,1935,'Native fruit').outputs
    index=node('GeometryNodeInputIndex',1670,1651,'Original face index');body=math('LESS_THAN',1905,1874,index.outputs[0],7.,'The original seven stalk faces')
    still=node('GeometryNodeSeparateGeometry',2229,1943,'Keep every stalk face')
    still.domain='FACE';row(still,{'Geometry':ip2['Pod'],'Selection':body})
    join=node('GeometryNodeJoinGeometry',2860,1356,'Same attachment')
    for q in [still.outputs['Selection'],smooth.outputs[0],realized.outputs[0]]:wire(q,join.inputs[0])
    ip3=node('NodeGroupInput',2739,865,'Detach with the stalk').outputs
    date=node('GeometryNodeInputSceneTime',2640,439,'On the same clock').outputs['Frame']
    keep=math('LESS_THAN',2990,837,date,ip3['Transfer'],'Held up to release')
    switch=node('GeometryNodeSwitch',3247,1334,'The same shell passes into litter')
    switch.input_type='GEOMETRY';row(switch,{'Switch':keep,'True':join.outputs[0]})
    out=node('NodeGroupOutput',3530,1324,'Ripen on the vine')
    wire(switch.outputs[0],out.inputs['Fruit'])
    return g,ports
def fill(o,graph,ports,values):
    mod=o.modifiers.new('Grain · Velour, split and curl','NODES')
    mod.node_group=graph
    for name,v in values.items():mod[ports[name]]=v
    o.update_tag()
