from pathlib import Path
import sys,bpy,json,math,hashlib,zlib,collections,time
import numpy as np
from math import pi,cos,sin
from mathutils import Vector as V
args=sys.argv[sys.argv.index('--')+1:]
D=Path(args[0]).resolve();D.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
assert s.name.startswith('01')
ROOT='0bdd2085697cd06e14362d120a20db9c0e9fc4ce'
PREV='a40471a6f9c77060ebdbb309f8ce0b28981d81c4f4ee2162ce9adfa77e67cffc'
BANK='741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
bpy.context.preferences.edit.use_global_undo=False;bpy.context.preferences.filepaths.save_version=0
meta=json.loads(bpy.data.texts['Station index • JSON'].as_string())
t0=time.time()
def log(*args):print('SAUCER',round(time.time()-t0,2),*args,flush=True)
def arr(v,field='co'):
 a=np.empty(len(v)*3,dtype='f');v.foreach_get(field,a)
 return a.reshape(-1,3).astype('d')
def put(v,xyz,field='co'):
 assert np.isfinite(xyz).all()
 v.foreach_set(field,np.asarray(xyz,dtype='f').ravel())
def attr(o,n):
 a=o.data.attributes[n].data;q=np.empty(len(a),dtype='f');a.foreach_get('value',q);return q
def setattr_(o,n,q):o.data.attributes[n].data.foreach_set('value',np.asarray(q,dtype='f').ravel())
def tidy(x):return min(1.,max(0.,float(x)))
def ease(x):
 x=tidy(x);return x*x*(3-2*x)
def nearest(points,old,new):
 first=old[:-1];v=np.diff(old,axis=0);delta=points[:,None,:]-first[None,:,:]
 t=np.clip(np.einsum('ijk,jk->ij',delta,v)/np.maximum((v*v).sum(axis=1)[None,:],1.e-16),0,1)
 diff=delta-t[:,:,None]*v[None,:,:];i=np.argmin(np.einsum('ijk,ijk->ij',diff,diff),axis=1)
 return new[i]+t[np.arange(len(points)),i,None]*(new[i+1]-new[i])
def aget(o):
 return [(int(k.name.split()[-1]),k.data) for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [(25,o.data.vertices)]
assert s['Previous native SHA256']==PREV and s['Git source']==ROOT
p=next(x for x in bpy.data.scenes if x.name.startswith('04'));lib=next(x for x in bpy.data.scenes if x.name.startswith('03'))
def targets(scene):
 prefix='' if scene is s else 'P / '
 return {o.name[len(prefix):]:o for o in scene.objects if o.name.startswith(prefix)}
def bind(t,socket,a):
 if isinstance(a,bpy.types.NodeSocket):t.links.new(a,socket)
 else:socket.default_value=a
def nd(t,typ,name,x=0,y=0,ins=[]):
 n=t.nodes.new(typ);n.name=n.label=name;n.location=(x,y)
 for key,data in ins:bind(t,n.inputs[key],data)
 return n
def blend(t,v,a,b,name,x,y,kind='MIX'):
 n=nd(t,'ShaderNodeMixRGB',name,x,y,[(0,v),(1,a),(2,b)]);n.blend_type=kind;return n.outputs[0]
def calc(t,k,a,b,name,x,y):
 n=nd(t,'ShaderNodeMath',name,x,y,[(0,a),(1,b)]);n.operation=k;return n.outputs[0]
def vec(t,k,a,b,name,x,y):
 n=nd(t,'ShaderNodeVectorMath',name,x,y,[(0,a),(1,b)]);n.operation=k;return n.outputs[0]
def remap(t,v,a,b,c,d,name,x,y):
 n=nd(t,'ShaderNodeMapRange',name,x,y,[(0,v),(1,a),(2,b),(3,c),(4,d)]);n.interpolation_type='SMOOTHSTEP';return n.outputs[0]
def noise(t,pos,k,detail,name,x,y):
 return nd(t,'ShaderNodeTexNoise',name,x,y,[('Vector',pos),('Scale',k),('Detail',detail)]).outputs['Fac']
def pigment(t,color):
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):bind(t,n.inputs[0],color)
def tex(file):
 if file in bpy.data.images:return bpy.data.images[file]
 im=bpy.data.images.load(str((Path(args[1])/file).resolve()));im.pack()
 im.filepath='//maps/'+file
 if '_disp_' in file:im.colorspace_settings.name='Non-Color'
 return im
def image(t,file,xyz,name,x,y,box=True):
 n=nd(t,'ShaderNodeTexImage',name,x,y,[('Vector',xyz)]);n.image=tex(file)
 if box:n.projection='BOX';n.projection_blend=.31
 return n.outputs['Color']
def relief(t,pos,strength,distance,x,y,n=None):
 b=nd(t,'ShaderNodeBump','Near-surface relief',x,y,[('Height',pos),('Strength',strength),('Distance',distance)])
 if n is not None:bind(t,b.inputs['Normal'],n)
 return b.outputs[0]
g=np.random.default_rng(934566)
# Sculpt the existing nine double tepals towards different stages of opening.
# Inner whorl forms the upright goblet; the middle rank is waxy and
# asymmetrical; outer tepals arch outwards and drop below the rim as they age.
for ob in lib.objects:
 if ob.name.startswith('Cup '):
  i=int(ob.name.split()[1]);keys=ob.data.shape_keys.key_blocks
  for rank,k in enumerate(keys):
   pts=arr(k.data);petals=pts[:1134].reshape(9,2,9,7,3)
   t=np.linspace(0,1,9)[None,:,None];x=np.linspace(-1,1,7)[None,None,:]
   for j,q in enumerate(petals):
    whorl=j//3;h=j*1.86+i*.52;C=q[:,0:1,3:4,:];v=q-C
    # Tilt each tepal from its own insertion, not from the base of the whole organ.
    rho=(.89+.13*sin(h)+.049*cos(i*.74))if rank!=1 else .98
    v[:,:,:,:2]*=(1+(rho-1.)*(.25+.75*t))[:,:,:,None]
    v[:,:,:,2]+=t**1.56*([.018,.016,.008][whorl]+.011*sin(i*1.81+j*.52)+.0022*x*np.cos(3.7*t+h))
    v[:,:,:,2]-=(.006+.005*cos(h))*t**3*x**2
    # A softly rounded apex. Real tepals fluctuate in both girth and axial bend.
    u=v[:,-1:,:,:2];l=v[:,-2:-1,:,:2]
    u[:]+=(l-l[:,:,3:4,:])*.34
    v[:,-1,:,2]=.37*v[:,-1,:,2]+.56*v[:,-1,3:4,2]+.07*v[:,-2,:,2]-.0022*x*x
    v[:,-2,:,2]+=.004*np.abs(x[0])**2
    v[:,:,:,2]+=.0048*t**1.56*x*sin(i*1.74+j*.661)
    q[:]=C+v
   put(k.data,pts)
   if rank==0:put(ob.data.vertices,pts)
  ob.data.update()
 if ob.name.startswith('Blade '):
  i=int(ob.name.split()[1])
  for rank,k in enumerate(ob.data.shape_keys.key_blocks):
   a=arr(k.data);t=np.clip((a[:,0]-.0265)/.154,0,1)
   a[:,1]*=1+.123*sin(i*2.3)*t;a[:,2]-=(.018+.014*sin(i*1.43))*t**3
   a[:,2]+=a[:,1]*(.26*cos(i*.7)*t+.12*np.sin(6*t+i*.67))
   put(k.data,a)
   if rank==0:put(ob.data.vertices,a)
  ob.data.update()
for scene in (s,p):
 o=targets(scene);F=o['Flower • before leaves'];B=o['Bud • winter casing'];L=o['Leaf • living calendar']
 y=arr(F.data.vertices)
 # Aspect of the spur and its position in the crown give different flower inclinations.
 v=arr(F.data.attributes['axis'].data,'vector');a=g.uniform(-.54,.54,(len(y),2));v[:,:2]+=.63*a+.17*y[:,:2]/np.maximum(np.linalg.norm(y[:,:2],axis=1,keepdims=True),.1)
 v[g.random(len(y))<.098,:2]*=1.56
 for item in [F,B]:put(item.data.attributes['axis'].data,v,'vector')
 seta=attr(F,'size');setattr_(F,'size',seta*g.uniform(.77,1.16,len(y)))
 A=arr(L.data.attributes['axis'].data,'vector');A[:,1]+=g.uniform(-.04,.49,len(A));put(L.data.attributes['axis'].data,A,'vector')
for ma in bpy.data.materials:
 if not ma.use_nodes:continue
 nt=ma.node_tree;bs=nt.nodes.get('Principled BSDF')
 if not bs:continue
 if ma.name.startswith('Tepal •'):
  outer='reverse'in ma.name
  cols=[(.342,.026,.095),(.844,.324,.448),(.993,.729,.75),(1.,.904,.872)]if outer else[(.534,.10,.219),(.934,.667,.719),(.986,.87,.842),(1.,.965,.9)]
  for nd0 in nt.nodes:
   if nd0.label=='Tepal blush':
    for e,col in zip(sorted(nd0.color_ramp.elements,key=lambda e:e.position),cols):e.color=(*col,1)
   if nd0.label=='Backlit tissue':nd0.inputs[0].default_value=.43
  bs.inputs['Roughness'].default_value=.517
  bind(nt,bs.inputs['Emission Color'],bs.inputs[0].links[0].from_socket);bs.inputs['Emission Strength'].default_value=.202
 if ma.name.startswith('Blade '):
  base=bs.inputs['Base Color'].links[0].from_socket
  obj=nd(nt,'ShaderNodeTexCoord','Lamina',-863,-1218).outputs['Object']
  light=noise(nt,obj,88,5.1,'Cell clusters',-598,-1214)
  speck=blend(nt,light,(.57,.61,.58,1.),(1.38,1.31,1.207,1.),'Mottled cuticle',-370,-1207)
  pigment(nt,blend(nt,.91,base,speck,'Palisade',-104,-986,'MULTIPLY'))
  bs.inputs['Roughness'].default_value=.48
  bind(nt,bs.inputs['Emission Color'],bs.inputs[0].links[0].from_socket);bs.inputs['Emission Strength'].default_value=.094
  for node_ in nt.nodes:
   if node_.label=='Backlit tissue':node_.inputs[0].default_value=.31
# Irregular annual girth, fluting and a shallow directional sway across the broad
# clear bole. The root and first upright fork stay seated in their original positions.
for scene in [s,p]:
 trained=scene==p;trunk=targets(scene)['trunk'];scar=next(o for o in scene.objects if o.name.startswith('Healed •'))
 nt=bpy.data.node_groups.new('Cambium • '+str(scene.name[:2]),'GeometryNodeTree')
 nt.interface.new_socket(name='Trunk',in_out='INPUT',socket_type='NodeSocketGeometry');nt.interface.new_socket(name='Wood',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 P=nd(nt,'GeometryNodeInputPosition','Position',-1490,37).outputs[0]
 Z=nd(nt,'ShaderNodeSeparateXYZ','Height',-1290,301,[(0,P)]).outputs[2]
 a=remap(nt,Z,.065,.63,0.,1.,'Hold the collar',-991,710);b=remap(nt,Z,4.3 if trained else 1.11,5.72 if trained else 1.78,1.,0.,'Hold the scaffold',-996,436)
 weight=calc(nt,'MULTIPLY',a,b,'Between joints',-726,505)
 u=calc(nt,'MULTIPLY',Z,1.36 if trained else 3.46,'Side position',-991,43);k=calc(nt,'SINE',u,0.,'Side sway',-719,69)
 lift=calc(nt,'MULTIPLY',weight,k,'Bole drift',-455,382)
 d=calc(nt,'MULTIPLY',lift,.113 if trained else .063,'Phototropic correction',-187,438)
 shift=nd(nt,'ShaderNodeCombineXYZ','Off-centre',48,427,[(0,d)]).outputs[0]
 norm=nd(nt,'GeometryNodeInputNormal','Face',-332,-71).outputs[0]
 q=vec(nt,'MULTIPLY',P,(3.,3.,.84),'Longitudinal wood',-997,-320)
 grain=noise(nt,q,2.6,4,'Depressions',-692,-399)
 amp=remap(nt,grain,.187,.821,-.017,.024,'Small undulations',-432,-376)
 wave=nd(nt,'ShaderNodeVectorMath','Bole texture',-63,-145,[(0,norm),(3,amp)]);wave.operation='SCALE'
 off=nd(nt,'ShaderNodeVectorMath','Surface and lean',268,104,[(0,shift),(1,wave.outputs[0])]);off.operation='ADD'
 inp=nd(nt,'NodeGroupInput','Deformed trunk',80,817);output=nd(nt,'NodeGroupOutput','Living surface',851,711)
 pos=nd(nt,'GeometryNodeSetPosition','Cambium',565,776,[(0,inp.outputs[0]),('Offset',off.outputs[0])]);nt.links.new(pos.outputs[0],output.inputs[0])
 for bark in (trunk,scar):
  if bark is trunk:
   bark.modifiers[0].render_levels=3;bark.modifiers[0].levels=2
  bark.modifiers.new('Contour','NODES').node_group=nt
# Diffuse daylight and landscape parallax are angular, not a two-dimensional plate.
w=s.world.copy();w.name='Meadow • cool skylight';s.world=p.world=w
nt=w.node_tree;nt.nodes.clear()
co=nd(nt,'ShaderNodeTexCoord','Direction',-1200,260).outputs['Generated']
turn=nd(nt,'ShaderNodeMapping','Bearing',-975,270,[(0,co),(2,(0.,0.,.03))])
hdri=nd(nt,'ShaderNodeTexEnvironment','Meadow 2 • Sergej Majboroda',-710,270,[(0,turn.outputs[0])]);hdri.image=tex('meadow_2_2k.hdr')
beam=vec(nt,'MINIMUM',hdri.outputs[0],(2.1,2.15,2.21),'Diffuse sky ceiling',-396,178)
whisper=blend(nt,.19,beam,(.31,.39,.505,1),'Aerial fill',-149,191)
light=nd(nt,'ShaderNodeBackground','Diffuse skylight',73,239,[(0,whisper),(1,1.47)])
sight=nd(nt,'ShaderNodeBackground','Clearing',73,-41,[(0,hdri.outputs[0]),(1,1.66)])
eye=nd(nt,'ShaderNodeLightPath','Eye',-153,-331)
mixed=nd(nt,'ShaderNodeMixShader','Open light',362,140,[(0,eye.outputs[0]),(1,light.outputs[0]),(2,sight.outputs[0])])
nd(nt,'ShaderNodeOutputWorld','Out',612,170,[(0,mixed.outputs[0])])
# Separate directional beam gives an even penumbra instead of a noisy point sun.
sun=s.objects['Raking daylight'];sun.data.energy=3.75;sun.data.angle=.073;sun.data.color=(1.,.89,.735)
sun.rotation_euler=V((-.813,.47,-.684)).to_track_quat('-Z','Y').to_euler()
s.objects['Key'].data.energy=240;s.objects['Fill'].data.energy=590
s.objects['Key'].data.size=7;s.objects['Fill'].data.size=6
for sc in [s,p]:
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.12 if sc==s else .105
 sc.cycles.samples=64;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1
 sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.028
 sc.cycles.sample_clamp_indirect=3.5
# The approved grass in the profile remains a byte-exact independent front layer.
ground=s.objects['Neutral review ground'];ground.name='Orchard floor • 01 only'
ma=bpy.data.materials.new('Meadow • ground');ma.use_nodes=True;nt=ma.node_tree;bs=nt.nodes['Principled BSDF']
geo=nd(nt,'ShaderNodeNewGeometry','World coordinate',-1222,160).outputs['Position']
q=vec(nt,'MULTIPLY',geo,(.33,.33,.33),'Sward repeat',-1006,360)
base=image(nt,'grass_ground_diff_2k.jpg',q,'Short grass • Charlotte Baglioni',-747,350,False)
dent=image(nt,'grass_ground_disp_1k.jpg',q,'Grass thatch',-735,-173,False)
tint=blend(nt,.88,base,(1.15,1.21,.71,1.),'Green cast',-429,410,'MULTIPLY')
shade=noise(nt,geo,.56,4,'Patches',-717,814)
dark=blend(nt,shade,(.53,.73,.47,1),(1.34,1.40,.79,1.),'Field mottling',-423,823)
bind(nt,bs.inputs[0],blend(nt,.86,tint,dark,'Damp turf',-191,597,'MULTIPLY'))
bind(nt,bs.inputs['Normal'],relief(nt,dent,.54,.009,-239,-179))
bs.inputs['Roughness'].default_value=.94
dist=nd(nt,'ShaderNodeVectorMath','Distance',-467,-702,[(0,geo)]);dist.operation='LENGTH'
broken=calc(nt,'ADD',dist.outputs['Value'],calc(nt,'MULTIPLY',shade,4.7,'Thatch',-538,-948),'Thicket edge',-355,-807)
fade=remap(nt,broken,3.10,9.56,0.,1.,'Soft verge',-207,-722)
clear=nd(nt,'ShaderNodeBsdfTransparent','Camera line',190,-242)
mix=nd(nt,'ShaderNodeMixShader','Clearing edge',511,60,[(0,fade),(1,bs.outputs[0]),(2,clear.outputs[0])])
bind(nt,nt.nodes['Material Output'].inputs[0],mix.outputs[0])
ground.data.materials.clear();ground.data.materials.append(ma)
for m in bpy.data.materials:
 if not m.name.startswith(('Bark •','Wound •')):continue
 t=m.node_tree;bs=t.nodes['Principled BSDF'];old=bs.inputs[0].links[0].from_socket
 young='shoot' in m.name;scar=m.name.startswith('Wound')
 # Triplanar cambium carries broad lichen islands and a second fine-grained relief.
 co=nd(t,'ShaderNodeTexCoord','Woody axis • local',-1405,-1474).outputs['Object']
 q=vec(t,'MULTIPLY',co,(1.2,1.2,.81)if not young else (2.6,2.6,1.63),'Aged pores',-1165,-1497)
 r=vec(t,'MULTIPLY',co,(.64,.64,.55),'Lichen colonies',-1165,-1943)
 A=image(t,'japanese_camphor_bark_diff_1k.jpg',q,'Cork islands',-913,-1321)
 B=image(t,'japanese_hackberry_bark_diff_1k.jpg',r,'Mossy flecks',-912,-1635)
 H=image(t,'japanese_camphor_bark_disp_1k.jpg',q,'Minute fissures',-928,-2088)
 J=image(t,'japanese_hackberry_bark_disp_1k.jpg',r,'Raised islands',-925,-2423)
 cloudy=noise(t,r,2.3,5.,'Mature colonies',-636,-1859)
 ratio=remap(t,cloudy,.307,.679,.18,.97,'Windward side',-365,-1737)
 union=blend(t,ratio,A,B,'Thin bark',-77,-1570)
 dim=blend(t,.94,union,(.58,.472,.424,1) if young else (.627,.695,.747,1),'Ash wood',164,-1440,'MULTIPLY')
 rough=noise(t,co,12.,4,'Fleck clusters',-572,-2753)
 bloom=remap(t,rough,.58,.71,0.,.54 if not young else .15,'Lichen colonies',-324,-2751)
 lichen=blend(t,bloom,dim,(.41,.468,.354,1),'Frosted lichen',294,-1747)
 pigment(t,blend(t,.43 if scar else .62 if young else .89,old,lichen,'Blended fibre',574,-1278))
 n=relief(t,J,.47,.009,-172,-2044)
 n=relief(t,H,.46,.004,.0,-2257,n);bind(t,bs.inputs['Normal'],n);bs.inputs['Roughness'].default_value=.82
# Move the camera, not the tree. Keep the three reference cameras as complete-specimen views.
for c in list(s.objects):
 if c.type=='CAMERA' and c.get('profile width'):
  h=c['profile height'];width=c['profile width'];c.data.ortho_scale=11.45*h/width
  direction=c.rotation_euler.to_matrix()@V((0,0,1))
  c.location=direction*61+V((.32,0,4.56))
def camera(name,xyz,focus,lens,fstop=1):
 a=s.camera.copy();a.data=s.camera.data.copy();s.camera.users_collection[0].objects.link(a);a.name=name
 for key in list(a.keys()):del a[key]
 a.data.name=name;a.data.type='PERSP';a.data.sensor_fit='HORIZONTAL';a.data.sensor_width=36.
 a.location=V(xyz);goal=V(focus);a.rotation_euler=(goal-a.location).to_track_quat('-Z','Y').to_euler()
 a.data.lens=lens;a.data.dof.use_dof=True;a.data.dof.focus_distance=(a.location-goal).length;a.data.dof.aperture_fstop=fstop;a.data.dof.aperture_blades=9
 return a
s.camera=camera('Field • whole tree',(-3.62,-25.7,1.35),(.39,.05,4.86),68.,1.3)
s.render.resolution_x=1240;s.render.resolution_y=1180
s.render.filepath='//renders/Orchard-';p.render.filepath='//renders/Profile-'
s.frame_set(485);p.frame_set(485);bpy.context.window.scene=s
# Short turf for the open, ground-level study. This object never appears in the
# phone scene. The planar light receiver fades into the distant meadow upstream.
def meadow():
 g=np.random.default_rng(936623);r=g.uniform;clusters=12900
 az=r(0,2*pi,clusters);rho=.069+6.81*g.random(clusters)**.82
 base=np.column_stack([rho*np.cos(az),rho*np.sin(az)*.78-.22,np.full(clusters,-.011)])
 # Shorter turf to the right by the path. Uneven hummocks at the rear.
 scale=np.clip(.66+.35*np.sin(base[:,0]*4+np.sin(base[:,1]*2))+.26*np.sin(base[:,1]*7+base[:,0]*2.6)+.25*np.cos(1.8*base[:,1]),.17,1.23)
 scale*=np.clip((6.33-rho)*.55,.0,1.)
 scale*=np.clip((3.74-base[:,0])*.75,.21,1.)
 # Meadow stalks merge with the distant field in wisps rather than one clean oval.
 peripheral=np.clip((6.8-rho-.85*np.sin(az*5)-.46*np.cos(az*13))/3.8,.0,1.)
 gate=g.uniform(0.,1.,clusters)<peripheral
 base=base[gate];az=az[gate];scale=scale[gate];clusters=len(az);peripheral=peripheral[gate]
 # More distant clumps return towards the camera on either side of the footpath.
 # These are unique meadow tufts, not geometry in the UI ground plate.
 extra=12600
 y=r(-16.9,3.5,extra)
 x=r(-1.,1.,extra)*(25.8+y)*.295+.14*y+.32
 height=np.clip(.41+.36*np.sin(x*3.4+y*.83)+.24*np.cos(y*2.33-x*.72)+r(0.,.31,extra),.12,1.3)
 path=np.clip((3.94+.59*y-x)/2.24,.052,1.)
 v=np.clip((np.abs(x)+np.abs(y)-.61)*.62,.16,1.)
 lift=height*v*(.67+.78*path)
 scale=np.r_[scale,lift];az=np.r_[az,x*.41-y*.32];peripheral=np.r_[peripheral,.21+.79*path]
 base=np.vstack([base,np.column_stack([x,y,np.full(extra,-.018)])]);clusters+=extra
 flat=np.repeat(base,6,axis=0);n=len(flat)
 flat[:,:2]+=g.normal(0.,.028,(n,2))
 t=r(0.,2*pi,n);h=r(.035,.221,n)*(.18+.76*np.repeat(scale,6))*np.repeat(peripheral**.41,6);w=r(.0018,.0051,n)*np.repeat(peripheral**.56,6)
 L=r(.17,.72,n)*h;D=np.column_stack([L*np.cos(t),L*np.sin(t),h])
 h[-extra*6:]*=np.repeat(.88+.69*path,6)
 D[:,2]=h
 rim=np.column_stack([-w*np.sin(t),w*np.cos(t),np.zeros(n)])
 knee=flat+D*np.array([.29,.29,.61]);tip=flat+D;tip[:,0]+=r(-.009,.021,n)
 spire=np.stack([flat-rim,flat+rim,knee-.66*rim,knee+.66*rim,tip],axis=1).reshape(-1,3)
 indices=np.arange(n)[:,None]*5
 faces=(indices+np.array(q)[None,:]for q in [[0,1,3,2],[2,3,4]])
 me=bpy.data.meshes.new('Verge • tapered leaves');me.from_pydata(spire.tolist(),[],[face for F in faces for face in F.tolist()]);me.update()
 pl=bpy.data.objects.new('Hummocks • 01 only',me);ground.users_collection[0].objects.link(pl)
 for i,col in enumerate([(.048,.077,.013),(.074,.112,.026),(.118,.173,.041),(.183,.208,.043),(.260,.245,.106),(.319,.278,.14),(.387,.337,.157)]):
  col=np.array(col)*np.array([1.83,1.80,1.61])
  ma=bpy.data.materials.new('Damp bank '+str(i));ma.use_nodes=True;nt=ma.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs[0].default_value=(*col,1);bs.inputs['Roughness'].default_value=.82;bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=.17
  tr=nd(nt,'ShaderNodeBsdfTranslucent','Thin stems',14,-257,[(0,(*col,1.))])
  mix=nd(nt,'ShaderNodeMixShader','Blades',297,50,[(0,.35),(1,bs.outputs[0]),(2,tr.outputs[0])])
  bind(nt,nt.nodes['Material Output'].inputs[0],mix.outputs[0]);me.materials.append(ma)
 col=np.clip((np.repeat(r(.6,5.1,clusters),6)+g.normal(0.,.74,n)+np.repeat(np.sin(az*4),6)*.42-np.repeat(2.42*np.exp(-((base[:,0]+.41)**2+base[:,1]**2)*.73),6)),0,6).astype('i')
 me.polygons.foreach_set('material_index',np.tile(col,2));me.update();pl['clumps']=clusters;pl['blades']=n
meadow()
# Individual tepal release uses the same vector attributes and seasonal clock as
# the original organ layer. A handful of early cups have already lost a tepal.
def loss():
 f=s.objects['Field / Side flowers'];base=s.objects['Falling tepals • spring'];rg=np.random.default_rng(64901)
 n=931;i=rg.choice(len(f.data.vertices),size=n,replace=False)
 tips=arr(f.data.vertices)[i]+rg.uniform([-.039,-.039,.025],[.039,.039,.061],(n,3))
 day=attr(f,'start')[i]+rg.uniform(17.2,34.,n);day[:89]-=9.7
 spiral=np.column_stack([rg.uniform(-5.,5.,n),rg.uniform(-2.7,3.6,n),rg.uniform(-6.,6.,n)])
 drift=np.column_stack([rg.uniform(-1.04,.51,n),rg.uniform(-.67,1.47,n),rg.uniform(.019,.046,n)-tips[:,2]])
 me=bpy.data.meshes.new('Scattered petals • carriers');me.from_pydata(tips.tolist(),[],[]);me.update()
 ob=bpy.data.objects.new('Field / Outermost tepals',me);base.users_collection[0].objects.link(ob);ob.parent=base.parent
 for key,v in [('release',day),('source index',i),('wind phase',rg.uniform(-1.46,1.46,n)),('petal drift',drift),('petal spiral',spiral)]:
  a=me.attributes.new(key,'FLOAT_VECTOR' if np.ndim(v)==2 else 'FLOAT','POINT');a.data.foreach_set('vector' if np.ndim(v)==2 else 'value',np.asarray(v,dtype='f').ravel())
 ob.modifiers.new('Spring • shared release','NODES').node_group=base.modifiers[0].node_group
loss()
# Look at the actual edited twigs. The cameras are close to a sunward exposed
# branch so that the view is not a second, separate studio model.
def detail(organ,prefix,vector,offset,lens):
 o=s.objects[organ];d=V(vector).normalized();P=arr(o.data.vertices)*np.array([-1,-1,1])
 size=attr(o,'size');score=P@np.array(d)-.04*np.abs(P[:,0])+.18*size
 if prefix=='Obovate':score[attr(o,'retire')<26]=-1000
 site=int(np.argmax(score));xyz=V(P[site])+V(offset)
 prev=next(c for c in s.objects if c.name.startswith(prefix));name=prev.name
 prev.name='Old focus / '+name;prev.hide_viewport=True
 cam=camera(name,xyz+d*1.46,xyz,lens,8.);cam['station']=site;cam['organ carrier']=organ
detail('Flower • before leaves','Cup',(.32,-.92,.23),(0,0,.064),93.)
detail('Leaf • living calendar','Obovate',(-.319,-.851,.19),(0,0,.015),96.)
# New terminal scales start to close over the exposed vegetative tips in midsummer,
# long before the heavier winter envelope expands. They share the old calendar.
buds=s.objects['Bud • winter casing'].modifiers[0].node_group
soft=remap(buds,buds.nodes['Season • day of year'].outputs[0],110.,185.,0.,.513,'Vegetative tips',-470,-860)
unfold=calc(buds,'MAXIMUM',soft,buds.nodes['New casings'].outputs[0],'Fold next year’s tips',-212,-830)
bind(buds,buds.nodes['Math.002'].inputs[1],unfold)
for sc,prefix in [(s,'Field / '),(p,'Profile / ')]:
 young=sc.objects[prefix+'Soft terminal leaves'];setattr_(young,'size',attr(young,'size')*(1.056 if sc==p else 1.268))
 # Keep the tiny sapling straight. Surface undulation starts only as the bole fattens.
 nt=targets(sc)['trunk'].modifiers['Contour'].node_group
 clock=nd(nt,'GeometryNodeInputSceneTime','Annual growth',60,-630).outputs['Frame']
 age=remap(nt,clock,4.,107.,0.,1.,'Established tissue',267,-569)
 off=nd(nt,'ShaderNodeVectorMath','Established trunk',454,276,[(0,nt.nodes['Surface and lean'].outputs[0]),(3,age)]);off.operation='SCALE'
 bind(nt,nt.nodes['Cambium'].inputs['Offset'],off.outputs[0])
# The cone-shaped centre is surrounded by small, uneven raised stamens.
for cup in lib.objects:
 if not cup.name.startswith('Cup '):continue
 for rank,k in enumerate(cup.data.shape_keys.key_blocks):
  data=arr(k.data);filaments=data[1176:].reshape(-1,3,4,3)
  for i,f in enumerate(filaments):
   f[1:,:,2]+=.009+.006*sin(i*1.31)
   f[2,:,:2]+=.0014*np.array([cos(i*2.4),sin(i*2.4)])
   for band in f:band[:]=band.mean(0)+(band-band.mean(0))*1.19
  put(k.data,data)
  if rank==0:put(cup.data.vertices,data)
 cup.data.update()
s['Edition']='Orchard / V67 • 04';s['Environment']='Poly Haven | Meadow 2; Japanese Camphor Bark; Japanese Hackberry Bark; Grass Ground | CC0'
s['Profile form']=p.name
notes=bpy.data.texts.get('00  READ ME') or bpy.data.texts.new('00  READ ME')
notes.clear();notes.write("""MAGNOLIA × SOULANGEANA    /    Orchard
01  Whole specimen. Camera Field in spring, F12 for Cycles lighting.
02  Earlier spring checkpoint.   03  Shared, editable organ templates.
04  Trained companion pose. The right-hand crop is intentional. Mirror renders the tree in RGBA;
    the separate 752 × 1482 grass and example controls remain independent.
Jump to 1 / 31 / 111 / 231 for summer growth; 399 / 471 / 485 / 512 / 551 / 596 / 704 / 764 / 857 / 961 for seasons.
Use Cup at 492 and Obovate at 596 for macro views of the living tree, not separate studio meshes.
Each named arm is keyed. Keep cambium and carrier timing together when editing.
Station index is inherited. Field / Spur index and Profile / Spur index record supplementary branch
ID, parent, segment coordinate, first year, vertex count and start index in the corresponding Spur wood.
Spur wood is an editable edge cage. Show the GN modifier for the final tapered surface.
Seven packed CC0 maps: Sergej Majboroda, Meadow 2; Charlotte Baglioni, Japanese Camphor Bark,
Japanese Hackberry Bark and Grass Ground, via Poly Haven. No external files or auto-run needed.
""")
s.frame_set(485);p.frame_set(485);bpy.context.window.scene=s
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Magnolia-Orchard.blend'),compress=True)
