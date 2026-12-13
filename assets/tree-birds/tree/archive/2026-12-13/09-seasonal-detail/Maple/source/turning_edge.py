"""Maple | The turning edge. Develop Maple-First-Forks in place, then save only to a NEW path."""
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,sqrt,hypot,exp,pi,tau
import bpy,sys,hashlib,random,numpy as np,collections
D=bpy.data; C=D.collections; s=bpy.context.scene
src=Path(D.filepath).resolve();dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not dst.exists() and src!=dst
parent=hashlib.sha256(src.read_bytes()).hexdigest()
assert parent=='251daf4580c5845b6142d767ecc6d473746087dee2885c7737af03fd4acadc08'
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
def say(*v):print('EDGE',*v,flush=True)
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
s.name='Maple | The turning edge'
s['starting_commit']='13fe43e468a02f878b3b6c1e486ab0d1660fdeb8'
s['parent_maple_sha256']=parent
s.frame_set(1)
field=find(D.objects,'Acer | higher resolution sway')
W={x['source_organ_id']:x for x in C['Source woody axes'].objects}
assert len(W)==2889 and s.frame_end==2772 and s.camera.name.startswith('F ·')
R=random.Random(370622);U=R.uniform
collection=C.new('16 | Leaf load, buds and close study');s.collection.children.link(collection)
# A single shared spline space: stems, wood, leaves, scars and fruit. The
# young leader follows a changing line of light before the crown settles.
# The first four low knots stay quiet, including every one at or below grade.
base=read(field,'Basis')
keys=[field.shape_key_add(name=q,from_mix=False)for q in [
'09 | Young arms follow the opening','10 | Weight of a green crown',
'11 | Breath through the forks','12 | Rebound along the grain','13 | Fans of light']]
for k in keys[2:4]:k.slider_min=-1
for j,row in enumerate(base):
    p=V(row);x,y,z=[p[i]*field.scale[i]+field.location[i]for i in range(3)]
    u=smooth((z-.271)/.78);r=hypot(x,y);outer=smooth((r-.19)/2)
    leader=exp(-.61*(x*x+y*y))
    lift=u*(.34+.66*outer);h=smooth((z-.39)/3.)
    # A pair of eccentric bows opens up the nearly vertical juvenile spires.
    a=sin(5.84*z+1.71*x+.93*y);b=cos(4.8*z-2.9*x+.61*y)
    bow=(u*(.125*a+.131*sin(2.64*z+.96*x)+.106*leader*sin(1.89*z)),
          u*(.137*b+.094*sin(3.3*x+2.3*z-.63*y)),
          lift*(.16*sin(3.74*x+z)+.157*cos(2.96*y-1.14*x+2*z)))
    load=(.031*x*lift,.022*y*lift,-u*(.047*h+outer*(.115+.052*sin(x*2.3+y*.98+z))))
    p1=.57*z+.53*x-.68*y
    mag=u*(.027+.031*outer+.019*h+.007*cos(z*5.))
    pulse=(mag*cos(p1),mag*.56*sin(p1-.51),-.66*mag*sin(1.84*p1))
    echo=(mag*sin(p1),-.65*mag*cos(p1-.51),.53*mag*cos(1.84*p1))
    # Leaf shelves separate at the rim, exposing the bent arms below them.
    def bank(cx,cy,cz,rx,ry,rz):
        return exp(-((x-cx)/rx)**2-((y-cy)/ry)**2-((z-cz)/rz)**2)
    lobe=bank(-2.17,-.28,2.3,1.31,2.5,.81)
    upper=bank(-1.31,.01,3.33,1.32,2.2,.76)
    bough=bank(1.93,-.17,2.95,1,1.14,.9)
    tilt=(u*(-.063*x*outer-.067*upper),
          lift*sin(x*1.31-z*2.64)*.139,u*(.22*upper-.22*lobe+.195*bough+
          outer*(.145*cos(z*2.94+1.2*y-.84*x)+.135*sin(2.6*x+.69*y-.84*z))))
    for key,delta in zip(keys,[bow,load,pulse,echo,tilt]):
        key.data[j].co=p+V(tuple(v/field.scale[i]for i,v in enumerate(delta)))
curve(keys[0],'value',[(1,.21),(100,.68),(359,.88),(740,1),(1260,.85),(1710,.64),(1950,.44),(2190,.25),(2501,.07)])
curve(keys[1],'value',seasons([(0,.79),(40,1),(77,.92),(86,.76),(104,.093),(118,.01),(135,.018),(152,.24),(168,.63)]))
for i,key in enumerate(keys[2:4]):
    def gust(t,i):
        amp=(.59+.22*sin(.041*t)+.135*cos(.098*t)+.05*sin(.149*t))*(1.-.12*smooth((t-1510)/540.))
        phase=.156*t+.43*sin(.068*t)+1.5708*i
        return amp*(.74*cos(phase)+.18*sin(.335*t+1.3*i)+.08*cos(.523*t+.37*i))
    curve(key,'value',[(t,gust(t,i))for t in range(-3,2778,3)])
curve(keys[4],'value',[(1,0),(764,.07),(1260,.26),(1650,.45),(2030,.45),(2250,.69),(2540,.95)])
say('field',len(base))
# Place a fresh scaled bud around the cut end of each substantial young twig.
# Each pointed scale is real folded tissue on the original axis. When a leader
# extends, its closing bud is overtaken by growth at that particular node.
def cloth(label,rgb,rough):
    m=D.materials.new('Dormant scale | '+label);m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=rough;bs.inputs['IOR'].default_value=1.39
    return m
mats=[cloth('carmine',(.272,.018,.011),.41),cloth('ochre at the fold',(.492,.157,.037),.44),
      cloth('blush',(.399,.039,.017),.43),cloth('plum',(.128,.008,.009),.5),
      cloth('young heart',(.228,.291,.027),.55)]
def scales():
    P=[];faces=[];ids=[]
    def blade(origin,r,h,angle,flare,mat):
        start=len(P)
        for j,(zz,w,rr)in enumerate([(0,.59,.16),(.14,.99,.69),(.33,.95,.92),(.65,.77,.86),(.87,.44,.63),(1.,.022,.46)]):
            for i in range(7):
                t=(i-3)/3;phi=angle+w*t
                rho=rr*r*(1.-.21*t*t)+flare*r*zz*zz
                P.append((rho*cos(phi),rho*sin(phi),origin+h*zz-.14*h*t*t*w))
                if i*j:
                    v=len(P)-1;faces.append((v-8,v-7,v,v-1));ids.append(1 if i==1 and j>1 else mat)
        faces.append(tuple(range(start+6,start-1,-1)));ids.append(3)
    for layer in range(4):
        for side in (0,pi):
            blade(-.41+.51*layer,1.09-.164*layer,2.34+.085*layer,
                  side+pi*.5*(layer%2)+.19*layer,.07+.061*(3-layer),[3,0,2,4][layer])
    for side in (.5,pi+.5):blade(-.65,1.20,1.19,side,.22,0)
    m=D.meshes.new('Acer | paired imbricate bracts');m.from_pydata(P,[],faces)
    for mat in mats:m.materials.append(mat)
    m.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
    m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=np.bool_));m.update()
    return m
m=scales();children=collections.defaultdict(list)
for x in W.values():
    if x['attachment_along']>.987:children[x['source_parent_id']].append(x['spring_frame'])
n=0
for k,o in sorted(W.items(),key=lambda it:it[1]['tip_frame']):
    arrival=float(o['tip_frame'])
    if arrival>1620:break
    e=min(children[k]+[min(1746.,arrival+387.)])
    if e-arrival<4:continue
    pts=read(o,'First-year wood').reshape(-1,16,3)
    centers=pts.mean(axis=1);tip=V(centers[-1]);d=V(centers[-1]-centers[0])
    if d.length<.045:continue
    r=float(np.linalg.norm(pts[-1]-centers[-1],axis=1).mean())
    thick=min(.00246,max(.00121,r*1.27))*U(.91,1.12)
    # Collar penetrates the existing shoot; taper sits in front of the cut.
    bud=D.objects.new('Winter bud | '+k,m);collection.objects.link(bud)
    bud['axis']=k;bud['emergence']=arrival;bud['retirement']=e
    bud.location=o.location+tip-d.normalized()*.00031
    bud.rotation_mode='QUATERNION';bud.rotation_quaternion=d.to_track_quat('Z','Y')
    bud.modifiers.new('Carry with the branch','LATTICE').object=field
    for nm in ['hide_render','hide_viewport']:
        curve(bud,nm,[(arrival-.1,True),(arrival,False),(e+2.,True)])
    points=[(arrival,.19),(min(arrival+3.,e-1.),1.),(e,.94),(e+2,.01)]
    for t in range(115,1748,180):
        if arrival+3<t<e-18:points.extend([(t,1.18),(t+14,1.28)])
    curve(bud,'scale',[(t,(thick*v,thick*v,1.17*thick*v))for t,v in sorted(points)])
    n+=1
s['tip_scales']=n;say('working buds',n)
# Small oblong pores travel with each twig. The old mature cortex still
# replaces the surface as the tree gets older. No map needs a world anchor.
nt=W[s['tree_root_id']].data.materials[0].node_tree;N=nt.nodes
tex=node(nt,'ShaderNodeTexCoord','Pores | local shoot space',-1610,-4480)
sc=node(nt,'ShaderNodeVectorMath','Pores | across grain',-1380,-4430);sc.operation='MULTIPLY'
nt.links.new(tex.outputs['Object'],sc.inputs[0]);sc.inputs[1].default_value=(390,385,1575)
noise=node(nt,'ShaderNodeTexNoise','Pores | tiny lozenges',-1160,-4430)
noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=1.4
nt.links.new(sc.outputs[0],noise.inputs[0])
pore=span(nt,noise.outputs[0],.636,.743,0.,.85,'Pores | pale edges',-886,-4430)
twig=N['From new growth to old grain'].inputs[1]
result=mix(nt,pore,twig.links[0].from_socket,(.545,.348,.125,1.),'Pores | young wood',-496,-4430)
nt.links.new(result,twig)
# Previously a developing 0.8 m whip waited until its very last millimetre
# was in place before *any* leaves opened. Keep its existing stations,
# but make their roots travel along the extending shoot, before the wind
# field. This is the exact linear In-the-bud interval, not a scene clock
# approximation. No new branch or duplicated fan is introduced.
import json
B=find(s.objects,'Acer | young leaf pairs')
notes=json.loads(find(D.texts,'First forks ·').as_string())['pairs']
attrs=B.data.attributes
cnt=len(notes)
def store_mesh(name,data,kind='FLOAT'):
    attr=attrs.new(name,kind,'POINT')
    attr.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',np.asarray(data,'f').ravel())
def read_prop(name):
    arr=np.empty(cnt,dtype='f');attrs[name].data.foreach_get('value',arr)
    return arr
start=np.zeros(cnt,'f');end=np.ones(cnt,'f');delta=np.zeros((cnt,3),'f')
old=read_prop('first_flush');fresh=old.copy();bud=read_prop('bud_birth')
curves={};count=0;axes=set()
for i,k,node_id,side,u in notes:
    axis=W[k]
    t0,t1=axis['spring_frame'],axis['tip_frame']
    if t1-t0<13.0 or t1-t0>49. or t0<180 or u<.19:continue
    if k not in curves:
        rows=read(axis,'Basis').reshape(-1,16,3).mean(1)
        folded=read(axis,'In the bud').reshape(-1,16,3).mean(1)
        line=axis.data.shape_keys.animation_data.action.fcurves.find('key_blocks["In the bud"].value')
        curves[k]=rows,folded,line
    a,b,line=curves[k]
    if np.linalg.norm(a[-1]-a[0])<.16:continue
    if len(line.keyframe_points)!=2:continue
    assert line.keyframe_points[0].interpolation=='LINEAR'
    assert abs(line.evaluate(t0)-1)<.0001 and abs(line.evaluate(t1))<.0001
    active=t0+(t1-t0)*(.317+.478*u)
    # Half-mates share a node, with a small natural delay between them.
    fresh[i]=active-1800+min(.8,.38*(old[i]+1800-t1))
    bud[i]=active-1800
    pt=b[0]+u*(b[-1]-b[0])+np.array(axis.location)
    delta[i]=pt-np.array(B.data.vertices[i].co)
    start[i]=t0;end[i]=t1;count+=1;axes.add(k)
attrs['first_flush'].data.foreach_set('value',fresh)
store_mesh('previous_bud_birth',read_prop('bud_birth'));store_mesh('previous_opening',old)
attrs['bud_birth'].data.foreach_set('value',bud)
store_mesh('folded_socket',delta,'FLOAT_VECTOR');store_mesh('emergence',start);store_mesh('extension_end',end)
B.data.update()
reach=D.node_groups.new('Acer | sockets travel on extending internodes','GeometryNodeTree')
for mode in ('INPUT','OUTPUT'):reach.interface.new_socket(name='Geometry',in_out=mode,socket_type='NodeSocketGeometry')
srcg=node(reach,'NodeGroupInput','Original stations',-340,330)
dstg=node(reach,'NodeGroupOutput','To wind field',585,330)
tick=node(reach,'GeometryNodeInputSceneTime','Calendar',-925,118)
def att(name,kind,y):
    t=node(reach,'GeometryNodeInputNamedAttribute',name,-932,y)
    t.data_type=kind;t.inputs['Name'].default_value=name
    return t.outputs['Attribute']
phase=node(reach,'ShaderNodeMapRange','Expansion from the bud',-575,75)
phase.interpolation_type='LINEAR';phase.clamp=True
for i,item in enumerate([tick.outputs['Frame'],att('emergence','FLOAT',-31),att('extension_end','FLOAT',-236),1.,0.]):
    connect(reach,item,phase.inputs[i])
shift=node(reach,'ShaderNodeVectorMath','Withdraw into the node',-155,-120);shift.operation='SCALE'
reach.links.new(att('folded_socket','FLOAT_VECTOR',-483),shift.inputs[0]);reach.links.new(phase.outputs[0],shift.inputs['Scale'])
seat=node(reach,'GeometryNodeSetPosition','Along the extending shoot',250,325)
reach.links.new(srcg.outputs['Geometry'],seat.inputs['Geometry']);reach.links.new(shift.outputs[0],seat.inputs['Offset'])
reach.links.new(seat.outputs['Geometry'],dstg.inputs['Geometry'])
mod=B.modifiers.new('Travel with the elongating shoot','NODES');mod.node_group=reach
B.modifiers.move(len(B.modifiers)-1,0)
assert [m.type for m in B.modifiers]==['NODES','LATTICE','NODES']
s['travelling_petiole_bases']=count;s['active_extension_count']=len(axes)
say('travelling sites',count,len(axes))
# Fine bark grooves follow the outer fork, not a projected world texture.
# Evaluate in stored annual tangential coordinates on the four outer skins.
# A mask keeps this detail off of all unrelated inherited fine twigs.
skins=[D.objects['Cambium | fluted collar · occluded scars']]+[o for o in s.objects if o.name.startswith('Silver branch |')]
assert len(skins)==4
for sh in skins:
    assert sh.data.materials[0]==W[s['tree_root_id']].data.materials[0]
    p=read(sh,'Annual cambium')+np.array(sh.location)
    sh.data.attributes.new('outer_grain','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(p,dtype='f').ravel())
    sh.data.attributes.new('old_arm','FLOAT','POINT').data.foreach_set('value',np.ones(len(p),'f'))
def marker(name,x,y):
    key=node(nt,'ShaderNodeAttribute',name,x,y);key.attribute_name=name;return key
grain=marker('outer_grain',-2010,-5180);vis=marker('old_arm',-2060,-5750)
stretch=node(nt,'ShaderNodeVectorMath','Follow the grain',-1710,-5180);stretch.operation='MULTIPLY'
nt.links.new(grain.outputs['Vector'],stretch.inputs[0]);stretch.inputs[1].default_value=(32.,32.,9.1)
def weather(label,co,scale,detail,dist,x,y):
    tex=node(nt,'ShaderNodeTexNoise',label,x,y)
    tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=detail
    tex.inputs['Roughness'].default_value=.641;tex.inputs['Distortion'].default_value=dist
    nt.links.new(co,tex.inputs[0]);return tex.outputs[0]
bands=weather('Pewter and ash',stretch.outputs[0],1.,4.71,.42,-1460,-5180)
moss=weather('A scatter of pale lichen',grain.outputs['Vector'],9.3,5.8,.27,-1460,-5635)
corte=ramp(nt,bands,[(.26,(.018,.013,.010)),(.746,(.342,.318,.226)),(.44,(.077,.058,.046)),(.512,(.189,.161,.120)),(.584,(.223,.20,.179))],'Soft scales',-1090,-5160)
tint=span(nt,moss,.563,.655,0.,.696,'Moss and lichen',-1100,-5580)
cover=mix(nt,tint,corte,(.195,.221,.118,1.),'Weathering on the sleeves',-760,-5390)
opacity=calc(nt,'MULTIPLY',vis.outputs['Fac'],.54,'Organic marks',-1000,-5860)
socket=N['Principled BSDF'].inputs['Base Color']
tinted=mix(nt,opacity,socket.links[0].from_socket,cover,'Maturing through the old skin',-390,-5370)
nt.links.new(tinted,socket)
bump=node(nt,'ShaderNodeBump','Grain and silver flecks',-174,-5790)
bump.inputs['Distance'].default_value=.00214
nt.links.new(opacity,bump.inputs['Strength']);nt.links.new(bands,bump.inputs['Height'])
norm=N['Principled BSDF'].inputs['Normal']
nt.links.new(norm.links[0].from_socket,bump.inputs['Normal']);nt.links.new(bump.outputs[0],norm)
N['Scale · cross grain'].inputs[1].default_value=(48.,46.,219.)
# Gentle uneven turns across each fan. Keep the petiole itself fixed.
# The same continuous displacement carries the raised vein strips with it.
for j,obj in enumerate(find(C,'07 |').objects):
    A=read(obj,'Basis');Q=A.copy();x,y=(A-A[0])[:,:2].T
    radius=np.hypot(x,y)
    theta=np.arctan2(x,y)
    w=j*2.399
    furrows=(.037*np.sin(9.1*theta+.83*w)+.023*np.sin(13.4*theta-w+.7*y))*radius**1.48
    roll=.081*np.sin(4.3*x+1.7*y+w)*radius**1.27+.008*np.sin(41.*radius+2.76*theta+w)*radius
    Q[:,2]+=furrows+roll
    Q[:,0]+=.041*radius**1.53*np.sin(6*y+w)
    Q[526:582]=A[526:582]
    v=obj.shape_key_add(name='Marginal roll in the light',from_mix=False)
    v.data.foreach_set('co',np.asarray(Q,'f').ravel())
    curve(v,'value',[(t,.64+.184*sin(.132*t+w)+.077*cos(.232*t-.42*w))for t in range(-1,2780,5)])
# A soft second pitch per petiole. Wind travels at a different rate across
# the spread of the tree. Blend into each original ground angle on landing.
groups={m.node_group for obj in s.objects for m in obj.modifiers if m.type=='NODES' and m.node_group and m.node_group.nodes.get('Unfold opposite pairs')}
for g in groups:
    G=g.nodes;link=g.links.new
    def op(*a):return calc(g,*a)
    t=G['Local frame · retain the clearing calendar'].outputs[0]
    offset=op('MULTIPLY',t,.303,'Air | moving front',-2150,-2820)
    pos=node(g,'ShaderNodeSeparateXYZ','Air | across the tree',-2160,-3110)
    link(G['Bending socket'].outputs[0],pos.inputs[0])
    d=op('MULTIPLY',pos.outputs[0],1.79,'Air | travel',-1960,-3100)
    p=op('ADD',offset,d,'Air | wave',-1730,-2860)
    phase=op('MULTIPLY',G['sway'].outputs['Attribute'],.538,'Air | each pair',-1730,-3090)
    w=op('ADD',p,phase,'Air | phase shift',-1510,-2960)
    rise=op('SINE',w,None,'Air | lift',-1290,-2960)
    amp=op('MULTIPLY',rise,.077,'Air | glancing light',-1000,-3020)
    # Change the incidence of the fans, not their location. Existing young
    # blades used a very uniform near-horizontal pitch in the first shots.
    roll=op('COSINE',phase,None,'Fan | individual spread',-1460,-3300)
    tilt=op('MULTIPLY',roll,-.173,'Fan | tip under weight',-1220,-3300)
    delta=op('ADD',tilt,amp,'Fan | pitch with breeze',-879,-3300)
    val=op('ADD',delta,G['Math.008'].outputs[0],'Fan | hinge at point',-660,-3300)
    link(val,G['Combine XYZ'].inputs[0])
    G['Math.012'].inputs[0].default_value=.188
say('leaf fields',len(groups))
# A windward edge can go amber while the folded interior is still olive.
# The gradient belongs to each local leaf ray, not to a projected texture.
pal=find(C,'07 |').objects[0];nt=pal.data.materials[0].node_tree;N=nt.nodes
def op(*a):return calc(nt,*a)
N['Summer chlorophyll'].inputs[1].default_value=(.0028,.019,.0095,1)
N['Summer chlorophyll'].inputs[2].default_value=(.156,.359,.021,1)
N['Copper bud flush'].inputs[1].default_value=(.274,.019,.022,1)
N['Copper bud flush'].inputs[2].default_value=(.66,.687,.115,1)
N['Mix (Legacy).009'].inputs[1].default_value=(.506,.034,.005,1)
N['Mix (Legacy).009'].inputs[2].default_value=(.995,.419,.029,1)
N['Mix (Legacy).010'].inputs[1].default_value=(.111,.0007,.017,1)
N['Mix (Legacy).010'].inputs[2].default_value=(.953,.008,.018,1)
# Shadow depth and warmer late-season colour on a branch-by-branch scale.
N['Branch microclimate'].inputs['Scale'].default_value=.774
N['Branch microclimate'].inputs['Detail'].default_value=2.46
N['Math.006'].inputs[1].default_value=1.113
N['Math.007'].inputs[1].default_value=.193
warm=N['Windward tips turn first'];warm.inputs[3].default_value=-.079;warm.inputs[4].default_value=.142
crest=N['Ray coordinates'].outputs[1]
teeth=span(nt,crest,.094,.76,-.066,.082,'Exposure | late to the heel',-1490,-5000)
branch=N['Autumn wave'].outputs[0]
turn=op('ADD',branch,teeth,'Exposure | colour runs inward',-1170,-4800)
nt.links.new(turn,N['Math.009'].inputs[0])
N['Map Range'].inputs[1].default_value=.389;N['Map Range'].inputs[2].default_value=.622
N['Map Range.001'].inputs[1].default_value= .625;N['Map Range.001'].inputs[2].default_value= .875
rnd=N['Object Info.001'].outputs['Random']
mist=span(nt,N['Math.008'].outputs[0],.346,.93,.08,.94,'Light | pockets in green',-1090,-5250)
nt.links.new(mist,N['Summer chlorophyll'].inputs[0])
wine=span(nt,N['Math.008'].outputs[0],.372,.825,.055,.96,'Exposure | dark to bright',-1090,-5530)
nt.links.new(wine,N['Mix (Legacy).010'].inputs[0])
# Warm, translucent new edges; low colour contrast near the central veins.
tint=span(nt,crest,.403,.83,.03,.64,'Spring | narrow bronze tips',-820,-5080)
s1=N['Copper bud flush'].outputs[0]
edge=mix(nt,tint,s1,(.365,.021,.013,1.),'Spring | bronze',-520,-5170)
nt.links.new(edge,N['Mix (Legacy).008'].inputs[2])
N['Base transmission'].inputs[1].default_value=.249
N['Tip transmission'].inputs[1].default_value=.283
N['Principled BSDF'].inputs['Roughness'].default_value=.542
N['Tissue variation'].inputs[0].default_value=.657
N['Mix (Legacy).011'].inputs[1].default_value=(.306,.286,.237,1)
N['Mix (Legacy).011'].inputs[2].default_value=(1.47,1.53,1.28,1)
# Soft colour and angle changes as the ground moves between shade and sun.
# The inherited lights are kept. Winters have a cool, lower sun and a
# subdued garden. Golden late light grazes the bark after the leaf drop.
sun=D.objects['October | clearing light']
curve(sun.data,'energy',seasons([(0,3.08),(35,3.21),(64,3.02),(81,3.3),(100,2.61),(122,1.94),(146,2.32),(166,2.86)]))
curve(sun.data,'color',seasons([(0,(1.,.928,.773)),(40,(1.,.97,.849)),(78,(1.,.82,.57)),(94,(1.,.847,.646)),(118,(.79,.869,1.)),(139,(.862,.924,1.)),(161,(1.,.924,.792))]))
sun.rotation_mode='QUATERNION'
curve(sun,'rotation_quaternion',[(t,V((3.3,-v,-h)).to_track_quat('-Z','Y'))for t,(v,h) in seasons([(0,(.87,4.6)),(31,(1.22,5.3)),(75,(1.41,3.64)),(118,(.39,2.42)),(141,(.55,3.1)),(154,(.82,3.64))])])
sky=s.world.node_tree.nodes['Background'];sky.inputs['Strength'].default_value=.445
for q in s.objects:
    if q.type!='LIGHT' or q==sun:continue
    if q.name.startswith('Pavilion | rim'):q.data.energy*=1.21
    elif q.name.startswith('Sky spill'):q.data.energy*=.78
    elif q.name.startswith('Canopy rim'):q.data.energy*=.86
    elif q.name.startswith('Pavilion'):q.data.energy*=.875
for m in [D.objects['Native distant shaded garden'].data.materials[0],
          D.objects['Unbroken soil, distant woodland blur'].data.materials[0]]:
    nt=m.node_tree
    slot=nt.nodes['Principled BSDF'].inputs['Base Color']
    gain=node(nt,'ShaderNodeRGB','A slower turn in the grove',775,-2090)
    curve(gain.outputs[0],'default_value',seasons([(0,(.87,.95,.86,1)),(32,(.74,.89,.77,1)),
          (82,(.845,.764,.716,1)),(100,(.768,.70,.76,1)),(124,(.72,.76,.997,1)),(148,(.67,.84,.88,1))]))
    blend=mix(nt,1.,slot.links[0].from_socket,gain.outputs[0],'Season in the shade',973,-2090,'MULTIPLY')
    nt.links.new(blend,slot)
# A new, independent macro angle, not a crop of the delivery image.
s.frame_set(1);bpy.context.view_layer.update()
g=bpy.context.evaluated_depsgraph_get()
ao=W['2e31c1cfebe2b7ef5cd29819']
points=np.array([v.co[:] for v in ao.evaluated_get(g).data.vertices]).reshape(-1,16,3).mean(1)
tip=ao.location+V(points[-1])
cd=D.cameras.new('G · Maple | opening bud');cam=D.objects.new(cd.name,cd);collection.objects.link(cam)
cd.lens=110;cd.sensor_width=36;cd.clip_start=.001;cd.clip_end=190;cd.dof.use_dof=True
cd.dof.aperture_blades=11;cd.dof.aperture_fstop=30;cd.dof.focus_distance=.593
cam.rotation_mode='QUATERNION';cam.rotation_quaternion=V((-.58,1.,-.27)).to_track_quat('-Z','Y')
cam.location=tip+V((-.005,0,-.049))+cam.rotation_quaternion@V((0,0,.593))
for t,name in [(1,'G | Near the top bud'),(2612,'The very last fans'),(2730,'The next summer')]:
    s.timeline_markers.new(name,frame=t)
s['variation']='Five shared spline controls, folded bud scales on young terminal wood, mobile leaf incidence, colour crossing each blade, seasonal light.'
s.render.filepath='//frames/Turning-edge-'
D.texts.new('Open first · The turning edge').from_string("""The first forks are still the same 2,889 stems. The
new folded buds, in collection 16, inherit the wind space of those stems.
At frame one use G for a close look, F for the whole sequence. In field
13, keys 09–13 separate the reach of young arms, the bending effect of
a crown in leaf, two delayed gusts and layers of foliage in older wood.
Try 760, 1260, 2552, 2596, 2612, 2645 and 2670. Solar colour and direction
now belong to the seasonal time line. This is authored motion in one
Blender file, not a cultivar forecast, a simulation or a mobile runtime.
""")
D.texts.new('Source · turning_edge.py').from_string(Path(__file__).read_text())
s.frame_set(1);bpy.context.view_layer.update()
say('saving',len(D.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
say('size',dst.stat().st_size)

