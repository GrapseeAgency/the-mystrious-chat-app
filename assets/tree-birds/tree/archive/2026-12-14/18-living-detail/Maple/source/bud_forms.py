"""Opposite Buds | small scales and paired shoulders in local X-out, Z-up frames."""
from first_green_utils import *
from math import pi,cos,sin,exp
import random
def skin():
    m=D.materials.new('Opposite | young, then wine-coloured scales')
    m.use_nodes=True;m.diffuse_color=(.254,.017,.009,1.)
    g=m.node_tree;p=g.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.446
    a=paint(g,'pb_marks',-2736,730).outputs['Vector']
    split=new(g,'ShaderNodeSeparateXYZ','Flank, height, depth',-2453,910);attach(g,split,0,a)
    margin,height,lift=list(split.outputs)
    x=op(g,'ABSOLUTE',margin,None,'Edge of each scale',-2086,1110)
    u=ramp(g,x,.783,.998,0.,.37,'Lateral edge',-1770,1149)
    v=ramp(g,height,.864,1.,0.,.63,'Upper edge',-1785,675)
    rim=op(g,'MAXIMUM',u,v,'Thin, lighter rim',-1500,966)
    coord=vec(g,'MULTIPLY',a,(5.97,1.86,2.34),'Fibres from base to point',-2445,234)
    tex=new(g,'ShaderNodeTexNoise','Striations',-2149,191)
    for k,f in [('Vector',coord),('Scale',3.43),('Detail',3.6),('Distortion',.29)]:attach(g,tex,k,f)
    bright=ramp(g,tex.outputs[0],.26,.67,.61,1.31,'Across the grain',-1884,63)
    shade=op(g,'MULTIPLY',bright,lift,'Variation under a fold',-1486,240)
    age=new(g,'ShaderNodeValue','Pigment returns in late summer',-2009,-692)
    keys(age.outputs[0],'default_value',[(1,.0),(2684,.0),(2708,.31),(2735,.78),(2772,.997)])
    hue=blend(g,age.outputs[0],(.147,.096,.012,1.),(.291,.009,.022,1.),'Purple red as tissue matures',-1464,-321)
    core=blend(g,shade,(.035,.0043,.0078,1.),hue,'Deep shade near the clasp',-1090,270)
    finish=blend(g,rim,core,(.475,.177,.047,1.),'A narrow waxy lip',-749,498)
    attach(g,p,0,finish)
    raised=new(g,'ShaderNodeBump','Curled edges',-671,-161)
    for k,f in [('Strength',.21),('Distance',.000012),('Height',tex.outputs[0])]:attach(g,raised,k,f)
    attach(g,p,'Normal',raised.outputs[0])
    twig=D.materials.new('Opposite | wood folds around the leaf base')
    twig.use_nodes=True;twig.diffuse_color=(.127,.033,.010,1.)
    g=twig.node_tree;p=g.nodes['Principled BSDF']
    a=paint(g,'pb_join',-2478,971).outputs['Vector']
    split=new(g,'ShaderNodeSeparateXYZ','Skin crease',-2051,788);attach(g,split,0,a)
    shadow,ridge,h=list(split.outputs)
    q=paint(g,'pb_grain',-2411,50).outputs['Vector']
    tex=new(g,'ShaderNodeTexNoise','Irregular green and red',-2033,65)
    for k,f in [('Vector',q),('Scale',4.02),('Detail',4.67),('Distortion',.143)]:attach(g,tex,k,f)
    age=new(g,'ShaderNodeValue','Emerald to brown',-1877,-528)
    keys(age.outputs[0],'default_value',[(1,.0),(2685,.0),(2708,.67),(2741,1.)])
    young=blend(g,tex.outputs[0],(.026,.047,.014,1.),(.202,.008,.003,1.),'Reddish bark',-1610,-64)
    dark=blend(g,tex.outputs[0],(.041,.048,.007,1.),(.146,.073,.027,1.),'Later cork',-1619,-364)
    base=blend(g,age.outputs[0],young,dark,'After lengthening',-1240,9)
    low=blend(g,shadow,base,(.059,.007,.004,1.),'Under the leaf',-936,278)
    skin=blend(g,ridge,low,(.294,.135,.042,1.),'Drier tissue',-621,525)
    attach(g,p,0,skin);p.inputs['Roughness'].default_value=.54
    bump=new(g,'ShaderNodeBump','Little spots',-692,-198)
    for k,f in [('Strength',.21),('Distance',.000027),('Height',tex.outputs[0])]:attach(g,bump,k,f)
    attach(g,p,'Normal',bump.outputs[0])
    return m,twig,D.materials['First green | the tawny fringe']
def bud(folder,materials,terminal):
    # Local Z spans one bud length. Both true terminal sites are avoided:
    # the visible pair remains on either side of the last leaf node.
    rng=random.Random(619+7*terminal)
    pts=[];faces=[];values=[];indices=[]
    def point(p,mark):
        pts.append(p);values.append(mark);return len(pts)-1
    def face(a,f=0):faces.append(tuple(a));indices.append(f)
    curl=.205 if terminal else .411
    def center(t):
        return V((t*(curl+.082*t),.021*sin(t*4.32),t))
    def radius(t):
        return .222*(.478+.538*sin(min(1.,.156+t*1.084)*pi))*(1.-.294*t)
    # A recessed central core keeps the seams dark without an open hole.
    for k,t in enumerate([-.086,.05,.22,.39,.56,.73,.85,.945,.974]):
        for j in range(12):
            a=2*pi*j/12;r=radius(t)*(.924 if k<4 else .60 if k<7 else .16)
            ix=point(center(t)+V((r*cos(a),r*sin(a),0)),[.04,t,.184])
            if k:
                nxt=ix+1 if j<11 else ix-11;face([ix-12,nxt-12,nxt,ix])
    face(range(11,-1,-1));face(range(len(pts)-12,len(pts)))
    for pair in range(5):
        for sign in (-1,1):
            start=[-.045,.104,.263,.462,.631][pair]
            end=[.388,.613,.793,.925,1.][pair]+rng.uniform(-.015,.015)
            phi=(pair*pi/2)+(pi if sign<0 else 0.)+.241+rng.uniform(-.1,.1)
            shift=rng.uniform(-.118,.118);rip=rng.uniform(-.011,.018)
            edge=[]
            for k,z in enumerate([0.,.122,.314,.616,.809,.944,1.]):
                for l in range(11):
                    x=(l-5)/5
                    t=start+(end-start)*z*(1.-.369*abs(x)**1.87)
                    a=phi+1.691*x*(1.-.096*z)+shift*z
                    r=radius(t)*(.919+.220*z+.068*z**5)
                    if pair==4:r*=1.-.927*z**3.8
                    a+=.046*sin(x*pi)*z
                    p=center(t)+V((r*cos(a),r*sin(a),z*rip*sin(x*pi*2)))
                    ix=point(p,[x,z,.378+.446*z+.145*abs(x)+.098*pair/4])
                    if k and l:face([ix-12,ix-11,ix,ix-1])
                    if k==6 and 0<l<10:edge.append((p,a))
            # Ciliate margins; short, slightly curled rays from the actual scale edge.
            for p,a in edge:
                run=rng.uniform(.022,.047);incline=rng.uniform(.16,.49)
                tangent=V((-sin(a),cos(a),0))
                drift=V((cos(a),sin(a),0));offset=tangent*rng.uniform(-.012,.012)
                for k,t in enumerate([0.,.45,1.]):
                    pt=p+V((0,0,run*t))+drift*run*(t*incline+t*t*.26)+offset*t*t
                    perp=tangent*(.0038-.0034*t)
                    ix=point(pt+perp,[0.,0.,1.]);point(pt-perp,[0.,0.,1.])
                    if k:face((ix-2,ix-1,ix+1,ix),1)
    label='Opposite | '+('Upper pair' if terminal else 'Lateral scales')
    item=obj(folder,label,pts,faces,[materials[0],materials[2]],indices)
    stamp(item,'pb_marks',values)
    item['scale_pairs']=5;item['fringe']=90;item['root_ring']=0
    item['length_basis_m']=1.
    return item
def clasp(folder,materials,apex):
    contours=[(-2.96,.728),(-2.36,.95),(-1.61,.997),(-1.16,1.008),(-.928,1.036),
              (-.615,1.132),(-.322,1.144),(-.21,1.125),(.0,1.155),(.214,1.118),(.527,1.065)]
    if apex:contours+=[(.723,.914),(.851,.499),(.889,.243)]
    else:contours+=[(.868,1.047),(1.287,1.012),(2.31,.922),(2.685,.771)]
    pts=[];faces=[];uv=[];grain=[]
    for k,(z,rr)in enumerate(contours):
        for j in range(24):
            a=2*pi*j/24
            across=cos(a)**4
            cheek=across*exp(-.92*(z+.10)**2)
            crease=across*exp(-7.6*(z+.72)**2)
            r=rr*(1.+cheek*.133+.041*sin(2*a+.19)+.019*cos(7*a+z*.21))
            off=.268*across+.145*cos(a*3+.238)+.064*sin(5*a+z*.78)
            i=len(pts);next0=i+1 if j<23 else i-23
            pts.append((r*cos(a),r*sin(a),z+off));uv.append((cheek*.731,crease*.795,z))
            grain.append((r*cos(a),r*sin(a),.365*z))
            if k:faces.append((i-24,next0-24,next0,i))
    if apex:faces.append(tuple(range(len(pts)-24,len(pts))))
    o=obj(folder,'Opposite | '+('End of a shoot'if apex else 'Haunches around a pair'),pts,faces,[materials[1]])
    stamp(o,'pb_join',uv);stamp(o,'pb_grain',grain)
    return o
def make(s):
    lib=D.collections.new('27 | Opposite · scale and node masters')
    lib.use_fake_user=True
    mats=skin()
    return [clasp(lib,mats,False),clasp(lib,mats,True),bud(lib,mats,False),bud(lib,mats,True)]

