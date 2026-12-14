"""Magnolia × soulangeana / Unfurl · one leaf, two surfaces.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='3b5242b57f40bccc33481a0ace0a8bf016d6ad92dc4c1cdfb28e8954bbfc2a7f'
REF='1d9a1bc35289f5f812ea303c86b7384e4dc4c934'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('Axil')
t0=time.time()
def log(*a): print('UNFURL',round(time.time()-t0,2),*a,flush=True)
g=np.random.default_rng(112716)
def ar(v,field='co'):
 q=np.empty(len(v)*3,dtype='f');v.foreach_get(field,q);return q.reshape(-1,3).astype('d')
def put(v,q,field='co'):
 assert np.isfinite(q).all(); v.foreach_set(field,np.asarray(q,dtype='f').ravel())
def attr(ob,k):
 a=ob.data.attributes[k].data;x=np.empty(len(a),dtype='f');a.foreach_get('value',x);return x.astype('d')
def xyz(ob,k):return ar(ob.data.attributes[k].data,'vector')
def add(ob,k,x):
 v=np.ndim(x)==2
 if k not in ob.data.attributes:ob.data.attributes.new(k,'FLOAT_VECTOR' if v else 'FLOAT','POINT')
 ob.data.attributes[k].data.foreach_set('vector' if v else 'value',np.asarray(x,dtype='f').ravel())
def bind(t,node,i,x):
 if isinstance(x,bpy.types.NodeSocket):t.links.new(x,node.inputs[i])
 else:node.inputs[i].default_value=x
def node(t,typ,title,x,y,*inputs):
 n=t.nodes.new(typ);n.label=n.name=title;n.location=(x,y)
 for i,v in inputs:bind(t,n,i,v)
 return n
def mathn(t,op,a,b,title,x,y):
 n=node(t,'ShaderNodeMath',title,x,y,(0,a),(1,b));n.operation=op;return n.outputs[0]
def vec(t,op,a,b,title,x,y):
 n=node(t,'ShaderNodeVectorMath',title,x,y,(0,a),(3 if op=='SCALE' else 1,b));n.operation=op
 return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
def att(t,key,x,y,vector=False):
 n=node(t,'GeometryNodeInputNamedAttribute',key,x,y,('Name',key))
 n.data_type='FLOAT_VECTOR' if vector else 'FLOAT';return n.outputs['Attribute']
def ramp(t,a,L,H,A,B,title,x,y):
 n=node(t,'ShaderNodeMapRange',title,x,y,(0,a),(1,L),(2,H),(3,A),(4,B));n.interpolation_type='SMOOTHSTEP';return n.outputs[0]
def mix(t,f,a,b,name,x,y,mode='MIX'):
 n=node(t,'ShaderNodeMixRGB',name,x,y,(0,f),(1,a),(2,b));n.blend_type=mode;return n.outputs[0]
def newgeom(name):
 t=bpy.data.node_groups.new(name,'GeometryNodeTree')
 t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 return t
def keyed(socket,values):
 for f,v in values:socket.default_value=v;socket.keyframe_insert(data_path='default_value',frame=f)
def pad(fc,pairs,eased=False):
 if not pairs:return
 n=len(fc.keyframe_points);fc.keyframe_points.add(len(pairs))
 for j,(fr,val) in enumerate(pairs):
  k=fc.keyframe_points[n+j];k.co=(fr,val)
  k.interpolation='BEZIER' if eased else 'LINEAR'
  if eased:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
 fc.update()
def calendar(year,day):return 1144+(year-2)*365+day
def relief(tbs,height,strength,distance,label):
 t=tbs.id_data;n=node(t,'ShaderNodeBump',label,1279,-521,('Height',height),('Strength',strength),('Distance',distance))
 if tbs.inputs['Normal'].links:bind(t,n,'Normal',tbs.inputs['Normal'].links[0].from_socket)
 bind(t,tbs,'Normal',n.outputs[0])
def tint(mat,pigment,glow=False):
 t=mat.node_tree
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):bind(t,n,0,pigment)
  if glow and n.type=='BSDF_PRINCIPLED':bind(t,n,'Emission Color',pigment)
def noise(t,co,scale,detail,label,x,y):
 q=node(t,'ShaderNodeTexNoise',label,x,y,('Vector',co),('Scale',scale),('Detail',detail))
 return q.outputs['Fac']
def mat(name,col,r=.5,sheen=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF']
 bs.inputs['Roughness'].default_value=r;bs.inputs[0].default_value=(*col,1)
 bs.inputs['Sheen Weight'].default_value=sheen;return m
def smooth(t):
    u=np.clip(t,0.,1.);return u*u*(3.-2.*u)
def norm(v): return np.linalg.norm(v,axis=-1)
def normalized(v):return v/np.maximum(1e-9,norm(v))[...,None]
def qtrack(t,seq,x,y,title):
    v=node(t,'ShaderNodeValue',title,x,y).outputs[0];keyed(v,seq)
    return v
def rekey(t):
    if t.animation_data is None:return
    for fc in t.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
def channel(t,name,schedule,x,y):
    f=qtrack(t,schedule,x,y,name)
    fc=t.animation_data.action.fcurves.find(f.path_from_id('default_value'))
    if fc:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
    return f
def fixed(title,aim,direction,width,stop,lens):
    template=s.camera;c=template.copy();c.data=template.data.copy()
    c.animation_data_clear();c.data.animation_data_clear()
    # Fixed optics must not inherit Flax's dynamic vertex-group offset.
    c.parent=None;c.rotation_mode='XYZ';c.data.dof.focus_object=None
    for h in list(c.constraints):c.constraints.remove(h)
    c.name=c.data.name=title;template.users_collection[0].objects.link(c)
    for k in list(c.keys()):del c[k]
    c.data.type='PERSP';c.data.sensor_width=36.;c.data.sensor_fit='HORIZONTAL'
    c.data.lens=lens;c.data.clip_start=.001;c.data.clip_end=200.
    c.data.dof.use_dof=True;c.data.dof.focus_distance=width*lens/36.
    c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
    u=V(direction).normalized();c.location=V(aim)+u*c.data.dof.focus_distance
    c.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();c['Fixed field width (m)']=width
    return c



def plus(t,a,b,n,x,y):return mathn(t,'ADD',a,b,n,x,y)
def sub(t,a,b,n,x,y):return mathn(t,'SUBTRACT',a,b,n,x,y)
def prod(t,a,b,n,x,y):return mathn(t,'MULTIPLY',a,b,n,x,y)
def store(t,geo,key,sig,x,y,vector=False):
    n=node(t,'GeometryNodeStoreNamedAttribute',key,x,y)
    n.domain='POINT';n.data_type='FLOAT_VECTOR'if vector else 'FLOAT'
    bind(t,n,'Geometry',geo);bind(t,n,'Name',key);bind(t,n,'Value',sig)
    return n.outputs['Geometry']
def field(t,name,x,y):
    n=node(t,'ShaderNodeAttribute',name,x,y);n.attribute_name=name
    return n.outputs['Fac']
def mul(t,a,b,name,x,y): return prod(t,a,b,name,x,y)
def limit(t,a,b,name,x,y):return mathn(t,'MINIMUM',a,b,name,x,y)
def div(t,a,b,name,x,y):return mathn(t,'DIVIDE',a,b,name,x,y)
def mx(t,a,b,name,x,y):return mathn(t,'MAXIMUM',a,b,name,x,y)
def diff(t,a,b,name,x,y):return vec(t,'SUBTRACT',a,b,name,x,y)
def sumv(t,a,b,name,x,y):return vec(t,'ADD',a,b,name,x,y)

assert not (OUT/'Magnolia-Unfurl.blend').exists()
book={'input_sha256':CHECK,'input_commit':REF,'form':'Unfurl','organs':{},'stations':{},'total':{}}
def scale(t,v,w,k,x,y):return vec(t,'SCALE',v,w,k,x,y)
def hook(t,mat,swatch):
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    bind(t,bs,'Base Color',swatch)
    return bs


from mathutils.bvhtree import BVHTree
import os
PITCH={"01":{"0":13,"1":8,"2":15,"3":20,"4":17,"5":15,"6":27,"7":11,"8":12,"9":13,"102":24,"103":13,"104":14,"105":23,"106":16,"107":14},"04":{"0":14,"1":11,"2":16,"3":21,"4":16,"5":13,"6":38,"7":29,"8":14,"9":10,"10":12,"148":17,"149":14,"150":13,"151":22,"152":10,"153":15}}
# Additional signed world displacement (mm) at the brief apex of the
# cross-current. Against the wood only; no displacement at either end.
BREEZE={'01':{'8':[-9.,-33.],'105':[-9.,-36.],'106':[15.,23.]},'04':{'0':[-24.,17.]}}
book.update(angles_degrees={},opening_degrees=PITCH,flight_apex_mm=BREEZE)
def turn(sc):
    tag=sc.name[:2]
    o=next(o for o in sc.objects if o.name.endswith('/ Nursery flush'))
    group=o.modifiers[-1].node_group;t=group;n=t.nodes
    v=np.degrees(xyz(o,'Velvet response'))
    book['angles_degrees'][tag]={str(i):np.round(v[i],4).tolist()for i in np.flatnonzero(norm(v)>1e-6)}
    ids=np.flatnonzero(attr(o,'born')<2.)
    assert np.array_equal(ids,sorted(int(i)for i in PITCH[tag]))
    value=np.zeros((len(o.data.vertices),3))
    for j in ids:value[j,0]=math.radians(PITCH[tag][str(j)])
    # The two forms have a half-turn about Z. Convert the wind to local
    # once. The original pre-existing draught remains in the node graph.
    R=np.asarray(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world)[:3,:3]
    assert np.max(np.abs(R.T@R-np.eye(3)))<1e-5,R
    for j,w in BREEZE[tag].items():value[int(j),1:]=(R.T@np.array([*w,0.]))[:2]*.001
    add(o,'Unfurl response',value)
    parts=node(t,'ShaderNodeSeparateXYZ','Opening and flight',4314,4243,(0,att(t,'Unfurl response',4082,4221,True)))
    age=n['Math'].outputs[0];yr=n['Nursery steer'].outputs[0]
    local=prod(t,n['First spring'].outputs[0],yr,'This nursery cohort',4608,3841)
    early=ramp(t,age,-11.,1.,0.,1.,'Pressure as the sheath parts',4533,4300)
    late=ramp(t,age,8.,38.,1.,0.,'Blade finds its own angle',4533,4043)
    open0=prod(t,prod(t,early,late,'Spring arc',4788,4221),local,'Only its own first spring',5050,3900)
    pitch=prod(t,open0,parts.outputs[0],'Each leaf has its own tilt',5271,4060)
    arc=node(t,'ShaderNodeCombineXYZ','Hinge clear of the parent',5495,4327,(1,pitch))
    offset=sumv(t,n['Lift and release'].outputs[0],arc.outputs[0],'Emerging blade and unfurling scales',5712,4013)
    for title in ('Emergence axis','Petiole rotation'):
        assert n[title].inputs[1].links[0].from_node==n['Lift and release']
        bind(t,n[title],1,offset)
    # The stalk and folded blade lengthen before the margins separate.
    # Hold the pivot and width. This is a smooth early phase, not a
    # visibility cut: the pre-existing selection and chronology are intact.
    ahead=ramp(t,age,1.,9.,1.55,0.,'Lead with the tip',4586,3305)
    longer=plus(t,1.,prod(t,ahead,local,'Spring extension',4842,3417),'Longitudinal scale',5062,3433)
    stretch=node(t,'ShaderNodeCombineXYZ','Before the margins part',5298,3441,(0,longer),(1,1.),(2,1.))
    width=vec(t,'MULTIPLY',n['Living leaf size'].outputs[0],stretch.outputs[0],'One leaf, no jump in width',5542,3253)
    bind(t,n['Rooted to the branch'],'Scale',width)
    # A leaf can sail clear of the twig. Smoothstep makes both the
    # displacement and its velocity zero at release and landing.
    f=n['Time free of the stem'].outputs[0]
    up=ramp(t,f,0.,.29,0.,1.,'Into the open',4490,2907)
    dn=ramp(t,f,.29,1.,1.,0.,'Out of the breeze',4490,2607)
    strength=prod(t,prod(t,up,dn,'Soft fall arc',4752,2642),local,'This autumn only',4981,2835)
    wind=node(t,'ShaderNodeCombineXYZ','Curl through the gap',4794,2182,(0,parts.outputs[1]),(1,parts.outputs[2]))
    delta=scale(t,wind.outputs[0],strength,'Beside the trunk',5236,2592)
    path=sumv(t,n['Anchored then free'].outputs[0],delta,'Parting from the same place',5466,2648)
    bind(t,n['Petiole seats and release'],'Offset',path)
    assert all(k.is_valid for k in t.links)
    book['stations'][tag]=dict(sites=ids.tolist(),tilt_window_days=[-11,1,8,38],longitudinal_days=[1,9],early_extension_max=2.55,flight_apex_fraction=.29)
def parts(m):
    m.calc_loop_triangles()
    tri=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',tri)
    mat=np.empty(len(m.loop_triangles),'i');m.loop_triangles.foreach_get('material_index',mat)
    return tri.reshape(-1,3),mat
def tuft_material():
    m=mat('Unfurl • indumentum',(.37,.417,.188),r=.76,sheen=.37)
    t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.217
    grad=field(t,'Unfurl tip',-1196,-703)
    phase=field(t,'Unfurl fibre tint',-1011,-934)
    age=node(t,'ShaderNodeAttribute','Autumn on this leaf',-1364,-208);age.attribute_name='Autumn per blade';age.attribute_type='INSTANCER'
    base=mix(t,age.outputs['Fac'],(.119,.169,.045,1.),(.264,.136,.057,1.),'Green tissue to straw',-1085,-162)
    to=mix(t,phase,(.365,.388,.171,1.),(.674,.569,.349,1.),'Light catches the nap',-711,-593)
    pigment=mix(t,grad,base,to,'Fine tapered fibre',-410,-158)
    bind(t,b,'Base Color',pigment);return m
def setup_mesh(dg):
    # Use an edge as the attachment, not a guessed point in a changing
    # quadrilateral. Every donor has this same Catmull-Clark connectivity.
    sample=next(i.object for i in dg.object_instances if i.is_instance and i.object.name.startswith('Blade 11 ')and i.parent.name.endswith('Nursery flush'))
    m=sample.data
    pts=ar(m.vertices);normal=ar(m.vertices,'normal')
    assert len(pts)==3839
    edges=np.empty(len(m.edges)*2,'i');m.edges.foreach_get('vertices',edges);edges=edges.reshape(-1,2)
    a=attr(sample,'Axil tissue');edges=edges[np.all(a[edges]<.02,axis=1)]
    x=pts[edges].mean(1);diff0=pts[edges[:,0]]-pts[edges[:,1]]
    # Concentrate some down near the primary vein. Others are scattered
    # across the reverse, tapering in frequency toward the narrow ends.
    vein=pts[3:91:7]
    h=np.interp(x[:,0],vein[:,0],vein[:,1])
    mid=np.abs(x[:,1]-h)
    weight=(.33+np.exp(-((mid/.0102)**2))*1.573)*np.power(norm(diff0),.664)
    weight*=smooth((x[:,0]-.027)/.013)*smooth((.181-x[:,0])/.011)
    count=1954
    idx=g.choice(len(edges),count,p=weight/weight.sum(),replace=True)
    a,b=edges[idx].T
    f=g.uniform(.04,.96,size=count)
    root=pts[a]*(1-f)[:,None]+pts[b]*f[:,None]
    down=-normalized(normal[a]*(1-f)[:,None]+normal[b]*f[:,None])
    along=normalized(np.cross(down,np.array([0.,1.,0.])))
    cross=np.cross(along,down)
    # Each strap begins just inside the lamina; the centre of the first
    # pair is eleven microns above the edge in donor space. The free end
    # turns with the normal. All lengths below are authored, not measured.
    width=g.uniform(.000011,.000026,count)
    intensity=g.uniform(.00,1.,count)
    size=g.uniform(.00019,.00079,count)*(1.+.73*np.exp(-(mid[idx]/.009)**2))
    slant=g.uniform(.17,.62,count)
    theta=g.normal(.03,.62,count);sx,cx=np.sin(theta),np.cos(theta)
    offsets=np.zeros((count,5,3))
    offsets[:,0,2]=offsets[:,1,2]=-.000011
    offsets[:,2:4,2]=(.588*size)[:,None]
    offsets[:,4,2]=size*.843
    shift=np.column_stack([np.zeros(count)]*2+[.266*size*slant]*2+[size*slant])
    side=np.column_stack([-width,width,-width*.58,width*.58,width*g.normal(0.,.49,count)])
    offsets[:,:,0]=shift*cx[:,None]-side*sx[:,None];offsets[:,:,1]=shift*sx[:,None]+side*cx[:,None]
    template=root[:,None,:]+along[:,None,:]*offsets[:,:,0,None]+cross[:,None,:]*offsets[:,:,1,None]+down[:,None,:]*offsets[:,:,2,None]
    faces=[]
    for j in range(0,5*count,5):faces.extend(((j,j+1,j+3,j+2),(j+2,j+3,j+4)))
    m=bpy.data.meshes.new('Unfurl • edge coordinates');m.from_pydata(template.reshape(-1,3).tolist(),[],faces);m.update()
    o=bpy.data.objects.new('Unfurl • edge anchors, not a separate plant',m)
    bank.collection.objects.link(o);o.hide_render=True;o.hide_viewport=True;o.display_type='WIRE'
    o['Role']='Shared local attachment parameters for the sixteen blade donors.'
    m.materials.append(tuft_material())
    add(o,'Unfurl anchor',np.repeat(np.stack((a,b,f),axis=1),5,axis=0))
    add(o,'Unfurl local',offsets.reshape(-1,3))
    add(o,'Unfurl tip',np.tile([.0,.0,.52,.52,1.],count))
    add(o,'Unfurl fibre tint',np.repeat(intensity,5))
    add(o,'Unfurl hair',np.ones(count*5))
    add(o,'Axil tissue',np.full(count*5,.75))
    for face in m.polygons:face.use_smooth=True
    book['down']=dict(reference=o.name,per_blade=count,anchor_depth_um=11,maximum_tip_offset_mm=round(float(size.max()*843),5),sample='Cage edges of Blade 11 on frame 1319. Topology only; live position sampled per donor at playback.')
    return o

def plant_skin(reference):
    g0=bpy.data.node_groups['Axil / living veins on the moving blade']
    t=newgeom('Unfurl / down beneath a moving lamina')
    leaf=node(t,'NodeGroupInput','Soft margin and attached vascular relief',-2407,952).outputs[0]
    # Bring each of the original upper veins onto the lower surface too,
    # using the real folded sheet rather than a second unrelated UV line.
    kind=att(t,'Axil tissue',-2365,296)
    side=mathn(t,'GREATER_THAN',kind,2.5,'Side channels',-2159,414)
    sheet=mathn(t,'LESS_THAN',kind,.5,'Blade alone',-2161,140)
    lamina=node(t,'GeometryNodeSeparateGeometry','For the abaxial normal',-1962,1248,('Geometry',leaf),('Selection',sheet))
    slivers=node(t,'GeometryNodeSeparateGeometry','The same eighteen ribbons',-1961,946,('Geometry',leaf),('Selection',side))
    at=node(t,'GeometryNodeInputPosition','On the lamina',-1954,575).outputs[0]
    normal=node(t,'GeometryNodeInputNormal','Out of the blade',-1955,322).outputs[0]
    probe=node(t,'GeometryNodeSampleNearestSurface','Fold of this precise leaf',-1663,1158)
    probe.data_type='FLOAT_VECTOR';bind(t,probe,'Mesh',lamina.outputs[0]);bind(t,probe,'Sample Position',at);bind(t,probe,'Value',normal)
    up=vec(t,'NORMALIZE',probe.outputs[0],(0.,0.,0.),'Toward the sky',-1316,1037)
    inward=scale(t,up,-.0000545,'Through the lamina',-1069,1285)
    reverse=node(t,'GeometryNodeSetPosition','Continuation on the pale side',-855,1395,('Geometry',slivers.outputs[0]),('Offset',inward))
    flip=node(t,'GeometryNodeFlipFaces','Facing the underside',-588,1389,('Mesh',reverse.outputs[0]))
    sub0=store(t,flip.outputs[0],'Unfurl underside',1.,-295,1391)
    # Lateral strength spreads into the adjacent visible tissue; the
    # original full relief is still present at the exact positions.
    near=node(t,'GeometryNodeProximity','Physical vein proximity',-1330,240,('Geometry',slivers.outputs[0]),('Sample Position',at));near.target_element='FACES'
    band=ramp(t,near.outputs['Distance'],.00018,.00352,1.,0.,'Supple tissue about the vein',-1032,254)
    tissue=store(t,leaf,'Unfurl relief',band,-776,649)
    # A single shared parameter carrier, not an object per hair.
    anchor=node(t,'GeometryNodeObjectInfo','Blades share their down pattern',-2354,-645,('Object',reference));anchor.transform_space='ORIGINAL'
    order=node(t,'ShaderNodeSeparateXYZ','Two edge ends and a fraction',-1931,-974,(0,att(t,'Unfurl anchor',-2292,-970,True))).outputs
    def lookup(idx,what,name,y):
        k=node(t,'GeometryNodeSampleIndex',name,-1617,y);k.data_type='FLOAT_VECTOR';k.domain='POINT';k.clamp=False
        bind(t,k,'Geometry',leaf);bind(t,k,'Value',what);bind(t,k,'Index',idx);return k.outputs[0]
    def blend(x,y,f,title,h):
        delta=diff(t,y,x,title+' vector',-1265,h)
        u=scale(t,delta,f,title+' weight',-1024,h)
        return sumv(t,x,u,title,-790,h)
    p0=lookup(order[0],at,'Leaf vertex A',-650);p1=lookup(order[1],at,'Leaf vertex B',-1102)
    n0=lookup(order[0],normal,'Normal A',-1567);n1=lookup(order[1],normal,'Normal B',-2023)
    origin=blend(p0,p1,order[2],'Living point on the edge',-837)
    vector=blend(n0,n1,order[2],'Interpolated leaf normal',-1582)
    def normalize(what,name,x,y):
        return vec(t,'NORMALIZE',what,(0.,0.,0.),name,x,y)
    down=scale(t,normalize(vector,'Local up',-511,-1579),-1.,'Down from the leaf',-286,-1577)
    forward=normalize(vec(t,'CROSS_PRODUCT',down,(0.,1.,0.),'Along the rib',-68,-1531),'Along the leaf',170,-1573)
    aside=vec(t,'CROSS_PRODUCT',forward,down,'Across the leaf',410,-1583)
    local=node(t,'ShaderNodeSeparateXYZ','Individual tilt and height',192,-2062,(0,att(t,'Unfurl local',-49,-2109,True))).outputs
    a=scale(t,forward,local[0],'Lean',723,-1323)
    b=scale(t,aside,local[1],'Sway',732,-1686)
    c=scale(t,down,local[2],'Elevation',732,-1994)
    stem=sumv(t,sumv(t,a,b,'Against the curve',972,-1384),c,'Blade to hair',1222,-1434)
    place=sumv(t,stem,origin,'A point and the same direction',1453,-1137)
    q=node(t,'GeometryNodeSetPosition','Down at the underside',1710,-865,('Geometry',anchor.outputs['Geometry']),('Position',place))
    # Blender inserts multiple links at the head of the same socket.
    join=node(t,'GeometryNodeJoinGeometry','Two surfaces, one leaf',2033,437)
    for path in (q.outputs[0],sub0,tissue):bind(t,join,'Geometry',path)
    node(t,'NodeGroupOutput','Growing blade',2318,461,(0,join.outputs[0]))
    assert all(l.is_valid for l in t.links)
    # Use this graph at the end of the existing vascular modifier; this
    # retains all prior mesh control keys and phase offsets.
    p=g0.nodes['Living blade'];old=p.inputs[0].links[0].from_socket
    n=node(g0,'GeometryNodeGroup','Reverse of the leaf',1032,757)
    n.node_tree=t;bind(g0,n,0,old)
    p.location=(1345.,754.);bind(g0,p,0,n.outputs[0])
    assert all(l.is_valid for l in g0.links)
def pigmentation():
    donors=[bank.objects['Blade %02d • lamina and veins'%i]for i in range(16)]
    t=bpy.data.node_groups['Leaf • anastomosing veins'];ns=t.nodes
    # In Axil a procedural twelve-rib colour field could show beside the
    # nine real secondary ribs on each side. Keep the fine intervening net,
    # but let the raised structures carry the actual relief. Leave other
    # shaders using the unmodified pattern alone.
    local=t.copy();local.name='Unfurl / minor veins around the living ribs'
    local.nodes['Nerve'].inputs[3].default_value=.069
    for o in donors:
        m=o.data.materials[0];t=m.node_tree;n=t.nodes
        assert n['Fine venation'].node_tree.name=='Leaf • anastomosing veins'
        old=n['Fine venation']
        paths=[(pin.name,w.to_socket) for pin in old.outputs for w in pin.links]
        old.node_tree=local
        for slot,pin in paths:
            if not any(z.from_node==old for z in pin.links):t.links.new(old.outputs[slot],pin)
        band=field(t,'Unfurl relief',-2271,-7620)
        lower=n['Lower side'].outputs['Backfacing']
        cloud=n['Thicker and thinner'].outputs['Fac']
        dry=n['Fallen tissue'].outputs['Fac']
        # A softer, paler surface in reflected light under the leaf. The
        # existing turning front and original per-leaf copper phase feed it.
        amp=plus(t,.049,prod(t,.139,lower,'Light from below',-1990,-7240),'Reflectance of a real vein',-1718,-7231)
        lifted=prod(t,band,amp,'Sap along the ribs',-1480,-7294)
        base=mix(t,lifted,n['Thin edging'].outputs[0],(1.84,1.57,1.28,1.),'Central light',-1203,-7269,'MULTIPLY')
        back=prod(t,lower,plus(t,.193,prod(t,.158,cloud,'Down density',-2091,-8079),'Uneven light',-1862,-7943),'Lower cuticle',-1598,-7880)
        ind=mix(t,back,base,(1.61,1.456,1.387,1.),'Soft underside',-930,-7412,'MULTIPLY')
        remain=sub(t,1.,prod(t,.626,dry,'Old tissue',-1766,-8301),'Residual sheen',-1574,-8284)
        gloss=prod(t,remain,prod(t,.219,lower,'Satin reverse',-1324,-8326),'Down catches the light',-1118,-8234)
        b=hook(t,m,ind);bind(t,b,'Emission Color',ind);bind(t,b,'Sheen Weight',gloss)
        bind(t,n['Diffuse through thin tissue'],0,ind)
        relief(b,band,.194,.000161,'Vascular inflection')
        book['organs'][o.name]={'source':o.data.name,'phase_index':int(o.name[6:8]),'channels':18,'upper_um':32.,'lower_um':22.5}
def smallwood():
    # The small worn patches are strongest on the compressed side of an
    # established junction and fade into the stem. No pressure, no ageing.
    m=bpy.data.materials['Bark • silver umber'];t=m.node_tree;n=t.nodes
    root=n['Bark position'].outputs['Object'];old=n['Discontinuous cork'].outputs[0]
    worn=n['Two sides'].outputs[0]
    stretch=vec(t,'MULTIPLY',root,(.716,.737,1.832),'Across the older collar',-1925,-8074)
    rip=noise(t,stretch,49.31,4.12,'Break in the old bark',-1635,-8091)
    w1=ramp(t,rip,.44,.637,.0,1.,'Irregular bark islands',-1366,-8118)
    local=prod(t,w1,worn,'Raised side only',-1099,-7906)
    cells=node(t,'ShaderNodeTexVoronoi','Thin cork plates',-1759,-8539)
    cells.voronoi_dimensions='3D';cells.feature='DISTANCE_TO_EDGE'
    bind(t,cells,'Vector',stretch);bind(t,cells,'Scale',95.1)
    grooves=ramp(t,cells.outputs['Distance'],.014,.074,1.,0.,'Minute margins',-1401,-8608)
    crack=prod(t,local,grooves,'Split pressure wood',-936,-8298)
    tone=mix(t,local,old,(1.227,1.152,1.108,1.),'Blanched cork',-694,-7636,'MULTIPLY')
    edge=mix(t,crack,tone,(.393,.359,.307,1.),'Grey inside the crack',-450,-7841,'MULTIPLY')
    hook(t,m,edge)
    height=sub(t,prod(t,local,.273,'Soft roll',-752,-8565),crack,'Dry outer tissue',-465,-8497)
    b=n['Principled BSDF'] if 'Principled BSDF'in n else next(u for u in n if u.type=='BSDF_PRINCIPLED')
    relief(b,height,.316,.000482,'Fine fissures on the bearing face')

def record(sc,fr):
    sc.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
    group='Field / 'if sc==s else 'Profile / '
    o=sc.objects[group+'Nursery flush']
    opening=attr(o,'start')
    forms=attr(o,'form')
    stations=iter(int(j)for j in np.flatnonzero(attr(o,'born')<2.)if opening[j]<fr-1144)
    # All IDs against the original carrier, not a guessed left/right order.
    plates={};w=[];tri=[];owners=[];skip=0
    for item in dg.object_instances:
        if not (item.is_instance and item.parent.name==o.name and item.object.name.startswith('Blade ')):continue
        name=item.object.name;id0=next(z for z in stations if int(forms[z])==int(name[6:8]))
        c=item.object;m=c.data
        points=ar(m.vertices)
        assert np.isfinite(points).all() and len(points)==3839+1530+5*book['down']['per_blade'],(name,len(points))
        tm=np.array(item.matrix_world)
        world=points@tm[:3,:3].T+tm[:3,3]
        face,ids=parts(m)
        skin_id=next(i for i,material in enumerate(m.materials)if material and material.name.startswith('Blade '))
        assert any(y.name=='Petioles • olive' for y in m.materials if y),[y.name for y in m.materials]
        mat0=attr(c,'Axil tissue')
        hair=attr(c,'Unfurl hair');low=attr(c,'Unfurl underside')
        assert np.count_nonzero(hair>.5)==book['down']['per_blade']*5
        assert np.count_nonzero(low>.5)==1530
        x=world[(mat0<.5)&(hair<.5)]
        assert len(x)==1225 and np.count_nonzero(ids==skin_id)==2304
        plates[id0]=(x,tm)
        w.append(world);tri.append(face[ids==skin_id]+skip)
        owners.extend([id0]*len(tri[-1]));skip+=len(world)
    for wood in (next(k for k in sc.objects if k.get('V67 ID')=='trunk'),sc.objects[group+'Feather shoots']):
        p=wood.evaluated_get(dg)
        c=np.array(p.matrix_world)
        w.append(ar(p.data.vertices)@c[:3,:3].T+c[:3,3])
        tri.append(parts(p.data)[0]+skip)
        owners.extend([-1]*len(tri[-1]));skip+=len(w[-1])
    if fr==1319:
        assert len(plates)==len(PITCH[sc.name[:2]])
    V0=np.concatenate(w);F0=np.concatenate(tri)
    return plates,BVHTree.FromPolygons(V0,F0,all_triangles=True),owners
def arrange(fr,cam,scan,index,at,vectors,field,aperture,fl,fraction,back=False,lo=.01):
    q,bvh,owners=scan;X,T=q[index]
    target=V(at)
    top=-1.e12;best=None
    focal=field*fl/36.
    for direction in vectors:
        unit=V(direction).normalized();eye=target+unit*focal
        turn=(-unit).to_track_quat('-Z','Y')
        count=empty=backward=all0=0;centre=-2
        for y in range(-5,6):
            for x in range(-5,6):
                path=turn@V((.09*field*x,.09*field*y,-focal))
                xyz,n,ix,dist=bvh.ray_cast(eye,path.normalized())
                station=owners[ix]if ix is not None else -2
                if x==0 and y==0:centre=station
                if station==-2:empty+=1
                if station==index:
                    count+=1
                    if n.dot(eye-xyz)<0:backward+=1
                all0+=1
        frac=count/all0;score=1.-abs(frac-fraction)+min(empty/121.,.25)*.21
        if back:score+=.7*(backward/max(1,count))
        if centre==index:score+=.356
        if score>top:
            top=score;best=(list(unit),count,backward,empty,centre)
    direction,count,backward,empty,centre=best
    if count/121.<lo:log('Check lens in optics pass:',cam,best)
    lens=fixed(cam,at,direction,field,aperture,fl)
    lens['Station']=index;lens['Frame field']=fr
    book['lenses'][cam]=dict(frame=fr,station=index,aim=list(at),width=field,direction=direction,focus_m=focal,
           probes=121,hits=count,underside=backward,background=empty,central=centre)
    log('Lens',cam,fr,index,'on leaf',count,'of 121, underside',backward,'centre',centre)
def optics():
    book['lenses']={}
    bpy.context.window.scene=s
    summer=record(s,1319)
    X,T=summer[0][6];z=normalized(T[:3,2]);a=normalized(T[:3,0]);b=normalized(T[:3,1])
    # Wide enough for a drifting margin. The tighter field is aimed past
    # the reverse to catch the ends of the fine down against open light.
    at=X[38]*.64+X[45]*.36
    arrange(1319,'Underside • lower surface of 06',summer,6,at,
          [-z+.23*a+.34*b,-z+.74*a-.34*b,-z+.32*a-.56*b,-z-.231*a+.632*b,-z+.64*a+1.31*b],
          .144,26.,78.,.515,True,.2)
    # Use the true border vertex because the skin has a soft irregular outline.
    at=X[41]*.759+X[40]*.241
    edge=normalized(X[41]-X[40])
    line=normalized(X[48]-X[34])
    n=normalized(np.cross(line,edge))
    if z.dot(n)<0:n=-n
    arrange(1319,'Nap • light along the margin',summer,6,at,
          [u*edge-v*n+w*line for u,v,w in [(1,.38,.25),(1,.59,-.03),(.84,.39,-.421),(.77,.75,.18),(1.2,.47,-.623)]],
          .0246,36.,89.,.64,True,.20)
    at=X[46]*.46+X[45]*.54
    arrange(1319,'Lightwell • below the rib',summer,6,at,
            [-z+.24*a+.32*b,-z+.68*a-.23*b,-z+.714*a+1.1*b,-z+.06*a-.79*b],
            .057,37.,93.,.96,True,.4)
    first=record(s,1285)
    Y,P=first[0][6];link=P[:3,3]
    target=link*.41+Y[45]*.59
    arrange(1285,'Sprig • through the scales',first,6,target,
            [(-.77,-.85,.16),(-1.,-.71,.59),(-.74,-.86,-.04),(.68,-.98,.12),(.372,-.833,.327),(.731,-.428,.27)],
            .0408,32.,95.,.13,False,.015)
    growing=record(s,1294);Y,P=growing[0][6];root=P[:3,3]
    target=root*.187+Y[38]*.813
    arrange(1294,'Reach • ahead of the opening margin',growing,6,target,
            [(-.79,-.93,.24),(-.57,-.68,.43),(-.89,-.76,.19),(-.853,-.422,-.085),(.51,-.83,.381),(-.73,-.919,.613)],
            .124,29.,87.,.29,False,.035)
    # One lens, no target animation for the short release.
    passing=record(s,1447);Y,P=passing[0][8]
    target=(P[:3,3]+Y[45])*.5
    arrange(1447,'Passage • narrow path to earth',passing,8,target,
            [(-.967,-.279,.13),(-.139,-.96,.207),(-.389,-.96,.137),(-.931,.275,.135),(-.671,-.93,.41)],
            .304,21.,79.,.043,False,.003)
    # Final aperture reference, kept aligned to the first physical collar.
    ack=next(o for o in s.objects if o.name.startswith('Silvery'))
    assert ack.name in book['organs']
def follow():
    # When the leaf lets go, a moving lens picks it up still on the branch.
    # The lens moves, the observations never become motion controls for wood.
    d=Path(__file__).resolve().parents[1]
    archive=json.loads((d/'input-blades.json').read_text())
    assert archive['sha256']==CHECK
    keys={}
    for row in archive['poses']['01']:
        fr=row['frame']
        if fr not in (1443,1447,1450,1452,1455,1459):continue
        q=next(u for u in row['leaves']if u['station']==6)
        assert q['source'].startswith('Blade 11 ')
        m=np.array(q['transform'])
        keys[fr]=m[:3,:3]@np.array([.104,.005,.005])+m[:3,3]
    scans={}
    for fr in (1457,1461,1463):
        q,b,ids=record(s,fr)
        scans[fr]=(b,ids)
        keys[fr]=q[6][0].mean(0)
    # Compare the broadside and edge-on readings over opposite stages
    # of the roll. Keep the same horizon instead of rotating with the leaf.
    width=.296;lens=82.;focus=width*lens/36.
    directions=[(-.92,-1.,.741),(.31,-1.,.65),(-.371,-.88,.77),
                (-.946,-.375,.915),(-.142,-1.,.493),(.44,-1.,1.32),(-.74,-1.,1.22)]
    ratings=[]
    for dv in directions:
        v=V(dv).normalized()
        u=(-v).to_track_quat('-Z','Y')
        counts=[]
        for fr,(b,ids) in scans.items():
            eye=V(keys[fr])+v*focus
            n=0
            for i in range(-8,9):
                for j in range(-8,9):
                    ray=u@V((width*i/17.,width*j/17.,-focus))
                    loc,_,k,_=b.ray_cast(eye,ray.normalized())
                    if k is not None and ids[k]==6:n+=1
            counts.append(n)
        rate=2.*min(counts)+sum(counts)
        ratings.append((rate,dv,counts))
    best,dv,counts=max(ratings)
    direction=V(dv).normalized()
    c=fixed('Drift • station 06 to the ground',keys[1443],direction,width,27.,lens)
    for fr,at in sorted(keys.items()):
        c.location=V(at)+direction*focus
        c.keyframe_insert(data_path='location',frame=fr)
    for fc in c.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
        fc.update()
    book['journey']=dict(name=c.name,station=6,source='Blade 11',direction=list(direction),width=width,
        focus=focus,aims_m={str(t):list(v)for t,v in sorted(keys.items())},contact_sheet_samples=counts,
        detail='A steady direction and focal length. The centre moves to follow station 06. Centres at 1457, 1461 and 1463 use the live lamina; other anchors use the prior native matrix and a local centre estimate. 17x17 contact-sheet probes are limited to those three frames.')
    log('Tracking station 06',dv,counts)
def main():
    for part in ('A','B'):
        o=bank.objects['Stipule '+part+' • paired protection']
        book['organs'][o.name]=dict(vertices=len(o.data.vertices),inherited=True)
    for obj,rec in json.loads(bpy.data.texts['Axil / organ register'].as_string())['organs'].items():
        if obj.startswith(('Above','Pinnate','Network','Leader','Silvery')):book['organs'][obj]=rec
    bpy.context.window.scene=s;s.frame_set(1319)
    dg=bpy.context.evaluated_depsgraph_get()
    ref=setup_mesh(dg)
    log('Shared carrier',ref.name,'surface count',book['down']['per_blade'])
    plant_skin(ref);pigmentation();smallwood()
    log('Lower surfaces prepared')
    for sc in (s,p):
        bpy.context.window.scene=sc
        sc.frame_set(1319);turn(sc)
        sc['Edition']='Unfurl • saucer magnolia'
        sc['Previous native SHA256']=CHECK;sc['Git source']=REF
        for label,fr in [('Bud to opening leaf',1285),('Leaf reaches for light',1294),('Pale below the leaf',1319),
                         ('The edge burns gold',1434),('A gap through the wood',1447)]:
            sc.timeline_markers.new(label,frame=fr)
        log('Seasonal notes',sc.name)
    optics();follow()
    s.frame_set(1319);s.camera=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith('Underside •'))
    intro=bpy.data.texts['00  READ ME'];old=intro.as_string();intro.clear()
    intro.write("""MAGNOLIA × SOULANGEANA / UNFURL
01   First spring on the same shoot: Sprig 1285, Reach 1294, Above 1319.
     The blade lengthens before it broadens. Stipules and stalk lean
     out from the same shoot. Free flight bends around the wood.
     See station 06 above and below: Pinnate, Network, Underside,
     Lightwell and Nap, all at 1319. Compare 1390 and 1434.
     Passage 1443 to 1451 catches a neighbour on its way down.
     Drift 1450 to 1463 stays with station 06 from twig to floor.
     Amber 1326, 1466.32, 1509. Heel 3334, 5889, 9904.
     First summers: Ledger 1326, 1691, 2056. Years 2682 to 9904.
04   Narrower trained form. Nurse steps back with age.
03   Shared studio only. The hidden down carrier stores edge attachment
     IDs, tapered local offsets and colour. It is not a freestanding leaf.
     The moving surfaces come from the 16 original donor meshes.
     The second side of every vein and the down are driven by the
     source mesh in the modifier, after its existing folds and motion.

This is a native Blender study, not a collision or growth simulator.
The original notes are preserved below.
_______________________________________________________________________
"""+old)
    (OUT/'unfurl.json').write_text(json.dumps(book,indent=2,ensure_ascii=False)+'\n')
    bpy.data.texts.new('Unfurl / organ register').write(json.dumps(book,indent=2,ensure_ascii=False))
    log('Saving separate master')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Unfurl.blend'),compress=True)
    log('Saved')
main()

