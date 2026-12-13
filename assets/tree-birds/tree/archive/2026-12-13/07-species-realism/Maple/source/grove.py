"""Acer palmatum · Clearing. Continue the saved Maple-Heritage mesh in Blender 4.3.2."""
import bpy,sys,numpy as np,math,random,hashlib
from math import cos,sin,atan2,hypot,pi,tau,exp,sqrt
from mathutils import Vector as V,Matrix
from pathlib import Path
s=bpy.context.scene;D=bpy.data;C=D.collections
src=Path(D.filepath).resolve();dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert dest!=src and hashlib.sha256(src.read_bytes()).hexdigest()=='1b3296960ad83029b29848a0c34b9d0f589f7d6b7403600371e425fccd11a0fa'
s['archive_commit']='a1aeabaf81e05645d8fa3157839e8dd11fdf00db'
s['heritage_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
s.name='Maple | Clearing'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
rng=random.Random(14862);U=rng.uniform
def say(*v):print('GROVE',*v,flush=True)
def find(c,key):return next(o for o in c if o.name.startswith(key))
def group(name):
    g=C.new(name);s.collection.children.link(g);return g
def sat(a):return max(0,min(1,a))
def fold(a):a=sat(a);return a*a*(3.-2.*a)
def curve(k,pairs):
    for t,v in pairs:k.value=v;k.keyframe_insert(data_path='value',frame=t)
    for f in k.id_data.animation_data.action.fcurves:
        for j in f.keyframe_points:
            j.interpolation='BEZIER';j.handle_left_type='AUTO_CLAMPED';j.handle_right_type='AUTO_CLAMPED'
        f.update()
def xyz(o,name):
    k=o.data.shape_keys.key_blocks[name];a=np.empty(3*len(k.data),dtype='f')
    k.data.foreach_get('co',a);return a.reshape(-1,3)
def setkey(o,name,A):
    k=o.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',np.asarray(A,dtype='f').ravel());return k
def get(o,name,vec=False):
    a=np.empty(len(o.data.vertices)*(3 if vec else 1),'f');o.data.attributes[name].data.foreach_get('vector' if vec else 'value',a)
    return a.reshape(-1,3) if vec else a
def put(o,name,A,vec=False):o.data.attributes[name].data.foreach_set('vector' if vec else 'value',np.asarray(A,'f').ravel())
def mesh(g,name,A,F,materials,indices=None):
    m=D.meshes.new(name);m.from_pydata(A,[],F)
    for mat in materials:m.materials.append(mat)
    if indices is not None:m.polygons.foreach_set('material_index',np.asarray(indices,'i'))
    m.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=np.bool_));m.update()
    o=D.objects.new(name,m);g.objects.link(o);return o
def deform(o):
    m=o.modifiers.new('Breeze | shared branch space','LATTICE');m.object=field
def node(nt,typ,name,x,y):
    a=nt.nodes.new(typ);a.name=a.label=name;a.location=(x,y);return a
def connect(nt,a,b):nt.links.new(a,b)
def rampcolors(n,pairs):
    r=n.color_ramp;r.interpolation='EASE'
    while len(r.elements)>2:r.elements.remove(r.elements[-1])
    for j,(v,c) in enumerate(pairs):
        el=r.elements[j] if j<2 else r.elements.new(v)
        el.position=v;el.color=(*c,1.)
def cloth(name,c):
    m=D.materials.new(name);m.diffuse_color=(*c,1.);m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=.72;bs.inputs['IOR'].default_value=1.38;return m
W={o['source_organ_id']:o for o in C['Source woody axes'].objects};root=W[s['tree_root_id']]
cortex=root.data.materials[0]
stations=list(find(C,'06 |').objects)
extra=find(C,'10 |');shirt=find(extra.objects,'Cambium |')
stations.append(find(extra.objects,'Acer | Opposite'))
palette=find(C,'07 |')
scaffold=group('13 | Scaffold · silver bark and sheltered forks')
grove=group('14 | Clearing · moss, sedge and distance')
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
# Refine the inherited cubic control lattice by one binary subdivision per axis.
# Knots are shared by wood, scar and blade mounts, before particle-free GN.
old=D.objects['Acer | breeze field · anchored at grade']
name='Acer | higher resolution sway · leeward shoulder'
l=D.lattices.new(name);l.points_u=11;l.points_v=11;l.points_w=23
l.interpolation_type_u='KEY_BSPLINE';l.interpolation_type_v='KEY_BSPLINE';l.interpolation_type_w='KEY_BSPLINE'
field=D.objects.new(name,l);scaffold.objects.link(field);field.location=old.location;field.scale=old.scale*.5;field.hide_render=True;field.display_type='WIRE'
def halve(A,axis):
    a=np.moveaxis(A,axis,0);n=len(a)
    r=np.empty((n*2-1,)+a.shape[1:],dtype='f')
    r[1::2]=(a[:-1]+a[1:])*.5;r[0]=a[0];r[-1]=a[-1]
    r[2:-1:2]=a[:-2]*.125+a[1:-1]*.75+a[2:]*.125
    return np.moveaxis(r,0,axis)
b=field.shape_key_add(name='Basis');base=xyz(field,'Basis')
for sk in list(old.data.shape_keys.key_blocks)[1:]:
    u=(xyz(old,sk.name)-xyz(old,'Basis')).reshape(12,6,6,3)
    for i in (0,1,2):u=halve(u,i)
    q=setkey(field,sk.name,base+u.reshape(-1,3)*2)
    q.slider_min=sk.slider_min;q.slider_max=sk.slider_max
l.shape_keys.animation_data_create();l.shape_keys.animation_data.action=old.data.shape_keys.animation_data.action.copy()
l.shape_keys.animation_data.action.name='Acer | low limbs, rolling crown and finer gusts'
old.hide_viewport=True
count=0
for o in list(s.objects):
    for m in o.modifiers:
        if m.type=='LATTICE' and m.object==old:m.object=field;count+=1
s['field_rebindings']=count
say('transferred original motion',count)
# Develop a lopsided, broad tabulate habit. One arm hangs down over an
# opening in the shade; opposing leaders grow towards the clearing.
growth=field.shape_key_add(name='06 | Spread into the light',from_mix=False)
breeze=field.shape_key_add(name='07 | Air over the outer fans',from_mix=False)
reply=field.shape_key_add(name='08 | Returning undercurrent',from_mix=False)
for j,p in enumerate(b.data):
    x,y,z=(p.co[i]*field.scale[i]+field.location[i]for i in range(3))
    rise=fold((z-.84)/1.24);top=fold((z-2.01)/1.65)
    def bell(X,Y,Z,rx,ry,rz):return exp(-((x-X)/rx)**2-((y-Y)/ry)**2-((z-Z)/rz)**2)
    arm=bell(-2.34,-.52,2.,1.25,2.64,.89)
    shoulder=bell(-1.15,-.68,3.31,1.53,2.14,1.15)
    opposing=bell(2.3,-.28,2.27,1.29,2.41,1.21)
    arch=bell(.32,-.6,2.18,.95,2.14,1.15)
    crown=bell(.21,.53,4.35,1.85,1.71,.94)
    xshift=-.08*arm-.49*shoulder+.38*opposing-.25*crown-.47*top-.18*top*sin(2.0*y+.34*x)
    yshift=.22*rise*sin(1.8*x+.8*z)+.09*arm
    zw=-.143*arm+.33*shoulder-.28*opposing+.12*arch-.28*crown
    zw+=.221*sin(2.83*x+.53*z+.42*y)+.126*cos(2.01*y+1.55*x-1.07*z)
    # Buoyant and loaded fans do not occupy the same level: open steps
    # in the canopy itself. Keep radial slope gentle on the supporting limb.
    zw+=.322*bell(-2.61,-.12,2.99,1.39,3.66,.73)-.195*bell(-2.8,-1.2,1.97,1.24,2.38,.72)
    zw+=.293*bell(1.77,.3,3.14,1.42,2.86,.7)-.14*bell(1.67,-.3,2.13,1.72,2.33,.72)
    zw+=.199*sin(2.18*x-.33*y)*cos(1.21*y-.19*x)+.13*cos(4.6*x-1.4*z+.62*y)
    xshift+=.186*cos(2.1*z-1.31*x+.84*y)+.26*sin(1.47*y+.4*z-.83*x)
    height=sat((z-.55)/3.44);exposed=height*(.28+sat(hypot(x,y)/3))
    bend=fold((z-.27)/.44)*bell(-.91,-.15,.79,.59,.82,.8)
    d=(xshift*rise+.039*bend,yshift*rise-.076*bend,zw*rise+.126*bend)
    offsets=[d,(.043*sin(1.3*x+.81*z)*exposed,.032*cos(y+.88*x)*exposed,.079*sin(.69*x-1.2*y+1.3*z)*exposed),
             (.036*cos(.87*y+z)*exposed,.026*sin(1.6*x+y)*exposed,-.054*cos(.89*y+.75*x+z)*exposed)]
    for k,a in zip((growth,breeze,reply),offsets):k.data[j].co=p.co+V(tuple(a[i]/field.scale[i]for i in range(3)))
curve(growth,[(1,0),(151,0),(214,.092),(322,.092),(411,.27),(486,.27),(588,.61),(669,.61),(765,1),(972,1)])
for k in (breeze,reply):k.slider_min=-1;k.slider_max=1
for m,k in enumerate((breeze,reply)):
    seq=[]
    for f in range(1,975,3):
        gust=fold((f-1)/30)*(.43+.23*sin(f*.058)+.24*sin(f*.088+.75))
        t=f-4.1*m
        seq.append((f,gust*(.6*sin(t*.19+.6*m)+.32*sin(.31*t+.069)+.08*sin(t*.53))))
    curve(k,seq)
# Radii from the inherited leader's actual annual rings, not a straight
# shaft. A new additive key grows raised flares and rolled bark ridges.
A=xyz(shirt,'Basis');T=xyz(shirt,'Annual cambium').reshape(191,76,3)
cent=T.mean(1);extra_ring=T.copy()
for j,row in enumerate(T):
    x,y,h=cent[j];r=row-cent[j]
    for i,v in enumerate(r):
        theta=atan2(v[1],v[0]);q=theta+.46*sin(h*5.1)+.12*sin(h*11)
        swell=(.051*cos(4*q)+.025*cos(9*theta-3*h)+.011*sin(17*theta+7*h))
        swell+=.244*exp(-5.6*h)*max(0.,cos(5*theta+.6))**2
        for H,Q,rx,rz in [(.27,-1.31,.046,.094),(.482,.15,.018,.033),(.72,-.45,.029,.041),(1.24,-1.46,.021,.046)]:
            dx=.121*atan2(sin(theta-Q),cos(theta-Q))/rx
            dz=(h-H)/rz;rad=hypot(dx+.25*dz,dz)
            swell+=.087*exp(-((rad-.97)/.24)**2)-.036*exp(-rad**2)
        extra_ring[j,i]=cent[j]+v*(1+swell)
g=setkey(shirt,'Folded bark and living swell',A+(extra_ring-T).reshape(-1,3))
# Make an independent copy of the same action before adding the relief track.
shirt.data.shape_keys.animation_data.action=root.data.shape_keys.animation_data.action.copy()
curve(g,[(1,0),(206,.05),(411,.25),(588,.59),(676,.59),(764,1),(972,1)])
# Continuous tapered companion skin on the two leader forks. Follow source
# topology out from each base, sharing a centre at the branch attachment.
children={}
for oid,o in W.items():children.setdefault(o['source_parent_id'],[]).append(o)
def chain(start):
    o=next(o for i,o in W.items()if i.startswith(start));route=[]
    for n in range(55):
        route.append(o);kids=children.get(o['source_organ_id'],[])
        if not kids or o['full_collar_m']<.008:break
        o=max(kids,key=lambda q:q['full_collar_m'])
    return route
def rail(path,name,factor):
    pts=[];radii=[]
    for j,o in enumerate(path):
        d=xyz(o,'Basis').reshape(-1,16,3)+np.array(o.location)
        cc=d.mean(1);nr=path[j+1]['full_collar_m'] if j+1<len(path)else o['full_collar_m']*.71
        for k,p in enumerate(cc):
            if pts and np.linalg.norm(pts[-1]-p)<.014:continue
            if j+1<len(path) and k>0 and np.linalg.norm(p-np.array(path[j+1].location))<.022:continue
            pts.append(p);radii.append(o['full_collar_m']+(nr-o['full_collar_m'])*k/(len(cc)-1))
    if len(pts)<8:return
    def smooth(a):
        return np.convolve(np.pad(a,(5,5),mode='edge'),np.hanning(11)/5,'valid')
    spine=np.stack([smooth(c) for c in np.array(pts).T],axis=1)
    radii=smooth(np.array(radii));A=[];F=[];T=[];side=Z.copy();N=24;n=len(spine)
    for j,p in enumerate(spine):
        centre=V(p);t=V(spine[min(n-1,j+3)]-spine[max(0,j-3)]).normalized()
        side=(side-t*side.dot(t)).normalized();v=t.cross(side)
        q=j/(n-1);r=radii[j]*(1.+(factor-1.)*(1.-q)**.62)*(.45+.55*fold((1-q)*5.1))
        r*=1+.28*exp(-((q-.073)/.097)**2)+.094*sin(11*q+.23)+.049*cos(24*q)
        for k in range(N):
            ang=tau*k/N
            radial=side*cos(ang)+v*sin(ang);big=r*(1+.065*cos(3*ang+q*6)+.023*sin(6*ang-q*11))
            A.append((centre+radial*radii[j]*.037)[:]);T.append((centre+radial*big)[:])
            a=j*N+k;b=j*N+(k+1)%N
            if j:F.append((a-N,b-N,b,a))
    ob=mesh(scaffold,name,A,F,[cortex]);ob['axes']=','.join(o['source_organ_id'] for o in path)
    ob.shape_key_add(name='Basis');setkey(ob,'Annual cambium',T)
    ob.data.shape_keys.animation_data_create();ob.data.shape_keys.animation_data.action=root.data.shape_keys.animation_data.action
    deform(ob);say('fork',name,len(path),np.round(spine[-1],2))
for code,name,factor in [('a6e2bf1a','Silver branch | far elbow',1.62),('19e9201b','Silver branch | lower left arm',1.92),('35c5155a','Silver branch | inner leader',1.28)]:
    rail(chain(code),name,factor)
# Old bark is ash-grey with chestnut in its valleys. Lenticular marks are
# irregular, short cross-grain islands, never horizontal rings around the tree.
nt=cortex.node_tree;N=nt.nodes
rampcolors(N['Cortex · field colours'],[(.21,(.032,.024,.021)),(.79,(.261,.235,.175)),(.396,(.068,.056,.044)),(.505,(.127,.106,.086)),(.615,(.178,.16,.129))])
N['Cinnamon and pewter'].inputs['Roughness'].default_value=.68
N['Cinnamon and pewter · pitch'].inputs[1].default_value=(21.,21.,6.2)
N['Pale leaf-green skin'].inputs[2].default_value=(.233,.26,.165,1.)
N['Fine bark incision'].inputs['Strength'].default_value=.43
N['Fine bark incision'].inputs['Distance'].default_value=.00158
rampcolors(N['Lichen · isolated patches'],[(.586,(.0,)*3),(.669,(.81,)*3),(.65,(.44,)*3)])
def nd(kind,n,x,y):return node(nt,'ShaderNode'+kind,n,x,y)
def link(a,b):connect(nt,a,b)
w=nd('VectorMath','Scale · cross grain',-1630,-3560);w.operation='MULTIPLY';w.inputs[1].default_value=(38.,35.,218.)
link(N['Geometry'].outputs['Position'],w.inputs[0])
d=nd('TexNoise','Bark · pores',-1390,-3560);d.inputs['Scale'].default_value=1;d.inputs['Detail'].default_value=2.2;d.inputs['Roughness'].default_value=.45
link(w.outputs[0],d.inputs[0]);v=nd('ValToRGB','Scattered lenticels',-1130,-3520)
rampcolors(v,[(.615,(0,)*3),(.706,(.77,)*3),(.67,(.66,)*3)])
link(d.outputs[0],v.inputs[0])
mix=nd('MixRGB','Pale lips on older bark',-488,-2830);mix.inputs[2].default_value=(.329,.275,.193,1.)
link(v.outputs[0],mix.inputs[0]);link(N['Pale leaf-green skin'].outputs[0],mix.inputs[1]);link(mix.outputs[0],N['Mix (Legacy).003'].inputs[2])
bump=nd('Bump','Raised pores',-238,-3090);bump.inputs['Strength'].default_value=.48;bump.inputs['Distance'].default_value=.00137
link(v.outputs[0],bump.inputs['Height']);link(N['Fine bark incision'].outputs[0],bump.inputs['Normal']);link(bump.outputs[0],N['Principled BSDF'].inputs['Normal'])
N['Principled BSDF'].inputs['Roughness'].default_value=.76
N['Principled BSDF'].inputs['IOR'].default_value=1.39
# The current-year whips turn burgundy in the light. Older twigs grey off.
for i,o in enumerate(sorted((x for x in find(C,'05 |').objects if 'annual wood' in x.name),key=lambda q:q.name)):
    m=cortex.copy();m.name='Bark | shoot flush %d'%(i+1)
    t=m.node_tree;n=t.nodes['Mix (Legacy).003']
    age=node(t,'ShaderNodeMixRGB','Shoot · exposed tissue',-385,538)
    age.inputs[0].default_value=(.09,.21,.38,.64)[i];age.inputs[2].default_value=(.127,.027,.013,1)
    connect(t,n.outputs[0],age.inputs[1]);connect(t,age.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    o.data.materials[0]=m
# Give each inherited blade a different camber and a shallow alternating
# tooth. The deformation is continuous across rays and raised midribs.
for idx,o in enumerate(palette.objects):
    A=xyz(o,'Basis');P=A.copy();hub=A[0].copy()
    rel=A-hub;xx=rel[:,0];yy=rel[:,1]
    r=np.hypot(xx,yy);theta=np.arctan2(xx,yy)
    q=idx*2.3983
    bowl=(-.079-.059*cos(q))*r**2.6+.053*np.sin(7.*theta+.7)*r**1.5+.033*np.cos(4*theta+q)*r**1.28
    twist=xx*yy*(.2*sin(2.81*q))+.014*np.sin(17.*yy+xx*6+q)*r
    P[:,2]+=bowl+twist;P[526:582]=A[526:582]
    for k in range(5):
        for j in range(15,91):
            i=1+k*105+j;a=k/4;rho=r[i]
            tooth=(-1)**j*(.035+.019*cos(q+j*1.49))*a**2.8
            P[i,:2]=hub[:2]+rel[i,:2]*(1.+tooth+.032*a*sin(q+3.8*theta[i]))
            P[i,2]+=(.026*sin(j*.98+q)+.009*sin(j*3))*a*a*rho
    setkey(o,'Kaede | irregular teeth and curled tips',P).value=U(.78,.98)
for i,c in [(1,(.233,.041,.019)),(2,(.336,.169,.056))]:
    bs=palette.objects[0].data.materials[i].node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['IOR'].default_value=1.4
nt=palette.objects[0].data.materials[0].node_tree;N=nt.nodes
for name,lo,hi in [('Summer chlorophyll',(.005,.033,.008),(.139,.314,.015)),('Copper bud flush',(.363,.094,.036),(.52,.71,.096)),
                   ('Mix (Legacy).009',(.489,.025,.003),(.98,.291,.018)),('Mix (Legacy).010',(.086,.001,.006),(.86,.008,.012))]:
    n=N[name];n.inputs[1].default_value=(*lo,1);n.inputs[2].default_value=(*hi,1)
N['Principled BSDF'].inputs['Roughness'].default_value=.51
N['Base transmission'].inputs[1].default_value=.304
N['Branch microclimate'].inputs['Scale'].default_value=1.03
N['Math.006'].inputs[1].default_value=1.21
N['Math.007'].inputs[1].default_value=.149
N['Map Range'].inputs[1].default_value=.36;N['Map Range'].inputs[2].default_value=.61
N['Map Range.001'].inputs[1].default_value= .63;N['Map Range.001'].inputs[2].default_value=.884
N['Mix (Legacy).011'].inputs[1].default_value=(.344,.291,.245,1)
N['Mix (Legacy).011'].inputs[2].default_value=(1.37,1.35,1.20,1)
N['Fine mottling'].inputs['Scale'].default_value=36.
N['Tissue variation'].inputs[0].default_value=.79
# Delay colour loss in the sheltered interior. The spatial mask is evaluated on
# leaf origins, not individual pixels of a moving leaf. Original time keys drive it.
coord=nd('SeparateXYZ','Branch height',-1290,-3450)
link(N['Object Info.001'].outputs['Location'],coord.inputs[0])
exposure=nd('MapRange','Windward tips turn first',-1100,-3450)
for k,v in enumerate((1.51,4.03,-.028,.097)):exposure.inputs[k+1].default_value=v
link(coord.outputs['Z'],exposure.inputs[0])
shade=nd('Math','Autumn wave',-873,-3400);shade.operation='ADD'
link(N['Math.008'].outputs[0],shade.inputs[0]);link(exposure.outputs[0],shade.inputs[1]);link(shade.outputs[0],N['Math.009'].inputs[0])
# Fine secondary venation is stored in the rest frame of each fan, not world
# space: distance from a lobe midrib, position along its ray, tissue mask.
for i,o in enumerate(palette.objects):
    p=xyz(o,'Basis');v=p[:526,:2]-p[0,:2];L=np.linalg.norm(v,axis=1)
    d=L[-105:];tips=np.array([420+1+q+np.argmax(d[q-3:q+4])-3 for q in (20,28,40,53,65,77,86)])
    rays=v[tips]/L[tips,None];dot=v@rays.T
    ix=dot.argmax(axis=1);long=dot[np.arange(len(v)),ix]
    side=np.abs(v[:,0]*rays[ix,1]-v[:,1]*rays[ix,0])
    attr=np.zeros((len(p),3),'f');attr[:526]=np.stack((side,long,np.ones(len(side))),axis=1)
    o.data.attributes.new('palmate_ray','FLOAT_VECTOR','POINT');put(o,'palmate_ray',attr,True)
    # Pointed terminal drip tips; perimeter vertices only, leaving all
    # petiole bases, branch mounts and raised vein origins undisturbed.
    p2=p.copy()
    for j,ind in enumerate(tips):
        taper=.083+.023*sin(j*1.64+i*3.12)
        for dj,amt in [(-1,.35),(0,1),(1,.37)]:
            q=ind+dj;p2[q,:2]+=rays[j]*amt*taper
            p2[q,2]-=amt*taper*.35
    setkey(o,'Kaede | acuminate tip',p2).value=.89
nt=palette.objects[0].data.materials[0].node_tree;N=nt.nodes
a=nd('Attribute','Palette | living ribs',-1570,-4010);a.attribute_name='palmate_ray'
q=nd('SeparateXYZ','Ray coordinates',-1360,-4010);link(a.outputs['Vector'],q.inputs[0])
def op(operation,tag,x,y,a,b):
    n=nd('Math',tag,x,y);n.operation=operation
    for i,p in enumerate([a,b]):
        if p is None:continue
        if isinstance(p,float):n.inputs[i].default_value=p
        else:link(p,n.inputs[i])
    return n.outputs[0]
def rngmap(name,x,y,f,a,b,c,d):
    n=nd('MapRange',name,x,y);link(f,n.inputs[0])
    for i,v in enumerate((a,b,c,d)):n.inputs[i+1].default_value=v
    return n.outputs[0]
u,v,mask=q.outputs[:]
g=op('MULTIPLY','Vein direction',-1150,-4170,u,.89)
h=op('SUBTRACT','Draw laterals',-940,-4160,v,g)
k=op('MULTIPLY','Lateral frequency',-730,-4160,h,59.6)
j=op('SINE','Vein pattern',-530,-4160,k,None)
main=rngmap('Rib | fine taper',-840,-3790,u,0.,.009,.413,0.)
small=rngmap('Vein | translucency',-330,-4120,j,.922,1.,0.,.134)
q=op('ADD','Combine palmate veins',-100,-3860,main,small)
m=op('MULTIPLY','Only on the blade',120,-3860,q,mask)
for label,x,y in [('Principled BSDF',340,-3950),('Translucent BSDF',340,-4230)]:
    linkto=N[label].inputs[0];prior=linkto.links[0].from_socket
    tint=nd('MixRGB','Illuminated veins · '+label,x,y);tint.inputs[2].default_value=(.529,.323,.074,1)
    link(m,tint.inputs[0]);link(prior,tint.inputs[1]);link(tint.outputs[0],linkto)
N['Fine mottling'].inputs['Scale'].default_value=72.

# The angle field is fixed to each shoot. The deeper openings occur among
# shaded buds; existing IDs and sockets stay in place, with no canopy cuts.
for j,o in enumerate(stations):
    x,y,z=xyz(o,o.data.shape_keys.key_blocks[-1].name).T
    fuel=np.sin(4.41*x+.4*y+1.3*z+.6*np.cos(z*6+y)) * np.cos(y*2.55-.24*x-z*1.7)
    fuel+=.44*np.sin(7.8*z+1.55*x-1.41*y)+.35*np.sin(5.4*y-.37*z+3.7*x)
    h=z+.165*y-.034*x
    def gap(px,ph,rx,rz):return np.exp(-((x+.17*y-px)/rx)**2-((h-ph)/rz)**2)
    clear=1.-.49*gap(-2.31,2.51,.73,.24)-.86*gap(-.26,1.93,.64,.39)-.41*gap(1.61,2.79,.84,.25)
    clear-=.42*gap(.56,2.11,.66,.27)+.35*gap(-1.,3.58,.79,.25)+.21*gap(2.74,2.45,.79,.24)
    L=get(o,'chord_m');air=np.clip(1.023+.237*fuel,.555,1.215)
    chord=L*air*np.clip(clear,.592,1.) if j!=5 else L*1.17
    # Fine compact leaves in shade. Use a few supple, larger fans at the ends.
    put(o,'chord_m',np.minimum(chord,.079))
    angles=get(o,'rest_facing',True)
    if j!=5:
        angles[:,0]+=.24*np.sin(2.81*x+1.15*y+1.64*z)+.13*np.cos(9*x-3.31*y+.6*z)
        angles[:,1]+=.217*np.cos(2.19*y-.72*x-z*1.59)
    put(o,'rest_facing',angles,True)
    put(o,'amplitude',get(o,'amplitude')*(1.41+.37*np.sin(y*2.2-.6*x+2.85*z)))
    put(o,'abscission',np.clip(get(o,'abscission')+.81*fuel-1.98*(z-1.75),130.,160.8))
    put(o,'bud_break',np.clip(get(o,'bud_break')+1.21*fuel-.66*(z-2.1),.9,18.1))
    o.data.update()
# Independently rolling blades catch then release on a cross-current. Wait
# until the petiole comes free; damp all changes to zero by touchdown.
gn=stations[0].modifiers[1].node_group;n=gn.nodes
def mnode(name,op,x,y,A,B=None):
    t=node(gn,'ShaderNodeMath',name,x,y);t.operation=op
    for i,q in enumerate([A,B]):
        if q is None:continue
        if isinstance(q,float):t.inputs[i].default_value=q
        else:connect(gn,q,t.inputs[i])
    return t.outputs[0]
f=n['Detach and settle'].outputs[0];wind=n['Math.005'].outputs[0]
arc=mnode('Free fall | fan opens','MULTIPLY',-900,-2360,f,2*pi)
axis=mnode('Free fall | corkscrew','ADD',-690,-2340,arc,wind)
turn=mnode('Free fall | changing face','SINE',-480,-2280,axis)
w=mnode('Free fall | decelerate','MULTIPLY',-265,-2260,turn,n['Math.010'].outputs[0])
twist=mnode('Free fall | tilt','MULTIPLY',-40,-2230,w,1.24)
tilt=node(gn,'ShaderNodeCombineXYZ','Rotation on release',184,-2140);connect(gn,twist,tilt.inputs[1]);connect(gn,w,tilt.inputs[0])
add=node(gn,'ShaderNodeVectorMath','Sum · settle at original angle',400,-1970);add.operation='ADD'
connect(gn,n['Flutter in descent'].outputs[0],add.inputs[0]);connect(gn,tilt.outputs[0],add.inputs[1])
connect(gn,add.outputs[0],n['Current cohort · never realize'].inputs['Rotation'])
n['Math.004'].inputs[1].default_value=.213
n['Math.012'].inputs[0].default_value=.163
n['Math.014'].inputs[0].default_value=.103
say('tissue and flow',len(palette.objects),len(stations))
# Small irregular terminal fans. Each originates on one surviving scaffold
# and carries genuine opposing pairs, with one longer internode after a turn.
# Exposed wood is built from nested sections with short overlap at the crotch.
az=math.radians(82);R=V((cos(az),sin(az),0));F=V((sin(az),-cos(az),0))
A=[];B=[];faces=[];stems=[];live=[];prop={};seeds=[]
def arc(points,count=5):
    out=[]
    for i in range(len(points)-1):
        a,b,c,d=[points[min(len(points)-1,max(0,j))]for j in (i-1,i,i+1,i+2)]
        for j in range(count):
            q=j/count
            out.append(.5*(2*b+(c-a)*q+(2*a-5*b+4*c-d)*q*q+(3*b-a-3*c+d)*q*q*q))
    return out+[points[-1]]
def at(rail,f):
    x=f*(len(rail)-1);j=min(len(rail)-2,int(x))
    return rail[j].lerp(rail[j+1],x-j)
def tube(rail,r0,r1,n=8):
    start=len(B);v=R.copy()
    for j,p in enumerate(rail):
        t=j/(len(rail)-1)
        tangent=(rail[min(len(rail)-1,j+1)]-rail[max(0,j-1)]).normalized()
        v=(v-tangent*v.dot(tangent)).normalized();u=tangent.cross(v)
        r=r1+(r0-r1)*(1-t)**1.41
        for m in range(n):
            w=tau*m/n;dir=u*sin(w)+v*cos(w)
            A.append(origin[:]);B.append((p+dir*r*(1+.048*cos(3*w-4*t)))[:])
            i=start+n*j+m;k=start+n*j+(m+1)%n
            if j:faces.append((i-n,k-n,k,i))
    faces.append(tuple(range(len(B)-n,len(B))))
def fan(rail,t,theta,chord,phase,portrait):
    p=at(rail,t)
    for k in (-1,1):
        phi=theta+U(-.29,.17)
        y=((R*cos(phi)+Z*sin(phi))*k + F*U(-.37,.24) - Z*U(.01,.28)).normalized()
        normal=(F*U(.32,1.1)+Z*U(.15,1.15)+R*U(-.32,.32)).normalized()
        if not portrait:
            y=V((k*cos(phi),k*sin(phi),U(-.68,.05))).normalized()
            normal=V((U(-.33,.33),U(-.94,.18),U(.26,.96))).normalized()
        x=y.cross(normal).normalized();rot=Matrix((x,y,x.cross(y))).transposed().to_quaternion().to_euler()
        target=(p.x+U(-.13,.56),p.y+U(-.24,.19),U(.008,.013))
        i=len(live);stems.append(origin[:]);live.append(p[:])
        row=dict(first_flush=488.5,last_flush=1200.5,bud_break=U(4.4,13.1),abscission=U(133.2,157.2),float_days=U(6.,9.9),retention=U(10.6,20.4),
            sway=phase+U(-.79,.65),amplitude=U(.038,.102),chord_m=chord*U(.6,1.07),bud_birth=487.,bud_mask=float(i%2==0),variant=rng.randrange(19),shoot_id=700000+i,
            rest_facing=rot[:],bud_facing=rot[:],ground_facing=(U(-.09,.09),U(-.09,.09),U(-pi,pi)),landing_delta=(V(target)-p)[:],landing_point_m=target)
        for q,v in row.items():prop.setdefault(q,[]).append(v)
branches=[
    ('f3426106',-.308*R+.429*F+.092*Z,True,.0142,4),
    ('803e319c',-.352*R+.304*F+.045*Z,True,.0125,3),
    ('19e9201b',V((-.88,-.52,.106)),False,.0129,7),
    ('35c5155a',V((.84,-.54,-.097)),False,.0134,7),
    ('a6e2bf1a',V((-.91,.32,.167)),False,.0114,6)]
parents=[]
for j,(code,d,portrait,rad,qty) in enumerate(branches):
    o=chain(code)[0 if portrait else -2];parents.append(o['source_organ_id'])
    origin=V(xyz(o,'Basis').reshape(-1,16,3)[-1].mean(0))+o.location
    lean=(Z.cross(d)).normalized()
    main=arc([origin,origin+.19*d+Z*.083,origin+.41*d+Z*.116-lean*.028,origin+.64*d+Z*.074+lean*.051,origin+.85*d+Z*.027+lean*.04,origin+d])
    tube(main,rad,.0012,11)
    for n in range(qty):
        f=.33+.59*n/(qty-1);base=at(main,f)
        off=(1 if n%2==0 else -1)*lean*U(.066,.228)+d*U(.113,.325)+Z*U(-.127,.07)
        tip=arc([base,base+off*.42+Z*U(-.02,.039),base+off*.72+lean*.017,base+off])
        tube(tip,.0039*(1.33-.65*f),.0007,7)
        size=U(.043,.068)
        for m,q in enumerate([.36,.67,.95]):
            fan(tip,q,n*2.18+m*1.62,size,m*.3+n*.19-1.7*j,portrait)
        if n%2==0:seeds.append((at(tip,.52),portrait))
        if not portrait:
            for k in (-1,1):
                a=at(tip,.38 if k==-1 else .67);b=a+off*.33+lean*.093*k-Z*U(.013,.147)
                twig=arc([a,a.lerp(b,.57)+Z*.026,b]);tube(twig,.002,.00057,6)
                for m,q in enumerate([.43,.89]):fan(twig,q,m*1.43+n*.26,size*.82,m*.41+n*.24-1.54*j,False)
    fan(main,.91,j*.57,.055,.35+j,portrait)
fine=mesh(scaffold,'Kaede | pendant terminal fans',A,faces,[cortex]);fine['parent_axes']=','.join(parents)
fine.shape_key_add(name='Basis')
g=setkey(fine,'Spring | unfurl laterals',B)
curve(g,[(1,0),(489,0),(501,.081),(522,.531),(545,.962),(557,1),(972,1)])
deform(fine)
so=mesh(scaffold,'Kaede | fine paired mounts',stems,[],[])
so.shape_key_add(name='Basis');setkey(so,'Spring | unfurl laterals',live)
so.data.shape_keys.animation_data_create();so.data.shape_keys.animation_data.action=fine.data.shape_keys.animation_data.action
for key,vs in prop.items():
    vec=isinstance(vs[0],tuple)
    typ='FLOAT_VECTOR'if vec else 'INT'if key in ('variant','shoot_id')else 'FLOAT'
    a=so.data.attributes.new(key,typ,'POINT');a.data.foreach_set('vector'if vec else 'value',np.asarray(vs,dtype='i'if typ=='INT'else'f').ravel())
deform(so);mod=so.modifiers.new('Kaede | seasonal cohort','NODES');mod.node_group=gn
stations.append(so);s['new_pair_mounts']=len(live)
# Paired keys grow from the small branches once extended. The stalk, swollen
# seed and papery wings are mesh, not a plane or an image. The intermittent
# show/hide cycle is a size key, not a seed dispersion simulation.
A=[];B=[];faces=[];mi=[]
for j,(point,portrait) in enumerate(seeds):
    origin=point;dir=(F*.006-R*.009-Z*.032)+V((U(-.011,.013),U(-.009,.007),U(-.008,.002)))
    p=point+dir
    axis=arc([point,point+dir*.42+R*.002,p]);tube(axis,.00058,.00026,5)
    mi.extend([0]*(len(faces)-len(mi)))
    for sign in [-1,1]:
        latent=U(-.21,.24)
        lateral=(sign*R+F*latent).normalized()
        direction=(lateral-Z*U(.46,.99)).normalized();length=U(.015,.021)
        perp=direction.cross(F).normalized();base=len(B)
        for k in range(13):
            q=k/12;w=(.0028*exp(-((q-.17)/.19)**2)+.00333*exp(-((q-.72)/.32)**2))*(1-.85*q**15)
            centre=p+direction*(q*length)+Z*(.0021*sin(pi*q))+F*.0013*sin(q*pi+.4)
            for m in range(8):
                t=tau*m/8
                A.append(point[:]);B.append((centre+perp*w*cos(t)+F*w*(.081+.891*exp(-((q-.16)/.21)**2))*sin(t))[:])
                a=base+k*8+m;b=base+k*8+(m+1)%8
                if k:faces.append((a-8,b-8,b,a));mi.append(0 if k<5 else 2 if m in (0,7) else 1)
seedmat=[cloth('Kaede | nutlet',(.204,.051,.016)),cloth('Kaede | papery samara',(.482,.111,.033)),cloth('Kaede | wing margin',(.642,.301,.074))]
keys=mesh(scaffold,'Kaede | paired samaras',A,faces,seedmat,mi)
keys.shape_key_add(name='Basis');fruit=setkey(keys,'June | fill the paired wings',B);deform(keys)
curve(fruit,[(1,0),(555,0),(578,.95),(595,1),(619,.91),(640,0),(707,0),(733,1),(790,1),(820,0),(893,0),(917,1),(972,1)])
s['paired_samaras']=len(seeds);say('terminal pairs and keys',len(live),len(seeds))

# Clearing. The camera sees low moss, not a specimen on a turntable. Extend
# the existing garden shader below the crown, keeping the profile masks separate.
m=D.objects['Unbroken soil, distant woodland blur'].data.materials[0]
nt=m.node_tree;N=nt.nodes
rampcolors(N['Color Ramp.001'],[(.18,(.019,.032,.009)),(.84,(.142,.167,.051)),(.42,(.038,.045,.016)),(.63,(.076,.091,.028))])
rampcolors(N['Color Ramp'],[(.24,(.013,.022,.014)),(.78,(.184,.217,.125)),(.54,(.047,.076,.041))])
N['Noise Texture'].inputs['Scale'].default_value=.48
N['Noise Texture.001'].inputs['Scale'].default_value=1.43
N['Noise Texture.001'].inputs['Detail'].default_value=6.7
N['Noise Texture.001'].inputs['Roughness'].default_value=.73
N['Bump'].inputs['Strength'].default_value=.53;N['Bump'].inputs['Distance'].default_value=.0043
N['Principled BSDF'].inputs['Roughness'].default_value=.91;N['Principled BSDF'].inputs['IOR'].default_value=1.19
m=D.objects['Native distant shaded garden'].data.materials[0]
rampcolors(m.node_tree.nodes['Color Ramp'],[(.175,(.009,.016,.008)),(.81,(.213,.226,.136)),(.46,(.041,.068,.036))])
m.node_tree.nodes['Noise Texture'].inputs['Scale'].default_value=.51
for o in s.objects:
    if o.type!='LIGHT':continue
    if o.name.startswith('Pavilion'):o.data.energy*=.87
    elif o.name.startswith('Canopy'):o.data.energy*=.81
    elif o.name.startswith('Diffused'):o.data.energy*=.65
    else:o.data.energy*=.42
sun=D.lights.new('October | clearing light','SUN');sun.energy=2.86;sun.angle=.143;sun.color=(1.,.868,.684)
ob=D.objects.new(sun.name,sun);scaffold.objects.link(ob);ob.location=(-3.31,.73,4.93)
ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5
s.view_settings.exposure=-.18
# A ragged sward over the native ground plane, broadening the old central
# tussock. It is excluded from portraits, which use the approved screen verge.
mats=[cloth('Clearing | '+label,c) for label,c in [
    ('distant moss',(.086,.114,.031)),('grey moss',(.123,.127,.049)),
    ('gilt sedge',(.204,.195,.046)),('cool tips',(.102,.163,.026)),('sun grass',(.187,.225,.054)),('spent stalks',(.137,.078,.022))]]
A=[];FACES=[];indices=[]
def blade(pts,t):
    start=len(A);A.extend(pts);FACES.append(tuple(range(start,start+len(pts))));indices.append(t)
for n in range(12450):
    x=U(-4.9,4.3);y=U(-6.08,5.9);r=math.hypot(x,y)
    if r<.39:continue
    phase=sin(3.3*x+.9*y)*cos(3.45*y+2.3)+.29*sin(8.5*y-x+sin(7.3*x))+.19*sin(10*x+3.7*y)
    if phase<-.61 and r>1.7:continue
    high=U(.023,.069)*(.77+.36*phase)
    tilt=U(-pi,pi)
    for k in range(rng.randrange(3,8)):
        t=tilt+k*2.36+U(-.32,.32)
        d=V((cos(t),sin(t),0.));side=V((-d[1],d[0],0))
        h=high*U(.53,1.23);w=U(.0021,.0062)
        base=V((x,y,-.013))+d*U(.007,.082)
        mid=base+.61*h*Z+d*h*.21;tip=base+h*(Z+d*.84)+X*.012
        i=rng.choice([0,0,1,1,2,3,3,4,5] if phase<.36 else [0,1,2,3,4,4])
        blade([base-side*w*.53,base+side*w*.53,mid+side*w,mid-side*w],i)
        blade([mid-side*w,mid+side*w,tip],i)
gr=mesh(grove,'Clearing | low grass between patches of moss',A,FACES,mats,indices)
say('sedge blades',len(indices)//2)
# A soft stand of trees beyond the plane of focus. World-coordinate
# variation breaks silhouettes without copying photographs or projecting a sky.
nt=D.objects['Unbroken soil, distant woodland blur'].data.materials[0].node_tree;N=nt.nodes
u=nd('VectorMath','Grove | long axes in the distance',-1850,-620);u.operation='MULTIPLY';u.inputs[1].default_value=(1.44,.13,.271)
link(N['Geometry'].outputs['Position'],u.inputs[0])
v=nd('TexNoise','Grove | shadowed trunks',-1610,-641);v.inputs['Scale'].default_value=1.2;v.inputs['Detail'].default_value=3.1;v.inputs['Distortion'].default_value=.161;v.inputs['Roughness'].default_value=.37
link(u.outputs[0],v.inputs[0])
r=nd('ValToRGB','Grove | depth',-1350,-650)
rampcolors(r,[(.26,(.24,.22,.21)),(.639,(1.18,1.29,1.15)),(.432,(.39,.35,.31)),(.494,(.89,.9,.96))])
link(v.outputs[0],r.inputs[0])
w=nd('MixRGB','Tree shadows on the distant bank',-990,-570);w.blend_type='MULTIPLY';w.inputs[0].default_value=.51
link(N['Color Ramp'].outputs[0],w.inputs[1]);link(r.outputs[0],w.inputs[2])
link(w.outputs[0],N['Mix (Legacy)'].inputs[2])
N['Map Range'].inputs[1].default_value=.632;N['Map Range'].inputs[2].default_value=5.9
u=nd('TexNoise','Grove | ground stipple',-1470,-1200);u.inputs['Scale'].default_value=89;u.inputs['Detail'].default_value=3.7;u.inputs['Roughness'].default_value=.659
link(N['Geometry'].outputs['Position'],u.inputs[0])
r=nd('ValToRGB','Grove | flecks in moss',-1177,-1150)
rampcolors(r,[(.21,(.113,.139,.06)),(.728,(1.36,1.32,.88)),(.545,(.73,.79,.52))])
link(u.outputs[0],r.inputs[0])
m=nd('MixRGB','Green floor',-880,-1010);m.blend_type='MULTIPLY';m.inputs[0].default_value=.94
link(N['Color Ramp.001'].outputs[0],m.inputs[1]);link(r.outputs[0],m.inputs[2]);link(m.outputs[0],N['Mix (Legacy)'].inputs[1])
link(u.outputs[0],N['Bump'].inputs['Height'])

# Project the distant tree rhythm on the camera's lateral axis. It remains
# a quiet native shader on the existing cyclorama, not a photographic plate.
xaxis=nd('VectorMath','Grove | across the clearing',-2550,-690);xaxis.operation='DOT_PRODUCT';xaxis.inputs[1].default_value=(.979,.204,0)
link(N['Geometry'].outputs['Position'],xaxis.inputs[0])
upaxis=nd('VectorMath','Grove | depth of shade',-2550,-950);upaxis.operation='DOT_PRODUCT';upaxis.inputs[1].default_value=(-.037,.178,.983)
link(N['Geometry'].outputs['Position'],upaxis.inputs[0])
basis=nd('CombineXYZ','Grove | open air',-2190,-750)
link(xaxis.outputs['Value'],basis.inputs[0]);link(upaxis.outputs['Value'],basis.inputs[2])
link(basis.outputs[0],N['Grove | long axes in the distance'].inputs[0])
N['Tree shadows on the distant bank'].inputs[0].default_value=.381
N['Grove | shadowed trunks'].inputs['Distortion'].default_value=.25
N['Grove | long axes in the distance'].inputs[1].default_value=(1.4,.13,.244)
N['Noise Texture'].inputs['Scale'].default_value=.49
D.objects['Unbroken soil, distant woodland blur'].scale.y*=1.12

# The seed pair sits on the point of the same twig shown in the portrait.
# A short, raking close focus gives the outer fan room against darker leaves.
s.frame_set(792)
bpy.context.view_layer.update()
sample=keys.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
data=D.cameras.new('E · Close focus | paired wings');data.type='PERSP';data.lens=85;data.clip_start=.005;data.clip_end=60
data.dof.use_dof=True;data.dof.aperture_fstop=8.1;data.dof.aperture_blades=9
view=D.objects.new(data.name,data);find(C,'11 |').objects.link(view)
view.rotation_mode='QUATERNION';view['width_px']=1104;view['height_px']=828
focus=sum((v.co for v in sample.vertices[821:841]),V((0,0,0)))/20
v=(F-.24*R+.19*Z).normalized()
view.location=focus+v*.654;view.rotation_quaternion=(-v).to_track_quat('-Z','Y')
data.dof.focus_distance=.654

s.camera=find(s.objects,'A ·');s.camera.data.ortho_scale=7.94
eye=V((.209,-1.,.198)).normalized()
s.camera.location=V((.044,0,2.119))+eye*14.7;s.camera.rotation_quaternion=(-eye).to_track_quat('-Z','Y')
s.render.resolution_x=1520;s.render.resolution_y=1152;s.render.resolution_percentage=100;s.frame_set(796)
s.render.filepath='//frames/Clearing-'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.cycles.samples=16;s.cycles.use_denoising=True
s['plant']='Acer palmatum | garden study';s['display']='Stand-alone native Blender model. The profile reference uses the original B optical rig with a transparent tree pass.'
for f,n in [(548,'New low fans'),(579,'Paired wings in summer'),(756,'Green canopy'),(792,'Low branch | paired samaras'),(813,'Flutter and release')]:
    s.timeline_markers.new(n,frame=f)
document=D.texts.new('Clearing | Notes and controls')
document.from_string('''Acer palmatum | Clearing
The native Maple-Heritage scene remains underneath this pass. The original
geometry, IDs and 3 B cameras are retained. The authoring text does not run.
A: garden, 1520x1152. B: profile optics at the named aspect ratios.
C: twig, 1280x856. D: fork, 940x1175. E: the small wing pair, 1104x828 at 792.
F1: young crown. F390: early summer. F756: the higher crown.
F796: the turn. F813: shedding. F845: winter. F869: new leaves.
13 | Scaffold holds the added silverwood, low laterals and opposite pairs,
the winged seeds and the finer shared field. Animate keys 6–8 on that field.
The original lower-resolution field is retained but no longer drives mounts.
14 | Clearing is garden-only grass. The original phone grass art is a separate
profile plate, not a missing texture. No scripts, downloads or cache required.
''')
document=D.texts.new('Source | grove.py');document.from_string(Path(__file__).read_text())
say('save',dest.name)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
