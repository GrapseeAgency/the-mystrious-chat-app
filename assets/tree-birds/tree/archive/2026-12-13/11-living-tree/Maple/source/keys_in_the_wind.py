"""Maple | Keys in the wind. Develop Maple-Summer-Wood in place, then save only to a NEW path."""
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,sqrt,hypot,exp,pi,tau
import bpy,sys,hashlib,random,numpy as np,collections
D=bpy.data; C=D.collections; s=bpy.context.scene
src=Path(D.filepath).resolve();dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not dst.exists() and src!=dst
parent=hashlib.sha256(src.read_bytes()).hexdigest()
assert parent=='6b3f80b7f1b06eca99bfccd29a533e25011de7c047e3894710fd74be42405eac'
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
def say(*v):print('KEYS',*v,flush=True)
def find(c,p):return next(x for x in c if x.name.startswith(p))
def smooth(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def read(o,k):
    pts=o.data.shape_keys.key_blocks[k].data;A=np.empty(len(pts)*3,'f')
    pts.foreach_get('co',A);return A.reshape(-1,3)
def curve(block,path,knots):
    for t,v in knots:
        setattr(block,path,v);block.keyframe_insert(data_path=path,frame=t)
def node(nt,typ,name,x,y):
    n=nt.nodes.new(typ);n.label=n.name=name;n.location=(x,y);return n
def connect(nt,sock,q):
    if isinstance(sock,(int,float,tuple)):q.default_value=sock
    else:nt.links.new(sock,q)
def calc(nt,typ,a,b,title,x,y):
    m=node(nt,'ShaderNodeMath',title,x,y);m.operation=typ
    connect(nt,a,m.inputs[0])
    if b!=None:connect(nt,b,m.inputs[1])
    return m.outputs[0]
def span(nt,a,p,q,u,v,title,x,y):
    r=node(nt,'ShaderNodeMapRange',title,x,y);r.clamp=True;r.interpolation_type='SMOOTHSTEP'
    connect(nt,a,r.inputs[0])
    for i,t in enumerate((p,q,u,v)):r.inputs[i+1].default_value=t
    return r.outputs[0]
def mix(nt,f,a,b,title,x,y,kind='MIX'):
    q=node(nt,'ShaderNodeMixRGB',title,x,y);q.blend_type=kind
    for j,d in enumerate((f,a,b)):connect(nt,d,q.inputs[j])
    return q.outputs[0]
def ramp(nt,f,items,title,x,y):
    q=node(nt,'ShaderNodeValToRGB',title,x,y);r=q.color_ramp;r.interpolation='EASE'
    for j,(pos,c) in enumerate(items):
        a=r.elements[j] if j<2 else r.elements.new(pos);a.position=pos;a.color=(*c,1.)
    nt.links.new(f,q.inputs[0]);return q.outputs[0]
def seasons(knots):
    return [(t+180*k,v)for k in range(-1,17) for t,v in knots]
s.name='Maple | Keys in the wind'
s['starting_commit']='22c6ef53c25bd2e09839965d70ef2c9fefe1e512'
s['parent_maple_sha256']=parent
s.frame_set(1)
field=find(D.objects,'Acer | higher resolution sway')
W={x['source_organ_id']:x for x in C['Source woody axes'].objects}
assert len(W)==2889 and s.frame_end==2772 and s.camera.name.startswith('F ·')
R=random.Random(78898);U=R.uniform
collection=C.new('18 | Under the leaves · bloom and flight');s.collection.children.link(collection)

import json
from mathutils import Quaternion as Q, Matrix
from math import log,atan2,ceil,floor
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def key(o,label,points):
    k=o.shape_key_add(name=label,from_mix=False);k.data.foreach_set('co',np.asarray(points,'f').ravel());return k
def track(k,knots,kind='BEZIER'):
    curve(k,'value',knots)
    f=k.id_data.animation_data.action.fcurves.find(k.path_from_id('value'))
    for p in f.keyframe_points:
        p.interpolation=kind;p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
    f.update()
def attr(o,k,n=1):
    a=np.empty(len(o.data.vertices)*n,'f')
    o.data.attributes[k].data.foreach_get('vector'if n==3 else'value',a)
    return a if n==1 else a.reshape(-1,3)
def addattr(o,k,values,n=1):
    o.data.attributes.new(k,'FLOAT'if n==1 else 'FLOAT_VECTOR','POINT')
    o.data.attributes[k].data.foreach_set('vector'if n==3 else'value',np.asarray(values,'f').ravel())
def insert(o,k,values,n=1):
    addattr(o,'prior_to_flight_'+k,attr(o,k,n),n)
    o.data.attributes[k].data.foreach_set('vector'if n==3 else'value',np.asarray(values,'f').ravel())
# Look through the same C camera as last time. Two old shoots had become
# long horizontal bars. Preserve their actual branch point and bring the
# intervening wood, laterals and paired leaf stations with the arc.
HF=find(s.objects,'Acer | sheltered lateral fans')
register=json.loads(D.texts['Summer wood · shoot ledger'].as_string())
children=collections.defaultdict(list)
for k,o in W.items():children[o['source_parent_id']].append(k)
def group(k):return [k]+[r for u in children[k]for r in group(u)]
principal='4573d88e6921806c6e4a13e6'
branch=group(principal)
assert len(branch)==8
shape={};notches={};roots={};moved={}
def speak(o,P):
    q=key(o,'Light gap | a bending arm',P)
    track(q,[(2118,0),(2152,.25),(2289,.25),(2361,.69),(2469,.69),(2521,1.)])
# Inherit the actual parent displacement at the attachment, even at a fork.
def travel(k,t):
    if k in roots:return roots[k](t)
    return np.zeros(3)
def offset(k,u):
    a=W[k]['attachment_along'];pid=W[k]['source_parent_id']
    return travel(pid,a)+travel(k,u)
for idx,k in enumerate(branch):
    o=W[k];B=read(o,0).reshape(-1,16,3);A=B.mean(1);u=np.linspace(0,1,len(A))
    P=np.asarray(o.location)
    if k==principal:
        move=lambda q:np.array((-.038*q-.033*sin(q*8),.047*q*q-.021*sin(q*5),.148*q+.052*sin(q*7.6)-.007*sin(4*pi*q)))
    elif k.startswith('611147'):
        move=lambda q:np.array((-.027*q,-.013*sin(q*pi),q*.037-.052*sin(q*3.2)))
    elif k.startswith('133cda'):
        move=lambda q:np.array((.032*q-.015*sin(q*pi),q*.011,.014*sin(7*q)-.078*q))
    else:move=lambda q:np.zeros(3)
    base=travel(o['source_parent_id'],o['attachment_along'])
    roots[k]=lambda q,b=base,m=move:b+m(q)
    delta=np.stack([travel(k,t) for t in u])
    # Reorient each circular ring so the grain bends with the centreline.
    out=B.copy()
    for j in range(len(B)):
        m=min(j+1,len(B)-1);n=max(j-1,0)
        a=V(A[m]-A[n]);b=a+V(delta[m]-delta[n])
        rot=np.asarray(a.rotation_difference(b).to_matrix())
        out[j]=A[j]+delta[j]+(B[j]-A[j])@rot.T
    speak(o,out);shape[k]=np.asarray(delta)
    moved[k]=dict(start=base.tolist(),end=delta[-1].tolist(),peak=float(np.linalg.norm(delta,axis=1).max()))
# Align live, short stems to these same curves rather than duplicating them.
shift={};hfrows=[];HF.shape_key_add(name='Basis',from_mix=False);points=read(HF,0)
for name,k,i,a,b,tip in register['tips']:
    if k not in branch:continue
    o=D.objects[name];B=read(o,0).reshape((-1,8,3));p=o['attachment_along']*(len(shape[k])-1)
    start=min(floor(p),len(shape[k])-2);q=p-start
    d0=shape[k][start]*(1-q)+shape[k][start+1]*q
    dx=U(-.021,.021);dy=U(-.018,.012);u=np.linspace(0,1,len(B))
    d=d0+np.stack([u*dx,u*dy,(dx*np.sin(4*u)-.013*u*u)],axis=1)
    shift[name]=d;speak(o,B+d[:,None])
for i,name,k,row,side in register['pairs']:
    if name in shift:points[i]+=shift[name][row];hfrows.append(i)
speak(HF,points)
lifetime=attr(HF,'last_flush');blades=attr(HF,'chord_m')
for i in hfrows:
    lifetime[i]=1021.;blades[i]=min(.067,blades[i]*1.26)
insert(HF,'last_flush',lifetime);insert(HF,'chord_m',blades)
# Buds and tiny scar markers which persist with these shoots.
for name in ('Recorded compact buds','Permanent leaf scars','16 | Leaf load, buds and close study'):
    for ob in C[name].objects:
        k=ob.get('source_parent_id',ob.get('axis',''))
        if k not in branch or ob.type!='MESH':continue
        axis=read(W[k],0).reshape(-1,16,3).mean(1)+np.array(W[k].location)
        origin=np.array(ob.matrix_world.translation)
        e=axis[-1]-axis[0];t=np.clip(np.dot(origin-axis[0],e)/max(1e-10,np.dot(e,e)),0.,1.)
        if ob.data.users>1:ob.data=ob.data.copy()
        if ob.data.shape_keys is None:ob.shape_key_add(name='Basis',from_mix=False)
        M=np.asarray(ob.matrix_world.to_3x3().inverted_safe())
        speak(ob,read(ob,0)+M@travel(k,t));notches[ob.name]=k
# Subsequent bud fields are still connected to their dormant parents. The
# inherited leaf calendar for those parents ended by 2108.5.
renew=find(D.objects,'Acer | renewal on source sockets')
ids=json.loads(D.texts['Maple · extension ledger.json'].as_string())['negative_socket_id_order']
parents={o['source_organ_id']:o['source_parent_id'] for o in C['Editable leaf organs'].objects}
P=read(renew,0)
for i,ident in enumerate(ids):
    k=parents[ident]
    if k in roots:P[i]+=travel(k,1)
speak(renew,P)
D.texts.new('Keys | shaded branch map').from_string(json.dumps(dict(axes=moved,laterals=list(shift),blades=hfrows,markers=notches)))
say('shaded shoot',len(shift),len(hfrows),len(notches))
# Both a young crook that spreads towards a light gap and a heavier, layered
# adult crown are changes to the shared moving field. Leave the roots still.
B=read(field,0);rooms,delay,sweep=[],[],[]
def bell(x,y,z,a,b,c,r,s,t):return exp(-((x-a)/r)**2-((y-b)/s)**2-((z-c)/t)**2)
for row in B:
    p=V(row);x,y,z=[p[i]*field.scale[i]+field.location[i] for i in range(3)]
    u=smooth((z-.20)/.92);r=hypot(x,y);rim=smooth((r-.56)/2.2)
    L=bell(x,y,z,-1.5,-.42,3.26,1.14,1.46,.77);M=bell(x,y,z,.75,.58,3.54,1.39,1.43,.89)
    low=bell(x,y,z,1.97,-.45,1.77,.81,1.51,.85)
    center=bell(x,y,z,-.18,-.28,2.85,.97,.92,.81)
    pull=bell(x,y,z,-2.58,-.55,2.12,.57,.89,.84)
    wither=bell(x,y,z,-.53,.06,1.53,.84,.76,.79)
    air=(u*(.19*L-.11*center-.15*pull+.125*sin(x*1.94-.76*y+z*2.2)+.041*rim*x-.123*M),
         u*(.123*sin(z*2.1+.83*x-.31*y)+.11*L-.17*M),
         u*(.23*L-.145*center+.067*M+.092*sin(z*3.72-1.98*x+.3*y)-.136*low-.245*pull+.08*wither))
    hook=(.184*u*sin(3.53*z-.32*y+1.4*x)-.117*u*z/2,.102*u*cos(3.46*z-.92*x),u*.128*sin(2.12*x+3.49*y+z*3.9))
    phi=x*2.073+z*1.334-y*.473
    wind=(.063*u*(.32+rim)*sin(phi),.042*u*cos(phi+.58),.054*u*(.35+rim)*sin(phi+.88))
    for a,v in [(rooms,air),(delay,hook),(sweep,wind)]:a.append(row+np.array(v)/np.array(field.scale))
track(key(field,'17 | Reaching beyond the shade',rooms),[(1,0),(390,.12),(693,.14),(765,.22),(1130,.42),(1440,.56),(1850,.74),(2180,.82),(2510,1.)])
track(key(field,'18 | First lean and recovery',delay),[(1,0),(145,.08),(220,.23),(340,.26),(435,.48),(535,.52),(582,.77),(689,.77),(751,.98),(910,.73),(1100,.51),(1440,.11),(1745,0)])
v=key(field,'19 | Gusts between the branches',sweep);v.slider_min=-1
track(v,[(f,(.34+.49*sin(.0401*f)**2)*(.63*sin(.207*f)+.29*sin(.263*f+1.8)+.08*sin(.622*f))*smooth((f-36)/680)) for f in range(1,2776,3)])
# The outer canopy opens into several connected pads instead of a solid
# wall. No shoot is deleted. Keep moisture, light and exposure local.
for ob in s.objects:
    if ob.type!='MESH' or not ob.data.attributes.get('first_flush') or ob in (HF,renew) or ob.name.startswith('Acer | young'):continue
    if not ob.data.shape_keys:continue
    x,y,z=read(ob,len(ob.data.shape_keys.key_blocks)-1).T
    e=np.sin(4.71*x-1.21*y+2.23*z)*np.cos(2.83*y+.71*x+3.42*z)+.55*np.cos(5.71*z-1.37*x+.91*y)
    Q0=np.exp(-((x+.21*y+.49)/1.48)**2-((z-.16*y-2.21)/.313)**2)
    Q1=np.exp(-((x+.21*y-1.04)/.79)**2-((z-.16*y-3.27)/.34)**2)
    Q2=np.exp(-((x+.21*y+2.11)/.61)**2-((z-.16*y-2.52)/.49)**2)
    grain=np.clip(.974+e*.236-.55*Q0-.36*Q1-.46*Q2,.44,1.16)
    L=attr(ob,'chord_m');insert(ob,'chord_m',np.clip(grain*L,.011,.085))
    A=attr(ob,'rest_facing',3)
    A[:,0]+=.20*np.sin(1.89*x+1.173*z-.79*y)+.056*e
    A[:,1]+=.15*np.cos(3.67*y+1.63*x-.88*z)
    insert(ob,'rest_facing',A,3)
    cohort=attr(ob,'abscission')
    insert(ob,'abscission',np.clip(cohort+1.37*e,128,159))
    ob.data.update()

# A spring pair does not unfurl as two mirror images. The edge scallops,
# vein ridges and distal curl are mesh vertices and stay with the core veins.
palette=find(C,'07 |')
for j,o in enumerate(palette.objects):
    B=read(o,0);P=B.copy();x,y=(B[:,:2]-B[0,:2]).T;t=j*2.399
    r=np.hypot(x,y);ang=np.arctan2(x,y)
    m=np.sin(ang*4+t*.7)
    P[:,2]+=(.081*np.sin(4.2*x-1.7*y+t)+.038*np.sin(8.3*ang+.53*t))*r**1.36
    P[:,0]+=.047*m*r;P[:,1]+=.032*np.sin(2*ang-t)*r
    P[526:582]=B[526:582]
    # Keep the blade cupped near the stalk, relax it in summer and harden it
    # as it dries. Opposite mates are not perfectly synchronous.
    k=key(o,'Thaw | leaf opens off the petiole',P)
    track(k,[(yr*180-51+f,v)for yr in range(17)for f,v in [(2,1),(12+j%7,.91),(27+j%8,.29),(105,.18),(148,.65),(170,.94)]])
    P=B.copy()
    for a in range(421,526):
        sc=U(.004,.020)*(1. if a%3==0 else -.49)
        P[a,0]+=sc*sin(ang[a]);P[a,1]+=sc*cos(ang[a]);P[a,2]+=U(-.015,.017)
    key(o,'A ragged double edge',P).value=.91
nt=palette.objects[0].data.materials[0].node_tree;N=nt.nodes
N['Mix (Legacy).010'].inputs[1].default_value=(.097,.002,.009,1.)
N['Mix (Legacy).010'].inputs[2].default_value=(.808,.013,.007,1.)
N['Mix (Legacy).009'].inputs[1].default_value=(.418,.052,.004,1)
N['Mix (Legacy).009'].inputs[2].default_value=(.956,.374,.035,1)
N['Copper bud flush'].inputs[1].default_value=(.273,.041,.012,1)
N['Copper bud flush'].inputs[2].default_value=(.63,.686,.123,1)
N['Summer chlorophyll'].inputs[1].default_value=(.0035,.031,.017,1)
N['Summer chlorophyll'].inputs[2].default_value=(.143,.377,.027,1)
N['Tip transmission'].inputs[1].default_value=.384
N['Base transmission'].inputs[1].default_value=.323
N['Branch microclimate'].inputs['Scale'].default_value=.87
N['Branch microclimate'].inputs['Detail'].default_value=2.55
N['Crown | shade delays colour'].inputs[3].default_value=-.236
N['Crown | shade delays colour'].inputs[4].default_value=.182
rim=N['Palette | living ribs'].outputs['Vector']
tex=node(nt,'ShaderNodeTexNoise','Living tissue | minute freckles',-2310,-7370)
tex.inputs['Scale'].default_value=53.;tex.inputs['Detail'].default_value=3.3
nt.links.new(rim,tex.inputs[0]);f=span(nt,tex.outputs[0],.636,.79,.0,.58,'Living tissue | pores',-1960,-7390)
n=N['Principled BSDF'];n.inputs['Roughness'].default_value=.527
vein=node(nt,'ShaderNodeBump','Living tissue | ridged margins',-1440,-7380)
vein.inputs['Strength'].default_value=.18;vein.inputs['Distance'].default_value=.00019
nt.links.new(N['Combine palmate veins'].outputs[0],vein.inputs['Height'])
if n.inputs['Normal'].is_linked:nt.links.new(n.inputs['Normal'].links[0].from_socket,vein.inputs['Normal'])
nt.links.new(vein.outputs[0],n.inputs['Normal'])
for obj in (n,N['Translucent BSDF']):
    leaf=span(nt,N['Ray coordinates'].outputs[1],.192,.66,.04,1.,'Living tissue | freckled tips',-2131,-7801)
    a=calc(nt,'MULTIPLY',leaf,f,'Tissue | concentrate desiccation',-1904,-7830)
    sock=obj.inputs[0]
    col=mix(nt,a,sock.links[0].from_socket,(.144,.043,.004,1),'Mottling in the lamina',-1573,-7862);nt.links.new(col,sock)
# Fine horizontal lenticels and irregular silver lichen. The grain is in the
# tissue itself: it cannot slide over the arm when the wind changes.
nt=W[s['tree_root_id']].data.materials[0].node_tree;N=nt.nodes
v=N['outer_grain'].outputs['Vector'];mask=N['old_arm'].outputs['Fac']
def marks(label,scale,detail,dist,x,y):
    tex=node(nt,'ShaderNodeTexNoise',label,x,y);tex.inputs['Scale'].default_value=scale
    tex.inputs['Detail'].default_value=detail;tex.inputs['Roughness'].default_value=.697;tex.inputs['Distortion'].default_value=dist
    nt.links.new(v,tex.inputs[0]);return tex.outputs[0]
a=marks('Cortex | grey algae',14.,5.1,.56,-2960,-6810)
b=marks('Cortex | flakes in the older skin',103.,4.1,.18,-2960,-7250)
j=calc(nt,'MULTIPLY',b,.31,'Gaps between flakes',-2660,-7210)
q=calc(nt,'ADD',a,j,'Growth on the shady side',-2370,-6930)
pale=span(nt,q,.715,.805,.01,.80,'Silver rosettes',-2150,-6825)
old=calc(nt,'MULTIPLY',pale,mask,'Older branches only',-1970,-6930)
col=ramp(nt,b,[(.25,(.032,.041,.019)),(.47,(.105,.11,.082)),(.568,(.293,.299,.202)),(.72,(.231,.27,.118))],'Silver on umber',-2190,-7560)
sock=N['Principled BSDF'].inputs[0]
tone=mix(nt,old,sock.links[0].from_socket,col,'Lichen follows the growing sleeve',-1510,-7200);nt.links.new(tone,sock)
n=node(nt,'ShaderNodeBump','Raised rosettes',-1260,-7840);n.inputs['Distance'].default_value=.0011
nt.links.new(old,n.inputs['Strength']);nt.links.new(b,n.inputs['Height'])
oldnorm=N['Principled BSDF'].inputs['Normal'];nt.links.new(oldnorm.links[0].from_socket,n.inputs['Normal']);nt.links.new(n.outputs[0],oldnorm)
say('continuous growth, leaf and bark anatomy')

# Reuse the June key and its exact stalk, nutlets, and wings. Until f2440
# the original summer is unaltered. Next spring, each nutlet needs to move
# separately. Keep the old monolithic action as an editable alternate.
fruit=find(s.objects,'Kaede | paired samaras');fine=find(s.objects,'Kaede | pendant terminal fans')
fruitkey=fruit.data.shape_keys;orig=fruitkey.animation_data.action
orig.use_fake_user=True
a=orig.copy();a.name='June | first crop only, then split keys';fruitkey.animation_data.action=a
for f in a.fcurves:
    for i in range(len(f.keyframe_points)-1,-1,-1):
        if f.keyframe_points[i].co.x>2440:f.keyframe_points.remove(f.keyframe_points[i])
    f.extrapolation='CONSTANT';f.update()
fruit['annual_source_action']=orig.name
P=read(fruit,0).reshape(-1,263,3);Q0=read(fruit,1).reshape(-1,263,3)
anchors=P[:,0,:];assert len(P)==15
def material(label,c,rough=.56,through=0.):
    m=D.materials.new(label);m.use_nodes=True;m.diffuse_color=(*c,1)
    nt=m.node_tree;n=nt.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*c,1.)
    n.inputs['Roughness'].default_value=rough;n.inputs['IOR'].default_value=1.422
    if through:
        back=node(nt,'ShaderNodeBsdfTranslucent',label+' | tender back',310,-310)
        back.inputs[0].default_value=(*c,1)
        m3=node(nt,'ShaderNodeMixShader','Light across the membrane',610,310)
        m3.inputs[0].default_value=through;nt.links.new(n.outputs[0],m3.inputs[1]);nt.links.new(back.outputs[0],m3.inputs[2])
        out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL');out.location=(920,280);nt.links.new(m3.outputs[0],out.inputs[0])
    return m
def leafcolour(m,knots):
    nt=m.node_tree
    for q in nt.nodes:
        if q.type in ('BSDF_TRANSLUCENT','BSDF_PRINCIPLED'):
            curve(q.inputs[0],'default_value',[(yr+t,(*c,1.))for yr in (2469,2649)for t,c in knots])
scarlet=material('Acer | wine-red sepals',(.382,.015,.023),.48,.32)
cream=material('Acer | pale petals',(.815,.593,.291),.44,.27)
pollen=material('Acer | anthers',(.881,.62,.135),.61)
tube=material('Acer | pedicel',(.313,.036,.023),.52,.20)
disc=material('Acer | nectar ring',(.346,.196,.014),.54)
fil=material('Acer | filaments',(.621,.431,.231),.41)
ovary=material('Acer | paired carpels',(.315,.222,.023),.49,.22)
seed=material('Acer | nutlet turns umber',(.199,.066,.011),.57)
wing=material('Acer | translucent wing',(.494,.121,.024),.614,.43)
rim=material('Acer | raised wing rib',(.297,.051,.012),.47,.22)
leafcolour(wing,[(18,(.384,.443,.062)),(44,(.644,.107,.061)),(86,(.47,.111,.027)),(115,(.631,.402,.137)),(141,(.394,.159,.056)),(177,(.22,.116,.035))])
leafcolour(seed,[(16,(.092,.206,.022)),(59,(.241,.151,.013)),(104,(.143,.057,.011)),(152,(.059,.018,.008))])
leafcolour(tube,[(0,(.416,.031,.046)),(32,(.292,.057,.034)),(78,(.18,.051,.016)),(146,(.093,.036,.014))])
def mesh(label,P,F,mats,indices):
    m=D.meshes.new(label);m.from_pydata([tuple(x) for x in P],[],F)
    for mat in mats:m.materials.append(mat)
    if F:
        m.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
        m.polygons.foreach_set('material_index',np.asarray(indices,'i'))
    m.update();return m
def obj(label,m=None,parent=None,origin=(0.,0.,0.)):
    o=D.objects.new(label,m);collection.objects.link(o)
    if not m:o.empty_display_type='PLAIN_AXES';o.empty_display_size=.0025
    if parent:o.parent=parent
    o.location=origin;return o
def span_curve(o,p,knots,ktype='BEZIER'):
    curve(o,p,knots)
    fa=o.id_data.animation_data.action.fcurves
    for c in fa:
        if c.data_path!=o.path_from_id(p) and c.data_path!=p:continue
        for x in c.keyframe_points:
            x.interpolation=ktype;x.handle_left_type=x.handle_right_type='AUTO_CLAMPED'
        c.update()
def size(o,knots):
    span_curve(o,'scale',[(t,(q,)*3)for t,q in knots])
def dotted(o,knots):
    for path in ('hide_render','hide_viewport'):span_curve(o,path,knots,'CONSTANT')
def annual(plan):return [(year+t,v)for year in (2469.,2649.)for t,v in plan]
class Surface:
    def __init__(self,label,mats):
        self.label=label;self.mats=mats;self.v=[];self.f=[];self.c=[]
    def face(self,f,i):self.f.append(f);self.c.append(i)
    def rings(self,rows,i,wrap=True,cap=False):
        n=len(rows[0]);offset=len(self.v)
        for j,r in enumerate(rows):
            z=len(self.v);self.v.extend(r)
            if j:
                for k in range(n if wrap else n-1):
                    a=z+k;b=z+(k+1)%n
                    self.face((a-n,b-n,b,a),i)
        if cap:
            self.face(tuple(range(offset+n-1,offset-1,-1)),i)
            self.face(tuple(range(len(self.v)-n,len(self.v))),i)
    def berry(self,p,rad,i,N=7):
        self.rings([[p+V((rad[0]*sin(q)*cos(k*tau/N),rad[1]*sin(q)*sin(k*tau/N),rad[2]*cos(q)))for k in range(N)]for q in (3.016,2.31,1.57,.82,.126)],i,True,True)
    def axis(self,line,ra,rb,i,N=6):
        z=line[-1]-line[0]
        t=Y if abs(z.normalized().y)<.9 else X
        rows=[]
        for j,p in enumerate(line):
            n=(line[min(len(line)-1,j+1)]-line[max(0,j-1)]).normalized()
            t=(t-n*t.dot(n)).normalized();u=n.cross(t)
            r=ra+(rb-ra)*j/(len(line)-1)
            rows.append([p+r*(t*cos(k*tau/N)+u*sin(k*tau/N))for k in range(N)])
        self.rings(rows,i,True,True)
    def finish(self):return mesh(self.label,self.v,self.f,self.mats,self.c)
# Each flower: purple calyx, five shorter pale petals, ring nectary,
# eight stamens. The spreading style is confined to fruit-bearing forms.
def flower(variant,fertile):
    z=Surface('Maple floret %02d | '%variant+('pistillate' if fertile else 'staminate'),[scarlet,cream,pollen,tube,disc,fil,ovary])
    rr=random.Random(94807+variant);D0=rr.uniform
    phase=D0(.5,1.25)
    z.berry(V((0,0,.00044)),(.00094,.00087,.00054),0,9)
    z.rings([[V(((.00083+.00017*cos(j*tau/6))*cos(q*tau/14),(.00083+.00017*cos(j*tau/6))*sin(q*tau/14),.00091+.00015*sin(j*tau/6)))for q in range(14)]for j in range(7)],4)
    for k in range(10):
        a=k*tau/10+phase+D0(-.092,.092);r=X*cos(a)+Y*sin(a);t=Z.cross(r)
        out=k%2==0
        shape=D0(-.19,.21)
        l=D0(.00266,.00313) if out else D0(.00154,.00205)
        w=D0(.00051,.00072) if out else D0(.00039,.00052)
        rows=[]
        for q in (0.,.18,.37,.61,.84,.965,1.):
            b=V((0.,0.,.00022 if out else .00053))+r*(.00034+l*q*(.914 if out else .757))
            b+=Z*l*((.29 if out else .714)*q+.224*sin(q*pi)+shape*q*q)
            rad=w*(.148+.857*sin(.23+2.9*q)**.68)*(.37 if q==1 else 1)
            rows.append([b+rad*(m*t+Z*(.294*m*m+.073*m)) for m in (-1.,-.46,0.,.46,1.)])
        z.rings(rows,0 if out else 1,False)
    for k in range(8):
        q=k*tau/8+.351;d=X*cos(q)+Y*sin(q)
        p=d*.00042+Z*.00077
        end=p+Z*D0(.00286,.00358)*(.45 if fertile else 1.)+d*D0(.00052,.00126)
        z.axis([p,p.lerp(end,.49)+d*.00016,end],.000038,.000046,5,4)
        for sign in (-1,1):z.berry(end+Z.cross(d)*sign*.000097,(.000106,.000122,.000207),2,5)
    if fertile:
        for side in (-1,1):
            z.berry(V((.00019*side,0,.00111)),(.00029,.00031,.00052),6)
            z.axis([V((0,0,.00121)),V((0,0,.00254)),V((side*.00057,0,.00309)),V((side*.00087,0,.0031))],.000078,.000044,6,5)
    m=z.finish()
    ob=obj('Development control',m)
    ob.shape_key_add(name='Basis',from_mix=False)
    B=read(ob,0);fold=B.copy()
    d=np.linalg.norm(B[:,:2],axis=1);u=np.clip((d-.00054)/.00194,0,1)
    fold[:,:2]*=(1.-.91*u[:,None]);fold[:,2]+=(d-.00054).clip(0)*u
    k=key(ob,'Calyx | before opening',fold)
    d=.82*(variant%5)
    track(k,annual([(0.,1.),(7.+d,1.),(14.+d,0.),(21.+d,0.),(27.+d,.206),(171.,1.)]))
    D.objects.remove(ob,do_unlink=True);return m
florets={(j,v):flower(j,v)for j in range(5)for v in (False,True)}
say('calyces and filaments')

def subset(first,count,coords,label,mats):
    F=[];indices=[]
    for face in fruit.data.polygons:
        if first<=face.vertices[0]<first+count:
            F.append(tuple(i-first for i in face.vertices));indices.append(face.material_index)
    assert F and max(max(x)for x in F)<count and min(min(x)for x in F)==0
    return mesh(label,coords,F,mats,indices)
def attach(name,parent,loc=(0,0,0)):
    return obj(name,None,parent,loc)
pins=obj('The original 15 | moving leaf axils',mesh('Opening in the fan',anchors,[],[],[]))
pins.modifiers.new('Breeze through active sockets','LATTICE').object=field
register=[];locks=[];flights=[];carrier={};views={}
# Link each reproductive stem to its original moving, wind-bent socket.
# This keeps the flower physically small: a lattice without such a single
# local origin stretched whole wings as far as 2.6 times their rest size.
for j,q in enumerate(Q0):
    eye=attach('Fruit site %02d'%j,pins);eye.parent_type='VERTEX';eye.parent_vertices=(j,j,j)
    eye.matrix_parent_inverse=Matrix.Identity(4);eye.location=(0,0,0)
    z=V(anchors[j]);end=V(q[50:55].mean(0));arm=end-z
    old=q[:55]-np.array(z);center=old.reshape(-1,5,3).mean(1)
    stalk=obj('Coral peduncle %02d'%j,subset(j*263,55,old,'Peduncle %02d'%j,[tube]),eye)
    stalk['source_mesh']=fruit.name;stalk['first_vertex']=j*263
    earliest=U(.9,3.6);ear=earliest
    pose=annual([(ear-.6,.001),(ear+1.,.031),(ear+4.8,.31),(ear+10.,1.),(137.,1.),(163.,.89),(169.,.001)])
    size(stalk,pose)
    dotted(stalk,annual([(ear-1.,True),(ear,False),(169.,True)]))
    # Slightly pendent, non-rigid changes of angle centred at the shoot.
    u=U(-pi,pi)
    span_curve(stalk,'rotation_euler',[(f,(.064*sin(f*.319+u),.144*cos(f*.172+u),.19*sin(f*.173+u)))for f in range(2464,2776,3)])
    pos=V(center[-1]);carrier[j]=eye
    count=R.randrange(10,15)
    row=dict(site=j,n=count,origin=list(z),source_first_vertex=263*j,stem=stalk.name,stem_tip=pos[:],flowers=[],launches=[])
    whorl=Surface('Raceme | branchlets %02d'%j,[tube])
    fertile_ids={0,R.randrange(2,6),R.randrange(6,count)}
    for k in range(count):
        fertile=k in fertile_ids
        if k==0:
            point=V(pos);heading=(arm.normalized()-Z*.76).normalized()
        else:
            # Sequential forks along the main axis, with pairs on opposed sides.
            w=1.+(k-1)//2;idx=max(4,10-int(w));seat=V(center[idx])
            phi=.5*j+w*1.313+k*pi+U(-.45,.45)
            side=(X*cos(phi)+Y*sin(phi))
            leader=seat+side*U(.004,.008)+arm*.094
            base=leader+side*U(.0001,.0037)+arm*.032
            heading=(side*U(.29,.85)-Z*U(.62,1.33)).normalized()
            step=U(.0032,.006);point=base+heading*step
            whorl.axis([seat,seat.lerp(leader,.37)+Z*.00064,leader,base],.00023,.000132,0,5)
            whorl.axis([base,base.lerp(point,.52)+side*.00022,point],.000137,.000081,0,5)
        terminal=attach('Stigma seat %02d/%02d'%(j,k),stalk,point)
        v=R.randrange(5);delay=v*.83+U(-.28,.25);D0=U(.77,1.19)
        blossom=obj('Calyx %02d/%02d'%(j,k),florets[(v,fertile)],terminal)
        blossom.rotation_mode='QUATERNION';blossom.rotation_quaternion=heading.to_track_quat('Z','Y')@Q(Z,U(-pi,pi))
        lag=U(-.3,1.5);end_b=26.+delay+lag
        scale=annual([(4.+delay,.003),(7.+delay,.32*D0),(12.+delay,D0),(19.5+delay,D0),(end_b-2.,.83*D0),(end_b,.003)])
        size(blossom,scale);dotted(blossom,annual([(2.,True),(4+delay,False),(end_b+.1,True)]))
        row['flowers'].append(dict(id=k,seat=terminal.name,floret=blossom.name,point=list(point),fertile=fertile))
        if not fertile:continue
        # Split a matching pair from its own original wing vertices, retaining
        # the old material groups, number of rings and curled leading edge.
        theta=(0 if k==0 else U(.64,1.65)*R.choice([-1,1]))+U(-.131,.131)
        r=U(.96,1.08) if k==0 else U(.73,.979)
        for index,sign in enumerate([-1,1]):
            chunk=55+104*index
            old=q[chunk:chunk+104]-np.array(end)
            m=subset(j*263+chunk,104,old,'A single key | %02d · %02d · %s'%(j,k,sign),[seed,wing,rim])
            keyob=obj('Windborne | %02d / %02d / %s'%(j,k,sign),m)
            keyob['parent_stigma']=terminal.name;keyob['source_first_vertex']=j*263+chunk
            keyob.shape_key_add(name='Basis',from_mix=False)
            folded=old.reshape(-1,8,3).copy()
            for ii,ring in enumerate(folded):
                c=ring.mean(0)
                ring[:]=c+(ring-c)*(.82 if ii<5 else .27)+np.array([.0017*sin(pi*ii/12),.0,.0036*ii/12])
            shape=key(keyob,'Veined wing | folded before growth',folded)
            track(shape,annual([(14.,1.),(26.+delay,.9),(44.+delay,.12),(53.+delay,0.),(95.,0.),(131.,.31),(163.,.31)]))
            size(keyob,annual([(17.+delay,.001),(21.+delay,.089),(28.+delay,.393*r),(43.+delay,.886*r),(57.+delay,r),(165.,r),(178.,.001)]))
            dotted(keyob,annual([(8.,True),(17.+delay,False),(178.,True)]))
            handoff=keyob.constraints.new(type='COPY_LOCATION');handoff.target=terminal;handoff.name='On the pedicel until release'
            release=2578+int(R.random()*13)*2
            duration=R.randint(11,18)
            a0=U(-.28,.18);b0=U(-.19,.17)
            span_curve(handoff,'influence',[(release-1.,1.),(release,0.),(2647.,0.),(2648.,1.)],'CONSTANT')
            span_curve(keyob,'rotation_euler',[(t,(a0+.08*sin(.24*t+u),b0+.093*cos(.224*t-u),theta+.136*cos(.17*t+u))) for t in list(range(2469,release,3))+list(range(2648,2778,3))])
            flights.append(dict(obj=keyob,seat=terminal,t=release,duration=duration,sign=sign,theta=theta,lean=(a0,b0),phase=u))
            row['launches'].append(dict(name=keyob.name,source_vertex=j*263+chunk,t=release,duration=duration,flower=k,side=sign))
    branchlets=obj('Pedicels %02d'%j,whorl.finish(),stalk)
    size(branchlets,annual([(3.,1.),(137.,1.),(159.,.013)]))
    dotted(branchlets,annual([(1.,True),(ear,False),(159.,True)]))
    register.append(row)
say('bloom and fruit',len(register),len(flights))
g=bpy.context.evaluated_depsgraph_get()
for t in sorted({rec['t']for rec in flights}):
    s.frame_set(t);bpy.context.view_layer.update()
    for row in flights:
        if row['t']!=t:continue
        ob=row['obj'];target=row['seat'].evaluated_get(g);origin=target.matrix_world.translation.copy()
        u=row['phase'];a0,b0=row['lean'];sign=row['sign'];t0=row['theta']
        a0+=.08*sin(.24*t+u);b0+=.093*cos(.224*t-u);t0+=.136*cos(.17*t+u)
        v=V((U(.155,.492),U(-.19,.18),0.));n=row['duration'];floor_z=U(.004,.011)
        phase=U(-pi,pi);omega=sign*U(1.36,2.08)
        seat=[];theta=[]
        for i in range(n+1):
            u=i/n
            # Initial acceleration followed by a slower spinning glide,
            # then a ground-level skid. Land at the nutlet, not the wingtip.
            down=.92*u+.08*u*u-.071*sin(u*tau)
            offset=.035*sin(u*pi)*(X*cos(phase+9*u)+Y*sin(phase+9*u))
            co=origin+u*v+offset-Z*((origin.z-floor_z)*down)
            lift=smooth(i/2.9);touch=smooth((u-.78)/.22)
            tip=sign*(.69+.16*sin(.71*i+phase)+.17*touch)
            seat.append((t+i,co[:]))
            theta.append((t+i,(a0*(1-lift)+lift*tip,b0*(1-lift)+.21*sin(i*1.21)*lift*(1.-touch),t0+omega*i*(.65+.35*lift))))
        seat.append((t+n+1.5,(co+v*.022)[:]))
        span_curve(ob,'location',seat)
        curve(ob,'rotation_euler',theta)
        ob['release_frame']=t;ob['touchdown_frame']=t+n;ob['release_xyz']=list(origin)
say('free wing evaluation',tuple(launch['t']for launch in flights[:8]))
# A pin on the actual wing stalk follows both wind and maturing wood.
for j,letter,phi in [(7,'H',-.19),(3,'I',.27),(11,'J',-.52),(0,'K',-.31)]:
    eye=carrier[j];ring=V(register[j]['stem_tip'])
    outside=1 if j in (3,11,0)else -1
    front=(X*outside+Y*phi-Z*.481).normalized()
    cam=D.cameras.new(letter+' · Beneath the keys | '+str(j))
    cam.lens=92;cam.clip_start=.0008;cam.clip_end=22.
    dist=.237
    cam.dof.use_dof=True;cam.dof.focus_distance=dist;cam.dof.aperture_fstop=39.;cam.dof.aperture_blades=9
    co=ring*.756+front*dist
    view=obj(cam.name,cam,eye,co);view.rotation_mode='QUATERNION';view.rotation_quaternion=(-front).to_track_quat('-Z','Y')
    view['site']=j;view['focus_distance_m']=dist;view['framing']='Moving with the same terminal fan'
    views[letter]=j
D.texts.new('Keys | bloom and release ledger').from_string(json.dumps(dict(sites=register,views=views),separators=(',',':')))
s['flower_sites']=len(register);s['bloom_count']=sum(r['n']for r in register)
s['wing_flight_count']=len(flights)
s.frame_set(1);bpy.context.view_layer.update()
s.render.filepath='//frames/Keys-'
for t,title in [(2474,'Calyces emerge'),(2486,'Flowers under the first leaves'),(2511,'Two wings at each seed'),(2561,'Fruit ripens'),(2578,'Nutlets begin to spin away'),(2639,'Pedicels empty'),(2666,'Another spring')]:
    s.timeline_markers.new(title,frame=t)
D.texts.new('Open first · Keys in the wind').from_string("""F is the inherited tracking view and A is the same garden at fixed scale.
H, I, J and K follow four of the original fifteen fruit sockets. Try them
at f2486, 2511, 2561 and 2592. C shows the lower twig and its new bends.
The first June keys remain in collection 13. The next two spring cohorts
are in 18. Every separate wing in 18 is cut from the corresponding
earlier surface and retains the vertex index of its source. The archived
action is named in the original fruit object's custom properties.
Dates, number of fertile flowers and autorotation paths are authored
illustrations. This is not a pollination, weather or collision simulator.
""")
D.texts.new('Source · keys_in_the_wind.py').from_string(Path(__file__).read_text())
say('saving',len(D.objects));bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
say('size',dst.stat().st_size)

