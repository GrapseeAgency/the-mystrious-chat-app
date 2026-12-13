"""Anuxeve | verge. Build independently in a factory-startup Blender file."""
import bpy,sys,os,time,random,math,json,colorsys,bmesh
from mathutils import Vector as V, noise
from math import pi,tau,sin,cos,radians,exp,sqrt,hypot
import numpy as np
from pathlib import Path
out=Path(__file__).resolve().parent
prod=out/'Rebuilt'
prod.mkdir(exist_ok=True)
if (prod/'Anuxeve-Verge.blend').exists():raise FileExistsError('Move the existing Rebuilt/Anuxeve-Verge.blend before generating another version.')
review=out/'review'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
t0=time.time()
def log(*args): print('VERGE',round(time.time()-t0,2),*args,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.name='Verge  |  Profile earth'
D=bpy.data;S.unit_settings.system='METRIC'; S.unit_settings.length_unit='METERS'
random.seed(8924); U=random.uniform; R=random.random; I=random.randint; pick=random.choice
def rnd(n=1):return U(-n,n)
def n(x,y=0,z=0):return 1.5*noise.noise((x,y,z),noise_basis='PERLIN_NEW')
def cl(a):return max(0,min(1,a))
def lerp(a,b,x):return a+(b-a)*x
def fade(a,b,t):
    t=cl((t-a)/(b-a));return t*t*(3-2*t)
def rgb(hexstr):
    return np.array([int(hexstr[i:i+2],16)/255 for i in (0,2,4)])
def linear(val):
    return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in val)
def collection(name,color,par=None):
    obj=D.collections.new(name);(par or S.collection).children.link(obj);obj.color_tag='COLOR_0'+str(color);return obj
terrain=collection('VERGE  /  Root-collar origin',4)
bank=collection('01    Loam  +  cut face',2,terrain)
grav=collection('02    Aggregates  +  gravel',3,terrain)
fiber=collection('03    Feeder roots  +  litter',2,terrain)
grass=collection('04    Sward  +  foxtails',4,terrain)
broad=collection('05    Clover  +  ribwort',5,terrain)
rig=collection('STUDIO  /  Sky and views',6)
mount=D.objects.new('Plant here   /   Root collar · 0, 0, 0',None); terrain.objects.link(mount)
mount.empty_display_type='CIRCLE';mount.empty_display_size=.28; mount.show_in_front=False
mount['Use']='Align a tree collar here. The level soil lies ~2 cm below the guide. This empty does not render.'
def mat(name,base,rough=.83,scales=None,tint=(.34,1.45),through=0):
    m=D.materials.new(name);m.use_nodes=True
    m.diffuse_color=(*linear(rgb(base)),1);m.roughness=rough
    nt=m.node_tree;nt.nodes.clear()
    def add(t,x,y,label):
        a=nt.nodes.new(t);a.location=x,y;a.label=label;return a
    def link(a,x,b,y):nt.links.new(a.outputs[x],b.inputs[y])
    color=add('ShaderNodeVertexColor',-980,470,'Field colour  •  sRGB');color.layer_name='Pigment'
    last=(color,'Color')
    if scales:
        tc=add('ShaderNodeTexCoord',-1300,-50,'True scales in metres')
        bump_prev=None
        for i,(scale,dist,amt) in enumerate(scales):
            x=-950+i*415
            tex=add('ShaderNodeTexNoise',x,-100-i*35,'Relief   /   '+str(round(1000/scale,2))+' mm')
            for key,val in [('Scale',scale),('Detail',4 if i==0 else 2.5),('Roughness',.72),('Distortion',.27)]:tex.inputs[key].default_value=val
            link(tc,'Object',tex,'Vector')
            b=add('ShaderNodeBump',x+190,-240-i*20,'Pori and clods'); b.inputs['Distance'].default_value=dist;b.inputs['Strength'].default_value=amt
            link(tex,'Fac',b,'Height')
            if bump_prev:link(bump_prev,'Normal',b,'Normal')
            bump_prev=b
            r=add('ShaderNodeMapRange',x,245,'Mineral variation');r.inputs[1].default_value=.26;r.inputs[2].default_value=.74;r.inputs[3].default_value=tint[0];r.inputs[4].default_value=tint[1]
            link(tex,'Fac',r,'Value')
            mult=add('ShaderNodeMixRGB',x+205,440,'Pigment × grain');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
            link(*last,mult,1);link(r,'Result',mult,2); last=(mult,'Color')
    bs=add('ShaderNodeBsdfPrincipled',390,365,'Dry surface');bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.21 if not through else .19
    link(*last,bs,'Base Color')
    if scales:link(bump_prev,'Normal',bs,'Normal')
    shader=(bs,0)
    if through:
        translucent=add('ShaderNodeBsdfTranslucent',390,590,'Daylight through living cells')
        link(*last,translucent,0)
        mix=add('ShaderNodeMixShader',715,460,'Leaf transmission');mix.inputs[0].default_value=through
        link(bs,0,mix,1);link(translucent,0,mix,2);shader=(mix,0)
    outp=add('ShaderNodeOutputMaterial',975,470,'');link(*shader,outp,'Surface')
    return m
earth=mat('01   /   Humus · clay · sandy silt','68432c',.95,[(14,.022,.68),(57,.010,.66),(260,.003,.69)],(.34,1.536))
rock=mat('02   /   Quartz and shale','96816b',.74,[(43,.004,.65),(215,.002,.6)],(.50,1.46))
dirt=mat('03   /   Crumbs and peat','61412c',.92,[(33,.013,.78),(250,.003,.72)],(.22,1.8))
wood=mat('04   /   Buried root bark','845a36',.75,[(67,.004,.65),(205,.002,.38)],(.47,1.45))
leaf=mat('05   /   Fine fescue · young to dry','5f942c',.61,None,through=.37)
forbs=mat('06   /   Meadow leaves · veins','497d22',.51,[(189,.0008,.30)],(.81,1.19),.29)
dry=mat('07   /   Fallen matter','956031',.81,[(148,.001,.38)],(.5,1.38),.18)
class Mesh:
    def __init__(self):self.p=[];self.f=[];self.c=[]
    def pt(self,p,c):
        self.p.append(p);self.c.append(c);return len(self.p)-1
    def obj(self,name,material,col,smooth=True):
        if not self.p:return
        m=D.meshes.new(name);m.from_pydata(self.p,[],self.f);m.materials.append(material)
        ca=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        dat=np.ones((len(self.p),4),'f');dat[:,:3]=self.c;np.clip(dat,0.,1.,out=dat)
        ca.data.foreach_set('color_srgb',dat.ravel())
        m.polygons.foreach_set('use_smooth',np.full(len(self.f),smooth,dtype='?'))
        m.update()
        o=D.objects.new(name,m); col.objects.link(o);o['Appearance']='Pigment / point color attribute, editable in Vertex Paint.'
        log(name,len(self.p),len(self.f));self.__init__();return o
    def tube(self,pts,radii,c,k=5):
        prev=None; b=None
        for j,p in enumerate(pts):
            p=V(p);direc=(V(pts[min(j+1,len(pts)-1)])-V(pts[max(j-1,0)])).normalized()
            if b is None:b=direc.orthogonal().normalized()
            a=direc.cross(b).normalized();b=a.cross(direc).normalized()
            r=radii[j]
            row=[self.pt(tuple(p+(b*cos(i*tau/k)+a*sin(i*tau/k))*r*U(.89,1.11)),c*U(.88,1.10)) for i in range(k)]
            if prev is None:self.f.append(tuple(row[::-1]))
            else:
                self.f.extend([(prev[i-1],prev[i],row[i],row[i-1]) for i in range(k)])
            prev=row
        self.f.append(tuple(prev))
# The cut is an asymmetric solid. Top and bank share the rim vertices.
W=6.24;center=-.366*W; x0=center-W*.554; x1=center+W*.554
def rim(x):return -1.185+.074*sin(x*3.2-.8)+.080*n(x*2,1.627)+.044*n(x*5.83,.87)+.016*n(x*18.2,.72)+.007*n(x*57,1.7)
def foot(x):return .87+.104*n(x*1.32,3.54)+.035*sin(x*4.5)
def relief(x,y):
    r=hypot(x,y*1.16);main= -.145+.037*sin(x*1.69-1.7)+.024*cos(3.22*x+y*2.1)+.026*n(x*2.9,y*2.9,2.4)+.039*n(x*.93,y*.93,.32)+.012*n(x*11.5,y*11.5,.99)
    coarse=.008*n(x*29.5,y*29.5,2.33)+.005*n(x*72.5,y*72.5,2.66)
    contact=-.011-.048*r-.022*fade(.26,.71,r)+.012*n(x*3.4,y*3.4,1.03)*fade(.1,.32,r)
    mound=.039*exp(-((r-.643)**2)/.035)*(.56+.44*cos(math.atan2(y,x)*7+2*r))
    return lerp(contact,main,fade(.32,1.37,r))+mound+coarse
def side(x,d):
    s=rim(x);z=relief(x,s)-d
    bulge=fade(.0,.07,d)*(.028+.035*n(4*x,d*6.35,3.15)+.023*n(12.9*x,d*18,4.2)+.010*n(38*x,d*39,2.17)+.012*sin(1+x*2+d*21)+.005*n(55*x,d*68,.37))
    return x,s+bulge,z
lo=rgb('775035');top=rgb('513621');bot=rgb('91603c');matte=rgb('414115')
def tint(x,y,d=0):
    f=n(x*2.7,y*2.7,d*5+1.34);g=n(x*11,y*11,d*15+4.1)
    de=d+f*.049+g*.016+.056*sin(.5+x*1.82)
    a=fade(.046,.258,de);b=fade(.24,.77,de)
    tone=lerp(lerp(top,lo,a),bot,b)*(1-.12*exp(-((de-.37)/.062)**2)+.085*exp(-((de-.46)/.093)**2))
    if d==0:
        trop=fade(.35,.8,hypot(x,y))*cl(.62+.48*f+.45*g)
        tone=lerp(lo*.84,matte,trop)
    return tone*(1+.19*f+.165*g+rnd(.122))
m=Mesh();nx=486;ny=116;nz=68;step=(x1-x0)/nx
xs=[x0+i*step+(rnd(.32*step) if 0<i<nx else 0) for i in range(nx+1)]
for j in range(ny+1):
    for i,x in enumerate(xs):
        v=(j+(rnd(.31) if j and j!=ny else 0))/ny; y=lerp(rim(x),foot(x),v);z=relief(x,y)
        p=m.pt((x,y,z),tint(x,y))
        if i and j:m.f.append((p-nx-2,p-nx-1,p,p-1))
bottom=-1.064;before=list(range(nx+1));left=[0];right=[nx]
for j in range(1,nz+1):
    row=[]
    for i,x in enumerate(xs):
        t=(j+(rnd(.32) if j<nz else 0))/nz;d=t*(m.p[i][2]-bottom)
        p=side(x,d);k=m.pt(p,tint(*p[:2],d));row.append(k)
        if i:m.f.append((row[-2],k,before[i],before[i-1]))
    before=row;left.append(row[0]);right.append(row[-1])
front=before;prev=[]
for j in range(1,ny+1):
    y=lerp(rim(x0),foot(x0),j/ny); y1=lerp(rim(x1),foot(x1),j/ny)
    a=m.pt((x0,y,bottom),bot);b=m.pt((x1,y1,bottom),bot)
    left.append(a);right.append(b)
endrow=list(range(ny*(nx+1),(ny+1)*(nx+1)))
back=[left[-1]]+[m.pt((x,foot(x),bottom),bot) for x in xs[1:-1]]+[right[-1]]
for i in range(1,nx+1):m.f.append((endrow[i-1],endrow[i],back[i],back[i-1]))
# Triangulated radial fans for the hidden ends and the underside.
def fan(ids,c):
    mid=m.pt(c,bot)
    for j in range(len(ids)):m.f.append((mid,ids[j-1],ids[j]))
fan(left+[j*(nx+1) for j in range(ny,0,-1)],(x0,-.16,-.54))
fan((right+[j*(nx+1)+nx for j in range(ny,0,-1)])[::-1],(x1,-.16,-.54))
fan(front+right[nz+1:]+back[-2:0:-1]+left[:nz:-1],(center,-.1,bottom))
body=m.obj('01   /   Loam · closed bank',earth,bank)
bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
log('bank non-manifold edges',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume());bm.to_mesh(body.data);bm.free()
# Pebbles etc: independently varied icosahedra, not spheres on a plane.
templates=[]
for sub in [1,2]:
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);bm.verts.index_update()
    templates.append(([tuple(v.co) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces]))
    bm.free()
def lump(m,p,vals,c,g=.28,fine=False):
    a=U(-.67,.67);ca,sa=cos(a),sin(a);first=len(m.p);vx,fc=templates[int(fine)]
    for x,y,z in vx:
        e=1+rnd(g);x*=vals[0]*e;y*=vals[1]*e;z*=vals[2]*e
        shade=U(.78,1.136)
        m.pt((p[0]+ca*x+sa*z,p[1]+y,p[2]+ca*z-sa*x),c*shade)
    m.f.extend([(first+a,first+b,first+d) for a,b,d in fc])
palette=list(map(rgb,['ac9471','867b69','826851','725846','412f24','776452','946335','796452','8a6245','8f755b','624b3c','766253']))
for j in range(3):
    for i in range([4400,185,1220][j]):
        x=U(x0+.035,x1-.035);e=R()
        if j<2:
            d=(.008+.865*R()**1.4);x,y,z=side(x,d)
            if j==1:
                r=.005+.034*e**4;c=pick(palette);g=.22
            else:
                r=.003+.018*e**4;c=tint(x,y,d)*U(.61,1.18);g=.39
            rx=r*U(1.05,1.9); ry=r*U(.75,1.4); rz=r*U(.65,1.1)
            y+=ry*U(-.04,.67)
        else:
            y=U(rim(x)+.018,foot(x)-.025)
            if i<435:x=U(-.91,.84);y=U(-.78,.74)
            if hypot(x,y)<.225:continue
            z=relief(x,y)
            r=.0031+.017*e**6;g=.36;c=pick(palette) if R()<.085 else tint(x,y)*U(.72,1.08)
            rx=r*U(1,1.5);ry=r*U(.72,1.45);rz=r*U(.68,1);z-=rz*U(-.15,.63)
        lump(m,(x,y,z),(rx,ry,rz),c,g,r>.021)
    m.obj(['02   /   Crumbled humus','03   /   Rounded shale and grit','04   /   Loose mulch · root shoulder'][j],rock if j==1 else dirt,grav)
# Tapered laterals in the cut. Local distance from the irregular bank face varies, so that roots weave in and out.
def feeder(x,d,r,direction,length,depth,c):
    pts=[];radii=[];branches=[];count=max(5,int(length/.011));p=rnd(10)
    v=direction
    for j in range(count+1):
        t=j/count
        z=relief(x,rim(x))-d
        if z<bottom+.02:break
        a,b,h=side(x,d)
        pts.append((x,b-.007-.009*sin(7*t+p)+.004*n(x*32,d*28)+rnd(.0015),h))
        rad=r*(.04+.96*(1-t)**1.17)
        radii.append(rad)
        if depth and j>0 and j<count*.83 and R()<.17:
            branches.append((x,d,rad*U(.27,.53),v+pick([-1,1])*U(.35,1.17),length*U(.2,.53)*(1-t)**.5,depth-1,c*U(.88,1.12)))
        v+=rnd(.27)-v*.087;v=max(-1.29,min(1.29,v))
        d+=cos(v)*length/count;x+=sin(v)*length/count
    if len(pts)>2:m.tube(pts,radii,c,7 if r>.006 else 4)
    for branch in branches:feeder(*branch)
for j in range(77):
    x=U(x0+.2,x1-.2)
    if j<=5:
        x=[-.07,-.81,.57,-2.89,-4.12,-4.89][j];r=U(.007,.018);l=U(.23,.59);dep=2
    else:
        r=U(.001,.0042);l=U(.056,.272);dep=1
    feeder(x, U(.005,.03),r,rnd(1.23),l,dep,pick([rgb(s) for s in ('89613c','694321','976d42','ad875a','8c6542')])*U(.84,1.15))
m.obj('05   /   Fine roots · receding into loam',wood,fiber)
# Living layer. Folded and twisting leaf ribbons vary by local moisture, tussock size and individual blade.
def hue(x,y):
    q=cl(.57+.36*n(x*2.3,y*2.3,.13)+.26*n(x*6.1,y*6.1,1.32)+rnd(.29))
    return lerp(sap,light,q)*U(.87,1.08)
sap=rgb('136834');light=rgb('84b52d');old=rgb('b99b4b'); straw=rgb('bc9f58');base=rgb('293615')
def safe(x,y):
    a=math.atan2(y,x)
    return fade(.385,.71,hypot(x,y*1.18)+.042*sin(6*a-.47)+.073*n(x*7.6,y*7.6,3))
def vigor(x,y):
    e=cl(.45+.42*n(x*1.54,y*1.54,4.42)+.36*n(x*3.58,y*3.58,.71)+.17*n(x*9,y*9,.22))
    size=.056+.108*e+.061*e**4
    return size*(1+.28*fade(.52,.98,y)+.16*fade(-.85,-1.16,y))*(.61+.39*safe(x,y))
def blade(m,x,y,z,h,w,degree,pitch,dip,drift,color,bold):
    a=degree; rot=rnd(.92);twist=rnd(1.7)
    dx,dy=cos(a)*h,sin(a)*h;p0=len(m.p)
    top=color*U(1.03,1.18)
    if R()<.126:top=lerp(top,old,U(.14,.68))
    lower=lerp(base,color,.25)
    for i,(t,b) in enumerate(((0,.72),(.31,1),(.61,.78),(.852,.365),(1,0))):
        u=t*(pitch+t*dip)
        cx=x+dx*u+drift*h*t*t;cy=y+dy*u;cz=z+h*t*(1-.42*(dip+.20*pitch)*t*t)
        col=[lower,color*.785,color,top,top][i]
        if not b:
            m.pt((cx,cy,cz),col)
            k=len(m.p)-1
            if bold:m.f.extend(((k-3,k-2,k),(k-2,k-1,k)))
            else:m.f.append((k-2,k-1,k))
        else:
            phi=a+rot+twist*t
            ux,uy=sin(phi)*w*b,cos(phi)*w*b
            m.pt((cx-ux,cy+uy,cz),col*.94)
            if bold:m.pt((cx+uy*.44,cy+ux*.44,cz+.07*w*b),col*1.12)
            k=m.pt((cx+ux,cy-uy,cz),col)
            if i:
                if bold:m.f.extend(((k-5,k-4,k-1,k-2),(k-4,k-3,k,k-1)))
                else:m.f.append((k-3,k-2,k,k-1))
bill=0
for band in range(4):
    for j in range([1560,1516,1492,155][band]):
        x=U(x0+.044,x1-.044);a0=rim(x);a1=foot(x)
        if band==3:
            # Isolated older tussocks, not a row of spikes.
            x=pick([-5.24,-4.81,-4.34,-3.59,-3.21,-2.46,-1.64,-1.37,-.86,.61,.77])+rnd(.177)
            y=pick([foot(x)-U(.04,.25),rim(x)+U(.068,.43),rnd(.75)])
        else:y=lerp(a0+.022,a1-.043,(band+R())/3)
        if R()>safe(x,y):continue
        h=vigor(x,y)*U(.75,1.33);width=U(.0028,.0069);c=hue(x,y)
        if band==3:h=U(.142,.334);width*=1.42
        drift=.104+.312*n(x*1.7,y*1.7,.814)
        for j2 in range(I(6,12 if band!=3 else 16)):
            a=R()*tau;r=U(.002,.039)
            bx=x+r*cos(a);by=y+r*sin(a)
            if by<rim(bx)+.002 or by>foot(bx)-.004:continue
            u=U(.48,1.27); px=(1.3-u)*U(.22,.99);dip=U(.07,.79)
            ink=(straw*U(.72,1.06) if R()<.026 else c*U(.84,1.13))
            if band==3 and R()<.32:dip=U(.09,.47);px*=.6
            blade(m,bx,by,relief(bx,by)-.013,h*u+.014,width*U(.65,1.18),a,px,dip,drift,ink,band==3 or (band==0 and r>.026))
            bill+=1
    o=m.obj(['06   /   Fescue · near edge','07   /   Fescue · middle','08   /   Fescue · skyline','09   /   Tall bankside grass'][band],leaf,grass)
log('Grass blades',bill)
# Clusters of low broadleaves. A separate member for the median vein and a softly lobed edge.
def lamina(m,p,a,l,w,lift,dip,c,shape,twist):
    prev=None;sa,ca=sin(a),cos(a)
    rows=[(0,.095),(.23,.49),(.46,.81),(.69,1),(.86,.92),(.955,.65),(1,.31)] if shape==0 else [(0,.067),(.18,.38),(.37,.70),(.57,1),(.77,.83),(.94,.40),(1,.018)]
    bulge=rnd(.21)
    for j,(t,b) in enumerate(rows):
        row=[]
        for u in [-1,-.62,0,.62,1]:
            v=t+.012*sin(t*5*pi+u*7)*abs(u)
            if shape==0:v-=.071*exp(-u**2*4)*t**8
            side=w*(b*u+bulge*sin(t*pi))
            h=lift*l*t-dip*l*t*t+w*b*(abs(u)*.23+u*twist*t)+b*w*.045*sin(24*t+3*u)*u
            x=p[0]+ca*l*v-sa*side;y=p[1]+sa*l*v+ca*side;z=p[2]+h
            mult=.77+.26*sin(t*1.9)+(.19 if u==0 else .00)+(.15 if shape==0 and j==(3 if u else 2) else .00)
            row.append(m.pt((x,y,z),c*mult))
        if prev:
            for i in range(4):m.f.append((prev[i],row[i],row[i+1],prev[i+1]))
        prev=row
cover=Mesh()
for j,(cx,cy) in enumerate([(-5.17,-.94),(-4.66,-.27),(-4.02,-1.0),(-3.74,.48),(-3.22,-.68),(-2.16,-.86),(-1.83,.42),(-1.05,-1.04),(-.68,-.22),(.37,-.61),(.72,.28)]):
    for k in range(I(9,23)):
        x,y=cx+rnd(.22),cy+rnd(.17)
        if not rim(x)+.012<y<foot(x)-.05 or R()>safe(x,y):continue
        z=relief(x,y); h=U(.071,.152)
        a=[x,y,z-.019];b=[x+rnd(.042),y+rnd(.042),z+h]
        c=lerp(rgb('398335'),rgb('6fa82e'),R())*U(.77,1.06)
        cover.tube([a,[.5*(x+b[0])-.014,.5*(y+b[1]),z+h*.47],b],[.002,.0017,.0016],c*.74,4)
        q=R()*tau;w=U(.026,.054);lift=U(.12,.66)
        for l in range(3):
            lamina(m,b,q+tau/3*l+rnd(.16),w*U(.85,1.2),w*.48,lift+rnd(.26),U(.09,.36),c,0,rnd(.57))
m.obj('10   /   Clover · trefoils',forbs,broad)
for j in range(45):
    x=U(x0+.18,x1-.18);y=U(rim(x)+.065,foot(x)-.03)
    if R()>safe(x,y):continue
    z=relief(x,y)-.007
    c=lerp(rgb('45821d'),rgb('79a93a'),R())*U(.74,1.04)
    for j2 in range(I(6,12)):
        lamina(m,(x,y,z),R()*tau,U(.09,.202),U(.012,.036),U(.69,1.89),U(.37,.73),c*U(.85,1.14),1,rnd(.84))
m.obj('11   /   Ribwort · rolled margins',forbs,broad)
for cx,cy in [(-5.26,.36),(-4.67,-.74),(-4.16,-.87),(-3.82,.31),(-3.24,-.62),(-1.59,-.93),(-1.08,.74),(-.7,-.28),(.71,.38)]:
    for j in range(I(3,8)):
        x,y=cx+rnd(.141),cy+rnd(.068)
        if R()>safe(x,y):continue
        z=relief(x,y);h=U(.201,.391);h*=.79 if cx<-1.34 and cx>-5 else 1.0
        a=R()*tau;offx=U(.021,.106)*cos(a);offy=U(.017,.08)*sin(a);c=lerp(rgb('7c9e34'),rgb('bfaa57'),R())
        ps=[(x+offx*t*t,y+offy*t*t,z-.012+h*t) for t in (0,.36,.69,.79,.83,.89,.95,1)]
        cover.tube(ps,[.00163,.0015,.0012,.00116,.001,.001,.0008,.00042],c*.85,4)
        for i in range(16):
            t=.782+.215*i/16;a1=i*2.4
            p=(x+offx*t*t+.004*cos(a1),y+offy*t*t+.004*sin(a1),z-.012+h*t)
            lump(m,p,(.002,.002,.009),c*U(.89,1.14),.14,False)
cover.obj('12   /   Petioles and flowering stems',forbs,broad)
m.obj('13   /   Seed heads',forbs,grass)
for j in range(310):
    x,y=U(x0+.12,x1-.12),U(-1.05,.74)
    if j<108:
        a=R()*tau;r=U(.21,.85);x,y=r*cos(a),.87*r*sin(a)
    if hypot(x,y)<.23:continue
    z=relief(x,y)+.004
    c=pick([rgb(s) for s in ('65441e','8c5921','865a29','93723a','bf853c')])*U(.66,1.09)
    lamina(m,(x,y,z),R()*tau,U(.019,.094),U(.005,.022),U(.15,.54),U(.13,.49),c,1,rnd(.81))
m.obj('14   /   Weathered leaf litter',dry,fiber)
# Orthographic front, all formats share the same ground width. Camera optical axis pitched 16 degrees down.
def camera(name,w,h,scale,target,direction,par=rig):
    data=D.cameras.new(name);data.type='ORTHO';data.ortho_scale=scale*max(1,h/w);data.clip_start=.01;data.clip_end=75;data.display_size=.36
    o=D.objects.new(name,data);par.objects.link(o)
    o.location=V(target)+V(direction).normalized()*18
    o.rotation_euler=(-V(direction)).to_track_quat('-Z','Y').to_euler();o['Frame W']=w;o['Frame H']=h
    return o
ang=radians(16);d=(0,-cos(ang),sin(ang));up=V((0,sin(ang),cos(ang)))
G=1.023
def ortho(name,w,h,anchor):
    return camera(name,w,h,W,V((center,0,0))+up*(W*h/w*.5-anchor),d)
strip=ortho('01   /   Edge · 2340 × 660',2340,660,G)
ph=[]
for w,h in [(390,844),(360,640),(430,932)]:
    ph.append(ortho('02   /   Profile · %s × %s'%(w,h),w,h,G))
close=camera('03   /   Collar · 1620 × 1080',1620,1080,2.57,(-.34,-.28,-.081),(.36,-.92,.792))
cut=camera('04   /   Bank · 1620 × 1080',1620,1080,1.62,(-3.99,-.86,-.235),(-.194,-.86,.346))
study=camera('05   /   Volume · 2160 × 945',2160,945,8.24,(center,-.09,-.445),(.33,-1,.53))
def lamp(name,source,pos,power,color,angle):
    data=D.lights.new(name,source);o=D.objects.new(name,data);rig.objects.link(o);o.location=V((center,0,0))+V(pos);o.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
    data.energy=power;data.color=color
    if source=='SUN':data.angle=radians(angle)
    else:data.shape='DISK';data.size=angle
    return o
lamp('Key   /   Midday break','SUN',(-3.7,-2.2,5.38),3.03,(1,.88,.665),6.8)
lamp('Bounce   /   Cut face','AREA',(0,-3.3,-.52),67,(1,.88,.714),4.65)
lamp('Sky   /   Open field','AREA',(1.2,-4,4.6),344,(.83,.91,1),5.7)
lamp('Rim   /   Transmitted light','AREA',(1.4,2.35,2.7),392,(1,.91,.69),4.8)
world=D.worlds.new('High cloud');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.62,.777,1,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45;S.world=world
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.025;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=1;S.cycles.transmission_bounces=1
S.render.film_transparent=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.color_depth='8';S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.16
S.render.resolution_x=strip['Frame W'];S.render.resolution_y=strip['Frame H']; S.camera=strip;S.render.filepath='//Verge-Edge.png'
for ar in bpy.context.screen.areas:
    if ar.type=='VIEW_3D':
        sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=11;sp.overlay.show_overlays=False
        sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.studio_light='paint.sl';sp.shading.color_type='VERTEX';sp.shading.show_specular_highlight=False;sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
        sp.shading.background_type='VIEWPORT';sp.shading.background_color=(.109,.148,.163)
S['Grass blades']=bill
S['Ground center X']=center
for i,c in enumerate([strip,*ph,close,cut,study]):
    marker=S.timeline_markers.new(c.name,frame=i+1);marker.camera=c
# Use manual camera selection, not timeline-bound camera switching with stale aspect ratio.
S.timeline_markers.clear()
text=D.texts.new('READ ME   /   Verge')
text.write("""ANUXEVE   /   VERGE
Independent 3D edge for a portrait profile. World units are metres. No tree, screenshot or UI in this file.
Append the VERGE collection as a unit. Its world origin (0, 0, 0) is the planting collar, 86.6% across the profile from the left.
The soil grades into a lightly worn patch; roots in the cut are buried filaments, not a replacement trunk.
All 3D surfaces are meshes. Edit a layer in Edit Mode, or use Vertex Paint on Pigment to colour it.
Select the camera in the STUDIO collection and use Ctrl + Numpad 0, then match Output dimensions to its name.
The first camera renders the bottom 110 pt of a 390 pt wide phone at 6x, with RGBA above the blades.
The three profile cameras are transparent full-height frames. 03–05 show the collar, a soil detail and the back-to-front depth.
Profile ground is bottom-pinned; scale it by width rather than stretching it in height.
No linked files, add-ons, simulation cache, downloads or scripts required. Render with F12 (Cycles).
""")
filepath=prod/'Anuxeve-Verge.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(filepath),compress=True)
log('saved',filepath.stat().st_size)
