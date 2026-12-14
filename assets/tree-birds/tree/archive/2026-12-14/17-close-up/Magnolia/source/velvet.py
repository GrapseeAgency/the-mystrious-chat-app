"""Magnolia × soulangeana / Velvet · at the edge of the leaf and bud.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='e658cf400605f18546de90fc144ef4a512cf9b5317e5294588203b9b1eb7e734'
REF='c75744472b97fbc2785132b5da1ce300d39b78d3'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('Circlet')
t0=time.time()
def log(*a): print('VELVET',round(time.time()-t0,2),*a,flush=True)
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

assert not (OUT/'Magnolia-Velvet.blend').exists()
book={'input_sha256':CHECK,'input_commit':REF,'form':'Velvet','organs':{},'stations':{},'total':{}}
def scale(t,v,w,k,x,y):return vec(t,'SCALE',v,w,k,x,y)
def hook(t,mat,swatch):
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    bind(t,bs,'Base Color',swatch)
    return bs
def stitch(layer,q):
    """Catmull-Rom on a sampled inherited half-scale, with clamped ghosts."""
    i=np.floor(q).astype(int).clip(0,len(layer)-2)
    v=q-i
    v=v.reshape((-1,)+(1,)*(layer.ndim-1))
    a,b,c,d=layer[np.maximum(i-1,0)],layer[i],layer[i+1],layer[np.minimum(i+2,len(layer)-1)]
    return b+.5*v*(c-a+v*((2*a-5*b+4*c-d)+v*(3*b-a-3*c+d)))
def scales():
    # Both existing stipule objects stay in their original instance slots.
    # Their xyz profile, orientation and opening action are inherited.
    m=mat('Velvet / tawny stipule',(.217,.116,.06),.749,.198)
    t=m.node_tree
    xyz=node(t,'ShaderNodeTexCoord','Velvet surface',-1800,50).outputs['Object']
    low=field(t,'Scale heel',-1530,453);edge=field(t,'Rolled seam',-1470,84)
    stem=vec(t,'MULTIPLY',xyz,(.108,1.,1.),'Following the nap',-1540,-273)
    strip=noise(t,stem,1209,2.45,'Light and dark fibres',-1296,-313)
    fleck=noise(t,xyz,1415,2,'Dapple',-1291,-731)
    phase=field(t,'Scale age',-940,440)
    base=mix(t,phase,(.282,.215,.101,1),(.19,.099,.042,1),'Late cinnamon',-810,152)
    axil=mix(t,low,base,(.132,.087,.05,1),'Heavier basal scales',-634,293)
    lift=mix(t,edge,axil,(.319,.173,.072,1),'Thinner margin',-430,202)
    fur=mix(t,ramp(t,strip,.19,.83,0.,1.,'Chevron lines',-935,-280),(.32,.32,.26,1),(1.72,1.68,1.44,1),'Flaxen lines',-670,-264)
    bs=hook(t,m,mix(t,.92,lift,fur,'Lying hairs',-210,39,'MULTIPLY'))
    relief(bs,plus(t,fleck,strip,'Short fur',-309,-371),.48,.000127,'Corded nap')
    hairs=[mat('Velvet / '+q,c,.78,.3) for q,c in [('honey',(.407,.291,.181)),('silver',(.548,.461,.367)),('dusk',(.28,.178,.081))]]
    for k in [m]+hairs:
        t=k.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Sheen Roughness'].default_value=.41
        bs.inputs['Specular IOR Level'].default_value=.25
    for idx,sgn in enumerate([1.,-1.]):
        o=bank.objects['Stipule '+('AB'[idx])+' • paired protection']
        base=o.data;assert len(base.vertices)==165 and not base.shape_keys
        assert len(o.modifiers)==1 and o.modifiers[0].type=='SOLIDIFY'
        # Preserve the intact former 15x11 donor block for manual review.
        base.use_fake_user=True
        q=ar(base.vertices).reshape(15,11,3)
        R,H=43,31
        xyz=stitch(stitch(q,np.linspace(0,14,R)).transpose(1,0,2),np.linspace(0,10,H)).transpose(1,0,2)
        X,U=np.meshgrid(np.linspace(0.,1.,R),np.linspace(0.,1.,H),indexing='ij')
        edge=1-smooth(np.minimum(U,1-U)*11.48)
        heel=1-smooth(X/.27)
        # Both halves bend together into a crooked winter point. The seam
        # margin is long and ragged, not a line painted down the middle.
        xyz[:,:,1]+=.00041*np.sin(X*4.38)*X+.00019*np.sin(X*10.25+.7)*X*(1-X)
        xyz[:,:,2]+=.00048*X**2-.00032*np.sin(X*4.21)*X
        xyz[:,:,0]+=.00022*np.sin(6.94*X+9.03*U+idx)*np.sin(X*pi)
        tangent=normalized(np.gradient(xyz,axis=0));across=normalized(np.gradient(xyz,axis=1))
        normal=normalized(np.cross(across,tangent))*sgn
        lift=.000097*np.sin(18.3*U+2.7*X+idx)+.000049*np.sin(38.7*U+1.03*np.sin(X*7))
        lift+=.000126*edge*(.71+.29*np.sin(X*31+idx))
        xyz+=normal*(lift*np.sin(pi*X)**.57)[:,:,None]
        xyz[0]=stitch(q[0],np.linspace(0,10,H))
        tangent=normalized(np.gradient(xyz,axis=0));across=normalized(np.gradient(xyz,axis=1))
        normal=normalized(np.cross(across,tangent))*sgn
        # Outer layer and folded 0.11 mm rim.
        J=R*H;verts=list(xyz.reshape(-1,3));verts.extend((xyz-normal*.00011).reshape(-1,3))
        faces=[];roles=[]
        for i in range(R-1):
            for j in range(H-1):
                u=i*H+j
                f=[u,u+1,u+H+1,u+H]
                if idx:f=f[::-1]
                faces.extend([f,[v+J for v in f[::-1]]]);roles.extend([0,0])
        loop=list(range(H))+list(range(2*H-1,J,H))+list(range(J-2,J-H-1,-1))+list(range(J-H*2,0,-H))
        if idx:loop.reverse()
        for a,b in zip(loop,loop[1:]+loop[:1]):
            faces.append([a,b+0,b+J,a+J][::-1]);roles.append(0)
        # Each hair grows from one of the two triangles of a donor quad.
        # The true root is just within its skin so it cannot float at the join.
        rng=np.random.default_rng(68031+idx*781)
        count=2271 if idx==0 else 2327;roots=[]
        for i in range(count):
            r=float(rng.uniform(.011,.999));q=float(rng.uniform(.001,.999))
            h=r*(R-1);w=q*(H-1);a=int(h);b=int(w)
            dh=h-a;dw=w-b;corner=a*H+b
            v=xyz[a,b]
            if dh+dw<1:pos=v*(1-dh-dw)+dh*xyz[a+1,b]+dw*xyz[a,b+1]
            else:pos=xyz[a+1,b+1]*(dh+dw-1)+(1-dh)*xyz[a,b+1]+(1-dw)*xyz[a+1,b]
            n=normal[a,b];t=tangent[a,b];side=across[a,b]
            direction=.18*sin(11*q+8*r)+rng.normal(0,.155)
            offset=(.16+.68*rng.beta(2.,3.)+.24*r**4)
            flow=normalized(t+side*direction+n*offset)
            length=rng.uniform(.000405,.001015)*(1.+.365*r**3)
            width=rng.uniform(.000016,.000044)
            half=normalized(side+n*rng.normal(0,.235))*width
            mid=pos+flow*(.47*length)+n*(.066*length)
            end=pos+flow*length+side*rng.normal(0,.000085)
            root=pos-n*.000041;u=len(verts)
            verts.extend([root-half,root+half,mid+.61*half,mid-.61*half,end])
            role=int(rng.choice([1,2,3],p=[.41,.40,.19]))
            faces.extend([[u,u+1,u+2,u+3],[u+3,u+2,u+4]]);roles.extend([role,role])
            roots.append((u,corner,dh,dw))
        live=bpy.data.meshes.new('Velvet / half '+('AB'[idx])+' • folded skin and fibres')
        live.from_pydata(verts,[],faces);live.update()
        for k in [m]+hairs: live.materials.append(k)
        live.polygons.foreach_set('material_index',np.asarray(roles,dtype='i'))
        live.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype='?'))
        o.modifiers.clear();o.data=live
        for key,pattern in [('Scale heel',heel),('Rolled seam',edge),('Scale age',smooth(X/.84))]:
            add(o,key,np.r_[pattern.reshape(-1),pattern.reshape(-1),np.zeros(count*5)])
        values=np.zeros((len(verts),3))
        for u,c,dr,dq in roots:values[u]=[c+1,dr,dq]
        add(o,'Velvet root',values)
        o['Parent profile']=base.name;o['Surface grid']=[R,H]
        o['Hairs']=count
        book['organs'][o.name]=dict(grid=[R,H],skin_vertices=2*J,fibres=count,vertices=len(verts),source=base.name)
        log(o.name,count,len(faces))

def scar(sc):
    ob=next(o for o in sc.objects if o.name.endswith('Circlet • stipule rings and leaf scars'))
    # The axes of the old seat remain tied to the surviving stem contact and
    # shoot wind. Rearrange its tissue instead of adding a decal or free dot.
    st=attr(ob,'Station').astype(int);normal=xyz(ob,'Across');cross=xyz(ob,'Crossing')
    height=attr(ob,'Relief');copper=attr(ob,'Copper edge');bundle=attr(ob,'Bundle')
    shape=attr(ob,'Broken face')
    rng=np.random.default_rng(29102+(sc==p)*478)
    recorded=[]
    for i in np.unique(st):
        here=np.flatnonzero(st==i);assert len(here)==1795
        band=here[:576];seat=here[576:];assert len(seat)==1219
        v=np.repeat(np.arange(8),72);q=np.tile(np.arange(72),8)*(2*pi/72)
        swell=1+.122*np.sin(q*5+2.65*i)+.068*np.sin(q*11-.72*i)
        cross[band,2]+=.000093*np.sin(q*9+1.42*i)+.000064*np.sin(q*3.13-1.15*i)*np.sin(q*.5)
        height[band]*=swell
        copper[band]*=np.clip(.43+.28*np.sin(q*3+.432*i)+.17*np.sin(8*q+.25*v)+rng.normal(0,.113,len(band)),.04,.862)
        d=np.r_[0.,np.repeat(np.arange(1,22)/21.,58)]
        angle=np.r_[0.,np.tile(np.arange(58),21)*2*pi/58]
        # A low, sloping shield. Vein endings break into irregular groups
        # across the scar rather than forming a dark arc under two dots.
        x=d*np.cos(angle)
        x*=1+.053*np.sin(5*angle+1.76*i)+.017*np.cos(11*angle+i)
        z=d*np.sin(angle)
        z=(.708+.085*np.sin(1.328*i)-.141*z)*z+.194*x*x+.116*x*np.sin(.782*i+.2)+.046*d*np.sin(5*angle+i)+.024*d*np.sin(9*angle)
        adjustment=.66+.09*np.sin(1.1*i)
        original_side=np.einsum('ij,ij->i',cross[seat],normal[seat])
        size=np.ptp(original_side)*.489
        cross[seat]=normal[seat]*(x*size)[:,None]
        cross[seat,2]=z*size*adjustment+.00003*np.sin(angle*13+i)*d
        weight=np.zeros_like(d);comp=np.zeros_like(d)
        n=0
        shift=rng.uniform(-.097,.068)
        for x0 in np.linspace(-.59,.548,5)+rng.normal(0,.039,5):
            z0=.096*np.sin(5.3*x0+i)-.101+.16*x0**2+shift
            u=rng.uniform(.047,.075);v=rng.uniform(.105,.181)
            for j in range(int(rng.integers(2,5))):
                nx=x0+.052*rng.normal();nz=z0+.129*rng.normal()
                lean=rng.uniform(-.57,.41)
                w=np.exp(-(((x-nx)+(z-nz)*lean)/u)**2-((z-nz)/v)**2)
                weight=np.maximum(weight,w*rng.uniform(.41,.917));comp+=w
                n+=1
        rip=np.cos(7*angle+.2*i)*.035+np.sin(13*angle-.5*i)*.035
        split=np.maximum(0,np.sin(17*angle+1.1*i+.27*np.cos(31*angle)))**8
        roll=np.exp(-((d-.778-rip)/.096)**2)
        heel=.000225+.000036*(np.sin(3*angle+i)*d)+.000029*np.sin(21*angle)*d*d
        mark=.000077*weight+.000024*np.clip(comp,0,1)
        height[seat]=heel+.000076*roll-.000057*split*roll-.000348*smooth((d-.772)/.221)-mark
        shape[seat]=1-smooth((d-.605-rip)/.24)
        bundle[seat]=np.clip(.704*weight+.053*comp,0,.715)
        recorded.append(dict(station=int(i),vessels=n,width_mm=float(np.ptp(x)*size*1000),height_mm=float(np.ptp(cross[seat,2])*1000)))
    for name,val in [('Bundle',bundle),('Relief',height),('Copper edge',copper),('Crossing',cross),('Broken face',shape)]:add(ob,name,val)
    book['stations'][sc.name[:2]]=recorded
def patina():
    m=bpy.data.materials['Node • mottled cork'];t=m.node_tree;ns=t.nodes
    ns['Darker traces'].inputs[2].default_value=(.091,.042,.015,1)
    ns['Pale tissue dries'].inputs[1].default_value=(.485,.278,.121,1)
    ns['Pale tissue dries'].inputs[2].default_value=(.259,.134,.065,1)
    ns['When the petiole parts'].inputs[1].default_value=(.19,.137,.065,1)
    ns['Stipular halo'].inputs[1].default_value=(.164,.105,.051,1)
    ns['Stipular halo'].inputs[2].default_value=(.424,.272,.139,1)
    flake=ramp(t,ns['Pores'].outputs['Fac'],.23,.783,0.,1.,'Grain',48,-964)
    tint=mix(t,flake,(.516,.455,.372,1),(1.57,1.38,1.19,1),'Cork flecks',499,-311)
    bs=hook(t,m,mix(t,.885,ns['Burr'].outputs[0],tint,'Dried tissue',775,-380,'MULTIPLY'))
    relief(bs,flake,.43,.000108,'Cambium chips')
def collar_form(sc):
    # The inner edge of the pressure roll is shallower than the outer lip.
    # Work on the live union field, after age and wind, never on the wood cages.
    arms=sorted([o for o in sc.objects if o.get('support')=='trunk' and 'V67 ID' in o],key=lambda x:x['V67 ID'])
    assert len(arms)==10
    for k,arm in enumerate(arms):
        t=arm.modifiers[-1].node_group;ns=t.nodes
        assert arm.modifiers[-1].name=='Union • contact with trunk'
        assert ns['Union rise'].inputs['Value'].links[0].from_node==ns['Rise']
        phase=2.39996*k+.536
        normal=ns['Branch surface'].outputs[0]
        local=vec(t,'DOT_PRODUCT',normal,(.809*cos(phase),.809*sin(phase),.587),'Angle around the branch',-1084,-1278)
        crease=mathn(t,'SINE',plus(t,prod(t,local,4.271,'Across the collar',-824,-1239),phase,'Family',-589,-1240),0,'Sinuous roll',-340,-1259)
        chip=mathn(t,'SINE',prod(t,local,12.277,'Uneven lip',-799,-1489),0,'Around the rim',-569,-1497)
        knee=plus(t,.298,plus(t,prod(t,.092,crease,'Wider underneath',-64,-1278),prod(t,.029,chip,'Local wave',-47,-1527),'Asymmetry',241,-1428),'Inner edge',462,-1427)
        dist=mathn(t,'ABSOLUTE',sub(t,ns['Taper'].outputs[0],knee,'Location on live branch',690,-1401),0,'Width of cleft',899,-1368)
        curve=ramp(t,dist,.011,.213,1.,0.,'A soft trough',1112,-1452)
        allowance=ramp(t,local,-.84,.72,.133,.268,'Yield with the grain',872,-1716)
        ratio=prod(t,curve,allowance,'Local loss of rise',1329,-1430)
        area=prod(t,ratio,att(t,'The heel',1153,-1874),'Visible fold',1476,-1790)
        before=ns['Unswollen wood'].outputs['Geometry']
        folded=store(t,before,'Velvet crease',area,1267,-876)
        bind(t,ns['Union rise'],'Geometry',folded)
        movement=prod(t,ns['Rise'].outputs[0],sub(t,1.,area,'Residual rise',1617,-1379),'Bark turns in',1767,-1188)
        bind(t,ns['Union rise'],'Value',movement)
        assert all(x.is_valid for x in t.links)
        book['organs'][arm.name]=dict(phase=phase,maximum_fraction=.268)
def bark():
    m=bpy.data.materials['Bark • silver umber'];t=m.node_tree;ns=t.nodes
    pos=ns['Bark position'].outputs['Object']
    early=ns['Stem in youth'].outputs[0]
    stretches=vec(t,'MULTIPLY',pos,(1.,1.,.161),'Along fibres',-2248,-3050)
    cross=vec(t,'MULTIPLY',pos,(.371,.371,1.2),'Across fibres',-2248,-3490)
    grain=noise(t,stretches,1755,3.0,'Fine summer lines',-2000,-3023)
    scrape=noise(t,cross,1018,3.76,'Shallow cuts',-1996,-3380)
    cloud=noise(t,pos,181,4.3,'Soft smoke',-2006,-3820)
    mottled=mix(t,ramp(t,cloud,.21,.791,0,1,'Light and shade',-1760,-3828),
        (.049,.033,.016,1),(.411,.268,.131,1),'Auburn twig',-1503,-3594)
    olive=mix(t,ramp(t,grain,.29,.71,0,1,'Stripes',-1760,-2935),(.537,.46,.31,1),(1.536,1.629,1.497,1),'Longitudinal rays',-1503,-3150)
    rind=mix(t,.84,mottled,olive,'Flush streaks',-1144,-3424,'MULTIPLY')
    pale=ramp(t,scrape,.649,.738,0,1,'Lenticels',-1760,-3461)
    ink=mix(t,pale,rind,(.491,.381,.224,1),'Cork pores',-919,-3607)
    child=mix(t,prod(t,.734,early,'Juvenile stem',-847,-2984),ns['Worn ridge'].outputs[0],ink,'Juvenile flecks',-594,-3095)
    # A broken compression line, local to the limb and guided by the
    # inherited live distance field. Its arc expands with the branch.
    apron=ns['Flare tint'].outputs['Fac'];ring=ns['Pushed cork'].outputs['Fac']
    dark=field(t,'Parent gap',-1946,-4849);ridge=field(t,'Union rise',-1957,-5126)
    size=mx(t,ridge,.00002,'Growing roll',-1741,-5069)
    rd=div(t,dark,size,'Relative breadth',-1480,-4850)
    chipped=noise(t,pos,73.5,3.14,'Grey tissue',-1773,-4520)
    ripple=plus(t,rd,prod(t,chipped,.614,'Bent grain',-1466,-4441),'Wrinkled lip',-1194,-4547)
    wrinkle=mathn(t,'ABSOLUTE',sub(t,ripple,1.351,'A narrow valley',-952,-4715),0,'Both sides',-738,-4688)
    line=prod(t,ramp(t,wrinkle,.042,.261,1,0,'Rolled crease',-434,-4559),ramp(t,apron,.008,.170,0,1,'Heels only',-432,-4909),'Fold',-149,-4607)
    compression=field(t,'Velvet crease',-993,-5358)
    line=mx(t,prod(t,line,.41,'Inner edge',180,-4701),prod(t,ramp(t,compression,.002,.238,0,1,'Folded cork',-458,-5305),ramp(t,apron,.008,.124,0,1,'Living branch',-452,-5630),'Through the cleft',-182,-5335),'Inside the rolling joint',416,-4916)
    pressure=prod(t,ramp(t,chipped,.235,.731,0,1,'Broken colour',-986,-4250),ring,'Cork wave',-519,-4096)
    growth=mix(t,pressure,child,(1.498,1.164,.878,1),'Bark at junction',-121,-4123,'MULTIPLY')
    folded=mix(t,line,growth,(.421,.383,.314,1),'Compression line',212,-4203,'MULTIPLY')
    bs=hook(t,m,folded)
    relief(bs,prod(t,early,plus(t,grain,pale,'Dimpled',268,-3834),'Skin only',556,-3717),.33,.000119,'Lenticel relief')
    relief(bs,sub(t,pressure,line,'Roll and cleft',672,-4257),.442,.000916,'Cork at the branch')

def winter():
    for k in ['Perule • backlit fibres','Perule • silver hairs','Bud • soft silver casing']:
        m=bpy.data.materials[k];t=m.node_tree
        tex=node(t,'ShaderNodeTexCoord','Perule profile',-1756,-599).outputs['Object']
        axes=vec(t,'MULTIPLY',tex,(1.,1.,.156),'Tipwards',-1490,-641)
        nap=noise(t,axes,1653,3.81,'Bands of hairs',-1210,-790)
        sun=noise(t,tex,201,2.37,'Warm and cool',-1202,-280)
        white=mix(t,ramp(t,nap,.26,.756,0,1,'Tufts',-902,-812),(.092,.046,.018,1),(.687,.555,.421,1),'Tobacco and parchment',-572,-720)
        second=mix(t,ramp(t,sun,.299,.715,0,1,'Soft mottling',-952,-388),(.665,.539,.392,1),(1.31,1.36,1.41,1),'Wintry haze',-573,-284)
        bs=hook(t,m,mix(t,.744,white,second,'New winter hues',-237,-400,'MULTIPLY'))
        bs.inputs['Sheen Weight'].default_value=.285
        bs.inputs['Roughness'].default_value=.74
        relief(bs,nap,.51,.000149,'Short dense hairs')
    # Smooth lighting on the woody base and casing but not the tapered hairs.
    for o in bank.objects:
        if not o.name.startswith('Bud ') or 'casing and spur' not in o.name:continue
        for f in o.data.polygons:
            if f.material_index in [0,1]: f.use_smooth=True
def blade_material(m):
    t=m.node_tree;ns=t.nodes
    uv=ns['Texture Coordinate'].outputs['UV']
    scaled=vec(t,'MULTIPLY',uv,(1.,.736,1.),'Oblong lamina',-2914,-2705)
    patch=node(t,'ShaderNodeTexNoise','Wandering areoles',-2701,-2761,('Vector',scaled),('Scale',9.7),('Detail',3.2))
    dye=noise(t,scaled,14.5,3.4,'Thicker and thinner',-2581,-3586)
    pigment=ramp(t,dye,.262,.749,0.,1.,'Patches',-2046,-3342)
    centre=diff(t,patch.outputs['Color'],(.5,.5,.5),'Across the vein',-2355,-2911)
    folded=sumv(t,scaled,scale(t,centre,.036,'Slight bend',-2174,-2894),'Interveinal pocket',-1937,-2942)
    cells=node(t,'ShaderNodeTexVoronoi','Fine looped veins',-1680,-2946);cells.voronoi_dimensions='2D';cells.feature='DISTANCE_TO_EDGE'
    bind(t,cells,'Vector',folded);bind(t,cells,'Scale',31.8)
    net=ramp(t,cells.outputs['Distance'],.009,.062,1.,0.,'Pale loops',-1394,-2860)
    old=ns['Pale reverse'].outputs[0]
    hue=mix(t,pigment,(.586,.661,.45,1),(1.38,1.312,1.44,1),'Green lamina',-1353,-3416)
    natural=mix(t,.65,old,hue,'Tissue density',-967,-3381,'MULTIPLY')
    visible=prod(t,net,plus(t,prod(t,pigment,.379,'Translucent margin',-1429,-3727),.065,'Paler patches',-1092,-3815),'Small capillaries',-713,-2859)
    raised=mix(t,visible,natural,(1.65,1.30,1.11,1),'Smaller veins',-483,-3200,'MULTIPLY')
    bs=hook(t,m,raised)
    bind(t,bs,'Emission Color',raised)
    bind(t,ns['Diffuse through thin tissue'],0,raised)
    back=ns['Lower side'].outputs['Backfacing']
    glaze=plus(t,.038,prod(t,back,.162,'Pale down',-1230,-4138),'Unequal surfaces',-860,-4092)
    bind(t,bs,'Sheen Weight',glaze)
    relief(bs,prod(t,net,dye,'Tertiary veins',-721,-3690),.304,.000164,'Areole edges')
def stalk_tissue():
    # The petiole remains part of the blade donor. Grain follows its axis
    # and the late colour reads the very same instance field as the lamina.
    read=bpy.data.materials['Blade 04 • chlorophyll to ochre'].node_tree.nodes['Autumn cover']
    for k in ('Petioles • olive','Midrib • pale sap'):
        darker=k.startswith('Petioles')
        m=bpy.data.materials[k];t=m.node_tree
        bs=t.nodes['Principled BSDF'];base=tuple(bs.inputs['Base Color'].default_value)
        q=node(t,'ShaderNodeTexCoord','Near the vein',-2110,178).outputs['Object']
        aligned=vec(t,'MULTIPLY',q,(.163,1.,1.),'Lengthwise fibres',-1851,162)
        fibres=noise(t,aligned,2855.,2.36,'Fine channels',-1553,169)
        mottled=noise(t,q,497.3,3.37,'Broken sap colour',-1549,-383)
        speck=ramp(t,mottled,.292,.737,0.,1.,'Pinpoints of light',-1225,-221)
        grain=ramp(t,fibres,.244,.772,0.,1.,'Long ridges',-1225,162)
        growth=node(t,'ShaderNodeAttribute','Same autumn as its leaf',-1304,552)
        growth.attribute_type=read.attribute_type;growth.attribute_name=read.attribute_name
        aging=ramp(t,growth.outputs['Fac'],.057,.896,0.,.71,'Paler at release',-1052,475)
        old=(.269,.126,.042,1.)if darker else (.519,.331,.145,1.)
        living=mix(t,aging,base,old,'Late warmth',-793,442)
        pale=mix(t,speck,(.73,.92,.91,1.),(1.47,1.12,.913,1.),'Ochre flecks',-960,-267)
        stripe=mix(t,grain,(.525,.632,.485,1.),(1.75,1.46,1.21,1.),'Sap lines',-955,129)
        tissue=mix(t,.784,stripe,pale,'Stalk surface',-677,-63,'MULTIPLY')
        color=mix(t,.784,living,tissue,'The joined petiole',-421,189,'MULTIPLY')
        hook(t,m,color)
        if 'Diffuse through thin tissue' in t.nodes:bind(t,t.nodes['Diffuse through thin tissue'],0,color)
        relief(bs,grain,.291,.000033 if darker else .000015,'Petiole grain')
def leaf_edges():
    # Use one extra, editable, pin-at-base field. The donor's original UV,
    # animated vertices, petiole, pigments and wind channels remain intact.
    t=newgeom('Velvet / blade edge relief')
    old=node(t,'NodeGroupInput','Soft wax margin',-1680,301).outputs[0]
    pos=node(t,'GeometryNodeInputPosition','Living leaf',-1905,-114).outputs[0]
    comp=node(t,'ShaderNodeSeparateXYZ','Along the midrib',-1633,-90,(0,pos))
    phase=att(t,'Blade phase',-1658,-508)
    edge=ramp(t,mathn(t,'ABSOLUTE',comp.outputs[1],0,'Away from petiole',-1283,-124),.005,.04,0.,1.,'Along sides',-1008,-70)
    near=ramp(t,comp.outputs[0],.027,.071,0.,1.,'Stalk stays attached',-1044,97)
    tip=prod(t,edge,near,'Vein margin',-719,17)
    wave=plus(t,plus(t,prod(t,comp.outputs[0],185,'Along length',-1358,-740),prod(t,comp.outputs[1],48.5,'Natural tilt',-1300,-1013),'Small bends',-874,-910),phase,'Every leaf differs',-647,-721)
    curl=mathn(t,'SINE',wave,0,'Ruffling',-403,-748)
    minor=mathn(t,'SINE',prod(t,wave,1.673,'At the tip',-653,-1226),0,'Smaller folds',-348,-1226)
    folds=plus(t,prod(t,curl,.00117,'Fold height',-169,-694),prod(t,minor,.00051,'Rim height',-119,-1009),'Fine ripples',139,-877)
    value=prod(t,tip,folds,'Compress at petiole',345,-344)
    move=node(t,'ShaderNodeCombineXYZ','Lamina normal axis',674,-313,(2,value)).outputs[0]
    q=node(t,'GeometryNodeSetPosition','Leaf undulation',927,395,('Geometry',old),('Offset',move))
    node(t,'NodeGroupOutput','Lamina and veins',1156,393,(0,q.outputs[0]))
    for i in range(16):
        o=bank.objects['Blade %02d • lamina and veins'%i]
        add(o,'Blade phase',np.full(len(o.data.vertices),1.724*i+.12))
        mod=o.modifiers.new('Velvet • growing edge','NODES');mod.node_group=t
        blade_material(o.data.materials[0])
        book['organs'][o.name]=dict(phase=1.724*i+.12,source=o.data.name)
def pivots(sc,response):
    o=sc.objects[('Field / 'if sc==s else 'Profile / ')+'Nursery flush']
    t=o.modifiers[-1].node_group;ns=t.nodes
    A=np.zeros((len(o.data.vertices),3));a=attr(o,'born')
    for i,xyz in response.items():
        assert a[int(i)]<2.
        A[int(i)]=np.radians(xyz)
    add(o,'Velvet response',A)
    # A local roll/tilt/yaw appears as the blade unfolds and releases alongside
    # the petiole. No variation of the insertion point or landing trajectory.
    root=ns['Rooted to the branch'];join=ns['Young blades and stipules']
    link=next(l for l in root.outputs[0].links if l.to_node==join)
    t.links.remove(link)
    rot=node(t,'GeometryNodeRotateInstances','Velvet • a leaf uncurls into its own light',5680,725)
    bind(t,rot,'Instances',root.outputs[0]);bind(t,rot,'Local Space',True)
    tone=prod(t,ns['Unfurl'].outputs[0],sub(t,1.,ns['Detach'].outputs[0],'Still growing',4931,32),'Living leaf pressure',5082,-180)
    span=channel(t,'Nursery steer',[(1,0.),(1144,0.),(1145,1.),(1509,1.),(1510,0.),(9904,0.)],4740,-712)
    tone=prod(t,span,tone,'During the nursery season',5345,-432)
    bind(t,rot,'Rotation',scale(t,att(t,'Velvet response',4917,389,True),tone,'Local leaf angle',5415,21))
    bind(t,join,'Geometry',rot.outputs[0])
def optics():
    for code,width,height,nm in [('Amber',.0134,.00233,'Flax'),('Dawn',.017,.00153,'Fawn')]:
        old=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(code));q=old.copy();q.data=old.data.copy()
        q.name=q.data.name=nm+' • leaf base and bud'
        old.users_collection[0].objects.link(q)
        r=old.data.dof.focus_distance
        q.location*=width*q.data.lens/36./r
        q.location.z+=height
        q['Focal offset']=height
        q.data.dof.focus_distance=width*q.data.lens/36.
        q.data.dof.aperture_fstop=61.
        q['Study']='Dormant vegetative bud on the same socket, frame 1509; watch it open next spring.'
        q['Fixed field width (m)']=width
        book['organs'][q.name]=dict(base=code,width_m=width,rise_m=height)
    q=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('Heel'))
    f=q.copy();f.data=q.data.copy();q.users_collection[0].objects.link(f)
    f.name=f.data.name='Hem • shoulder of first main fork'
    f.data.lens*=1.68;f.data.dof.aperture_fstop=22.
    f['Study']='Same animation path as Heel; narrower field around the fork.'
    book['organs'][f.name]=dict(base='Heel',lens_mm=f.data.lens)
turn=json.loads((Path(__file__).parent/'openings.json').read_text())
book['angles_degrees']=turn
scales();winter();stalk_tissue();leaf_edges();patina();bark();optics()
for scene in [s,p]:
    tag=scene.name[:2]
    pivots(scene,turn[tag]);scar(scene);collar_form(scene)
    scene['Edition']='Velvet • saucer magnolia'
    scene['Previous native SHA256']=CHECK;scene['Git source']=REF
    for name,fr in [('Cinnamon stipules part',1276),('Green blades follow the light',1319),('Winter nap',1509),('Second spring opening',1610),('Cork on a growing fork',5889)]:
        scene.timeline_markers.new(name,frame=fr)
    bpy.context.window.scene=scene;scene.frame_set(1509)
    dg=bpy.context.evaluated_depsgraph_get()
    ring=next(o for o in scene.objects if o.name.endswith('Circlet • stipule rings and leaf scars'))
    assert len(ring.evaluated_get(dg).data.vertices)==len(ring.data.vertices)
    log(scene.name,'Winter tissue',len(ring.data.vertices))
    scene.frame_set(1319);dg=bpy.context.evaluated_depsgraph_get()
    blades=[q.object.name for q in dg.object_instances if q.is_instance and q.object.name.startswith('Blade ') and q.parent.name.endswith('Nursery flush')]
    assert len(blades)>=16,len(blades)
    log(scene.name,'live blades',len(blades))
    t=scene.objects[('Field / 'if scene==s else 'Profile / ')+'Nursery flush'].modifiers[-1].node_group
    assert all(x.is_valid for x in t.links) and all(x.is_valid for x in ring.modifiers[-1].node_group.links)
bpy.context.window.scene=s;s.frame_set(1509);s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('Flax'))
intro=bpy.data.texts['00  READ ME'];old=intro.as_string();intro.clear()
intro.write("""MAGNOLIA × SOULANGEANA  /  VELVET
01    Flax and Fawn show the down on the resting bud and the former
      leaf seat. Use 1509 and 1610. Switch to Amber for the whole node.
      Spur: 1276 young blades. A leaf 04: 1319, near the first side shoot.
      Hem and Heel: 3334, 5889 and 9904, one growing branch collar.
      Silk: 458, the full winter covering of flower 558.
      April: 464–492 for its opening and loss of the tepals.
      Years: 2682, 5602 and 9617 for increasingly mature spring crowns.
04    Nurse remains the trained view. Mirror is still the fixed scale.
03    The two donor stipules are now lined and bear individual fibres.
      Their unmodified donor mesh blocks remain available with Fake User.

Velvet continues the verified Circlet, retaining its 24-year calendars.
These are art-directed details. They do not constitute a physical contact
solver or a real-time app. The inherited reading notes follow.
_______________________________________________________________________
"""+old)
(OUT/'velvet.json').write_text(json.dumps(book,indent=2,ensure_ascii=False)+'\n')
bpy.data.texts.new('Velvet / surface register').write(json.dumps(book,indent=2,ensure_ascii=False))
log('Saving')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Velvet.blend'),compress=True)
log('Saved')

