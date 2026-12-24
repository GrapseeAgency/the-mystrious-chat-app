"""Provisional Jacaranda cuspidifolia V2 additive dry-season living crown artist correction.
Opens the actual exact neutral V1 scene; it does not identify the photo taxon, reset the scene or reconstruct an unrelated tree. Run only in an authorized native author slot.
"""
from pathlib import Path
import bpy, array, hashlib, json, random, sys, math
import numpy as np
from mathutils import Vector as V
from math import sin, cos, pi, exp
sys.path.insert(0,str(Path(__file__).resolve().parent))
import existing_jacaranda_axis_recipe as L
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
D=bpy.data;S=bpy.context.scene;P=Path(D.filepath)
OUT=Path(sys.argv[sys.argv.index('--')+1]);assert OUT.parent.is_dir()and not OUT.exists()and not OUT.with_suffix('.author.json').exists()
assert P.resolve()!=OUT.resolve()and sha(P)=='20df01f19937da3f24ee899e1fc1fb472fb65b0c14dc31c586d9d5c7a8d77189'
assert sha(P.with_suffix('.author.json'))=='7b84302f48d67bde2a4e713bfe05ed8ca85fd80610c46363c4c1894d9a14d69c'
assert sha(Path(__file__).with_name('existing_jacaranda_axis_recipe.py'))=='299ade3512f8feb4ea442fdfa70622acfec783b91bcda327a5cebd273f2834f5'
A=json.loads(P.with_suffix('.author.json').read_text());assert A['sha256']==sha(P)and A['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional' in A['status']
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24) and S.camera.name==A['full_profile_camera']
ENTRY=S.frame_current;W=2*pi;Z=V((0,0,1));O=V();rng=random.Random(719651)
F=A['physical_pose_frames'];assert F==L.wind
old=list(L.axes);axes={x.n:x for x in old};WIT=A['stable_axis_history'];assert len(old)==len(WIT)==593
prior_cameras=sorted(o.name for o in S.objects if o.type=='CAMERA')
def actual(n):
 o=D.objects.get(n);assert o is not None;return o
def coll(n):
 c=D.collections.new('Jacaranda V2 • '+n);S.collection.children.link(c);return c
CW=coll('living seated branchlets');CL=coll('real additional compound foliage');CF=coll('clustered violet tubular panicles')
CP=coll('fruit cohorts');CG=coll('seamless planted loam')
def set_coords(k,p):k.data.foreach_set('co',np.asarray(p,dtype='f4').reshape(-1))
# The pure reference recipe must agree with every prior native identity.
for ar,w in zip(old,WIT):
 assert ar.n==w['id']and (ar.par.n if ar.par else None)==w['parent']and abs(ar.t-w['parent_station'])<1.e-10
 assert (ar.point_quiet(1,1.)-V(w['wood_mature_axis_tip'])).length<2.e-6
 assert abs(2*ar.rad(0,1.)-w['mature_base_diameter_m'])<2.e-6
 o=actual(w['native_object']);assert int(o['Parent axis ID'])==(ar.par.n if ar.par else -1)
 assert o.data.shape_keys and not o.data.shape_keys.use_relative
 ar.O=o;ar.live=w['born']
def verify_anchor(w):
 o=actual(w['name']);act=o.animation_data.action;a=axes[w['axis']]
 for f in (30,175,380,534,738,822):
  p=V(tuple(act.fcurves.find('location',index=i).evaluate(f)for i in range(3)))
  assert (p-a.point(w['station'],L.age(f),f)).length<4.e-5
for w in A['leaf_anchor_witnesses'][::37]:verify_anchor(w)
for w in A['flower_anchor_witnesses'][::19]:verify_anchor(w)
# Radial cambium develops more slowly than axial elongation. The taper now
# follows the visible material extent of the living whip, not a mature
# ring station on latent collapsed geometry. Mature old centerlines stay.
def radius(ar,t,age):
 e=max(ar.e(age),.00002);q=L.cut((age-ar.b)/max(.001,1-ar.b));th=.014*e**.60+.065*e**1.20+.921*q**2.10
 p=min(1.,t/e); rr=ar.r*th*max(.039,1-.95*p**1.10)*(1+(.17 if ar.depth==0 else .05)*exp(-p*16))
 if t>e+1.e-6:rr*=.025
 return max(.000016,rr)
def oldrad(ar,t,age):return ar.rad(t,age)*(1 if t<=ar.e(age)+.06 else .032)
def frameof(k):
 if k.name=='Persistent topology • seed frame':return 1
 assert k.name.startswith('Native continuity | ');return int(k.name.rsplit(' ',1)[-1])
nkeys=0;center_max=0.
for ar in old:
 o=ar.O;N=13 if ar.depth<=2 else 9;K=11 if ar.depth<=1 else 7
 assert len(o.data.vertices)==N*K
 for i,k in enumerate(o.data.shape_keys.key_blocks):
  f=frameof(k);ag=L.age(f);v=np.empty(len(k.data)*3,dtype='f4');k.data.foreach_get('co',v);v=v.reshape(N,K,3).astype('f8')
  c=v.mean(axis=1,keepdims=True)
  rat=np.asarray([radius(ar,j/(N-1),ag)/oldrad(ar,j/(N-1),ag)for j in range(N)]).reshape(N,1,1)
  y=(c+(v-c)*rat).astype('f4');center_max=max(center_max,float(np.max(np.linalg.norm(y.astype('f8').mean(axis=1,keepdims=True)-c,axis=2))))
  set_coords(k,y)
  if i==0:o.data.vertices.foreach_set('co',y.reshape(-1))
  nkeys+=1
 o.data.update()
diameter_plan=[dict(frame=f,old_nominal_base_mm=2000*oldrad(old[0],0,L.age(f)),corrected_base_mm=2000*radius(old[0],0,L.age(f)))for f in (1,30,175,380,534,738,822)]
assert diameter_plan[1]['corrected_base_mm']<diameter_plan[1]['old_nominal_base_mm']*.25
# Living young tissue changes colour with cambial age; the mature bark noise
# and old base diameter return rather than imposing a green mature trunk.
oldb=D.materials['Thin pale gray-cinnamon bark and shallow scaling'];newb=oldb.copy();newb.name='Jacaranda V2 • green-grey live shoot to pale mature bark'
nt=newb.node_tree;nd=nt.nodes;li=nt.links;bs=nd.get('Principled BSDF')
socket=bs.inputs['Base Color'];basewire=socket.links[0].from_socket;li.remove(socket.links[0])
o=nd.new('ShaderNodeObjectInfo');se=nd.new('ShaderNodeSeparateColor');mix=nd.new('ShaderNodeMixRGB')
li.new(o.outputs['Color'],se.inputs[0]);li.new(se.outputs[0],mix.inputs[0]);mix.inputs[1].default_value=(.105,.165,.086,1);li.new(basewire,mix.inputs[2]);li.new(mix.outputs[0],socket)
for ar in old:
 o=ar.O
 if o.data.materials[0]!=oldb:continue
 o.data.materials[0]=newb
 for f in (1,48,108,175,245,315,380,451,840):
  v=L.ramp(L.age(f),.075,.44);o.color=(v,v,v,1);o.keyframe_insert('color',frame=f)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path=='color':
   for k in fc.keyframe_points:k.interpolation='LINEAR'
# Existing Jacaranda bipinnate morphology is the actual V1 material,
# with narrow long-acuminate leaflets and winged rachillae. No Albizia
# leaf-sleep shape keys: preserve the original non-shape-key foliage meshes.
LM=[]
for j in range(7):
 m=D.meshes['Native twice-divided compound leaf • %02d'%j];LM.append(m)
 assert m.shape_keys is None
 v=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 length=float(v[:,1].max());sy=min(1.16,.49/max(.001,length))if j>=2 else min(1.10,.26/max(.001,length))
 v[:,0]*=1.17 if j>=2 else 1.10;v[:,1]*=sy;m.vertices.foreach_set('co',v.reshape(-1));m.update()
# First genuine rooted true leaves unfold more visibly only after their
# already existing real node has emerged. No premature extra foliage.
young_count=0
for row in A['leaf_anchor_witnesses']:
 if row['axis']!=0 or row['first']>55:continue
 o=actual(row['name']);ar=axes[row['axis']]
 for i in range(3):
  fc=o.animation_data.action.fcurves.find('scale',index=i)
  for k in fc.keyframe_points:
   f=float(k.co.x)
   if row['first']+2<=f<=102 and ar.e(L.age(f))>=row['station']-.009:
    k.co.y=max(k.co.y,min(.95,.32+.55*L.ramp(f,row['first'],row['first']+20)))
  fc.update()
 young_count+=1
def obj(n,m,c):
 o=D.objects.new(n,m);c.objects.link(o);return o
def hide(o,dates):
 for f,v in dates:
  o.hide_render=not v;o.hide_viewport=not v;o.keyframe_insert('hide_render',frame=f);o.keyframe_insert('hide_viewport',frame=f)
 for c in o.animation_data.action.fcurves:
  if c.data_path.startswith('hide'):
   for k in c.keyframe_points:k.interpolation='CONSTANT'
def animate(o,rows):
 act=D.actions.new(o.name+' • rooted seasonal motion');o.animation_data_create();o.animation_data.action=act
 for path,col in [('location',1),('rotation_euler',2),('scale',3)]:
  for j in range(3):
   c=act.fcurves.new(path,index=j);c.keyframe_points.add(len(rows));vals=[]
   for row in rows:vals+=(float(row[0]),float(row[col]if col==3 else row[col][j]))
   c.keyframe_points.foreach_set('co',array.array('f',vals))
   for k in c.keyframe_points:k.interpolation='LINEAR'
   c.update()
 return act
def heading(a):return V((cos(a),sin(a),0))
extra=[]
for ar in old:
 if ar.root or ar.depth not in (3,4)or ar.b<.41 or ar.point_quiet(.90,1.).z<4.45:continue
 if not (ar.n%3==1 if ar.depth==4 else ar.n%2==1):continue
 t=min(.64+.24*rng.random(),.93*ar.e(1.));a=ar.a+(-1 if ar.n%2 else 1)*rng.uniform(.45,1.2)
 d=heading(a)*rng.uniform(.24,.47)+Z*rng.uniform(.10,.31)
 v=L.make(ar,t,d,min(.96,ar.b+rng.uniform(.055,.092)),rng.uniform(.10,.16),rng.uniform(.0024,.0056),.015)
 extra.append(v);axes[v.n]=v
assert 120<=len(extra)<=245
def tube(ar,f):
 a=L.age(f);N=9;K=7;p=ar.points(a,f,N);p[0]-=(p[1]-p[0]).normalized()*.32*radius(ar.par,ar.t,a)
 coords=[];faces=[]
 for i,v in enumerate(p):
  axis=p[min(N-1,i+1)]-p[max(0,i-1)]
  if axis.length<1.e-9:axis=Z
  axis=axis.normalized();x=(V((0,1,0))if abs(axis.z)>.86 else Z).cross(axis).normalized();y=axis.cross(x);r=radius(ar,i/(N-1),a)
  for j in range(K):
   t=W*j/K;coords.append(tuple(v+r*(1+.04*sin(j*1.84+i*.8))*(cos(t)*x+sin(t)*y)))
 for i in range(N-1):
  for j in range(K):k=(j+1)%K;faces.append((i*K+j,i*K+k,(i+1)*K+k,(i+1)*K+j))
 faces.extend([tuple(range(K-1,-1,-1)),tuple((N-1)*K+j for j in range(K))]);return coords,faces
for ar in extra:
 p,fs=tube(ar,1);m=D.meshes.new('Jacaranda V2 • actual branchlet taper %03i'%ar.n);m.from_pydata(p,[],fs);m.materials.append(D.materials['Native green-gray current twig']);m.update()
 for f in m.polygons:f.use_smooth=True
 o=obj('Jacaranda V2 • native subordinate branch %03i'%ar.n,m,CW);o.shape_key_add(name='Persistent topology • seed frame')
 keys=m.shape_keys;keys.use_relative=False;frames=[1]+[f for f in F[1:]if L.age(f)>ar.b-.035]
 for f in frames[1:]:
  k=o.shape_key_add(name='Native continuity | %03i'%f);p,_=tube(ar,f);set_coords(k,p);k.interpolation='KEY_LINEAR'
 for i,f in enumerate(frames):keys.eval_time=keys.key_blocks[i].frame;keys.keyframe_insert('eval_time',frame=f)
 for fc in keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 live=next((f for f in range(1,480)if ar.e(L.age(f))>.008 and ar.par.e(L.age(f))>ar.t-.025),451)
 ar.live=live;ar.O=o;o['Parent axis ID']=ar.par.n;o['Fixed parent material station']=ar.t;o['First emergence native frame']=live
 hide(o,[(1,False),(live,True)])
 WIT.append(dict(id=ar.n,parent=ar.par.n,parent_station=ar.t,born=live,native_object=o.name,wood_mature_axis_tip=list(ar.point_quiet(1,1.)), mature_base_diameter_m=2*radius(ar,0.,1.)))
print('Jacaranda V2 corrected existing rings and added real branchlets',nkeys,len(extra),flush=True)
# Real opposite-paired bipinnate fronds on the same living Jacaranda
# branchlets. Dry-before-rain violet bloom has few attached leaves, while
# true green foliage fills the wet-season crown. No invented temperate snow.
def at(ar,t,f):return ar.point(t,L.age(f),f)
def first(ar,t):
 assert t<=ar.e(1.)+1.e-5
 return next((f for f in range(1,480)if f>=ar.live and ar.e(L.age(f))>=t-.012),451)
RLS=A['leaf_anchor_witnesses'];BLO=A['flower_anchor_witnesses'];FRU=A['fruit_anchor_witnesses']
oldsites={}
for w in RLS:oldsites.setdefault(w['axis'],[]).append(w['station'])
leaf_add=0
for ar in old+extra:
 if ar.root or ar.depth<3 or ar.b<.38 or ar.point_quiet(.90,1.).z<4.25:continue
 if ar in extra:stations=(.26,.46,.67,.89)
 elif ar.depth==3:stations=(.43,.65)
 elif ar.n%3!=0:stations=(.23,.39,.59)
 else:continue
 for j,t in enumerate(stations):
  if t>ar.e(1.)-.005 or any(abs(t-k)<.055 for k in oldsites.get(ar.n,[])):continue
  if (ar.n*17+j*7)%19==0:continue
  shared=random.Random(471043+ar.n*241+j*79);baseyaw=ar.a+shared.uniform(.46,.99)*(-1 if j%2 else 1)
  # Paired leaves at one material node, rather than many arbitrary leaf cards.
  for side in (0,1):
   r=random.Random(831175+ar.n*419+j*73+side*19)
   idx=len(RLS);fc=first(ar,t);kind=r.randrange(2,7);o=obj('Jacaranda V2 • opposite seated bipinnate frond %04i'%idx,LM[kind],CL)
   o['Hinged on actual axis']=ar.n;o['Stable native station']=t;o['Compound morphology variant']=kind;o['Opposite node side']=side
   yaw=baseyaw+pi*side+r.uniform(-.16,.16);tilt=r.uniform(-.58,.44);roll=r.uniform(-.28,.28);u=r.uniform(.78,1.045);ph=r.uniform(0,W)
   d=r.uniform(-8,9);ret=r.uniform(-6,7);early=r.random()<.17;rows=[]
   for f in F:
    vis=.004+.996*L.ramp(f,fc-2,fc+27)
    if f<ar.live:vis=.001
    if f>=452:
     vis*=(.075+.925*L.ramp(f,550+d,601+d))*(1-.997*L.window(f,723+d,765+d,812+ret,839+ret))
     if f<550:vis*=.22+.78*early
    rows.append((f,at(ar,t,f),(tilt+.075*sin(.138*f+ar.ph+ph),roll+.055*sin(.151*f+ph),yaw+.028*sin(.127*f+ar.ph)),vis*u))
   animate(o,rows);RLS.append(dict(axis=ar.n,station=t,first=fc,name=o.name));leaf_add+=1
assert 1500<=leaf_add<=4200
# Native terminal panicles must remain the actual long violet trumpets,
# not silk heads or fake solid violet canopy blobs. Resolve surviving
# template mesh datablocks from real original flower actors.
pms={}
for w in list(BLO):
 o=actual(w['name']);assert o.type=='MESH';pms[o.data.name]=o.data
FM=[m for n,m in sorted(pms.items())];assert len(FM)>=3
oldbloom={}
for w in BLO:oldbloom.setdefault(w['axis'],[]).append(w['station'])
flower_add=0
for ar in old+extra:
 if ar.root or ar.depth<3 or ar.b<.41:continue
 r=random.Random(632177+ar.n*101);p=ar.point_quiet(1,1.)
 if p.z<4.55:continue
 patch=.5+.5*sin(ar.a*2.1+p.x*.72+p.z*.51)
 n=4 if ar in extra else (3 if ar.depth>=4 else 2)
 if r.random()>.68+.30*patch:continue
 for j,t in enumerate((.56,.68,.81,.94)[:n]):
  t*=ar.e(1.)
  if any(abs(t-k)<.043 for k in oldbloom.get(ar.n,[])):continue
  idx=len(BLO);o=obj('Jacaranda V2 • rooted violet tubular panicle %04i'%idx,FM[r.randrange(len(FM))],CF)
  o['Bearing axis']=ar.n;o['Flowering panicle station']=t
  p0=r.uniform(-.17,.17);q=r.uniform(-.31,.31);d=r.uniform(-12,12);u=r.uniform(.90,1.14);rows=[]
  for f in F:
   vis=max(L.window(f,461+d,493+d,523+d*.65,558+d),L.window(f,772+d,798+d,820+d,850+d))
   rows.append((f,at(ar,t,f),(q,.052*sin(.19*f+ar.ph)+p0,ar.a+.52*sin(p0*5)),.002+vis*u))
  animate(o,rows);hide(o,[(1,False),(446,True),(577,False),(754,True)])
  BLO.append(dict(axis=ar.n,station=t,name=o.name));flower_add+=1
assert 750<=flower_add<=2200
# Preserve original 3–5 cm tubular corolla, pale throat and violet lobes.
# Slight native pigment correction against the newly receding daylight soil.
for n,col in [('Violet tube shaded base',(.177,.041,.355)),('Lilac open corolla',(.33,.101,.62)),('Outer blue violet petal margin',(.25,.059,.55))]:
 m=D.materials.get(n)
 if m:
  for node in m.node_tree.nodes:
   if node.type=='BSDF_PRINCIPLED':node.inputs['Base Color'].default_value=(*col,1)
   if node.type=='BSDF_TRANSLUCENT':node.inputs[0].default_value=(*col,1)
# Actual flattened woody capsules (not Albizia legumes). Use observed
# original surviving paired native mesh data; never assume unused templates.
existing_capsule_pairs={}
for row in list(FRU):
 o=actual(row['name']);assert o.type=='MESH'and o.data is not None
 pair=existing_capsule_pairs.setdefault(row['axis'],{});assert bool(row['dry']) not in pair;pair[bool(row['dry'])]=o.data
paired_capsules=[v for k,v in sorted(existing_capsule_pairs.items())if set(v)=={False,True}]
assert len(paired_capsules)==len(existing_capsule_pairs)>0
fruit_add=0
for ar in extra:
 if ar.n%5:continue
 r=random.Random(641950+ar.n*137);t=.83*ar.e(1.);d=r.uniform(-5,5);u=r.uniform(.87,1.03)
 for dry in (False,True):
  m=paired_capsules[ar.n%len(paired_capsules)][dry]
  o=obj(('Jacaranda V2 • retained dry woody capsule 'if dry else 'Jacaranda V2 • developing woody capsule ')+str(ar.n),m,CP)
  rows=[]
  for f in F:
   # New branches produce their own fruit after this bloom; only original
   # previous-cycle capsules remain before the first displayed adult bloom.
   vis=L.ramp(f,677+d,712+d) if dry else L.window(f,552+d,611+d,685+d,714+d)
   rows.append((f,at(ar,t,f),(-1.18+.12*sin(f*.093+ar.ph),.15*sin(f*.126+ar.ph),ar.a),.002+vis*u))
  animate(o,rows);hide(o,[(1,False),(640 if dry else 537,True)])
  o['Bearing axis']=ar.n;FRU.append(dict(axis=ar.n,station=t,length_m=max(v.co.y for v in m.vertices),dry=dry,name=o.name));fruit_add+=1
print('Jacaranda V2 added actual canopy cohorts',leaf_add,flower_add,fruit_add,flush=True)
# Replace only presentation of the raised square soil slab with one
# continuous actual native ground. Retain prior floor objects hidden in
# the separately saved derivative; native root height and grass stay.
old_local=actual('Ground ledge with actual root contact');old_floor=actual('Continuous garden environment floor below local mineral soil')
old_local.hide_render=True;old_local.hide_viewport=True;old_floor.hide_render=True;old_floor.hide_viewport=True
soil=D.materials['Warm oxidized Cerrado soil'].copy();soil.name='Jacaranda V2 • seamless oxidized Cerrado ground'
nt=soil.node_tree;n=nt.nodes;l=nt.links;out=n.get('Material Output');sock=out.inputs[0]
oldshader=sock.links[0].from_socket;l.remove(sock.links[0])
g=n.new('ShaderNodeNewGeometry');mask=n.new('ShaderNodeVectorMath');mask.operation='MULTIPLY';mask.inputs[1].default_value=(1.,1.,0.)
d=n.new('ShaderNodeVectorMath');d.operation='LENGTH';fade=n.new('ShaderNodeMapRange');fade.clamp=True;fade.interpolation_type='SMOOTHSTEP'
fade.inputs['From Min'].default_value=4.0;fade.inputs['From Max'].default_value=10.;fade.inputs['To Min'].default_value=1.;fade.inputs['To Max'].default_value=0.
l.new(g.outputs['Position'],mask.inputs[0]);l.new(mask.outputs[0],d.inputs[0]);l.new(d.outputs['Value'],fade.inputs['Value'])
clear=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(fade.outputs['Result'],mix.inputs[0]);l.new(clear.outputs[0],mix.inputs[1]);l.new(oldshader,mix.inputs[2]);l.new(mix.outputs[0],sock)
K=96;coords=[(0.,0.,-.012)];faces=[];rings=[i*.16 for i in range(1,31)]+[5.1,5.5,6.,6.6,7.3,8.,9.,10.,12.,16.,22.]
for r in rings:
 for j in range(K):
  ang=W*j/K;x=r*cos(ang);y=r*sin(ang)
  height=(.009*sin(2.9*x)*cos(4*y)+.017*sin(.7*x+1.5*y))*L.ramp(r,.39,1.29)*(1-L.ramp(r,3.6,6.))
  coords.append((x,y,height-.012))
for j in range(K):faces.append((0,1+j,1+(j+1)%K))
for i in range(len(rings)-1):
 a=1+i*K;b=a+K
 for j in range(K):k=(j+1)%K;faces.append((a+j,b+j,b+k,a+k))
m=D.meshes.new('Jacaranda V2 • continuous ground mesh');m.from_pydata(coords,[],faces);m.materials.append(soil);m.update()
for f in m.polygons:f.use_smooth=True
ground=obj('Jacaranda V2 • seamless planted bed',m,CG)
world=S.world.copy();world.name='Jacaranda V2 • softly open sky';S.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.44,.55,.68,1.);bg.inputs[1].default_value=.60
for name,k in [('Soft high side sunlit sky',1.11),('Cool open sky opposite',1.15),('Low warm sun grazing the collar',.88)]:actual(name).data.energy*=k
S.frame_set(ENTRY);bpy.context.view_layer.update()
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24) and S.camera.name==A['full_profile_camera']
assert sorted(o.name for o in S.objects if o.type=='CAMERA')==prior_cameras and len(prior_cameras)==6
assert all(w['native_object']in D.objects for w in WIT)
A['summary'].update(owned_wood_axis_count=len(WIT),real_compound_leaf_count=len(RLS),native_flowering_cohorts=len(BLO),native_persistent_and_green_fruit_actors=len(FRU))
rev=dict(revision='Provisional Jacaranda V2 independently observed scout correction; not an identified photo accession.',
 exact_neutral_original_parent_sha256=sha(P),unchanged_original_wood_id_count=len(old),existing_shape_blocks_radially_corrected=nkeys,
 maximum_existing_ring_centre_numeric_translation_m=center_max,nominal_live_tip_diameter_plan=diameter_plan,
 added_true_lateral_axes=len(extra),added_compound_leaf_instances=leaf_add,added_true_flowerhead_instances=flower_add,
 added_fruit_actors=fruit_add,first_leafsets_adjusted=young_count,old_source_camera_dates_and_profile_clock_retained=True,
 old_ground_elements_preserved_hidden=[old_local.name,old_floor.name],new_planted_bed=ground.name,
 preserved_original_flower_and_pod_clock_actions=True,first_leaf_opening_and_tissue_materials_corrected=True,
 scope='New additive artist source. Genuine native generation, stock reopen and comparative visual scout are separate future validation gates. Never claim photorealism, collision clearance, field physiology or app integration from source.')
A['v2_parent_and_new_authored_deltas']=rev;A['status']=A['status']+' V2 corrective provisional Cerrado dry-season living crown.'
A['master']=OUT.name
D.texts.new('Jacaranda V2 additive botanical provenance').write(json.dumps(rev,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('JACARANDA V2 ADDITIVE CORRECTIVE NATIVE SAVE',A['sha256'],A['summary'],json.dumps(rev),flush=True)
