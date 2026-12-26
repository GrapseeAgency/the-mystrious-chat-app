"""Research-backed editable Blender organ geometry, no image planes."""
import bpy,math,random
from math import pi,sin,cos
from mathutils import Vector
from botanical_primitives import Soup,lin,slerp,material,node,link,ramp,texture_noise,shader_detail,tint_material
from season_handoff import folded_corolla_local
from leaf_fold_clock import leaf_fold_keys
from juvenile_node_coverage import GAP_GROUP
from cultivar_leaf_pigment import keys as cultivar_keys, gate as cultivar_gate, fleck as cultivar_fleck, DARKEST
def assign_key(key,keyseq):
 for f,v in keyseq:
  key.value=v;key.keyframe_insert('value',frame=f)
def assign_leaf_fold(key,bee,g,kind):
 # Basis is full-open; the alternate is contracted to 51% width.
 # Explicit auto-clamped handles prevent overshoot between these states.
 assign_key(key,leaf_fold_keys(bee,g,kind))
 ad=key.id_data.animation_data
 assert ad and ad.action
 curves=[f for f in ad.action.fcurves if f.data_path==key.path_from_id("value")]
 assert len(curves)==1
 for q in curves[0].keyframe_points:
  q.interpolation="BEZIER";q.handle_left_type="AUTO_CLAMPED";q.handle_right_type="AUTO_CLAMPED"
 curves[0].update()
def bark(slug,phase):
 bee=slug=='copper-beech'
 pal=(('4b514a','777d70','9b9b87','b0ada2') if bee else ('463c33','69584a','8b7966','b4a18a')) if phase==0 else (
      ('4e5242','696d57','8f8e72','998f75') if bee else ('50362f','704a3b','8f6351','a58068'))
 m,p,t=material(('Fagus' if bee else 'Cercis')+(' | old bark' if phase==0 else ' | young cane'),pal[1],.72 if bee else .78)
 tex=node(t,'ShaderNodeTexCoord',-870,270);world=tex.outputs['Object']
 broad=texture_noise(t,-650,100,.85 if bee else 2.8,3,world)
 c=ramp(t,-426,190,[(.17,pal[0]),(.42,pal[1]),(.69,pal[2]),(.86,pal[3])])
 link(t,broad.outputs['Fac'],c.inputs['Fac']);link(t,c.outputs['Color'],p.inputs['Base Color'])
 fine=texture_noise(t,-605,-140,43. if bee else 76.,2,world)
 b=shader_detail(t,p.inputs['Normal'],fine.outputs['Fac'],.12 if bee else .18,.006 if bee else .005)
 # Beech has fine short cross grain and lens-like lenticels, never
 # the dry furrowed plates of the mature Redbud.
 vv=node(t,'ShaderNodeVectorMath',-899,-215);vv.operation='MULTIPLY'
 link(t,world,vv.inputs[0]);vv.inputs[1].default_value=(1.5,1.5,8.4) if bee else (6.7,6.7,1.32)
 fine2=texture_noise(t,-625,-436,8.,2,vv.outputs[0]);n=node(t,'ShaderNodeBump',-365,-362)
 n.inputs['Distance'].default_value=.014 if bee else .019; n.inputs['Strength'].default_value=.066 if bee else .24
 link(t,fine2.outputs['Fac'],n.inputs['Height']);link(t,n.outputs['Normal'],b.inputs['Normal'])
 # Distinct scale and lenticel texture on the old wood. Redbud may show
 # fine irregular longitudinal bark scales; Fagus remains smooth gray.
 fleck=texture_noise(t,-650,-650,58 if bee else 31,3,world,.71)
 tint=ramp(t,-430,-635,[(.19,'787b72' if bee else '67564a'),(.39,'9da195' if bee else '897763'),(.63,'c8c9b7' if bee else 'c1ad96'),(.82,'d7d6c6' if bee else 'ddc9ac')]);link(t,fleck.outputs['Fac'],tint.inputs['Fac'])
 blend=node(t,'ShaderNodeMixRGB',-185,203);blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.20 if bee else .31;link(t,c.outputs['Color'],blend.inputs[1]);link(t,tint.outputs['Color'],blend.inputs[2]);link(t,blend.outputs['Color'],p.inputs['Base Color'])
 micro=node(t,'ShaderNodeBump',-170,-565);micro.inputs['Strength'].default_value=.12 if bee else .24;micro.inputs['Distance'].default_value=.0014 if bee else .0032;link(t,fleck.outputs['Fac'],micro.inputs['Height']);link(t,micro.outputs['Normal'],n.inputs['Normal'])
 if not bee and phase==0:
  # Warped distance-to-edge micro-scale breaks, muted rather than printed
  # cellular polygons. Ridge scale is millimetres on the measured trunk.
  warp=texture_noise(t,-1050,-835,8.2,3,world,.70);scale=node(t,'ShaderNodeVectorMath',-862,-839);scale.operation='SCALE';link(t,warp.outputs['Color'],scale.inputs[0]);scale.inputs['Scale'].default_value=.025
  detail_coord=node(t,'ShaderNodeVectorMath',-682,-832);detail_coord.operation='ADD';link(t,world,detail_coord.inputs[0]);link(t,scale.outputs[0],detail_coord.inputs[1]);stretch=node(t,'ShaderNodeVectorMath',-510,-830);stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1.65,1.65,.57);link(t,detail_coord.outputs[0],stretch.inputs[0]);cells=node(t,'ShaderNodeTexVoronoi',-327,-832);cells.feature='DISTANCE_TO_EDGE';cells.inputs['Scale'].default_value=31.;link(t,stretch.outputs[0],cells.inputs['Vector'])
  seam=ramp(t,-98,-827,[(.0,'756653'),(.055,'91806e'),(.18,'c8b6a0'),(.43,'e0d2bb')]);link(t,cells.outputs['Distance'],seam.inputs['Fac']);shade=node(t,'ShaderNodeMixRGB',91,200);shade.blend_type='MULTIPLY';shade.inputs[0].default_value=.30;link(t,blend.outputs[0],shade.inputs[1]);link(t,seam.outputs['Color'],shade.inputs[2]);link(t,shade.outputs['Color'],p.inputs['Base Color'])
  plate=node(t,'ShaderNodeBump',130,-559);plate.inputs['Strength'].default_value=.16;plate.inputs['Distance'].default_value=.0015;link(t,cells.outputs['Distance'],plate.inputs['Height']);link(t,plate.outputs['Normal'],micro.inputs['Normal'])
  # Root/fork actual C3.1.2 review: prior fine texture is too uniform at
  # this scale. Use real local branch-ring coordinates, not world-Z
  # stripes across oblique forks, no displacement or enlarged bark.
  local=node(t,'ShaderNodeAttribute',-1850,-1050);local.attribute_name='Bark local axial grain coordinates';local.attribute_type='GEOMETRY'
  graincoord=local.outputs['Vector']
  jitter=texture_noise(t,-1640,-1080,13.,3,graincoord,.72)
  gain=node(t,'ShaderNodeVectorMath',-1420,-1030);gain.operation='SCALE';link(t,jitter.outputs['Color'],gain.inputs[0]);gain.inputs['Scale'].default_value=.006
  warpaxis=node(t,'ShaderNodeVectorMath',-1200,-1030);warpaxis.operation='ADD';link(t,graincoord,warpaxis.inputs[0]);link(t,gain.outputs[0],warpaxis.inputs[1])
  grain=node(t,'ShaderNodeVectorMath',-1000,-1040);grain.operation='MULTIPLY';link(t,warpaxis.outputs[0],grain.inputs[0]);grain.inputs[1].default_value=(74.,74.,20.)
  dc=node(t,'ShaderNodeTexVoronoi',-790,-1070);dc.feature='DISTANCE_TO_EDGE';dc.inputs['Scale'].default_value=1.;link(t,grain.outputs[0],dc.inputs['Vector'])
  aged=ramp(t,-560,-1090,[(.0,'55453d'),(.045,'756457'),(.145,'b5aa98'),(.32,'e0d6c8')]);link(t,dc.outputs['Distance'],aged.inputs['Fac'])
  mask=texture_noise(t,-790,-1330,9.,2,graincoord,.66)
  patch=ramp(t,-550,-1320,[(.19,'242424'),(.41,'909090'),(.72,'f5f5f5')]);link(t,mask.outputs['Fac'],patch.inputs['Fac'])
  amount=node(t,'ShaderNodeMath',-320,-1240);amount.operation='MULTIPLY';amount.inputs[1].default_value=.49;link(t,patch.outputs['Color'],amount.inputs[0])
  scales=node(t,'ShaderNodeMixRGB',-90,-970);scales.blend_type='MULTIPLY';link(t,amount.outputs[0],scales.inputs[0]);link(t,shade.outputs['Color'],scales.inputs[1]);link(t,aged.outputs['Color'],scales.inputs[2]);link(t,scales.outputs['Color'],p.inputs['Base Color'])
  localbump=node(t,'ShaderNodeBump',160,-980);localbump.label='Subtle local axial plate relief; age-gated';localbump.inputs['Strength'].default_value=.27;localbump.inputs['Distance'].default_value=.0024
  link(t,dc.outputs['Distance'],localbump.inputs['Height']);link(t,micro.outputs['Normal'],localbump.inputs['Normal']);link(t,localbump.outputs['Normal'],n.inputs['Normal'])

 return m
def age_aware_bark(slug,phase):
 """Old bark branch exactly retained; exterior young skin blended by
 actual source station emergence. No new anatomy/displacement model.
 """
 bee=slug=='copper-beech';m=bark(slug,phase);t=m.node_tree;p=t.nodes.get('Principled BSDF')
 assert len(p.inputs['Base Color'].links)==1 and len(p.inputs['Normal'].links)==1
 original_color=p.inputs['Base Color'].links[0].from_socket;original_normal=p.inputs['Normal'].links[0].from_socket
 rough=float(p.inputs['Roughness'].default_value);assert not p.inputs['Roughness'].is_linked
 old_bumps=[n for n in t.nodes if n.bl_idname=='ShaderNodeBump']
 def math0(op,a,b=None,label=''):
  n0=node(t,'ShaderNodeMath',-1500+len(t.nodes)%7*175,800-len(t.nodes)%4*160);n0.operation=op;n0.label=label
  for i,v in enumerate((a,b)):
   if v is None:continue
   if isinstance(v,bpy.types.NodeSocket):link(t,v,n0.inputs[i])
   else:n0.inputs[i].default_value=float(v)
  return n0.outputs[0]
 def attr0(name):
  n0=node(t,'ShaderNodeAttribute',-1810,900-len(t.nodes)%4*160);n0.attribute_type='GEOMETRY';n0.attribute_name=name;n0.label=name;return n0.outputs['Fac']
 def mix0(f, a, b, label):
  n0=node(t,'ShaderNodeMixRGB',-50+len(t.nodes)%4*190,740-len(t.nodes)%3*150);n0.blend_type='MIX';n0.label=label
  for i,v in enumerate((f,a,b)):
   if isinstance(v,bpy.types.NodeSocket):link(t,v,n0.inputs[i])
   else:n0.inputs[i].default_value=v
  return n0.outputs[0]
 clock=node(t,'ShaderNodeValue',-1810,1210);clock.label='Local cambial age clock (editorial growth only; seasons hold mature age)'
 for f,v in ((1,1.),(282,282.),(672,282.)):
  clock.outputs[0].default_value=v;clock.outputs[0].keyframe_insert('default_value',frame=f)
 ad=t.animation_data
 assert ad and ad.action
 for curve in ad.action.fcurves:
  for q in curve.keyframe_points:q.interpolation='LINEAR'
 start=attr0('Bark maturation starts at');duration=attr0('Bark maturation span')
 raw=math0('DIVIDE',math0('SUBTRACT',clock.outputs[0],start),duration)
 u=math0('MINIMUM',1.,math0('MAXIMUM',0.,raw))
 old=math0('MULTIPLY',math0('MULTIPLY',u,u),math0('SUBTRACT',3.,math0('MULTIPLY',2.,u)),'Smooth age-conditioned old bark weight')
 root=math0('MINIMUM',1.,math0('MAXIMUM',0.,attr0('Bark root tissue weight')))
 # Reference-calibrated exterior hues; thin young Fagus is light
 # warm brown-gray, young Cercis smooth reddish brown-gray. No orange
 # inner bark patches on healthy young exterior. Muted buried-root color.
 pal=('686356','8a8172','aaa08d','bbb19f') if bee else ('5c433b','825f50','a3826d','b79b86')
 rootpal=('534b40','776b58','928674','a29581') if bee else ('4e4036','735a49','967c68','a98d76')
 tc=node(t,'ShaderNodeTexCoord',-1790,390);world=tc.outputs['Object'];grain=texture_noise(t,-1560,395,18. if bee else 23.,2,world,.58)
 smooth=ramp(t,-1300,410,[(.18,pal[0]),(.42,pal[1]),(.66,pal[2]),(.85,pal[3])]);link(t,grain.outputs['Fac'],smooth.inputs['Fac'])
 soil=ramp(t,-1300,180,[(.18,rootpal[0]),(.42,rootpal[1]),(.66,rootpal[2]),(.85,rootpal[3])]);link(t,grain.outputs['Fac'],soil.inputs['Fac'])
 juvenile=mix0(root,smooth.outputs['Color'],soil.outputs['Color'],'Root/juvenile smooth exterior skin')
 # Sparse weak lenticel-like tonal flecks rather than coarse scales
 # or deeply cut patterned bumps. Genuine twig texture fits centimeters.
 stretch=node(t,'ShaderNodeVectorMath',-1600,-20);stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1.,1.,2.3);link(t,world,stretch.inputs[0])
 fleck=texture_noise(t,-1360,-20,112. if bee else 142.,2,stretch.outputs[0],.63)
 light=ramp(t,-1130,-35,[(.0,'000000'),(.64,'000000'),(.80,'ffffff')]);link(t,fleck.outputs['Fac'],light.inputs['Fac'])
 lightfac=math0('MULTIPLY',light.outputs['Color'],.085 if bee else .11)
 juvenile=mix0(lightfac,juvenile,lin('c2b9a8' if bee else 'bda191'),'Subtle low-contrast lenticels')
 # At old=1 the original mature color, roughness and every original
 # bump strength are unchanged. At old=0 every mature bump is zero.
 out=mix0(old,juvenile,original_color,'Continuous juvenile-to-mature exterior pigment')
 t.links.remove(p.inputs['Base Color'].links[0]);link(t,out,p.inputs['Base Color'])
 yr=math0('ADD',.64 if bee else .61,math0('MULTIPLY',root,.08))
 rr=math0('ADD',yr,math0('MULTIPLY',old,math0('SUBTRACT',rough,yr)));link(t,rr,p.inputs['Roughness'])
 for b in old_bumps:
  assert not b.inputs['Strength'].is_linked
  v=float(b.inputs['Strength'].default_value);link(t,math0('MULTIPLY',v,old),b.inputs['Strength'])
 young=node(t,'ShaderNodeBump',540,-530);young.label='Smooth young skin, shallow microtexture only'
 young.inputs['Distance'].default_value=.00018 if bee else .00022
 link(t,math0('MULTIPLY',.105 if bee else .13,math0('SUBTRACT',1.,old)),young.inputs['Strength'])
 link(t,fleck.outputs['Fac'],young.inputs['Height']);link(t,original_normal,young.inputs['Normal'])
 t.links.remove(p.inputs['Normal'].links[0]);link(t,young.outputs['Normal'],p.inputs['Normal'])
 m['bark maturity']='Local modeled emergence + smooth material maturation; age holds at f282; ordinary protective exterior, not literal exposed phloem.'
 m['juvenile surface reference']='Fagus light warm brown-gray and smooth; Cercis smooth reddish brown-gray, older scaly surface. No internal bark anatomy claim.'
 return m

def cultivar_mature_pigment(t,old_phase,g):
 # Separate gated material layer on old adult leaf RGB only.  The old
 # precisely preserved phase continues to drive every untouched frame.
 # Generated texture is local to the anatomy; no white spots, rough bark
 # substitution, fake additional leaves, or world-translated texture.
 def continuous(socket,values):
  for f,v in values:
   socket.default_value=v;socket.keyframe_insert('default_value',frame=f)
  ad=t.animation_data;assert ad and ad.action
  path=socket.path_from_id('default_value')
  curves=[x for x in ad.action.fcurves if x.data_path==path]
  assert len(curves)==(4 if hasattr(socket.default_value,'__len__') else 1)
  for x in curves:
   for k in x.keyframe_points:
    k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
   x.update()
 mature=node(t,'ShaderNodeRGB',-1430,-165);mature.label='JN2: apricot to yellow-green to lighter mature lime'
 continuous(mature.outputs[0],[(f,lin(c)) for f,c in cultivar_keys(g)])
 weight=node(t,'ShaderNodeValue',-1420,-355);weight.label='Only earlier mature-leaf pigment adjustment; original before and after'
 continuous(weight.outputs[0],cultivar_gate(g))
 fleck=node(t,'ShaderNodeValue',-1420,-540);fleck.label='Gradual darker green mature lamina speckling'
 continuous(fleck.outputs[0],cultivar_fleck(g))
 uv=node(t,'ShaderNodeTexCoord',-1420,-720)
 texture=texture_noise(t,-1230,-720,10.5+g*.72,2,uv.outputs['Generated'],.58)
 remap=node(t,'ShaderNodeMapRange',-1000,-710);remap.label='Subtle irregular flecks on each physically existing blade'
 remap.clamp=True;remap.inputs['From Min'].default_value=.43;remap.inputs['From Max'].default_value=.72;remap.inputs['To Min'].default_value=0.;remap.inputs['To Max'].default_value=1.
 link(t,texture.outputs['Fac'],remap.inputs['Value'])
 mod=node(t,'ShaderNodeMath',-805,-530);mod.operation='MULTIPLY';link(t,remap.outputs['Result'],mod.inputs[0]);link(t,fleck.outputs[0],mod.inputs[1])
 spot=node(t,'ShaderNodeMixRGB',-825,-355);spot.blend_type='MIX';spot.label='Green modulation within mature yellow-green lamina, not painted white spots'
 link(t,mod.outputs[0],spot.inputs[0]);link(t,mature.outputs[0],spot.inputs[1]);spot.inputs[2].default_value=lin(DARKEST[g])
 gate=node(t,'ShaderNodeMixRGB',-575,-165);gate.label='Additive cultivar pigment with exact old season outside selected gate';gate.blend_type='MIX'
 link(t,weight.outputs[0],gate.inputs[0]);link(t,old_phase,gate.inputs[1]);link(t,spot.outputs[0],gate.inputs[2])
 return gate.outputs[0]

def leaf_shader(bee,g,nursery=False):
 if bee:
  base=('782e39','823b43','6e293b','973f49')[g];stops=[(1,'a75e57'),(352,'bc675c'),(393,base),(470,('76303f','642d3c','5c2634','86374b')[g]),
   (520,('774039','833f3b','733a34','955747')[g]),(574,('ac663b','ad733f','b4804c','b06a45')[g]),(626,'926544'),(672,'78563e')]
 else:
  base=('a98f37','b19336','b37e36','c36b3a')[g];off=g*7
  stops=[(1,'9c8037'),(393+off,'d48547'),(434+off,('b8a14e','d2aa49','db9b4a','e79650')[g]),
   (475+off,('77924c','a4a347','b5aa43','d89748')[g]),(525+off,('5f8240','789341','8b9a43','afaa4e')[g]),
   (566+off,'b49b4a'),(604+off,'bf8949'),(672,'856336')]
 if nursery:
  stops=[(1,'a37a62' if bee else 'a99954'),(35,'793d48' if bee else '87a15b'),(150,'773647' if bee else '77934c'),(252,'9c6646' if bee else 'a1a35c'),(280,'986e4c')]
 m,p,t=material(('Beech bronze lamina ' if bee else 'Redbud cordate lamina ')+('nursery' if nursery else str(g+1)),base,.44 if bee else .50)
 p.inputs['Subsurface Weight'].default_value=.025;p.inputs['Subsurface Scale'].default_value=.0013
 p.inputs['Coat Weight'].default_value=.12 if bee else .08;p.inputs['Coat Roughness'].default_value=.42
 attr=node(t,'ShaderNodeVertexColor',-710,150);attr.layer_name='Body tint'
 phase=node(t,'ShaderNodeRGB',-725,-15);phase.label='Independent seasonal pigment curve per leaf-age cohort'
 for f,c in stops:
  phase.outputs[0].default_value=lin(c);phase.outputs[0].keyframe_insert('default_value',frame=f)
 mix=node(t,'ShaderNodeMixRGB',-392,80);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.68
 pigment=phase.outputs[0] if bee or nursery else cultivar_mature_pigment(t,phase.outputs[0],g)
 link(t,pigment,mix.inputs[1]);link(t,attr.outputs['Color'],mix.inputs[2])
 link(t,mix.outputs[0],p.inputs['Base Color'])
 bs=node(t,'ShaderNodeBsdfTranslucent',-80,-46);link(t,mix.outputs[0],bs.inputs['Color'])
 blend=node(t,'ShaderNodeMixShader',288,54);blend.inputs[0].default_value=.21 if bee else .18
 link(t,p.outputs[0],blend.inputs[1]);link(t,bs.outputs[0],blend.inputs[2]);link(t,blend.outputs[0],t.nodes.get('Material Output').inputs['Surface'])
 return m
def slightly(a,b,v):return tuple(x+(y-x)*v for x,y in zip(a,b))
def blade_into(p,bee,root,heading,L,W,stem,variant,simple=False):
 """Veins stay part of a two-dimensional lamina on its true 3D petiole.
 Redbud has a cordate notch and divergent palmate primary veins. Beech is
 elliptic with an undulate ciliate edge and distinct paired side ribs."""
 R=Vector(root);d=Vector(heading).normalized()
 u=d.cross(Vector((0.,0.,1.)))
 if u.length<.014:u=Vector((1,0,0))
 u.normalize();v=u.cross(d).normalized()
 grids=(9 if simple else 16,7 if simple else 11)
 def shape(s,q,fold):
  # Left and right heart shoulders return toward the petiole base; the
  # central notch remains an actual silhouette, not a texture.
  bowed=math.sin(pi*s)**(.58 if bee else .53)
  if bee:width=W*bowed*(1.02-.14*s);y=stem+L*s
  else:
   width=W*bowed*(1.30-.62*s)
   y=stem+L*(s-.275*(abs(q)**1.85)*sin(pi*s*.94)*(1-s)**1.36)
  w=(1+.048*sin(18*s+variant+q*3.1)*(abs(q)**4)) if bee else (1+.016*sin(17*s+variant+q*2.1))
  zz=L*(.089*sin(pi*s)-.064*s**3+.051*sin(8*s+q*q)*abs(q)**2*sin(pi*s))
  if bee:zz+=L*.022*sin(s*46)*q*q*sin(pi*s)
  return R+u*(q*width*w*fold)+d*(y*(.86+.14*fold))+v*(zz+(1-fold)*L*(.125*s+.25*q*q*sin(pi*s)))
 colors=(lin('d8d0b7'),lin('fdf7e6'),lin('b5b58d'));grid=[]
 x,y=grids
 for i in range(x):
  s=i/(x-1);line=[]
  for j in range(y):
   q=(2*j/(y-1)-1)
   q=math.copysign(abs(q)**.93,q)
   c=slightly(colors[0],colors[1],max(0,min(.96,.42+.23*sin(4*s+variant)+.16*q+.13*sin(s*17+variant))))
   # Last tiny contour contraction avoids duplicate tip coordinates while
   # retaining a real apiculate point and width gradients.
   ss=min(.9996,max(.0004,s))
   line.append(p.pt(shape(ss,q,1.),c,shape(ss,q,.51)))
  grid.append(line)
 p.patch(grid)
 mid=shape(.001,0,1);p.tube([R,R.lerp(mid,.56)+v*.001,mid],[L*.013,L*.011,L*.0075],[colors[2],colors[1]],0,5,
     alt_points=[R,R.lerp(shape(.001,0,.51),.56)+v*.001,shape(.001,0,.51)])
 def vein(path,scale):
  s=[shape(t,q,1.)+v*.00033 for t,q in path];h=[shape(t,q,.51)+v*.00033 for t,q in path]
  p.tube(s,[L*scale*(1-i/len(path))+.00007 for i in range(len(path))], [colors[1],colors[2]],0,3,alt_points=h)
 if not simple:
  vein([(j/8,0.) for j in range(9)],.009)
  if bee:
   for j in range(1,8):
    b=.072+j*.101
    for sign in (-1,1):
     vein([(b,0.),(b+.036,.40*sign),(min(.987,b+.085),.81*sign),(min(.995,b+.103),.963*sign)],.0029)
   for hand in (-1,1):
    for j in range(1,13):
     s=j/14;a=shape(s,.985*hand,1.); tip=a+u*.0019*hand+v*.00065+d*.0013
     p.tube([a,tip],[.000102,.000026],[lin('c9b58a'),lin('e0cf9f')],0,3)
  else:
   for j in range(3):
    for sign in (-1,1):
     vein([(.003,0.),(.125+.035*j,.14*sign),(.27+.086*j,.47*sign),(.43+.149*j,.87*sign)],.0037)
def leaf(col,name,bee,g,mat,kind):
 r=random.Random(87393+g+(1200 if bee else 0));p=Soup()
 if 'spray' in kind:
  width=r.uniform(.38,.51)
  end=Vector((r.uniform(-.041,.041),width,r.uniform(.008,.07)))
  p.tube([(0,0,0),(.013,width*.49,.015),end],[.0041,.0029,.0011],[lin('756951'),lin('a88765')],0,5)
  for j in range(10):
   s=(j+.39)/10.;seat=Vector((0,0,0)).lerp(end,s)
   L=r.uniform(.078,.118);th=(1 if j%2==0 else -1)
   direction=(th*r.uniform(.52,.85),r.uniform(.38,.86),r.uniform(-.19,.20))
   blade_into(p,True,seat,direction,L,L*r.uniform(.33,.42),L*.12,g+j,True)
 else:
  L=r.uniform(.109,.142) if not bee else r.uniform(.083,.116)
  blade_into(p,bee,(0,0,0),(r.uniform(-.12,.12),1.,.12),L,L*(r.uniform(.48,.55) if not bee else r.uniform(.29,.37)),L*(.27 if not bee else .15),g)
 o,k=p.object(name,col,[mat],shape='Living lamina release / attached base')
 assign_leaf_fold(k,bee,g,kind)
 return o
def tissue(name,color,rough=.58,trans=.10):
 return tint_material(name,color,rough,.025,trans)
def redbud_clusters(col,j,petal,calyx):
 rng=random.Random(1903+j*103);p=Soup()
 for i in range((5,7,8)[j]):
  th=i*2.399963+.29*j;rd=.006+rng.uniform(0,.018)
  a=Vector((rd*cos(th),rd*sin(th),rng.uniform(.012,.036)));axis=Vector((cos(th)*.63,sin(th)*.63,.66)).normalized()
  z=axis;u=z.cross(Vector((0,0,1))).normalized();v=z.cross(u).normalized()
  p.tube([Vector((0,0,0)),a*.56,a],[.00115,.00077,.00063],[lin('8a3949'),lin('b95267')],1,5)
  p.ellipsoid(pack(a+z*.0024),(.0027,.0028,.0036),[lin('a1446e'),lin('cb6697'),lin('c7618e')],1,7,5)
  # Banner, two wings, two keel halves. Curved petal rims stay genuinely
  # pea-like; their linear diameter is about 9–13 mm, not a five-point rosette.
  for j0,(width,height,k,x0) in enumerate(((.0045,.0074,0,0),(.0029,.0056,1,-.0021),(.0029,.0058,1,.0021),(.0021,.0045,2,-.001),(.0021,.0045,2,.001))):
   gr=[]
   for j1 in range(8):
    q=j1/7;row=[]
    for j2 in range(7):
     t=(j2-3)/3;w=width*t*max(.014,sin(pi*q)**.72)
     curve=height*(.19*q+.42*q*q)+(.0016 if k==0 else .0007)*t*t*sin(pi*q)
     pivot=a+z*(.003+height*q)+u*(x0*(.63+q)+w)+v*((1 if k==0 else -1 if k==2 else .35)*curve)
     colr=slerp(lin('c74993'),lin('f6aed5' if k<2 else 'ec90c0'),.31+.57*q+.095*abs(t))
     fz,fu,fv=folded_corolla_local(width,height,k,x0,q,t)
     folded=pivot if q==0. else a+z*fz+u*fu+v*fv
     row.append(p.pt(pivot,colr,folded))
    gr.append(row)
   p.patch(gr)
 o,key=p.object(f'Cercis fascicle {j+1} | individual 5-part pea flowers',col,[petal,calyx],shape='Petal fold to true open pea corolla')
 assign_key(key,[(1,1.),(315+2*j,1.),(330+2*j,.71),(340+2*j,.18),(347,0.),(672,0.)])
 return o
def pack(v):return [float(x) for x in v]
def bud(col,bee,mat):
 p=Soup();L=.026 if bee else .0072;r=.0041 if bee else .0024
 p.ellipsoid((0.,0.,L*.50),(r,r*.78,L*.50),[lin('6e362b'),lin('963c27' if not bee else '794b36'),lin('a97750')],0,11,8)
 for j in range(10 if bee else 5):
  t=.15+.067*j;th=j*2.399963;rr=r*sin(pi*t)**.86;z=L*t
  o=Vector((rr*cos(th),rr*sin(th)*.78,z));end=o+Vector((-rr*.29*cos(th+.31),-rr*.20*sin(th+.31),L*.174))
  p.tube([o,o.lerp(end,.59),end],[r*.18,r*.13,r*.027],[lin('835037'),lin('be8c61')],0,4)
 return p.object('Fagus spindle overlapping bud scales' if bee else 'Cercis naked red-brown bud on old node',col,[mat])
def redbud_pods(col,mat):
 p=Soup()
 for j in range(2):
  L=.077+j*.018;offset=(j-.5)*.015;gr=[]
  p.tube([(0,0,0),(offset*.48,0,.009),(offset,0,.016)],[.0013,.001,.00069],[lin('7b5350'),lin('926747')],0,5)
  for i in range(19):
   s=i/18;row=[]
   for k in range(10):
    a=k*2*pi/10;span=sin(pi*s)**.67
    x=offset+.0085*span*cos(a)+.0071*sin(pi*s)*j
    y=.0027*span*sin(a)*(.83+.19*sin(s*46))
    z=.016+L*s
    row.append(p.pt((x,y,z),slerp(lin('765044'),lin('a3785d'),(.22+.36*span+.10*sin(s*49)))))
   gr.append(row)
  for i in range(len(gr)-1):
   for k in range(10):q=(k+1)%10;p.face((gr[i][k],gr[i][q],gr[i+1][q],gr[i+1][k]))
 return p.object('Cercis leathery flat legumes, paired on short hanging stems',col,[mat])
def beech_male(col,mat):
 p=Soup();p.tube([(0,0,0),(.002,0,.014),(.006,.001,.027)],[.00075,.00050,.00037],[lin('78744b'),lin('ab9c60')],0,5)
 for j in range(19):
  q=j/19;th=j*2.399963;r=.0065*sin(pi*q)**.68
  x,y,z=.006+r*cos(th),.001+r*sin(th),.026+.0097*q
  p.ellipsoid((x,y,z),(.00145,.00145,.0023),[lin('8b8456'),lin('b6ab67'),lin('d0be7a')],0,6,4)
  for k in range(2):
   p.tube([(x,y,z),(x+.0014*cos(th+.73*k),y+.0014*sin(th+.73*k),z+.0026)],[.00013,.00026],[lin('b6a254'),lin('e1c46d')],0,3)
 return p.object('Fagus pendent globose male head; real fine anthers',col,[mat])
def beech_female(col,mat):
 p=Soup()
 for j in range(2):
  x=(-1 if j else 1)*.0034
  p.tube([(0,0,0),(x*.44,0,.006),(x,0,.010)],[.00077,.00062,.00041],[lin('826a47'),lin('a37858')],0,5)
  p.ellipsoid((x,0,.011),(.0025,.0025,.0032),[lin('7c573e'),lin('a5684e'),lin('aa6e66')],0,8,5)
  for i in range(3):
   th=i*2*pi/3
   p.tube([(x,0,.012),(x+cos(th)*.0013,sin(th)*.0011,.016),(x+cos(th)*.0027,sin(th)*.0025,.0175)],
     [.0003,.00022,.00008],[lin('a84856'),lin('db8582')],0,4)
 return p.object('Fagus paired upright pistillate florets with three stigmas',col,[mat])
def beech_nut(col,mat):
 p=Soup()
 for q in range(4):
  th=q*pi/2
  for j in range(9):
   t=(j+.12)/8.85;rr=.008+.013*sin(t*pi)
   w=pi/4*sin(pi*t)**.7
   row=[]
   for v in range(8):
    s=v/7;az=th+(s-.5)*2*w
    r0=.006+.010*sin(t*pi)
    h=.008+t*.021
    base=(r0*cos(az),r0*sin(az),h)
    alt=((r0+.020*t*t)*cos(az),(r0+.020*t*t)*sin(az),h-.013*t*t)
    row.append(p.pt(base,lin('95744c' if (v+j)%3 else '786044'),alt))
   if j:
    for k in range(7):p.face((prev[k],prev[k+1],row[k+1],row[k]))
   prev=row
  for idx in range(35):
   u=(idx+.2)/35;az=th+(sin(idx*7.347)*.61)*sin(pi*u)
   r=.007+.011*sin(pi*u);pt=Vector((r*cos(az),r*sin(az),.007+.023*u))
   tip=pt+Vector((.0047*cos(az),.0047*sin(az),.0025))
   d=Vector((.018*u*u*cos(az),.018*u*u*sin(az),-.012*u*u))
   p.tube([pt,tip],[.00074,.000065],[lin('916d42'),lin('af8657')],0,3,alt_points=[pt+d,tip+d])
 for i in range(2):
  x=(-1 if i else 1)*.0046;rows=[]
  for t in (.0,.32,.70,1.):
   row=[p.pt((x+.0049*(1-.75*t)*cos(th*2*pi/3),.0049*(1-.75*t)*sin(th*2*pi/3),.008+.023*t),lin('9a6440' if i else 'ab7444')) for th in range(3)]
   rows.append(row)
  for u in range(3):
   for v in range(3):p.face((rows[u][v],rows[u][(v+1)%3],rows[u+1][(v+1)%3],rows[u+1][v]))
  p.face(rows[-1]);p.face(rows[0][::-1])
 o,k=p.object('Fagus spiny four-valved cupule opening on two triangular nuts',col,[mat],shape='Four valves split at maturity')
 assign_key(k,[(1,0),(536,0),(561,.20),(581,.96),(626,1.)])
 return o
def active_leader_apex(col,bee):
 from apical_growth import apex_mesh
 v0,v1,faces,colors=apex_mesh(bee)
 p=Soup()
 for q,r,c in zip(v0,v1,colors):p.pt(q,lin(c),r)
 for face in faces:p.face(face)
 m=tissue('Tender active leader tissues; folded leaf primordia','aba36b',.58,.12)
 o,key=p.object('Advancing live Fagus shoot apex' if bee else 'Advancing live Cercis shoot apex (not dormant terminal bud)',col,[m],shape='Measured young-to-established shoot tip')
 assign_key(key,[(1,0.),(18,.03),(132,.38),(282,1.)])
 return o

def donors(slug,col,groups):
 bee=slug=='copper-beech';l=[leaf_shader(bee,i) for i in range(4)];t={}
 m=tissue('Botanical stem scales, hulls and real fruit','9e7956',.64,.05)
 m0=leaf_shader(bee,1,True)
 first=leaf(col,'Nursery true leaf | anatomical veins and real petiole',bee,1,m0,'nursery')
 br=bud(col,bee,m)
 for g in groups:
  if g.startswith(('adult leaf ','adult spray ')):
   k=int(g[-1]);t[g]=leaf(col,'Mature lamina donor '+str(k+1)+' | distinct anatomy',bee,k,l[k],'spray' if bee else 'single')
  elif g.startswith('falling leaf '):
   k=int(g[-1]);t[g]=leaf(col,'Detached single copper lamina '+str(k+1),bee,k,l[k],'single')
  elif g in ('nursery leaf','juvenile leaf','age-fill leaf','young heart','young detached leaf'):t[g]=first
  elif g==GAP_GROUP:
   t[g]=first.copy();t[g].name='Additional fixed juvenile nodes | shared exact existing nursery donor';col.objects.link(t[g])
  elif g=='young spray':t[g]=leaf(col,'Young bronze alternate leaf spray',bee,1,m0,'nursery spray')
  elif g=='leader juvenile leaf':t[g]=leaf(col,'Upper leader true young lamina | same measured leaf anatomy',bee,1,m0,'nursery')
  elif g=='leader active shoot apex':t[g]=active_leader_apex(col,bee)
  elif g in ('leader lateral winter bud','leader terminal winter bud'):t[g]=bud(col,bee,m)
  elif 'bud' in g:t[g]=br
 if bee:
  pollen=tissue('Beech pollen/anthers | muted ochre, not showy','b7a563',.63,.06)
  t['male catkins']=beech_male(col,pollen);t['paired female florets']=beech_female(col,m);t['four-valved nut cupule']=beech_nut(col,m)
 else:
  blush=tint_material('Cercis rosylavender pea tepals | thin translucent lamina','c87ba9',.46,.025,.22,phase=('a64073',[(1,.56),(315,.56),(334,.22),(347,0.),(672,0.)]))
  cap=tissue('Cercis tinted calyx and fascicle stalk','ad6277',.57,.10)
  for j in range(3):t['flower cluster '+str(j)]=redbud_clusters(col,j,blush,cap)
  pod=tint_material('Cercis young green-to-dry legume skin','9e7956',.64,.025,.05,phase=('849654',[(1,.82),(400,.82),(450,.72),(478,.52),(522,0.),(672,0.)]))
  t['flat pods']=redbud_pods(col,pod)
 return t
