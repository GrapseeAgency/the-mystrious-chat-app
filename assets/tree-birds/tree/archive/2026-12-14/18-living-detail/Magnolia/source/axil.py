"""Magnolia × soulangeana / Axil · from twig to blade.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='1aac5d46ebd414b8762145b3e58e8f1998d450fa6f89b6e91810f4c481e6a5ae'
REF='8f9954071c6716d60038d6118181a935063e72f0'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('Velvet')
t0=time.time()
def log(*a): print('AXIL',round(time.time()-t0,2),*a,flush=True)
g=np.random.default_rng(271002)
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

assert not (OUT/'Magnolia-Axil.blend').exists()
book={'input_sha256':CHECK,'input_commit':REF,'form':'Axil','organs':{},'stations':{},'total':{}}
def scale(t,v,w,k,x,y):return vec(t,'SCALE',v,w,k,x,y)
def hook(t,mat,swatch):
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    bind(t,bs,'Base Color',swatch)
    return bs

def heel(sc):
    # Let each swollen seat fill before its own petiole parts. This lands directly
    # on the existing raycast. A hardening lip remains proud of the scar in winter.
    o=next(o for o in sc.objects if o.name.endswith('Circlet • stipule rings and leaf scars'))
    t=o.modifiers[-1].node_group;ns=t.nodes
    st=attr(o,'Station').round().astype(int)
    belly=np.zeros(len(st));lip=belly.copy()
    for sid in np.unique(st):
        here=np.flatnonzero(st==sid)[576:];assert len(here)==1219
        r=np.r_[0.,np.repeat(np.arange(1,22)/21.,58)]
        a=np.r_[0.,np.tile(np.arange(58),21)*2*pi/58]
        u,v=r*np.cos(a),r*np.sin(a)
        wave=np.sin(4*a+sid*1.71)*.037+np.cos(8*a+sid*.768)*.019
        belly[here]=(1.-smooth((r-.07)/.93))*(1.-.329*v+.162*u*cos(sid+.4))
        lip[here]=np.exp(-((r-.747-wave)/.121)**2)*(.771-.182*v+.043*np.cos(5*a+sid*1.723))
    add(o,'Axil flesh',belly);add(o,'Axil seam',lip)
    since=ns['Days since release'].outputs[0]
    intact=ramp(t,since,-14.,.57,1.,.0,'Leaf base softens',1536,-1766)
    bronze=ramp(t,since,-2.,18.,0.,1.,'Callus hardens',1534,-2050)
    flesh=prod(t,att(t,'Axil flesh',1250,-1372),intact,'Active stem cushion',1787,-1503)
    seam=prod(t,att(t,'Axil seam',1261,-2305),bronze,'Raised lip',1790,-1998)
    cushion=prod(t,flesh,.000349,'Live prominence',2005,-1460)
    crown=prod(t,seam,.000087,'Scar rim',2005,-1764)
    thick=plus(t,cushion,crown,'Cushion to rim',2249,-1478)
    relief=plus(t,att(t,'Relief',2180,-1087),thick,'Sits on the old attachment',2499,-1174)
    bind(t,ns['Surface rise'],0,relief)
    # That exact point is the living anchor. Keep the petiole cap slightly
    # inside the cushion rather than drawing the two surfaces edge to edge.
    groupout=next(k for k in ns if k.type=='GROUP_OUTPUT')
    geo=groupout.inputs[0].links[0].from_socket
    at=node(t,'GeometryNodeInputPosition','Seat in the wind',4400,82).outputs[0]
    away=diff(t,at,att(t,'Socket',4391,-185,True),'Out from the stem',4631,42)
    # Depth under the surface is deliberately fixed, separately measured.
    interior=scale(t,att(t,'Spoke',4455,-484,True),.00034,'Sunk by 0.34 mm',4670,-357)
    shift=diff(t,away,interior,'Heel of the petiole',4904,0)
    patch=store(t,geo,'Axil sleeve',shift,5129,401,True)
    groupout.location=(5407,417);bind(t,groupout,0,patch)
    assert all(l.is_valid for l in t.links)
    book['stations'][sc.name[:2]]=dict(bases=len(np.unique(st)),active_max_m=.000349*float(belly.max()),dry_lip_max_m=.000087*float(lip.max()))

def heel_material():
    m=bpy.data.materials['Node • mottled cork'];t=m.node_tree;ns=t.nodes
    age=field(t,'Scar age',-2264,1912)
    green=ramp(t,age,-35.,-.6,1.,0.,'Slow autumn withdrawal',-1985,1952)
    live=field(t,'Axil flesh',-2254,1566)
    streak=plus(t,.276,prod(t,live,.618,'Most at the petiole',-1962,1603),'Living edge',-1695,1604)
    where=prod(t,streak,green,'Living collar',-1443,1888)
    dry=tuple(ns['When the petiole parts'].inputs[1].default_value)
    fade=mix(t,where,dry,(.171,.224,.066,1.),'The flush under the petiole',-1164,1766)
    bind(t,ns['When the petiole parts'],1,fade)
    fine=prod(t,ns['Pores'].outputs['Fac'],field(t,'Axil seam',-1100,1370),'Broken edge on the spent stalk',-867,1438)
    flake=mix(t,fine,ns['Dried tissue'].outputs[0],(1.441,1.293,.914,1.),'Dull honey',1269,1079,'MULTIPLY')
    hook(t,m,flake)

def from_tree(o):return o.modifiers[-1].node_group
def maxabs(A):return float(np.max(np.abs(A)))
def fruiting(sc):
    # First-year twig sites. Existing keys decide *where* and *when*. Keep the
    # stored centreline for the bud and bring the live petiole just under the
    # visible seat. This is intentionally downstream of the inherited wind.
    tag=sc.name[:2]
    o=next(o for o in sc.objects if o.name.endswith('/ Nursery flush'))
    ring=next(o for o in sc.objects if o.name.endswith('Circlet • stipule rings and leaf scars'))
    t=from_tree(o);n=t.nodes
    young=attr(o,'born')<2.
    ids=np.flatnonzero(young)
    stems=np.unique(attr(ring,'Station').round().astype(int))
    assert np.array_equal(stems,np.arange(len(stems)))
    mark=np.zeros((len(young),3));mark[:,0]=young.astype(float);mark[stems,1]=1.
    # Irregular first flush. The last upper blades are no longer
    # indefinitely trapped as tiny points inside the leader.
    mark[[5,107 if tag=='01' else 153],2]=.249
    add(o,'Axil cohort',mark)
    drift=np.zeros_like(mark)
    for i,v in book['wind_m'][tag].items():
        assert young[int(i)]
        drift[int(i),:2]=v
    add(o,'Axil crosswind',drift)
    yr=n['Nursery steer'].outputs[0]
    cohort=node(t,'ShaderNodeSeparateXYZ','First spring',1828,2210,(0,att(t,'Axil cohort',1600,2317,True)))
    fresh=prod(t,cohort.outputs[0],yr,'First growth only',2027,2244)
    growth=n['Extend'].outputs[0]
    lag=sub(t,1.,growth,'Late sites',1792,2612)
    reserve=prod(t,prod(t,lag,lag,'Less at maturity',2051,2633),fresh,'Last buds of the year',2272,2571)
    final=plus(t,growth,prod(t,reserve,.357,'Partial blade',2501,2714),'Light-seeking terminal',2717,2510)
    l=plus(t,prod(t,reserve,.266,'Late sites respond',2570,2136),prod(t,cohort.outputs[2],yr,'Two early openings',2561,1937),'Unequal development',2803,2107)
    fast=ramp(t,n['Math'].outputs[0],0.,7.,0.,1.,'Emergence',2731,1764)
    normal=n['Unfurl'].outputs[0]
    opening=plus(t,normal,prod(t,l,sub(t,fast,normal,'Ease out of the sheath',2982,1869),'First growth',3241,2073),'First expansion',3474,2193)
    assert n['Math.004'].inputs[0].links[0].from_node==n['Extend']
    assert n['Math.006'].inputs[0].links[0].from_node==n['Unfurl']
    bind(t,n['Math.004'],0,final);bind(t,n['Math.006'],0,opening)
    # The next winter casing forms while the current petiole is attached.
    # Other seasons, earlier in the original timeline, keep their timing.
    bind(t,n['Late buds'],1,sub(t,224.,prod(t,yr,32.,'Beneath this summer’s leaves',-2345,-2644),'Summer bud set',-2118,-2486))
    # Registry of live scar centres drawn from the same animated stem.
    marks=node(t,'GeometryNodeObjectInfo','Moving stem seats',-2540,4277,('Object',ring))
    marks.transform_space='RELATIVE'
    centres=node(t,'GeometryNodeMeshToPoints','One socket per internode',-2273,4318)
    centres.mode='VERTICES'
    bind(t,centres,'Mesh',marks.outputs['Geometry']);bind(t,centres,'Selection',att(t,'Focus',-2551,3980))
    idx=node(t,'GeometryNodeInputIndex','Original station',-2291,3771).outputs[0]
    def get(sig,title,y,vec=False):
        k=node(t,'GeometryNodeSampleIndex',title,-1910,y)
        k.data_type='FLOAT_VECTOR' if vec else 'FLOAT';k.domain='POINT';k.clamp=False
        bind(t,k,'Geometry',centres.outputs['Points']);bind(t,k,'Value',sig);bind(t,k,'Index',idx)
        return k.outputs[0]
    present=get(att(t,'Strength',-2284,3285),'Local availability',4160)
    sid=get(att(t,'Station',-2284,2984),'Identity of seat',3680)
    anchor=get(att(t,'Axil sleeve',-2260,2612,True),'Movement out to the bark',3170,True)
    match=mathn(t,'LESS_THAN',mathn(t,'ABSOLUTE',sub(t,sid,idx,'Station difference',-1613,3617),0.,'Station test',-1419,3611),.01,'Correct organ only',-1206,3619)
    live=ramp(t,present,.021,.111,0.,1.,'Exposed socket',-1503,4156)
    fit=prod(t,prod(t,live,match,'Station exists',-974,3884),prod(t,cohort.outputs[1],yr,'Leader sites only',-1032,3318),'First-year seat',-734,3623)
    attached=prod(t,n['Settle on the grass'].outputs[0],fit,'Relax the attachment after release',-501,3700)
    seated=scale(t,anchor,attached,'Small radial displacement',-257,3532)
    # One signed cross-current. A different short arc for the few blades
    # beside the stem, zero at both the live seat and the original landing.
    d=n['Math.001'].outputs[0]
    u=div(t,d,n['fall duration'].outputs[0],'Time free of the stem',-1269,2519)
    gain=prod(t,ramp(t,u,0.,.221,0.,1.,'First push',-963,2796),ramp(t,u,.221,1.,1.,0.,'Settle back to earth',-966,2438),'A short gust',-742,2540)
    air=scale(t,att(t,'Axil crosswind',-497,2238,True),prod(t,gain,yr,'Original autumn',-501,2512),'Wind around wood',-255,2625)
    moved=sumv(t,seated,air,'Anchored then free',28,3317)
    source=n['Bend with branch'].outputs[0]
    loc=node(t,'GeometryNodeSetPosition','Petiole seats and release',4544,1397,('Geometry',source),('Offset',moved))
    bind(t,n['Rooted to the branch'],'Points',loc.outputs[0])
    assert all(x.is_valid for x in t.links)
    book['stations'][tag].update(cohort=ids.tolist(),active_seats=stems.tolist(),second_flush_day=192,spring_reserve=.357,emergence_weight=.266,early_bursts=[int(z)for z in np.flatnonzero(mark[:,2])])

book['wind_m']={'01':{'106':[-.013,-.034]},'04':{'149':[.029,.026],'9':[-.009,-.014]}}

def petiole():
    # Mixed tissue where the stalk narrows. The petiole keeps the original
    # seasonal attribute and the related pigment of the blade.
    m=bpy.data.materials['Petioles • olive'];t=m.node_tree;ns=t.nodes
    q=ns['Near the vein'].outputs['Object']
    u=node(t,'ShaderNodeSeparateXYZ','Long axis',-1857,-881,(0,q)).outputs[0]
    fledgling=ramp(t,u,.0001,.0107,1.,0.,'Under the leaf',-1576,-996)
    offset=vec(t,'MULTIPLY',q,(.126,1.,1.),'Fine fibres follow the stalk',-1656,-1270)
    fleck=noise(t,offset,1311.,3.4,'Pale strands',-1367,-1343)
    peeling=ramp(t,fleck,.335,.749,.164,.93,'Fine thread',-1100,-1261)
    light=prod(t,fledgling,peeling,'Fresh tissue at the base',-814,-955)
    col=mix(t,light,ns['The joined petiole'].outputs[0],(1.378,1.281,.912,1.),'The softer heel',-538,-937,'MULTIPLY')
    b=hook(t,m,col)
    if 'Diffuse through thin tissue'in ns:bind(t,ns['Diffuse through thin tissue'],0,col)
    relief(b,light,.214,.000054,'Basal striations')

def veins():
    # The native donor controls include an independent strip for each
    # secondary vein. Bending the blade used to pull some of those edges away
    # from their own tissue. Resolve onto this exact donor AFTER deformation.
    t=newgeom('Axil / living veins on the moving blade')
    leaf=node(t,'NodeGroupInput','Leaf after seasonal folds',-2096,842).outputs[0]
    live=node(t,'GeometryNodeSetPosition','Flesh at the petiole and along the midrib',-1755,842,('Geometry',leaf),('Offset',att(t,'Axil volume',-2044,690,True)))
    kind=att(t,'Axil tissue',-1810,439)
    sheet=mathn(t,'LESS_THAN',kind,.5,'Only the blade itself',-1481,582)
    rib=mathn(t,'GREATER_THAN',kind,1.5,'Midrib and secondary veins',-1402,237)
    side=mathn(t,'GREATER_THAN',kind,2.5,'Fine ribbons',-1415,-158)
    surface=node(t,'GeometryNodeSeparateGeometry','Folded leaf',-1144,710,('Geometry',live.outputs[0]),('Selection',sheet))
    surface.domain='POINT'
    at=node(t,'GeometryNodeInputPosition','Seasonal position',-1712,-583).outputs[0]
    radial=att(t,'Axil rail',-1713,-762,True)
    center=diff(t,at,radial,'Tube centre or ribbon edge',-1154,-557)
    find=node(t,'GeometryNodeProximity','On its own leaf',-737,454,('Geometry',surface.outputs[0]),('Sample Position',center));find.target_element='FACES'
    normal=node(t,'GeometryNodeInputNormal','Upper side',-1079,-83)
    probe=node(t,'GeometryNodeSampleNearestSurface','At this point of the blade',-744,-91)
    probe.data_type='FLOAT_VECTOR'
    bind(t,probe,'Mesh',surface.outputs[0]);bind(t,probe,'Sample Position',center);bind(t,probe,'Value',normal.outputs[0])
    n=vec(t,'NORMALIZE',probe.outputs[0],(0,0,0),'Local upward',-484,-66)
    rise=prod(t,side,.000032,'Raised side ribbons',-465,-332)
    reconciled=sumv(t,find.outputs['Position'],sumv(t,scale(t,n,rise,'Against lamina',-227,-62),radial,'Restore the midrib',24,-67),'Secondary veins on tissue',313,334)
    result=node(t,'GeometryNodeSetPosition','Set on the same living tissue',632,766,('Geometry',live.outputs[0]),('Selection',rib),('Position',reconciled))
    node(t,'NodeGroupOutput','Living blade',941,755,(0,result.outputs[0]))
    assert all(x.is_valid for x in t.links)
    for i in range(16):
        o=bank.objects['Blade %02d • lamina and veins'%i]
        m=o.data
        k=ar(m.shape_keys.key_blocks[0].data)
        assert len(k)==343 and len(m.polygons)==211
        data=np.zeros(len(k));data[91:111]=1.;data[111:163]=2.;data[163:]=3.
        dr=np.zeros_like(k);vein=k[111:163].reshape((13,4,3))
        dr[111:163]=(vein-vein.mean(1)[:,None,:]).reshape(-1,3)
        volume=np.zeros_like(k)
        pet=k[91:111].reshape((4,5,3));rel=pet-pet.mean(1)[:,None,:]
        widen=np.array([[.28,.58,.251],[.106,.09,.047],[0.,.067,.038],[0,0,0.]])
        volume[91:111]=(rel*widen[:,None,:]).reshape(-1,3)
        # The short five-point end plate rounds inwards at subdivision level
        # two. A correct origin by itself left daylight between stem and
        # stalk in the side lens. Draw back the actual living tissue, within
        # this modifier, without moving the leaf centre, pivot or key cage.
        # The original first two cap sections are invariant under all keys.
        for key in m.shape_keys.key_blocks:
            assert np.max(np.abs(k[91:101]-ar(key.data)[91:101]))<1.e-6
        volume[91:96,0]-=.00187
        volume[91:96,2]-=.000105
        # A slightly pinched trough on the upper side, with no hardening at
        # the outer edge and no movement of the original tip or stalk anchor.
        longitudinal=np.repeat(np.linspace(0.,1.,13),7)
        lateral=np.tile(np.linspace(-1.,1.,7),13)
        length=np.sin(pi*longitudinal)
        arc=.000378*np.sin(17*longitudinal+i*.823+lateral*1.27)
        crinkle=(.000412*np.sin(14.734*longitudinal-.866*i+1.716*lateral)+arc)*np.power(np.abs(lateral),2.2)
        volume[:91,2]=length*(crinkle-.00061*np.exp(-(lateral/.19)**2))
        add(o,'Axil tissue',data);add(o,'Axil volume',volume);add(o,'Axil rail',dr)
        surf=o.modifiers['Soft wax margin']
        surf.show_viewport=surf.show_render=True
        surf.levels=surf.render_levels=2
        surf.subdivision_type='CATMULL_CLARK'
        mod=o.modifiers.new('Axil • vascular contact','NODES');mod.node_group=t
        for polygon in m.polygons:polygon.use_smooth=True
        light(m.materials[0])
        book['organs'][o.name]=dict(veins=18,seam_width_offset_mm=.032,source_points=len(k),
            source_midline_sections=13,subdivision=2,cap_support_local_x_mm=-1.87,heel_offset_mm=1000*maxabs(volume[91:111]))
    log('Living veins retained on all 16 donors')

def light(m):
    # Work *with* the authored pinnate drainage pattern, so yellowing and
    # relief keep to the original UVs rather than sliding under the lens.
    t=m.node_tree;ns=t.nodes
    original=ns['Smaller veins'].outputs[0]
    ribs=ns['Fine venation'].outputs['Vein']
    veins=ns['Fine venation'].outputs['Network']
    v=ns['Midrib line'].outputs
    across=mathn(t,'ABSOLUTE',sub(t,v['Y'],.5,'Sides of the centre vein',-2670,-5688),0.,'Outer cuticle',-2347,-5609)
    border=ramp(t,across,.447,.497,0.,1.,'Narrow rim',-2078,-5652)
    late=ns['Autumn cover'].outputs['Fac']
    sun=ns['Lower side'].outputs['Backfacing']
    field0=ns['Thicker and thinner'].outputs['Fac']
    wash=prod(t,plus(t,.163,prod(t,sun,.216,'Paler underside',-2129,-6385),'Vein translucence',-1908,-6293),ribs,'Pinnate veins',-1631,-6127)
    life=mix(t,wash,original,(1.658,1.32,1.106,1.),'Fleshy veins',-1373,-5889,'MULTIPLY')
    green=mix(t,late,(1.268,1.15,.823,1.),(1.237,.785,.511,1.),'Warm edge',-1375,-5244)
    uneven=prod(t,border,plus(t,.392,prod(t,field0,.44,'Jade flecks',-1827,-5304),'Broken cuticle',-1604,-5523),'Edge of the blade',-1372,-5530)
    edge=mix(t,uneven,life,green,'Thin edging',-1043,-5754,'MULTIPLY')
    wet=ns['Lower side'].outputs['Backfacing']
    height=prod(t,veins,field0,'Smaller veins between ribs',-941,-6438)
    relief(ns['Principled BSDF'],height,.19,.000063,'Low reticulation')
    hook(t,m,edge)
    bind(t,ns['Principled BSDF'],'Emission Color',edge)
    bind(t,ns['Diffuse through thin tissue'],0,edge)
    # Preserve the delicate lower surface, avoid a luminous plastic highlight.
    ns['Principled BSDF'].inputs['Emission Strength'].default_value=.065

def branches(sc):
    tag=sc.name[:2];axes={o['V67 ID']:o for o in sc.objects if o.get('V67 ID')}
    trunk=axes['trunk'];arms=[x for x in axes.values() if x.get('support')=='trunk']
    assert len(arms)==10
    # One hidden linked evaluation per form, with no fresh wood or copied
    # keyframes. It gives the boughs their pre-roll trunk, avoiding any loop:
    # old trunk → live boughs → reverse side of contact on the real trunk.
    ref=trunk.copy();ref.name='Axil / '+tag+' / linked pre-contact stem'
    trunk.users_collection[0].objects.link(ref)
    for key in list(ref.keys()):del ref[key]
    ref['Control only']='Input to ten branch collars. Same mesh, seasonal controls and wind as trunk.'
    ref.hide_render=True;ref.display_type='WIRE'
    assert ref.data==trunk.data and ref.modifiers[-1].node_group==trunk.modifiers[-1].node_group
    # ObjectInfo keeps references evaluated in rendered and isolated views.
    ref.hide_viewport=True
    t=newgeom('Axil / '+tag+' / a fork has two sides')
    source=node(t,'NodeGroupInput','Original trunk after wind',-1110,737).outputs[0]
    pos=node(t,'GeometryNodeInputPosition','Natural stem',-1110,172).outputs[0]
    normal=node(t,'GeometryNodeInputNormal','Outer bark',-1110,-131).outputs[0]
    def largest(seq,title,x,y):
        a=seq[0]
        for j,b in enumerate(seq[1:]):a=mx(t,a,b,title+' %02d'%(j+1),x+198*j,y)
        return a
    shoulders=[];rises=[];radii=[]
    for i,arm in enumerate(sorted(arms,key=lambda a:a['V67 ID'])):
        old=from_tree(arm)
        link=old.nodes['Parent stem'].inputs['Object']
        assert link.default_value==trunk
        link.default_value=ref
        parent=old.nodes['First ring radius'].outputs[0]
        curve=old.animation_data.action.fcurves.find(parent.path_from_id('default_value'))
        assert curve
        samples=[(k.co.x,k.co.y)for k in curve.keyframe_points]
        y=-1100-851*i;uid=arm['V67 ID']
        r=channel(t,uid+' / radius',samples,-1025,y-488);radii.append(r)
        partner=node(t,'GeometryNodeObjectInfo',uid+' / after pressure',-1774,y,('Object',arm))
        partner.transform_space='RELATIVE'
        sel=mathn(t,'GREATER_THAN',att(t,'The heel',-1764,y-453),.06,uid+' / proximal only',-1512,y-370)
        few=node(t,'GeometryNodeSeparateGeometry',uid+' / first segments',-1267,y,('Geometry',partner.outputs['Geometry']),('Selection',sel))
        few.domain='POINT'
        # A still-dormant support collapses to a stack of very small faces.
        # Skip the nearest-surface search on that stack until the local
        # allowance is nonzero. Keep the contact on visible limbs unchanged.
        active_arm=mathn(t,'GREATER_THAN',r,.00038,uid+' / formed',-1442,y+352)
        choose=node(t,'GeometryNodeSwitch',uid+' / while present',-1026,y+380)
        choose.input_type='GEOMETRY'
        bind(t,choose,'Switch',active_arm);bind(t,choose,'True',few.outputs[0])
        near=node(t,'GeometryNodeProximity',uid+' / distance to arm',-1005,y,('Geometry',choose.outputs[0]))
        near.target_element='FACES'
        radial=div(t,near.outputs['Distance'],mx(t,r,.00047,uid+' / lower bound',-787,y-463),uid+' / at its own scale',-520,y)
        v=diff(t,near.outputs['Position'],pos,uid+' / toward wood',-738,y-207)
        z=node(t,'ShaderNodeSeparateXYZ',uid+' / vertical',-498,y-286,(0,v)).outputs['Z']
        rel=div(t,z,mx(t,r,.00047,uid+' / active radius',-530,y-559),uid+' / above and below',-243,y-245)
        # Wood supporting the lower arc continues farther into the stem.
        low=ramp(t,rel,-.25,.511,.78,1.33,uid+' / load below',-4,y-312)
        a=div(t,radial,low,uid+' / spreading foot',212,y)
        fade=ramp(t,a,.023,1.046,1.,0.,uid+' / union with parent',447,y)
        wake=ramp(t,r,.00038,.0059,0.,1.,uid+' / arm is alive',218,y-369)
        amount=node(t,'GeometryNodeAttributeDomainSize',uid+' / usable faces',-520,y+277,('Geometry',choose.outputs[0]))
        present=mathn(t,'GREATER_THAN',amount.outputs['Face Count'],0.,uid+' / valid surface',-250,y+273)
        active=prod(t,wake,present,uid+' / existing carrier',379,y+308)
        envelope=prod(t,active,fade,uid+' / swollen wood',706,y)
        roll=prod(t,prod(t,r,.157,uid+' / local allowance',658,y-421),envelope,uid+' / stem contribution',946,y)
        shoulders.append(envelope);rises.append(roll)
        assert all(k.is_valid for k in old.links)
    size=largest(radii,'Width',-353,1250)
    # A single linear tessellation during branch-bearing years. Use an
    # unchanged mesh on the nursery stem so that the delicate buds and
    # internodes remain stamped on the exact same surface.
    mature=mathn(t,'GREATER_THAN',size,.00025,'First permanent arm',1500,1390)
    split=node(t,'GeometryNodeSubdivideMesh','One more living ring between rings',1922,1588,('Mesh',source),('Level',mature))
    swell=largest(rises,'Swelling',1617,325);field0=largest(shoulders,'Warm lip',1617,-312)
    base=store(t,split.outputs[0],'Axil grain origin',pos,3460,1160,True)
    shape=store(t,base,'Axil ridge',field0,3702,1150)
    face=store(t,shape,'Axil parent rise',swell,3926,1130)
    push=scale(t,normal,att(t,'Axil parent rise',3883,464),'Under the union',4112,627)
    m=node(t,'GeometryNodeSetPosition','Swell into the meeting',4402,1109,('Geometry',face),('Offset',push))
    master=node(t,'GeometryNodeSwitch','No joint before the first limb',4643,1128)
    master.input_type='GEOMETRY';bind(t,master,'Switch',mature)
    bind(t,master,'False',source);bind(t,master,'True',m.outputs[0])
    node(t,'NodeGroupOutput','Bark on both sides',4893,1105,(0,master.outputs[0]))
    mod=trunk.modifiers.new('Axil • bearing the weight','NODES');mod.node_group=t
    assert all(k.is_valid for k in t.links)
    book['organs'][trunk.name]=dict(pre_contact=ref.name,same_mesh=trunk.data.name,
                                   arms=sorted(x['V67 ID']for x in arms),maximum_radius_fraction=.157)
    log(tag,'Ten interlocking shoulders')
def branch_tone():
    m=bpy.data.materials['Bark • silver umber'];t=m.node_tree;ns=t.nodes
    xyz=ns['Bark position'].outputs['Object']
    small=noise(t,xyz,389.53,3.71,'Bark around the emerging fork',-2165,-6107)
    fractured=ramp(t,small,.281,.77,0.,1.,'Allowance for weather',-1873,-6121)
    across=vec(t,'MULTIPLY',xyz,(.495,.54,1.92),'Across the grain',-2131,-6512)
    pores=noise(t,across,173.73,3.62,'Scattered lenticels',-1839,-6538)
    cracks=ramp(t,pores,.635,.722,0.,1.,'Small openings',-1612,-6559)
    parent=field(t,'Axil ridge',-2168,-5734);arm=field(t,'Flare tint',-2217,-6926)
    seat=mx(t,parent,ramp(t,arm,.003,.253,0.,1.,'On the moving limb',-1854,-6935),'Two sides',-1433,-5809)
    seam=plus(t,seat,prod(t,sub(t,fractured,.5,'Pores in the seam',-1495,-6140),.247,'Soft broken edge',-1273,-6146),'Bent fibres',-1148,-5812)
    stripe=mathn(t,'ABSOLUTE',sub(t,seam,.761,'Rind location',-910,-5891),0.,'On the shoulder',-681,-5810)
    valley=ramp(t,stripe,.016,.194,1.,0.,'Pressure line',-427,-5818)
    mark=prod(t,fractured,seat,'Aging patches',-950,-6387)
    old=ns['Compression line'].outputs[0]
    age=mix(t,mark,old,(1.62,1.34,1.01,1.),'Warm grey lining',-598,-6485,'MULTIPLY')
    dark=mix(t,valley,age,(.615,.547,.427,1.),'Wood drawn into the fork',-114,-6117,'MULTIPLY')
    crust=prod(t,cracks,seat,'Flecks on old wood',-41,-6610)
    tone=mix(t,crust,dark,(1.69,1.51,1.46,1.),'Discontinuous cork',239,-6421,'MULTIPLY')
    bs=hook(t,m,tone)
    height=plus(t,sub(t,mark,valley,'Inset seam',237,-6009),crust,'Fresh cambium',468,-6145)
    relief(bs,height,.41,.000728,'Branch base and stem')

def lenses():
    for title,aim,direction,F,stop,lens in [
        ('Pinnate • first summer / station 06',(-.0102,-.128,.427),(-.619,-.107,.842),.176,33.,89.),
        ('Network • station 06 / veins',(-.0052,-.134,.432),(-.588,.113,.913),.082,47.,83.),
        ('Above • upper leaves',(-.051,-.060,.425),(-.689,-.547,.396),.136,29.,95.),
        ('Leader • young branches',(-.029,-.046,.351),(-.681,-.781,.304),.355,26.,79.)
    ]:
        q=fixed(title,aim,direction,F,stop,lens)
        assert not q.constraints and q.parent is None and not q.data.dof.focus_object
        book['organs'][q.name]=dict(aim=aim,lens=lens,width=F,station=6 if '06' in q.name else None)
    # A wider, quieter angle on node two with room for the bud and petiole.
    c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('Amber'))
    q=c.copy();q.data=c.data.copy();q.name=q.data.name='Silvery • leaf to winter bud'
    c.users_collection[0].objects.link(q)
    q.data.lens*=.729;q.data.dof.aperture_fstop=46.
    # Look from the side, to show the bud behind its leaf stalk.
    theta=.741;X,Y,Z=q.location[:]
    v=V((X*cos(theta)-Y*sin(theta),X*sin(theta)+Y*cos(theta),Z))
    q.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    q.location=v+V((0,0,.00219));q['Focal offset']=.00219
    q['Study']='The side of the same leaf seat at the end of the first summer.'
    q['Fixed field width (m)']=q.data.dof.focus_distance*36/q.data.lens
    book['organs'][q.name]=dict(base=c.name,lens_mm=q.data.lens,width=q['Fixed field width (m)'])

book['angles_degrees']={}
for part in ('A','B'):
    o=bank.objects['Stipule '+part+' • paired protection']
    book['organs'][o.name]=dict(vertices=len(o.data.vertices),inherited=True)
veins();petiole();branch_tone();heel_material()
for scene in (s,p):
    bpy.context.window.scene=scene
    tag=scene.name[:2]
    n=next(o for o in scene.objects if o.name.endswith('/ Nursery flush'))
    v=np.degrees(xyz(n,'Velvet response'))
    book['angles_degrees'][tag]={str(i):np.round(v[i],4).tolist()for i in np.flatnonzero(norm(v)>1e-6)}
    heel(scene);fruiting(scene);branches(scene)
    scene['Edition']='Axil • saucer magnolia'
    scene['Previous native SHA256']=CHECK;scene['Git source']=REF
    for label,fr in [('Emerging through the scales',1280),('The leaf at node 06',1319),('Beneath the leaf',1400),
                     ('Petiole parts',1466),('Surface after leaf fall',1476),('The first reverse collar',3334),
                     ('Weight of the lower fork',5889)]:
        scene.timeline_markers.new(label,frame=fr)
    # Quick proof, then reopen independently for the precise measurements.
    scene.frame_set(1326);dg=bpy.context.evaluated_depsgraph_get()
    active={a['V67 ID']:a.evaluated_get(dg)for a in scene.objects if a.get('V67 ID')}
    log(tag,'Stem modifiers',[(z.name,round(getattr(z,'execution_time',0.),5))for z in active['trunk'].modifiers])
    log(tag,'Arm radius at age two',[(k,round(ob.modifiers[-1].node_group.nodes['First ring radius'].outputs[0].default_value,6))for k,ob in active.items()if ob.get('support')=='trunk'])
    o=next(x for x in scene.objects if x.name.endswith('Circlet • stipule rings and leaf scars'))
    x=o.evaluated_get(dg);m=x.data;assert 'Axil sleeve' in m.attributes
    visible=np.flatnonzero(attr(x,'Focus')>.5)
    probes=[]
    for inst in dg.object_instances:
        if inst.is_instance and inst.parent.name.endswith('/ Nursery flush') and inst.object.name.startswith('Blade '):
            probes.append(tuple(inst.matrix_world.translation))
            assert len(inst.object.data.vertices)>2400
    assert len(probes)==len(np.flatnonzero(attr(n,'born')<2))
    P=(ar(m.vertices)[visible]-.00034*xyz(x,'Spoke')[visible])
    X=np.array(x.matrix_world)
    P=P@X[:3,:3].T+X[:3,3]
    gap=norm(P-np.asarray(probes)[:len(P)])*1000
    log(tag,'seated',len(P),'largest centre error mm',round(float(gap.max()),6))
    assert max(gap)<.003,(tag,gap)
    assert len(P)==len(book['stations'][tag]['active_seats'])
    scene.frame_set(5889);dg=bpy.context.evaluated_depsgraph_get()
    trunk=next(a for a in scene.objects if a.get('V67 ID')=='trunk').evaluated_get(dg)
    lift=attr(trunk,'Axil parent rise')
    log(tag,'bearing',len(lift),np.count_nonzero(lift),'peak mm',round(1000*lift.max(),3))
    assert 0<np.count_nonzero(lift)<len(lift)*.42 and lift.max()>.0001
    scene.frame_set(1509)

bpy.context.window.scene=s;lenses()
s.frame_set(1326);s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('Amber'))
intro=bpy.data.texts['00  READ ME'];old=intro.as_string();intro.clear()
intro.write("""MAGNOLIA × SOULANGEANA  /  AXIL
01   Amber • the same leaf attachment at frames 1326, 1410, 1466, 1475,
     1509, 1610. Silvery takes one step back. The visible centre guides
     the petiole; the shared inner socket still carries the next bud.
     Silvery reveals the side of the joint. Try 1424 and 1458.
     Pinnate, Network at 1319 inspect an upper blade (station 06).
     Leader, Above: first spring and late flush. Ledger: years 2, 3, 4.
     Heel and Hem: years 7, 14 and 25 at 3334, 5889, 9904. See the
     trunk and the arm pressed up together on both sides of the joint.
     Years: 2682, 5602, 9617. Spring flower study: April, 482–491.
04   Nurse • the same controls on the narrower trained form.
03   Each original donor has a removable Axil nerve attachment after
     its margin and subdivision; its original shape keys are retained.
     The two linked, hidden pre-contact stems are calculation references,
     not additional plants. They share the original trunk meshes and keys.
     Do not delete: the dependency is stem > arms > final parent sleeve.

Naturalistic growth study, not a physical contact solver or runtime.
The earlier scene notes follow in their original form.
_______________________________________________________________________
"""+old)
(OUT/'axil.json').write_text(json.dumps(book,indent=2,ensure_ascii=False)+'\n')
bpy.data.texts.new('Axil / organ register').write(json.dumps(book,indent=2,ensure_ascii=False))
log('Saving a separate project')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Axil.blend'),compress=True)
log('Saved')

