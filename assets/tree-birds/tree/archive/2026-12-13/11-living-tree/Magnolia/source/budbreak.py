"""Magnolia × soulangeana / Budbreak. Annual shoot extension on the original First Light tree.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='33ffb7a068b2e87e2e118b1b5de50eebf267c31e2e0787f3e3150630d3ca8673'
REF='e65d3828a2ef5c0cac7d3132c1ae973ba7b3055c'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('First Light')
t0=time.time()
def log(*a): print('YEARS',round(time.time()-t0,2),*a,flush=True)
g=np.random.default_rng(152908)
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
def station(nodes,x):
    a=np.arange(len(nodes))
    return np.stack([np.interp(x,a,q)for q in nodes.T],axis=-1)
def fit(C,h):
    c=np.asarray(C)
    return np.stack([np.interp(h,c[:,2],col)for col in c.T],axis=-1)
def densepath(A):
    x=np.linspace(0,len(A)-1,265)
    j=np.floor(x).astype(int);u=x-j
    W=np.stack([(1-u)**3,4-6*u*u+3*u**3,1+3*u+3*u*u-3*u**3,u**3],axis=-1)/6
    return (W[...,None]*A[np.clip(j[:,None]+np.arange(-1,3),0,len(A)-1)]).sum(1)
def ease_axis(v):
    # The two nursery laterals now have a cambial arc with the same heel,
    # terminal and handedness. Keep part of the measured irregularity.
    n=len(v);D=np.diff(np.eye(n),n=2,axis=0)
    A=np.eye(n)+2.84*D.T@D;A[0]=np.eye(n)[0];A[-1]=np.eye(n)[-1]
    q=np.linalg.solve(A,v)
    u=np.linspace(0,1,n)
    q[:,2]-=.009*np.sin(pi*u)**1.2
    return q
def qtrack(t,seq,x,y,title):
    v=node(t,'ShaderNodeValue',title,x,y).outputs[0];keyed(v,seq)
    return v
def rekey(t):
    if t.animation_data is None:return
    for fc in t.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
def install(o,t,label):
    m=o.modifiers.new(label,'NODES');m.node_group=t
    o.modifiers.move(len(o.modifiers)-1,0)
def delta_field(o,frames,pose_list,later,years=False):
    # Each delta is authored in object space, not world. All sample weights
    # live in the node editor and can be re-keyed without an add-on.
    t=newgeom(o.name+' | Shoot emergence')
    inp=node(t,'NodeGroupInput','Previous annual cage',-1783,950).outputs[0]
    additions=[]
    def term(attr_name,attr_values,schedule=None):
        if np.max(np.abs(attr_values))<1.e-8:return
        add(o,attr_name,np.asarray(attr_values).reshape(-1,3))
        j=len(additions);x=-1662+1000*(j//10);y=454-379*(j%10)
        v=att(t,attr_name,x,y,True)
        if schedule:
            factor=qtrack(t,schedule,x,y-188,'Weight '+attr_name)
            v=vec(t,'SCALE',v,factor,'At this date '+str(j),x+242,y)
        additions.append(v)
    for i,q in enumerate(pose_list[:-1]):
        day=frames[i]
        term('flush %02d'%i,q-pose_list[i+1],[(1,0.),(1144,0.),(1145,1.),(1144+day,1.),(1144+frames[i+1],0.)])
    for title,values,pairs in later:term(title,values,pairs)
    if years:
        # Separate leader extension from secondary radial growth. Each
        # correction is restricted to a single annual interval and vanishes
        # at the two inherited summer cages. No cambium is moved at rest.
        info=json.loads(bpy.data.texts['Year timings'].as_string())['clock']
        keys=o.data.shape_keys
        path=keys.animation_data.action.fcurves[0]
        raw=np.stack([ar(q.data).reshape(-1,28,3)for q in keys.key_blocks])
        radial=raw-raw.mean(2,keepdims=True)
        r=norm(radial);dirs=normalized(radial)
        for j in range(1,24):
            dy=np.maximum(0.,r[j]-r[j-1])
            correction=-(dirs[j]+dirs[j-1])*.5*dy[...,None]
            year=j+2;a,b=np.array(info[str(year)]).T
            times=[calendar(year,float(np.interp(day,a,b))) for day in (96,103,108,114,120,126,132,138,144,150,156,162,168,174,179,182)]
            power=np.clip([path.evaluate(f)/10.-(j-1) for f in times],0.,1.)
            delays=.68*power*(1.-power)
            delays[0]=delays[-1]=0.
            term('late wood %02d'%year,correction,list(zip(times,delays)))
    columns=[]
    for j in range(0,len(additions),10):
        v=additions[j]
        for i,z in enumerate(additions[j+1:j+10]):
            v=vec(t,'ADD',v,z,'Relative advance %02d'%(i+j),-1184+(j//10)*1000+46*i,201-375*i)
        columns.append(v)
    off=columns[0]
    for i,z in enumerate(columns[1:]):
        off=vec(t,'ADD',off,z,'Accumulate %d'%i,-840+i*1030,-3390)
    x=142+(len(columns)-1)*1000
    n=node(t,'GeometryNodeSetPosition','On the growing axis',x,-247,('Geometry',inp),('Offset',off))
    node(t,'NodeGroupOutput','Trimmed to this year',x+236,-201,(0,n.outputs[0]))
    rekey(t);install(o,t,'Spring extension • shoot then wood')
def channel(t,name,schedule,x,y):
    f=qtrack(t,schedule,x,y,name)
    fc=t.animation_data.action.fcurves.find(f.path_from_id('default_value'))
    if fc:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
    return f
def gate(t,spread,period,label,x,y):
    # A missing attribute is zero on unrelated carriers, i.e. normal passage.
    q=att(t,label,x,y)
    delay=mathn(t,'SUBTRACT',spread,q,'After '+label,x+227,y)
    return ramp(t,delay,0.,period,0.,1.,label+' availability',x+444,y)
def visible(t,original,when,label,x,y):
    old=original.links[0].from_socket
    bind(t,original.node,original.name,mathn(t,'MULTIPLY',old,when,label,x,y))
def clock(t,x,y):
    return channel(t,'Initial flush • days',[(1,365.),(1144,365.),(1145,1.),(1509,365.)],x,y)
def first_growth(sc):
    orchard=sc==s;pre='Field / ' if orchard else 'Profile / ';stem='' if orchard else 'P / '
    t0=sc.objects[stem+'trunk'];f=sc.objects[pre+'Feather shoots']
    n=sc.objects[pre+'Nursery flush'];b=sc.objects[pre+'Young tips']
    leaf_t=n.modifiers[0].node_group;f_t=f.modifiers[0].node_group;b_t=b.modifiers[0].node_group
    raw=ar(t0.data.shape_keys.key_blocks[0].data).reshape(-1,28,3)
    centre=raw.mean(1);spokes=raw-centre[:,None,:]
    rawf=ar(f.data.shape_keys.key_blocks[0].data)
    rawl=ar(n.data.shape_keys.key_blocks[0].data)
    rawb=ar(b.data.shape_keys.key_blocks[0].data)
    # The upper trunk knots of the earlier year were all coincident at a
    # single terminal. Distribute them along its soft extension for this year.
    axis=xyz(n,'axis')
    born=attr(n,'born');idx=attr(n,'shoot index').astype(int);where=attr(n,'insertion')
    stemids=np.flatnonzero((born<2.)&(idx==-1))
    near=np.flatnonzero((born<2.)&(idx>=0)&(idx<2))
    assert len(near)==6 and len(stemids) in (10,11)
    z=where[stemids].copy()
    z[4:]=np.interp(np.linspace(0,1,len(z)-4),[0.,.5,1.],[.349,.391 if orchard else .429,centre[-1,2]-.0053])
    stemangle=axis[stemids,2]
    orient=np.stack([np.cos(stemangle),np.sin(stemangle),np.zeros(len(stemangle))],axis=-1)
    vals=(np.array([.218,.343]))
    branches=[ease_axis(rawf[i:i+10]) for i in (0,10)]
    delta=np.stack([branches[i]-rawf[10*i:10*i+10] for i in (0,1)]).reshape(-1,3)
    directions=normalized(np.diff(np.array(branches),axis=1)[:,0])
    # Lower lateral is last season's wood. The upper one doesn't lengthen
    # until the leader has carried its insertion beyond 34 cm.
    days=[92,99,104,109,114,118,122,126,130,134,138,143,148,154,162,170,177,182]
    early=[];growth=[];shoots=[];foliage=[];buds=[]
    def eval_growth(day):
        a=smooth((day-94.)/65.)
        thick=smooth((day-110.)/72.)
        tip=centre[-1,2];h0=.265 if orchard else .274
        H=h0+(tip-h0)*a
        def active(j):
            v=np.asarray(j)
            u=np.clip((v-h0)/(tip-h0),0.,1.)
            return np.minimum(v,H-.006*(1.-u)*(1.-a))
        target_h=active(centre[:,2]);base=fit(centre,target_h)
        grow=(.765+.235*thick)*(1.-.59*(1.-thick)*smooth((centre[:,2]-.12)/(tip-.12)))
        # Keep a continuous tapered terminal even while future rings are
        # furled inside the bud. The bottom stays at the old ground level.
        trunk=base[:,None]+spokes*grow[:,None,None]
        trunk[-1,:,2]=H+(raw[-1,:,2]-tip)*grow[-1]
        ring_xy=norm(trunk-trunk.mean(1,keepdims=True)).mean(1)
        path=densepath(np.c_[trunk.mean(1),ring_xy])
        def at(h):return fit(path,h)
        heel=at(active(vals))[:,:3]
        rad=lambda h:at(active(h))[...,3]
        if day>=182:heel=rawf[[0,10]]
        fnow=rawf.copy();lnow=rawl.copy();bnow=rawb.copy()
        bnow[0]=trunk[-1].mean(0)
        for j,q in enumerate(branches):
            adv=.38+.62*smooth((day-98)/47.) if j==0 else smooth((day-125)/45.)
            u=np.linspace(0.,1.,10)
            # Expansion progresses from internode to internode. New tip
            # tissue first points up and arches outward as the midrib sets.
            dist=np.minimum(u,adv*(.81+.19*u))
            rel=station(q-q[0],dist*(len(q)-1))
            rel[:,:2]*=1.-.21*(1.-adv)*u[:,None]
            rel[:,2]+=.030*np.sin(adv*pi)*u**1.82
            shoot=heel[j]+rel
            fnow[j*10:j*10+10]=shoot
            ids=near[idx[near]==j]
            lnow[ids]=station(shoot,where[ids])
            bnow[j+1]=shoot[-1]
        lnow[stemids]=at(active(z))[:,:3]+orient*rad(z)[:,None]*.82
        if day==182:trunk=raw.copy()
        return trunk,fnow,lnow,bnow
    for d in days:
        A,B,C,D=eval_growth(d)
        growth.append(A);shoots.append(B);foliage.append(C);buds.append(D)
        early.append(dict(day=d,tip_mm=round(float(1000*A[-1].mean(0)[2]),2),
          lower_axis_mm=round(float(1000*norm(np.diff(B[:10],axis=0)).sum()),2),upper_axis_mm=round(float(1000*norm(np.diff(B[10:20],axis=0)).sum()),2)))
    adult=foliage[-1]-rawl
    # The smooth elbows and their petioles move together until the two old
    # twigs retire. The little terminal fan moves to its next spring sockets.
    heel_delta=shoots[-1]-rawf
    leaf_delta=adult.copy();leaf_delta[stemids]=0.
    first_stem=adult-leaf_delta
    transient=[(1,1.),(11,0.),(1144,0.),(1145,1.),(1605,1.),(1691,0.)]
    delta_field(t0,days,growth,[],True)
    delta_field(f,days,shoots,[('soft elbow',heel_delta,None)])
    delta_field(n,days,foliage,[('soft elbow',leaf_delta,None),('unpacked leader',first_stem,transient)])
    delta_field(b,days,buds,[])
    init=np.full(len(rawl),-90.);start=attr(n,'start')
    first=np.array([101.,107.,110.,119.,127.,132.,136.,139.,142.,144.,146.][:len(stemids)])
    init[stemids[3:]]=first[3:]-13.
    init[near]=[96.,102.,108.,126.,132.,138.]
    start[stemids]=first;start[near]=[111.,118.,125.,136.,143.,150.]
    add(n,'start',start);add(n,'leaf station born',init)
    # Delay the paired covers until their node exists. Live blades and
    # both sides of each sheath have the same deformed insertion.
    now=clock(leaf_t,-3280,3264);h=gate(leaf_t,now,4.,'leaf station born',-3018,3037)
    bind(leaf_t,leaf_t.nodes['Live cases'],0,mathn(leaf_t,'MULTIPLY',h,leaf_t.nodes['Seasonal scale'].outputs[0],'Existing buds only',-531,3249))
    fnow=clock(f_t,-1910,-1533)
    top_mask=np.full(len(rawf),-90.);top_mask[10:20]=126.
    add(f,'lateral release',top_mask)
    grow=gate(f_t,fnow,9.,'lateral release',-1652,-1313)
    # Lower shoots lignify gradually. Suppress the bulky old secondary
    # radius in juvenile wood. Curves retain all the original knot sites.
    primary=np.ones(len(rawf));primary[:10]=np.linspace(.72,.55,10);primary[10:20]=np.linspace(.67,.51,10)
    add(f,'fine shoots',primary)
    gn=f_t.nodes
    scale=mathn(f_t,'MULTIPLY',gn['Aging cambium'].outputs[0],att(f_t,'fine shoots',-1403,-1952),'Branch taper',-1101,-1710)
    bind(f_t,gn['Taper'],'Radius',mathn(f_t,'MULTIPLY',grow,scale,'Cohort radius',-670,-1404))
    born_gate=mathn(f_t,'GREATER_THAN',grow,.001,'Not dormant',-848,-1907)
    visible(f_t,gn['Individual shoots'].inputs['Selection'],born_gate,'Current wood only',-384,-1733)
    fil=node(f_t,'GeometryNodeCurveSplineType','Flexible shoots',67,1117,('Curve',gn['Taper'].outputs['Curve']))
    fil.spline_type='CATMULL_ROM'
    fine=node(f_t,'GeometryNodeSetSplineResolution','Supple arcs',337,1117,('Geometry',fil.outputs[0]),('Resolution',3))
    bind(f_t,gn['Cambium'],'Curve',fine.outputs[0])
    gn['Round twig'].inputs['Resolution'].default_value=10
    t=clock(b_t,-3264,2341)
    top_mask=np.full(len(rawb),-90.);top_mask[2]=128.
    add(b,'axillary bud',top_mask)
    h=gate(b_t,t,6.,'axillary bud',-3019,1944)
    inst=next(q for q in b_t.nodes if q.type=='INSTANCE_ON_POINTS')
    scale=inst.inputs['Scale'].links[0].from_socket
    bind(b_t,inst,'Scale',vec(b_t,'SCALE',scale,h,'Growth at a living tip',-203,1169))
    visible(b_t,inst.inputs['Selection'],mathn(b_t,'GREATER_THAN',h,.001,'Formed terminal',-193,1644),'A living tip',149,1675)
    return early
progress={sc.name:first_growth(sc) for sc in (s,p)}
log('Internodes and annual radial growth',progress)

# The next flower begins in the previous growing season. A reproductive
# terminal can carry a cup or stay vegetative. The few sites that hold a
# fruit spend more of their reserve. This is an authored allocation model,
# not a crop prediction. No out-of-phase drops from absent flowers.
def choice(t,following=False):
    seq=[(1,0.),(1144,0.)]
    for y in range(2,26):
        seq.append((calendar(y,1),2.**(2-y)))
        if following:seq.append((calendar(y,139),2.**(2-min(y+1,25))))
    k=channel(t,'Bud record • year',seq,-3152,4812)
    for point in t.animation_data.action.fcurves.find(k.path_from_id('default_value')).keyframe_points:
        point.interpolation='CONSTANT'
    word=att(t,'rest seasons',-3152,4503)
    q=mathn(t,'MULTIPLY',word,k,'Read this year',-2897,4601)
    r=mathn(t,'FLOOR',q,0.,'Remove the past',-2647,4601)
    return mathn(t,'MODULO',r,2.,'Vegetative station',-2412,4601)
def limit(t):
    if t.get('Seed record'):return
    t['Seed record']=True
    mask=choice(t)
    good=mathn(t,'SUBTRACT',1.,mask,'In flower',-2183,4601)
    n=next(o for o in t.nodes if o.type=='INSTANCE_ON_POINTS')
    visible(t,n.inputs['Selection'],good,'Live reproductive site',-1957,4601)
def adjust(t):
    if t.get('Furled record'):return
    t['Furled record']=True
    mask=choice(t,True)
    n=next(o for o in t.nodes if o.type=='INSTANCE_ON_POINTS')
    support=vec(t,'SCALE',(-.752,-.752,-.553),mask,'Pointed instead of plump',-2132,4510)
    q=vec(t,'ADD',(1.,1.,1.),support,'Next bud volume',-1901,4486)
    old=n.inputs['Scale'].links[0].from_socket
    # Some inherited scale cables are scalar sockets. Convert uniformly.
    bind(t,n,'Scale',vec(t,'MULTIPLY' if old.type=='VECTOR' else 'SCALE',q,old,'Vegetative or floral',-1681,4412))
    old=t.nodes['Silvery envelope'].inputs[0].links[0].from_socket
    d=t.nodes['Season • day of year'].outputs[0]
    offset=mathn(t,'SUBTRACT',d,103.,'Leaf tips break later',-2385,4217)
    next_day=mathn(t,'MULTIPLY',offset,mask,'Vegetative timing',-2175,4217)
    bloom=mathn(t,'SUBTRACT',1.,mask,'Floral timing',-2193,3973)
    normal=mathn(t,'MULTIPLY',old,bloom,'Regular bud break',-1994,3961)
    bind(t,t.nodes['Silvery envelope'],0,mathn(t,'ADD',normal,next_day,'Different release dates',-1794,4134))
def encode(mask):
    assert mask.shape[0]==24
    return (mask.astype('i8').T@(2**np.arange(24,dtype='i8'))).astype('f')
def programmes(sc):
    pre='Field / 'if sc==s else 'Profile / ';stem=''if sc==s else 'P / '
    fruit=sc.objects[pre+'Fruit set']; fruit_sites=attr(fruit,'terminal index').astype(int)
    regs=[]
    for j,(fkey,bkey,dkey)in enumerate([(stem+'Flower • before leaves',stem+'Bud • winter casing',stem+'Falling tepals • spring'),
        (pre+'Side flowers',pre+'Spur casings',pre+'Outermost tepals'),
        (pre+'Early cups',pre+'Young tips',pre+'First fallen tepals')]):
        F=sc.objects[fkey];B=sc.objects[bkey];D=sc.objects.get(dkey)
        first=attr(F,'first spring');last=attr(F,'last spring')
        slot=attr(F,'young tip').astype(int)if j==2 else np.arange(len(first))
        tag=ar(F.data.shape_keys.key_blocks[-1].data)
        z=tag[:,2]; height=np.clip(z/max(1.,max(z)),0,1)
        radius=norm(tag[:,:2]); exposure=np.clip(.16+.41*height+.37*radius/max(.2,max(radius)),.14,1.)
        rest=np.zeros((24,len(first)),dtype='?')
        crop=np.ones((24,len(fruit_sites)),dtype='?')
        last_set=np.zeros(len(first))
        reserves=.57+.15*exposure+g.uniform(-.08,.20,len(first))
        for y in range(2,26):
            formed=(first<y-1.)&(last>y-1.)
            # Spatially broad pulses, local exposure and the cost of the
            # previous crop work through individual terminal histories.
            regional=.5+.26*np.sin(tag[:,0]*3.11+tag[:,1]*.96+y*.84)+.24*np.sin(tag[:,2]*2.3-y*1.22)
            light=.70*exposure+.30*regional
            reserves=np.clip(.51*reserves+.179+.293*light+.107*np.sin(y*1.17)+g.uniform(-.14,.14,len(first))-.245*last_set,0,1)
            tired=(reserves<.36+.04*(1-height))&formed
            if y<=6:tired[:]=False
            if j==0 and sc==s:tired[[558,1643]]=False
            rest[y-2]=tired
            if j==0:
                eligible=(attr(fruit,'first spring')<y-1.)&formed[fruit_sites]&~tired[fruit_sites]
                cap=light[fruit_sites]*.16+reserves[fruit_sites]*.49+.19+.13*np.cos(y*2.291)
                draw=g.random(len(fruit_sites))<cap
                if sc==s:draw[fruit_sites==558]=True
                available=eligible&draw
                crop[y-2]=~available
                last_set[fruit_sites]=available.astype(float)
            reserves=np.where(formed&~tired,reserves-.055,np.minimum(1.,reserves+.115))
        # A single station record drives both the late-summer bud and
        # its following flower. The same code gates any associated tepals.
        code=encode(rest);bcode=np.zeros(len(B.data.vertices));bcode[slot]=code
        add(F,'rest seasons',code);add(B,'rest seasons',bcode)
        limit(F.modifiers[0].node_group);adjust((B.modifiers['New wood'] if j==2 else B.modifiers[0]).node_group)
        if D:
            ids=attr(D,'source index').astype(int)
            add(D,'rest seasons',code[ids])
            limit(D.modifiers[0].node_group)
        regs.append(dict(carrier=F.name,stations=len(slot),resting_by_year=rest.sum(axis=1).tolist()))
        if j==0:
            add(fruit,'rest seasons',encode(crop));limit(fruit.modifiers[0].node_group)
            regs[-1]['selected_fruit_count']=(~crop).sum(axis=1).tolist()
            assert not np.any(rest[:,fruit_sites]&~crop)
    return regs
allocation={sc.name:programmes(sc) for sc in (s,p)}
log('Flowering reserves',allocation)

# The two oldest short shoots shed as the canopy takes over. A raised rim
# closes inwards at their original insertion heights. Unlike a static bump
# on the bare bark, it follows the changing annual cross-section.
def pruning_scars(sc):
    pre='Field / 'if sc==s else 'Profile / ';stem=''if sc==s else 'P / '
    tree=sc.objects[stem+'trunk']
    wood=sc.objects[pre+'Feather shoots']
    w=ar(wood.data.shape_keys.key_blocks[0].data)[:20].reshape(2,10,3)
    keys=tree.data.shape_keys
    az=(2*pi/21)*np.arange(21)
    crook=.039*np.sin(az*3.)+.026*np.cos(az*4+.33)+.012*np.sin(az*7+.3)
    faces=[];shades=[];allkeys=[]
    # Two distinct collars, formed on the branch-facing side of the old stem.
    for q in range(2):
        start=q*9*len(az)
        for k in range(8):
            for i in range(len(az)):
                a=start+k*len(az)+i;b=start+k*len(az)+(i+1)%len(az)
                faces.append((a,b,b+len(az),a+len(az)))
                shades.append(0 if k<2 else 1 if k<5 else 2 if k<7 else 3)
        faces.append(tuple(range(start+8*len(az),start+9*len(az))));shades.append(3)
    for age,key in enumerate(keys.key_blocks,2):
        a=ar(key.data).reshape(-1,28,3);mid=a.mean(1);r=norm(a-mid[:,None]).mean(1)
        crv=densepath(np.c_[mid,r]);rings=[]
        for j,z in enumerate([.218,.343]):
            stage=age-[4.78,5.47][j]
            shoe=fit(crv,z);C=shoe[:3];R=shoe[3]
            shaft=normalized(fit(crv,z+.001)[:3]-fit(crv,z-.001)[:3])
            outward=normalized(w[j,3]-w[j,0]);n=normalized(outward-np.dot(outward,shaft)*shaft)
            across=normalized(np.cross(shaft,n))
            seal=smooth((stage-.2)/3.61)
            show=smooth((stage+1.18)/1.01)*(1.-smooth((stage-3.)/2.48))
            width=(.0067+.0023*smooth((stage+.7)/2.2))*show
            if show<.001:width=0.
            P=C+n*(.97*R)*show
            levels=[(1.56,-.96),(1.34,-.18),(1.15,.14),(.96,.32),(.82,.38),(.65*(1-.93*seal),.25),(.49*(1-.95*seal),.18),(.32*(1-.95*seal),.093),(.135*(1.-.9*seal),.063)]
            for k,(rho,height) in enumerate(levels):
                u=np.cos(az)*rho*(1.+crook);v=1.22*np.sin(az)*rho*(1.+crook)
                y=height-.27*u*u+.02*np.cos(az*5.-k*.44)+.094*v
                rings.extend(P+width*(u[:,None]*across+v[:,None]*shaft+y[:,None]*n))
        allkeys.append(np.array(rings))
    me=bpy.data.meshes.new(pre+'Callus at the first two lateral sites')
    me.from_pydata(allkeys[-1].tolist(),[],faces);me.update()
    for m in [bpy.data.materials['Bark • silver umber'],lip,lip_inside,seal_centre]:me.materials.append(m)
    for f,k in zip(me.polygons,shades):f.material_index=k;f.use_smooth=True
    o=bpy.data.objects.new(pre+'Healing • early wood',me);tree.users_collection[0].objects.link(o)
    o.parent=tree.parent
    for block,data in zip(keys.key_blocks,allkeys):
        k=o.shape_key_add(name=block.name,from_mix=False);k.interpolation='KEY_LINEAR';put(k.data,data)
    me.shape_keys.use_relative=False;me.shape_keys.animation_data_create().action=keys.animation_data.action
    o.modifiers.new('Wind on the collar','NODES').node_group=bpy.data.node_groups['Wind • through the crown']
    o['Accepted insertion heights (m)']=[.218,.343]
    return o
lip=mat('Secondary bark • roll',(.152,.083,.038),.718,.08)
lip_inside=mat('Lateral scar • closing lip',(.226,.154,.089),.836,.11)
seal_centre=mat('Lateral scar • old centre',(.074,.044,.021),.908)
for sc in [s,p]:pruning_scars(sc)
# The leaf is widest towards the tip; its lower face is paler and less
# reflective. Preserve the original leaf meshes, vein attachments and keys.
def foliage_finish():
    for o in bpy.data.objects:
        if not (o.name.startswith('Blade ')and o.data.shape_keys):continue
        i=int(o.name.split()[1])
        for k,shape in enumerate(o.data.shape_keys.key_blocks):
            q=ar(shape.data)
            u=np.clip((q[:,0]-.0265)/.154,0.,1.)
            row=q[:91].reshape(13,7,3)[:,3]
            mid=np.interp(u,np.linspace(0,1,13),row[:,1])
            x=q[:,1]-mid
            w=smooth(u/.3)
            taper=1.+(.113+.042*np.sin(i*1.954))*np.sin(pi*(u-.136)*1.52)-.17*(1-w)-.086*smooth((u-.86)/.117)
            q[:,1]+=x*(taper-1.)*smooth(u/.175)
            q[:,2]+=x*(.11*np.sin(pi*u)+.18*np.sin(2.35*pi*u+i*2.044))*w
            q[:,2]+=(.0045*np.cos(2.96*i)-.0068)*smooth((u-.631)/.37)
            q[:,1]+=.0031*np.cos(1.23*i)*u*u
            put(shape.data,q)
            if k==0:put(o.data.vertices,q)
        o.data.update()
        if not any(m.type=='SUBSURF'for m in o.modifiers):
            m=o.modifiers.new('Natural rim','SUBSURF');m.levels=1;m.render_levels=1
    for m in bpy.data.materials:
        if not m.name.startswith('Blade '):continue
        t=m.node_tree;bs=t.nodes.get('Principled BSDF')
        if not bs:continue
        a=node(t,'ShaderNodeNewGeometry','Lower side',166,2221).outputs['Backfacing']
        base=bs.inputs['Base Color'].links[0].from_socket
        low=mix(t,a,base,(1.12,1.078,1.188,1.),'Cool reverse',511,2116,'MULTIPLY')
        fleck=t.nodes['Fine venation'].outputs['Network']
        haze=mathn(t,'MULTIPLY',a,.11,'Soft down',297,1869)
        tint(m,mix(t,haze,low,(.209,.248,.129,1.),'Pale reverse',867,2205),True)
        surface=mathn(t,'MULTIPLY',fleck,.061,'Fine fibres',180,1579)
        bind(t,bs,'Roughness',mathn(t,'ADD',mathn(t,'ADD',.422,haze,'Waxy face',780,1748),surface,'Rougher underneath',1024,1818))
    for m in [bpy.data.materials['Bark • silver umber'],bpy.data.materials['Bark • cinnamon shoot'],lip,lip_inside,seal_centre]:
        t=m.node_tree;bs=t.nodes['Principled BSDF']
        base=bs.inputs[0].links[0].from_socket if bs.inputs[0].links else bs.inputs[0].default_value[:]
        co=node(t,'ShaderNodeTexCoord','Cambial grain',-1938,3782).outputs['Object']
        lines=vec(t,'MULTIPLY',co,(1.22,.87,.32),'Long grain',-1719,3801)
        sap=noise(t,lines,106.,4.,'Pore streaks',-1451,3882)
        fibre=noise(t,co,1187.,2.62,'Fine relief',-1454,3566)
        stain=ramp(t,sap,.278,.742,0.,1.,'Weathered bark',-1161,3815)
        col=mix(t,stain,(.448,.513,.472,1.),(1.393,1.481,1.371,1.),'Colour flecks',-897,3732)
        multi=mix(t,.56,base,col,'Streaking',-612,3852,'MULTIPLY')
        tint(m,multi)
        relief(bs,sap,.54,.00079,'Fine periderm')
        relief(bs,fibre,.35,.00023,'Bark pores')
foliage_finish()
# Viewfinders. These lenses are stationary in orchard coordinates, not
# changes in botanical scale. Follow the tip from one summer to the next.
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
fixed('Whorl • from a single terminal',(-.016,-.051,.306),(.913,-1.,.083),.506,21.,101.)
fixed('Sap • nodes and bark',(-.032,-.033,.298),(.749,-1.,.205),.22,27.,107.)
fixed('Spur • the second lateral',(-.029,-.063,.356),(.643,-1.,.149),.134,39.,93.)
fixed('Tip • resting bud',(-.032,-.034,.270),(.894,-1.,.035),.087,62.,91.)
fixed('Lower spur • narrow',(-.050,-.023,.247),(.16,-1.,.083),.183,37.,101.)
fixed('Ledger • first four summers',(-.048,-.09,.803),(.514,-1.,.113),2.115,9.,97.)
fixed('Threshold • the fifth year',(-.105,-.171,1.28),(.326,-1.,.037),3.71,6.,98.)
fixed('Autumn • first winter',(-.047,-.031,.076),(.21,-.47,1.),.561,35.,117.)
fixed('First light • low portrait',(-.023,-.027,.254),(.841,-1.,.124),.665,17.,94.)
record=dict(base=REF,raw_source_sha256=CHECK,scope='First flush in both poses. Tip is the centre of the top authoring ring before wind, not the leaf silhouette. Bloom allotment is a designed seasonal model, not observed weather or a calibrated biological forecast.',sampled_growth=progress,terminal_history=allocation)
(OUT/'shoots.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
for sc in (s,p):
    sc['Edition']='Budbreak • Magnolia / 01'
    sc['Previous native SHA256']=CHECK;sc['Git source']=REF
    sc['New tissue']='The lower shoot overwinters. A new lateral emerges after the leader passes its socket. Flowering decisions are carried from the previous summer.'
    for name,day in [('Dormant leader',78),('Breaking bud',107),('Growing leader',118),('New lateral',134),('Expanding blades',149),('Finished extension',166),('Late cambium',182),('Old amber',303)]:
        sc.timeline_markers.new(name,frame=calendar(2,day))
    sc.frame_set(485)
tx=bpy.data.texts.new('The shoot ledger');tx.write(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
read=bpy.data.texts['00  READ ME'];prior=read.as_string();read.clear()
read.write("""MAGNOLIA × SOULANGEANA    /    BUDBREAK
01   First light • low portrait is a fixed-lens walk through the first year.
     1222 overwintered shoot, 1251 buds break, 1278 new lateral, 1326 summer.
     Compare 1251–1326 from the Whorl lens or Spur camera for detail.
     Ledger holds the same focal length through summer of year 4.
04   The trained form shares the two kinds of growth. Mirror stays fixed.

First Light's raw stem positions are retained. New internodal development
and lagging secondary growth are native editable geometry modifiers.
The shoot ledger records branch growth and terminal rest by year.
____________________________________________________________________
"""+prior)
bpy.context.window.scene=s
log('Saving')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Budbreak.blend'),compress=True)
log('Done')
