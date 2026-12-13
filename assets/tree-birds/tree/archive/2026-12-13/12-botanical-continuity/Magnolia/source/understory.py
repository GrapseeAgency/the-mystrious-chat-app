"""Magnolia × soulangeana / Understory. Canopy load, leaf senescence, release & leaf litter.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='352f7e81bc35d7689c1d5460b817837c6c3273484c84ceb4e684a15f3c50ce2e'
REF='6ad1c41a275f4e4474eeca135bfb3d1aea0fd980'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('Budbreak')
t0=time.time()
def log(*a): print('GROUND',round(time.time()-t0,2),*a,flush=True)
g=np.random.default_rng(161012)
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
# The first internodes
# Annual key cages remain verbatim. Early extension is native downstream
# geometry: the lower wood stays in place, the stem tip puts on length,
# and the two daughter shoots have different flush dates.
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
    c.name=c.data.name=title;template.users_collection[0].objects.link(c)
    for k in list(c.keys()):del c[k]
    c.data.type='PERSP';c.data.sensor_width=36.;c.data.sensor_fit='HORIZONTAL'
    c.data.lens=lens;c.data.clip_start=.001;c.data.clip_end=200.
    c.data.dof.use_dof=True;c.data.dof.focus_distance=width*lens/36.
    c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
    u=V(direction).normalized();c.location=V(aim)+u*c.data.dof.focus_distance
    c.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();c['Fixed field width (m)']=width
    return c


# Sockets and wood use the same spatial field, not physics baking. Read
# the exact native clock so the canopy and its payload share each season.
ref=s.objects['Leaf • living calendar'].modifiers[0].node_group
def timetable(name):
    soc=ref.nodes[name].outputs[0]
    fc=ref.animation_data.action.fcurves.find(soc.path_from_id('default_value'))
    assert fc is not None
    return [tuple(k.co) for k in fc.keyframe_points]
season=timetable('Season • day of year')
ages=timetable('Age • years')
def share(t,name,values,x,y):
    prior=ref.nodes['Season • day of year' if values is season else 'Age • years'].outputs[0]
    original=ref.animation_data.action.fcurves.find(prior.path_from_id('default_value'))
    soc=channel(t,name,values,x,y)
    target=t.animation_data.action.fcurves.find(soc.path_from_id('default_value'))
    assert len(original.keyframe_points)==len(target.keyframe_points)
    for p,q in zip(original.keyframe_points,target.keyframe_points):
        q.interpolation=p.interpolation
        if p.interpolation=='BEZIER':
            q.handle_left_type='FREE';q.handle_right_type='FREE'
            q.handle_left=p.handle_left;q.handle_right=p.handle_right
    target.update()
    return soc
def sub(t,a,b,label,x,y):return mathn(t,'SUBTRACT',a,b,label,x,y)
def plus(t,a,b,label,x,y):return mathn(t,'ADD',a,b,label,x,y)
def prod(t,a,b,label,x,y):return mathn(t,'MULTIPLY',a,b,label,x,y)
def shade(t,x,y):
    day=share(t,'Leaf time • plant day',season,x,y)
    rise=ramp(t,day,114.,162.,0.,1.,'Gain leaf area',x+241,y)
    dry=ramp(t,day,273.,320.,1.,0.,'Opening crown',x+239,y-318)
    mass=prod(t,rise,dry,'Full summer weight',x+506,y)
    return day,mass
def payload():
    t=bpy.data.node_groups['Wind • through the crown']
    ns=t.nodes; old=ns['Bend'].inputs['Offset'].links[0].from_socket
    position=ns['Growing wood'].outputs[0];z=ns['Above soil'].outputs[2]
    day,mass=shade(t,-3015,3155)
    # Acting at a distance from the centre of support, not the tip
    # height alone. On the elder tree the outer arms do most of the work.
    v=vec(t,'MULTIPLY',position,(1.,1.,0.),'Plan radius',-3050,2054)
    sq=vec(t,'DOT_PRODUCT',v,v,'Lever arm squared',-2793,2045)
    a=prod(t,sq,.0071,'Mass at reach',-2580,1985)
    a=mathn(t,'MINIMUM',a,.165,'Limit to 165 mm',-2309,2016)
    stiff=ramp(t,z,.42,1.98,0.,1.,'Pin buttress and young wood',-2526,2456)
    loaded=prod(t,a,stiff,'Deflection at full load',-2055,2203)
    # Sun-facing and sheltered arms release at slightly different dates.
    shift=vec(t,'DOT_PRODUCT',position,(1.26,-.82,.315),'Small local delay',-2318,3547)
    bend=ramp(t,plus(t,day,shift,'Limb clock',-2076,3547),269.,320.,1.,0.,'Autumn easing',-1814,3511)
    light=prod(t,bend,ns['Gain leaf area'].outputs[0],'Local weight',-1502,3441)
    choice=plus(t,prod(t,light,.7,'Branch bias',-1280,3610),prod(t,mass,.3,'Canopy bias',-1261,3332),'Seasonal load',-977,3306)
    control=node(t,'ShaderNodeValue','Leaf load • strength',-1770,2515).outputs[0];control.default_value=1.
    scale=prod(t,prod(t,choice,loaded,'Weight this day',-888,2712),control,'Load adjustment',-595,2729)
    load=vec(t,'SCALE',(0.,0.,-1.),scale,'Settling under leaves',-340,2646)
    bind(t,ns['Bend'],'Offset',vec(t,'ADD',old,load,'Breeze and seasonal load',-59,2534))
    log('Native load field',len(season))
payload()
# The nursery floor is the very same meadow. Shorter stems give young
# wood light. The wider canopy later casts summer shade over that verge.
def clearing():
    ob=s.objects['Hummocks • 01 only']
    raw=ar(ob.data.vertices).reshape(-1,5,3)
    foot=raw[:,0:2].mean(1)
    dist=norm(foot[:,:2]);xx,yy=foot[:,:2].T
    r=dist*(1.+.127*np.sin(3.33*xx+2.71*yy)+.061*np.cos(6*yy-2*xx)+g.uniform(-.033,.033,len(xx)))
    bend=normalized(foot[:,:2]+.065*np.c_[np.sin(2*xx+7.*yy),np.cos(5*xx-1.77*yy)])
    w=g.uniform(.61,.99,len(xx))
    # Local footprint measured at the root. Both feet receive zero offset.
    # Only the upper three vertices can bend and shorten, year by year.
    leaf=np.maximum(.0,raw[:,:,2]-foot[:,2,None]);leaf[:,:2]=.0
    pressed=np.empty_like(raw);pressed[:,:,2]=-leaf
    pressed[:,:,:2]=leaf[...,None]*bend[:,None,:]*.53
    add(ob,'Undergrowth footprint',np.repeat(r,5));add(ob,'Sward variation',np.repeat(w,5))
    add(ob,'Fall away from trunk',pressed.reshape(-1,3))
    t=ob.modifiers['Grass • travelling breeze'].node_group;ns=t.nodes
    age=share(t,'Canopy age',ages,-3004,2809);day,mass=shade(t,-3004,2418)
    old=ns['Press with gust'].inputs['Offset'].links[0].from_socket
    radius=att(t,'Undergrowth footprint',-2290,2147);patch=att(t,'Sward variation',-2314,1881)
    lay=att(t,'Fall away from trunk',-2311,1629,True)
    short=ramp(t,radius,.14,.71,.75,.0,'Open planting bed',-1975,2154)
    spring=ramp(t,day,64.,154.,.17,.0,'Spring meadow shoots',-2011,1809)
    autumn=ramp(t,day,276.,326.,.0,.17,'Late dieback',-2004,1519)
    spread=ramp(t,age,4.,25.,.4,4.23,'Shade width',-1922,2713)
    centre=ramp(t,radius,.08,spread,.61,0.,'Shade beneath the crown',-1561,2907)
    force=prod(t,mass,centre,'Lower light levels',-1298,2831)
    half=mathn(t,'MAXIMUM',force,short,'New wood or shade',-1064,2684)
    base=plus(t,half,plus(t,spring,autumn,'Summer height',-1489,1728),'Effects on grass',-881,2195)
    strength=prod(t,base,patch,'Different tussocks',-609,2181)
    tilt=vec(t,'SCALE',lay,strength,'Lean to the light',-339,2057)
    stop=sub(t,1.,strength,'Yield less near trunk',-573,1571)
    gust=vec(t,'SCALE',old,stop,'Moving tips only',-333,1643)
    bind(t,ns['Press with gust'],'Offset',vec(t,'ADD',tilt,gust,'Under the tree',-68,1970))
    log('Shared sward',len(foot),'local',int((dist<.55).sum()))
clearing()


# The original blade, not a second falling population. For each summer
# terminal, keep the same object through attachment, flight and settling.
record=[]
def equip(sc):
    orchard=sc==s;prefix='Field / 'if orchard else 'Profile / ';stem=''if orchard else 'P / '
    groups=[sc.objects[stem+'Leaf • living calendar'],sc.objects[prefix+'Soft terminal leaves'],sc.objects[prefix+'Nursery flush']]
    for j,o in enumerate(groups):
        c=ar(o.data.shape_keys.key_blocks[-1].data);n=len(c)
        old=attr(o,'airborne');original=attr(o,'end');born=attr(o,'born')
        az=attr(o,'wind phase')
        ability=xyz(o,'drift')
        # The early nursery retains its authored extended flights. In
        # the adult crown the film can resolve a short flight at subframes.
        first=born<2.1
        local=(np.sin(c[:,0]*2.-c[:,1]*.86)*1.3+np.cos(1.44*c[:,2]+c[:,0]*1.3)*1.7)
        exposure=1.26*c[:,0]-.82*c[:,1]+.315*c[:,2]
        date=np.clip(original-.79*exposure+local+g.normal(0,.96,n),272.15,321.6)
        date[first]=original[first]
        # Coherent wind pulses with slack intervals, but never an entire
        # branch moving at the same moment.
        date+=np.where(first,0.,-.21*np.sin((date-.36)*2.37))
        start=np.clip(date-g.uniform(27.,43.,n),232.,305.)
        add(o,'copper interval',date-start)
        add(o,'vein delay',g.uniform(0.,1.,n))
        add(o,'end',date)
        if j==2:
            add(o,'ground aging',attr(o,'fall duration'))
            record.append(dict(name=o.name,stations=n,formerly_enabled=int(old.sum()),enabled=n,nursery=True))
            continue
        duration=(g.uniform(.36,1.14,n) if orchard else g.uniform(.048,.137,n))
        duration[first]=15.
        airborne=np.ones(n)
        # Longer residence under a sheltered branch. Shorter on the
        # illustrative trained form so that debris does not crowd its grass.
        spread=norm(c[:,:2]);span=(np.clip(1.-spread/4.2,0.,1.))
        coalesce=g.uniform(1.15,9.72,n)+span*g.uniform(2.63,11.2,n) if orchard else g.uniform(.16,1.26,n)
        spent=g.uniform(2.46,8.30,n)if orchard else g.uniform(.4,1.35,n)
        wait=duration+coalesce
        clear=np.minimum(wait+spent,353.-date)
        wait[first]=16.;clear[first]=32.
        assert np.all(wait<clear)
        # Stored in specimen coordinates. Deflect broad high flights
        # leeward, with a separate turbulence seed for each terminal.
        drift=ability.copy()
        drift[:,0]+=.28*local+.12*np.cos(c[:,0]*4.91)+g.uniform(.067,.22,n)
        drift[:,1]+=.21*np.sin(c[:,2]*4.25)+g.uniform(-.219,.104,n)
        if not orchard:drift[:,:2]*=.46
        drift[first]=ability[first]
        add(o,'drift',drift);add(o,'airborne',airborne)
        add(o,'duration cap',duration);add(o,'settled delay',wait);add(o,'return to soil',clear)
        add(o,'saved path',first.astype(float))
        add(o,'tumble offset',g.uniform(-pi,pi,n))
        add(o,'leaf keel',g.uniform(.57,1.31,n))
        # Scatter the tip heights lightly to avoid coincident coplanar
        # layers. This is a pile approximation, not a collision simulation.
        h=attr(o,'rest height')
        r=g.uniform(.023,.047,n)if orchard else g.uniform(.010,.026,n)
        r[first]=h[first]
        add(o,'rest height',r)
        record.append(dict(name=o.name,stations=n,formerly_enabled=int(old.sum()),enabled=n,nursery=False,
                     release_range=[float(date.min()),float(date.max())],end_of_retention=float((clear+date).max())))
for sc in (s,p):equip(sc)
def field(t,geo,key,signal,x,y):
    n=node(t,'GeometryNodeStoreNamedAttribute',key,x,y)
    n.domain='POINT';n.data_type='FLOAT'
    bind(t,n,'Geometry',geo);bind(t,n,'Name',key);bind(t,n,'Value',signal)
    return n.outputs['Geometry']
def autumn(t,nursery=False):
    ns=t.nodes
    hand=ns['Rooted to the branch']
    day=ns['Season • day of year'].outputs[0]
    release=ns['Math.001'].outputs[0]
    inside=ns['Release & settle'];normals=inside.inputs['Geometry'].links[0].from_socket
    rate=att(t,'copper interval',-2983,-7147)
    old=mathn(t,'DIVIDE',release,rate,'Relative leaf age',-2700,-7042)
    copper=ramp(t,old,-1.,-.021,.0,1.,'Individual autumn',-2449,-7042)
    loss=ramp(t,release,-47.,-26.,0.,1.,'Transition starts',-2451,-7446)
    if not nursery:
        normals=field(t,normals,'Perch height',ns['Release elevation'].outputs[2],-2174,-6705)
        height=att(t,'Perch height',-2545,-8085)
        wait=att(t,'settled delay',-1693,-8685)
        gone=att(t,'return to soil',-1694,-8883)
        full=att(t,'saved path',-1740,-8093)
        mature=sub(t,1.,full,'Adult trajectory',-1495,-8092)
        rise=ramp(t,height,.086,8.46,.30,1.,'Height scales the flight',-2273,-7986)
        across=plus(t,prod(t,mature,rise,'Time aloft',-1286,-8045),full,'Preserve small flights',-1061,-8087)
        time=prod(t,att(t,'duration cap',-2329,-8309),across,'Air time',-833,-8118)
        bind(t,ns['Detach'],2,time)
        # After a full flight the leaf holds its area on the ground for
        # a while. Only then can the old tissue return to the floor.
        clear=ns['Wind clears the ground']
        bind(t,clear,1,wait);bind(t,clear,2,gone)
        phase=ns['Detach'].outputs[0]
        arc=ns['At rest on landing'].outputs[0]
        seed=att(t,'tumble offset',-1453,-9243)
        speed=prod(t,phase,16.132,'First swing',-1244,-9095)
        turn=plus(t,speed,seed,'Different angle of attack',-984,-9117)
        damp=prod(t,prod(t,arc,mature,'After detachment',-1077,-9369),att(t,'leaf keel',-1045,-9619),'Moving keel',-783,-9384)
        roll=prod(t,mathn(t,'SINE',turn,0.,'Flutter turn',-737,-9023),damp,'Broadleaf oscillation',-524,-9219)
        air=prod(t,mathn(t,'COSINE',prod(t,turn,.756,'Cross period',-337,-8951),0.,'Alternate face',-149,-8967),damp,'Back and forth',92,-9166)
        # Hinge under a blade's own weight before release. Wind passes
        # through the socket; torsion vanishes once the leaf is flat.
        steep=ramp(t,release,-15.,1.,0.,.21,'Slack petiole',-638,-9756)
        lift=ramp(t,ns['Math'].outputs[0],7.,38.,-.315,.0,'Emerging tip angle',-645,-10075)
        lean=prod(t,plus(t,lift,steep,'Fold at hinge',-418,-9713),prod(t,mature,ns['Settle on the grass'].outputs[0],'Only live adult blades',-518,-9954),'Drooping before loss',-192,-9724)
        hinge=vec(t,'SCALE',(.072,1.,-.052),lean,'Laminar load',28,-9736)
        twist=vec(t,'SCALE',(.826,-.45,.419),roll,'Turn in air',242,-9507)
        pitch=vec(t,'SCALE',(.33,.612,-.307),air,'Catch the light',428,-9230)
        rot=vec(t,'ADD',twist,pitch,'Unstable pitch',695,-9484)
        bias=vec(t,'ADD',hinge,rot,'Only before grounding',923,-9688)
        bind(t,hand,'Rotation',vec(t,'ADD',ns['Attached rotation'].outputs[0],bias,'Animated abscission',1145,-9517))
        old=ns['Release path'].outputs[0]
        wake=vec(t,'SCALE',(.125,-.057,.012),roll,'Flutter along path',438,-8793)
        curl=vec(t,'SCALE',(.018,.105,-.009),air,'Rock across path',706,-8681)
        bias=vec(t,'ADD',wake,curl,'No change at ground',933,-8701)
        bind(t,inside,'Offset',vec(t,'ADD',old,bias,'Drop and settle',1197,-8732))
    else:time=att(t,'ground aging',-2182,-7999)
    elapsed=sub(t,release,time,'Days on the ground',-2213,-7450)
    spent=ramp(t,elapsed,-.6,6.1,0.,1.,'Drying after release',-2026,-7388)
    old=field(t,normals,'Autumn per blade',copper,-1911,-6971)
    old=field(t,old,'Autumn cover',loss,-1674,-6988)
    old=field(t,old,'Fallen tissue',spent,-1420,-6993)
    bind(t,inside,'Geometry',old)
autumn(ref)
for scene,prefix in [(s,'Field / '),(p,'Profile / ')]:
    autumn(scene.objects[prefix+'Nursery flush'].modifiers[-1].node_group,True)
log('All marked blades',record)


# Colour follows its own blade's date. In a single crown one branch can
# still be green while a higher, exposed neighbour has turned straw.
def dye():
    for m in bpy.data.materials:
        if not m.name.startswith('Blade '):continue
        t=m.node_tree;bs=t.nodes['Principled BSDF']
        def at(k,y):
            n=node(t,'ShaderNodeAttribute',k,-2458,y);n.attribute_type='INSTANCER';n.attribute_name=k
            return n.outputs['Fac']
        blush=at('Autumn per blade',4906);time=at('Autumn cover',4512)
        spent=at('Fallen tissue',3980);bias=at('vein delay',3504)
        u=t.nodes['Texture Coordinate'].outputs['UV']
        ve=t.nodes['Fine venation'];grain=ve.outputs['Network']
        main=ve.outputs['Vein'];patch=ve.outputs['Blemish']
        coord=node(t,'ShaderNodeSeparateXYZ','Midrib line',-2184,5301,(0,u))
        margin=mathn(t,'ABSOLUTE',sub(t,coord.outputs[1],.5,'Centre',-1944,5515),0.,'Two margins',-1722,5486)
        sen=prod(t,margin,.34,'Edges yellow first',-1487,5536)
        field=noise(t,u,5.6,3.9,'Islands between veins',-2164,6027)
        val=prod(t,sub(t,field,.5,'Patch level',-1944,5939),.58,'Speckled yellow',-1685,5899)
        rib=prod(t,main,.138,'Stay green along veins',-1668,5100)
        tip=prod(t,coord.outputs[0],.071,'Wear at tip',-1494,5329)
        flow=plus(t,plus(t,sen,tip,'Older perimeter',-1263,5516),sub(t,val,rib,'Retain green at veins',-1286,5958),'Leaf landscape',-1002,5671)
        x=plus(t,blush,flow,'Senescence front',-772,5325)
        fade=ramp(t,x,.18,.71,.0,1.,'First loss of green',-560,5731)
        dry=ramp(t,x,.59,1.16,.0,1.,'Ochre to amber',-576,5362)
        dull=ramp(t,x,1.10,1.29,0.,1.,'Browning margin',-559,4930)
        green=mix(t,bias,(.041,.121,.019,1.),(.121,.204,.042,1.),'Residual green',-652,4418)
        yellow=mix(t,bias,(.548,.285,.022,1.),(.574,.416,.072,1.),'Ripening yellow',-680,3961)
        early=mix(t,fade,green,yellow,'Bands of yellow',-178,4284)
        late=mix(t,dry,early,(.425,.178,.035,1.),'Copper browns',93,4362)
        tissues=mix(t,dull,late,(.163,.057,.017,1.),'Curling edges',344,4415)
        earth=mix(t,field,(.061,.025,.005,1.),(.273,.121,.031,1.),'Pressed wet ochre',243,3927)
        dead=mix(t,spent,tissues,earth,'Darken under the tree',556,4221)
        subshade=mix(t,.75,dead,t.nodes['Vary wax'].outputs[0],'Multiple hues',789,4256,'MULTIPLY')
        old=t.nodes['Palisade'].outputs[0]
        texture=mix(t,.76,subshade,t.nodes['Mottled cuticle'].outputs[0],'Cuticle left intact',1019,4388,'MULTIPLY')
        # Feed the existing full vein network and reverse-face shading.
        bind(t,t.nodes['New blade • warm bronze'],1,mix(t,time,old,texture,'Weathered blade',1332,4388))
        rough=bs.inputs['Roughness'].links[0].from_socket
        bind(t,bs,'Roughness',plus(t,rough,prod(t,spent,.273,'Matte litter',950,3887),'Drier tissue',1220,3864))
        t.nodes['Backlit tissue'].inputs[0].default_value=.31
        bind(t,t.nodes['Backlit tissue'],0,sub(t,.31,prod(t,spent,.17,'Less light through',856,3654),'Papery leaf',1271,3554))
    # Increase the true curvature of the old drying pose. Preserve every
    # petiole, midrib and vein vertex and its original animation curve.
    for o in bpy.data.objects:
        if not o.name.startswith('Blade ') or not o.data.shape_keys:continue
        i=int(o.name.split()[1]);k=o.data.shape_keys.key_blocks['Drying margins']
        q=ar(k.data);u=np.clip((q[:,0]-.0265)/.154,.0,1.)
        row=q[:91].reshape(13,7,3)
        v=q[:,1]-np.interp(u,np.linspace(0,1,13),row[:,3,1])
        t=smooth(u/.27)
        q[:,2]+=(.0081+.0049*np.cos(i*2.12))*t*(v/.055)**2
        q[:,2]-=.0148*smooth((u-.684)/.31)
        q[:,2]+=t*v*.118*np.sin(3.1*i+u*5.5)
        q[:,1]+=.0053*t*u**2*cos(i*.62)
        put(k.data,q)
dye()
log('Foliage and litter')


# Locked cameras on the understorey, not a model or a card pasted into it.
fixed('Hearth • under the branches',(-.16,.23,.28),(.25,-1.,.27),3.11,12.,71.)
fixed('Rim • early leaf pile',(-.08,-.03,.051),(.45,-.71,.876),.702,26.,79.)
fixed('Litter • at ground level',(-.41,.13,.032),(.48,-1.,1.81),1.43,13.,72.)
fixed('Tor • planting bed',(-.045,-.055,.261),(.748,-1.,.292),.698,15.,102.)
fixed('Ring • first summers',(-.12,-.14,.593),(.39,-1.,.145),1.67,14.,113.)
(OUT/'understory.json').write_text(json.dumps(dict(previous=CHECK,base=REF,schedules=record,dates=season,ages=ages),indent=2,ensure_ascii=False)+'\n')
for sc in (s,p):
    sc['Edition']='Understory • 01';sc['Previous native SHA256']=CHECK;sc['Git source']=REF
    sc['New tissue']='Foliage load and springback, gradual individual yellowing and release. Every active leaf assigned a trajectory.'
    for name,d in [('Canopy under load',182),('First amber',274),('Leaf flight',296),('Ground litter',310),('The last leaves',327),('Clear wood',358)]:
        sc.timeline_markers.new(name,frame=calendar(25,d))
    sc.frame_set(485)
tx=bpy.data.texts.new('Leaf fall');tx.write(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
read=bpy.data.texts['00  READ ME'];old=read.as_string();read.clear()
read.write("""MAGNOLIA × SOULANGEANA   /   UNDERSTORY
01   Tor and First light show the living bed around the young magnolia.
     1222 to 1326, 1431 to 1480, Rim at 1463.
     Years shows the crown easing upward as the older leaves come down.
     9721 full summer, 9826 first gold, 9835 onward: fall and settling.
     Hearth watches the ground beneath the canopy in years 20–25.
04   The same tissue changes on the trained form. Its camera is unchanged.

Under Wind • through the crown, set Leaf load • strength to zero to see
the same day without the seasonal weight. Compare on the outer arms.
Timing is illustrative. In the adult tree, scrub subframes for the flight
of one leaf. Litter recedes after a short hold; no collision solver is used.
_______________________________________________________________________
"""+old)
bpy.context.window.scene=s
log('Saving')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Understory.blend'),compress=True)
log('Saved')

