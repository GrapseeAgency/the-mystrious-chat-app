"""Yoshino • Under the eaves. Non-destructive continuation in Blender 4.3.2."""
import bpy,sys,json,hashlib,math,numpy as np,random
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix
from math import sin,cos,pi,tau,radians as rad
src=Path(bpy.data.filepath).resolve()
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert src!=dest and hashlib.sha256(src.read_bytes()).hexdigest()=='40367e1eb1df075593209c5b3267e5f123ab061ccfb79569de3fd3242edce528'
D=bpy.data;S=bpy.context.scene;S.frame_set(440)
rng=random.Random(48508);u=rng.uniform
names=json.loads(S['source_wood_ids']);W={o.name:o for o in D.collections['01 Woody organs'].objects}
assert len(names)==len(W)==1503
Z=V((0,0,1));O=V((0,0,0));R=V((cos(rad(41)),sin(rad(41)),0));F=R.cross(Z)
def xyz(x,y,h):return R*x+F*y+Z*h
def col(name):
 c=D.collections.new(name);S.collection.children.link(c);return c
def mesh(name,v,f,c,materials,mi=None):
 m=D.meshes.new(name);m.from_pydata(v,[],f)
 m.polygons.foreach_set('use_smooth',np.ones(len(f),'?'))
 for ma in materials:m.materials.append(ma)
 if mi is not None:m.polygons.foreach_set('material_index',np.array(mi,'i'))
 ob=D.objects.new(name,m);c.objects.link(ob);return ob
def coords(k):return [a.co.copy()for a in k.data]
def assign(k,v):k.data.foreach_set('co',np.array(v,dtype='f').ravel())
def setkeys(o,base,fold):
 ks=o.data.shape_keys.key_blocks;assign(ks[0],base);assign(ks[1],fold);o.data.vertices.foreach_set('co',np.array(base,'f').ravel());o.data.update()
def seq(c,t):
 g=min(len(c)-1-1e-6,max(0,t*(len(c)-1)));v=int(g)
 return c[v].lerp(c[v+1],g-v)
def clip(x):return max(0,min(1,x))
def ease(x):x=clip(x);return x*x*(3-2*x)
def ramp(nodes,pos,stops):
 r=nodes.new('ShaderNodeValToRGB');r.location=pos
 for i,(at,value) in enumerate(stops):
  e=r.color_ramp.elements[i]if i<2 else r.color_ramp.elements.new(at)
  e.position=at;e.color=(*value,1.)
 return r
# Retain the existing bark shader. Add interrupted horizontal lenticel seams and silver margins over it.
def bark(ma,strength):
 ns=ma.node_tree.nodes;wire=ma.node_tree.links.new
 bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED');x,y=bs.location
 orig=bs.inputs['Base Color'].links[0].from_socket
 def node(t,dx,dy,label):
  n=ns.new(t);n.location=(x+dx,y+dy);n.label=label;return n
 tc=node('ShaderNodeTexCoord',-1530,810,'Bark coordinates')
 vec=node('ShaderNodeVectorMath',-1290,810,'Tangential cork streaks');vec.operation='MULTIPLY';vec.inputs[1].default_value=(6.1,6.1,64)
 wire(tc.outputs['Object'],vec.inputs[0])
 noise=node('ShaderNodeTexNoise',-1070,810,'Silver patches');noise.inputs['Scale'].default_value=1.08;noise.inputs['Detail'].default_value=1.8;noise.inputs['Roughness'].default_value=.51
 wire(vec.outputs[0],noise.inputs['Vector'])
 band=ramp(ns,(x-800,y+790),[(.515,(.0,)*3),(.564,(.0,)*3),(.598,(.74,)*3),(.632,(.79,)*3),(.655,(.41,)*3),(.698,(.1,)*3)])
 wire(noise.outputs['Fac'],band.inputs[0])
 age=node('ShaderNodeMath',-485,826,'Chalk edge');age.operation='MULTIPLY';age.inputs[1].default_value=strength;wire(band.outputs[0],age.inputs[0])
 sepia=node('ShaderNodeMixRGB',-440,630,'Warm cherry underbark');sepia.blend_type='MULTIPLY';sepia.inputs[0].default_value=.77;sepia.inputs[2].default_value=(.88,.61,.65,1)
 wire(orig,sepia.inputs[1])
 mix=node('ShaderNodeMixRGB',-184,720,'Lenticel lips');mix.inputs[2].default_value=(.375,.258,.183,1)
 wire(age.outputs[0],mix.inputs[0]);wire(sepia.outputs[0],mix.inputs[1]);wire(mix.outputs[0],bs.inputs[0])
 bump=node('ShaderNodeBump',-245,1035,'Raised periderm');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.003
 wire(band.outputs[0],bump.inputs['Height'])
 if bs.inputs['Normal'].is_linked:wire(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 wire(bump.outputs[0],bs.inputs['Normal']);bs.inputs['Roughness'].default_value=.45
for b,k in [('TRUNK',.46),('B02',.42),('B02.2',.16)]:
 ma=W[b].data.materials[0]
 if ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].is_linked:bark(ma,k)
def plain(ma,rgb):
 c=(*rgb,1);ma.diffuse_color=c;ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=c
for i,c in enumerate([(.965,.799,.807),(.839,.549,.636),(.972,.865,.819),(.925,.651,.71)]):plain(D.materials[f'Five petals | ivory {i}'],c)
plain(D.materials['Cherry | petal throat'],(.795,.188,.288));plain(D.materials['Cherry | golden anthers'],(1.,.54,.075))
plain(D.materials['One-year wood | cinnamon'],(.128,.043,.021))
# Pinch the five inherited petal meshes separately, leaving their throats attached in both shape keys.
def petals(ob):
 ks=ob.data.shape_keys.key_blocks
 arrays=[coords(k)for k in ks]
 first=[p for p in ob.data.polygons if p.material_index in [2,3]]
 assert len(first)%80==0
 for p in first[::16]:
  i=p.vertices[0];lip=u(.125,.181);lean=u(-.00065,.00065);flare=u(.97,1.14);cup=u(-.0005,.0011)
  for j,v in enumerate(arrays):
   for row in range(1,5):
    a=i+row*5;mid=v[a+2].copy();bl=clip(row/4)
    side=(v[a+4]-v[a]).normalized();axis=(mid-v[i+2]).normalized();nor=side.cross(axis).normalized()
    for h in range(5):
     v[a+h]=mid+(v[a+h]-mid)*flare+side*(lean*bl**2)+nor*(cup*bl*(abs(h-2)/2)**2)
    if row==4:
     v[a+2]=mid.lerp(v[i+2],lip)+side*lean
     for h in [1,3]:v[a+h]+=axis*.00028
     for h in [0,4]:v[a+h]-=axis*.00064
 setkeys(ob,*arrays)
for o in D.collections['C | Pedicel and flower templates'].objects:petals(o)
# Add a pair of petiolar glands and fine forward teeth to each of the measured leaf templates.
for o in list(D.collections['D | Serrate blades with petiole'].objects):
 old=o.data;ks=old.shape_keys.key_blocks;v=coords(ks[0]);fold=coords(ks[1])
 fo=[tuple(p.vertices)for p in old.polygons];mo=[p.material_index for p in old.polygons];nf=[];nm=[]
 for f,m in zip(fo,mo):
  if len(f)==4 and m==0 and (f[0]%5==0 or f[0]%5==3):
   a,b,c,d=f;left=a%5==0
   if left:outer,outer2,inner,inner2=a,d,b,c
   else:outer,outer2,inner,inner2=b,c,a,d
   ix=len(v);tip=u(.00067,.00148);fwd=u(.54,.77)
   for ar in [v,fold]:
    x=ar[outer].lerp(ar[outer2],fwd);y=ar[inner].lerp(ar[inner2],fwd)
    t=(x-y).normalized()*tip
    ar.extend([x+t,ar[outer].lerp(ar[outer2],.86)-t*.25])
   pts=[(outer,inner,ix),(inner,inner2,ix),(ix,inner2,ix+1),(ix+1,inner2,outer2)]
   nf+=[p if left else tuple(reversed(p))for p in pts];nm+=[0]*4
  else:nf.append(f);nm.append(m)
 for side in [-1,1]:
  ix=len(v)
  for ar in [v,fold]:
   c=ar[55].lerp(ar[2],.29)+V((side*.00062,.00032,0))
   ar.extend(c+d*.00064 for d in (R,F,-R,-F,Z,-Z))
  for j in range(4):nf.extend([(ix+j,ix+4,ix+(j+1)%4),(ix+(j+1)%4,ix+5,ix+j)]);nm.extend([3,3])
 action=old.shape_keys.animation_data.action
 blade=D.meshes.new(o.name+' • serrate');blade.from_pydata(v,[],nf);blade.polygons.foreach_set('use_smooth',np.ones(len(nf),'?'))
 for ma in list(old.materials)+[D.materials['Cherry | calyx']]:blade.materials.append(ma)
 blade.polygons.foreach_set('material_index',np.asarray(nm,'i'));o.data=blade
 o.shape_key_add(name='Basis',from_mix=False);k=o.shape_key_add(name='Unfurl at petiole',from_mix=False);assign(k,fold);blade.shape_keys.animation_data_create().action=action
# The new arched laterals start at existing scaffold rings, never at a silhouette or a point in space.
sides=col('06 | Sweeping lateral fans');sites=col('07 | New umbel and leaf stations')
shoots=[];blades=[];umbels=[]
def axes(d):
 n=d.normalized();a=n.orthogonal().normalized();b=n.cross(a)
 return Matrix((a,b,n)).transposed().to_quaternion()
def row(p,d,born,site,idx,phase,isflower):
 return (p,tuple((axes(d)@Q(Z,u(-pi,pi))).to_euler()),born,u(.87,1.15),rng.randrange(21 if isflower else 22),u(-.028,.028)+phase,rng.random(),names.index(site),2000.,idx)
def addarc(path,diam,born,duration,site,parent=-1,slot=-1):
 idx=len(shoots);shoots.append((path,diam,born,duration,site,parent,slot))
 return idx
def arc(p,q,m,length,drift,upturn):
 # Two half-sines distribute small deviations; at the tip the tangent droops back down.
 return [p+(q-p)*t+m*(sin(pi*t)*.76)+drift*(sin(pi*3*t)*.56+sin(pi*5*t)*.16)+Z*(upturn*sin(pi*t*1.42)*t) for t in np.linspace(0,1,length)]
def bloom_twigs(p,q,bank,site,parent,slot,born,count,phase):
 path=arc(p,q,bank,9,xyz(u(-.025,.025),u(-.018,.018),u(-.022,.022)),u(-.025,.04))
 idx=addarc(path,u(.00165,.0036),born,u(8,15),site,parent,slot)
 end=born+16.
 for j in range(count):
  v=(j+u(.38,.95))/count;pt=seq(path,v)
  a=tau*j/2.618+idx*.62;z=u(-.85,.85)
  d=xyz(cos(a),sin(a),z).normalized()
  umbels.append(row(pt,d,end+u(.5,4),site,idx,phase,True))
  for step in [0,1]:
   a+=2.4;d=xyz(cos(a),sin(a),u(-.84,.72)).normalized()
   blades.append(row(pt,d,end+u(.5,6),site,idx,phase,False))
def ring(b,i):
 v=coords(W[b].data.shape_keys.key_blocks[-1])
 return sum(v[i*6:i*6+6],O.copy())/6
def fan(b,station,end,bow,girth,start,hold,load):
 stem=ring(b,station);q=xyz(*end);up=xyz(*bow);path=arc(stem,q,up,27,xyz(u(-.06,.06),u(-.06,.06),u(-.095,.095)),u(.10,.19))
 num=addarc(path,girth,start,hold,b,-1,station)
 d=(q-stem).normalized();normal=Z.cross(d).normalized()
 for j in range(load):
  f=.30+.68*(j+u(.08,.9))/load;at=max(3,min(26,round(f*26)));p=path[at]
  run=u(.18,.42);bias=(1. if j%2 else -1.)*u(.08,.46)
  drop=u(-.11,.29)-.27*f*f
  tip=p+d*run+normal*bias+Z*drop
  born=start+hold*(at/26)+u(4,14)
  arm=arc(p,tip,Z*u(.017,.076),12,normal*.019,u(.015,.038))
  which=addarc(arm,girth*u(.18,.34),born,16,b,num,at)
  phase=u(-.016,.016)
  for m in range(rng.randrange(5,9)):
   at2=rng.randrange(3,12);pt=arm[at2]
   delta=normal*u(-.207,.207)+d*u(-.019,.219)+Z*u(-.32,.23)
   if delta.length<.12:delta+=Z*.1
   bloom_twigs(pt,pt+delta,normal*u(-.058,.058)+Z*.044,b,which,at2,born+19+u(0,17),rng.randint(4,7),phase)
# Independent shoulders, different lengths, no radial replication.
for spec in [
 ('B03',3,(-2.83,.66,5.50),(-.12,-.23,.67),.034,149,73,15),
 ('B03',5,(-2.21,1.27,5.10),(.09,.16,.52),.022,174,59,10),
 ('B05',3,(-2.46,-.17,6.43),(-.17,.3,.59),.042,152,80,15),
 ('B05',6,(-1.66,-.81,6.81),(-.22,-.18,.43),.019,200,41,10),
 ('B01',5,(-1.70,-1.25,4.61),(-.04,.05,.14),.018,203,57,9),
 ('B04',3,(2.47,-.39,5.38),(.21,-.06,.58),.034,148,79,12),
 ('B02',4,(2.06,.27,4.62),(.20,.17,.48),.027,134,71,9),
 ('B06',4,(1.96,1.34,6.14),(.04,.03,.29),.026,191,57,12),
 ('B07',3,(2.01,.14,6.71),(.03,.04,.31),.032,188,61,12),
 ('B08',5,(-.83,-.43,7.18),(-.09,-.11,.40),.021,199,65,9),
 ('B04',5,(.57,-2.18,5.63),(-.25,-.04,.35),.019,186,61,8),
 ('B06',5,(-.43,2.24,6.38),(-.16,.03,.43),.022,177,61,8)
]:fan(*spec)
print('INFLORESCENCES',len(shoots),len(umbels),len(blades),flush=True)
# Absolute growth samples. The hidden length of every axis travels as one point at the growing tip.
# Every secondary starts after its supporting ring is in place.
roots=[j for j,v in enumerate(shoots)if v[5]<0]+[len(shoots)]
def makefan(a,b):
 vv=[];rr=[];clock=[];faces=[];labels=[];indices=[];vertex=0;cross=[];radii=[]
 for index in range(a,b):
  line,r,t,span,ref,parent,slot=shoots[index];sides_=10 if parent==-1 else (7 if r>.004 else 5)
  mark=vertex;ll=len(line)
  indices.append([index,mark,sides_,ll,parent,slot,round(t,4),round(span,4)])
  for j,c in enumerate(line):
   d=(line[min(j+1,ll-1)]-line[max(j-1,0)]).normalized()
   if not j:x=d.orthogonal().normalized()
   else:x=(x-d*x.dot(d)).normalized()
   y=d.cross(x);g=j/(ll-1)
   thick=r*((1-g)**.91*.92+.08)*(1.36 if j==0 else 1.)
   for k in range(sides_):
    cross.append(len(vv))
    vv.append(tuple(c));rr.append(tuple(thick*(cos(tau*k/sides_)*x+sin(tau*k/sides_)*y)))
    clock.append((t,span,g,ll-1))
    if j:
     nxt=vertex+(k+1)%sides_
     faces.append((vertex+k-sides_,nxt-sides_,nxt,vertex+k));labels.append(0 if parent<0 else 1)
   vertex+=sides_
  faces.extend([tuple(reversed(range(mark,mark+sides_))),tuple(range(vertex-sides_,vertex))]);labels.extend([int(parent>=0)]*2)
 v=np.asarray(vv,'f');offsets=np.asarray(rr,'f');t,d,g,l=np.asarray(clock,'f').T
 start=int(min(t))-2;end=int(max(t+d))+18;lo,endmin=shoots[a][4],shoots[a][0][0]
 o=mesh('Fan %02d | '%(roots.index(a)+1)+lo,v+offsets,faces,sides,[W['B03'].data.materials[0],D.materials['One-year wood | cinnamon']],labels)
 o['parent_id']=lo;o['axis_table']=json.dumps(indices)
 borders=np.zeros(len(v),'i');stride=np.zeros_like(borders)
 for _,start_ix,width,count,*other in indices:
  borders[start_ix:start_ix+width*count]=start_ix;stride[start_ix:start_ix+width*count]=width
 for frame in [start]+list(range(start+3,end,3))+[end]:
  power=(frame-t)/d;f=np.minimum(g,np.maximum(power,0))*l
  ix=np.minimum(f.astype('i'),l.astype('i')-1);j=borders+ix*stride
  c=v[j]+(v[j+stride]-v[j])*(f-ix)[:,None]
  strength=np.minimum(1.,np.maximum(0.,(power-g)*3.6));strength=strength*strength*(3.-2.*strength)
  pos=c+offsets*strength[:,None]
  key=o.shape_key_add(name=f'Growth {frame:03d}',from_mix=False);o.data.shape_keys.use_relative=False
  key.interpolation='KEY_LINEAR';assign(key,pos)
  o.data.shape_keys.eval_time=key.frame;o.data.shape_keys.keyframe_insert('eval_time',frame=frame)
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
for a,b in zip(roots,roots[1:]):makefan(a,b)
# Auxiliary sites share the original Geometry Nodes graphs and the source flower/leaf library.
def carrier(code,title,rows):
 ref=next(k for k in S.objects if k.name.startswith(code+' •'))
 dat=mesh(title,[q[0]for q in rows],[],sites,[])
 shape=dat.data
 for j,(name,typ) in enumerate(zip(['natural_roll','first_frame','size_m','organ_index','microclimate','salt','parent_index','last_frame','fan_axis'],['FLOAT_VECTOR','FLOAT','FLOAT','INT','FLOAT','FLOAT','INT','FLOAT','INT']),1):
  values=[v[j]for v in rows]
  if j==4 and code in ['02','05']:values=[n%(4 if code=='02'else 6)for n in values]
  att=shape.attributes.new(name,typ,'POINT')
  att.data.foreach_set('vector'if typ=='FLOAT_VECTOR'else 'value',np.array(values,'i'if typ=='INT'else 'f').ravel())
 dat.modifiers.new('Shared seasonal rhythm','NODES').node_group=ref.modifiers[0].node_group
for code,label,rows in [('02','Fan | dormant buds',umbels),('03','Fan | clustered flowers',umbels),('04','Fan | alternate blades',blades),('05','Fan | falling petals',umbels)]:carrier(code,label,rows)
# Give neighbouring organ sites a related response to a slower passing air current.
for ng in D.node_groups:
 if not ng.name.startswith('Yoshino •'):continue
 ns=ng.nodes;wire=ng.links.new
 flutter=next((n for n in ns if n.label=='Lagged blade flutter'),None)
 if not flutter:continue
 def node(typ,x,y,label):
  a=ns.new(typ);a.location=(flutter.location[0]+x,flutter.location[1]+y);a.label=label;return a
 time=next(n for n in ns if n.bl_idname=='GeometryNodeInputSceneTime').outputs['Frame']
 p=node('GeometryNodeInputPosition',-1850,760,'Tree coordinates')
 gust=node('ShaderNodeTexNoise',-1450,810,'Wave through the outer spurs');gust.noise_dimensions='4D';gust.inputs['Scale'].default_value=.71;gust.inputs['Detail'].default_value=1.28
 beat=node('ShaderNodeMath',-1760,650,'Slow gust');beat.operation='MULTIPLY';beat.inputs[1].default_value=.033
 wire(time,beat.inputs[0]);wire(beat.outputs[0],gust.inputs['W']);wire(p.outputs[0],gust.inputs['Vector'])
 ctr=node('ShaderNodeVectorMath',-1060,790,'Centre local motion');ctr.operation='SUBTRACT';ctr.inputs[1].default_value=(.5,.5,.5)
 wire(gust.outputs['Color'],ctr.inputs[0])
 mag=node('ShaderNodeVectorMath',-800,770,'Heel stays rooted');mag.operation='MULTIPLY'
 mag.inputs[1].default_value=(.42,.24,.16)if 'Leaf' in ng.name or 'foliage' in ng.name else (.16,.18,.09)
 wire(ctr.outputs[0],mag.inputs[0])
 add=node('ShaderNodeVectorMath',-340,820,'Fine flutter plus local gust');add.operation='ADD'
 wire(flutter.inputs[1].links[0].from_socket,add.inputs[0]);wire(mag.outputs[0],add.inputs[1]);wire(add.outputs[0],flutter.inputs[1])
# Six surface roots rise out of the existing flare. Their buried heads stay inside
# the original shaft; the visible cambium broadens continuously with the old stem.
rootset=col('08 | Root collar')
rrng=random.Random(821)
for j,ang in enumerate([.21,1.27,2.24,3.31,4.31,5.37]):
 reach=rrng.uniform(.44,.78);h=rrng.uniform(.21,.41);side=rrng.uniform(-.15,.15)
 vec=V((cos(ang),sin(ang),0));perp=Z.cross(vec)
 line=[vec*x+Z*z+perp*m for x,z,m in [(.07,h,.0),(.119,h*.74,.0),(.157,h*.51,.009),(.186,.093,.017),(.253,.044,.02),(.34,.022,side*.3),(reach*.82,.013,side*.88),(reach,-.045,side)]]
 radius=[.041,.056,.06,.072,.067,.042,.025,.008]
 ve=[];faces=[]
 for k,(p,r) in enumerate(zip(line,radius)):
  tangent=(line[min(k+1,7)]-line[max(k-1,0)]).normalized()
  left=(perp-perp.dot(tangent)*tangent).normalized();axis=tangent.cross(left)
  for g in range(8):
   a=tau*g/8
   ve.append(p+r*(cos(a)*left+sin(a)*axis*(.85 if k>4 else 1.06)))
   if k:
    q=8*k+g;next_=8*k+(g+1)%8;faces.append((q-8,next_-8,next_,q))
 faces.extend([tuple(reversed(range(8))),tuple(range(56,64))])
 o=mesh('Collar tongue %02d'%j,ve,faces,rootset,[W['TRUNK'].data.materials[0]])
 o.shape_key_add(name='Foundation',from_mix=False)
 key=o.shape_key_add(name='Collar growth',from_mix=False)
 assign(o.data.shape_keys.key_blocks[0],[V((.0,.0,.072))for v in ve])
 for f,amount in [(1,0.),(32,.075),(65,.37),(121,.625),(240,.91),(348,1.)]:
  key.value=amount;key.keyframe_insert('value',frame=f)
 sm=o.modifiers.new('Rounded root grain','SUBSURF');sm.levels=1;sm.render_levels=2

# The same wood from two distances. Neutral lens lock for all full-body stills.
cam=S.camera
wide=cam.copy();wide.data=cam.data.copy();wide.name='Yoshino | whole specimen';cam.users_collection[0].objects.link(wide)
wide.location-=R*.415;wide.data.ortho_scale=9.52;wide.data.sensor_fit='VERTICAL'
track=D.objects['Follow the young crown']
track.name='Yoshino | growing leader';track.data.animation_data_clear();track.animation_data_clear()
axis=V((18*sin(rad(41)),-18*cos(rad(41)),1.88))
for f,centre,zoom,pan in [(1,.35,1.18,.0),(13,.87,2.6,0),(25,1.36,3.91,.02),(37,2.09,5.57,.07),(49,2.66,7.15,.09),(61,3.19,8.41,.12),(73,3.42,8.98,.13),(111,3.64,9.16,.15),(145,3.82,9.47,.14),(238,3.88,9.52,-.195),(373,3.88,9.52,-.203)]:
 track.location=axis+Z*centre+R*pan;track.data.ortho_scale=zoom;track.keyframe_insert('location',frame=f);track.data.keyframe_insert('ortho_scale',frame=f)
for o in (track,track.data):
 for c in o.animation_data.action.fcurves:
  for k in c.keyframe_points:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
def profile(x,y):
 cam=wide.copy();cam.data=wide.data.copy();wide.users_collection[0].objects.link(cam);cam.name=f'Profile | {x} × {y}'
 angle=rad(66);tilt=rad(16);right=V((cos(angle),sin(angle),0));forward=right.cross(Z);up=-forward*sin(tilt)+Z*cos(tilt);back=forward*cos(tilt)+Z*sin(tilt)
 h=6.64;w=h*x/y;offset=1.023*w/6.24-.022
 cam.location=back*18-right*(.366*w)+up*(h/2-offset);cam.rotation_euler=(-back).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=h;cam['view_width']=x;cam['view_height']=y;cam['ground_scale']=w/6.24;cam['yaw_deg']=66
 return cam
for x,y in [(360,640),(390,844),(430,932)]:profile(x,y)
cam.name='Earlier | narrow portrait'
S.camera=wide;S.render.resolution_x=1080;S.render.resolution_y=1296;S.render.resolution_percentage=100;S.render.filepath='//Render/Yoshino-';S.cycles.samples=32
S.name='Yoshino | Under the eaves';S['archive_revision']='48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad';S['continued_from']=hashlib.sha256(src.read_bytes()).hexdigest()
S['new_umbel_stations']=len(umbels);S['new_blade_stations']=len(blades);S['new_axes']=len(shoots)
S['shot_guide']='Whole tree • 1080 × 1296. Growing leader • 360 × 432. Profile • set the matching portrait size and hide the studio ground.'
S['notes']='Profile cameras intentionally crop the crown to the top and right. Scene 01 wood stays unchanged. New lateral growth is grouped by main scaffold in 06; 07 shares the original season graphs.'
doc=D.texts['READ ME • Yoshino'];text=doc.as_string();doc.clear();doc.write('YOSHINO / UNDER THE EAVES\n'+S['shot_guide']+'\n'+S['notes']+'\n\nThe notes below document the two earlier versions, including their older cameras and counts.\n\n'+text)
S.frame_set(440);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
