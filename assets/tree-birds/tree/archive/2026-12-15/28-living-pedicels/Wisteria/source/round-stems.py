"""Build a slender native tube from the three actual animated ring centres.
Only the evaluated stalk is replaced by this modifier; no original control
cage or flower body is edited. Both existing contact rings are reproduced."""
import bpy,math
D=bpy.data
STATION='Fusa · same flower stem station'
SIDE='Fusa · old rim side'
RADIUS='Fusa · intended skin radius'

def template(rows,collection):
    n=8;points=[];faces=[]
    for t in rows:
        for h in range(n):
            r=h*math.tau/n
            points.append((.0006*math.cos(r),.0006*math.sin(r),.020*t))
    for k in range(len(rows)-1):
        for u in range(n):
            j=(u+1)%n
            faces.append((k*n+u,k*n+j,(k+1)*n+j,(k+1)*n+u))
    name='Fusa · %d-station construction tube'%len(rows)
    m=D.meshes.new(name);m.from_pydata(points,[],faces)
    m.attributes.new(STATION,'FLOAT','POINT').data.foreach_set('value',[t for t in rows for _ in range(n)])
    m.attributes.new(SIDE,'FLOAT','POINT').data.foreach_set('value',[float(h)for t in rows for h in range(n)])
    obj=D.objects.new(name,m);collection.objects.link(obj)
    for f in m.polygons:f.use_smooth=True
    return obj

def groups(s):
    c=D.collections.new('07  /  Fusa · construction profiles')
    s.collection.children.link(c);c.hide_viewport=True;c.hide_render=True
    # The .3 and .7 rings are fixed tangent joins. The intervening stations
    # follow the same analytic curve, not a widened subdivision surface.
    specs={1:[0.,.30,.50,.70,1.],2:[0.,.15,.30,.40,.50,.60,.70,.85,1.]}
    return {k:one_group(template(rows,c),k)for k,rows in specs.items()}

def one_group(profile,quality):
    g=D.node_groups.new('Fusa · supple stalk, exact seats [%d]'%quality,'GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    n=g.nodes;link=g.links.new
    count=[0]
    def add(ty,label=''):
        o=n.new(ty)
        k=count[0];count[0]+=1
        o.location=(-1350+(k//12)*208,640-(k%12)*139)
        if label:o.label=label
        return o
    def connect(dst,v):
        if isinstance(v,(str,float,int,tuple,list)):dst.default_value=v
        else:link(v,dst)
    def f(op,a,b=0,c=0):
        u=add('ShaderNodeMath');u.operation=op
        for w,v in zip(u.inputs,(a,b,c)):connect(w,v)
        return u.outputs['Value']
    def va(op,a,b=None,c=None):
        v=add('ShaderNodeVectorMath');v.operation=op
        connect(v.inputs[0],a)
        if b is not None:connect(v.inputs[1],b)
        if c is not None:connect(v.inputs['Scale'],c)
        return v.outputs['Value' if op in ('LENGTH','DOT_PRODUCT','DISTANCE')else 'Vector']
    def plus(a,b):return va('ADD',a,b)
    def sub(a,b):return va('SUBTRACT',a,b)
    def scale(a,t):return va('SCALE',a,c=t)
    def unit(a):return va('NORMALIZE',a)
    def length(a):return va('LENGTH',a)
    def dot(a,b):return va('DOT_PRODUCT',a,b)
    def upright(a,t):return unit(sub(a,scale(t,dot(a,t))))
    def vmix(a,b,t):return plus(a,scale(sub(b,a),t))
    def mix(a,b,t):return f('ADD',a,f('MULTIPLY',f('SUBTRACT',b,a),t))
    def clamp(t):return f('MINIMUM',1.,f('MAXIMUM',0.,t))
    def choice(kind,cond,if_true,if_false):
        v=add('GeometryNodeSwitch');v.input_type=kind
        for k,e in [('Switch',cond),('True',if_true),('False',if_false)]:connect(v.inputs[k],e)
        return v.outputs[0]
    a=add('NodeGroupInput','Original evaluated flower: all old keys already applied')
    orig=a.outputs['Geometry']
    idx=add('GeometryNodeInputIndex').outputs['Index']
    separates=add('GeometryNodeSeparateGeometry','Leave all original calyx and petal faces');separates.domain='FACE'
    link(orig,separates.inputs['Geometry']);connect(separates.inputs['Selection'],f('LESS_THAN',idx,8.))
    body=add('GeometryNodeStoreNamedAttribute')
    body.data_type='FLOAT';body.domain='POINT';body.inputs['Name'].default_value=STATION;body.inputs['Value'].default_value=-9.
    link(separates.outputs['Inverted'],body.inputs['Geometry'])
    old=add('GeometryNodeInputPosition').outputs['Position']
    def last(i):
        o=add('GeometryNodeSampleIndex');o.domain='POINT';o.data_type='FLOAT_VECTOR';o.clamp=False
        link(orig,o.inputs['Geometry']);link(old,o.inputs['Value']);connect(o.inputs['Index'],i)
        return o.outputs['Value']
    def center(i):
        A=last(i);B=last(i+1);C=last(i+2);E=last(i+3)
        return scale(plus(plus(A,B),plus(C,E)),.25),A,B
    C0,U0,V0=center(0);C1,U1,_=center(4);C2,U2,_=center(8)
    p0=sub(C1,C0);p1=sub(C2,C1)
    T0=unit(p0);T1=unit(p1)
    cut=f('MULTIPLY',f('MINIMUM',length(p0),length(p1)),.36)
    left=sub(C1,scale(T0,cut));right=plus(C1,scale(T1,cut))
    tt=add('GeometryNodeInputNamedAttribute');tt.data_type='FLOAT';tt.inputs['Name'].default_value=STATION
    us=add('GeometryNodeInputNamedAttribute');us.data_type='FLOAT';us.inputs['Name'].default_value=SIDE
    t=tt.outputs['Attribute'];j=us.outputs['Attribute']
    u=clamp(f('DIVIDE',f('SUBTRACT',t,.30),.40))
    v=clamp(f('DIVIDE',t,.30));w=clamp(f('DIVIDE',f('SUBTRACT',t,.70),.30))
    Q=vmix(vmix(left,C1,u),vmix(C1,right,u),u)
    x=choice('VECTOR',f('LESS_THAN',t,.30),vmix(C0,left,v),choice('VECTOR',f('GREATER_THAN',t,.70),vmix(right,C2,w),Q))
    tangent=unit(vmix(T0,T1,u))
    Z0=sub(U0,C0);Z2=sub(U2,C2);X=upright(vmix(unit(Z0),unit(Z2),t),tangent)
    y0=va('CROSS_PRODUCT',T0,upright(Z0,T0))
    orient=f('SIGN',dot(y0,sub(V0,C0)))
    Y=scale(va('CROSS_PRODUCT',tangent,X),orient)
    original_r0=length(Z0);original_r1=length(sub(U1,C1));original_r2=length(Z2)
    r=choice('FLOAT',f('LESS_THAN',t,.5),mix(original_r0,original_r1,clamp(f('MULTIPLY',2,t))),
        mix(original_r1,original_r2,clamp(f('SUBTRACT',f('MULTIPLY',2,t),1))))
    turn=f('MULTIPLY',j,math.pi/4.)
    around=plus(scale(X,f('COSINE',turn)),scale(Y,f('SINE',turn)))
    p=plus(x,scale(around,r))
    # Reproduce the exact existing rings at their physical contacts, with
    # one midpoint per old edge; no new opening across either end.
    old_sector=f('FLOOR',f('MULTIPLY',j,.5));rem=f('MODULO',j,2.)
    following=f('MODULO',f('ADD',old_sector,1.),4.)
    def old_edge(offset):
        return vmix(last(f('ADD',old_sector,offset)),last(f('ADD',following,offset)),f('MULTIPLY',rem,.5))
    p=choice('VECTOR',f('LESS_THAN',t,.00001),old_edge(0),choice('VECTOR',f('GREATER_THAN',t,.99999),old_edge(8),p))
    skin=add('GeometryNodeObjectInfo','Static ring topology, shared by all live stalks')
    skin.transform_space='ORIGINAL';skin.inputs['Object'].default_value=profile
    skin.inputs['As Instance'].default_value=False
    setpos=add('GeometryNodeSetPosition','The centreline has a controlled round joint and the original section radius')
    link(skin.outputs['Geometry'],setpos.inputs['Geometry']);link(p,setpos.inputs['Position'])
    keep=add('GeometryNodeStoreNamedAttribute','Exposes the intended radius for independent native checks')
    keep.domain='POINT';keep.data_type='FLOAT';keep.inputs['Name'].default_value=RADIUS
    link(setpos.outputs['Geometry'],keep.inputs['Geometry']);link(r,keep.inputs['Value'])
    mat=add('GeometryNodeSetMaterial','Original raceme axis material');mat.inputs['Material'].default_value=D.materials['08 · Raceme axis']
    link(keep.outputs['Geometry'],mat.inputs['Geometry'])
    smooth=add('GeometryNodeSetShadeSmooth','True tube; no wedged frame at the turn')
    if hasattr(smooth,'domain'):smooth.domain='FACE'
    smooth.inputs['Shade Smooth'].default_value=True;link(mat.outputs['Geometry'],smooth.inputs['Geometry'])
    face=add('GeometryNodeFlipFaces','Keep true outward normals for both native rim orientations')
    target=face.inputs.get('Mesh')
    if target is None:target=face.inputs['Geometry']
    link(smooth.outputs['Geometry'],target);connect(face.inputs['Selection'],f('LESS_THAN',orient,0.))
    source=face.outputs.get('Mesh')
    if source is None:source=face.outputs['Geometry']
    j0=add('GeometryNodeJoinGeometry');link(body.outputs['Geometry'],j0.inputs['Geometry']);link(source,j0.inputs['Geometry'])
    end=add('NodeGroupOutput');link(j0.outputs['Geometry'],end.inputs['Geometry'])
    return g

def apply_stem(o,rec,design):
    assert not o.modifiers and len(o.data.vertices)==157
    mod=o.modifiers.new('Fusa · bending the original flower stalk','NODES');mod.node_group=design[int(rec['level'])]
    o['Fusa · original stalk points']=12
    o['Fusa · original knot degrees']=float(rec['turn_deg'])
    o['Fusa · old flower axis']=o.parent.name
    o['Fusa · amount of refinement']=int(rec['level'])
