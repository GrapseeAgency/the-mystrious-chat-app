"""Author the third Maple pass on the native 48bee8e8 archive. Blender 4.3.2."""
import bpy,sys,json,hashlib,random,math
from math import sin,cos,pi,tau,radians,exp,hypot,atan2
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q,Matrix
import numpy as np
D=bpy.data;s=bpy.context.scene
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
src=Path(D.filepath).resolve()
assert src!=dest and hashlib.sha256(src.read_bytes()).hexdigest()=='7e930da1807e0bd0638ded15bde2cdc49deb3c0c2d2f3820413ddfd5aba91aac'
s['archive_commit']='48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad'
s['living_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
s.name='Maple | Under the bough'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
def log(*v): print('ACER',*v,flush=True)
def group(label):
    g=D.collections.new(label);s.collection.children.link(g);return g
branches=group('10 | Bole and pendant bough')
lenses=group('11 | Under the bough · cameras and light')
wood={i['source_organ_id']:i for i in D.collections['Source woody axes'].objects}
base=wood[s['tree_root_id']]
bark=base.data.materials[0]
field=D.objects['Acer | breeze field · anchored at grade']
stations=list(D.collections['06 | Leaf stations · select by point'].objects)
g=stations[0].modifiers[1].node_group
rng=random.Random(71381);U=rng.uniform
def sat(a):return min(1,max(0,a))
def ease(a):a=sat(a);return a*a*(3-2*a)
def keys(obj,values):
    for t,v in values:obj.value=v;obj.keyframe_insert(data_path='value',frame=t)
    for f in obj.id_data.animation_data.action.fcurves:
        for q in f.keyframe_points:
            q.interpolation='BEZIER';q.handle_left_type='AUTO_CLAMPED';q.handle_right_type='AUTO_CLAMPED'
        f.update()
def deform(o):
    m=o.modifiers.new('Breeze | common space','LATTICE');m.object=field
def mesh(name,P,F,mat=None):
    data=D.meshes.new(name);data.from_pydata(P,[],F)
    if mat:data.materials.append(mat)
    if F:data.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=np.bool_))
    o=D.objects.new(name,data);branches.objects.link(o);data.update();return o
def shape(o,name,p):
    k=o.shape_key_add(name=name,from_mix=False);k.data.foreach_set('co',np.asarray(p,dtype='f').ravel());return k
def array(o,name):
    d=o.data.shape_keys.key_blocks[name].data
    a=np.zeros(len(d)*3,'f');d.foreach_get('co',a);return a.reshape(-1,3)
def attr(me,name,kind,vals):
    a=me.attributes.new(name,kind,'POINT')
    a.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',np.asarray(vals,dtype='i' if kind=='INT' else 'f').ravel())
def get(me,name):
    a=np.empty(len(me.vertices),'f');me.attributes[name].data.foreach_get('value',a);return a
def setarray(me,name,v):me.attributes[name].data.foreach_set('value',np.asarray(v,dtype='f').ravel())
def pick(prefix):return next(i for id,i in wood.items() if id.startswith(prefix))
def centers(o,key):return array(o,key).reshape(-1,16,3).mean(1)+np.array(o.location)
# Continuous developing skin over the source leader, following its actual rings.
# Neither a stretched model nor a second tree. A rolled lip at old scars,
# flutes and relief appear only as secondary wood is deposited.
ids='1c73bbb2 7928c747 69992a4c 21eb9644 2e31c1cf 355b42d3 855a3e99 9f8fa2a9 dde007d1 c2b53b37 2b209952 0de802a7 aa963a3c 007a4fe7 803e319c d78e8d9a 49735bf6 f3426106 5ae57a4d c5b791dd c3ca4c42 ad3a7ece'.split()
core=[pick(i) for i in ids]
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def knots(o,key):
    P=array(o,key).reshape(-1,16,3)
    return np.linalg.norm(P-P.mean(1)[:,None,:],axis=-1).mean(1)
C=[];A=[];B=[]
for o in core:
    ctr=centers(o,'Basis');aa=knots(o,'Basis');bb=knots(o,'Annual cambium')
    for x,a,b in zip(ctr,aa,bb):
        if C and x[2]<C[-1][2]+.009:continue
        C.append(x);A.append(a);B.append(b)
C=np.array(C);H=C[:,2].copy()
steps=191;z=np.linspace(H[0],H[-1],steps)
def interp(v):
    raw=np.interp(z,H,v);return np.convolve(np.pad(raw,(5,5),mode='edge'),np.array([1,2,4,8,10,13,10,8,4,2,1])/63.,'valid')
cc=np.stack((interp(C[:,0]),interp(C[:,1]),z),axis=-1)
a=interp(A)
# The old mesh end caps narrow to zero inside two branch unions. Those
# terminal vertices belong inside the crotch, not on the outer bark. Fit
# the mantle continuously through the living collar radii of the 22 axes.
joins=[];radii=[]
for o in core:
    c=centers(o,'Basis')[0,2]
    if not joins or c>joins[-1]+.005:
        joins.append(c);radii.append(o['full_collar_m'])
b=np.interp(z,joins,radii)
b=np.convolve(np.pad(b,(7,7),mode='edge'),np.hanning(15)/7.,'valid')
log('skin minimums',float(b[(z>.42)&(z<.59)].min()),float(b[(z>.91)&(z<1.13)].min()))
assert np.min(b[(z>.42)&(z<.59)])>.09 and np.min(b[(z>.91)&(z<1.13)])>.078
u=X.copy();P=[];T=[];faces=[];N=76
for j,v in enumerate(cc):
    p=V(v);t=V(cc[min(j+14,steps-1)]-cc[max(j-14,0)])
    # Cut the mature cambium in horizontal rings, not parallel-transport
    # rings. This prevents a concave bend from inverting adjacent sections.
    slope=V((t.x/t.z,t.y/t.z,0.));w=Y.copy();u=X.copy()
    for i in range(N):
        q=tau*i/N;h=p.z;radial=u*cos(q)+w*sin(q)
        radial+=slope*(slope.dot(radial)/(1.+math.sqrt(1.+slope.length_squared)))
        r=.007*sin(21*q+4*h)+.021*cos(7*q+sin(h*8))+.013*sin(5*q-4.6*h)+.028*cos(3*q+h*1.2)
        r+=(.085+.145*max(0,cos(8*q+1.2))**2)*exp(-h*6.8)
        for height,az,rx,rz in [(.43,-.62,.038,.056),(.79,.31,.018,.040),(1.18,-1.85,.028,.048),(.64,2.96,.015,.038)]:
            x=atan2(sin(q-az),cos(q-az))*.11/rx
            y=(h-height)/rz
            d=hypot(x+.21*y,y)
            r+=.115*exp(-((d-1.02)/.36)**2)+.043*exp(-((d-1.8)/.23)**2)-.04*exp(-d*d)
        rad=b[j]*(1.11+r+.082*exp(-((h-.53)/.19)**2)+.063*exp(-((h-.98)/.22)**2))*(1-.34*ease((j-steps+12)/11))
        P.append((p+radial*a[j]*.72)[:]);T.append((p+radial*rad-Z*(.017*exp(-h*17)))[:])
        if j:
            lo=(j-1)*N+i;ri=(j-1)*N+(i+1)%N;faces.append((lo,ri,ri+N,lo+N))
skin=mesh('Cambium | fluted collar · occluded scars',P,faces,bark)
skin['leader_organs']=','.join(o['source_organ_id']for o in core)
skin.shape_key_add(name='Basis')
k=shape(skin,'Annual cambium',T)
k.id_data.animation_data_create();k.id_data.animation_data.action=base.data.shape_keys.animation_data.action
deform(skin)
log('collar',len(P))
# Less even distribution of light in a mature crown. Recessed twigs,
# separated outer shelves and less crowded lower forks. All sockets remain.
for o in stations:
    me=o.data;x,y,z=array(o,o.data.shape_keys.key_blocks[-1].name).T
    L=get(me,'chord_m');d=get(me,'abscission');duration=get(me,'float_days')
    pockets=np.sin(x*3.45+.82*z+np.cos(y*2.54))*np.cos(3.09*y-.68*x+z*.63)+.57*np.sin(6.3*z+x*1.29-.35*y)
    airy=np.clip(.99+.17*pockets,.57,1.12)
    # Preserve areas of sky between the major landing shelves.
    for xc,zc,wx,wz in [(-1.85,1.81,.78,.35),(-.44,2.17,.50,.61),(1.11,2.25,.71,.48),(2.45,2.54,.75,.19),(-2.52,2.72,.76,.2)]:
        airy*=1.-.65*np.exp(-((x-xc)/wx)**2-((z-zc)/wz)**2)
    airy*=.82+.18*np.clip((z-1.28)/.78,0,1)
    setarray(me,'chord_m',L*airy)
    setarray(me,'abscission',130+(d-117)*.69)
    setarray(me,'float_days',duration*1.08)
    me.update()
# Carry the late summer into gold and red before individual blades release.
lib=D.collections['07 | Inherited leaf palette · hidden in scene']
mat=lib.objects[0].data.materials[0]
for fc in mat.node_tree.animation_data.action.fcurves:
    if 'Autumn' not in fc.data_path:continue
    for q in fc.keyframe_points:
        f=round(q.co.x);phase=(f+51)%180
        if phase in (105,117,126,136,150):q.co.x=f-(7 if phase>110 else 4)
    fc.update()
for label,color1,color2 in [('Summer chlorophyll',(.014,.057,.010),(.175,.365,.039)),('Mix (Legacy).009',(.63,.038,.005),(.94,.366,.018)),('Mix (Legacy).010',(.108,.002,.006),(.69,.009,.012))]:
    n=mat.node_tree.nodes[label]
    n.inputs[1].default_value=(*color1,1);n.inputs[2].default_value=(*color2,1)
# Cut the sinuses farther into each inherited seven-point blade. Do not
# disturb the petiole base or the vein centre lines. All 19 edits are keys.
for o in lib.objects:
    a=array(o,'Basis');P=a.copy();blade=P[1:526].reshape(5,105,3);hub=a[0]
    edge=blade[-1]-hub;l=np.linalg.norm(edge[:,:2],axis=1)
    maxima=[int(np.argmax(l[i-3:i+4])+i-3) for i in [20,28,40,53,65,77,86]]
    for j in range(105):
        if j<=maxima[0] or j>=maxima[-1]:continue
        prev=max(m for m in maxima if m<=j);nxt=min(m for m in maxima if m>j)
        t=(j-prev)/(nxt-prev)
        strength=(sin(pi*t)**1.28)*.25
        for k in range(5):
            blade[k,j,:2]=hub[:2]+(blade[k,j,:2]-hub[:2])*(1-strength*(.52+.12*k)+.023*(-1)**j*(k/4)**1.6)
    q=shape(o,'Acer | taper to deep sinuses',P);q.value=.88
# Age-specific grain on the inherited bark. Coarse striation and patches of
# pale grey-green lichen break the long axial highlights, without black bands.
nt=bark.node_tree;nodes=nt.nodes
def nd(kind,label,x,y):
    n=nodes.new(kind);n.name=n.label=label;n.location=(x,y);return n
def link(a,b):nt.links.new(a,b)
def grain(tag,stretch,det,x,y):
    coord=nd('ShaderNodeNewGeometry',tag+' · point',x,y)
    scale=nd('ShaderNodeVectorMath',tag+' · pitch',x+210,y);scale.operation='MULTIPLY';scale.inputs[1].default_value=stretch
    link(coord.outputs['Position'],scale.inputs[0])
    n=nd('ShaderNodeTexNoise',tag,x+435,y);n.inputs['Scale'].default_value=1.;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=.61
    link(scale.outputs[0],n.inputs['Vector']);return n.outputs[0]
def ramp(label,x,y,source,colors):
    n=nd('ShaderNodeValToRGB',label,x,y);link(source,n.inputs[0]);r=n.color_ramp;r.interpolation='EASE'
    for i,(v,c) in enumerate(colors):
        h=r.elements[i] if i<2 else r.elements.new(v);h.position=v;h.color=(*c,1.)
    return n.outputs[0]
woodtone=grain('Cinnamon and pewter',(22.,21.,3.15),3.65,-1890,-2210)
fine=grain('Hairline furrows',(102.,98.,13.5),3.4,-1890,-2670)
moss=grain('Dappled lichen',(12.,11.,17.),5.,-1890,-3100)
pig=ramp('Cortex · field colours',-1200,-2210,woodtone,[(.19,(.072,.040,.026)),(.73,(.27,.17,.093)),(.465,(.142,.079,.043)),(.565,(.225,.143,.084))])
lichen=ramp('Lichen · isolated patches',-1200,-3100,moss,[(.595,(0.,0.,0.)),(.681,(.64,.64,.64))])
wash=nd('ShaderNodeMixRGB','Pale leaf-green skin',-875,-2395)
link(lichen,wash.inputs[0]);link(pig,wash.inputs[1]);wash.inputs[2].default_value=(.22,.241,.151,1.)
cut=nd('ShaderNodeBump','Fine bark incision',-720,-2770);cut.inputs['Strength'].default_value=.29;cut.inputs['Distance'].default_value=.00135;link(fine,cut.inputs['Height'])
bsdf=nodes['Principled BSDF'];bsdf.inputs['Roughness'].default_value=.63
patina=nodes['Mix (Legacy).003'];link(wash.outputs[0],patina.inputs[2]);link(cut.outputs[0],bsdf.inputs['Normal'])
for fc in nt.animation_data.action.fcurves:
    if 'Cortex ages' in fc.data_path:
        for q in fc.keyframe_points:q.co.y=min(1,q.co.y*1.25)
        fc.update()
# Slightly lift one shoulder and lower the other in old age. This uses the
# existing deformation envelope on all wood, buds, and leaf sockets.
k=field.shape_key_add(name='05 | Crown shelves · mature habit',from_mix=False)
for j,p in enumerate(field.data.shape_keys.key_blocks[0].data):
    x,y,z=(p.co[i]*field.scale[i]+field.location[i] for i in range(3))
    a=ease((z-1.48)/2.2);b=ease((z-.95)/1.4)
    wig=a*(.184*sin(1.39*x+.55)+.107*cos(y*2.63+x)-.105*sin(2.45*y-.85*x))
    droop=-.235*b*ease((abs(x)-1.08)/1.95)
    delta=(a*.23*sin(y+1.35*x-.9),a*.153*cos(.73*y+.97*x),wig+droop)
    k.data[j].co=p.co+V(tuple(delta[i]/field.scale[i] for i in range(3)))
keys(k,[(1,0),(140,0),(237,.17),(311,.17),(415,.42),(490,.42),(599,.73),(670,.73),(772,1),(972,1)])
log('wood and leaves ready')
# A sheltered, lateral limb breaks from an existing axis. Its taper runs into
# the leader. The smaller forks carry opposite pairs, not a flat leaf spray.
az=radians(82);R=V((cos(az),sin(az),0));F=V((R.y,-R.x,0))
parent=pick('c3ca4c42');origin=V(centers(parent,'Basis')[-1])
def local(a,b,c):return origin+R*a+F*b+Z*c
def curve(P,step=6):
    data=[]
    for j in range(len(P)-1):
        p,a,b,q=P[max(0,j-1)],P[j],P[j+1],P[min(j+2,len(P)-1)]
        for k in range(step):
            t=k/step
            data.append((2*a+(b-p)*t+(2*p-5*a+4*b-q)*(t*t)+(3*a-p-3*b+q)*(t**3))*.5)
    return data+[P[-1]]
def easein(path,t):
    h=t*(len(path)-1);i=min(int(h),len(path)-2)
    return path[i].lerp(path[i+1],h-i)
P=[];T=[];faces=[];tips=[];S=[];stations_meta=[]
def tube(axis,r0,r1,width=10):
    start=len(P);side=R.copy()
    for j,p in enumerate(axis):
        frac=j/(len(axis)-1)
        tangent=(axis[min(len(axis)-1,j+1)]-axis[max(0,j-1)]).normalized()
        side=(side-tangent*side.dot(tangent)).normalized();b=tangent.cross(side)
        rad=r1+(r0-r1)*(1-frac)**1.42
        for k in range(width):
            q=tau*k/width;r=rad*(1+.035*sin(3*q+frac*9)+.016*cos(5*q))
            P.append(origin[:]);T.append((p+r*(side*cos(q)+b*sin(q)))[:])
            if j:
                lo=start+(j-1)*width+k;ri=start+(j-1)*width+(k+1)%width;faces.append((lo,ri,ri+width,lo+width))
    faces.append(tuple(range(len(T)-width,len(T))))
def leaves(axis,indices,theta,sz):
    for ii,t in enumerate(indices):
        p=easein(axis,t)
        for sign in [-1,1]:
            ang=theta+ii*1.68+U(-.21,.21)+(0 if sign==1 else pi)
            axisY=(R*cos(ang)+Z*sin(ang)+F*U(-.48,.21)).normalized()
            normal=(F+Z*U(-.05,.82)+R*U(-.37,.32)).normalized()
            axisX=axisY.cross(normal).normalized()
            normal=axisX.cross(axisY).normalized()
            rotation=Matrix((axisX,axisY,normal)).transposed().to_quaternion()
            chord=sz*U(.68,1.14)
            S.append(p[:]);stations_meta.append((chord,rotation,p))
main=curve([local(*p) for p in [(0,0,0),(-.06,.065,.09),(-.15,.135,.162),(-.25,.23,.195),(-.40,.273,.215),(-.58,.296,.278),(-.72,.344,.32),(-.85,.362,.294),(-.955,.39,.37)]])
tube(main,.033,.0026,14)
for t,x,y,z,k,sz in [
    (.28,-.24,.08,.29,.68,.047),(.45,-.32,.155,-.008,-.62,.044),
    (.58,-.16,.088,.20,.61,.046),(.68,-.225,.105,-.06,-1.06,.041),
    (.81,-.17,-.075,.122,.18,.042),(.90,-.142,.075,-.081,-1.25,.043)]:
    a=easein(main,t);d=R*x+F*y+Z*z
    twig=curve([a,a+d*.32+Z*.016,a+d*.66-Z*.019,a+d])
    tube(twig,.0088*(1.3-t*.73),.00125,8);leaves(twig,[.53,.95],k,sz)
leaves(main,[.77,.97],-.18,.047)
# Additional terminal shelves that read against the negative spaces from
# farther away. All starts lie in the pre-existing crown, not on a billboard.
for code,x,y,z in [('803e319c',1.01,-.45,.27),('5ae57a4d',-.78,-.31,.22),('ad3a7ece',.88,.22,.26)]:
    a=V(centers(pick(code),'Basis')[-1]);d=V((x,y,z))
    # Collapse to the parent at birth, including the individual point stations.
    path=curve([a,a+d*.23+Z*.095,a+d*.54+V((-.02,.022,.032)),a+d*.83+V((.02,-.04,-.015)),a+d+Z*.078])
    old=origin.copy();origin=a
    tube(path,.023,.0024,11)
    for j,t in enumerate([.58,.775,.93]):
        p=easein(path,t);delta=V((x*.19,U(-.26,.21),U(.005,.15)))
        twig=curve([p,p+delta*.48+Z*.026,p+delta+Z*.045])
        tube(twig,.005,.0012,8)
        mark=len(S);leaves(twig,[.48,.94],U(-1.3,.6),.06)
        tips.extend([a[:]]*(len(S)-mark))
    origin=old
obj=mesh('Acer | Pendant bough and low sprays',P,faces,bark);obj['parent_organs']='c3ca4c42,803e319c,5ae57a4d,ad3a7ece'
obj.shape_key_add(name='Basis')
fold=shape(obj,'Extend through spring',T);keys(fold,[(1,0),(489,0),(497,.057),(514,.36),(537,.89),(561,1),(972,1)])
deform(obj)
bases=[origin[:]]*(len(S)-len(tips))+tips
so=mesh('Acer | Opposite pairs · pendant bough',bases,[])
so.shape_key_add(name='Basis');sk=shape(so,'Extend through spring',S)
sk.id_data.animation_data_create();sk.id_data.animation_data.action=fold.id_data.animation_data.action
props={}
for i,(chord,q,p) in enumerate(stations_meta):
    landing=(p.x+U(-.24,.51),p.y+U(-.20,.33),U(.008,.013))
    row=dict(first_flush=488.5,last_flush=1200.5,bud_break=U(4.3,11.6),abscission=U(135.5,159.),float_days=U(6.4,9.3),retention=U(13.,19.),
             sway=U(-2.4,2.4),amplitude=U(.034,.092),chord_m=chord,bud_birth=487.,bud_mask=float(i%2==0),variant=i%19,shoot_id=600000+i,
             rest_facing=q.to_euler()[:],bud_facing=q.to_euler()[:],ground_facing=(U(-.09,.09),U(-.09,.09),U(-pi,pi)),
             landing_delta=(V(landing)-p)[:],landing_point_m=landing)
    for tag,v in row.items():props.setdefault(tag,[]).append(v)
for tag,vs in props.items():
    kind='INT' if tag in ('variant','shoot_id') else 'FLOAT_VECTOR' if isinstance(vs[0],tuple) else 'FLOAT'
    attr(so.data,tag,kind,vs)
deform(so)
mod=so.modifiers.new('Seasonal opening and abscission','NODES');mod.node_group=g
s['additional_maple_stations']=len(S)
# A low, broken bed of moss and grass seats the buttress roots in the garden.
# Kept out of the portrait pass, which uses the separate approved frontage.
green=group('12 | Garden · the moss under the collar')
def simplemat(text,col):
    m=D.materials.new(text);m.diffuse_color=(*col,1.);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1.);p.inputs['Roughness'].default_value=.85
    return m
palette=[simplemat('Understorey · '+label,c) for label,c in [
    ('moss',(.098,.113,.033)),('shade',(.049,.077,.019)),('gilt',(.21,.209,.045)),('dry',(.224,.144,.040)),
    ('leaf',(.113,.172,.045)),('terra',(.118,.069,.036)),('grass',(.138,.197,.05))]]
p=[];f=[];matid=[]
def patch(vs,k):
    t=len(p);p.extend(vs);f.append(tuple(range(t,t+len(vs))));matid.append(k)
for j in range(3050):
    azimuth=U(-pi,pi);r=.105+1.55*rng.random()**.63
    dx=r*cos(azimuth);dy=r*.74*sin(azimuth)
    mask=sin(4*dx-.4)*cos(6*dy+.4*dx)+.67*cos(9*dx-3*dy)-.35*sin(11*dy)+.57
    if r>1.47+.17*sin(5*azimuth+.67)+.026*cos(12*azimuth) or mask<-.21 and r>.47:continue
    basepos=V((dx,dy,U(-.006,.009)))
    kind=rng.choice([0,1,2,3,4,5] if mask<.15 else [0,0,1,1,2,4,6])
    for idx in range(rng.randint(3,7)):
        a=azimuth+2.34*idx+U(-.41,.41)
        blade=V((cos(a),sin(a),0));side=blade.cross(Z)
        high=U(.036,.19)*(.33+.35*sat(mask))*(.6+.4*ease((1.45-r)/.41))
        wide=U(.004,.012)
        pt=basepos+blade*U(.0,.043);stem=pt+Z*high*.54+blade*high*.24
        tip=pt+Z*high+blade*high*.63
        patch([pt-side*wide*.44,pt+side*wide*.44,stem+side*wide,stem-side*wide],kind)
        patch([stem-side*wide,stem+side*wide,tip],kind)
    if r<.72:
        rr=U(.018,.07)
        u=V((rr,0,0));v=V((0,rr*.7,0))
        patch([basepos+u,basepos+v,basepos-u,basepos-v],rng.choice([0,1,3,5]))
bed=mesh('Garden | broken moss in the shade',p,f)
for cm in palette:bed.data.materials.append(cm)
bed.data.polygons.foreach_set('material_index',np.asarray(matid,dtype='i'))
green.objects.link(bed);branches.objects.unlink(bed)

# Supplemental raking light brings out the relief without flattening backlit leaves.
def light(label,pos,aim,r,power,c):
    data=D.lights.new(label,'AREA');data.shape='DISK';data.size=r;data.energy=power;data.color=c
    o=D.objects.new(label,data);lenses.objects.link(o);o.location=pos;o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler()
light('Pavilion | soft gold on cortex',(2.35,-2.46,1.93),(.11,0,.9),2.68,157,(1.,.86,.68))
light('Pavilion | light from the clearing',(-2.88,-3.25,2.34),(.12,0,1.27),3.73,152,(.94,.985,1.))
light('Pavilion | rim between twigs',(.13,3.76,2.29),(.18,0,1.89),2.14,92,(1.,.83,.63))
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.51
s.view_settings.exposure=-.435
def lens(label,camdir,center,span,width,height):
    data=D.cameras.new(label);data.type='ORTHO';data.ortho_scale=span;data.clip_start=.01;data.clip_end=150
    o=D.objects.new(label,data);lenses.objects.link(o);o.location=V(center)+camdir.normalized()*14.7
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(-camdir).to_track_quat('-Z','Y')
    o['width_px']=width;o['height_px']=height
    return o
wide=lens('A · Open garden | entire Maple',V((.17,-1,.243)),(.015,0,2.106),7.49,1520,1152)
view=(F+.041*Z).normalized();vertical=view.cross(R)
for w,h in [(390,844),(360,640),(430,932)]:
    span=2.51;px=span/h;rootx=w*.866;rooty=h-.164*w
    pos=vertical*((rooty-h*.5)*px)-R*((rootx-w*.5)*px)
    cam=lens('B · Profile %d × %d'%(w,h),view,pos,span,2*w,2*h)
    cam['root_xy']=rootx,rooty;cam['angle']=82.;cam['horizon_degrees']=math.degrees(math.atan(.041))
bound=R*(-.392)+vertical*1.324+view*.38
lens('C · Seven lobes | light under the bough',view,bound+vertical*.018,.59,1280,856)
lens('D · Wood | the first fork',V((.94,-.51,.24)),(.16,-.04,.57),1.31,940,1175)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.render.resolution_x=1520;s.render.resolution_y=1152;s.render.resolution_percentage=100
s.render.filepath='//frames/Maple-';s.camera=wide;s.render.fps=18;s.frame_set(796)
s['new_view']='A complete garden silhouette, B right-aligned phone positions, C leaf and D branch detail. No non-uniform model scaling.'
s['note']='Time compression and authored motion. Phone guides are render studies, not app screens or a runtime test.'
for f,name in [(489,'New lateral breaks'),(561,'Pendant bough extended'),(796,'Deep autumn | before release'),(845,'Resting buds')]:
    s.timeline_markers.new(name,frame=f)
t=D.texts.new('Under the bough · author notes')
t.from_string('''Acer | under the bough
This continues 48bee8e8 / Maple-Living.blend. Play the existing 972-frame
timeline. The stand-alone file uses native Blender curves and modifiers.
1: the inherited young tree. 390, 577, 752: new wood, radial growth and
the expanding crown. 796: crimson. 815: release. 845: winter. 869: bud break.
Use Camera A for the whole silhouette. Cameras B turn around the same tree,
not a stretched portrait duplicate. Use their named resolution or 2x. The
profile artwork is presented separately with its illustrative layout.
10 | Bole and pendant bough: a fluted sheath follows the original 22 leader
axes and their cambium action. Low branches emerge with spring extension.
Leaf tuning: 19 inherited meshes have new contour shape keys. The 5th key
on the original breeze lattice opens the mature shelves of the crown.
Automatic scripts and external add-ons are not needed.
''')
t=D.texts.new('Source · refine.py');t.from_string(Path(__file__).read_text())
for screen in D.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=0.;v.overlay.show_overlays=False
log('saving',s['additional_maple_stations'])
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
log('saved',dest.name)
