"""Let the little pocket close into the signed clearing without an environment cut."""
import math,random
from first_green_utils import *
NS='Still Under the Sky | '
def unhide_at(o,frame=159):
    # The copy—not the signed main scene—gets a continuous view.
    if o.animation_data:o.animation_data_clear()
    for k in ('hide_render','hide_viewport'):
        setattr(o,k,False);o.keyframe_insert(data_path=k,frame=1)
        if frame is not None:
            o.keyframe_insert(data_path=k,frame=frame)
            setattr(o,k,True);o.keyframe_insert(data_path=k,frame=frame+1)
def signed_bank():
    g,i,f=group(NS+'A pocket opens inside the signed meadow',[('Existing grass','Geometry')],[('Existing grass nearby','Geometry')],-1220,700)
    g.is_modifier=True
    pos=new(g,'GeometryNodeInputPosition','Grass at its signed position',-1320,80).outputs[0]
    z0=new(g,'ShaderNodeSeparateXYZ','Below the seedbed or above it',-1140,85);attach(g,z0,0,pos)
    x,y,z=z0.outputs
    flat=combo(g,(x,y,0),'Distance around the seed, not height',-935,76)
    r=new(g,'ShaderNodeVectorMath','Radial distance',-751,81);r.operation='LENGTH';attach(g,r,0,flat)
    tex=new(g,'ShaderNodeTexNoise','Uneven edge in the moss',-752,-166);attach(g,tex,'Vector',flat);tex.inputs['Scale'].default_value=32.;tex.inputs['Detail'].default_value=2.4
    n=op(g,'MULTIPLY_ADD',tex.outputs['Fac'],.062,'Not a circular hole',-549,-156)
    # MULTIPLY_ADD's third socket is the negative mean of the edge noise.
    g.nodes['Not a circular hole'].inputs[2].default_value=-.031
    r0=op(g,'ADD',r.outputs['Value'],n,'Creases in the edge of the pocket',-360,63)
    t=new(g,'GeometryNodeInputSceneTime','Native origin frames',-1270,-415).outputs['Frame']
    v=ramp(g,t,93.,156.,.295,-.093,'The ground and meadow meet over time',-1060,-390)
    d=op(g,'SUBTRACT',r0,v,'In the opening or in the grass',-170,18)
    fade=ramp(g,d,-.007,.072,0.,1.,'Soft margin; no clipped blades',18,-12)
    depth=op(g,'SUBTRACT',-.023,z,'Below the local litter bed',19,-200)
    dz=op(g,'MULTIPLY',depth,op(g,'SUBTRACT',1.,fade,'Keep the actual clearing in view',211,-80),'Sink or return the existing grass',401,-156)
    move=combo(g,(0.,0.,dz),'Follow the pocket vertically',595,-156)
    setp=new(g,'GeometryNodeSetPosition','The same clearing, not a background swap',786,430)
    attach(g,setp,'Geometry',i.outputs[0]);attach(g,setp,'Offset',move);attach(g,f,0,setp.outputs[0]);f.location=(986,430)
    return g
def near_cover():
    g,i,f=group(NS+'The litter bed meets the surrounding bank',[('Close seedbed','Geometry')],[('Close seedbed','Geometry')],-970,350);g.is_modifier=True
    t=new(g,'GeometryNodeInputSceneTime','Native origin frames',-1120,45).outputs['Frame']
    z=ramp(g,t,119.,149.,0.,-.061,'The close soil slips beneath the restored meadow',-908,-27)
    pt=combo(g,(0.,0.,z),'A short downward overlap',-708,-12)
    s=new(g,'GeometryNodeSetPosition','No visibility jump at the overlap',-505,280)
    attach(g,s,'Geometry',i.outputs[0]);attach(g,s,'Offset',pt);attach(g,f,0,s.outputs[0]);f.location=(-282,270)
    return g
def ground_material(o):
    m=o.data.materials[0].copy();m.name=NS+'Damp litter gives way to fine moss';o.data.materials[0]=m
    n=m.node_tree;p=n.nodes.get('Principled BSDF')
    prior=p.inputs[0].links[0].from_socket
    coord=new(n,'ShaderNodeTexCoord','In the same seedbed',-1012,-296).outputs['Object']
    xx=new(n,'ShaderNodeSeparateXYZ','Lichen margins occur around the pocket',-818,-356);attach(n,xx,0,coord)
    pos=combo(n,(xx.outputs['X'],xx.outputs['Y'],0.),'On the soil floor',-618,-388)
    dist=new(n,'ShaderNodeVectorMath','Outside the immediate cotyledon seat',-408,-470);dist.operation='LENGTH';attach(n,dist,0,pos)
    rand=new(n,'ShaderNodeTexNoise','Patches of dark damp moss',-618,-639);attach(n,rand,'Vector',pos);rand.inputs['Scale'].default_value=59.;rand.inputs['Detail'].default_value=3.9
    m0=op(n,'MULTIPLY',rand.outputs['Fac'],.087,'The seedbed edge is irregular',-411,-656)
    radius=op(n,'ADD',dist.outputs['Value'],m0,'Moss identity starts at its own edges',-201,-468)
    g0=ramp(n,radius,.048,.169,0.,.70,'Bare soil beside the coat',-2,-460)
    g1=ramp(n,rand.outputs['Fac'],.39,.72,0.,1.,'Not a uniform green paint',-199,-748)
    q=op(n,'MULTIPLY',g0,g1,'A little real greenery in the forest floor',191,-532)
    shade=blend(n,rand.outputs['Fac'],(.017,.032,.008,1.),(.069,.087,.027,1.),'Slow greens',15,-758)
    attach(n,p,0,blend(n,q,prior,shade,'Dark earth and moss share the same floor',401,-550))
def small_moss(coll):
    rr=random.Random(601367);u=rr.uniform
    mats=[]
    for j,c in enumerate(((.022,.045,.012),(.058,.083,.016),(.093,.111,.025),(.026,.049,.015),(.055,.061,.011))):
        m=D.materials.new(NS+'Moss tone '+str(j));m.diffuse_color=(*c,1.);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs[0].default_value=(*c,1.);n.inputs['Roughness'].default_value=.83;mats.append(m)
    # Clover-sized cushions with many tiny nonidentical needle tips.
    P=[];F=[];I=[]
    for j in range(5100):
        r=u(.034,.278);k=u(0.,math.tau);x=r*math.cos(k);y=r*math.sin(k)
        freq=.49+.38*math.sin(42*x+31*y)*math.cos(17*y-12*x)+.12*math.sin(139*y+58*x)
        if u(.0,1.)>freq*.83:continue
        h0=-.0027+.0021*max(0.,min((r-.018)/.070,1.))**1.8
        h0+=(.00127*math.sin(31*x+47*y)+.00101*math.cos(42*y-61*x)+.00047*math.sin(218*x+148*y))*(0. if r<.02 else 1.)
        size=u(.0010,.0041)*(.51+.49*min(1.,r/.089))
        for n in range(rr.choice((3,3,4,5))):
            a=u(0.,math.tau);b=u(.0000,.0021);dx=x+math.cos(a)*b;dy=y+math.sin(a)*b
            base=u(.00017,.00077);H=u(.42,1.)*size;edge=len(P)
            P.extend(((dx-math.sin(a)*base,dy+math.cos(a)*base,h0),
                     (dx+math.sin(a)*base,dy-math.cos(a)*base,h0),
                     (dx+math.cos(a)*H*.51,dy+math.sin(a)*H*.51,h0+H)))
            F.append((edge,edge+1,edge+2))
            I.append(rr.choice((0,0,1,1,2,3,4)))
    return obj(coll,NS+'Low fernlike moss threads in the gap',P,F,mats,I)
def build(s):
    bank=signed_bank();near=near_cover()
    orig=[o for o in s.objects if o.name.startswith('Where the Wing Fell | Scenery reference')]
    changed=[];close=[]
    for o in orig:
        unhide_at(o,None)
        if 'Unbroken soil' not in o.name:
            m=o.modifiers.new(NS+'The actual clearing is visible beyond the seed pocket','NODES');m.node_group=bank;changed.append(o.name)
    groups=s.collection.children
    names=('Where the Wing Fell | Seedbed surface (natural view)','Where the Wing Fell | Small meadow at the root','Where the Wing Fell | Litter and grit')
    moss=small_moss(groups[names[1]])
    for groupname in names:
        for o in groups[groupname].objects:
            unhide_at(o,154)
            m=o.modifiers.new(NS+'Gradual near-ground overlap','NODES');m.node_group=near;close.append(o.name)
            if o.name.endswith('Open soil and decomposing litter'):
                # The explanation keeps its existing soil; only this copied
                # native near ground receives the new damp moss pigments.
                ground_material(o)
    assert len(changed)>=4 and len(close)>=12
    return dict(new_bank_node=bank.name,bank=changed,near=close,moss=moss.name,first_view=1,last_overlap=156,
                scope='Only the origin scene and already duplicated scenery change. The original clearing and registration data remain intact.')
