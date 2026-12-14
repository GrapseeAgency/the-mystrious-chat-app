"""Valvate buds, the red skin of a new leaf, and the unfolding palm."""
from first_green_utils import *
from math import sin,cos,pi
import random
Y=V((0.,1.,0.));Z=V((0.,0.,1.))
def bud_meshes():
    seed=random.Random(72);U=seed.uniform
    coat=D.materials.new('First green | cherry and olive scales')
    coat.use_nodes=True;coat.diffuse_color=(.31,.026,.010,1.)
    g=coat.node_tree
    p=g.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.561
    q=paint(g,'fg_blush',-1542,101);colour=q.outputs['Color']
    local=new(g,'ShaderNodeTexCoord','The same cuticle as the shell',-1664,-356).outputs['Generated']
    coords=vec(g,'MULTIPLY',local,(4.36,1.07,4.7),'Striations',-1412,-412)
    n=new(g,'ShaderNodeTexNoise','Fine bloom',-1136,-268);attach(g,n,0,coords)
    for k,t in [('Scale',5.32),('Detail',4.9),('Roughness',.68),('Distortion',.21)]:attach(g,n,k,t)
    stain=blend(g,n.outputs[0],(.136,.098,.051,1.),(1.83,1.17,.931,1.),'At a wrinkle',-849,-347)
    bloom=blend(g,.81,colour,stain,'Blushing close to the light',-393,50,'MULTIPLY')
    faint=ramp(g,n.outputs[0],.302,.387,.577,.015,'Fine red streaks',-814,-812)
    changed=blend(g,faint,bloom,(.052,.0058,.0021,1.),'Under the wax',-51,-842)
    attach(g,p,0,changed)
    bump=new(g,'ShaderNodeBump','A trace of wax',-322,-321)
    for k,t in [('Strength',.317),('Distance',.000038),('Height',n.outputs[0])]:attach(g,bump,k,t)
    attach(g,p,'Normal',bump.outputs[0])
    hair=D.materials.new('First green | the tawny fringe')
    hair.diffuse_color=(.582,.326,.144,1.);hair.use_nodes=True
    hair.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.641,.466,.19,1.)
    hair.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.713
    result=[]
    for side,tag in [(1,'Outer'),(-1,'Lower')]:
        folder=D.collections.new('23 | First green · '+tag+' leaves of the bud')
        folder.use_fake_user=True
        for j in range(3):
            pts=[];faces=[];idx=[];col=[]
            def point(position,c):
                pts.append(position);col.append((*c,1.))
            def face(row,m):
                faces.append(row);idx.append(m)
            for band in range(3):
                h=(.003123,.00173,.00332)[band]*(1.+.077*cos(j*4.4+side*.39))
                r=(.00104,.00112,.000729)[band]*(1.+.105*sin(j*4.4-.38*side))
                count=14;rows=15
                phi=.046*j-.052+U(-.064,.061)
                pivot=len(pts)
                if band==1:roots=pivot
                for a in range(rows):
                    t=a/(rows-1)
                    radius=r*(.827+.56*sin(t*pi)**1.14)*(1.-.87*t**1.43)
                    for b in range(count+1):
                        u=2.*b/count-1.
                        v=phi+(.491*pi if band==0 else .437*pi)*u*(1+.045*sin(t*pi)+.05*cos(6*t+j))
                        radius2=radius*(1.+.041*cos(10.6*u+1.43*t)+.014*sin(23.6*u+4*t))
                        x=radius2*sin(v)+t*t*.000071*cos(j-.6)
                        z=side*(radius2*cos(v)+t*(.000057*sin(v*4.+j)-.000058))
                        taper=.22*abs(u)**2.76 if band==1 else .167*abs(u)**4
                        margin=(.112 if band==1 else .044)*sin(5.1*u+j+side*.67)
                        y=h*t*(1.-taper+t*(margin+.025*cos(10.7*u+j+side)))-.000123*(band==1)
                        green=[(.077,.029,.008),(.13,.039,.011),(.221,.341,.026)][band]
                        red=[(.405,.012,.023),(.32,.027,.016),(.52,.242,.033)][band]
                        if j==2:red=[(.242,.022,.014),(.189,.035,.012),(.379,.317,.026)][band]
                        g1=(.65+.34*sin(t*pi))*max(.24,1.-.44*abs(u)**5)
                        c=np.array(green)*(1-g1)+np.array(red)*g1
                        shade=(.76+.26*sin(t*pi)+.086*cos(6*u-.3*j))
                        if t>.85 or abs(u)>.93:c=c*.81+.19*np.array((.713,.353,.09))
                        if abs(u)>.74:c*=.79+.084*cos(t*16.8+j)
                        if b in (0,count):c=c*.63+np.array((.19,.052,.018))
                        point((x,y,z),c*shade)
                        k=len(pts)-1
                        if a and b:
                            quad=(k-2-count,k-1-count,k,k-1)
                            face(quad if side==1 else tuple(reversed(quad)),0)
            for k in range(47):
                # Each fine hair starts on an actual edge of the basal scale.
                arc=U(0.,float(count)-.00001)
                a=roots+(count+1)*seed.choice((0,0,1,1,2,3,4))+int(arc)
                p=V(pts[a]).lerp(V(pts[a+1]),arc%1.)
                q=V((p.x,0,p.z)).normalized();w=V((q.z,0.,-q.x))*side
                h=(Y*U(.000124,.000426)+q*U(.000104,.000276)+w*U(-.000119,.000112))
                span=U(.000007,.000015);s0=len(pts)
                for t in (0.,.41,.76,1.):
                    c=p+t*h+.000059*sin(t*pi)*q
                    for z in (-1,1):point(tuple(c+w*span*z*(1.-.98*t)),(.52,.38,.17))
                for a in range(3):
                    r=s0+2*a;face((r,r+1,r+3,r+2),1)
            o=obj(folder,'Valves | '+tag+' %02d'%j,pts,faces,[coat,hair],idx)
            f=o.data.attributes.new('fg_blush','FLOAT_COLOR','POINT')
            f.data.foreach_set('color',np.asarray(col,'f').ravel())
            o['leaf_axis']='Y';o['component']='Silky fringe and freestanding curved scales'
        result.append(folder)
    return result

def unfold(palette):
    # Preserve the inherited stalk and all attachment coordinates.
    for j,o in enumerate(palette):
        a=raw(o).copy();p=a.copy()
        x,y=(a[:,:2]-a[0,:2]).T
        r=np.sqrt(x*x+y*y);ang=np.arctan2(x,y)
        h=(.105+.018*sin(2.39*j))*np.abs(x)
        wave=.033*np.sin(12.87*ang+.53*j)*r**1.11
        p[:,2]+=h+wave-.157*np.maximum(0.,y-.455)**1.4
        p[:,1]+=.032*x*np.sin(ang*4.23+.61*j)
        p[526:582]=a[526:582];p[0]=a[0]
        k=o.shape_key_add(name='First green | the concertina opens',from_mix=False)
        k.data.foreach_set('co',np.asarray(p,'f').ravel())
        keys(k,'value',[(yr*180-51+d,v) for yr in range(17)for d,v in ((0,1.),(11+j%4,.97),(22+j%8,.39),(41+j%3,0.),(175,0.))])
    m=palette[0].data.materials[0]
    g=m.node_tree;N=g.nodes
    d=paint(g,'fg_after_break',-4020,-15000,'INSTANCER').outputs['Fac']
    valid=op(g,'GREATER_THAN',d,0.,'A blade on one of the living sockets',-3810,-14561)
    days=op(g,'SUBTRACT',d,120.,'Local age of the unfolding leaf',-3800,-15100)
    delay=N['Ray coordinates'].outputs[1]
    warm=ramp(g,delay,.115,.789,0.,4.35,'Copper lingers at the tips',-3540,-15565)
    age=op(g,'SUBTRACT',days,warm,'The heart turns green first',-3270,-15020)
    flare=ramp(g,age,3.,14.5,0.,1.,'A streak of green through the centre',-2894,-14726)
    wash=ramp(g,age,14.,36.,1.,0.,'Green over red',-2894,-15180)
    local=op(g,'MULTIPLY',wash,valid,'Give the old key control back',-2380,-15158)
    haze=N['Branch microclimate'].outputs[0];randomness=N['Object Info.001'].outputs['Random']
    r=op(g,'MULTIPLY',randomness,.4,'Different at each node',-2854,-15820)
    exposure=op(g,'ADD',haze,r,'Soft backlighting',-2311,-15830)
    tint=ramp(g,exposure,.39,1.04,.06,.96,'Where the light comes through',-2000,-15814)
    bronze=blend(g,tint,(.162,.006,.016,1.),(.659,.096,.038,1.),'Rose in the curled fan',-1554,-14835)
    spring=blend(g,tint,(.043,.141,.028,1.),(.413,.638,.082,1.),'Luminous young leaf',-1554,-15237)
    young=blend(g,flare,bronze,spring,'Changing from the central veins',-1115,-14861)
    old=N['Mix (Legacy).008'];assert old.inputs[2].is_linked and old.inputs[1].is_linked
    incoming=old.outputs[0];targets=[l.to_socket for l in incoming.links]
    color=blend(g,local,incoming,young,'The opening has its own date',-693,-14922)
    for target in targets:g.links.new(color,target)
    assert targets
    coord=N['Palette | living ribs'].outputs['Vector'];rib=N['Combine palmate veins'].outputs[0]
    noise=new(g,'ShaderNodeTexNoise','Irregular cells between the veins',-4302,-18124)
    for sk,val in [('Vector',coord),('Scale',17.48),('Detail',4.61),('Roughness',.59)]:attach(g,noise,sk,val)
    delta=vec(g,'SCALE',noise.outputs['Color'],.0301,'A yielding curve',-3921,-18126)
    flow=vec(g,'ADD',coord,delta,'Small paths between major ribs',-3584,-18081)
    web=new(g,'ShaderNodeTexVoronoi','The fine network',-3195,-17933)
    web.feature='DISTANCE_TO_EDGE';web.voronoi_dimensions='2D'
    attach(g,web,'Vector',flow);attach(g,web,'Scale',37.68)
    edge=ramp(g,web.outputs['Distance'],.008,.059,.274,.0,'Veinlet',-2729,-17812)
    space=ramp(g,rib,.018,.421,.99,.15,'Beyond the ribs',-2580,-17361)
    sparse=ramp(g,noise.outputs[0],.294,.651,.03,.83,'Tissue and shadow',-2507,-18339)
    pow1=op(g,'MULTIPLY',edge,space,'Between raised ribs',-2093,-17613)
    trace=op(g,'MULTIPLY',pow1,sparse,'Capillaries',-1788,-17762)
    for j,tag in enumerate(('Principled BSDF','Translucent BSDF')):
        p=N[tag];base=p.inputs[0].links[0].from_socket
        glow=blend(g,trace,base,(1.91,1.63,1.206,1.),'Slender lines in the leaf %d'%j,-1130,-17421-j*541,'MULTIPLY')
        attach(g,p,0,glow)
        if p.inputs['Normal'].is_linked:
            bump=new(g,'ShaderNodeBump','Low relief beside the veins %d'%j,-1110,-18528-j*520)
            for sk,val in [('Distance',.000081),('Strength',.159),('Height',trace),('Normal',p.inputs['Normal'].links[0].from_socket)]:attach(g,bump,sk,val)
            attach(g,p,'Normal',bump.outputs[0])

