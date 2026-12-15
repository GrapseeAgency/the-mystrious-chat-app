"""Soften the living end of the existing embryo axis; sample its tip live."""
import math
from first_green_utils import *
from growth import vis
NS='The Living Tip | '
def sm(a,t0,t1,l0,l1,g,name,x,y):return ramp(g,a,t0,t1,l0,l1,name,x,y)
def m(g,a,b,t,x,y):return op(g,'MULTIPLY',a,b,t,x,y)
def plus(g,a,b,t,x,y):return op(g,'ADD',a,b,t,x,y)
def sample(g,geo,ix,p,name,x,y):
    k=new(g,'GeometryNodeSampleIndex',name,x,y);k.data_type='FLOAT_VECTOR';k.domain='POINT'
    attach(g,k,'Geometry',geo);attach(g,k,'Index',ix);attach(g,k,'Value',p)
    return k.outputs[0]
def center(g,geo,ix,p,label,x,y):
    v=[sample(g,geo,ix if j==0 else plus(g,ix,j,label+' offset '+str(j),x-149,y-j*32),p,label+' quadrant '+str(j),x,y-j*90)for j in (0,4,8,12)]
    a=vec(g,'ADD',v[0],v[1],label+' first two',x+210,y)
    b=vec(g,'ADD',v[2],v[3],label+' second two',x+210,y-180)
    return vec(g,'SCALE',vec(g,'ADD',a,b,label+' total',x+398,y),.25,label+' ring seat',x+590,y)
def build(origin,coll,axis):
    shaft=D.objects[axis];r=len(shaft.data.vertices)//16
    assert r==9
    g,i,o=group(NS+'Taper on the last live section only',[('Signed shaft','Geometry')],[('Living end','Geometry')],-1450,875);g.is_modifier=True
    geo=i.outputs[0]
    P=new(g,'GeometryNodeInputPosition','Actual shaped cortex position',-1530,825).outputs[0]
    idx=new(g,'GeometryNodeInputIndex','The existing ring order',-1660,270).outputs[0]
    num=op(g,'FLOOR',op(g,'DIVIDE',idx,16.,'Sixteen old vertices per ring',-1459,270),None,'Original ring number',-1270,270)
    ix=m(g,num,16.,'Original ring offset',-1075,270)
    C=center(g,geo,ix,P,'Real cross section',-888,810)
    t=new(g,'GeometryNodeInputSceneTime','Native emergence calendar',-1150,-455).outputs['Frame']
    age=sm(t,31.,43.,0.,1.,g,'Tender tip forms',-930,-405)
    out=sm(t,81.,94.,1.,0.,g,'Main shaft hands off to its older crown',-933,-655)
    amt=m(g,age,out,'Only on the early growing point',-720,-460)
    u=op(g,'DIVIDE',num,float(r-1),'Along the original shaft',-1060,80)
    a=sm(u,.768,1.,0.,.73,g,'Softly round only the free end',-863,70)
    fac=m(g,amt,a,'Very end of the axis',-510,-408)
    delta=vec(g,'SCALE',vec(g,'SUBTRACT',C,P,'Towards the current ring centre',-128,800),fac,'No drift of the node',99,802)
    setp=new(g,'GeometryNodeSetPosition','Alive instead of a flat nursery end',319,800);attach(g,setp,'Geometry',geo);attach(g,setp,'Offset',delta);attach(g,o,0,setp.outputs[0])
    k=shaft.modifiers.new(NS+'Terminal tissue tapers','NODES');k.node_group=g
    # A short pointed dome samples the actual wind-deformed, tapered stem
    # and sits in it. The dome does not introduce a new blade or branch.
    material=D.materials.new(NS+'Green tip with red tender margins');material.use_nodes=True
    n=material.node_tree;s=n.nodes['Principled BSDF']
    tex=new(n,'ShaderNodeTexCoord','Fine wet skin',-724,225).outputs['Object']
    noise=new(n,'ShaderNodeTexNoise','A little variation at the meristem',-513,220);attach(n,noise,'Vector',tex);noise.inputs['Scale'].default_value=369.;noise.inputs['Detail'].default_value=2.3
    par=paint(n,'lt_apex',-745,-85)
    spl=new(n,'ShaderNodeSeparateXYZ','Along the growing tip',-536,-104);attach(n,spl,0,par.outputs['Vector'])
    root=blend(n,noise.outputs['Fac'],(.119,.088,.022,1.),(.265,.170,.059,1.),'Cinnamon to olive at base',-331,238)
    limb=blend(n,noise.outputs['Fac'],(.135,.203,.033,1.),(.294,.336,.099,1.),'Soft gloss on the live face',-329,20)
    col=blend(n,spl.outputs['Z'],root,limb,'The new end is lighter',-124,240)
    attach(n,s,0,col);s.inputs['Roughness'].default_value=.48
    if s.inputs.get('Subsurface Weight'):s.inputs['Subsurface Weight'].default_value=.10
    uv=[];tmp=[];faces=[];K=12;R=9
    for j in range(R):
        u=j/(R-1)
        for q in range(K):
            t0=q*math.tau/K
            uv.append((math.cos(t0),math.sin(t0),u))
            tmp.append((.001*math.cos(t0),.001*math.sin(t0),.006*u))
            if j:
                a0=j*K+q;b0=j*K+(q+1)%K
                faces.append((a0-K,b0-K,b0,a0))
    faces.extend((tuple(reversed(range(K))),tuple(range((R-1)*K,R*K))))
    cap=obj(coll,NS+'Actual plumule above the early shoot',tmp,faces,[material]);stamp(cap,'lt_apex',uv)
    gg,a,b=group(NS+'Apical skin on the true terminal rings',[('Apical sheet','Geometry')],[('Apical sheet','Geometry')],-1740,1320);gg.is_modifier=True
    info=new(gg,'GeometryNodeObjectInfo','Use the already shaped native stem',-2010,810);info.transform_space='RELATIVE'
    attach(gg,info,'Object',shaft)
    base=info.outputs['Geometry'];p0=new(gg,'GeometryNodeInputPosition','Native wind-shaped ring points',-2000,520).outputs[0]
    T=center(gg,base,16*(r-1),p0,'The moving tip',-1610,805)
    B=center(gg,base,16*(r-2),p0,'The preceding live section',-1620,240)
    axis0=vec(gg,'NORMALIZE',vec(gg,'SUBTRACT',T,B,'The present direction of growth',-810,560),None,'Tangent',-610,560)
    side=vec(gg,'NORMALIZE',vec(gg,'CROSS_PRODUCT',axis0,(0.,1.,0.),'Across the tip',-416,570),None,'First surface direction',-209,573)
    other=vec(gg,'CROSS_PRODUCT',axis0,side,'Second surface direction',-2,570)
    on=sample(gg,base,16*(r-1),p0,'Radius from the actual cortex',-1489,-295)
    n0=new(gg,'ShaderNodeVectorMath','Live radius',-400,-251);n0.operation='DISTANCE';attach(gg,n0,0,on);attach(gg,n0,1,T)
    tip=attr(gg,'lt_apex','FLOAT_VECTOR',-1675,-540)
    C1=new(gg,'ShaderNodeSeparateXYZ','Across and along the tiny plumule',-1476,-522);attach(gg,C1,0,tip)
    U,VV,W=C1.outputs
    time=new(gg,'GeometryNodeInputSceneTime','Same origin frame as the shaft',-1860,-831).outputs['Frame']
    age=sm(time,29.,52.,0.,1.,gg,'Length from the hooked seedling to the first pair',-1610,-839)
    life=sm(time,80.,90.,1.,0.,gg,'The next piece of actual wood takes over',-1626,-1080)
    h=plus(gg,.0025,m(gg,age,.0062,'Tender extension',-1370,-852),'Small native extension in metres',-1188,-850)
    h=m(gg,h,life,'Naturally tapers away at the joint',-993,-848)
    z=op(gg,'SUBTRACT',m(gg,h,W,'Along the growth',-778,-849),.00030,'Overlap the live rim rather than hovering',-588,-850)
    q=op(gg,'POWER',W,1.35,'The round shoulders quicken towards the tip',-1190,-563)
    k0=op(gg,'MAXIMUM',op(gg,'SUBTRACT',1.,q,'A pointed dome',-1002,-562),.00011,'A closed tip',-806,-566)
    area=op(gg,'SQRT',k0,None,'Rounded tapered tissue',-616,-565)
    rad=m(gg,area,m(gg,n0.outputs['Value'],life,'Diameter follows the active shaft',-400,-366),'Smooth rounded cap',-226,-366)
    dx=m(gg,U,rad,'Longitude of the live dome',-14,-269)
    dy=m(gg,VV,m(gg,rad,.91,'An organic oval rather than a rod',-8,-490),'Around the tip',188,-488)
    V1=vec(gg,'SCALE',side,dx,'First skin axis',379,555)
    V2=vec(gg,'SCALE',other,dy,'Second skin axis',379,339)
    V3=vec(gg,'SCALE',axis0,z,'Up the active tip',379,105)
    K0=vec(gg,'ADD',V1,V2,'A thin envelope over the centre',595,515)
    K1=vec(gg,'ADD',V3,T,'Always seated on the same live cortex',597,220)
    X=vec(gg,'ADD',K0,K1,'Visible surface of the plumule',825,425)
    S0=new(gg,'GeometryNodeSetPosition','Grow directly on that tissue',1033,750);attach(gg,S0,'Geometry',a.outputs[0]);attach(gg,S0,'Position',X)
    attach(gg,b,0,S0.outputs[0]);b.location=(1240,748)
    mod=cap.modifiers.new(NS+'Live terminal attachment','NODES');mod.node_group=gg
    vis(cap,29,89)
    return dict(shaft=shaft.name,apex=cap.name,shaft_rings=r,air_preserved=True,apex_time=[29,89],tip_taper_zero_by=94,coverage='Primary exposed end before the inherited higher stem segments become visible.')
