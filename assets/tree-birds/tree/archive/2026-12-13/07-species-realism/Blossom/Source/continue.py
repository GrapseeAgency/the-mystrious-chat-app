"""Fourth Yoshino, Blender 4.3.2. Run on the main archive's editable near-lens copy.
The original body, previous growth keys, fan tables, organ charts and portrait cameras remain native."""
import bpy,sys,math,hashlib,json
import numpy as np
from math import sin,cos,exp,pi,tau,radians
from mathutils import Vector as V
from pathlib import Path
D=bpy.data;S=bpy.context.scene
src=Path(D.filepath).resolve();dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert sha(src)=='004b1c07ce57e13ad6dd2749d70b097470d181b39cbac68bb4bce317fc3473fe'
assert src!=dst and not dst.exists()
assert S['new_axes']==966 and S.get('macro_preset')
S.frame_set(440)
W=D.collections['01 Woody organs'].objects
def smooth(t):
 t=min(1.,max(0.,t));return t*t*(3.-2.*t)
def cdata(k):
 a=np.empty(3*len(k.data),'f');k.data.foreach_get('co',a);return a.reshape(-1,3).astype('d')
# Preserve both station times and pith positions. Cambium is thicker below forks and narrow above.
# Previous upper arms had 12 to 13 cm basal radii around an approximately 2 cm central leader.
# Resect the rims of the previous living meshes, not their centre curves.
def pith(o):
 return (10,11) if o.name=='TRUNK' else (8,6)
def cambium(o,targets):
 n,s=pith(o);num=n*s;ks=o.data.shape_keys.key_blocks
 last=cdata(ks[-1])[:num].reshape(n,s,3)
 theta=tau*np.arange(s)/s
 r=np.linalg.norm(last-last.mean(1)[:,None,:],axis=2).mean(1)
 new=np.array(targets)
 assert len(new)==n
 # Cut back the counter side at each crotch, keeping the growing rim seated in the parent.
 frac=new/r
 for k in ks:
  v=cdata(k);rings=v[:num].reshape(n,s,3)
  cent=rings.mean(1);delta=rings-cent[:,None,:];pitch=cent[:,2]
  for j in range(n):
   # The juvenile meshes hold the not-yet-grown rings at their current terminal station.
   # Keep those coincident rims identical; scaling each to its eventual adult radius creates a disc.
   if j and np.linalg.norm(cent[j]-cent[j-1])<1.e-5:
    rings[j]=rings[j-1];continue
   if np.ptp(rings[j],axis=0).max()<.000002:continue
   # Asymmetric ribs ease the transition out of each collar, with less relief on smooth young wood.
   if o.name=='TRUNK':
    age=smooth((np.linalg.norm(delta[j],axis=1).mean()/(r[j]+1e-9))/.90)
    f=1.+(frac[j]-1.)*(.44+.56*age)
    rib=(.047*np.cos(theta*3+.77*j)+.045*np.cos(theta*5-.61*j)+.018*np.sin(theta*2+.42*j))*age*min(1.,j/2)
   else:
    f=frac[j];rib=.048*np.sin(theta*2-.66*j+int(o.name[-1]))
   q=delta[j]*((1.+rib)*f)[:,None];rings[j]=cent[j]+q-q.mean(0)
  k.data.foreach_set('co',v.astype('f').ravel())
 # Key values and interpolation have not been touched.
 o.data.vertices.foreach_set('co',cdata(ks[0]).astype('f').ravel())
 o['radius_design_mm']=[round(1000*x,3)for x in targets];o.data.update()
 if 'crease_edge' in o.data.attributes:
  crease=o.data.attributes['crease_edge']
  for e in o.data.edges:
   a,b=e.vertices
   if a>=num or b>=num or a//s!=b//s:continue
   q=a//s;v=(.935 if q<3 else .35 if q<5 else .698)if o.name=='TRUNK' else (.65 if q<2 else .81)
   if q==n-1:v=.975
   crease.data[e.index].value=v
 if o.modifiers:
  m=o.modifiers[0];m.levels=2;m.render_levels=3 if o.name=='TRUNK'else 2
cambium(W['TRUNK'],[.1818,.197,.196,.174,.142,.121,.108,.079,.052,.019])
for i,rr in enumerate([
 [76,60,44,31,21,15,8,3.4],[90,68,50,38,27,16,9,3.4],
 [81,60,49,40,29,22,13,3.4],[76,57,46,38,30,19,11,3.5],
 [72,57,46,41,33,24,17,4],[60,49,40,36,29,21,12,3.4],
 [47,39,34,31,23,15,10,3.4],[35,31,27,25,22,17,10,3.3]],1):
 cambium(W[f'B{i:02}'],np.array(rr)*.001)
# Smooth the earlier angular welded shoulder without changing the source joint topology.
if not W['B01'].modifiers:
 m=W['B01'].modifiers.new('Soft collar | welded side','SUBSURF');m.levels=2;m.render_levels=2
# Flute the wood at centimetre scale; object coordinates before the shared bend keep it fixed on the trunk.
for name,gain,scale in [('TRUNK',.012,.169),('B01',.0022,.075),('B02',.003,.086),('B03',.0024,.082),('B04',.0025,.069),('B05',.0022,.067),('B06',.0021,.061),('B07',.0017,.053),('B08',.0015,.052)]:
 o=W[name];tex=D.textures.new('Bark grain | '+name,'CLOUDS');tex.noise_scale=scale;tex.noise_depth=2
 mod=o.modifiers.new('Uneven cambium','DISPLACE');mod.texture=tex;mod.strength=gain;mod.mid_level=.5;mod.texture_coords='LOCAL'
 n,w=pith(o);vg=o.vertex_groups.new(name='Cork | old rings')
 for j in range(n):
  amount=([0,.08,.38,.93,1,.82,.73,.57,.36,.03] if name=='TRUNK'else[.12,1,.82,.7,.5,.29,.18,0])[j]
  vg.add(list(range(j*w,(j+1)*w)),amount,'REPLACE')
 mod.vertex_group=vg.name
 for f,amp in [(1,0.),(40,0.),(74,.22),(138,.69),(225,1.)]:
  mod.strength=amp*gain;mod.keyframe_insert('strength',frame=f)
# The new growth fans originally used abrupt, over-wide, flat basal rings. Feather them inside
# each pre-existing shoulder and taper at the first metre, without disturbing any axial coordinate.
for ob in D.collections['06 | Sweeping lateral fans'].objects:
 root=json.loads(ob['axis_table'])[0];p=ob['parent_id'];start,w,n,station=root[1],root[2],root[3],root[5]
 radius=W[p]['radius_design_mm'][station]*.001
 ks=ob.data.shape_keys.key_blocks
 a=cdata(ks[-1])[:w];before=np.linalg.norm(a-a.mean(0),axis=1).mean()
 target=radius*.939/before
 for k in ks:
  arr=cdata(k);a=arr[:n*w].reshape(n,w,3);centre=a.mean(1)[:,None,:]
  ratio=1+(target-1)*np.array([exp(-j/6.)for j in range(n)])[:,None,None]
  a[:]=centre+(a-centre)*ratio;k.data.foreach_set('co',arr.astype('f').ravel())
 ob.data.update()
# A single native deformation cage across all biological parts. No independent branch swaying:
# the tips and their spurs use exactly the same moving field as the wood that carries them.
C=D.collections.new('09 | Shared crown and wind controls');S.collection.children.link(C)
lat=D.lattices.new('Elastic field | rooted at the flare');rig=D.objects.new('Wind | prevailing breeze and crown habit',lat);C.objects.link(rig)
lat.points_u=13;lat.points_v=13;lat.points_w=20
lat.interpolation_type_u=lat.interpolation_type_v=lat.interpolation_type_w='KEY_BSPLINE'
grid=np.array([v.co_deform[:]for v in lat.points])
fac=np.array([8.72,8.72,9.50])/np.ptp(grid,axis=0);rig.scale=fac;rig.location=(0,0,3.75)
rig.hide_render=True;rig.hide_select=False;rig.show_in_front=True;rig.display_type='WIRE'
rig.shape_key_add(name='Unbent | source space',from_mix=False)
Z=V((0,0,1));rad=radians(41);right=V((cos(rad),sin(rad),0));front=right.cross(Z)
dirs=[right,front,Z]
def convert(*ds):return sum((np.array(s)*v for s,v in zip(dirs,ds)),np.zeros(3))
def pose(k,p):
 x,y,z=[d.dot(p)for d in dirs]
 a=math.hypot(x,y);root=smooth((z-.21)/1.52);high=smooth((z-1.7)/3.75)
 tip=smooth((a-.19)/2.49);canopy=high*(.16+.84*tip)
 if k==0:
  # Old trunk leans away from a shade line and rights itself. The crown spreads asymmetrically,
  # carrying more weight on its west side than at the young centre.
  u=.115*exp(-((z-1.04)/.55)**2)-.105*exp(-((z-2.27)/.59)**2)+.081*exp(-((z-3.70)/.67)**2)-.155*exp(-((z-5.68)/.94)**2)
  dx=u+.086*x*high+.10*high*sin(2.35*y+.63*z)+.174*tip*sin(2.17*z+1.6*x+.9*y)
  dy=.078*sin(2.5*z+.11)+.123*high*cos(x*2.6+y+z)+.17*tip*cos(1.11*z-2*y)
  dz=high*(.221*sin(x*2.25+y*.61+z*.83)+.108*cos(1.21*y-1.52*x+z*2.2))-.246*tip+.092*high*exp(-((x+1)/.6)**2)
  # Keep the low, front-left arm above the approved profile name and tabs.
  dz+=.194*exp(-((x+1.17)/1.38)**2-((z-4.84)/1.26)**2)*smooth((y+.1)/1.1)
  return root*convert(dx,dy,dz)
 bend=canopy+.154*high+.033*root
 if k==1:return bend*convert(.082+.026*z/7.,.021,-.012*x)
 if k==2:return bend*convert(.054*sin(x+z*.64-y),.036*cos(.63*y+z),.041*sin(.78*y+z))
 if k==3:return canopy*convert(.048*cos(1.74*y+.68*z),-.035*sin(1.19*x+.72*z),.047*cos(1.5*x-y))
 if k==4:return canopy*convert(.031*sin(2.1*x+.46*z),.041*sin(1.4*y+z),.019*cos(2.4*y-z))
 return canopy*convert(.07*x,-.021*y,-.095*(.76+.24*cos(2*y)))
for idx,title in enumerate(['01 | Open-grown habit','02 | Prevailing wind','03 | Delayed shoulders','04 | Outer sprays','05 | Counter-current','06 | Seasonal weight']):
 k=rig.shape_key_add(name=title,from_mix=False)
 for q,v in zip(k.data,grid):
  p=V(v*fac+np.array(rig.location));q.co=v+pose(idx,p)/fac
 if idx==0:k.value=1;continue
 k.slider_min=-1.;k.slider_max=1.
 for f in list(range(1,761,4))+[760]:
  wave=.66+.15*sin(f*.021)+.16*sin(f*.07+1)
  value=[0,wave*(.58*sin(f*.076)+.33*sin(f*.042+.81)+.08),wave*sin(f*.099+.41),wave*cos(f*.146+1),wave*sin(f*.185+2.55),0][idx]
  if idx==5:
   t=next(((f-g)/z for g,z in [(-38,104),(67,104),(172,104),(277,107),(385,240),(626,240)]if 0<=f-g<=z),0)
   value=(.36*exp(-((t-.20)/.073)**2)+.93*smooth((t-.26)/.19)*smooth((.912-t)/.22))*smooth((f-90)/175)
  k.value=value;k.keyframe_insert('value',frame=f)
for curve in lat.shape_keys.animation_data.action.fcurves:
 for pt in curve.keyframe_points:
  pt.interpolation='BEZIER';pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
rig['guide']='Six poses. 01 shapes the open-grown tree; 02–05 cross the branches at different speeds; 06 is the weight of flowers and leaves. Reduce curves in Graph Editor to calm the movement.'
S.frame_set(440);bpy.context.view_layer.update();counter=0
for c in D.collections:
 if not c.name.startswith(('01 Woody','02 |','03 |','04 |','05 |','06 |','07 |')):continue
 for ob in c.objects:
  if ob.type!='MESH':continue
  md=ob.modifiers.new('Crown field | rooted breeze','LATTICE');md.object=rig
  # Move the origins of instances before the actual seasonal geometry nodes evaluate.
  if ob.modifiers[0].type=='NODES':ob.modifiers.move(len(ob.modifiers)-1,0)
  counter+=1
rig.hide_set(True)
S['field_members']=counter
print('CROWN',counter,rig.scale[:],flush=True)
# Bark age and two independent scales of relief. Keep the inherited lenticel seam graph,
# temper its repeated pale streaks and break it up with local lichen.
def speaker(ma):
 ns=ma.node_tree.nodes;wire=ma.node_tree.links.new
 bs=next(q for q in ns if q.type=='BSDF_PRINCIPLED')
 def nd(kind,x,y,label=''):
  n=ns.new(kind);n.location=(bs.location.x-1500+210*x,bs.location.y+1450+y*350);n.label=label;return n
 def ramp(inp,stops,x,y,title):
  ob=nd('ShaderNodeValToRGB',x,y,title);rr=ob.color_ramp;wire(inp,ob.inputs[0])
  for j,(p,c)in enumerate(stops):
   el=rr.elements[j]if j<2 else rr.elements.new(p)
   el.position=p;el.color=(*c,1.)
  return ob.outputs[0]
 def scaled(inp,fac,x,y,title):
  v=nd('ShaderNodeVectorMath',x,y,title);v.operation='MULTIPLY'
  wire(inp,v.inputs[0]);v.inputs[1].default_value=fac;return v.outputs[0]
 def tex(inp,x,y,size,detail,rough):
  ob=nd('ShaderNodeTexNoise',x,y,'Fractured grain');wire(inp,ob.inputs[0])
  ob.inputs['Detail'].default_value=detail;ob.inputs['Scale'].default_value=size;ob.inputs['Roughness'].default_value=rough
  return ob.outputs[0]
 def tint(a,b,f,x,y,label,style='MIX'):
  q=nd('ShaderNodeMixRGB',x,y,label);q.blend_type=style
  for j,value in enumerate([f,a,b]):
   if hasattr(value,'node'):wire(value,q.inputs[j])
   else:q.inputs[j].default_value=value
  return q.outputs[0]
 return bs,ns,wire,nd,ramp,scaled,tex,tint
for idx,name in enumerate(['TRUNK','B02','B02.2']):
 bs,ns,wire,nd,ramp,scaled,tex,tint=speaker(W[name].active_material)
 bs.inputs['Roughness'].default_value=.71;bs.inputs['Specular IOR Level'].default_value=.185
 for n in ns:
  if n.label=='Chalk edge':n.inputs[1].default_value=[.259,.214,.129][idx]
 raw=bs.inputs[0].links[0].from_socket
 tc=nd('ShaderNodeTexCoord',-1,2,'Local bark space')
 base=tc.outputs['Object']
 broad=tex(base,0,2,1.4,5.5,.63)
 bark=ramp(broad,[(.23,(.24,.16,.17)),(.56,(.72,.65,.62)),(.7,(1.06,.97,.82))],1.3,2,'Mature cherry mahogany')
 old=tint(raw,bark,.76,4,1.6,'Underbark variation','MULTIPLY')
 cork=tex(scaled(base,(47,52,9),0,4,'Cork fibres'),1,4,1.5,5.2,.68)
 lines=ramp(cork,[(.385,(.79,.79,.79)),(.426,(.07,.07,.07)),(.54,(0,0,0))],2.2,4,'Growth furrows')
 old=tint(old,(.021,.014,.012,1),lines,5.3,3.65,'Narrow fissures')
 patches=tex(base,1,6,4.6,6.6,.73)
 flags=ramp(patches,[(.604,(0,)*3),(.642,(.52,)*3),(.674,(.74,)*3)],2.2,6,'Lichen boundaries')
 flecks=tex(base,3.5,6,157,2.4,.54)
 grey=ramp(flecks,[(.28,(.066,.052,.034)),(.6,(.228,.221,.147)),(.81,(.307,.348,.23))],4.7,6,'Pollen and grey-green lichen')
 aged=tint(old,grey,flags,6.4,6,'A light patina')
 wire(aged,bs.inputs[0])
 bump=nd('ShaderNodeBump',6.9,3.72,'Dry periderm')
 bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.0014
 wire(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal']);wire(cork,bump.inputs['Height']);wire(bump.outputs[0],bs.inputs['Normal'])
# Slight size, opening and abscission differences across a common thermal map.
# Related buds on the same twig share the same local wave of colour.
for c in [D.collections[k]for k in ['04 | Flowers and leaves','05 | Windfall','07 | New umbel and leaf stations']]:
 for ob in c.objects:
  a=ob.data.attributes
  if 'microclimate'not in a:continue
  count=len(ob.data.vertices);v=np.zeros(3*count,'f');ob.data.vertices.foreach_get('co',v)
  x,y,z=v.reshape(-1,3).T;wave=.011*np.sin(2.75*x+z*1.9)+.012*np.cos(1.87*y-1.46*z)+.008*np.sin(5.5*y+1.52*x-2*z)
  phase=np.zeros(count,'f');a['microclimate'].data.foreach_get('value',phase);phase=np.clip(.872*phase+wave,-.064,.064)
  a['microclimate'].data.foreach_set('value',phase.astype('f'))
  size=np.zeros(count,'f');a['size_m'].data.foreach_get('value',size)
  shift=(.977+.077*np.sin(3.48*x+1.67*z)+.078*np.cos(y*3.29-.71*z)+.036*np.sin(5.51*z+2.95*y)) 
  a['size_m'].data.foreach_set('value',(size*shift).astype('f'));ob.data.update()
# Fine sprays, not rigid flat fans. Petal and leaf charts are taken directly from the previous close-up.
for b in D.collections['C | Pedicel and flower templates'].objects:
 b.modifiers[0].render_levels=1
# One directional morning sky with a broad, softer rim, avoiding overexposure along the highest forks.
sun=D.objects['West sun'];sun.data.energy=4.25;sun.data.angle=.092;sun.data.color=(1.,.89,.76)
sun.location=right*-5.45-front*1.68+Z*7.74
sun.rotation_euler=(V((0,0,1.20))-sun.location).to_track_quat('-Z','Y').to_euler()
for n,g in [('Blue sky fill',75),('Fine translucent rim',516),('Broad side daylight',242)]:
 o=D.objects[n];o.data.energy=g;o.data.size*=1.48
S.world.color=(.349,.427,.545)
S.view_settings.exposure=.30
# The same non-shipping matte floor, now a softly graduated out-of-focus garden backdrop.
m=D.objects['Neutral matte ground'].active_material
bs,ns,wire,nd,ramp,scaled,tex,tint=speaker(m)
pos=nd('ShaderNodeNewGeometry',-4,3,'World sample').outputs[0]
mult=scaled(pos,(.72,.58,.1),-3,2,'Long shade')
wide=tex(mult,-2,2,.139,2.1,.49);detail=tex(mult,-2,4,.51,1.25,.53)
color=tint(wide,detail,.206,-1,4,'Shallow dapple')
shadows=ramp(color,[(.16,(.037,.056,.045)),(.42,(.066,.112,.094)),(.56,(.124,.179,.137)),(.715,(.237,.287,.201)),(.83,(.434,.476,.303))],.5,4,'Soft woodland middle distance')
dist=nd('ShaderNodeVectorMath',-2,1,'Distance to collar');dist.operation='LENGTH';wire(pos,dist.inputs[0])
def mapv(q,low,hi,x,y):
 v=nd('ShaderNodeMapRange',x,y);v.interpolation_type='SMOOTHSTEP';v.clamp=True;wire(q,v.inputs[0]);v.inputs[1].default_value=low;v.inputs[2].default_value=hi;return v.outputs[0]
far=mapv(dist.outputs['Value'],34.,97.,1,1)
sky=tint(shadows,(.413,.531,.515,1.),far,3,3,'Morning air')
near=mapv(dist.outputs['Value'],1.5,13.3,3,1)
under=bs.inputs[0].links[0].from_socket
middle=tint(under,(.0733,.102,.058,1.),.702,3,5,'Shaded grass')
ground=tint(middle,(.015,.022,.013,1.),near,4.4,3,'Ground recedes')
wire(ground,bs.inputs[0]);wire(sky,bs.inputs['Emission Color']);wire(near,bs.inputs['Emission Strength'])
# Perspective-aware meadow. A distant, defocused bank sits behind the tree, not on its silhouette.
# Project the depth along the whole-tree camera so the woodland texture does not smear into stripes.
source_pos=nd('ShaderNodeVectorRotate',-4,10,'Studio view axis')
source_pos.rotation_type='Z_AXIS';source_pos.inputs['Angle'].default_value=-rad
wire(pos,source_pos.inputs['Vector'])
projected=scaled(source_pos.outputs[0],(.478,.056,1),-3,10,'Compress depth')
river=tex(projected,-2,10,.776,1.8,.57);cloud=tex(projected,-2,12,.241,2.3,.58)
bokeh=nd('ShaderNodeTexVoronoi',-2,14,'Soft defocused sky gaps');bokeh.feature='F1';bokeh.inputs['Scale'].default_value=4.12;wire(projected,bokeh.inputs['Vector'])
spots=ramp(bokeh.outputs[0],[(.111,(.87,)*3),(.44,(.06,)*3)],0,14,'Shafts of light')
low=tint(river,cloud,.54,0,12,'Bank of trees')
soft=tint(low,spots,.078,2,13,'Openings')
green=ramp(soft,[(.215,(.027,.045,.037)),(.39,(.04,.073,.066)),(.52,(.056,.096,.082)),(.60,(.105,.146,.115)),(.766,(.23,.25,.161))],3,13,'Distant crowns')
air=mapv(dist.outputs['Value'],32,99,4,10)
sky=tint(green,(.107,.185,.21,1.),air,5,13,'Rising mist')
bright=mapv(dist.outputs['Value'],86.,132.,4,15)
row=tint(sky,(.211,.297,.364,1.),bright,7,13,'Veiled sky')
wire(row,bs.inputs['Emission Color'])
# A local, low-cost, removable meadow for the full specimen. The phone study still imports the
# original approved Verge foreground in place of collection 80; the foreground master is never edited.
plant=tex(projected,1,8,1.84,4.5,.63)
groundt=ramp(plant,[(.217,(.013,.021,.009)),(.53,(.040,.060,.011)),(.77,(.095,.119,.032))],2,8,'Ground between grasses')
close=mapv(dist.outputs['Value'],2.35,9.35,4,8)
wire(tint(groundt,ground,close,6,8,'Shaded ground'),bs.inputs[0])
# Take variations of the earlier small field clumps and flatten them into one instancing patch.
import random
rng=random.Random(61216)
floor=D.collections['80 | Removable ground and forest litter']
herb=D.objects['Short grasses at the drip line']
for i,mat in enumerate(herb.data.materials):
 r,g,b,_=mat.diffuse_color;rgba=(r*.593,g*.815,b*.782,1.)
 mat.diffuse_color=rgba;mat.node_tree.nodes['Principled BSDF'].inputs[0].default_value=rgba
for kind in range(4):
 vertices=[];faces=[];mm=[]
 for j in range(215):
  ax=V((rng.uniform(-.32,.32),rng.uniform(-.30,.30),0))
  for k in range(rng.randint(3,7)):
   c=rng.randrange(6);ix=len(vertices);jj=rng.randrange(len(herb.data.vertices)//5)*5
   blade=[v.co.copy()for v in herb.data.vertices[jj:jj+5]];root=.5*(blade[0]+blade[1]);w=rng.uniform(1.02,1.97)
   for b in blade:
    off=(b-root)*w;off.z*=.91
    vertices.append(ax+off)
   faces.extend([(ix,ix+1,ix+2,ix+3),(ix+3,ix+2,ix+4)]);mm+=[c,c]
 ground=D.meshes.new('Grass sward | %d'%kind);ground.from_pydata(vertices,[],faces)
 for ma in herb.data.materials:ground.materials.append(ma)
 ground.polygons.foreach_set('material_index',np.asarray(mm,'i'))
 ground.polygons.foreach_set('use_smooth',np.ones(len(mm),'?'))
 for i in range(-9,10):
  for j in range(-5,18):
   if (i+19*j)%4!=kind:continue
   x=i*.548+rng.uniform(-.091,.091);y=j*.568+rng.uniform(-.096,.096)
   if math.hypot(x,y)<.74:continue
   o=D.objects.new(f'Sward {i:02d} {j:02d}',ground);floor.objects.link(o)
   o.location=right*x+front*y-Z*.0019
   o.rotation_euler.z=rad+pi*.5*rng.randint(0,3)+rng.uniform(-.36,.36)
   o.scale=(rng.uniform(.97,1.16),rng.uniform(1.,1.22),rng.uniform(.62,1.07))
# Integrate the backlit edges and keep shaded bark readable at handheld size.
O=D.objects['Broad side daylight'];O.data.energy=445;O.location=right*(-3.61)+front*3.2+Z*6.45
O.rotation_euler=(Z*3.57-O.location).to_track_quat('-Z','Y').to_euler()
S.world.color=(.389,.459,.516);S.view_settings.exposure=.48
sun.data.energy=4.49;sun.data.angle=.154;sun.data.color=(1.,.91,.81)
# The new native study has an extra degree of fine control on direct sunlight and graded backdrop.

# Autumn release begins a little earlier, while a few late green leaves still hold.
# Keep the real organ origins and original phase inputs; extend the time in air.
for ix in ('04','05','06','07'):
 ng=next(x for x in D.node_groups if x.name.startswith('Yoshino • '+ix+' •'))
 ispetal=ix=='05'
 for q in ng.nodes:
  if q.type=='MAP_RANGE':
   a,b=[round(x.default_value,3)for x in q.inputs[1:3]]
   if (a,b)==(.849,.916):q.inputs[1].default_value=.821;q.inputs[2].default_value=.921;q.label='Longer glide • leaves'
   if (a,b)==(.275,.371):q.inputs[2].default_value=.403;q.label='Longer glide • petals'
  if q.type=='MATH'and q.operation=='MULTIPLY' and not q.inputs[1].is_linked:
   x=round(q.inputs[1].default_value,4)
   if x==.011:q.inputs[1].default_value=.033
   if x==.113:q.inputs[1].default_value=.177 if ispetal else .132
   if x==.073:q.inputs[1].default_value=.11
   if x==.81:q.inputs[1].default_value=.968 if ispetal else .86
  if q.type=='MATH'and q.operation=='ADD'and not q.inputs[0].is_linked:
   x=round(q.inputs[0].default_value,4)
   if x==.009:q.inputs[0].default_value=.034
   if x==.026:q.inputs[0].default_value=.043
# Light and shade in the meadow come from one common world field rather than the tile repeat.
for ma in herb.data.materials:
 g,gn,gw,nn,cr,sc,tx,tn=speaker(ma)
 x=nn('ShaderNodeNewGeometry',0,0,'Meadow position').outputs[0]
 cloud=tx(x,1,0,.89,3.8,.67)
 wash=cr(cloud,[(.24,(.19,.29,.32)),(.51,(.51,.69,.56)),(.79,(1.24,1.19,.54))],3,0,'Sun passing through foliage')
 gw(tn(tuple(g.inputs[0].default_value),wash,.86,5,0,'Uneven shade','MULTIPLY'),g.inputs[0])
for ob in floor.objects:
 if not ob.name.startswith('Sward '):continue
 x=ob.location.dot(right);y=ob.location.dot(front)
 ob.scale.z*=.84+.119*math.cos(x*1.39+y+.1)+.095*math.sin(x*.59+y*1.34)
 if y<-.7:
  ob.location-=front*.55*(.93+.59*math.cos(x*1.37)+.83*math.sin(x*.71))
  ob.scale.y*=1.42;ob.scale.x*=1.28
# Fine strands near the original collar stay distinct from the shaded lawn around them.
herb.scale.z=.74

# Seasonal drop in staggered cohorts. Lower exposed stations let go earlier than sheltered spurs.
for code in ('04','06','07'):
 ng=next(x for x in D.node_groups if x.name.startswith('Yoshino • '+code+' •'))
 ns=ng.nodes;ns['Math.014'].inputs[1].default_value=.214
 ns['Map Range.004'].inputs[1].default_value=.788;ns['Map Range.004'].inputs[2].default_value=.864
 ns['Math.017'].inputs[0].default_value=.887
 ns['Math.016'].inputs[1].default_value=.029
# A loose petal needs its own throat-to-tip chart. Without one it samples the rosy throat alone.
for ob in D.collections['E | Petal fall'].objects:
 ch=ob.data.attributes.new('Blade and petal chart','FLOAT_VECTOR','POINT')
 for j,v in enumerate(ob.data.vertices):
  row,column=divmod(j,5);ch.data[j].vector=(column*.25,.2+row*.2,0)
 if len(ob.data.vertices)==25:
  v=ob.data.vertices;v[22].co=v[22].co.lerp(v[2].co,.149)
 md=ob.modifiers.new('Petal edge','SUBSURF');md.levels=1;md.render_levels=1
# A sampled release per cluster rather than thousands of identical petals landing in unison.
ng=next(x for x in D.node_groups if x.name.startswith('Yoshino • 05 •'))
ns=ng.nodes;wire=ng.links.new
ins=next(n for n in ns if n.type=='INSTANCE_ON_POINTS')
def prob(tag,typ,x,y):
 q=ns.new(typ);q.location=(ins.location.x+x,ins.location.y+y);q.label=tag;return q
slt=prob('Independent station sample','GeometryNodeInputNamedAttribute',-1250,-1200);slt.data_type='FLOAT';slt.inputs['Name'].default_value='salt'
md=prob('Across pedicels','ShaderNodeMath',-980,-1200);md.operation='MULTIPLY';md.inputs[1].default_value=137.;wire(slt.outputs['Attribute'],md.inputs[0])
mod=prob('Local scatter','ShaderNodeMath',-760,-1200);mod.operation='FRACT';wire(md.outputs[0],mod.inputs[0])
cut=prob('Petals to the wind','ShaderNodeMath',-530,-1200);cut.operation='LESS_THAN';wire(mod.outputs[0],cut.inputs[0]);cut.inputs[1].default_value=.57
mask=prob('Visible airborne subset','FunctionNodeBooleanMath',-235,-1200);mask.operation='AND'
wire(ins.inputs['Selection'].links[0].from_socket,mask.inputs[0]);wire(cut.outputs[0],mask.inputs[1]);wire(mask.outputs[0],ins.inputs['Selection'])

# The authored calendar is accelerated. A short falling interval suits most blades at this rate;
# the few caught by a gust stay in the air longer. Keep their original release origins.
for code in ('04','06','07'):
 ng=next(x for x in D.node_groups if x.name.startswith('Yoshino • '+code+' •'));ns=ng.nodes;wire=ng.links.new
 ins=ns['Map Range.004'];ins.inputs[1].default_value=.81;ins.label='Variable flight • leaves'
 slt=ns['Named Attribute.003'];assert slt.inputs['Name'].default_value=='salt'
 last=slt.outputs['Attribute']
 for i,(operation,num,title)in enumerate([('MULTIPLY',151.431,'Independent blade'),('FRACT',0,'Local variation'),('POWER',9,'Caught by a gust'),('MULTIPLY',.055,'Long glide'),('ADD',.827,'Short fall')]):
  q=ns.new('ShaderNodeMath');q.operation=operation;q.label=title;q.location=(ins.location.x-1100+210*i,ins.location.y-2300)
  q.inputs[1].default_value=num;wire(last,q.inputs[0]);last=q.outputs[0]
 wire(last,ins.inputs[2])
 ns['Math.033'].inputs[0].default_value=.010;ns['Math.032'].inputs[1].default_value=.033
 ns['Math.017'].inputs[0].default_value=.892
 ng.nodes['Math.036'].inputs[1].default_value=.219
ng=next(x for x in D.node_groups if x.name.startswith('Yoshino • 05 •'))
ng.nodes['Math.019'].inputs[0].default_value=.016

# Reframe only the whole-tree lenses; keep all three approved profile placements intact.
S.camera.data.ortho_scale=9.92;S.camera.location.z+=.14
follow=D.objects['Yoshino | growing leader']
for fcurve in follow.data.animation_data.action.fcurves:
 if fcurve.data_path!='ortho_scale':continue
 for pt in fcurve.keyframe_points:pt.co[1]*=1.+.042*smooth((pt.co[0]-50)/135)
 fcurve.update()
for fcurve in follow.animation_data.action.fcurves:
 if fcurve.data_path=='location'and fcurve.array_index==2:
  for pt in fcurve.keyframe_points:pt.co[1]+=.14*smooth((pt.co[0]-45)/168)
  fcurve.update()
S.render.filepath='//Render/Yoshino-';S.cycles.samples=28
S['previous_hash']=sha(src);S['main_base']='a1aeabaf81e05645d8fa3157839e8dd11fdf00db'
S.name='Yoshino | Wind in the branches'
S['revision']='Fourth pass from 05-natural-profile/Blossom. The prior optional near-lens chart is now part of the main scene.'
S['controls']='Height and growth: 01, 06. Shared lattice: 09, unhide to select. Seasonal organs: 02–05 and 07. Remove collection 80 and use Film Transparent for alpha. Profile cameras retain prior masks and optics.'
d=D.texts['READ ME • Yoshino'];old=d.as_string();d.clear();d.write('YOSHINO   /   WIND IN THE BRANCHES\n\n'+S['revision']+'\n'+S['controls']+'\n'+rig['guide']+'\n\nPrevious art notes follow and refer to the earlier versions.\n\n'+old)
S.frame_set(440);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
