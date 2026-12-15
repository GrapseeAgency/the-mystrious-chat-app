"""A small native seedbed, a published wing form, and two actual seed leaves."""
import random,math
from first_green_utils import *
from growth import NS,POSES,FINAL,transition,vis,keys_shape,tube_edges,sweep,mature_material
from mathutils import Quaternion
Z=V((0.,0.,1.));X=V((1.,0.,0.));Y=V((0.,1.,0.))
def mat(name,col,rough=.66,detail=None):
    m=D.materials.new(NS+name);m.use_nodes=True;m.diffuse_color=(*col,1.)
    g=m.node_tree;p=g.nodes['Principled BSDF']
    p.inputs[0].default_value=(*col,1.)
    p.inputs['Roughness'].default_value=rough
    if detail:
        A,B,scale,bump=detail
        coord=new(g,'ShaderNodeTexCoord','A real scale, in metres',-842,390)
        q=new(g,'ShaderNodeTexNoise','Uneven grain',-635,345)
        attach(g,q,'Vector',coord.outputs['Object']);q.inputs['Scale'].default_value=scale
        q.inputs['Detail'].default_value=3.1;q.inputs['Roughness'].default_value=.68
        c=blend(g,q.outputs['Fac'],(*A,1.),(*B,1.),'Uneven natural pigment',-355,410)
        attach(g,p,0,c)
        b=new(g,'ShaderNodeBump','Fine surface relief',-365,9);b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=bump
        attach(g,b,'Height',q.outputs['Fac']);attach(g,p,'Normal',b.outputs[0])
    return m
def grey_nest(folder,base,dirt,meadow,props):
    rng=random.Random(15049);u=rng.uniform
    mix=[(.073,.115,.029),(.148,.195,.041),(.231,.226,.075),(.072,.040,.022)]
    green=[mat('Moss and tiny grass, '+str(i),c,.86)for i,c in enumerate(mix)]
    rock=[mat('Grit '+str(i),c,.86)for i,c in enumerate([(.118,.094,.063),(.071,.049,.024),(.165,.137,.088),(.071,.076,.039)])]
    def ground(x,y):
        d=math.hypot(x-base[0],y-base[1])
        return base[2]-.0027+.0021*transition(d,.018,.088)+(.00127*math.sin(31*x+47*y)+.00101*math.cos(42*y-61*x)+.00047*math.sin(218*x+148*y))*transition(d,.009,.042)
    v=[];ends=[];N=71
    for i in range(N):
        ty=(i/(N-1)-.5)*2.;y=math.copysign(.34*abs(ty)+1.55*abs(ty)**3,ty)
        for j in range(N):
            tx=(j/(N-1)-.5)*2.;x=math.copysign(.34*abs(tx)+1.55*abs(tx)**3,tx)
            v.append((x,y,ground(x,y)))
            if i and j:
                p=i*N+j;ends.append((p-N-1,p-N,p,p-1))
    o=obj(folder,NS+'Open soil and decomposing litter',v,ends,[dirt])
    vis(o,1,149)
    ris=[];pg=[];jg=[]
    for i in range(1070):
        d=.28*math.sqrt(rng.random())+.021;a=u(0.,math.tau)
        x=base[0]+d*math.cos(a);y=base[1]+d*math.sin(a);z=ground(x,y)
        shade=.5+.5*math.sin(42*x+33*y+2.8*math.cos(31*y))
        if rng.random()> .51+.29*shade:continue
        if i%4==0:
            diameter=u(.0014,.0058);sx=u(-.3,.3);t0=len(ris);n0=8
            for j in range(n0):
                q=j*math.tau/n0;r=diameter*u(.74,1.06)
                ris.append((x+r*math.cos(q),y+r*.74*math.sin(q),z+diameter*u(-.09,.13)))
            ris.append((x+sx*diameter,y+u(-.33,.39)*diameter,z+diameter*u(.24,.61)))
            use=rng.randrange(len(rock))
            for j in range(n0):pg.append((t0+j,t0+(j+1)%n0,t0+n0));jg.append(use)
    parcel=obj(props,NS+'Pebbles and small crumbs around the hull',ris,pg,rock,jg);vis(parcel,1,149)
    vv=[];ff=[];zz=[]
    for i in range(680):
        theta=u(0.,math.tau);d=.35*math.sqrt(rng.random())+.019
        x=base[0]+d*math.cos(theta);y=base[1]+d*math.sin(theta);z=ground(x,y)
        rind=.56+.44*math.sin(41*x+25*y)+.19*math.cos(31*y-53*x)
        if rng.random()>.39+.39*rind:continue
        for k in range(rng.choice((2,3,4,5))):
            a=u(0.,math.tau);span=u(.008,.037)*(.53+.47*transition(d,.02,.13));lean=u(.18,.64)*span
            z0=z+u(-.0004,.0003);w0=u(.00039,.00113)
            c=math.cos(a);s=math.sin(a);b0=len(vv);zeta=rng.choice((0,0,1,1,2,3))
            for j,q in enumerate((0.,.28,.62,1.)):
                p=V((x+q*q*lean*c,y+q*q*lean*s,z0+q*span*(1.-.13*q)))
                for phi in (-1,0,1):
                    w=w0*(1.-.96*q)*phi
                    vv.append(p+V((-s*w,c*w,-abs(w)*.08)))
                if j:
                    l=b0+3*j;ff.extend([(l-3,l-2,l+1,l),(l-2,l-1,l+2,l+1)]);zz.extend([zeta,zeta])
    o=obj(meadow,NS+'The edge of the low moss and grass',vv,ff,green,zz);vis(o,1,149)
    # Small, curled litter leaves made from the actual earlier variants.
    paper=[mat('Forest litter variation '+str(x),(a,b,c),.76,((a*.55,b*.61,c*.61),(a*1.37,b*1.28,c*1.22),48.,.007))
           for x,(a,b,c) in enumerate([(.165,.057,.024),(.181,.106,.047),(.091,.051,.027),(.272,.103,.034)])]
    return ground,paper
def paper_litter(folder,ground,base,variants,paper):
    rng=random.Random(13734);u=rng.uniform
    # Three actual source lamina assets are used as forest litter. Only
    # these new meshes receive dry-down pigments, not the signed tree.
    meshes=[]
    use=sorted(variants)[:3]
    for name in use:
        raw=variants[name];mesh=raw.copy()
        for j in range(len(mesh.materials)):mesh.materials[j]=paper[(len(meshes)+j)%len(paper)]
        meshes.append(mesh)
    for j in range(10):
        a=2.399*j+u(-.14,.17);d=.043+u(.004,.182)
        x=base[0]+d*math.cos(a);y=base[1]+d*math.sin(a)
        world=V((x,y,ground(x,y)+u(.0004,.0031)))
        m=meshes[j%len(meshes)];o=D.objects.new(NS+'Quiet mulch leaf %02d'%j,m);folder.objects.link(o)
        o.rotation_euler=(u(-.36,.26),u(-.33,.39),u(-math.pi,math.pi));o.location=world
        k=u(.026,.061);o.scale=(k,k,k*.66)
        vis(o,1,149)
def wing(folder,base,record):
    P,faces,src=record
    p=np.asarray(P,dtype=float)
    direction=V(p[np.argmax(p[:,1])]-p[:8].mean(0))
    if direction.length<.001:direction=Y.copy()
    target=V((.84,-.54,.02)).normalized()
    q=direction.normalized().rotation_difference(target)
    p=np.array([list(q@V(r))for r in p])
    # Same venation and plate form; lay it beside the living mount.
    seed=base+np.array((.0014,-.0010,.0010))
    p=p-p[:8].mean(0)+seed+np.array((.0004,-.001,.0028))
    floor=base[2]-.00265
    p[:,2]+=floor+.00029-p[:,2].min()
    mw=mat('Weathered, thin samara wing',(.157,.067,.023),.647,((.100,.032,.008),(.264,.144,.052),248.,.000067))
    n=mw.node_tree.nodes['Principled BSDF']
    if n.inputs.get('Subsurface Weight'):n.inputs['Subsurface Weight'].default_value=.084
    o=obj(folder,NS+'One wing, from the inherited samara stencil',p,faces,[mw])
    # Pigment and very fine embossed fibers follow the stencilled wing,
    # using rest coordinates in the membrane; no floating vein overlay.
    r0=p-p[:8].mean(0);a=np.array(target);b=np.array((-a[1],a[0],0.))
    up=np.column_stack((r0@a,r0@b,r0[:,2]))
    stamp(o,'ww_wing_coordinates',[tuple(y) for y in up])
    nt=mw.node_tree;at=paint(nt,'ww_wing_coordinates',-1050,-215)
    sf=new(nt,'ShaderNodeSeparateXYZ','Along the axis and across the papery membrane',-850,-209)
    attach(nt,sf,0,at.outputs['Vector'])
    def calc(op,a,b,title,x,y):
        v=new(nt,'ShaderNodeMath',title,x,y);v.operation=op
        for i,j in enumerate((a,b)):
            if isinstance(j,(int,float)):v.inputs[i].default_value=j
            else:attach(nt,v,i,j)
        return v.outputs[0]
    u,v=sf.outputs['X'],sf.outputs['Y']
    t0=calc('MULTIPLY',u,1.1,'Long, slight divergence',-670,-190)
    t1=calc('SUBTRACT',v,t0,'Vein orientation',-490,-190)
    a0=calc('MULTIPLY',t1,2941.,'Fine separated fiber rows',-340,-190)
    a1=calc('SINE',a0,0.,'Fiber cross-section',-165,-190)
    a2=calc('POWER',calc('ABSOLUTE',a1,0.,'Variation in the membrane',0,-190),12.,'Shallow veins on the skin',180,-190)
    b0=nt.nodes['Fine surface relief']
    fibers=calc('MULTIPLY',a2,.49,'Very small raised fibers',360,-190)
    attach(nt,b0,'Height',calc('ADD',nt.nodes['Uneven grain'].outputs['Fac'],fibers,'Uneven skin with fine fibers',550,-190))
    dark=calc('MULTIPLY',a2,.18,'Soft pigment at the veins',360,-366)
    old=n.inputs[0].links[0].from_socket
    attach(nt,n,0,blend(nt,dark,old,(.078,.033,.010,1.),'Tiny russet veins, not ink outlines',552,-388))
    o['inherited_wing_shape']=src;o['unit']='m'
    var=p.copy()
    r=np.linalg.norm(p[:,:2]-np.asarray(seed[:2]),axis=1)
    var[:,2]+=.00061*np.clip(r/.018,0,1)+.00027*np.sin(r*240)
    keys_shape(o,[(1,p),(13,p),(30,var),(52,var),(100,p),(149,p)])
    vis(o,1,149)
    return o.name,seed
def hull(folder,base):
    a=mat('Fine ridges on the outer fruit coat',(.128,.053,.021),.76,((.066,.024,.009),(.241,.128,.048),483.,.000163))
    b=mat('The dark inside of a husk',(.055,.022,.007),.88)
    point=base+np.array((.0013,-.0011,.00047))
    X0=V((.447,.889,.078)).normalized();Y0=Z.cross(X0).normalized();Z0=X0.cross(Y0)
    objects=[]
    for side in range(2):
        ps=[];f=[];ix=[];n=13;m=16
        for i in range(n):
            u=i/(n-1);lam=math.pi* (u*.95+.025)
            for j in range(m+1):
                a0=side*math.pi+math.pi*j/m
                r=math.sin(lam)*(1.+.12*math.sin(4*lam+.4)+.085*math.cos(3*a0+lam))
                v=V(point)+X0*(.00386*math.cos(lam))+Y0*(.00218*r*math.cos(a0))+Z0*(.00222*r*math.sin(a0))
                v+=Z0*(.00019*math.sin(5*a0+9*lam)*r)*min(1.,u*6.)
                ps.append(v)
                if j and i:
                    k=i*(m+1)+j;f.append((k-(m+1)-1,k-(m+1),k,k-1));ix.append(1 if j in (1,16)else 0)
        o=obj(folder,NS+'Fruit coat at the opening '+str(side+1),ps,f,[a,b],ix)
        q=np.asarray(ps,'d')
        off=np.asarray(Y0)*(.00041 if side else -.00051)+np.asarray(Z0)*(.00024 if not side else -.00012)
        inside=np.asarray(point)
        w=np.linspace(.11,1.0,len(q))
        # A small angular yield rather than two dramatic opening shells.
        Q=Quaternion(X0,.16 if side else -.18)
        open0=np.array([inside+np.array(Q@V(r-inside))+off*w[i]for i,r in enumerate(q)])
        keys_shape(o,[(1,q),(12,q),(20,q+.27*(open0-q)),(31,open0),(65,open0+.0002*np.asarray(Z0)),(149,open0)])
        vis(o,1,149);objects.append(o.name)
    return objects
def cotyledons(folder,base,root_data):
    mat0=mat('Seed leaves from green to ochre',(.177,.283,.043),.549)
    g=mat0.node_tree;surf=g.nodes['Principled BSDF']
    vein=paint(g,'ww_leaf_stipple',-792,170).outputs['Vector']
    tex=new(g,'ShaderNodeTexNoise','Fine granularity along the cotyledon',-645,130);attach(g,tex,0,vein);tex.inputs['Scale'].default_value=17.9
    b=new(g,'ShaderNodeBump','Leaf skin',-430,-12);attach(g,b,'Height',tex.outputs['Fac']);b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.000012
    attach(g,surf,'Normal',b.outputs['Normal'])
    shades=[(1,(.177,.283,.043,1.)),(51,(.197,.254,.055,1.)),(71,(.193,.371,.067,1.)),(99,(.211,.354,.058,1.)),(118,(.339,.225,.038,1.)),(136,(.192,.093,.022,1.))]
    keys(surf.inputs[0],'default_value',shades)
    if surf.inputs.get('Subsurface Weight'):surf.inputs['Subsurface Weight'].default_value=.09
    timeline=sorted(root_data['poses'])
    path=root_data['poses']
    def query(f):
        a=max([p for p in timeline if p<=f]);b=min([p for p in timeline if p>=f])
        return path[a]if a==b else path[a]+(path[b]-path[a])*((f-a)/(b-a))
    dates=sorted(set(POSES)|{45,50,135,140})
    result=[]
    for side in [-1,1]:
        theta=.38
        heading=V((side*math.cos(theta),side*math.sin(theta),0.))
        lateral=Z.cross(heading).normalized()
        shape0=[];attr0=[];face=[];n=16;m=9
        for i in range(n):
            for j in range(m):
                f=i/(n-1);x=2*j/(m-1)-1.
                shape0.append((f,x))
                attr0.append((f,x,f*x))
                if i and j:
                    k=i*m+j
                    face.append((k-m-1,k-m,k,k-1) if side>0 else (k-1,k,k-m,k-m-1))
        frames=[]
        reg=[]
        for t in dates:
            # The cotyledons initially sit at the folded hook's apex,
            # then remain below the elongating true leaf axis.
            root=query(t)
            uq=.921-.693*transition(t,59,83)
            ix=uq*(len(root)-1);i=min(len(root)-2,int(ix));weight=ix-i
            support=V(root[i]*(1.-weight)+root[i+1]*weight)
            reg.append((t,*support))
            open0=transition(t,46 if side<0 else 50,73 if side<0 else 78)
            yellow=transition(t,110,140 if side<0 else 135)
            span=(.0033+.0179*open0)*(1.+.058*side)*(1.-.19*yellow)
            spread=(.00062+.00273*open0)*(1.-.27*yellow)
            v=[]
            for u,x in shape0:
                w=max(.018,math.sin(math.pi*u)**.722)*(1.-.18*u+.045*math.sin(6*u))
                angle0=-.0000
                rr=u*span*(.24+.76*open0)
                curl=u*(span*(.88*(1.-open0)-.195*open0))+.0032*math.sin(math.pi*u)*(1.+yellow*.74)
                curl-=span*.575*yellow*u*u
                depth=.00026*(1.-x*x)*sin0(u)+.00072*max(0.,1.-open0)*x*x*math.sin(math.pi*u)
                p=support+heading*rr+lateral*(w*x*spread)+Z*(curl+depth)
                v.append(p)
            frames.append((t,v))
        tag=NS+('Seed leaf on the left'if side<0 else'Seed leaf on the right')
        o=obj(folder,tag,frames[0][1],face,[mat0]);stamp(o,'ww_leaf_stipple',attr0)
        keys_shape(o,frames)
        vis(o,45 if side<0 else 49,132 if side<0 else 137)
        solid=o.modifiers.new('Very thin leaf membrane','SOLIDIFY');solid.thickness=.00013;solid.offset=-.5
        o['lineage']='Opposite elongated cotyledon, before the inherited palmate leaves'
        result.append(dict(name=tag,birth=45 if side<0 else 49,last=132 if side<0 else 137,anchors=reg))
    return result
def sin0(u):return math.sin(math.pi*u)

def first_blades(folder,root_data):
    """Two shallowly segmented triangular true blades below the palmate set."""
    material=mat('Early, triangular true foliage',(.157,.257,.036),.51)
    g=material.node_tree;p=g.nodes['Principled BSDF']
    if p.inputs.get('Subsurface Weight'):p.inputs['Subsurface Weight'].default_value=.11
    keys(p.inputs[0],'default_value',[(79,(.135,.217,.035,1.)),(105,(.139,.294,.040,1.)),(123,(.155,.297,.043,1.)),
        (135,(.239,.228,.035,1.)),(144,(.331,.142,.024,1.)),(151,(.149,.062,.017,1.))])
    branch=root_data['poses'];dates=sorted(branch)
    def q(t):
        a=max(k for k in dates if k<=t);b=min(k for k in dates if k>=t)
        return branch[a]if a==b else branch[a]+(branch[b]-branch[a])*((t-a)/(b-a))
    rec=[]
    for side in (-1,1):
        frame0=78 if side<0 else 81;dead=150 if side<0 else 153
        u=V((.293*side,-.954*side,0.));v=Z.cross(u).normalized()
        keyset=[];petiole=[];i0=48;w0=7
        # A moderately notched outline, narrower than the later true leaves.
        outline=[(1.,0.),(.689,-.120),(.563,-.160),(.703,-.333),(.505,-.270),(.420,-.340),
                 (.347,-.408),(.201,-.278),(.041,-.139),(.0,0.),
                 (.039,.135),(.180,.272),(.333,.394),(.419,.338),(.528,.259),(.682,.332),(.568,.153),(.732,.109)]
        coords=[]
        for j in range(i0):
            l=j*len(outline)/i0;a=int(l);f=l-a
            p0=outline[a];p1=outline[(a+1)%len(outline)]
            x=p0[0]*(1-f)+p1[0]*f;y=p0[1]*(1-f)+p1[1]*f
            tooth=.0106*(1 if j%2==0 else -.22)*math.sin(math.pi*x)
            coords.append((x+tooth*(x-.36),y+math.copysign(tooth,y)))
        faces=[(0,1+(j+1)%i0,1+j)for j in range(i0)]
        for i in range(1,w0):
            for j in range(i0):
                a0=1+(i-1)*i0+j;b=1+(i-1)*i0+(j+1)%i0
                faces.append((a0,b,b+i0,a0+i0))
        for t in sorted(set(POSES)|{frame0,84,93,100,133,142,dead}):
            line=q(t);a=.69-.14*transition(t,98,148)
            f0=a*(len(line)-1);j=min(len(line)-2,int(f0));w=f0-j;seat=V(line[j]*(1-w)+line[j+1]*w)
            grow=transition(t,frame0-2,frame0+22);old=transition(t,130,dead)
            k=(.19+.81*grow)*(1.-.18*old)*(1.+.07*side);length=.031*k
            n=(u+Z*(.49*(1.-grow)-.35*old+.072*side)).normalized()
            base=seat+n*(.0108*k)+Z*(.0014*k);hub=base+n*(.323*length)+Z*(.0006*k)
            pts=[hub]
            for i in range(1,w0+1):
                f=i/w0
                for x,y in coords:
                    X=(x-.323)*length;Y=y*length
                    height=(.0032*math.sin(math.pi*x)*(1.-min(1.,abs(y)/.53))-.0032*x*x*old)*k
                    edge=Z*(height+.00052*math.sin(y*17+x*12)*f*k)
                    pts.append(hub+n*(X*f)+v*(Y*f)+edge*f)
            keyset.append((t,pts))
            petiole.append((t,sweep(lambda x:seat*(1-x)+base*x+Z*(.00048*k*math.sin(math.pi*x)),lambda x:(.00027-.00010*x)*k,8,6)))
        a=NS+('Triangular first leaf L'if side<0 else'Triangular first leaf R')
        leaf=obj(folder,a,keyset[0][1],faces,[material]);keys_shape(leaf,keyset);vis(leaf,frame0,dead)
        x=leaf.modifiers.new('Very thin leaf membrane','SOLIDIFY');x.thickness=.00009;x.offset=-.5
        stalk=obj(folder,a+' stalk',petiole[0][1],tube_edges(8,6),[material]);keys_shape(stalk,petiole);vis(stalk,frame0,dead)
        rec.append(dict(name=a,stalk=stalk.name,first=frame0,last=dead))
    return rec
