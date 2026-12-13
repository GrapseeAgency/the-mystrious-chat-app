"""Yoshino / Late Light. Apply to the studio or portrait First Branches master, never to itself.
Blender 4.3.2 --disable-autoexec -P Source/spring.py -- NewName.blend
All new motion, shading, fruit, and optics remain in native Blender curves/meshes/nodes.
"""
from pathlib import Path
import sys,math,bpy,hashlib
import numpy as np
from math import sin,cos,pi,radians,exp
from mathutils import Vector as V
D=bpy.data; S=bpy.context.scene
src=Path(D.filepath).resolve()
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
sha=hashlib.sha256(src.read_bytes()).hexdigest()
assert src!=dest and dest.suffix=='.blend' and sha in (
 '70028959501e7109cd0474b94b11759da742dc2a41786fe055ca366b582455ef',
 '06aefcaa22fa25a6d933b529acb07b85d8cb51c6468599f0c42a0483afd45793')
profile=S.camera.name.startswith('Profile')
assert len(D.collections['01 Woody organs'].objects)==1503 and S['nurse_axes']==94
S['previous_hash']=sha
S['main_base']='13fe43e468a02f878b3b6c1e486ab0d1660fdeb8'
S['revision']='Late Light | from first branches to fruit set'
S.name='Late Light / '+('Portrait' if profile else 'Yoshino')
rad=radians(41);right=V((cos(rad),sin(rad),0));up=V((0,0,1));front=right.cross(up)
def clamp(u):return min(1.,max(0.,u))
def smooth(x):
 t=clamp(x);return t*t*(3.-2.*t)
def setf(node,tag,val,f):
 setattr(node,tag,val);node.keyframe_insert(tag,frame=f)
def xyz(seq):
 v=np.empty(len(seq)*3,'f');seq.foreach_get('co',v);return v.reshape(-1,3).astype('d')
def write(k,v):k.data.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
cycles=[(-38,104),(67,104),(172,104),(277,107),(385,240),(626,240)]
def times(series):
 for start,length in cycles:
  for t,value in series:yield start+length*t,value
def pulse(f,c,w):return exp(-((f-c)/w)**2)
def clipcurves(id):
 if not id.animation_data or not id.animation_data.action:return
 for curve in id.animation_data.action.fcurves:
  for pt in curve.keyframe_points:
   if pt.interpolation=='BEZIER':pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
# Four extra controls in the same lattice. All surfaces and petioles share this continuous
# deformation, including dormant or growing axes. Preserve the original wood keys as-is.
rig=D.objects['Wind | prevailing breeze and crown habit']
base=rig.data.shape_keys.key_blocks[0]
grid=xyz(base.data)
p=grid*np.array(rig.scale)+np.array(rig.location)
x,y,z=(p@np.array(v)for v in [right,front,up]);a=np.hypot(x,y)
def ramp(v,b,w):
 t=np.clip((v-b)/w,0,1);return t*t*(3.-2.*t)
def bend(title,dx,dy,dz,weight,curve=None):
 k=rig.shape_key_add(name=title,from_mix=False)
 xyz1=np.stack([dx*weight,dy*weight,dz*weight],axis=1)@np.array([right[:],front[:],up[:]])
 write(k,grid+xyz1/np.array(rig.scale));k.slider_min=-1.;k.slider_max=1.
 if curve is None:k.value=1.
 else:
  for f in [*range(1,760,3),760]:setf(k,'value',curve(f),f)
branch=ramp(z,2.95,1.79)*(.13+.87*ramp(a,.22,1.44))
# Elastic spreading is weaker on the leeward side. The lower scaffold is still lifted
# over the portrait tabs; the distal portions of the sprays curl up separately.
bend('07 | Light gaps between boughs',
 .14*np.sin(1.9*z+1.15*x+2.2*y)+.148*np.cos(2.6*y+2.28*z-1.96*x)-.027*x,
 .113*np.cos(2.2*x+z-1.93*y)+.127*np.sin(x*3.1-z),
 .295*np.sin(2.25*y+1.98*x-.98*z)+.218*np.cos(2.46*z-1.65*x-1.18*y)
 +.22*np.sin(2.81*x+2.75*z-2.3*y)+.152*ramp(a,2.6,.84)+.105*ramp(y,.3,.79),branch)
# The immature upper shoot is much more flexible than the lignified leader, tied to its age.
bend('08 | A yielding young leader',
 .035*z+.008*np.sin(3*z),.013*z,-.004*z,
 ramp(z,.05,1.17),lambda f:(1-smooth((f-70)/182))*(.61*sin(f*.212)+.19*sin(f*.079+.8)+.08*cos(f*.393)))
breeze=lambda f: .12+.15*(.5+.5*cos(f*.041))+.68*(pulse(f,456,20)+pulse(f,573,25)+pulse(f,703,20)+pulse(f,322,13))
bend('09 | Crosswind from the lawn',
 .105+.073*np.sin(z*2.21-x+y),.062*np.cos(z*1.2+y),
 -.034*x+.061*np.sin(y+z*.76),branch,
 lambda f:breeze(f)*(.66*sin(f*.24)+.32*sin(f*.118+.8)))
bend('10 | Return of the hanging sprays',
 .059*np.sin(2.56*x+.66*z+y*.72),.067*np.cos(1.93*x-2*y),.091*np.cos(2.3*x+y+z),branch,
 lambda f:breeze(f-6.3)*(.72*sin(f*.218+2.1)+.27*cos(f*.135)))
clipcurves(rig.data.shape_keys)
rig['Late Light']='07: Uneven light and lateral growth. 08: weak leader before secondary thickening. 09–10: delayed travel of a crosswind over outer branches.'
# Use the actual curled cherry leaf surface, including its petiole and midrib. The
# radius around the midrib is preserved when tips twist; the foot remains exactly still.
for i,ob in enumerate(D.collections['D | Serrate blades with petiole'].objects):
 key=ob.data.shape_keys;v=xyz(key.key_blocks[0].data);u,v0,h=v.T
 t=np.clip((h-.016)/(h.max()-.016),0,1)
 def twist(title,amount,curl):
  b=ob.shape_key_add(name=title,from_mix=False);b.slider_min=-1.
  a=t**1.54*amount;v1=u*np.cos(a)-v0*np.sin(a);v2=u*np.sin(a)+v0*np.cos(a)
  write(b,np.column_stack([v1,v2+t**2.31*curl,h-t**3*abs(curl)*.103]))
  return b
 gust=twist('Rib torsion | local wind',.363+.062*sin(i*2.34),.0085*cos(i*1.51))
 dry=twist('Tip reflex | aging',.39*sin(i*1.73),.019*sin(i*2.6+.9))
 for f in range(1,764,4):
  setf(gust,'value',(.44*sin(f*.222+i*2.69)+.26*sin(f*.414+i*1.67)+.26*cos(f*.114+i*1.74))*(.72+.31*breeze(f)),f)
 for f,value in times([(0,0),(.43,.04),(.56,.16),(.711,.29),(.85,.91),(.95,.82),(1.,0)]):
  setf(dry,'value',value,f)
 # Offset each template's unfurling by up to a few frames.
 for fc in key.animation_data.action.fcurves:
  if 'Unfurl' in fc.data_path:
   for pt in fc.keyframe_points:
    if pt.co.y<.01:pt.co.x+=1.94*sin(i*2.218)
   fc.update()
# A separate, reversible key peels petal margins back after a flower opens. Only
# free laminae move; attachment rows, centers, stamens and spurs are not re-sited.
for i,o in enumerate(D.collections['C | Pedicel and flower templates'].objects):
 ks=o.data.shape_keys;v=xyz(ks.key_blocks[0].data)
 k=o.shape_key_add(name='Reflex | petals before fall',from_mix=False)
 petals=[p for p in o.data.polygons if p.material_index==2]
 assert len(petals)%80==0
 for j,pol in enumerate(petals[::16]):
  idx=pol.vertices[0];root=v[idx+2].copy();tip=v[idx+21].copy()
  cross=np.cross(v[idx+4]-v[idx],tip-root);cross/=np.linalg.norm(cross)+1e-12
  for r in range(1,5):
   row=v[idx+r*5:idx+r*5+5]
   # Increase the natural asymmetry of individual petals near release.
   shift=.0019+.0012*cos(j*3.13+i)+.0007*sin(j*.441+1.93*i)
   row+=cross[None,:]*(r/4)**2*(shift+np.array([-.00053,-.00023,0,.00031,.00075])[:,None])
 write(k,v)
 for f,value in times([(0,0),(.14,0),(.235,.19),(.282,.73),(.337,1.),(.51,0),(1.,0)]):
  setf(k,'value',value,f)
 for fc in ks.animation_data.action.fcurves:
  if 'Basal opening' in fc.data_path:
   for pt in fc.keyframe_points:
    if pt.co.y<.01:pt.co.x+=2.88*sin(i*2.19)
   fc.update()
# A rose-coloured bud pales as it expands; the old throat remains conspicuous.
for i in range(4):
 ma=D.materials['Five petals | ivory '+str(i)]
 for node in ma.node_tree.nodes:
  if node.type!='VALTORGB' or node.label!='Blush throat to ivory':continue
  red,pale=node.color_ramp.elements
  old=V(pale.color[:3])
  white=old.lerp(V((.993,.926,.903)),.429)
  bud=old.lerp(V((.83,.257,.393)),.65)
  for f,t in times([(0,0),(.103,.02),(.149,.21),(.217,.88),(.238,.97),(.295,.71),(.341,.57),(.53,.48),(1.,0)]):
   c=bud.lerp(white,t)
   setf(pale,'color',(*c,1),f)
   setf(red,'color',(.646,.065+.07*t,.129+.066*t,1),f)
 ma.node_tree.nodes['Mix Shader'].inputs[0].default_value=.321
for i in range(10):
 ma=D.materials['Yoshino | leaf flush %02d'%i];ns=ma.node_tree.nodes
 ns['Mix Shader'].inputs[0].default_value=.235+.052*cos(1.54*i)
 ns['Principled BSDF'].inputs['Roughness'].default_value=.402+.049*sin(i*3.35)
# Calendar through each small crop. No new separate tree, fruit bearing sites are a
# sparse subset of the SAME flower carriers downstream of their branch deformation.
def fruiting():
 parent=D.collections['90 | Editable organ library • unhide to edit']
 lib=D.collections.new('F | Early summer drupes');parent.children.link(lib)
 stem=D.materials['Cherry | pedicel']
 skin=D.materials.new('Yoshino | drupes mature to near black');skin.use_nodes=True
 spec=skin.node_tree.nodes['Principled BSDF'];spec.inputs['Roughness'].default_value=.29
 for f,c in times([(0,(.081,.153,.014)),(.345,(.126,.199,.027)),(.427,(.211,.094,.014)),(.48,(.163,.012,.019)),(.525,(.038,.005,.013)),(.571,(.012,.004,.008)),(.94,(.012,.004,.008)),(1,(.081,.153,.014))]):
  setf(spec.inputs[0],'default_value',(*c,1.),f)
 def ring(z,x,y,r,count):
  a=len(verts)
  for j in range(count):
   ang=2*pi*j/count;verts.append((x+r*cos(ang),y+r*sin(ang),z))
  return a
 def bands(a,b,n,m):
  for j in range(n):
   faces.append((a+j,b+j,b+(j+1)%n,a+(j+1)%n));mat.append(m)
 for i in range(5):
  verts=[];faces=[];mat=[]
  for j in range([1,2,1,2,3][i]):
   angle=i*1.29+2*pi*j/3;dx=(.0094+.0023*sin(2*i+j))*cos(angle);dy=.0094*sin(angle)
   z=-.030-.006*cos(j*2.32+i*.71)
   for l in range(5):
    t=l/4;a=ring(t*z,dx*(t**.722),dy*t,.00061-.00026*t,6)
    if l:bands(a-6,a,6,0)
   r=.00594+.00062*sin(2.12*j+1.2*i)
   for l in range(9):
    ang=pi*l/8;a=ring(z+r*(cos(ang)*1.04-.91),dx,dy,r*(.984+.041*sin(ang))*max(.031,sin(ang)),11)
    if l:bands(a-11,a,11,1)
    if l in (0,8):
     idx=list(range(a,a+11));faces.append(idx if l==0 else idx[::-1]);mat.append(1)
  mesh=D.meshes.new('Drupe sprig %d'%i);mesh.from_pydata(verts,[],faces)
  mesh.materials.append(stem);mesh.materials.append(skin)
  mesh.polygons.foreach_set('material_index',np.array(mat,'i'));mesh.polygons.foreach_set('use_smooth',np.ones(len(mat),'?'));mesh.update()
  ob=D.objects.new('Drupe %02d | %d cherries'%(i,[1,2,1,2,3][i]),mesh);lib.objects.link(ob)
 group=next(g for g in D.node_groups if g.name.startswith('Yoshino • 03'))
 ns=group.nodes;wire=group.links.new
 def add(typ,tag,x,y):
  q=ns.new(typ);q.label=tag;q.location=(x*215-2200,y*210-3200);return q
 def link(n,port,value):
  if hasattr(value,'node'):wire(value,n.inputs[port])
  else:n.inputs[port].default_value=value
 def op(a,code,b,tag,x,y):
  n=add('ShaderNodeMath',tag,x,y);n.operation=code;link(n,0,a);link(n,1,b);return n.outputs[0]
 def ran(a,lo,hi,v0,v1,tag,x,y):
  n=add('ShaderNodeMapRange',tag,x,y);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for j,v in enumerate((a,lo,hi,v0,v1)):link(n,j,v)
  return n.outputs[0]
 light=ns['Math.001'].outputs[0];salt=ns['Named Attribute.003'].outputs['Attribute']
 part=op(op(salt,'MULTIPLY',183.423,'Seed set',0,0),'FRACT',0,'Open pollination',1,0)
 keep=op(part,'LESS_THAN',.069,'A minority of corymbs set fruit',2,0)
 ripe=op(ran(light,.297,.416,0,1,'Set after petals fade',2,-1.2),'MULTIPLY',ran(light,.547,.632,1,0,'Dispersal',2,-3.2),'Fruit window',3.17,-1.2)
 r=op(op(ripe,'MULTIPLY',ns['Math.002'].outputs[0],'Only on existing wood',4.3,-1.2),'MULTIPLY',keep,'Small crop',5.43,-1.2)
 r=op(r,'MULTIPLY',ran(ns['Scene Time'].outputs['Frame'],289,311,0,1,'Established crown only',4.3,-3),'Established tree',6.61,-1)
 inst=add('GeometryNodeInstanceOnPoints','Pendulous fruit from real flower sites',9.14,1.5)
 libn=add('GeometryNodeCollectionInfo','Stemmed dark cherry',7.98,2.)
 libn.inputs['Collection'].default_value=lib
 for arg in ('Separate Children','Reset Children'):libn.inputs[arg].default_value=True
 link(inst,'Points',ns['Group Input'].outputs[0]);link(inst,'Pick Instance',True);link(inst,'Instance',libn.outputs[0]);link(inst,'Scale',r)
 link(inst,'Selection',op(r,'GREATER_THAN',.001,'Visible fruit',7.93,0))
 link(inst,'Instance Index',ns['Named Attribute.005'].outputs['Attribute'])
 rot=add('ShaderNodeCombineXYZ','Pendulum at pedicel',7.9,-1)
 for k,val in enumerate([op(ns['Math.008'].outputs[0],'MULTIPLY',.097,'Deflection',6.5,-2.1),op(ns['Math.008'].outputs[0],'MULTIPLY',.056,'Transverse sway',6.5,-3),op(salt,'MULTIPLY',141.35,'In-plane angle',6.5,-4)]):link(rot,k,val)
 link(inst,'Rotation',rot.outputs[0])
 out=ns['Group Output'];final=ns.new('GeometryNodeJoinGeometry');final.label='From spring to summer';final.location=(out.location.x,out.location.y);out.location.x+=265
 wire(out.inputs[0].links[0].from_socket,final.inputs[0]);wire(inst.outputs[0],final.inputs[0]);wire(final.outputs[0],out.inputs[0])
fruiting()
# Moving shade on the studio cyclorama. The pattern is anchored in physical space; it
# contains no image planes, composited sky, imported textures or camera billboards.
if not profile:
 ma=D.objects['Neutral matte ground'].active_material
 nt=ma.node_tree;ns=nt.nodes;wire=nt.links.new
 def nd(k,title,x,y):
  a=ns.new(k);a.location=(-4300+240*x,8550+360*y);a.label=title;return a
 def conn(node,port,v):
  if hasattr(v,'node'):wire(v,node.inputs[port])
  else:node.inputs[port].default_value=v
 def mix(f,a,b,x,y,name,mode='MIX'):
  q=nd('ShaderNodeMixRGB',name,x,y);q.blend_type=mode
  for i,v in enumerate([f,a,b]):conn(q,i,v)
  return q.outputs[0]
 def ramp1(inp,stops,x,y,name):
  n=nd('ShaderNodeValToRGB',name,x,y);conn(n,0,inp);rr=n.color_ramp;rr.interpolation='EASE'
  for j,(a,c)in enumerate(stops):
   e=rr.elements[j]if j<2 else rr.elements.new(a);e.position=a;e.color=(*c,1)
  return n
 def noise(v,scale,depth,x,y,name):
  n=nd('ShaderNodeTexNoise',name,x,y);n.noise_dimensions='3D';conn(n,'Vector',v)
  conn(n,'Scale',scale);conn(n,'Detail',depth);conn(n,'Roughness',.535)
  return n.outputs['Fac']
 def scalar(q,idx):
  n=nd('ShaderNodeSeparateXYZ','Distant space',1.8,5);wire(q,n.inputs[0]);return n.outputs[idx]
 q=ns['Vector Rotate'].outputs[0]
 coord=nd('ShaderNodeVectorMath','Atmospheric perspective',0,1);coord.operation='MULTIPLY';conn(coord,0,q);conn(coord,1,(.86,.064,.81))
 coords=coord.outputs[0]
 a=noise(coords,.238,2,1.6,2,'Woodland ridges');b=noise(coords,.818,1.75,1.6,1,'Woodland glades')
 c=noise(coords,3.3,1.04,1.6,0,'Small sky gaps')
 d=mix(.38,a,b,3,1,'Clumps of shade');combined=mix(.133,d,c,4.4,1,'Broken light')
 opening=nd('ShaderNodeTexVoronoi','Defocused flecks',1.6,-2);opening.feature='F1';conn(opening,0,coords);conn(opening,'Scale',5.89)
 gleam=ramp1(opening.outputs[0],[(.17,(.707,)*3),(.405,(.01,)*3)],3,-2,'Soft roll-off')
 breaklight=mix(.036,combined,gleam.outputs[0],5.9,1,'Sun gaps')
 light=ramp1(breaklight,[(.312,(.012,.026,.021)),(.411,(.023,.052,.041)),(.489,(.059,.088,.057)),(.579,(.166,.203,.121)),(.705,(.507,.509,.256))],7.3,1,'Trees beyond the clearing')
 air=nd('ShaderNodeMapRange','Increasing haze with distance',5,3);air.interpolation_type='SMOOTHSTEP'
 for i,v in enumerate((ns['Vector Math.002'].outputs['Value'],14.,92.,.051,.71)):conn(air,i,v)
 horizon=mix(air.outputs[0],light.outputs[0],(.092,.185,.196,1.),8.8,1,'Layer of atmosphere')
 # Tree canopy and distant clearance are illuminated by the same passing seasons.
 temp=nd('ShaderNodeRGB','Season in the meadow',8.8,-1)
 for f,s in times([(0,(.821,.84,1.12)),(.188,(1.,1.,.94)),(.38,(1.04,1.03,.91)),(.62,(.813,.98,.91)),(.82,(1.27,.916,.66)),(.96,(.80,.878,1.14)),(1,(.821,.84,1.12))]):
  setf(temp.outputs[0],'default_value',(*s,1.),f)
 tint=mix(.88,horizon,temp.outputs[0],10.3,1,'Light in motion','MULTIPLY')
 wire(tint,ns['Principled BSDF'].inputs['Emission Color'])
 S.world.color=(.309,.373,.438);S.view_settings.exposure=.505
 b=D.objects['West sun'];b.data.angle=.142
 b.location=-right*5.69-front*4.25+up*7.61;b.rotation_euler=(up*1.68-b.location).to_track_quat('-Z','Y').to_euler()
 for f,c in times([(0,(3.31,.898,.925,1)),(.17,(5.69,1,.86,.706)),(.28,(5.84,1,.908,.766)),(.48,(5.74,1,.945,.89)),(.66,(5.01,1,.918,.842)),(.83,(4.78,1,.804,.586)),(.95,(3.66,.912,.921,1)),(1,(3.31,.898,.925,1))]):
  setf(b.data,'energy',c[0],f);setf(b.data,'color',c[1:],f)
 D.objects['Broad side daylight'].data.energy=568
 D.objects['Fine translucent rim'].data.energy=712
 # Animate tone in the studio meadow only; the portrait Verge stays untouched.
 for i in range(6):
  q=D.materials['Moss | %d'%i].node_tree;ns=q.nodes
  o=ns['Principled BSDF'];old=o.inputs[0].links[0].from_socket;a=ns.new('ShaderNodeMixRGB');a.blend_type='MULTIPLY';a.label='Dormancy of sward'
  a.location=(o.location.x-230,o.location.y-500);q.links.new(old,a.inputs[1]);q.links.new(a.outputs[0],o.inputs[0]);a.inputs[0].default_value=.81
  for f,c in times([(0,(1.44,.954,.894)),(.186,(1.,1.021,.808)),(.44,(.807,1.102,.84)),(.62,(.924,1.03,.79)),(.807,(1.3,.909,.68)),(.953,(1.54,.917,.799)),(1.,(1.44,.954,.894))]):
   setf(a.inputs[2],'default_value',(*c,1),f)
# New editable crown anatomy. Elongate the lighter pores of the established cherry trunk.
o=D.objects['TRUNK'];ma=o.active_material
nt=ma.node_tree;ns=nt.nodes;wire=nt.links.new
bs=ns['Principled BSDF'];inp=bs.inputs[0];old=inp.links[0].from_socket
def bark(typ,title,x,y):
 n=ns.new(typ);n.label=title;n.location=(bs.location.x-1900+230*x,bs.location.y-3450+y*425);return n
p=bark('ShaderNodeTexCoord','Surface tissue',0,0)
uv=bark('ShaderNodeVectorMath','Lateral pores',1,0);uv.operation='MULTIPLY';uv.inputs[1].default_value=(16.,16.,201.)
wire(p.outputs['Object'],uv.inputs[0])
noise=bark('ShaderNodeTexNoise','Stretched fissures',2,0);wire(uv.outputs[0],noise.inputs[0]);noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=2.
cr=bark('ShaderNodeValToRGB','Raised ledges and narrow slits',3,0);wire(noise.outputs[0],cr.inputs[0]);rr=cr.color_ramp
rr.elements[0].position=.602;rr.elements[0].color=(0,0,0,1);rr.elements[1].position=.683;rr.elements[1].color=(.52,.52,.52,1)
e=rr.elements.new(.724);e.color=(.012,.012,.012,1)
m=bark('ShaderNodeMixRGB','Pale lenticels',5,0);wire(cr.outputs[0],m.inputs[0]);wire(old,m.inputs[1]);m.inputs[2].default_value=(.237,.15,.089,1);wire(m.outputs[0],inp)
bump=bark('ShaderNodeBump','Torn periderm',5,-1);bump.inputs['Distance'].default_value=.00091;bump.inputs['Strength'].default_value=.34;wire(cr.outputs[0],bump.inputs['Height'])
wire(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal']);wire(bump.outputs[0],bs.inputs['Normal'])
# The maternal cap of each cluster and the first rings of its stalks coincide in the
# original mesh. Subdivision otherwise pulls each tip off the common plane. Preserve
# circular smoothing, crease the rims and seat the branching ends inside the hub.
for ob in D.collections['C | Pedicel and flower templates'].objects:
 m=ob.data
 caps=[list(q.vertices[:]) for q in m.polygons if q.material_index==0 and len(q.vertices)==5]
 assert len(caps)==2+2*int(ob.name.split('|')[1].split()[0])
 crease=m.attributes.get('crease_edge') or m.attributes.new('crease_edge','FLOAT','EDGE')
 marked={tuple(sorted((a,b)))for face in caps for a,b in zip(face,face[1:]+face[:1])}
 hard=np.array([1. if tuple(sorted(e.vertices[:]))in marked else 0. for e in m.edges],'f')
 assert hard.sum()==len(caps)*5
 crease.data.foreach_set('value',hard)
 for key in m.shape_keys.key_blocks:
  a=xyz(key.data);hub=a[caps[1]].mean(0)
  for j,c in enumerate(caps):
   center=a[c].mean(0)
   if j==0:continue
   if j==1:
    delta=hub-a[caps[0]].mean(0)
    a[c]=hub+(a[c]-hub)*1.153+delta*(.00031/max(1e-8,np.linalg.norm(delta)))
   elif j%2==0:
    delta=a[caps[j+1]].mean(0)-center
    a[c]=hub+(a[c]-center)*1.081-delta*(.00039/max(1e-8,np.linalg.norm(delta)))
  write(key,a)
 m.vertices.foreach_set('co',xyz(m.shape_keys.key_blocks[0].data).astype('f').ravel());m.update()
S['pedicel_hubs']='Active • small support rings reseated inside primary cap before subdivision'

# Late wood and one-year twigs have a finer texture than the established trunk.
# The existing smooth petiole and template topology are still used by every site.
nt=D.materials['One-year wood | cinnamon'].node_tree;ns=nt.nodes;wire=nt.links.new
bs=ns['Principled BSDF']
p=bark('ShaderNodeTexCoord','Tissue in object space',0,8)
n=bark('ShaderNodeTexNoise','Cinnamon cork',1,8)
wire(p.outputs['Object'],n.inputs[0]);n.inputs['Scale'].default_value=98.;n.inputs['Detail'].default_value=3.85
cr=bark('ShaderNodeValToRGB','Sun and sheltered twig surfaces',2.2,8)
wire(n.outputs[0],cr.inputs[0]);r=cr.color_ramp
for j,(a,c)in enumerate([(.199,(.032,.013,.009)),(.522,(.082,.032,.017)),(.69,(.142,.072,.034)),(.726,(.268,.173,.102)),(.839,(.126,.052,.024))]):
 e=r.elements[j]if j<2 else r.elements.new(a)
 e.position=a;e.color=(*c,1)
wire(cr.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.58
b=bark('ShaderNodeBump','Thin cork',3.7,7);b.inputs['Distance'].default_value=.00036;b.inputs['Strength'].default_value=.28
wire(n.outputs[0],b.inputs['Height']);wire(b.outputs[0],bs.inputs['Normal'])
for i in range(10):
 nt=D.materials['Yoshino | leaf flush %02d'%i].node_tree;ns=nt.nodes;wire=nt.links.new
 bs=ns['Principled BSDF'];bn=ns['Bump']
 # Additional, much finer cross-veins between the strongly marked secondary veins.
 ns['Math.010'].inputs[1].default_value=.167
 co=ns['Attribute'].outputs['Vector']
 nc=bark('ShaderNodeTexVoronoi','Veinlets',1.2,5.3);nc.feature='DISTANCE_TO_EDGE';wire(co,nc.inputs['Vector']);nc.inputs['Scale'].default_value=23.5+sin(i*.62)
 mi=bark('ShaderNodeMapRange','Fine white veinlets',2.5,5.3);mi.interpolation_type='SMOOTHSTEP';mi.clamp=True
 wire(nc.outputs[0],mi.inputs[0]);mi.inputs[1].default_value=.005;mi.inputs[2].default_value=.064;mi.inputs[3].default_value=.044;mi.inputs[4].default_value=.0
 grain=ns['Noise Texture.001'];grain.inputs['Detail'].default_value=4.3
 for j,q in enumerate([bs,ns['Translucent BSDF']]):
  curr=q.inputs[0].links[0].from_socket
  m=bark('ShaderNodeMixRGB','Backlit veins',4.6,5.3-j)
  wire(mi.outputs[0],m.inputs[0]);wire(curr,m.inputs[1]);m.inputs[2].default_value=(.267,.286,.058,1);wire(m.outputs[0],q.inputs[0])
 # A little pigment variation in the lamina away from the midrib.
 for tag in ('Mix (Legacy).001','Mix (Legacy).003'):ns[tag].inputs[0].default_value=.393
 add=bark('ShaderNodeMath','Secondary relief',4.6,3.4);add.operation='ADD'
 wire(mi.outputs[0],add.inputs[0]);wire(bn.inputs['Height'].links[0].from_socket,add.inputs[1]);wire(add.outputs[0],bn.inputs['Height'])
# The lenses track actual moving sockets on the right-hand sprays. No close-up tree
# or substitute foliage is created. The fruit lens looks back up under the limb.
if not profile:
 def lens(name,index,tilt,side,target,focus):
  d=D.cameras.new(name);o=D.objects.new(name,d);D.collections['81 | Studio daylight and cameras'].objects.link(o)
  d.lens=135.;d.dof.use_dof=True;d.dof.aperture_fstop=18.5;d.dof.aperture_blades=8;d.dof.focus_distance=focus;d.clip_start=.012
  off=(front+up*tilt+right*side).normalized()
  o.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler()
  o['focus_station']=index
  return o,off*.673+target
 lenses=[lens('Yoshino | ivory and rose',2369,.116,0.,up*.005,.654),lens('Yoshino | under the fruit',2369,.132,-.015,-up*.032,.676),lens('Yoshino | outer spray',2715,.118,0.,-up*.003,.649)]
 branch=D.objects['Fan | clustered flowers'];md=branch.modifiers[-1]
 md.show_viewport=False
 for frame in sorted(set([*range(385,761,6),408,416,420,432,440,452,462,477,480,492,508,514,521,540,566,575,580,590,625,681,760])):
  S.frame_set(frame)
  g=bpy.context.evaluated_depsgraph_get()
  verts=branch.evaluated_get(g).data.vertices
  assert len(verts)==4486
  for o,v in lenses:
   center=verts[o['focus_station']].co.copy();setf(o,'location',center+v,frame)
 md.show_viewport=True
 for o,v in lenses:
  clipcurves(o);o['Guide']='135 mm detail camera, socket tracking for 385–760, 4:3 landscape.'

for f,label in [(420,'Cups rising'),(446,'Petals open back'),(480,'Early fruit set'),(514,'Summer drupes'),(573,'Passing front'),(701,'Returning blossom rain')]:
 S.timeline_markers.new(label,frame=f)
S['field_guide']='Inherited tree, 07–10 new poses in lattice 09. Tree age in 01 and 10. Look for dynamic curling and rib torsion under library D, reflex key in C; summer crops via F and 03 (clusters).'
S.render.filepath='//Render/Yoshino-Late-Light-'
S.frame_set(440);bpy.context.view_layer.update()
oldtext=D.texts['READ ME • Yoshino'];prev=oldtext.as_string();oldtext.clear()
oldtext.write('LATE LIGHT / YOSHINO\nA direct continuation of First Branches.\n'+S['field_guide']+'\nLate Light is native Blender; the profile is still a mockup. Earlier versions follow.\n\n'+prev)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
print('SAVED',dest.name,flush=True)
