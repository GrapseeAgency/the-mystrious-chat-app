"""Maple | Rootward. Continue the published Keys-in-the-Wind master in place, then save only to a NEW path."""
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,sqrt,hypot,exp,pi,tau
import bpy,sys,hashlib,random,numpy as np,collections
D=bpy.data; C=D.collections; s=bpy.context.scene
src=Path(D.filepath).resolve();dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not dst.exists() and src!=dst
parent=hashlib.sha256(src.read_bytes()).hexdigest()
assert parent=='881264a703114e998f9e5b8af5b460073ffb9ea35f0ba4cf7cd1655905b73700'
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
def say(*v):print('ROOT',*v,flush=True)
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
s.name='Maple | Rootward'
s['starting_commit']='aadab3d1b7ec2a958b0c8c0285389def3d85f08a'
s['parent_maple_sha256']=parent
s.frame_set(1)
field=find(D.objects,'Acer | higher resolution sway')
W={x['source_organ_id']:x for x in C['Source woody axes'].objects}
assert len(W)==2889 and s.frame_end==2772 and s.camera.name.startswith('F ·')
R=random.Random(2321588);U=R.uniform
collection=C.new('19 | Rootward · open garden');s.collection.children.link(collection)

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

# Sample *this trunk's* existing basal deposition in local space, before
# computing the spreading foot. Only use the inherited calendar and wood.
root=W[s['tree_root_id']]
mantle=find(s.objects,'Cambium | fluted collar')
assert len(mantle.data.vertices)==76*191
def radial_clock(o):
    block=o.data.shape_keys;basis=read(o,0)[:16].astype(float)
    action=block.animation_data.action.fcurves;sample=[]
    for k in list(block.key_blocks)[1:]:
        motion=action.find(k.path_from_id('value'))
        if not motion:continue
        sample.append((motion,read(o,k.name)[:16]-read(o,k.relative_key.name)[:16]))
    trace={}
    for t in range(1,2773):
        A=basis+sum(v*fc.evaluate(t) for fc,v in sample)
        trace[t]=float(np.linalg.norm(A[:8]-A[8:],axis=1).mean())
    return trace
clock=radial_clock(root)
say('starting wood',[(i,round(clock[i]*1000,3))for i in (1,760,1260,1801,2190,2596)])
assert .004<clock[1]<.007 and .25<clock[2596]<.3
def response(a,b,power=1.):
    # Keep the transition continuous through each growing season. Retain
    # each start and end of a rest period instead of rounding to years.
    u=np.maximum.accumulate([max(0.,min(1.,(clock[t]-a)/(b-a))) for t in clock])**power
    changes=np.diff(u,prepend=u[0])
    use=(np.arange(len(u))%8)==0
    con=changes>1.e-8
    use[:-1]|=(con[:-1]!=con[1:]);use[1:]|=(con[:-1]!=con[1:])
    use[-1]=True
    return [(int(j+1),float(u[j])) for j in np.nonzero(use)[0] if con[j] or j==0 or j==len(u)-1 or con[j+1] or con[j-1]]
# There is no new trunk or disconnected root mesh. Seven angular ridges
# carry the outside of the old collar right down into the clearing. Each
# shoulder has a different age and follows its own uneven grain.
B=read(mantle,0).reshape((-1,76,3));T=read(mantle,'Annual cambium').reshape(B.shape)
centres=T.mean(1,keepdims=True);xy=T[:,:,:2]-centres[:,:,:2]
r=np.linalg.norm(xy,axis=2);ray=xy/r[:,:,None]
az=np.arctan2(ray[:,:,1],ray[:,:,0]);ht=np.maximum(T[:,:,2]+.008,0)
def wrap(q):return np.arctan2(np.sin(q),np.cos(q))
tracks=[]
def grow(keyname,dx,start,finish,late):
    v=key(mantle,keyname,(B+dx).reshape((-1,3)))
    knots=response(start,finish,late);track(v,knots,'LINEAR')
    tracks.append(dict(key=keyname,from_mm=start*1000,to_mm=finish*1000,exponent=late,knots=len(knots)))
wood=np.zeros_like(B);grab=wood.copy()
# The spaces between roots flare much less than the exposed shoulders.
wood[:,:,:2]=ray*(.040*np.exp(-ht/.091)+.016*np.exp(-ht/.199))[:,:,None]
wood[:,:,2]=-.013*np.exp(-ht/.076)
grow('Collar | the foot of the leader',wood,.035,.283,.92)
outspread=wood.copy()
# initial direction, exposed run, half-width, height scale, turn, first diameter, final diameter
sides=[(-2.97,.207,.17,.10,.097,.052,.274),
    (-2.31,.318,.166,.141,-.124,.046,.272),
    (-1.53,.17,.192,.115,.15,.092,.279),
    (-.96,.376,.17,.104,-.143,.039,.285),
    (-.089,.257,.189,.112,.188,.072,.259),
    (.879,.267,.21,.082,-.119,.095,.265),
    (2.006,.303,.19,.102,.115,.041,.286)]
for num,(direction,run,half,height,turn,start,finish) in enumerate(sides):
    z=ht/height
    q=direction+turn*(1.-np.exp(-z*1.69))+.041*np.sin(2.28*z+num)
    delta=wrap(az-q)
    width=half+.055*z
    bulb=np.exp(-np.abs(delta/width)**1.79)
    foot=run*bulb*(.78*np.exp(-z*2.39)+.22*np.exp(-z*.82))
    knee=.047*np.exp(-(delta/(width+.139))**2-((z-1.15)/.92)**2)
    rib=(.014+.003*(num%3))*np.exp(-(delta/(width*.71))**2-((z-2.31)/1.13)**2)
    if num in (1,3,5):
        # A narrow spur just above grade on three established roots.
        foot+=.126*np.exp(-(wrap(delta-.24)/.084)**2-4.1*z)
    extension=(foot+knee+rib)*np.clip((.53-ht)/.10,0.,1.)
    P=np.zeros_like(B);P[:,:,:2]=ray*extension[:,:,None]
    P[:,:,2]=-.006*bulb*np.exp(-2.1*z)
    grow('Collar | root shoulder %02d'%(num+1),P,start,finish,.8+num%3*.16)
    outspread+=P
# New cortical coordinates follow mature fluting, not the ground plane.
# Stick each pore and patch of weathered skin to one piece of the tree.
dP=outspread.reshape((-1,3))
grain=attr(mantle,'outer_grain',3)
addattr(mantle,'before_flare',grain,3)
mantle.data.attributes['outer_grain'].data.foreach_set('vector',np.asarray(grain+dP,dtype='f').ravel())
s['wood_ridges']=len(sides)
D.texts.new('Rootward | seven shoulders').from_string(json.dumps(dict(curves=tracks,rows=sides)))
say('root shoulders',len(sides))

# Japanese maple keeps a smoother, silver-grey skin with gentle ridges.
# Give the lower contact zone a damp edge and life in the flutes without
# applying bark of an old oak to the leader or the first supple shoots.
nt=root.data.materials[0].node_tree;N=nt.nodes
def noise(nt,coord,scale,depth,dist,title,x,y):
    a=node(nt,'ShaderNodeTexNoise',title,x,y)
    a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=depth
    a.inputs['Distortion'].default_value=dist;a.inputs['Roughness'].default_value=.64
    nt.links.new(coord,a.inputs[0]);return a.outputs[0]
def attribute(nt,name,x,y):
    v=node(nt,'ShaderNodeAttribute',name,x,y);v.attribute_name=name;return v
def axis(nt,V,q,x,y):
    a=node(nt,'ShaderNodeSeparateXYZ',q,x,y);nt.links.new(V,a.inputs[0]);return a.outputs
def stretch(nt,V,w,q,x,y):
    a=node(nt,'ShaderNodeVectorMath',q,x,y);a.operation='MULTIPLY';a.inputs[1].default_value=w
    nt.links.new(V,a.inputs[0]);return a.outputs[0]
coord=N['outer_grain'].outputs['Vector'];skin=N['old_arm'].outputs['Fac']
a=axis(nt,coord,'Stem | the height of this bark',-4220,-9050)
d=stretch(nt,coord,(53.,53.,25.),'Stem | rays along the grain',-4300,-8470)
fine=noise(nt,d,4.2,5.4,.26,'Stem | pores',-3870,-8550)
chip=noise(nt,d,1.,4.8,.69,'Stem | folded skin',-3530,-8390)
pool=noise(nt,coord,10.,3.,.28,'Stem | low moss',-3980,-9320)
base=calc(nt,'MULTIPLY',pool,-.181,'Stem | rising damp',-3640,-9140)
wet=calc(nt,'ADD',base,a[2],'Stem | bank shadow',-3360,-8990)
floor=span(nt,wet,-.048,.076,1.,0.,'Stem | root apron',-3090,-9150)
mottle=span(nt,fine,.549,.692,.1,.9,'Fluted bark | flecks',-3270,-9540)
sand=calc(nt,'MULTIPLY',floor,mottle,'Minute growth on the collar',-2730,-9420)
rough=ramp(nt,chip,[(.273,(.060,.050,.044)),(.78,(.242,.227,.195)),(.414,(.115,.107,.088)),(.53,(.166,.168,.151)),(.589,(.215,.207,.188))],'Silver-grey bark',-2970,-8500)
lichen=ramp(nt,pool,[(.24,(.034,.041,.017)),(.79,(.24,.221,.078)),(.465,(.071,.089,.027)),(.58,(.143,.149,.051))],'Old low flutes',-2440,-9410)
depth=calc(nt,'MULTIPLY',floor,.30,'Damp darkens the skin',-2450,-8870)
wash=mix(nt,depth,rough,(.051,.037,.027,1.),'Earth stains the collar',-2050,-8520)
mosaic=mix(nt,sand,wash,lichen,'Moss in the shade',-1740,-8680)
sock=N['Principled BSDF'].inputs['Base Color']
res=calc(nt,'MULTIPLY',skin,.711,'Older wood',-1430,-8990)
nt.links.new(mix(nt,res,sock.links[0].from_socket,mosaic,'Weathered bark on old arms',-1110,-8660),sock)
ns=N['Principled BSDF'].inputs['Normal']
bump=node(nt,'ShaderNodeBump','Fragments in the skin',-1350,-9620)
bump.inputs['Distance'].default_value=.000317
nt.links.new(res,bump.inputs['Strength']);nt.links.new(fine,bump.inputs['Height'])
nt.links.new(ns.links[0].from_socket,bump.inputs['Normal']);nt.links.new(bump.outputs[0],ns)
# Hinge the tips of actual palmate blades. New flesh folds in along its
# veins, opens unevenly, and curls to a crisp margin before autumn release.
for j,ob in enumerate(find(C,'07 |').objects):
    B=read(ob,0);P=B.copy();x,y=(B-B[0])[:,:2].T
    r=np.hypot(x,y);az=np.arctan2(x,y)
    a=2.399*j
    curve_width=np.clip((r-.42)/.57,0.,1.)
    lamina=curve_width**1.33
    P[:,0]-=lamina*x*(.150+.052*np.sin(az*6+a))
    P[:,1]-=lamina*(y*.172-.038*np.sin(a+az*3.8))
    P[:,2]+=lamina*(.13*np.sin(7.*az+.5*a)+.089*np.sin(3.73*x+.408*a)+.085*np.sin(5.81*y+.78*a))
    P[526:582]=B[526:582]
    t0=-4+j%11
    w=key(ob,'From a fold to paper',P)
    track(w,[(yr*180-51+f,v)for yr in range(17) for f,v in [(1,.84),(14+j%6,.55),(33,.10),(64,.03),(104+t0,.16),(133+t0,.44),(157+t0,.62),(169,.69)]])
# A branch sees a moving edge of shade, not a constant summer green.
nt=find(C,'07 |').objects[0].data.materials[0].node_tree;N=nt.nodes
coord=N['Palette | living ribs'].outputs['Vector']
grain=noise(nt,coord,29.,4.7,.38,'Lamina | dappled chlorophyll',-2820,-8740)
stain=span(nt,grain,.36,.673,.08,.82,'Leaf | bronze wash',-2440,-8980)
rib=N['Combine palmate veins'].outputs[0]
mark=span(nt,rib,.01,.435,.74,.17,'Leaf | exclude primary ribs',-2410,-9330)
power=calc(nt,'MULTIPLY',stain,mark,'Leaf | between the veins',-2070,-9090)
velvet=ramp(nt,grain,[(.228,(.34,.38,.24)),(.714,(1.33,1.42,1.21)),(.456,(.81,.73,.52)),(.562,(1.047,1.03,.86))],'Leaf | paper catches light',-2090,-8550)
for j,n in enumerate(('Principled BSDF','Translucent BSDF')):
    a=N[n].inputs[0]
    nt.links.new(mix(nt,power,a.links[0].from_socket,velvet,'Leaf | lit membrane %s'%j,-1510,-8660-j*350,'MULTIPLY'),a)
N['Copper bud flush'].inputs[2].default_value=(.51,.57,.158,1.)
N['Summer chlorophyll'].inputs[2].default_value=(.113,.303,.029,1.)
say('the flowering canopy and older cortex')

# All 90 flying wings retain their original 13 × 8 sections, from their
# own parent at the recorded site and at the original release time.
from mathutils import Euler
ledger=json.loads(D.texts['Keys | bloom and release ledger'].as_string())['sites']
keys=[D.objects[h['name']] for r in ledger for h in r['launches']]
assert len(keys)==90
wingmat=keys[0].data.materials
gradient=np.array([(k/12,cos(i*tau/8),sin(i*tau/8))for k in range(13)for i in range(8)])
for ob in keys:
    assert [m.name for m in ob.data.materials]==[m.name for m in wingmat]
    addattr(ob,'wing_silk',gradient,3)
    # The aerodynamic membrane has a cupped thicker leading edge, a
    # curling and thinning trailing edge and a slight twist into the distal tip.
    P=read(ob,0).reshape(-1,8,3);mid=P.mean(1);out=P.copy()
    for k in range(4,13):
        u=(k-4)/8
        normal=V(P[k,2]-P[k,6]).normalized()
        across=V(P[k,0]-P[k,4]).normalized()
        tangent=V(mid[k]-mid[k-1]).normalized()
        for m in range(8):
            width=cos(tau*m/8)
            strength=smooth(u*2.9)
            out[k,m]+=np.array(across*(.00054*width*sin(u*pi)*strength)+normal*strength*(.00056*(1-width*width)+.00063*u*width)-tangent*strength*.00023*width)
    key(ob,'Dried | cup and trailing edge',out).value=.935
    ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),dtype=bool))
    # Keep the saved stem, origin and motion. Subdivision only smooths
    # the paper-thin outer silhouette in final renders.
    edge=ob.modifiers.new('Wind | soften the wing tip','SUBSURF')
    edge.levels=1;edge.render_levels=1;edge.subdivision_type='CATMULL_CLARK'
    edge.use_limit_surface=True
for ix,m in enumerate(wingmat):
    nt=m.node_tree
    Vn=attribute(nt,'wing_silk',-2770,-1170)
    u,y,z=axis(nt,Vn.outputs['Vector'],'Fruit | section',-2510,-1160)
    fibres=stretch(nt,Vn.outputs['Vector'],(4.5,20.,3.8),'Fruit | red fibres',-2590,-620)
    knots=noise(nt,fibres,1.58,4.,.5,'Fruit | paper',-2230,-650)
    twist=calc(nt,'MULTIPLY',knots,.120,'Fruit | fine grain',-1960,-910)
    bend=calc(nt,'MULTIPLY',u,.867,'Fruit | sweep',-2180,-1420)
    curle=calc(nt,'ADD',bend,y,'Fruit | side veins',-1840,-1370)
    arc=calc(nt,'ADD',curle,twist,'Fruit | sweep each ray',-1630,-1110)
    phi=calc(nt,'MULTIPLY',arc,28.,'Fruit | rays',-1380,-1110)
    ray=calc(nt,'SINE',phi,None,'Fruit | raised margin',-1170,-1070)
    veins=span(nt,ray,.70,.985,0.,.42 if ix else .14,'Fruit | capillaries',-970,-1040)
    tone=ramp(nt,knots,[(.24,(.17,.096,.06)),(.76,(1.49,1.41,1.23)),(.425,(.57,.44,.26)),(.58,(1.16,.97,.75))],'Fruit | dry flecks',-1410,-1830)
    for j,node0 in enumerate([q for q in nt.nodes if q.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT')]):
        a=node0.inputs[0];z=-360-386*j
        # Copy the animated base colour to a node input so it is still
        # controlled by the master phenology, including the later crop.
        src=node(nt,'ShaderNodeRGB','Fruit | colour %s'%j,-1040,z)
        active=nt.animation_data.action if nt.animation_data else None
        path=a.path_from_id('default_value')
        src.outputs[0].default_value=a.default_value
        for fc in list(active.fcurves) if active else []:
            if fc.data_path==path:fc.data_path=src.outputs[0].path_from_id('default_value')
        sponge=mix(nt,.72,src.outputs[0],tone,'Fruit | fibre %s'%j,-742,z,'MULTIPLY')
        nt.links.new(mix(nt,veins,sponge,(.672,.335,.118,1.),'Fruit | sunlit vein %s'%j,-442,z),a)
        if node0.type=='BSDF_PRINCIPLED':
            bump=node(nt,'ShaderNodeBump','Fruit | thread relief',-571,-1572)
            bump.inputs['Strength'].default_value=.52;bump.inputs['Distance'].default_value=.000067
            nt.links.new(veins,bump.inputs['Height']);nt.links.new(bump.outputs[0],node0.inputs['Normal'])
            node0.inputs['Roughness'].default_value=.621
say('veined keys',len(keys))

# Compute the actual underside of every baked wing after the inherited
# flight. The earlier point-height check was not surface contact. Preserve
# release and descent, then roll onto a bed at the moss surface and stop.
from mathutils import Euler, Quaternion as Q
g=bpy.context.evaluated_depsgraph_get()
s.frame_set(2574)
def xyz(m):
    a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a)
    return a.reshape(-1,3).astype(float)
def at(o,f,t):
    action=o.animation_data.action
    return np.array([action.fcurves.find(f,index=k).evaluate(t) for k in range(3)])
hill=.0036
seats=[]
G={}
for ob in keys:
    P=xyz(ob.evaluated_get(g).data)
    assert len(P)>104
    G[ob.name]=P
# The early arrivals are still curling slightly. Subdivision is linear
# here; two evaluated shapes recover their actual contact envelope at
# each frame without touching any source shape or share of its motion.
s.frame_set(2601)
unfold={}
for ob in keys:
    shape=ob.data.shape_keys
    k=shape.key_blocks['Veined wing | folded before growth']
    fc=shape.animation_data.action.fcurves.find(k.path_from_id('value'))
    w0,w1=fc.evaluate(2574),fc.evaluate(2601)
    assert abs(w1-w0)>.01
    new=xyz(ob.evaluated_get(g).data)
    unfold[ob.name]=(fc,w1,new,(new-G[ob.name])/(w1-w0))
for j,ob in enumerate(keys):
    D0=ob['touchdown_frame'];D1=ob['release_frame']
    assert ob.rotation_mode=='XYZ'
    a=at(ob,'rotation_euler',D0)
    rot=Euler(a.tolist(),'XYZ')
    before=[at(ob,'location',D0),at(ob,'location',D0+1.5)]
    d=before[1]-before[0]
    old=read(ob,'Basis').reshape(13,8,3)
    axis=V(old[-1].mean(0)-old[0].mean(0)).normalized()
    tang=rot.to_matrix()@axis
    aim=V((tang.x,tang.y,.066)).normalized()
    flat=tang.rotation_difference(aim)@rot.to_quaternion()
    tail=at(ob,'rotation_euler',D0-1)
    sense=1. if a[2]>tail[2] else -1.
    rest=Q(Z,sense*.51)@flat
    fold,w1,p1,dp=unfold[ob.name];origin=before[0].copy();yaw=Euler(a.tolist(),'XYZ')
    native=[]
    # Keep the paintable, unflattened trajectory available in the file.
    oldaction=ob.animation_data.action
    oldaction.use_fake_user=True
    ob['before_rest_action']=oldaction.name
    ob.animation_data.action=oldaction.copy()
    for ch in ob.animation_data.action.fcurves:
        if ch.data_path!='location':continue
        # Replace the legacy end-of-slide knot (+1.5) with the new
        # rebounds, rather than leaving two competing near-identical times.
        assert abs(ch.keyframe_points[-1].co.x-(D0+1.5))<.0001
        ch.keyframe_points.remove(ch.keyframe_points[-1])
        ch.update()
    for t,turn,lift,tip,x in [(0.,-.52,0,.27,0.),(.35,-.33,.0014,.17,.39),(.82,-.131,.0023,.31,.73),
                              (1.43,.011,0.,-.006,1.),(1.85,.074,.00054,.092,1.063),
                              (2.39,.046,0.,-.002,1.119),(2.9,.004,.00011,.04,1.149),
                              (3.65,-.018,0.,.004,1.184),(4.8,0.,0.,0.,1.204),
                              (6.,0.,0.,0.,1.204),(9.,0.,0.,0.,1.204),(2631.-D0,0.,0.,0.,1.204),
                              (2647.-D0,0.,0.,0.,1.204)]:
        f=D0+t
        handed=Q(Z,turn*sense)@rest
        ax0=handed@axis
        side=V((ax0.y,-ax0.x,0.)).normalized()
        q=Q(side,tip)@handed
        yaw=q.to_euler('XYZ',yaw)
        scale=at(ob,'scale',f)
        pts=p1+(fold.evaluate(f)-w1)*dp
        bottom=float(((pts*scale)@np.array(yaw.to_matrix())[2]).min())
        center=origin+d*x
        center[2]=hill+lift-bottom
        for k in ('location','rotation_euler'):
            setattr(ob,k,yaw if k=='rotation_euler' else center)
            ob.keyframe_insert(data_path=k,frame=f)
        native.append(dict(frame=f,centre=center.tolist(),minimum_mm=(hill+lift)*1000))
    # Store the final xy for planting; the whole skid fits on the top.
    seats.append(dict(name=ob.name,release=D1,touch=D0,initial=before[0].tolist(),samples=native))
    for fc in ob.animation_data.action.fcurves:
        if fc.data_path not in ('location','rotation_euler'):continue
        for k in fc.keyframe_points:
            if D0-1.05<=k.co.x<=2647.1:
                k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
                k.interpolation='BEZIER' if k.co.x<2646 else 'CONSTANT'
        fc.update()
s['moss_level_m']=hill
D.texts.new('Rootward | last turn to rest').from_string(json.dumps(seats,separators=(',',':')))
s.frame_set(1)
say('seats',len(seats))

# Keep the separate profile plate and front lawn untouched. In this
# miniature woodland, grass at the roots should give way to expanding
# wood, and the last wing should meet a visible tuft rather than empty air.
floor=D.objects['Unbroken soil, distant woodland blur']
nearest=D.objects['Garden | broken moss in the shade']
bank=D.objects['Clearing | low grass between patches of moss']
short=D.objects['Acer | blades in the low light']
targets=np.array([q['initial'][:2] for q in seats])
roots=centres[2,0,:2]
edge=xy[2]+outspread[2,:,:2]*.816
outer=np.linalg.norm(edge,axis=1)
def pressure(xy):
    q=xy-roots;norm=np.maximum(np.linalg.norm(q,axis=1),.0001)
    a=np.arctan2(q[:,1],q[:,0])%tau
    r=np.interp(a,np.linspace(0.,tau,77),np.r_[outer,outer[0]])
    t=np.clip((r+.059-norm)/.102,0.,1.)
    return (q/norm[:,None]),t*t*(3-2*t)
def density(xy):
    out=np.full(len(xy),.24)
    for p in targets:
        near=np.nonzero((np.abs(xy[:,0]-p[0])<.24)&(np.abs(xy[:,1]-p[1])<.24))[0]
        out[near]=np.minimum(out[near],np.linalg.norm(xy[near]-p,axis=1))
    return out
def give_way(ob,values,clock_curve):
    label='clearance_at_root'
    addattr(ob,label,values,3)
    nt=D.node_groups.new('Rootward | '+ob.name.split('|')[0]+' turf','GeometryNodeTree')
    for k in ['INPUT','OUTPUT']:nt.interface.new_socket(name='Geometry',in_out=k,socket_type='NodeSocketGeometry')
    start=node(nt,'NodeGroupInput','Keep the old grass',-620,330)
    data=node(nt,'GeometryNodeInputNamedAttribute','Outside the growing foot',-620,0)
    data.data_type='FLOAT_VECTOR';data.inputs['Name'].default_value=label
    pulse=node(nt,'ShaderNodeValue','The tree gains girth',-610,-278)
    curve(pulse.outputs[0],'default_value',clock_curve)
    scale=node(nt,'ShaderNodeVectorMath','Open along seven shoulders',-300,0)
    scale.operation='SCALE'
    nt.links.new(data.outputs['Attribute'],scale.inputs[0]);nt.links.new(pulse.outputs[0],scale.inputs['Scale'])
    motion=node(nt,'GeometryNodeSetPosition','Respond to the opening',45,350)
    nt.links.new(start.outputs[0],motion.inputs['Geometry'])
    nt.links.new(scale.outputs[0],motion.inputs['Offset'])
    dst=node(nt,'NodeGroupOutput','Under the branches',350,350)
    nt.links.new(motion.outputs[0],dst.inputs[0])
    ob.modifiers.new('Rootward | this bank responds','NODES').node_group=nt
A=xyz(bank.data).reshape(-1,7,3)
B=A.copy()
foot=A[:,:2,:].mean(1)
idist=density(foot[:,:2])
width=np.clip((.147-idist)/.089,0.,1.)
nxt,opening=pressure(foot[:,:2])
for k in (0,2,4):
    mid=A[:,k:k+2,:].mean(1,keepdims=True)
    wiggle=1.-.733*width
    B[:,k:k+2]=mid+(A[:,k:k+2]-mid)*wiggle[:,None,None]
fac=np.clip((.047-idist)/.022,0.,1.)
B[:,:,2]-=fac[:,None]*.119
B[:,:,2]-=width[:,None]*(B[:,:,2]+.013)*.52
B[:,:,2]-=opening[:,None]*.082
B[:,:,:2]+=nxt[:,None,:]*opening[:,None,None]*.069
give_way(bank,(B-A).reshape(-1,3),[(1,.838),(1220,.87),(2100,.97),(2580,1.)])
# Inherited close blades: their positions and IDs are retained. Keep the
# old lawn around the seedling, then narrow the broad cards near the foot.
A=read(nearest,0).astype(float);B=A.copy();tri=[]
for poly in nearest.data.polygons:
    if len(poly.vertices)==3:tri.append(poly.vertices[0]-4)
ids=np.array(tri,dtype=np.int32)[:,None]+np.arange(7)
P=A[ids];Q=P.copy();v=P[:,:2].mean(1)
d,amount=pressure(v[:,:2])
for k in (0,2,4):
    mid=P[:,k:k+2,:].mean(1,keepdims=True)
    Q[:,k:k+2]=mid+(P[:,k:k+2]-mid)*(.319+.069*np.cos(7*v[:,0:1,None]))
Q[:,:,2]-=(P[:,:,2]-v[:,None,2])*.285+amount[:,None]*.112
Q[:,:,:2]+=d[:,None,:]*amount[:,None,None]*.063
other=np.ones(len(A),dtype=bool);other[ids.ravel()]=False
B[other,2]-=.035;B[ids]=Q
give_way(nearest,B-A,[(1,0.),(720,.15),(1260,.69),(1630,.95),(1920,1.)])
# Repurpose the original 14,206 folded stems rather than letting them
# sink and disappear permanently after the first flushes.
act=short.animation_data.action;act.use_fake_user=True
short['previous_grass_action']=act.name
short.animation_data.action=act.copy()
act=short.animation_data.action
for f in list(act.fcurves):
    if f.data_path in ('hide_render','hide_viewport','location'):act.fcurves.remove(f)
for lab in ('hide_render','hide_viewport'):setattr(short,lab,False)
short.location.z=0.;short.keyframe_insert('location',index=2,frame=1)
for yr in range(5,16):
    for phase,value in [(1,-.0102),(39,.0006),(81,.0034),(113,.0023),(142,-.0056),(171,-.0136)]:
        short.location.z=value;short.keyframe_insert('location',index=2,frame=yr*180-51+phase)
A=xyz(short.data).reshape(-1,10,3);B=A.copy()
d,amount=pressure(A[:,1,:2])
B[:,:,:2]+=d[:,None,:]*amount[:,None,None]*.044
B[:,:,2]-=amount[:,None]*.059
give_way(short,(B-A).reshape(-1,3),response(.035,.272,.86))
say('sward',len(short.data.vertices)//10,len(ids),int((width>0).sum()))
# A connected hummock surface. Take the union before tessellating it,
# so adjoining patches never leave a coplanar seam. Its flat high spots
# are broad enough for the small final skid beneath any of these wings.
def cloth(label,colour):
    m=D.materials.new(label);m.use_nodes=True;m.diffuse_color=(*colour,1)
    nt=m.node_tree;n=nt.nodes['Principled BSDF']
    n.inputs['Base Color'].default_value=(*colour,1.);n.inputs['Roughness'].default_value=.79;n.inputs['IOR'].default_value=1.31
    return m
def mesh(label,P,F,mats,indices):
    m=D.meshes.new(label);m.from_pydata(P,[],F)
    for mat in mats:m.materials.append(mat)
    m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if len(indices):m.polygons.foreach_set('material_index',np.asarray(indices,'i'))
    m.update();o=D.objects.new(label,m);collection.objects.link(o);return o
moss=cloth('Moss | between the shoots',(.118,.14,.051))
nt=moss.node_tree;pos=node(nt,'ShaderNodeNewGeometry','Moss | bank',-1400,0)
n=noise(nt,pos.outputs['Position'],478.,4.83,.272,'Moss | living points',-1140,-100)
dapple=noise(nt,pos.outputs['Position'],81.,4.1,.32,'Moss | shadows',-1140,-600)
a=calc(nt,'MULTIPLY',n,.467,'Moss | specks',-862,-200)
b=calc(nt,'ADD',a,dapple,'Moss | gaps',-620,-480)
pigment=ramp(nt,b,[(.36,(.013,.009,.004)),(1.04,(.163,.179,.043)),(.632,(.047,.053,.017)),(.749,(.099,.094,.031)),(.843,(.127,.162,.023))],'Moss | richer soil',-360,-710)
core=nt.nodes['Principled BSDF'];nt.links.new(pigment,core.inputs[0])
bump=node(nt,'ShaderNodeBump','Moss | lifted surface',-260,-330)
bump.inputs['Strength'].default_value=.57;bump.inputs['Distance'].default_value=.0008
nt.links.new(n,bump.inputs['Height']);nt.links.new(bump.outputs[0],core.inputs['Normal'])
unit=.0095
cells=set()
for pt in targets:
    u,v=np.rint(pt/unit).astype(int)
    for x in range(-11,12):
        for y in range(-11,12):
            if x*x+y*y<119:cells.add((u+x,v+y))
coords=[];index={};faces=[]
for u,v in sorted(cells):
    row=[]
    for x,y in [(u,v),(u+1,v),(u+1,v+1),(u,v+1)]:
        p=(x,y)
        if not p in index:
            index[p]=len(coords);coords.append((unit*x,unit*y))
        row.append(index[p])
    faces.append(tuple(row))
xy=np.asarray(coords);x,y=xy.T;dist=density(xy)
osc=1+.092*np.sin(89*x+22*y)*np.cos(111*y-9*x)
norm=np.clip((dist*osc-.036)/.044,0.,1.);z=hill-.018*norm*norm*(3-2*norm)
surf=mesh('Under the keys | moss hummocks',np.column_stack((xy,z)).tolist(),faces,[moss],[])
surf['moss_top_mm']=hill*1000
# Thousands of tiny bent shoots break the silhouette around the old
# coarser lawn. Open the landing surfaces and keep these beneath the key.
mats=[cloth('Under the keys | stem %02d'%j,x)for j,x in enumerate([(.047,.073,.012),(.11,.107,.037),(.092,.14,.021),(.215,.214,.044),(.222,.112,.023)])]
P=[];F=[];ix=[]
qp=[];seed=random.Random(4521);u=seed.uniform
for target in targets:
    for j in range(108):
        a=u(0,tau);v=u(.013,.077);p=V((*target,0.))+V((cos(a),sin(a),0))*v
        qp.append(p)
dist=density(np.array([p[:2] for p in qp]))
for site,d in zip(qp,dist):
    if d<.014:continue
    power=smooth((d-.014)/.03)
    hh=(.0017+u(.003,.014)*power)*(.79+.25*sin(site.x*284))
    for j in range(2):
        a=u(0,tau);d1=V((cos(a),sin(a),0.));d2=Z.cross(d1)
        h=hh*u(.61,1.16);w=u(.00023,.00053)
        x=site+Z*(hill-h*.46)+d2*u(.0003,.0011)
        a0=len(P);tint=seed.randrange(5)
        b=x+Z*h*.71+d1*h*.152
        tip=b+Z*h*.481+d1*h*.449
        P.extend([x-w*d2-Z*.017,x+w*d2-Z*.017,b-w*d2,b+w*d2,tip])
        F.extend([(a0,a0+1,a0+3,a0+2),(a0+2,a0+3,a0+4)])
        ix.extend([tint,tint])
blades=mesh('Under the keys | fine grass',P,F,mats,ix)
s['moss_blades']=len(P)//5
say('moss',len(surf.data.vertices),len(blades.data.vertices)//5)

# An observation near the base as a complement to the existing, unaltered
# whole-tree and 390x844 profile views. The contact patch belongs only
# to the garden, not the portrait plate.
def optic(label,aim,eye,mm,fnum,focus):
    cam=D.cameras.new(label);cam.lens=mm;cam.clip_start=.0015;cam.clip_end=65.
    cam.dof.use_dof=True;cam.dof.focus_distance=(eye-aim).length+focus;cam.dof.aperture_fstop=fnum;cam.dof.aperture_blades=9
    o=D.objects.new(label,cam);collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=(aim-eye).to_track_quat('-Z','Y');o.location=eye
    return o
optic('R · Under the fork',V((.006,-.056,.249)),V((.638,-2.519,1.126)),69.,21.,-.103)
optic('S · At the root flare',V((-.01,-.06,.211)),V((1.783,-1.84,.946)),77.,24.,-.064)
optic('T · The foot in plan',V((.0,-.065,.108)),V((.48,-1.699,1.64)),69.,28.,-.086)
optic('U · How the skin swells',V((.064,-.135,.231)),V((.422,-1.394,.343)),85.,17.,-.004)
s.render.filepath='//frames/Rootward-'
for t,name in [(1260,'Wood begins to flare'),(1801,'A larger foot'),(2190,'Ridges and low shoots'),(2511,'The uneven shoulder'),(2596,'The mature apron'),(2619,'Q | arriving at the moss'),(2624,'Q | rolling to rest')]:
    s.timeline_markers.new(name,frame=t)
s.frame_set(1);bpy.context.view_layer.update()
D.texts.new('Rootward | open first').from_string("""This continues Maple | Keys in the wind. Camera F follows the original
tree. R, S, T, U sit near the foot. Compare 1260, 1801, 2190 and 2552
in R or S. Under the earlier Q camera, concentrate on the tip of a
single original wing from 2602 to 2625. Watch its last roll in the grass.
The seven shoulders are deformations on the original collar, not a
model of underground root architecture. The low bank is an observation
surface for the animated landings, not a simulation of soil physics.
Check the two ledgers here for original key names, contacts and ages.
""")
D.texts.new('Source · rootward.py').from_string(Path(__file__).read_text())
say('saving',len(s.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
say('master',dst.stat().st_size)

