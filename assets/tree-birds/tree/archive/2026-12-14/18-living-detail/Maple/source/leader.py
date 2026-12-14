"""First Green: real new wood appended to the outer rings of Windrows."""
from first_green_utils import *
from math import sin,cos,pi
from mathutils import Quaternion as Q,Matrix
import random,json
Z=V((0,0,1));Y=V((0,1,0));X=V((1,0,0))
def youngwood():
    m=D.materials.new('First green | bark over green wood');m.use_nodes=True
    m.diffuse_color=(.225,.083,.03,1)
    g=m.node_tree; p=g.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.512
    ring=paint(g,'fg_rind',-2410,90).outputs['Vector']
    scaled=vec(g,'MULTIPLY',ring,(3.5,3.5,28.),'Early lines on the green internode',-2150,80)
    n=new(g,'ShaderNodeTexNoise','Red beneath the light',-1850,230);attach(g,n,0,scaled)
    for k,t in [('Scale',1.47),('Detail',4.2),('Roughness',.61),('Distortion',.18)]:attach(g,n,k,t)
    q=vec(g,'MULTIPLY',ring,(2.52,2.52,215.),'Crosswise marks',-2150,-270)
    wax=new(g,'ShaderNodeTexNoise','A pale lenticel',-1840,-300);attach(g,wax,0,q)
    for k,t in [('Scale',3.03),('Detail',2.25),('Roughness',.51)]:attach(g,wax,k,t)
    dark=ramp(g,n.outputs[0],.298,.653,0.,1.,'Broken red skin',-1450,320)
    days=paint(g,'fg_days',-1780,-770).outputs['Fac']
    pith=ramp(g,days,4.,47.,0.,1.,'The first hardening',-1440,-610)
    bud=blend(g,dark,(.039,.034,.006,1.),(.274,.052,.018,1.),'The first red shoot',-1180,405)
    kar=blend(g,dark,(.023,.057,.018,1.),(.176,.239,.035,1.),'An older stem',-1180,90)
    coat=blend(g,pith,bud,kar,'Last traces of red',-837,310)
    freckle=ramp(g,wax.outputs[0],.681,.768,.0,.93,'Fine pale pores',-1150,-233)
    skin=blend(g,freckle,coat,(.437,.268,.105,1.),'Little pores in the bark',-552,251)
    joint=paint(g,'fg_ring',-790,-633).outputs['Fac']
    cuff=blend(g,joint,skin,(.165,.023,.009,1.),'Collar of the new pair',-271,251)
    attach(g,p,0,cuff)
    bump=new(g,'ShaderNodeBump','Cuticle',-336,-228)
    for k,t in [('Strength',.23),('Distance',.00012),('Height',wax.outputs[0])]:attach(g,bump,k,t)
    attach(g,p,'Normal',bump.outputs['Normal'])
    return m

def extension():
    g,a,b=group('First green | the next internode',[('Before lattice','Geometry')],[('Lengthening','Geometry')],-3020,1753)
    base=attr(g,'fg_base','FLOAT_VECTOR',-3020,960)
    centre=attr(g,'fg_axis','FLOAT_VECTOR',-3020,680)
    local=attr(g,'fg_time','FLOAT_VECTOR',-3020,84)
    axis=new(g,'ShaderNodeSeparateXYZ','Start, duration, distance along',-2760,80);attach(g,axis,0,local)
    start,duration,progress=list(axis.outputs)
    t=new(g,'GeometryNodeInputSceneTime','The last spring',-2650,362).outputs['Frame']
    days=op(g,'SUBTRACT',t,start,'Time here on the shoot',-2320,320)
    rise=ramp(g,days,0.,duration,0.,1.,'Internode extends',-2090,450)
    notyet=op(g,'SUBTRACT',1.,rise,'What is left to extend',-1770,553)
    below=op(g,'SUBTRACT',1.,progress,'Basal advantage',-2009,-26)
    ahead=op(g,'MULTIPLY',below,notyet,'Proximal rings extend first',-1540,460)
    gain=op(g,'MULTIPLY',ahead,.63,'Earlier at the foot',-1310,431)
    factor=op(g,'MULTIPLY',rise,op(g,'ADD',1.,gain,'Gain here',-1100,413),'Extension',-888,480)
    length=vec(g,'SUBTRACT',centre,base,'The length and turn of this shoot',-1950,1140)
    branch=vec(g,'SCALE',length,factor,'Reach along the axis',-545,929)
    here=vec(g,'ADD',base,branch,'A living centreline',-322,1041)
    late=op(g,'MULTIPLY',duration,progress,'Aging from below',-2290,-418)
    settled=op(g,'MULTIPLY',late,.65,'Hardening starts later in the tips',-2010,-390)
    season=op(g,'SUBTRACT',days,settled,'Time past green',-1787,-411)
    harden=ramp(g,season,3.,81.,.48,1.,'Gradual thickening',-1543,-300)
    swelling=ramp(g,rise,0.,.189,.0,1.,'Rising out of bud',-1300,-131)
    width=op(g,'MULTIPLY',harden,swelling,'Local diameter',-1000,-250)
    pos=new(g,'GeometryNodeInputPosition','The rest surface',-1980,1590).outputs[0]
    ray=vec(g,'SUBTRACT',pos,centre,'A radial vector in its own ring',-1420,1380)
    rind=vec(g,'SCALE',ray,width,'Changing cross section',-201,648)
    old=vec(g,'ADD',here,rind,'Wood and leaf sockets stay together',72,1010)
    move=new(g,'GeometryNodeSetPosition','Growth precedes wind',438,1600)
    attach(g,move,0,a.outputs[0]);attach(g,move,'Position',old)
    age=new(g,'GeometryNodeStoreNamedAttribute','Stain at this date',914,1550);age.data_type='FLOAT';age.domain='POINT'
    for k,v in [(0,move.outputs[0]),('Name','fg_days'),('Value',season)]:attach(g,age,k,v)
    attach(g,b,0,age.outputs[0]);return g

def ring_positions(ob):
    p=raw(ob).astype(float)
    for k in ob.data.shape_keys.key_blocks[1:]:
        if k.mute or not k.value:continue
        p+=k.value*(raw(ob,k.name)-raw(ob,k.relative_key.name))
    return p

def support(parent,gain):
    k=parent.shape_key_add(name='First green | the foot thickens',from_mix=False)
    k.data.foreach_set('co',np.asarray(raw(parent)+gain,'f').ravel())
    keys(k,'value',[(1,0.),(2652,0.),(2668,.056),(2700,.513),(2746,.931),(2772,1.)])
def new_shoots(s):
    s.frame_set(2693);parent=D.objects['Acer | annual wood 4']
    src=D.objects['Acer | cohort stations 4'];mat=youngwood()
    record=ring_positions(parent)
    gain=np.zeros_like(record)
    ids=read(parent,'shoot_id');starts=[]
    cuts=np.r_[0,np.flatnonzero(ids[1:]!=ids[:-1])+1,len(ids)]
    rng=random.Random(18538);U=rng.uniform
    # Compare distal ring temperatures by exposure, favour shoots near
    # the upper edge, then impose real clearance between growth centres.
    for l,r in zip(cuts,cuts[1:]):
        body=record[l:r].reshape(-1,8,3)
        pts=body.mean(1)
        rr=np.linalg.norm(body-pts[:,None],axis=-1).mean(1)
        tip=V(pts[-1]);v=V(pts[-1]-pts[-2]).normalized()
        reach=tip.xy.length
        if tip.z<1.14 or v.length<.91 or v.z<-.75:continue
        rank=tip.z*.81+reach*.89+v.z*.34+U(0.,.93)
        starts.append((rank,int(ids[l]),int(r-8),tip,v,float(rr[-1]),pts,rr))
    starts.sort(key=lambda a:-a[0])
    folder=D.collections.new('22 | First green · extension and return')
    s.collection.children.link(folder)
    wood=[];faces=[];leaves=[];fx=[];samples=[];line=[];ribs=[];score=[];S=[];B=[];occupied=[]
    sockets=[3,6,10,14];steps=np.array([0.,.037,.114,.172,.206,.302,.413,.447,.518,.625,.697,.735,.81,.931,1.])
    sidecount=8;number=216
    def populate(source_id,source_vert,origin,d,width,span,heading,birth,duration,leader):
        j=len(samples)
        side=Z.cross(d)
        if side.length<.02:side=X.cross(d)
        side.normalize()
        sway=U(-.08,.08);left=U(-.11,.11);hook=U(-.14,.18);turn=U(-.44,.44);angle=U(-1.41,1.43)
        pa=[];ring0=len(wood)
        for k,u in enumerate(steps):
            u=float(u)
            lean=Z*(.149*u*u+hook*(u**2.9))+side*(u*u*left+sway*sin(4.4*u)*u+.015*sin(10.*u)*u)
            p=origin+span*(d*(u-.54*u*u)+heading*(.54*u*u)+lean)
            pa.append(p)
        for k,u in enumerate(steps):
            u=float(u);p=pa[k];v=(pa[min(len(steps)-1,k+1)]-pa[max(k-1,0)]).normalized()
            side=(side-v*side.dot(v)).normalized()
            opp=v.cross(side);a0=1. if k in sockets else .0
            R=width*(1.-.65*u+.071*sin(u*pi))*(1.+.213*a0)
            i0=len(wood)
            for l in range(sidecount):
                th=2*pi*l/sidecount+.025*sin(9*u)+turn*u
                v1=side*cos(th)+opp*sin(th)
                wood.append(p+v1*R*(1.+.044*cos(th*3+u*10)))
                S.append((origin[:],p[:],(birth,duration,u)))
                line.append(j);ribs.append((cos(th),sin(th),span*u));score.append(a0*.565)
                if k:
                    x=i0+l;y=i0+(l+1)%sidecount;faces.append((x-sidecount,y-sidecount,y,x))
            if k==0:faces.append(tuple(reversed(range(i0,i0+sidecount))))
            if k==len(steps)-1:faces.append(tuple(range(i0,i0+sidecount)))
            if k not in sockets:continue
            phi=angle+1.57*sockets.index(k)+U(-.16,.16)
            q=side*cos(phi)+opp*sin(phi)
            tau=birth+duration*(.147+.362*u)+U(-.62,1.4)
            c=U(.040,.061)*(.96-.15*u)
            for mate in (-1,1):
                h=q*mate;f=h+.34*v;f.z=0
                if f.length<.001:f=Y.copy()
                f=Q(Z,U(-.19,.19))@f.normalized()
                rot=Matrix((f.cross(Z),f,Z)).transposed().to_quaternion()@Q(X,U(.01,.59)+h.z*.23)@Q(Y,U(-.23,.23))
                bud=(v*.65+h*.75).normalized()
                tip=V((p.x+U(-.30,.45),p.y+U(-.32,.24),U(.008,.025)))
                onset=tau+U(-.48,.48)
                leaves.append(p);B.append((origin[:],p[:],(birth,duration,u)))
                fx.append(dict(first_flush=onset-1800.,last_flush=1028.5,bud_break=onset-2649.,abscission=U(138.,155.),
                    float_days=U(6.,11.),rest_facing=rot.to_euler()[:],sway=U(-pi,pi),amplitude=U(.025,.095),
                    ground_facing=(U(-.14,.14),U(-.08,.08),U(-pi,pi)),landing_delta=(tip-p)[:],landing_point_m=tip[:],
                    retention=U(14.,27.),chord_m=c*U(.86,1.16),variant=rng.randrange(19),bud_birth=tau-1804.,
                    bud_mask=1.,bud_facing=bud.to_track_quat('Z','Y').to_euler()[:],shoot_id=500000+j,
                    wr_touch=tip[:],wr_slide=(.0,.0,.0),wr_shelter=.45,wr_age_limit=34.,fg_socket=k))
        samples.append(dict(line=j,base=source_vert,source_shoot=source_id,first_vertex=ring0,
            start=round(birth,4),duration=round(duration,4),on_leader=bool(leader),span=round(span,5),
            tip=[round(x,6)for x in pa[-1]],base_mm=round(width*2000,5)))
    for rank,axis,edge,tip,v,rad,points,rr in starts:
        if len(samples)>=number:break
        if min(((a-tip).length for a in occupied),default=1.)<.156:continue
        outward=V((tip.x,tip.y,0)).normalized()
        heading=Q(Z,U(-.72,.72))@outward
        aim=(v*.55+heading*.46+Z*U(.23,.96)).normalized()
        span=U(.153,.345)*(.897+.16*max(.0,v.z))
        if tip.z>4.14:span*=.61
        if rad<.000283:continue
        width=min(.0023,.941*rad+U(.00028,.00044))
        start=U(2651.8,2666.8);dur=U(31.,57.)
        if (tip+span*aim).z>4.64:continue
        occupied.append(tip)
        old=record[edge+8-8*len(points):edge+8].reshape(-1,8,3)
        axis_dir=old-points[:,None,:]
        z=np.linspace(0.,1.,len(points))[:,None,None]
        added=np.sin(z*pi/2.)*(.00029+.00024*z)
        effect=added*axis_dir/np.maximum(1e-8,np.linalg.norm(axis_dir,axis=2)[:,:,None])
        gain[edge+8-8*len(points):edge+8]=effect.reshape(-1,3)
        populate(axis,edge,tip,v,width,span,aim,start,dur,True)
        if rng.random()<.396 and len(samples)<number and len(points)>5:
            kick=Q(Z,rng.choice([-1,1])*U(.99,1.61))@outward
            q=(kick+.37*Z+.51*v).normalized()
            r=V(points[-4]);d=(v*.14+q).normalized()
            populate(axis,edge-24,r,d,min(.00147,.69*float(rr[-4])),span*.708,(q+.21*Z).normalized(),start+U(4.,16.),dur*.86,False)
    print('CANDIDATES',len(starts),'PARENT LINKS',len(occupied),'NEW SHOOTS',len(samples),flush=True)
    assert len(samples)==216
    support(parent,gain)
    stem=obj(folder,'First green | extending wood',wood,faces,[mat])
    field=obj(folder,'First green | four pairs to a shoot',leaves,[],[])
    grow=extension()
    for o,rows in ((stem,S),(field,B)):
        for name,col in zip(('fg_base','fg_axis','fg_time'),zip(*rows)):stamp(o,name,col)
        o.modifiers.new('Before the wind','NODES').node_group=grow
        wind=o.modifiers.new('Breeze | shared branch space','LATTICE');wind.object=parent.modifiers[0].object
        active(o,2651)
    for name,data in [('fg_line',line),('fg_rind',ribs),('fg_ring',score)]:stamp(stem,name,data)
    for key in fx[0]:stamp(field,key,[x[key]for x in fx])
    field.modifiers.new('Growth · stations and cohorts','NODES').node_group=src.modifiers[-1].node_group
    s['fg_shoot_count']=len(samples);s['fg_tip_leaves']=len(leaves);s['fg_anchors']=len(occupied)
    ledger=dict(points=samples,ring_count=len(steps),width=8,sockets=sockets,source=parent.name,stem=stem.name,station=field.name)
    D.texts.new('First green | new wood ledger').from_string(json.dumps(ledger))
    return ledger
