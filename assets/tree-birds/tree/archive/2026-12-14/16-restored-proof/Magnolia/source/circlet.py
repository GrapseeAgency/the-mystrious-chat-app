"""Magnolia × soulangeana / Circlet · the scars at the bases of shed leaves.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='ea1d767cc315953d346a68600853d1778547c4e9d37617abfa7d16da0398327b'
REF='707eef6f364e79fc896e316bc7cdea7d78be4c55'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('Anthesis')
t0=time.time()
def log(*a): print('CIRCLET',round(time.time()-t0,2),*a,flush=True)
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



# The full cups stay editable in scene 03. In the orchard and profile a heel,
# a chamber and nine singly pivoted tepals come from each existing specimen.
def plus(t,a,b,n,x,y):return mathn(t,'ADD',a,b,n,x,y)
def sub(t,a,b,n,x,y):return mathn(t,'SUBTRACT',a,b,n,x,y)
def prod(t,a,b,n,x,y):return mathn(t,'MULTIPLY',a,b,n,x,y)
def store(t,geo,key,sig,x,y,vector=False):
    n=node(t,'GeometryNodeStoreNamedAttribute',key,x,y)
    n.domain='POINT';n.data_type='FLOAT_VECTOR'if vector else 'FLOAT'
    bind(t,n,'Geometry',geo);bind(t,n,'Name',key);bind(t,n,'Value',sig)
    return n.outputs['Geometry']
# Circlet I · wood after a leaf is gone
# The point of insertion is an inherited living socket, not an arbitrary
# height on the stem. All measures are in metres. This is an art study.
def field(t,name,x,y):
    n=node(t,'ShaderNodeAttribute',name,x,y);n.attribute_name=name
    return n.outputs['Fac']
def mul(t,a,b,name,x,y): return prod(t,a,b,name,x,y)
def limit(t,a,b,name,x,y):return mathn(t,'MINIMUM',a,b,name,x,y)
def div(t,a,b,name,x,y):return mathn(t,'DIVIDE',a,b,name,x,y)
def mx(t,a,b,name,x,y):return mathn(t,'MAXIMUM',a,b,name,x,y)
def diff(t,a,b,name,x,y):return vec(t,'SUBTRACT',a,b,name,x,y)
def sumv(t,a,b,name,x,y):return vec(t,'ADD',a,b,name,x,y)
def scale(t,a,b,name,x,y):return vec(t,'SCALE',a,b,name,x,y)
def length(t,v,name,x,y):
    n=node(t,'ShaderNodeVectorMath',name,x,y,(0,v));n.operation='LENGTH';return n.outputs['Value']
def bark():
    m=bpy.data.materials['Bark • silver umber'];t=m.node_tree;ns=t.nodes
    p=ns['Bark position'].outputs['Object']
    # No painted bands on the short juvenile stem where the actual
    # raised annual marks are present. Fade back to inherited older bark.
    dt=channel(t,'Mature bark',[(1,0),(11,1),(1144,1),(1145,0),(1691,0),(2030,1)],-1450,-2160)
    band=ramp(t,ns['Along the growing leader'].outputs['Z'],.435,.496,0,1,'Beyond the first summer',-1450,-2380)
    allow=prod(t,ns['No bands on root'].outputs[0],mx(t,band,dt,'Later season',-1200,-2180),'Wood above first growth',-990,-2200)
    bind(t,ns['Pores and leaf scars'],0,allow)
    bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
    old=bs.inputs[0].links[0].from_socket
    early=ns['Stem in youth'].outputs[0]
    rind=noise(t,p,336,3.43,'Clouds in first-year bark',-830,-1870)
    grain=noise(t,p,2497,2.3,'Dusty pores',-600,-2160)
    mottled=mix(t,rind,(.62,.477,.363,1),(1.52,1.57,1.29,1),'Amber and olive',-360,-1740)
    stem=mix(t,early,old,mottled,'Milk in the young rind',-80,-1650,'MULTIPLY')
    rim=field(t,'Pushed cork',-140,-2230);shoulder=field(t,'Flare tint',-140,-2380)
    warmth=mix(t,shoulder,stem,(1.31,1.066,.795,1),'Flare warmth',162,-1600,'MULTIPLY')
    seam=mix(t,mul(t,rim,.51,'Raised seam',100,-2120),warmth,(.66,.56,.41,1),'Worn ridge',480,-1630,'MULTIPLY')
    bind(t,bs,0,seam)
    relief(bs,mul(t,grain,early,'Skin grain',600,-1940),.27,.000134,'Pore relief')
def seal_material():
    m=mat('Node • mottled cork',(.16,.102,.049),.725,.07);t=m.node_tree
    p=node(t,'ShaderNodeTexCoord','Socket coordinates',-1970,340).outputs['Object']
    a=noise(t,p,631.,3.2,'Waxy flecks',-1730,80);b=noise(t,p,2811.,3,'Pores',-1730,-350)
    edge=field(t,'Copper edge',-1700,480);scar=field(t,'Seat',-1700,680)
    rim=mix(t,edge,(.115,.087,.049,1),(.397,.268,.152,1),'Stipular halo',-1460,604)
    face=field(t,'Seal',-1330,0)
    dry=ramp(t,field(t,'Scar age',-1590,-640),.58,16,0,1,'Drying gum',-1260,-640)
    wood=mix(t,dry,(.763,.601,.3,1),(.308,.19,.093,1),'Pale tissue dries',-1035,-320)
    pores=mul(t,field(t,'Bundle',-1380,-965),.965,'Leaf traces',-1090,-981)
    pores=ramp(t,pores,0,.78,0,1,'Vascular stop',-833,-870)
    mark=mix(t,pores,wood,(.036,.013,.0049,1),'Darker traces',-741,-302)
    pad=mix(t,face,(.143,.147,.056,1),mark,'When the petiole parts',-440,80)
    pigment=mix(t,scar,rim,pad,'New scar and old wood',-232,417)
    dust=mix(t,a,(.524,.412,.373,1),(1.52,1.43,1.29,1),'Fine dappling',-100,-240)
    pores=mix(t,b,(.49,.433,.42,1),(1.51,1.47,1.49,1),'Pinpoints',-100,-485)
    pigment=mix(t,.69,pigment,dust,'Clouded',164,392,'MULTIPLY')
    pigment=mix(t,.66,pigment,pores,'Burr',380,392,'MULTIPLY')
    bs=t.nodes['Principled BSDF'];bs.location=(640,390);t.nodes['Material Output'].location=(960,350)
    bind(t,bs,0,pigment);relief(bs,b,.38,.000079,'Dry stipules')
    return m
def projection(trunk,form):
    t=newgeom(form+'Circlet • living contact')
    geo=node(t,'NodeGroupInput','Registered to the nursery',-3100,850).outputs[0]
    day=channel(t,'Season / through the second spring',[(1,182),(10,547),(11,548),(1144,548),(1145,1),(1691,547),(9904,598)],-3300,1770)
    dt=sub(t,day,att(t,'Begin',-3300,1450),'Days under leaf',-3070,1600)
    sep=sub(t,day,att(t,'Release',-3300,1170),'Days since release',-3070,1270)
    seat=att(t,'Seat',-2780,1370)
    bud=ramp(t,dt,0,16,0,1,'Petiole heel',-2840,2030);ring=ramp(t,dt,7,15,0,1,'Stipules away',-2840,1700)
    seal=prod(t,ramp(t,sep,-.14,1.02,0,1,'Cut surface appears',-2810,1110),att(t,'Broken face',-2770,848),'Torn face',-2450,1100)
    strength=plus(t,prod(t,bud,seat,'Leaf seat',-2550,2130),prod(t,ring,sub(t,1.,seat,'Collar only',-2580,1610),'Girdle',-2350,1790),'New tissue',-2130,2060)
    f=ramp(t,day,444.,544.,1,0,'Old cork envelops the first growth',-2100,1530)
    strength=prod(t,f,strength,'Visible tissue',-1880,1940)
    pos=node(t,'GeometryNodeInputPosition','Socket before swelling',-2140,630).outputs[0]
    for j,(k,v) in enumerate([('Socket',pos),('Strength',strength),('Seal',seal),('Scar age',sep),('Covered by cork',sub(t,1,f,'Fading',-1850,1420))]):
        geo=store(t,geo,k,v,-1790+j*209,964,k=='Socket')
    cut=node(t,'GeometryNodeDeleteGeometry','Not yet present',-735,980,('Geometry',geo),('Selection',mathn(t,'LESS_THAN',strength,.018,'No buried marks',-903,1310)))
    cut.domain='POINT';geo=cut.outputs[0]
    bark=node(t,'GeometryNodeObjectInfo','Live parent skin',-2010,80,('Object',trunk));bark.transform_space='RELATIVE'
    target=bark.outputs['Geometry']
    def cast(start,axis,x,y,title):
        src=sumv(t,start,scale(t,axis,.054,'Outside • '+title,x,y),'Begin • '+title,x+190,y+25)
        inward=scale(t,axis,-1.,'Inward • '+title,x+190,y-180)
        ray=node(t,'GeometryNodeRaycast',title,x+408,y,('Target Geometry',target),('Source Position',src),('Ray Direction',inward),('Ray Length',.125))
        return ray.outputs['Hit Position'],ray.outputs['Is Hit']
    def centre(start,axis,x,q):
        a,h=cast(start,axis,x,385,'Near '+q)
        b,k=cast(start,scale(t,axis,-1,'Far side '+q,x-211,-380),x,-215,'Far '+q)
        avg=scale(t,sumv(t,a,b,'Chord '+q,x+638,431),.5,'Centre '+q,x+857,401)
        d=length(t,diff(t,a,b,'Diameter '+q,x+635,-20),'Span '+q,x+854,-20)
        return avg,d,prod(t,h,k,'Two hits '+q,x+769,-295)
    mid,u,uok=centre(pos,att(t,'Stem normal',-1610,460,True),-1360,'X')
    core,v,vok=centre(mid,att(t,'Across',-348,-625,True),-199,'Y')
    diam=limit(t,u,v,'Conservative diameter',943,46)
    young=ramp(t,strength,0.,1.,.72,1.,'Opens slowly',907,615)
    width=prod(t,young,limit(t,mul(t,diam,143,'7 mm stem',1146,43),1.,'Full sized',1355,43),'Small shoot',1575,423)
    spoke=att(t,'Spoke',1800,-619,True)
    cross=scale(t,att(t,'Crossing',1368,645,True),width,'Offset along stem',1824,594)
    origin=sumv(t,core,cross,'Position on axis',2030,361)
    skin,hit=cast(origin,spoke,2279,0,'Touch the wood')
    near=node(t,'GeometryNodeProximity','Small triangle contact',2927,114,('Geometry',target),('Sample Position',skin));near.target_element='FACES'
    contact=near.outputs['Position']
    projection=prod(t,att(t,'Relief',2455,-758),prod(t,strength,width,'Swelling',2237,-548),'Surface rise',2661,-552)
    proj=sub(t,projection,mul(t,.000234,sub(t,1,strength,'Under cork',2408,-1000),'Burial',2673,-898),'Visible relief',2932,-605)
    success=prod(t,prod(t,uok,vok,'Four sides',2580,890),hit,'Radial hit',2826,861)
    for i,(k,z) in enumerate([('Bark contact',contact),('Projection',proj),('Ray success',success),('Local diameter',diam)]):
        geo=store(t,geo,k,z,3150+212*i,592,k=='Bark contact')
    trim=node(t,'GeometryNodeDeleteGeometry','Reject missed rays',4050,592,('Geometry',geo),('Selection',mathn(t,'LESS_THAN',success,.5,'Outside skin',3740,1023)));trim.domain='POINT'
    dest=sumv(t,att(t,'Bark contact',3875,73,True),scale(t,spoke,att(t,'Projection',3615,-314),'To surface',3864,-224),'Small risen edge',4067,108)
    new=node(t,'GeometryNodeSetPosition','Wrap the living stem',4293,600,('Geometry',trim.outputs[0]),('Position',dest))
    node(t,'NodeGroupOutput','Marked wood',4509,600,(0,new.outputs[0]));return t

def attach(ob,group,name=None):
    m=ob.modifiers.new(name or group.name,'NODES');m.node_group=group
    return m
def circlets(sc,mat):
    field=sc==s;form='Field / ' if field else 'Profile / ';prefix='' if field else 'P / '
    bpy.context.window.scene=sc;sc.frame_set(1326);graph=bpy.context.evaluated_depsgraph_get()
    trunk=sc.objects[prefix+'trunk'];sites=sc.objects[form+'Nursery flush']
    matrix=sites.evaluated_get(graph).matrix_world.copy()
    idx=np.flatnonzero((attr(sites,'born')<2)&(attr(sites,'shoot index')==-1))[:-1]
    axis=xyz(sites,'axis');sz=attr(sites,'size');end=attr(sites,'end');start=attr(sites,'start')
    coord=ar(sites.data.shape_keys.key_blocks[0].data)
    summer=coord+xyz(sites,'unpacked leader')+xyz(sites,'soft elbow')
    ids=[];table=collections.defaultdict(list);faces=[];centres=[];info=[]
    rng=np.random.default_rng(152908)
    for rank,i in enumerate(idx):
        yaw=axis[i,2];az=np.array([cos(yaw),sin(yaw),0]);lat=np.array([-sin(yaw),cos(yaw),0]);up=np.array([0.,0.,1.])
        def vertex(spoke,cross,d,copper,seat=0.,broken=0.,vessel=0.,focal=0.):
            ids.append(i)
            for name,val in [('Spoke',spoke),('Stem normal',az),('Across',lat),('Crossing',cross),('Relief',d),('Copper edge',copper),('Seat',seat),('Broken face',broken),('Bundle',vessel),('Focus',focal)]:
                table[name].append(val)
        rows=[(-1,-.000111,0),(-.78,.000033,.01),(-.39,.000119,.94),(-.15,.000099,.3),(.12,.00004,.094),(.45,.000118,.68),(.79,.000039,.26),(1,-.000087,0)]
        for r,(v,d,copper) in enumerate(rows):
            base=len(ids)
            for k in range(72):
                q=k*2*pi/72.;slope=.64*cos(q)+.175*sin(3*q+.86*i)+.048*sin(7*q-.44*i)
                z=.00057+slope*.000651+v*.00052*(.87+.13*sin(5*q+.69*i))
                vertex(az*cos(q)+lat*sin(q),up*z,d*(1+.084*sin(3*q+i)),copper)
                if r:
                    a=base+k;b=base+(k+1)%72;faces.append((a-72,b-72,b,a))
        mult=np.clip(.96+(sz[i]-.71)*.653+.044*sin(1.73*rank),.765,1.09)
        w=.00181*mult;h=.00137*mult
        n=int(rng.integers(7,11));m=int(rng.integers(2,6))
        X=np.r_[np.linspace(-.675,.675,n)+rng.normal(0,.018,n),rng.uniform(-.383,.383,m)]
        Z=np.r_[.54*X[:n]**2-.386+rng.normal(0,.039,n),rng.uniform(-.12,.295,m)]
        sx=rng.uniform(.051,.082,n+m);szs=rng.uniform(.077,.112,n+m)
        def pad_point(u,q,mid=False):
            x=u*cos(q)*(1+.033*sin(6*q+i));z=.872*u*sin(q)+.219*x*x-.082*x+.023*sin(5*q+i)*u
            vessel=np.exp(-((x-X)/sx)**2-((z-Z)/szs)**2).max()
            ridge=.000121*math.exp(-((u-.809)/.084)**2)
            d=(.000175+.000127*(1-u*u)+ridge-.000057*vessel-.000318*smooth((u-.814)/.186))*mult
            vertex(az,lat*(x*w)+up*(z*h),d,0.,1.,1.-smooth((u-.711)/.154),vessel,float(mid))
        centres.append(len(ids));pad_point(0,0,True)
        for r in range(1,22):
            base=len(ids)
            for k in range(58):
                pad_point(r/21,k*2*pi/58)
                a=base+k;b=base+(k+1)%58
                faces.append((centres[-1],a,b) if r==1 else (a-58,a,b,b-58))
        info.append(dict(station=int(i),start=float(start[i]),release=float(end[i]),marks=n+m,bearing=float(yaw),seat_width_mm=2000*w,summer_m=summer[i].tolist()))
    ids=np.asarray(ids,dtype=int)
    name=form+'Circlet • stipule rings and leaf scars'
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(coord[ids].tolist(),[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);sites.users_collection[0].objects.link(ob)
    ob.parent=sites.parent;ob.matrix_parent_inverse=sites.matrix_parent_inverse.copy();ob.matrix_basis=sites.matrix_basis.copy()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype='?'))
    mesh.materials.append(mat)
    for k,x in table.items(): add(ob,k,np.asarray(x))
    for u in range(17):
        k='flush %02d'%u;add(ob,k,xyz(sites,k)[ids])
    add(ob,'soft elbow',(summer-coord)[ids]);add(ob,'unpacked leader',np.zeros((len(ids),3)))
    for k,x in [('Release',end[ids]),('Begin',start[ids]),('Station',ids)]:add(ob,k,x)
    for i,c in zip(idx,centres):ob.vertex_groups.new(name='Node %02d'%i).add([c],1.,'REPLACE')
    source=trunk.data.shape_keys
    r0,r1=[ar(k.data).reshape(-1,28,3).mean(1) for k in list(source.key_blocks)[:2]]
    def spline(raw):
        # Uniform cubic limit curve. Walk the same stem at the station's
        # fixed absolute elevation as it elongates higher up the leader.
        q=np.linspace(0.,len(raw)-1.000001,311);j=np.floor(q).astype(int);v=(q-j)[:,None]
        w=np.vstack((raw[:1],raw,raw[-1:]))
        b=(w[j]*(1-v)**3+w[j+1]*(4-6*v*v+3*v**3)+w[j+2]*(1+3*v+3*v*v-3*v**3)+w[j+3]*v**3)/6
        return np.array([np.interp(summer[:,2],b[:,2],b[:,a]) if a!=2 else np.zeros(len(coord)) for a in range(3)]).T
    initial=spline(r0)
    for j in range(11):
        k=ob.shape_key_add(name='First wood / %02d'%j,from_mix=False)
        mesh.shape_keys.use_relative=False
        put(k.data,(coord+spline(r0+(r1-r0)*j*.1)-initial)[ids])
        k.interpolation='KEY_LINEAR'
    keys=mesh.shape_keys;log('shape positions',[k.frame for k in keys.key_blocks]);assert np.max(abs(np.array([k.frame for k in keys.key_blocks])-np.arange(11)*10))<.001
    keys.animation_data_create();a=source.animation_data.action.copy();a.name=form+'First wood follows swelling';keys.animation_data.action=a
    for k in a.fcurves[0].keyframe_points:
        k.co.y*=10.;k.handle_left.y*=10.;k.handle_right.y*=10.
    a.fcurves[0].update()
    attach(ob,sites.modifiers[0].node_group)
    attach(ob,bpy.data.node_groups['Wind • through the crown'])
    attach(ob,projection(trunk,form))
    lenses=[]
    if field:
        for label,i,offset,pitch,width,stop in [('Amber',2,.37,.084,.0205,29),('Ivory',2,.94,.15,.044,33),('Dawn',1,-.642,.019,.035,42),('Sparrow',2,.79,.242,.19,21),('Jade',3,.48,-.115,.027,29),('Ochre',0,-.44,-.067,.025,26)]:
            a=axis[i,2]+offset;eye=(matrix.to_3x3()@V((cos(a),sin(a),pitch))).normalized()
            c=fixed(label+' • node %02d'%i,(0.,0.,0.),eye,width,stop,94.)
            z=c.constraints.new('COPY_LOCATION');z.target=ob;z.subtarget='Node %02d'%i;z.use_offset=True
            c['Station']=int(i);c['Study']='Frames 1326–1588 when the leaf seat is active'
            lenses.append(c.name)
    ob['Description']='A stipule ring and a scar for each of the early leader leaves except the tip fan. In the spring after leaf fall the spreading bark grows over them.'
    assert len(mesh.vertices)==1795*len(idx)
    log(name,len(mesh.vertices),len(mesh.polygons))
    return dict(vertices=len(mesh.vertices),faces=len(mesh.polygons),records=info,lenses=lenses)
def axes(sc):
    return {o['V67 ID']:o for o in sc.objects if 'V67 ID'in o}
def rings(o,k):
    r=ar(k.data).reshape(-1,(28,16,11,8,6)[o['branch order']],3);cp=r.mean(1)
    return cp,norm(r-cp[:,None,:]).mean(1)
def cuff(trunk,b):
    # Follow the live scar where the arm emerges, rather than guessing
    # its position on a swelling, moving shaft from the mature silhouette.
    keys=b.data.shape_keys;blocks=list(keys.key_blocks);rad=[rings(b,k)[1][0] for k in blocks]
    cp,_=rings(b,blocks[-1]);u=np.r_[0,np.cumsum(norm(np.diff(cp,axis=0)))];u/=u[-1]
    add(b,'The heel',np.repeat(1-smooth((u-.141)/.163),len(b.data.vertices)//len(cp)))
    t=newgeom('Circlet / '+b.name);geo=node(t,'NodeGroupInput','Bough after wind',-1740,430).outputs[0]
    par=node(t,'GeometryNodeObjectInfo','Parent stem',-1780,-80,('Object',trunk));par.transform_space='RELATIVE'
    dist=node(t,'GeometryNodeProximity','Bark contact',-1500,-90,('Geometry',par.outputs['Geometry']));dist.target_element='FACES'
    D=dist.outputs['Distance'];pos=node(t,'GeometryNodeInputPosition','Old position',-1260,890).outputs[0]
    normal=node(t,'GeometryNodeInputNormal','Branch surface',-1490,-733).outputs[0]
    z=node(t,'ShaderNodeSeparateXYZ','Downhill',-1260,-670,(0,normal)).outputs[2]
    low=ramp(t,z,-.67,.65,1.,0.,'Under the limb',-1050,-678)
    schedule=[(k.co.x,float(np.interp(k.co.y,[q.frame for q in blocks],rad))) for k in keys.animation_data.action.fcurves[0].keyframe_points]
    radius=channel(t,'First ring radius',schedule,-1290,315)
    extent=div(t,div(t,D,mx(t,radius,.0008,'Minimum width',-1000,156),'In parent radii',-749,45),plus(t,.67,prod(t,.711,low,'Lower apron',-775,-617),'Extension',-547,-470),'Taper',-312,79)
    hump=ramp(t,extent,.061,1.93,1,0,'Smooth shoulder',-72,100)
    rib=mathn(t,'ABSOLUTE',sub(t,extent,.416,'Crown line',-152,-339),0,'Ridge distance',36,-362)
    ridge=ramp(t,rib,.034,.316,1,0,'Cambial roll',227,-435)
    heel=att(t,'The heel',212,406)
    effect=prod(t,heel,plus(t,prod(t,.165,hump,'Swelling',241,83),prod(t,.089,ridge,'Lip',471,-228),'Roundness',680,120),'Collar only',903,168)
    rise=prod(t,effect,radius,'Rise',1122,150)
    for j,(k,z) in enumerate([('Unswollen wood',pos),('Union rise',rise),('Pushed cork',prod(t,ridge,heel,'Warm edge',744,-482)),('Flare tint',effect),('Parent gap',D)]):
        geo=store(t,geo,k,z,1250+j*232,730,k=='Unswollen wood')
    shift=scale(t,normal,att(t,'Union rise',2043,80),'Cork thickness',2268,90)
    moved=node(t,'GeometryNodeSetPosition','Living union',2493,697,('Geometry',geo),('Offset',shift))
    node(t,'NodeGroupOutput','New shoulder',2711,697,(0,moved.outputs[0]))
    attach(b,t,'Union • contact with trunk')
    return dict(years=[int(k.name[-2:]) for k in blocks],width_mm=(2000*np.array(rad)).tolist(),first_year=b['first sampled age'],insertion_m=float(cp[0,2]))
def collars(sc):
    bpy.context.window.scene=sc;sc.frame_set(1326);graph=bpy.context.evaluated_depsgraph_get()
    all=axes(sc);tr=all['trunk'];m=tr.evaluated_get(graph).matrix_world.copy();out={}
    for k,b in all.items():
        if b['support']=='trunk':out[k]=cuff(tr,b)
    assert len(out)==10
    if sc==s:
        b=all['trunk-lateSkirtLeft']
        for name in ('Heel','Bough'):
            cam=fixed(name+' • first fork',(0,0,0),(.11,-.93,0),.54,18,87)
            for y in range(b['first sampled age'],26):
                cp,r=rings(b,b.data.shape_keys.key_blocks['Year %02d'%y]);ct,rt=rings(tr,tr.data.shape_keys.key_blocks['Year %02d'%y])
                trr=np.interp(cp[0,2],ct[:,2],rt)
                heading=(m.to_3x3()@V(cp[2]-cp[0])).normalized()
                side=V((heading.x,heading.y,0)).normalized();front=side.cross(V((0,0,1)))
                if front.y>0:front=-front
                direct=((front if name=='Bough' else -front)+side*.365+V((0,0,-.084))).normalized()
                aim=m@V(cp[0])+heading*(trr/max(.44,math.hypot(heading.x,heading.y))+.25*r[0])
                width=max(.154,3.14*trr+5.28*r[0])*(1.38 if name=='Heel' else 1)
                cam.data.dof.focus_distance=width*87/36.;cam.location=aim+direct*cam.data.dof.focus_distance
                cam.rotation_euler=(-direct).to_track_quat('-Z','Y').to_euler('XYZ',cam.rotation_euler)
                for fr in [calendar(y,182),calendar(y,365),calendar(y+1,72)]:
                    cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr)
                    cam.data.keyframe_insert('dof.focus_distance',frame=fr)
            cam['Study']='Use winter days of years 6 to 25. Camera follows the junction as it thickens.'
    return out
def nurse():
    bpy.context.window.scene=p;p.frame_set(1326)
    old=next(o for o in p.objects if o.type=='CAMERA' and o.name.startswith('Mirror'))
    c=old.copy();c.data=old.data.copy();c.animation_data_clear();c.data.animation_data_clear()
    c.name=c.data.name='Nurse • same planting site';old.users_collection[0].objects.link(c)
    base=old.data.ortho_scale;depth=old.rotation_euler.to_matrix()@V((0,0,1));centre=old.location-depth.dot(old.location)*depth
    curve=axes(p)['trunk'].data.shape_keys.animation_data.action.fcurves[0]
    levels=1/np.array([3.65,2.541,1.69,1.48,1.334,1.187,1.094,1.027,1.])
    frames=set(range(1,83))|{1144,1145,9904}|{calendar(y,d)for y in range(3,11) for d in list(range(71,214,2))+[182]}
    for f in sorted(frames):
        ratio=np.interp(np.clip(curve.evaluate(f)/10.,0.,8.),np.arange(9),levels)
        c.data.ortho_scale=base*ratio;c.location=old.location+centre*(ratio-1.)
        c.keyframe_insert('location',frame=f);c.data.keyframe_insert('ortho_scale',frame=f)
    rekey(c);rekey(c.data);p.camera=c
    c['Study']='Camera only, easing out around the planted origin. Use Mirror to inspect the inherited fixed scale.'
    return c.name
bark();mat=seal_material()
registry=dict(input_SHA256=CHECK,input_commit=REF,edition='Circlet • restoration',poses={})
for sc in (s,p):
    registry['poses'][sc.name[:2]]=dict(sites=circlets(sc,mat),arms=collars(sc))
    sc['Edition']='Circlet • restoration';sc['Previous native SHA256']=CHECK;sc['Git source']=REF
    for label,f in [('First summer node',1326),('Petiole away',1466),('Winter scar',1509),('First union',calendar(6,365)),('Mature union',9904)]:
        sc.timeline_markers.new(label,frame=f)
registry['Nurse']=nurse()
book=bpy.data.texts['00  READ ME'];intro=book.as_string();book.clear()
book.write("""MAGNOLIA × SOULANGEANA  /  CIRCLET
01    Amber observes leaf 02 between 1326 and the following spring.
      Inspect at 1464, 1467 and 1509. The paired stipules have left a ring.
      The petiole detaches. The exposed surface dries and disappears in cork.
      Heel follows the same branch at winter frames 2969 through 9904.
      Years shows its place in the growing tree; April follows a flower.
04    Nurse eases from a first-summer close view to Mirror's adult view.
      Mirror is still the original fixed-size profile lens.

These are selected biological details, not a contact solver. The two
Circlet objects work inside the first growing season and following spring.
The new branch collars remain as the parent wood thickens. This file was
restored from the published Anthesis master and earlier operating notes.
_______________________________________________________________________
"""+intro)
bpy.data.texts.new('Circlet / Branch and leaf positions').write(json.dumps(registry,indent=2,ensure_ascii=False))
bpy.context.window.scene=s;s.frame_set(1509);s.camera=next(o for o in s.objects if o.name.startswith('Amber'))
for sc in (s,p):
    bpy.context.window.scene=sc;sc.frame_set(1509);dg=bpy.context.evaluated_depsgraph_get()
    obj=next(o for o in sc.objects if o.name.endswith('Circlet • stipule rings and leaf scars'))
    e=obj.evaluated_get(dg)
    log(sc.name,len(e.data.vertices),len(obj.data.vertices))
    assert len(e.data.vertices)==len(obj.data.vertices)
bpy.context.window.scene=s;p.frame_set(1326)
(OUT/'circlet.json').write_text(json.dumps(registry,indent=2,ensure_ascii=False)+'\n')
assert not (OUT/'Magnolia-Circlet.blend').exists()
log('Saving')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Circlet.blend'),compress=True);log('Saved')

