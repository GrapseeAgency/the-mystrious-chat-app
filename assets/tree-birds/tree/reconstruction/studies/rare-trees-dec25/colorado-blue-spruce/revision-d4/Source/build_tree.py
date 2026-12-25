"""Native editable tree author. Run with Blender 4.3.x; never downloads anything."""
import bpy,math,random,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(R))
from architecture import build,e
from continuity_wood import install as install_continuous_wood, integrated_support
from crown_modules import module as distal_template, stations as distal_stations, norm as module_norm
from dataclasses import replace
D=bpy.data
TAU=2*math.pi
ARGS=sys.argv[sys.argv.index('--')+1:]
K,OUT=ARGS[0],Path(ARGS[1]);assert K in ('spruce','eucalyptus')and not OUT.exists()
P=build(K);LED=P.ledger();rng=random.Random(P.seed+111)
TROP=K=='eucalyptus'; TITLE='Rainbow Eucalyptus | A canopy above the peeling bole'if TROP else 'Colorado Blue Spruce D4 | Continuous living whorls'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.name=TITLE;S.frame_start=1;S.frame_end=696
S.render.fps=24;S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=False;S.cycles.max_bounces=5;S.cycles.diffuse_bounces=3
S.render.resolution_x=540;S.render.resolution_y=1040;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.use_stamp=False;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.40 if TROP else .56
def col(n):
 c=D.collections.new(n);S.collection.children.link(c);return c
rig=col('01 · persistent scaffold and age controls');wood=col('02 · continuous stem sections');leaves=col('03 · live organs and editable seats');seeds=col('04 · flowers, cones and fruit on their own shoots');yard=col('05 · ground and lighting');source=col('06 · small editable prototype meshes (not shown directly)');optic=col('07 · source cameras')
def ob(name,data,C):
 o=D.objects.new(name,data);C.objects.link(o);return o
def empty(n,c=rig):o=ob(n,None,c);o.empty_display_size=.045;return o
def mesh(n,co,fa,C,mat=None):
 me=D.meshes.new(n);me.from_pydata(co,[],fa);me.update()
 o=ob(n,me,C)
 if mat:me.materials.append(mat)
 return o
def layer(u,a,b):return min(1.,max(0.,(u-a)/(b-a)))
def key(id, prop, pairs):
 for f,x in pairs:
  if prop.startswith('["'):id[prop[2:-2]]=x
  else:setattr(id,prop,x)
  id.keyframe_insert(prop,frame=f)
 if id.animation_data:
  for c in id.animation_data.action.fcurves:
   if c.data_path==prop:
    for p in c.keyframe_points:p.interpolation='BEZIER';p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
def driver(id,p,expr,vars,index=None):
 f=id.driver_add(p)if index is None else id.driver_add(p,index)
 dr=f.driver;dr.type='SCRIPTED';dr.expression=expr
 for name,target,path in vars:
  v=dr.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=target;v.targets[0].data_path=path
 return f
C=empty('Clock · plant age apart from local weather')
C['Years']=.85;C['Day']=30.;C['Wind']=.58
C.id_properties_ui('Years').update(description='Continuous age in model years. Future profile activity integration is separate.',min=.08,max=60.)
C.id_properties_ui('Day').update(description='Local cycle day from 0 to 365. Separate from age.',min=0.,max=365.)
C.id_properties_ui('Wind').update(description='Native moving hierarchy strength; zero is still.',min=0.,max=1.6)
VA=[('a',C,'["Years"]')];VD=[('d',C,'["Day"]')];VW=[('w',C,'["Wind"]')]
ages=[(1,.85),(43,2.8),(85,5.3 if TROP else 6.2),(135,10.5 if TROP else 13.2),(185,17.1 if TROP else 23.2),(241,27.5 if TROP else 34.2),(696,27.5 if TROP else 34.2)]
day=[(1,100.),(239,100.),(264,105.),(338,148.),(423,203.),(506,253.),(593,307.),(672,357.),(696,365.)]
key(C,'["Years"]',ages);key(C,'["Day"]',day)
for n,f in [('01 · rooted seedling',1),('02 · young leader',43),('03 · establishing scaffold',85),('04 · young crown',135),('05 · strengthening trunk',185),('06 · age held; weather cycles independently',241),('Wet flush'if TROP else'Vegetative flush and strobili',264),('Leaf and twig response in rain'if TROP else'Needle wax and green cone enlargement',338),('Intermittent pale flowers'if TROP else'Seeds in mature pendulous cones',423),('Valved capsules, foliage retained'if TROP else'Fall dispersal, needles retained',506),('Another bark window, not winter'if TROP else'Cold evergreen interval',593)]:
 S.timeline_markers.new(n,frame=f)
def material(name,rgba,rough=.56):
 m=D.materials.new(name);m.diffuse_color=rgba;m.use_nodes=True;g=m.node_tree;b=g.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=rgba;b.inputs['Roughness'].default_value=rough
 return m,g,b
def shape_nodes(g):
 def N(kind,label,x,y):
  n=g.nodes.new(kind);n.label=label;n.location=(x,y);return n
 return N
def ramp(g,x,points,label,xy):
 n=shape_nodes(g)('ShaderNodeValToRGB',label,*xy);n.color_ramp.interpolation='LINEAR';elts=n.color_ramp.elements
 elts[0].position,elts[0].color=points[0];elts[1].position,elts[1].color=points[-1]
 for p,c in points[1:-1]: elts.new(p).color=c
 g.links.new(x,n.inputs[0]);return n.outputs['Color']
def bark():
 m,g,p=material('Humid smooth bark · local ribbon ages'if TROP else'Old grey-brown cork · small vertical broken plates',(.22,.16,.095,1),.64);n=shape_nodes(g)
 p.inputs['Specular IOR Level'].default_value=.30
 geo=n('ShaderNodeNewGeometry','The same world bark coordinates',-990,220)
 t=n('ShaderNodeVectorMath','Longitudinal grain',-770,220);t.operation='MULTIPLY';g.links.new(geo.outputs['Position'],t.inputs[0]);t.inputs[1].default_value=(6.3,6.3,.59)if TROP else(14.6,14.6,3.0)
 noise=n('ShaderNodeTexNoise','Old patchwork with unequal borders',-550,220);noise.inputs['Scale'].default_value=3.8 if TROP else 4.6;noise.inputs['Detail'].default_value=2.5;noise.inputs['Roughness'].default_value=.60;noise.inputs['Distortion'].default_value=.26
 g.links.new(t.outputs[0],noise.inputs['Vector'])
 shift=n('ShaderNodeMath','Uneven renewal across repeating humid intervals',-340,440);shift.operation='ADD'
 g.links.new(noise.outputs['Fac'],shift.inputs[0])
 if TROP:driver(shift.inputs[1],'default_value','0.063*sin(0.01721*d+0.52)',VD)
 else:shift.inputs[1].default_value=0.0
 colors=([(0.17,(.09,.234,.049,1)),(.34,(.28,.36,.116,1)),(.40,(.105,.25,.157,1)),(.455,(.161,.244,.225,1)),(.50,(.305,.291,.259,1)),(.558,(.302,.213,.261,1)),(.612,(.39,.225,.119,1)),(.683,(.36,.148,.078,1)),(.80,(.23,.078,.068,1))] if TROP else [(.16,(.048,.033,.023,1)),(.36,(.115,.083,.057,1)),(.60,(.24,.206,.164,1)),(.82,(.34,.315,.274,1))])
 mature=ramp(g,shift.outputs[0],colors,'Pigment changes in the living cork, not neon paint',(-122,350))
 mix=n('ShaderNodeMixRGB','Juvenile tissue differs from old trunk',140,340);mix.blend_type='MIX'
 attr=n('ShaderNodeAttribute','Native shaft pigment maturity',-95,100);attr.attribute_name='bark_stage';attr.attribute_type='GEOMETRY'
 g.links.new(attr.outputs['Fac'],mix.inputs[0]);mix.inputs[1].default_value=(.25,.396,.127,1)if TROP else(.263,.207,.112,1);g.links.new(mature,mix.inputs[2]);g.links.new(mix.outputs[0],p.inputs['Base Color'])
 fine=n('ShaderNodeTexNoise','Fine pores and non-parallel edges',-535,-140);g.links.new(t.outputs[0],fine.inputs['Vector']);fine.inputs['Scale'].default_value=15. if TROP else 11.;fine.inputs['Detail'].default_value=3.
 bump=n('ShaderNodeBump','Fine real-scale relief',-90,-128);bump.inputs['Strength'].default_value=.17 if TROP else .35;bump.inputs['Distance'].default_value=.011 if TROP else .043;g.links.new(fine.outputs['Fac'],bump.inputs['Height']);g.links.new(bump.outputs[0],p.inputs['Normal']);return m
BM=bark()
def foliage(render_type):
 name='Glaucous single needles · new green to wax bloom' if render_type=='spruce' else('Young tender blades · ovate, paired'if render_type=='eucjuvenile'else'Mature humid leaves · leathery and not pendulous')
 m,g,p=material(name,(.12,.26,.22,1)if render_type=='spruce'else(.123,.3,.065,1),.62 if render_type=='spruce'else .36);n=shape_nodes(g)
 att=n('ShaderNodeAttribute','Site age and local differing exposure',-660,210);att.attribute_type='INSTANCER';att.attribute_name='crown_tone'
 points=[(.0,(.052,.111,.081,1)),(.27,(.09,.245,.25,1)),(.51,(.218,.378,.36,1)),(.76,(.229,.385,.287,1)),(1.,(.398,.538,.218,1))] if render_type=='spruce' else [(.0,(.04,.102,.030,1)),(.28,(.071,.226,.052,1)),(.58,(.141,.321,.075,1)),(.82,(.313,.465,.093,1)),(1.,(.453,.532,.139,1))]
 c=ramp(g,att.outputs['Fac'],points,'A restrained palette specific to the organ',(-415,210))
 g.links.new(c,p.inputs['Base Color']);p.inputs['Specular IOR Level'].default_value=.27 if render_type=='spruce'else .38
 if render_type!='spruce':
  p.inputs['Subsurface Weight'].default_value=.042
  tr=n('ShaderNodeBsdfTranslucent','Light through a thin leaf blade',130,-69);g.links.new(c,tr.inputs['Color'])
  mix=n('ShaderNodeMixShader','Small transmission through tissue',333,160);mix.inputs[0].default_value=.17
  g.links.new(p.outputs[0],mix.inputs[1]);g.links.new(tr.outputs[0],mix.inputs[2]);g.links.new(mix.outputs[0],g.nodes.get('Material Output').inputs['Surface'])
 return m
F={k:foliage(k)for k in (('euc','eucjuvenile')if TROP else('spruce',))}
def floatattr(m,n,vals):
 a=m.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',vals)
def vecattr(m,n,vals):
 a=m.attributes.new(n,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',[x for v in vals for x in v])
def section(a,t):
 p=Vector(a.at(t));u=Vector(a.at(min(1,t+.017)))-Vector(a.at(max(0,t-.017)));u.normalize()
 v=u.cross(Vector((0,0,1)) if abs(u.z)<.89 else Vector((0,1,0))).normalized()
 return p,u,v,u.cross(v).normalized()
def tubular(b):
 sides=14 if b.role=='leader'else (4 if TROP and 'shoot'in b.role else 8);N=11 if b.role=='leader'else 6
 V=[];T=[];A=[]
 for j in range(N):
  t=j/(N-1);p,u,v,w=section(b,t);radius=(1-t)*b.r0+t*b.r1
  if j==0:p-=u*(min(radius,.045)*.16)
  if j==N-1:p+=u*(min(radius,.045)*.16)
  for i in range(sides):
   q=i*TAU/sides+.074*math.sin(t*4+b.id*.07)
   qv=(v*math.cos(q)+w*math.sin(q))*radius*(1+.068*math.sin(3*q+b.id*.19)+.025*math.cos(5*q-t*3))
   V.append(tuple(p+qv));T.append(tuple(p+qv*.018));A.append(b)
 faces=[]
 for j in range(N-1):
  for i in range(sides):faces.append((j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i))
 faces.extend((tuple(range(sides-1,-1,-1)),tuple((N-1)*sides+i for i in range(sides))))
 o=mesh('Wood %04d · %s'%(b.id,b.role),T,faces,wood,BM)
 for face in o.data.polygons:face.use_smooth=len(face.vertices)==4 and (sides>4)
 o.shape_key_add(name='Thinner juvenile cambium');k=o.shape_key_add(name='Radius settles without moving the living centre lines')
 k.data.foreach_set('co',[e for u in V for e in u])
 mx=27.5 if TROP else 34.2
 driver(k,'value',f'min(1.0,max(0.0,a/{mx})**1.25)' if b.role in ('leader','root')else f'0.26+0.74*min(1.0,max(0.0,(a-{b.birth})/8))',VA)
 floatattr(o.data,'bark_stage',[1. if b.role in ('leader','root') else (.70 if b.role in ('whorl arm','lateral scaffold')else .12)]*len(V))
 return o
def prototype(k):
 if k=='spruce':
  V=[];N=6
  for j in range(N):
   s=j/(N-1);rad=.037*(1.-s)**.52+.0016
   for n in range(4):
    th=.78+n*TAU/4;V.append((rad*math.cos(th),rad*.89*math.sin(th)+.076*s*s,s))
  fa=[(4*j+i,4*j+(i+1)%4,4*(j+1)+(i+1)%4,4*(j+1)+i)for j in range(N-1)for i in range(4)]
  fa.extend(((3,2,1,0),(20,21,22,23)))
 else:
  V=[];n,k0=12,8;old=k=='eucjuvenile'
  for j in range(n):
   s=j/(n-1)
   if s<.12:w=.018
   else:w=(.395 if old else .325)*math.sin(math.pi*(s-.10)/.90)**.76
   for i in range(k0+1):
    d=(2*i/k0-1.);x=w*d*(1.+.06*math.sin(s*4.2)*d);z=s+.018*s*abs(d)*math.sin(5*s);y=.048*math.sin(math.pi*s)*(1-d*d)-.035*s*s+.013*d*math.sin(s*6)
    V.append((x,y,z))
  fa=[tuple((k0+1)*j+i+t for t in (0,1,k0+2,k0+1))for j in range(n-1)for i in range(k0)]
 o=mesh({'spruce':'Needle · solitary four angled waxed body','euc':'Leaf · adult ovate-lanceolate with a short petiole','eucjuvenile':'Leaf · young opposite ovate blade'}[k],V,fa,source,F[k])
 o.location=(1200,1200,1200)
 if k!='spruce':
  for f in o.data.polygons:f.use_smooth=True
 return o
PRO={k:prototype(k)for k in F}
def geom_group(k):
 g=D.node_groups.new('Cohorts from fixed organic sites · '+k,'GeometryNodeTree');g.is_modifier=True
 def io(n,ty,d='INPUT'):return g.interface.new_socket(name=n,in_out=d,socket_type=ty)
 io('Geometry','NodeSocketGeometry');ak=io('Age','NodeSocketFloat');dk=io('Local day','NodeSocketFloat');io('Geometry','NodeSocketGeometry','OUTPUT')
 n=shape_nodes(g);I=n('NodeGroupInput','Measured stations, no resampling',-800,140);O=n('NodeGroupOutput','Retained crown mesh instances',680,170)
 def put(out,n,i):
  if isinstance(out,(float,int)):n.inputs[i].default_value=out
  else:g.links.new(out,n.inputs[i])
 def math(op,l,a,b,x,y):
  z=n('ShaderNodeMath',l,x,y);z.operation=op;put(a,z,0);put(b,z,1);return z.outputs[0]
 def attr(name,typ,x,y):
  a=n('GeometryNodeInputNamedAttribute',name,x,y);a.data_type=typ;a.inputs['Name'].default_value=name;return a.outputs['Attribute']
 birth=attr('organ_birth','FLOAT',-750,-30);end=attr('organ_retire','FLOAT',-750,-120)
 elapsed=math('SUBTRACT','Time since this actual station opened',I.outputs['Age'],birth,-530,130)
 s=n('ShaderNodeMapRange','Soft native opening, not a flat swap',-315,130);s.clamp=True;s.interpolation_type='SMOOTHERSTEP';put(elapsed,s,'Value');s.inputs['From Max'].default_value=.32 if k=='spruce'else .29
 live=math('LESS_THAN','Only local age attrition',I.outputs['Age'],end,-519,-64)
 sel=math('MULTIPLY','Birth and retirement both matter',live,math('GREATER_THAN','Born',elapsed,0.,-510,-220),-264,-16)
 width=math('MULTIPLY','Measured length at maturity',s.outputs[0],attr('organ_length','FLOAT',-500,-300),-190,175)
 tint0=attr('tone_seed','FLOAT',-520,-425)
 tint1=math('MULTIPLY','Highest colour response only in new material',s.outputs[0],-.29,-293,-355)
 tint2=math('ADD','Same working surface under a little weather',tint0,tint1,-88,-359)
 phase=math('MULTIPLY','Gentle local day field',I.outputs['Local day'],.0172024,-528,-615)
 cs=n('ShaderNodeMath','Soft seasonal intensity',-321,-615);cs.operation='COSINE';put(phase,cs,0)
 delta=math('MULTIPLY','Never a whole-crown colour swap',cs.outputs[0],.034,-156,-618)
 t1=math('ADD','Resting wax or pigments remain',tint2,delta,15,-298)
 ar=n('GeometryNodeStoreNamedAttribute','Crown tint stays with the stalk',75,199);ar.domain='POINT';ar.data_type='FLOAT';put(I.outputs['Geometry'],ar,'Geometry');ar.inputs['Name'].default_value='crown_tone';put(t1,ar,'Value')
 Pn=n('GeometryNodeObjectInfo','One native organ prototype',79,-45);Pn.inputs['Object'].default_value=PRO[k];Pn.transform_space='ORIGINAL'
 J=n('GeometryNodeInstanceOnPoints','Seat each organ, do not realize',421,180)
 put(ar.outputs['Geometry'],J,'Points');put(sel,J,'Selection');put(Pn.outputs['Geometry'],J,'Instance');put(width,J,'Scale');put(attr('organ_rotation','FLOAT_VECTOR',51,-189),J,'Rotation')
 g.links.new(J.outputs['Instances'],O.inputs['Geometry'])
 return g,ak.identifier,dk.identifier
# Foundational crown correction: actual physically sized distal branchlets and real leaves/needles.
# These meshes are explicit botanical topology; GN instances point to the two native templates.
DIST=[distal_template(K,i) for i in range(2)]
DS={axis.id:distal_stations(K,axis)for axis in P.axes}
DIST_KEYS=[]
DIST_EXTENT=[max(module_norm(v) for v in m.vertices) for m in DIST]
# C created Geometry ObjectInfo data independently per support modifier. The same physical mesh
# could therefore appear repeatedly to Cycles' geometry cache. D shares only two Mesh datablocks
# via ordinary native linked objects. Root, woody geometry, clock, stations and botanical shapes are untouched.
assert K=='spruce','This exact efficiency chapter intentionally applies only to Spruce.'
shared_needle_mat=F['spruce'].copy();shared_needle_mat.name='Glaucous shared needles · same wax palette on linked shoots'
mg=shared_needle_mat.node_tree;old_attr=next(n for n in mg.nodes if n.bl_idname=='ShaderNodeAttribute' and n.attribute_name=='crown_tone')
uses=[l.to_socket for l in list(old_attr.outputs['Fac'].links)];assert len(uses)==1
obj_info=mg.nodes.new('ShaderNodeObjectInfo');obj_info.label='Per-shoot renewal colour, not new geometry';obj_info.location=(-800,230)
sep=mg.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';sep.location=(-620,230);mg.links.new(obj_info.outputs['Color'],sep.inputs['Color'])
mg.nodes.remove(old_attr)
for inp in uses:mg.links.new(sep.outputs['Red'],inp)
for i,template in enumerate(DIST):
 tag='spruce_needle_spray_'+str(i);DIST_KEYS.append(tag)
 o=mesh('Distal living botanical geometry · Radial four-angled needle-bearing shoot '+str(i),template.vertices,template.faces,source,BM)
 o.data.materials.append(shared_needle_mat)
 for f,j in zip(o.data.polygons,template.material):f.material_index=j;f.use_smooth=j==0
 floatattr(o.data,'bark_stage',[.22]*len(template.vertices));o.location=(1200,1200,1200);o.hide_render=True;o.hide_viewport=True
 o['individual_distal_organs']=template.leaf_count;o['real_connected_twig_axes']=template.shoot_count
 o['twig_length_in_model_metres']=template.native_twig_length;o['species_exact_template']='quadrangular single needles'
 # Canonical source geometry receipt; both shared underlying meshes retain the exact C vertices and faces.
 o['template_geometry_sha256']=hashlib.sha256(json.dumps([template.vertices,template.faces,template.material],separators=(',',':')).encode()).hexdigest()
 PRO[tag]=o
# Only the original isolated needle GeometryNodes group is needed. New branches use shared native Mesh data.
NG={k:geom_group(k)for k in F}

def populate_distal(b,base):
 data=DS[b.id]
 if not data:return
 variant=b.id%2;typ=DIST_KEYS[variant];V=[];RR=[];scales=[];born=[];retire=[];tone=[]
 for row in data:
  t=row['t'];center,u,v,w=section(b,t);side=(v*math.cos(row['phi'])+w*math.sin(row['phi'])).normalized()
  rad=b.r0*(1-t)+b.r1*t;seat=center+side*rad*.16;direct=(u*row['turn']+side*.66).normalized()
  V.append(tuple(seat));RR.append(tuple(direct.to_track_quat('Z','Y').to_euler()));scales.append(row['scale'])
  born.append(row['birth']);retire.append(row['retire']);tone.append(row['tone'])
 ledger=mesh('Supported distal needle spray sites %04d'%b.id,V,[],leaves);ledger.parent=base
 # Preserve exact C physical point records in a native ledger, but do not evaluate a unique geometry modifier per carrier.
 for name,vals in (('organ_birth',born),('organ_retire',retire),('organ_length',scales),('tone_seed',tone)):floatattr(ledger.data,name,vals)
 vecattr(ledger.data,'organ_rotation',RR);ledger.hide_render=True;ledger.hide_viewport=True
 ledger['live_station_count']=len(V);ledger['source_axis_id']=b.id;ledger['distal_spray_sites']=len(V)
 ledger['distal_organs_per_spray']=DIST[variant].leaf_count;ledger['distal_woody_axes_per_spray']=DIST[variant].shoot_count
 # Read the same stored single-precision site values that C's GeometryNodes used. All 5488 locations,
 # rotations, clocks, and growth lengths are therefore linked to the exact same physical record.
 attrs=ledger.data.attributes
 for i in range(len(V)):
  loc=ledger.data.vertices[i].co;rot=attrs['organ_rotation'].data[i].vector
  start=float(attrs['organ_birth'].data[i].value);end=float(attrs['organ_retire'].data[i].value);scale=float(attrs['organ_length'].data[i].value);tint=float(attrs['tone_seed'].data[i].value)
  o=ob('Linked real distal shoot %04d-%02d'%(b.id,i),PRO[typ].data,leaves);o.parent=base;o.location=loc;o.rotation_mode='XYZ';o.rotation_euler=rot
  o['shared_distal_site_owner']=b.id;o['shared_distal_site_index']=i;o['shared_distal_template_variant']=variant
  # D2: native simple-expression syntax only. Static per-site values reside on the existing parent axis,
  # not on a self-driven ID and not on another animated property. Exact stored float32 ledger values
  # are copied losslessly into static IDProperty numbers. Age/day still come from the original Clock.
  prefix=f'distal_site_{i:02d}_'
  for prop,value in (('birth',start),('retire',end),('size',scale),('tone',tint)):
   assert prefix+prop not in base;base[prefix+prop]=value
  Bv=[('b',base,'["'+prefix+'birth"]')];Ev=[('r',base,'["'+prefix+'retire"]')]
  Sv=[('s',base,'["'+prefix+'size"]')];Tv=[('c',base,'["'+prefix+'tone"]')]
  # Compute the identical clamped quintic polynomial with multiplication instead of Python power syntax.
  z='min(1,max(0,(a-b)/.29))';opening=f'(({z})*({z})*({z})*(({z})*(6*({z})-15)+10))'
  se='s*'+opening;he='max(a<=b,a>=r)';ce='c-.29*'+opening+'+.034*cos(.0172024*d)'
  assert all('**'not in ex and len(ex.encode('ascii'))<256 for ex in (se,he,ce))
  for axis in range(3):driver(o,'scale',se,VA+Bv+Sv,axis)
  for channel in ('hide_render','hide_viewport'):driver(o,channel,he,VA+Bv+Ev)
  # Same per-object wax tint scalar and shared underlying real needle meshes; source clock unchanged.
  o.color=(tint,.5,.5,1.);driver(o,'color',ce,VA+VD+Bv+Tv,0)

def populate(b,base):
 if not b.foliage:return
 k=b.foliage;spr=k=='spruce';L=sum((Vector(a)-Vector(q)).length for a,q in zip(b.points,b.points[1:]));S0=[];RR=[];Size=[];Start=[];End=[];Colors=[]
 num=max(9,min(98,int(L/.009)))if spr else max(3,min(14,int(L/.106)))
 N=num if spr else num*2
 for i in range(N):
  j=i if spr else i//2;t=.10+.86*(j+.46)/num
  center,u,v,w=section(b,t);ph=(j*2.399+rng.uniform(-.38,.40))if spr else (j*1.571+(i%2)*math.pi+rng.uniform(-.13,.15))
  if spr:
   side=(v*math.cos(ph)+w*math.sin(ph)).normalized()
   direction=(side*.96+u*rng.uniform(.025,.46)).normalized()
   s=rng.uniform(.016,.030)*(1-.22*e((t-.78)/.22))
  else:
   # A pair is supported by one real node. Horizontal blades turn modestly
   # about the shoot; the opposite member cannot fall to the same side.
   az=b.azimuth+(math.pi*.53 if i%2==0 else -math.pi*.53)+.30*math.sin(j*1.571)
   direction=Vector((math.cos(az),math.sin(az),rng.uniform(-.20,.36))).normalized()
   side=(v*math.cos(ph)+w*math.sin(ph)).normalized()
   s=rng.uniform(.047,.097) if k=='eucjuvenile' else rng.uniform(.077,.146)
  radius=(b.r0*(1-t)+b.r1*t);seat=center+side*radius*(.008 if b.role=='leader' else .18 if spr else .11)
  born=b.birth+.18+.39*t+rng.uniform(0.,.12)
  # A minority of oldest proximal needles leave over a multiyear interval.
  # Crown persists via directed later twig renewals, not annual loss.
  lives=(b.birth+12+rng.uniform(0.,6))if spr and t<.61 and (i+b.id)%4==0 else (b.birth+3.7+(i%5)*.46)if not spr and b.role=='leader' else b.retirement
  S0.append(tuple(seat));RR.append(tuple(direction.to_track_quat('Z','Y').to_euler()));Size.append(s)
  Start.append(born);End.append(min(lives,b.retirement));Colors.append(rng.uniform(.32,.78)if spr else rng.uniform(.34,.89))
 o=mesh('Native organs on %04d'%b.id,S0,[],leaves);o.parent=base
 for name,vals in (('organ_birth',Start),('organ_retire',End),('organ_length',Size),('tone_seed',Colors)):floatattr(o.data,name,vals)
 vecattr(o.data,'organ_rotation',RR)
 m=o.modifiers.new('Biological opening at persistent sites','NODES')
 g,k1,k2=NG[k];m.node_group=g;m[k1]=C['Years'];m[k2]=C['Day']
 driver(o,'modifiers["Biological opening at persistent sites"]["'+k1+'"]','a',VA)
 driver(o,'modifiers["Biological opening at persistent sites"]["'+k2+'"]','d',VD)
 o['live_station_count']=len(S0);o['source_axis_id']=b.id
D3_ORIGINAL_LEADER_POINTS={0: ((0.0, 0.0, 0.0), (0.0, 0.0008785728871667105, 0.06094442765663649), (0.0, 0.0025102082490477446, 0.11720082241660863)), 1: ((0.0, 0.0, 0.0), (0.0007028897869333397, 0.002083231915941223, 0.06380613250549906), (0.0019524716303703882, 0.005952091188403495, 0.12270410097211358)), 2: ((0.0, 0.0, 0.0), (0.000844994210721098, 0.002301772131019737, 0.06330750636346215), (0.002347206140891939, 0.0065764918029135346, 0.1217452045451195)), 3: ((0.0, 0.0, 0.0), (0.00037635356322954683, 0.0017439668626738256, 0.07298915356939217), (0.001045426564526519, 0.004982762464782359, 0.1403637568642157)), 4: ((0.0, 0.0, 0.0), (-0.0006701639738440897, 7.544484356018601e-05, 0.09439085130483112), (-0.0018615665940113603, 0.00021555669588624576, 0.18152086789390598)), 5: ((0.0, 0.0, 0.0), (-0.0016902143990966342, -0.002782526069968196, 0.12284607537795961), (-0.004695039997490651, -0.007950074485623418, 0.2362424526499223)), 6: ((0.0, 0.0, 0.0), (-0.001384894084019963, -0.00521266952108611, 0.14469944220943204), (-0.0038469280111665645, -0.014893341488817456, 0.2782681580950616)), 7: ((0.0, 0.0, 0.0), (0.0003857188313505045, -0.005952804112197261, 0.17837596844866355), (0.0010714411981958458, -0.017008011749135032, 0.3430307085551222)), 8: ((0.0, 0.0, 0.0), (0.002243170134059205, -0.0029209827765765126, 0.18400404581564805), (0.006231028150164459, -0.008345665075932894, 0.35385393426086165)), 9: ((0.0, 0.0, 0.0), (0.002832393567840274, 0.0019509995407708046, 0.22464049162388172), (0.007867759910667427, 0.005574284402202299, 0.43200094543054174)), 10: ((0.0, 0.0, 0.0), (0.0008161365095773512, 0.0077697925350786986, 0.26444979619784076), (0.002267045859937087, 0.022199407243081996, 0.508557300380463)), 11: ((0.0, 0.0, 0.0), (-0.0025752140791023407, 0.01074502628579906, 0.29035352815859206), (-0.007153372441950946, 0.030700075102283026, 0.558372169535754)), 12: ((0.0, 0.0, 0.0), (-0.003512595204642086, 0.007153389490248928, 0.2539379818118239), (-0.009757208901783573, 0.02043825568642551, 0.48834227271504593)), 13: ((0.0, 0.0, 0.0), (-0.0022133182482958706, 0.001907778407928078, 0.2804946182126893), (-0.006148106245266308, 0.00545079545122308, 0.5394127273320948)), 14: ((0.0, 0.0, 0.0), (0.0012123169235031615, -0.0049927757538228475, 0.28380074973833924), (0.003367547009731004, -0.014265073582350993, 0.5457706725737292)), 15: ((0.0, 0.0, 0.0), (0.003290259205969065, -0.00860186072869297, 0.25180769525220875), (0.009139608905469625, -0.024576744939122774, 0.4842455677927091)), 16: ((0.0, 0.0, 0.0), (0.003271965848143704, -0.010056808529928216, 0.2830359864668397), (0.0090887940226214, -0.028733738656937763, 0.5442999739746917)), 17: ((0.0, 0.0, 0.0), (0.00028142976456108727, -0.006314203529429358, 0.2992960653607492), (0.0007817493460030202, -0.01804058151265531, 0.5755693564629792)), 18: ((0.0, 0.0, 0.0), (-0.002828281455809982, 0.0007390980316859182, 0.2714038196301788), (-0.00785633737724995, 0.0021117086619597664, 0.5219304223657284)), 19: ((0.0, 0.0, 0.0), (-0.0042571065618994385, 0.007948896152018214, 0.3137901721389264), (-0.01182529600527622, 0.022711131862909184, 0.6034426387287046)), 20: ((0.0, 0.0, 0.0), (-0.0016332550350416672, 0.009954018068820309, 0.27143727459147254), (-0.004536819541782409, 0.028440051625200885, 0.5219947588297549)), 21: ((0.0, 0.0, 0.0), (0.0016617829762154998, 0.008392740910661155, 0.2647747212116969), (0.004616063822820833, 0.02397925974474616, 0.5091821561763401)), 22: ((0.0, 0.0, 0.0), (0.00397192309167983, 0.003680735704165867, 0.29159054493469794), (0.011033119699110638, 0.010516387726188193, 0.5607510479513421)), 23: ((0.0, 0.0, 0.0), (0.0028679372362481756, -0.003383551484072073, 0.28039408379915615), (0.007966492322911599, -0.009667289954491638, 0.5392193919214541)), 24: ((0.0, 0.0, 0.0), (-0.00032863087651959313, -0.008395861298030601, 0.26747696977550645), (-0.0009128635458877587, -0.02398817513723029, 0.5143787880298201)), 25: ((0.0, 0.0, 0.0), (-0.0035785300639791825, -0.011223276582339263, 0.3054161684526195), (-0.009940361288831063, -0.032066504520969326, 0.5873387854858066)), 26: ((0.0, 0.0, 0.0), (-0.0036838571655847647, -0.007317297091342012, 0.28407215219883525), (-0.010232936571068791, -0.020906563118120034, 0.5462926003823755)), 27: ((0.0, 0.0, 0.0), (-0.0011935987413690128, -0.0009890246755412245, 0.2987212452415881), (-0.003315552059358369, -0.0028257847872606417, 0.5744639331569001)), 28: ((0.0, 0.0, 0.0), (0.0019226823632935751, 0.004876024504299116, 0.23658863990508683), (0.005340784342482153, 0.01393149858371176, 0.4549781536636285)), 29: ((0.0, 0.0, 0.0), (0.0030012272587355564, 0.007667017389936284, 0.21681535889226314), (0.008336742385376546, 0.021905763971246526, 0.4169526132543522)), 30: ((0.0, 0.0, 0.0), (0.002075953324932248, 0.008256363581343755, 0.24012724658187715), (0.005766537013700689, 0.02358961023241073, 0.4617831665036099)), 31: ((0.0, 0.0, 0.0), (-0.000728260368998178, 0.003916381494503471, 0.21626662122534393), (-0.0020229454694393836, 0.01118966141286706, 0.41589734851027677))}
rigged={}
for b in P.axes:
 q=empty('Alive axis %04d · %s'%(b.id,b.role));rigged[b.id]=q
 q['native_axis_id']=b.id;q['native_parent_id']=b.parent;q['birth_year']=b.birth;q['own_growth_years']=b.extension;q['socket_fraction']=b.socket;q['organ_class']=b.role
 q.rotation_mode='XYZ'
 if b.parent>=0:
  q.parent=rigged[b.parent];q.location=P.axes[b.parent].at(b.socket)
 G=f'min(1,max(0,(a-{b.birth})/{b.extension}))'
 A=f'max(0.000035, ({G})*({G})*(3-2*({G})))'
 for i in range(3):driver(q,'scale',A,VA,i)
 if b.role!='root':
  bend=(.002 if TROP else .0016) if b.role=='leader' else (.013 if TROP else .010) if b.role in ('whorl arm','lateral scaffold') else(.036 if TROP else .026)
  ph=b.azimuth+.071*((b.id*13)%26)
  driver(q,'rotation_euler',f'{bend}*w*(0.63*sin(frame*0.083+{ph})+0.37*sin(frame*0.153+{ph*1.31}))',VW,0)
  driver(q,'rotation_euler',f'{bend*.72}*w*(0.66*sin(frame*0.064+{ph*.71})+0.34*sin(frame*0.116-{ph*.93}))',VW,1)
 s=None
 if not integrated_support(P,b):s=tubular(b);s.parent=q
 if b.role=='leader':
  assert s is not None and b.retirement>=80.
  s.hide_render=True;s.hide_viewport=True;s['legacy_segment_hidden']=True
 if b.retirement<80.:
  if s is not None:
   for status in ('hide_render','hide_viewport'):
    driver(s,status,f'a>={b.retirement}',VA)
  if TROP and b.role=='lateral scaffold' and P.axes[b.parent].role=='leader':
   # A locally shed juvenile lateral leaves a rooted boundary stub. It
   # does not make the established trunk (or other boughs) shrink.
   sn=replace(b,points=((0.,0.,0.),b.at(.073),b.at(.125)),r0=b.r0*.70,r1=b.r0*.35)
   collar=tubular(sn);collar.name='Wood scar %04d · retained shoulder'%b.id;collar.parent=q
   for status in ('hide_render','hide_viewport'):
    driver(collar,status,f'a<{b.retirement}',VA)
 populate(b,q)
 populate_distal(b,q)

def taper_s(instance,scale,expr):
 for i in range(3):driver(instance,'scale',f'max(0.000001,{scale:.8f}*({expr}))',VA+VD,i)
def spawn(proto,owner,where,name,scale,expr,rotation=None):
 o=ob(name,proto.data,seeds);o.parent=owner;o.location=where
 if rotation:o.rotation_euler=rotation
 taper_s(o,scale,expr);return o
def cone_mat():
 m,g,b=material('Seed cone scales · damp green to papery chestnut',(.34,.22,.12,1),.67);n=shape_nodes(g)
 s=n('ShaderNodeMixRGB','Ripens in its first annual cycle',0,220);s.inputs[1].default_value=(.30,.395,.13,1);s.inputs[2].default_value=(.38,.21,.118,1)
 driver(s.inputs[0],'default_value','min(1,max(0,(d-191)/65))',VD);g.links.new(s.outputs[0],b.inputs['Base Color']);return m
def cone_model():
 m=cone_mat();V=[];f=[];rs=random.Random(229)
 for k in range(85):
  t=(k+.48)/85;a=k*2.39996
  z=-t;r0=.18*(.37+math.sin(math.pi*t)**.5)*(1.-.75*t)
  n=Vector((math.cos(a),math.sin(a),0));w=Vector((-n.y,n.x,0))
  p=n*r0+Vector((0.,0.,z))
  # Adjacent scales overlap in a slender cylinder, widening at the shoulder.
  vv=[p-n*.018+Vector((0,0,.037)),p+w*.031-n*.006+Vector((0,0,.018)),p+w*.044+n*.013+Vector((0,0,-.028)),
      p+w*.019+n*.023+Vector((0,0,-.054)),p-w*.029+n*.014+Vector((0,0,-.045)),p-w*.038+n*.003+Vector((0,0,-.022))]
  if k%5==0:vv[3]+=w*.004
  i=len(V);V+=list(map(tuple,vv));f.extend(((i,i+1,i+2,i+3),(i,i+3,i+4,i+5)))
 o=mesh('Pendant cone · thin overlapping flexible scales',V,f,source,m);o.location=(1200,1200,1200)
 return o
def body_uv(n,m,kind,c):
 V=[];P=[];N=8;J=9
 for j in range(N+1):
  u=j/N;scale=(.52*math.sin(math.pi*u)**.65+.015) if kind!='capsule' else .33+.12*math.sin(math.pi*u)
  for k in range(J):
   a=k*TAU/J;d=scale*(1+(0.085*math.cos(4*a) if kind=='capsule' else 0))
   V.append((d*math.cos(a),d*math.sin(a),u-(.22 if kind=='capsule'else 0.)))
 for j in range(N):
  for k in range(J):P.append((j*J+k,j*J+(k+1)%J,(j+1)*J+(k+1)%J,(j+1)*J+k))
 if kind=='capsule':
  for k in range(4):
   a=(k+.5)*TAU/4;d=.22;i=len(V);V.extend(((.38*math.cos(a-.31),.38*math.sin(a-.31),.73),
     (.38*math.cos(a+.31),.38*math.sin(a+.31),.73),(d*math.cos(a),d*math.sin(a),.86)))
   P.append((i,i+1,i+2))
 o=mesh(n,V,P,source,m);o.location=(1200,1200,1200)
 for q in o.data.polygons:q.use_smooth=len(q.vertices)==4
 return o
def filament_model():
 b,_,_=material('A glassy cream fringe, not white petals',(.77,.71,.46,1),.52);y,_,_=material('Tiny pale anthers',(.62,.44,.145,1),.61)
 R=random.Random(561);V=[];P0=[];mark=[]
 for i in range(28):
  a=i*2.39996;r=.27*math.sqrt(i/28);L=.41+.34*R.random()
  foot=Vector((r*math.cos(a)*.45,r*math.sin(a)*.45,.06))
  tip=Vector((r*math.cos(a)*1.69,r*math.sin(a)*1.69,L))
  w=Vector((-math.sin(a),math.cos(a),0.))*.008
  c=len(V);V.extend(tuple(q)for q in (foot-w,foot+w,tip+w,tip-w,tip+w*2.7,tip-w*2.7,tip+Vector((0,0,.038))))
  P0.append((c,c+1,c+2,c+3));mark.append(0);P0.append((c+4,c+5,c+6));mark.append(1)
 o=mesh('Eucalyptus flower · pale exposed stamens, no petals',V,P0,source,b);o.location=(1200,1200,1200);o.data.materials.append(y)
 for p,i in zip(o.data.polygons,mark):p.material_index=i
 return o
if not TROP:
 lead=cone_model();pollen,_,_=material('Pollen cones · pale apricot and ochre wax',(.51,.25,.073,1),.65)
 pollen_proto=body_uv('Staminate strobilus · upright, scale bud',pollen,'pollen',source)
 for b in [z for z in P.axes if z.cluster and z.birth>14.] [::2]:
  # Set at the end of an existing upper-crown twig, with a short stem
  # oriented up in the pollen window and bending down as it grows heavy.
  w=tuple(Vector(b.at(.88)));pt=b.azimuth
  phase=(b.id%7)*1.3
  on=f'min(1,max(0,(a-{max(18.,b.birth+1.5)})/.6))*min(1,max(0,(d-{109+phase})/12))*min(1,max(0,({351-phase}-d)/21))'
  grow='(0.24+0.76*min(1,max(0,(d-118)/75)))'
  o=spawn(lead,rigged[b.id],w,'Ovulate seed cone %04d'%b.id,rng.uniform(.053,.094),f'{on}*{grow}')
  o.rotation_mode='XYZ'
  driver(o,'rotation_euler',f'{2.56+.18*math.sin(pt)}*min(1,max(0,(162-d)/37))+(0.12+{.16*math.sin(pt)})',VD,0)
  v=tuple(Vector(b.at(.63)))
  spawn(pollen_proto,rigged[b.id],v,'Spring pollen strobilus %04d'%b.id,rng.uniform(.011,.019),
        f'min(1,max(0,(a-{max(17.,b.birth+1.5)})/.7))*min(1,max(0,(d-{107+phase})/10))*min(1,max(0,({163+phase}-d)/11))',(.39,.31,pt))
else:
 budmat,_,_=material('Green operculum with a quiet pale cap',(.30,.42,.14,1),.50)
 fruit,_,_=material('Small woody valves · dry olive grey',(.234,.193,.099,1),.66)
 Bud=body_uv('Bud with hemispherical operculum',budmat,'bud',source)
 Fru=body_uv('Three-to-four-valved eucalypt capsule',fruit,'capsule',source)
 Flower=filament_model()
 for b in [q for q in P.axes if q.cluster and q.birth>8.][::2]:
  dr=b.azimuth; qphase=(b.id%17)*2.8
  mature=f'min(1,max(0,(a-{max(9.,b.birth+1.3)})/.7))'
  budcycle=f'{mature}*min(1,max(0,(d-{132+qphase})/11))*min(1,max(0,({220+qphase}-d)/19))'
  florcycle=f'{mature}*min(1,max(0,(d-{197+qphase})/11))*min(1,max(0,({253+qphase}-d)/14))'
  fruitcycle=f'{mature}*min(1,max(0,(d-{242+qphase})/18))*min(1,max(0,({355+qphase*.24}-d)/22))'
  for h,t in enumerate((.74,.86,.98)):
   b0,au,v1,v2=section(b,t); az=dr+h*2.399
   for i in range(3+h%2):
    phi=az+i*TAU/(3+h%2);seat=b0+Vector((.009*math.cos(phi),.009*math.sin(phi),.004+.005*(h==1)))
    ang=(.19*math.sin(phi),.18*math.cos(phi),phi);tag=f'{b.id:04d}-{h}-{i}'
    spawn(Bud,rigged[b.id],seat,'Closed green cap '+tag,rng.uniform(.004,.006),budcycle,ang)
    spawn(Flower,rigged[b.id],seat,'Cream stamen brush '+tag,rng.uniform(.0056,.0103),florcycle,ang)
    spawn(Fru,rigged[b.id],seat,'Valved capsule '+tag,rng.uniform(.0032,.0054),fruitcycle,ang)
 flake,fg,fbs=material('Dry bark ribbon · buff outer fibres and a curled soft lip',(.39,.238,.133,1),.72)
 nt=shape_nodes(fg)('ShaderNodeTexNoise','Fibre on peeling paper',-370,10);nt.inputs['Scale'].default_value=43.;nt.inputs['Detail'].default_value=2.
 oC=ramp(fg,nt.outputs['Fac'],[(.12,(.23,.135,.067,1)),(.53,(.49,.35,.20,1)),(.85,(.66,.52,.32,1))],'Muted dry fibre',(-145,10));fg.links.new(oC,fbs.inputs['Base Color'])
 for idx in P.main[:13]:
  b=P.axes[idx]
  for j in range(4):
   phase=(idx*23+j*57)%365;a0=rng.uniform(0.,TAU);start=rng.uniform(.04,.52);l=rng.uniform(.17,.41);width=rng.uniform(.024,.071)
   V=[];U=[];faces=[];N=10
   for t in range(N):
    q=t/(N-1);u=start+l*q;pp,uu,vv,ww=section(b,u)
    a=a0+.15*math.sin(q*4.1+j)
    for i in (-1,0,1):
     r0=(b.r0+(b.r1-b.r0)*u)*(1+.068*math.sin(3*a+b.id*.19)+.025*math.cos(5*a-u*3))
     aa=a+i*width/max(.07,r0)*(.27+.73*math.sin(math.pi*q)**.7)
     radial=vv*math.cos(aa)+ww*math.sin(aa)
     lip=(.0015+.002*abs(i)+.016*q**4*(.57+.43*abs(i)))
     V.append(tuple(pp+radial*(r0+lip)));U.append(tuple(pp+radial*(.018*r0+lip*.31)))
   for t in range(N-1):
    for c0 in range(2):faces.append((3*t+c0,3*t+c0+1,3*(t+1)+c0+1,3*(t+1)+c0))
   o=mesh('Actual loose bark ribbon %02d.%02d'%(idx,j),U,faces,wood,flake);o.parent=rigged[idx];o['strip_clock_offset']=phase
   o.shape_key_add(name='Same bole, juvenile radius');sk=o.shape_key_add(name='Settles onto grown bark')
   sk.data.foreach_set('co',[v for z in V for v in z]);driver(sk,'value','min(1,max(0,a/27.5)**1.25)',VA)
   # Hide a ribbon by visibility, not by shrinking its entire local axis.
   expr=f'a<7.8 or ((d+{phase})%365)>154'
   driver(o,'hide_render',expr,VA+VD);driver(o,'hide_viewport',expr,VA+VD)

STRUCTURAL=install_continuous_wood(P,K,rigged,wood,C,BM,mesh,driver,floatattr,vecattr,material,ramp)
D.texts.new('Additive continuous bark and wood source').write(json.dumps(STRUCTURAL,indent=2))

def terrain():
 base=(.11,.128,.075,1)if not TROP else(.127,.116,.055,1)
 m,g,p=material('Rain-dark loam and moss'if TROP else'Spruce litter and Rocky Mountain grass',base,.89);n=shape_nodes(g)
 tex=n('ShaderNodeTexNoise','Natural mixed soil grain',-570,155);geo=n('ShaderNodeNewGeometry','Continuous terrain scale',-735,155);g.links.new(geo.outputs['Position'],tex.inputs['Vector'])
 tex.inputs['Scale'].default_value=3.0;tex.inputs['Detail'].default_value=5.4;tex.inputs['Roughness'].default_value=.77
 pts=[(.18,(.056,.047,.029,1)),(.48,(.12,.119,.064,1)),(.67,(.18,.21,.092,1)),(.85,(.34,.32,.177,1))]
 c=ramp(g,tex.outputs['Fac'],pts,'Natural wet ground, not solid green',(-300,168));g.links.new(c,p.inputs['Base Color'])
 b=n('ShaderNodeBump','Small grit and damp clumps',-103,-105);g.links.new(tex.outputs['Fac'],b.inputs['Height']);b.inputs['Strength'].default_value=.39;b.inputs['Distance'].default_value=.037;g.links.new(b.outputs[0],p.inputs['Normal'])
 ground=mesh('Vegetated meadow or rain-forest dirt base',[(-100,-100,-.024),(100,-100,-.024),(100,100,-.024),(-100,100,-.024)],[(0,1,2,3)],yard,m)
 mats=[material('Site grass %s'%j,c,.79)[0]for j,c in enumerate(((.09,.151,.053,1),(.158,.198,.062,1),(.228,.227,.109,1),(.241,.194,.089,1)))]
 V=[];F=[];mi=[]
 # Native foreground blade silhouettes. Low and irregular; no other puzzle tree.
 for j in range(2700):
  rad=12.5*math.sqrt(rng.random());a=rng.uniform(0,TAU);x=math.cos(a)*rad;y=math.sin(a)*rad
  for k in range(3):
   z=rng.uniform(.022,.125)*(.48 if rad<.18 else 1.);w=rng.uniform(.006,.014);d=a+k*2.4+rng.uniform(-1.4,1.4)
   a0=(math.cos(d),math.sin(d));edge=(-a0[1]*w,a0[0]*w);N=len(V);F.append((N,N+1,N+2))
   V.extend(((x+edge[0],y+edge[1],-.023),(x-edge[0],y-edge[1],-.023),(x+z*.38*a0[0],y+z*.38*a0[1],z-.023)))
   mi.append(rng.randrange(len(mats)))
 gp=mesh('Ground-layer blades and fern-like sedge accents',V,F,yard)
 for mm in mats:gp.data.materials.append(mm)
 for p,k in zip(gp.data.polygons,mi):p.material_index=k
 return ground
terrain()
def light(n,at,aim,power,size,color,kind='AREA'):
 d=D.lights.new(n,kind);d.energy=power;d.color=color
 if kind=='AREA':d.shape='DISK';d.size=size
 else:d.angle=size
 o=ob(n,d,yard);o.location=at;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
W=D.worlds.new('Humid shade or mountain clear morning');S.world=W;W.use_nodes=True
bg=W.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.245,.30,.235,1) if TROP else(.29,.38,.47,1);bg.inputs['Strength'].default_value=.33 if TROP else .43
light0=light('Main sky through a broad opening',(-7,-9,18),(0,0,4),2.1 if TROP else 2.23,.33 if TROP else .20,(1.,.86,.68) if TROP else(1.,.89,.74),'SUN')
light('Cool structural fill without a silhouette rim',(8,-3,13),(0.,0.,6.),1850. if TROP else 1350.,10.,(.70,.85,1.))
light('Separated fragments of overstory light',(5,7,21),(0,0,7),3400. if TROP else 2000.,8.,(1.,.9,.69))
def camera(n,az,wide=False):
 m=D.cameras.new(n);m.type='ORTHO';m.sensor_fit='VERTICAL';m.clip_end=170.;m.clip_start=.008
 q=ob(n,m,optic);t=empty('Aim · '+n,optic);co=q.constraints.new('TRACK_TO');co.track_axis='TRACK_NEGATIVE_Z';co.up_axis='UP_Y';co.target=t
 for time,age in ages:
  a=P.state(age);h=a['leader_height_m'];r=a['symmetry_radius_m']
  # Include the real module reach without expanding young silhouettes to adult scale.
  for b in P.axes:
   active=[row for row in DS[b.id] if row['birth']<age<row['retire']]
   if not active:continue
   center=Vector(P.xyz(b.id));extent=DIST_EXTENT[b.id%2]
   for row in active:
    p0=center+Vector(b.at(row['t']));gr=layer(age,row['birth'],row['birth']+.32);r=max(r,math.hypot(p0.x,p0.y)+extent*row['scale']*gr+.018)
  scale=max(h*1.39+.13,(2*r+.08)/(.84 if wide else .46))* (1.11 if wide else 1.)
  distance=max(.7,h*1.58);height=max(.18,h*.36+.03) if TROP else max(.22,scale*.57+h*.16)
  # Spruce B's lowest orthographic rays started beneath the ground, leaving a blue strip.
  q.location=(math.sin(az)*distance,-math.cos(az)*distance,height)
  t.location=(0.,0.,h*.475);m.ortho_scale=scale
  q.keyframe_insert('location',frame=time);t.keyframe_insert('location',frame=time);m.keyframe_insert('ortho_scale',frame=time)
 return q
S.camera=camera('Profile · same root in the whole portrait',0.24 if TROP else .28)
S['wide_review_camera']=camera('Botanical whole tree · broad light',-.78 if TROP else .54,True).name
def inspection(n,at,aim,ortho):
 o=ob(n,D.cameras.new(n),optic);o.data.type='ORTHO';o.data.sensor_fit='VERTICAL';o.data.ortho_scale=ortho;o.data.clip_start=.005
 o.location=at;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
if TROP:
 inspection('Detail · trunk sheets and fine dry lips',(1.05,-3.6,4.45),(.12,0,3.7),2.84)
else:
 picked=next(b for b in P.axes if b.cluster and 16<b.birth<24)
 p0=Vector(P.xyz(picked.id))+Vector(picked.at(.93));inspection('Detail · fresh needles with the same real twig',(p0.x+.32,p0.y-.44,p0.z+.23),p0,.34)
txt=D.texts.new('READ ME · '+P.species)
txt.write(LED['seasonal_note']+'\n\nOne persistent native Blender tree, metres at native scale. Age Years and Day are independent clocks on the named control; Wind is live deformation. Motion and lifecycle are illustration, not scientific simulation. No app integration. Photos are reference only and are not included. No externally linked resources.\n')
G=D.texts.new('Native age witnesses and artist controls')
G.write(json.dumps({k:v for k,v in LED.items()if k!='genome_axes'},indent=2))
D.texts.new('Actual supported distal foliage geometry').write(json.dumps({'templates':[{'individual_organs':m.leaf_count,'connected_woody_shoots':m.shoot_count,'organ_length_m':[min(m.organ_lengths),max(m.organ_lengths)]}for m in DIST],'persistent_additive_sites':sum(map(len,DS.values())),'visual_validation':'Requires native review; actual solid mesh plants, not a card or proxy.'},indent=2))
S.frame_set(43);S.camera=optic.objects['Profile · same root in the whole portrait']
assert not bpy.utils.blend_paths(absolute=False,packed=False)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT.resolve()),compress=True,check_existing=False)
print('EXACT NATIVE CHECKPOINT',K,len(P.axes),len(D.objects),len(D.node_groups),OUT.stat().st_size,flush=True)
