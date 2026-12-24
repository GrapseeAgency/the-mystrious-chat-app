"""Build an original, editable Blender scene. Build-only; never renders.
Usage: blender -b -t 1 --factory-startup --python-exit-code 5 --python author.py -- --species SLUG --output NEW_DIR
Native source uses no external image files, scripts, text drivers, or runtime dependency.
"""
import bpy,math,random,json,sys,argparse,hashlib,os
from pathlib import Path
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from plant_graph import graph,validate,along,SPECIES
from organs import Geo,tube,ellipsoid,leaf,foliage_geo,rho_truss,cam_flower,bud_geo,fruit_geo,rose_bell,pioneer_geo,shell_grid
V=Vector; PI=math.pi; TAU=2*PI
p=argparse.ArgumentParser();p.add_argument("--species",required=True,choices=SPECIES);p.add_argument("--output",required=True)
if "--" not in sys.argv: raise SystemExit("arguments must follow --")
args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
slug=args.species
cfg,axes,sites=graph(slug);proof=validate(slug);rho=slug.startswith("rhodo");rng=random.Random(cfg["seed"]+503)
H=cfg["adult_height_m"];R=cfg["canopy_radius"];S=cfg["shoot_length"]
def filehash(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()

def color(h):
 h=h.lstrip("#"); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1.,)
# Fresh scene only; never opens previous tree source.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.name=cfg["taxon"]+" | Evergreen living years"
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.;scene.frame_start=1;scene.frame_end=720;scene.render.fps=32
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.cycles.max_bounces=6;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3;scene.cycles.transparent_max_bounces=4
scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.render.threads_mode='FIXED';scene.render.threads=2
scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
def collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
wood=collection("01 • persistent wood & rooted axes")
leafc=collection("02 • evergreen distal organs")
flowers=collection("03 • phenology | bud, corolla & capsule")
environment=collection("04 • rooted garden floor")
cameras=collection("05 • portrait & botanical optics")
lighting=collection("06 • natural daylight")
def obj(name,data,coll,location=(0,0,0)):
 o=bpy.data.objects.new(name,data);coll.objects.link(o);o.location=location;return o

materials=[];M={}
def material(name,base,rough=.45,spec=.33,subs=0.,noise=None,bump=None,translucency=0.,metric_colour=False):
 ma=bpy.data.materials.new(name);ma.use_nodes=True;ma.diffuse_color=color(base)
 nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get("Principled BSDF");outn=nd.get("Material Output")
 bs.inputs["Base Color"].default_value=color(base);bs.inputs["Roughness"].default_value=rough;bs.inputs["Specular IOR Level"].default_value=spec
 bs.inputs["Subsurface Weight"].default_value=subs
 if "Subsurface Radius" in bs.inputs:bs.inputs["Subsurface Radius"].default_value=(.15,.07,.04)
 if noise:
  tex=nd.new("ShaderNodeTexNoise");tex.label="Small biological colour variation";tex.inputs["Scale"].default_value=noise[0];tex.inputs["Detail"].default_value=3.0;tex.inputs["Roughness"].default_value=.66
  co=nd.new("ShaderNodeTexCoord");lk.new(co.outputs["Object" if metric_colour else "Generated"],tex.inputs["Vector"])
  ramp=nd.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].position=.24;ramp.color_ramp.elements[0].color=color(noise[1]);ramp.color_ramp.elements[1].position=.79;ramp.color_ramp.elements[1].color=color(noise[2]);lk.new(tex.outputs["Fac"],ramp.inputs[0]);lk.new(ramp.outputs["Color"],bs.inputs["Base Color"])
 if bump:
  texb=nd.new("ShaderNodeTexNoise");texb.label="Physical microrelief";texb.inputs["Scale"].default_value=bump[0];texb.inputs["Detail"].default_value=3.;texb.inputs["Roughness"].default_value=.73
  co=nd.new("ShaderNodeTexCoord");mapping=nd.new("ShaderNodeVectorMath");mapping.operation='MULTIPLY';mapping.inputs[1].default_value=bump[3] if len(bump)>3 else (1,1,1)
  lk.new(co.outputs["Object"],mapping.inputs[0]);lk.new(mapping.outputs[0],texb.inputs["Vector"])
  b=nd.new("ShaderNodeBump");b.inputs["Strength"].default_value=bump[1];b.inputs["Distance"].default_value=bump[2];lk.new(texb.outputs["Fac"],b.inputs["Height"]);lk.new(b.outputs["Normal"],bs.inputs["Normal"])
 if translucency:
  tr=nd.new("ShaderNodeBsdfTranslucent");tr.inputs["Color"].default_value=color(base)
  mix=nd.new("ShaderNodeMixShader");mix.inputs[0].default_value=translucency
  lk.new(bs.outputs[0],mix.inputs[1]);lk.new(tr.outputs[0],mix.inputs[2]);lk.new(mix.outputs[0],outn.inputs["Surface"])
 M[name]=len(materials);materials.append(ma);return ma
# Rhododendron bark: rough, flaking gray-brown. Camellia: smoother gray-brown/mottled lenticels.
material("root_bark","493d30",.83,.22,noise=(12,"383a31","6b6356"),bump=(38,.68,.006,(1.5,1.5,.70)),metric_colour=True)
material("rho_bark","514a40",.83,.23,noise=(14,"3c3932","786c5d"),bump=(39,.70,.008,(1.5,1.5,.53)),metric_colour=True)
material("rho_twig_brown","6e5943",.62,.25,noise=(7,"4c4a37","826e4e"),bump=(71,.50,.0035,(1,1,.60)))
material("twig_rho","797341",.52,.29,noise=(11,"414d2b","999151"),bump=(90,.24,.001,(1,1,1)))
material("cam_bark","76695e",.70,.28,noise=(12,"5b564d","95877a"),bump=(57,.4,.0025,(1.1,1.1,.75)),metric_colour=True)
material("cam_twig_brown","685348",.52,.31,noise=(8,"443d39","8b6257"),bump=(86,.35,.0019,(1,1,.72)))
material("twig_cam","685547",.47,.33,noise=(11,"4a4a32","8e6157"),bump=(89,.25,.0012,(1,1,.85)))
material("leaf_dark","21472c",.34 if rho else .24,.42,.026,noise=(13,"163e26","355337"),bump=(290,.14,.00043),translucency=.09)
material("leaf_green","315f36",.36 if rho else .25,.40,.027,noise=(15,"264c2c","53743d"),bump=(260,.12,.00040),translucency=.115)
material("leaf_deep","1b3a27",.37 if rho else .27,.39,.02,noise=(16,"173927","38573b"),bump=(310,.15,.0004),translucency=.07)
material("leaf_new","6d8b3b",.35,.38,.028,noise=(15,"496b32","94a34c"),bump=(240,.10,.00035),translucency=.14)
material("rho_under","b4aa89",.67,.22,noise=(36,"83765e","cbc3a3"),bump=(590,.28,.00052),translucency=.02)
material("cam_under","79915d",.47,.26,noise=(22,"4e7744","9eaa76"),bump=(350,.16,.00025),translucency=.08)
material("vein_rho","8e9770",.49,.22);material("vein_cam","91a66a",.38,.30)
material("leaf_vein_shadow","526846",.49,.22)
material("rho_petals","c32935",.41,.31,.075,noise=(12,"781c2a","e3474a"),bump=(340,.10,.0002),translucency=.05)
material("rho_petals_inside","d03a40",.38,.32,.075,noise=(14,"aa182e","ef6263"),bump=(340,.09,.00022),translucency=.065)
material("rho_throat","a51f31",.44,.28,.065);material("rho_fleck","5a1b32",.49,.26,.035)
material("rho_filament","d37672",.49,.28);material("rho_anther","6e3c35",.52,.22);material("rho_stigma","a8995c",.50,.22)
material("rho_pedicel","91634b",.66,.23,noise=(18,"68563b","a27c57"),bump=(320,.15,.0005))
material("sepal","63734b",.60,.26);material("bud_rho","987a49",.65,.24,noise=(12,"72543c","b69c68"),bump=(320,.22,.0004))
material("cam_petal","cb5f7d",.36,.33,.115,noise=(15,"bc4568","ee94ab"),bump=(330,.11,.00023),translucency=.06)
material("cam_petal_light","dc7b95",.40,.31,.11,noise=(15,"c65479","f1b1c2"),bump=(340,.09,.00022),translucency=.06)
material("cam_petal_back","cb6781",.50,.27,.09,noise=(15,"b75c75","e09aac"),bump=(320,.13,.00029),translucency=.05)
material("cam_filament","f4e9c5",.47,.25,.01);material("cam_anther","d5a822",.59,.22);material("cam_style","e2df97",.46,.23)
material("bud_cam","75804a",.57,.25,noise=(19,"635d37","9aa46a"),bump=(320,.18,.0004))
material("rho_capsule","725439",.68,.22,noise=(12,"493e27","90734d"),bump=(220,.4,.001))
material("cam_capsule","687b45",.52,.25,noise=(14,"43532b","879851"),bump=(220,.23,.00055))
material("capsule_suture","6b5a36",.67,.20)
# Use metric Object coordinates for both colour and relief, not terrain-normalized Generated coordinates.
# The old 2.4 cm bump swirled into false marble in the portrait. Granular humus uses millimetric relief.
soil_mat=material("soil","4b493b",.95,.10,noise=(2.8,"3d3b31","65614a"),bump=(75,.55,.0018,(1,1,1)),metric_colour=True)
nd=soil_mat.node_tree.nodes;lk=soil_mat.node_tree.links;bs=nd.get("Principled BSDF")
colour_ramp=next(n for n in nd if n.bl_idname=="ShaderNodeValToRGB")
co=nd.new("ShaderNodeTexCoord");tex=nd.new("ShaderNodeTexNoise");tex.inputs["Scale"].default_value=58;tex.inputs["Detail"].default_value=2.1;lk.new(co.outputs["Object"],tex.inputs["Vector"])
ramp=nd.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].position=.17;ramp.color_ramp.elements[0].color=color("4c4639");ramp.color_ramp.elements[1].position=.83;ramp.color_ramp.elements[1].color=color("79725e");lk.new(tex.outputs["Fac"],ramp.inputs[0])
mix=nd.new("ShaderNodeMixRGB");mix.blend_type="MIX";mix.inputs[0].default_value=.37;lk.new(colour_ramp.outputs["Color"],mix.inputs[1]);lk.new(ramp.outputs["Color"],mix.inputs[2]);lk.new(mix.outputs[0],bs.inputs["Base Color"])
material("litter_deep","4f4030",.90,.10);material("litter_tan","87714f",.86,.12);material("litter_decay","6d5f3f",.91,.12)
material("grass_light","8c9054",.65,.21,translucency=.09);material("grass_shadow","53603a",.72,.17,translucency=.07);material("grass_dry","aa9761",.78,.16)
material("stone","8a8775",.84,.18,noise=(12,"534e45","aba698"),bump=(54,.4,.008))
def animation_interpolation(owner,mode='LINEAR'):
 ad=owner.animation_data
 if ad and ad.action:
  for fc in ad.action.fcurves:
   for kp in fc.keyframe_points:kp.interpolation=mode
def key(owner,prop,frame,value):
 setattr(owner,prop,value);owner.keyframe_insert(data_path=prop,frame=max(1,int(frame)))
def scale_keys(o,rows):
 # Scale evolves continuously. A physically absent organ is culled only when
 # below the microscopic authored threshold, avoiding invisible BVH instances.
 rows=sorted(rows)
 for f,s in rows:
  v=max(.00001,float(s));key(o,"scale",f,(v,v,v));key(o,"hide_render",f,v<=.00001)
 for (f,s),(nf,ns) in zip(rows,rows[1:]):
  if s<=.00001 and ns>.00001 and nf>f+1:key(o,"hide_render",f+1,False)
 animation_interpolation(o)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path=="hide_render":
   for kp in fc.keyframe_points:kp.interpolation="CONSTANT"
# Actual Blender mapped taper profile preserves the original centerline, but the
# active meristem has a narrow tip even when Bevel Factor is inside a thick adult curve.
# Documented Blender 4.3 Curve.taper_radius_mode='MULTIPLY', use_map_taper=True.
taper_data=bpy.data.curves.new("Living axial tip profile",'CURVE');taper_data.dimensions='2D'
taper_data.resolution_u=1;tp=taper_data.splines.new('POLY')
taper_profile=[(0.,1.),(.60,1.),(.80,.95),(.90,.75),(.96,.42),(.985,.19),(1.,.085)]
tp.points.add(len(taper_profile)-1)
for bp,(x,y) in zip(tp.points,taper_profile):bp.co=(x,y,0,1)
taper=obj("Mapped distal growth taper (native non-surface controller)",taper_data,wood)
taper.hide_render=True
def curve_for(a):
 c=bpy.data.curves.new("axis-%04d "%a.id+a.kind,'CURVE');c.dimensions='3D'
 c.resolution_u=1;c.bevel_resolution=3 if a.order<=1 else 1;c.fill_mode='FULL';c.use_fill_caps=True
 c.bevel_factor_mapping_start='SPLINE';c.bevel_factor_mapping_end='SPLINE'
 if a.order>=0:c.taper_object=taper;c.taper_radius_mode='MULTIPLY';c.use_map_taper=True
 sp=c.splines.new('POLY');sp.points.add(len(a.points)-1);rmax=max(a.radii)
 for b,p,r in zip(sp.points,a.points,a.radii):b.co=(*p,1);b.radius=r/rmax
 m="root_bark" if a.order<0 else ("rho_bark" if rho else "cam_bark") if a.order<=1 else ("rho_twig_brown" if rho else "cam_twig_brown") if a.order<=3 else ("twig_rho" if rho else "twig_cam")
 c.materials.append(materials[M[m]])
 o=obj("%04d | %s | parent %d"%(a.id,a.kind,a.parent),c,wood);o["axis_id"]=a.id;o["parent_axis"]=a.parent;o["arc_station"]=a.station;o["growth_birth_frame"]=a.birth;o["growth_end_frame"]=a.end
 # Metric growth: immutable centerline grows by native arc reveal; thickness changes independently.
 if a.kind=="trunk":
  for f,v in [(1,.043),(a.end,1.),(720,1.)]:key(c,"bevel_factor_end",f,v)
  for f,v in [(1,rmax*.035),(40,rmax*.09),(110,rmax*.23),(190,rmax*.53),(258,rmax*.81),(365,rmax),(720,rmax)]:key(c,"bevel_depth",f,v)
 elif a.kind=="root":
  for f,v in [(1,.03),(a.end,1.),(720,1.)]:key(c,"bevel_factor_end",f,v)
  for f,v in [(1,rmax*.09),(a.end,rmax*.5),(365,rmax),(720,rmax)]:key(c,"bevel_depth",f,v)
 else:
  for f,v in [(1,0.),(max(1,a.birth-1),0.),(a.birth,.0001),(a.end,1.),(720,1.)]:key(c,"bevel_factor_end",f,v)
  for f,v in [(1,rmax*.05),(max(1,a.birth-1),rmax*.05),(a.birth,rmax*.08),(a.end,rmax*.68),(365,rmax),(720,rmax)]:key(c,"bevel_depth",f,v)
 animation_interpolation(c)
 return o
wood_objects=[curve_for(a) for a in axes]
# Shared editable mesh prototypes; instances remain ordinary mesh objects, not proxy cards.
FOL=[];NEW=[];PIONEER=[];BLOOM=[];BUD=[];FRUIT=[];shoot_lengths=[]
for j in range(8):
 PIONEER.append(pioneer_geo(rho,cfg,j,M).mesh(bpy,slug+" | pioneer leaf %d"%j,materials))
 g,l=foliage_geo(rho,cfg,j,M);FOL.append(g.mesh(bpy,slug+" | shoot foliage %d"%j,materials));shoot_lengths.append(l)
 g,l2=foliage_geo(rho,cfg,j,M,True);NEW.append(g.mesh(bpy,slug+" | replacement flush %d"%j,materials))
 g=rho_truss(cfg,j,M) if rho else cam_flower(cfg,j,M)
 BLOOM.append(g.mesh(bpy,slug+" | flower anatomy %d"%j,materials))
 BUD.append(bud_geo(rho,cfg,j,M).mesh(bpy,slug+" | flower bud %d"%j,materials))
 FRUIT.append(fruit_geo(rho,cfg,j,M).mesh(bpy,slug+" | capsule %d"%j,materials))
def mesh_link(name,data,coll,parent=None,location=(0,0,0)):
 o=obj(name,data,coll,location)
 if parent:o.parent=parent;o.location=location
 return o
def wind_keys(o,phase):
 for f in range(1,721,16):
  t=f/32.
  o.rotation_euler=(.023*math.sin(t*3.8+phase*TAU)+.008*math.sin(t*8.8+phase*4),.034*math.sin(t*2.7+phase*TAU+1),.012*math.sin(t*3.1+phase*TAU))
  o.keyframe_insert(data_path="rotation_euler",frame=f)
 animation_interpolation(o)
foliage_objects=[];pioneer_objects=[];flower_objects=[];bud_objects=[];fruit_objects=[];support_groups=[]
flower_support=[]
for i,s in enumerate(sites):
 variant=s["variant"];b=s["birth"];phase=s["phase"]
 root=obj("Shoot seat %04d | axis %d"%(i,s["axis"]),None,leafc,s["point"])
 root.rotation_mode='QUATERNION';root.rotation_quaternion=V((0,0,1)).rotation_difference(V(s["tangent"]).normalized())
 root["parent_axis_id"]=s["axis"];root["source_seat_m"]=s["point"];root["birth_frame"]=b
 wind=obj("Breeze joint %04d"%i,None,leafc);wind.parent=root;wind.location=(0,0,0);wind_keys(wind,phase)
 support_groups.append(root)
 if s.get("interim"):
  root["parent_arc_station"]=s["station"]
  f=mesh_link("Juvenile pioneer foliage %04d"%i,PIONEER[variant],leafc,wind)
  # Only a leaf mesh is renewed; persistent source wood is never scaled down.
  scale_keys(f,[(1,.00001),(max(1,b-1),.00001),(b,.02),(b+13,.6),(b+25,1),
    (s["fade_start"],1),(s["fade_end"],.00001),(720,.00001)])
  pioneer_objects.append(f)
  continue
 f=mesh_link("Evergreen leaf cohort %04d"%i,FOL[variant],leafc,wind)
 init=[(1,.00001),(max(1,b-1),.00001),(b,.015),(b+15,.48),(b+30,1.)]
 if s.get("juvenile"):
  # Nurse leaves from the young leader are replaced as mature scaffold develops.
  init+=[(max(b+33,150),1),(max(b+63,205),.00001),(720,.00001)]
 else:init+=[(410,1),(720,1)]
 scale_keys(f,init);foliage_objects.append(f)
 # Distributed spring replacement: at adult stage only some shoots add a small new cohort; virtually all older foliage survives.
 if not s.get("juvenile") and phase<.42:
  n=mesh_link("New flush %04d"%i,NEW[variant],leafc,wind)
  st=int((429 if rho else 419)+phase*42);scale_keys(n,[(1,.00001),(st,.02),(st+28,1),(720,1)])
 if not s["flower"]:continue
 L=shoot_lengths[variant];shift=round((phase-.5)*22); 
 point=(0,0,L) if rho else (.002,0,L*.90)
 bud=mesh_link("Resting bud %04d"%i,BUD[variant],flowers,wind,point);bl=mesh_link("Open flower %04d"%i,BLOOM[variant],flowers,wind,point)
 capsule=mesh_link("Fruit capsule %04d"%i,FRUIT[variant],flowers,wind,point)
 if not rho:bl.rotation_euler=(.20*math.sin(phase*TAU),.50*math.cos(phase*TAU),phase*TAU);bud.rotation_euler=bl.rotation_euler;capsule.rotation_euler=bl.rotation_euler
 # Young stages have no decorative premature bloom. Both are broadleaf evergreens.
 first_start=max((374 if rho else 358)+shift,b+40)
 first_peak=max((407 if rho else 390)+shift,first_start+20)
 first_end=max((447 if rho else 429)+shift,first_peak+22)
 return_start=(683 if rho else 665)+shift
 return_peak=min(718,(714 if rho else 699)+shift)
 scale_keys(bud,[(1,.00001),(b+30,.00001),(first_start-7,.40),(first_start-3,1),(first_peak,.00001),(first_end+6,.00001),(590+shift,.08),(638+shift,.72),(return_start-1,1),(return_peak,.00001),(720,.00001)])
 scale_keys(bl,[(1,.00001),(first_start-1,.00001),(first_start,.12),(first_peak,1),(first_peak+15,.95),(first_end,.00001),(return_start-1,.00001),(return_start,.1),(return_peak,1),(720,.97)])
 # only some flowers fruit; plant age is held adult through these phases.
 if phase<.32:
  scale_keys(capsule,[(1,.00001),(first_end-1,.00001),(first_end,.06),(500,.80),(548,1),(585,.90),(610,.00001),(720,.00001)])
 else:scale_keys(capsule,[(1,.00001),(720,.00001)])
 flower_objects.append(bl);bud_objects.append(bud);fruit_objects.append(capsule);flower_support.append((s,bl,first_end))
# Tiny natural seedling at first frame, supported on already revealed lower trunk.
q,tan=along(axes[0].points,.038);g=Geo();S0=.035
tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M["twig_rho"] if rho else M["twig_cam"],7)
for k in range(3):
 leaf(g,rho,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012 if rho else .022,.006,.05+.10*k,rng,M,True)
seed=obj("Initial juvenile true leaves",g.mesh(bpy,"Seedling | actual true leaf shells",materials),leafc,q);seed.rotation_mode='QUATERNION';seed.rotation_quaternion=V((0,0,1)).rotation_difference(V(tan).normalized())
scale_keys(seed,[(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)])
# Vegetative terminal meristem follows only the actual advancing main leader.
# It is a small true bud with young protective sheaths, not a decorative full-size leaf.
mer=Geo();ellipsoid(mer,(0,0,.012),(.0055,.0050,.013),M["leaf_new"],10,7)
for k in range(3):
 leaf(mer,rho,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045 if rho else .007,.002,rng.uniform(.8,1.1),rng,M,True)
meristem=obj("Advancing main apical vegetative bud",mer.mesh(bpy,"Main growth meristem | true miniature tissues",materials),leafc)
meristem.rotation_mode='QUATERNION';meristem["attached_axis"]=0
for f in range(1,axes[0].end+1):
 u=.043+.957*(f-1)/(axes[0].end-1);q,v=along(axes[0].points,u)
 key(meristem,"location",f,q);key(meristem,"rotation_quaternion",f,V((0,0,1)).rotation_difference(V(v).normalized()))
scale_keys(meristem,[(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)])
for fc in meristem.animation_data.action.fcurves:
 if fc.data_path=="hide_render":
  for kp in fc.keyframe_points:kp.interpolation="CONSTANT"
# Soft natural understory. Continuous grade holds root and does not reveal floating trunk.
def terrain(x,y):
 d=math.hypot(x,y)/H;t=min(1,max(0,(d-.16)/.34));return .004+t*(.017*H*math.sin(.69*x/H*TAU)*math.cos(.44*y/H*TAU)+.008*H*math.sin(.81*x/H*TAU+.66*y/H*TAU))
gg=Geo();N=100;span=H*4.4
for i in range(N+1):
 for j in range(N+1):
  x=(i/N-.5)*span;y=(j/N-.5)*span;gg.vertex((x,y,terrain(x,y)))
for i in range(N):
 for j in range(N):
  a=i*(N+1)+j;gg.quad(a,a+N+1,a+N+2,a+1,M["soil"])
o=obj("Rooted terrain • shade soil",gg.mesh(bpy,"Undulating humus",materials),environment)
# Set local soil grade to root base exactly via raised central litter radius; butt flare stays on ground.
# Grass blades and understated stones, no canopy placeholders.
grass=Geo();stones=Geo()
# Irregular understory patches rather than evenly scattered uniform spikes.
patches=[(rng.uniform(-H,H),rng.uniform(-H*.88,H*.75),rng.uniform(.12,.33)*H) for _ in range(42)]
for i in range(2400):
 a=rng.random()*TAU
 if i<1900:
  cx,cy,pr=patches[i%len(patches)];r=pr*math.sqrt(rng.random());x=cx+r*math.cos(a);y=cy+r*math.sin(a)
 else:
  r=(.10+rng.random()**.66*1.33)*H;x=r*math.cos(a);y=r*math.sin(a)
 if math.hypot(x,y)<max(.30,cfg["base_radius"]*1.8):continue
 z=terrain(x,y)
 for k in range(rng.randint(3,6)):
  phi=rng.random()*TAU;L=rng.uniform(.055,.138)*(1 if rho else .80); w=rng.uniform(.004,.010)
  e=V((math.cos(phi),math.sin(phi),0));perp=V((-e.y,e.x,0));px=x+rng.uniform(-.026,.026);py=y+rng.uniform(-.026,.026);p=V((px,py,terrain(px,py)))
  a0=grass.vertex(p+perp*w/2);a1=grass.vertex(p-perp*w/2);b=grass.vertex(p+e*L*.19+V((0,0,L*.58))+perp*w*.38);c=grass.vertex(p+e*L*.19+V((0,0,L*.58))-perp*w*.38);d=grass.vertex(p+e*L*.51+V((0,0,L*.9)))
  mat=M[rng.choice(("grass_shadow","grass_shadow","grass_light","grass_dry"))];grass.quad(a0,a1,c,b,mat);grass.face((b,c,d),mat)
for i in range(73):
 a=rng.random()*TAU;r=rng.uniform(.12,.83)*H;x=r*math.cos(a);y=r*math.sin(a);sz=rng.uniform(.016,.061)*(1 if rho else .8)
 ellipsoid(stones,(x,y,terrain(x,y)+sz*.2),(sz,sz*rng.uniform(.6,1.35),sz*.34),M["stone"],8,5)
obj("Sedge and grass • real blades",grass.mesh(bpy,"Understory blade mesh",materials),environment)
obj("Weathered small stones",stones.mesh(bpy,"Gravel field",materials),environment)
# Attached ground litter has curled individual blades with finite thickness, not a texture or a flat card.
litter=Geo()
for j in range(255):
 phi=rng.random()*TAU;r=(rng.random()**.52)*R*1.18;x=r*math.cos(phi);y=r*math.sin(phi)
 if r<cfg["base_radius"]*1.4:continue
 th=rng.random()*TAU;L=rng.uniform(cfg["leaf_min"]*.60,cfg["leaf_max"]*.92);W=L*(.31 if rho else .50);curl=rng.uniform(.15,.40)*L
 def blade(u,v,_i):
  along=L*u;across=W*.5*max(.016,math.sin(PI*u)**.72)*v
  return (along,across,.003+curl*(.26+.74*u*u)+.06*W*v*v)
 def tx(p):
  xx=x+p.x*math.cos(th)-p.y*math.sin(th);yy=y+p.x*math.sin(th)+p.y*math.cos(th)
  return V((xx,yy,terrain(xx,yy)+p.z))
 m=M[rng.choice(("litter_deep","litter_tan","litter_decay"))];shell_grid(litter,blade,12,4,m,m,.0006,tx)
obj("Weathered leaf litter",litter.mesh(bpy,"Forest floor fallen evergreen leaves",materials),environment)
# Individual falling blossoms/corollas selected from real seats; authored time-compressed arc to moist ground.
# No recycled stock video or fake particle overlay.
bell_drop=None
if rho:
 drop_geo=Geo();rose_bell(drop_geo,(0,0,0),(0,0,1),rng,M);bell_drop=drop_geo.mesh(bpy,"Detached individual true fused corolla",materials)
for j,(s,orig,fe) in enumerate(flower_support[::max(1,len(flower_support)//12)][:12]):
 v=s["variant"];pt=V(s["point"])+V(s["tangent"]).normalized()*shoot_lengths[v]
 landing=V((pt.x+.12*math.sin(j*2),pt.y+.15*math.cos(j*2),terrain(pt.x,pt.y)+.018))
 fo=obj("Detached flower %02d"%j,bell_drop if rho else BLOOM[v],environment,pt);f0=fe-2;f1=f0+max(11,int(10+pt.z*3));	
 scale_keys(fo,[(1,.00001),(f0-1,.00001),(f0,.58 if rho else .93),(f1,.55 if rho else .89),(571,.30),(605,.00001),(720,.00001)])
 key(fo,"location",1,pt);key(fo,"location",f0,pt);key(fo,"location",f0+(f1-f0)//2,(pt+landing)*.5+V((.05*math.sin(j),.035,0)));key(fo,"location",f1,landing);key(fo,"location",720,landing)
 key(fo,"rotation_euler",1,(0,0,0));key(fo,"rotation_euler",f0,(.2,.4,j));key(fo,"rotation_euler",f1,(1.22,1.05,j+.5));animation_interpolation(fo)
# Fixed root lens for real relative scale: explicit secondary close inspection camera, never cuts hidden in main film.
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
cam_data=bpy.data.cameras.new("Profile portrait | fixed root lens")
cam=obj("Main fixed root portrait",cam_data,cameras,(H*.82,-H*2.68,H*.68))
cam_data.lens=46 if rho else 43;cam_data.sensor_fit='VERTICAL';cam_data.sensor_height=24;cam_data.clip_start=.03;cam_data.clip_end=H*18
aim(cam,(0,0,H*.51));scene.camera=cam
cam_data.dof.use_dof=False
# Optional real macro camera focuses the first favorable front-facing bloom seat; explicit separate review.
front=min(flower_support,key=lambda x: x[0]["point"][1]-.4*x[0]["point"][2])
peer=front[0];center=V(peer["point"])+V(peer["tangent"]).normalized()*shoot_lengths[peer["variant"]]
detaild=bpy.data.cameras.new("Botanical inspection | independent");detail=obj("Detail camera • authored bloom anatomy",detaild,cameras,center+V((.31,-.47,.18) if rho else (.19,-.34,.13)));detaild.lens=58;detaild.clip_start=.008;detaild.clip_end=H*12;aim(detail,center+V((0,0,.018)))
detaild.dof.use_dof=True;detaild.dof.focus_distance=(detail.location-center).length;detaild.dof.aperture_fstop=7.1
# Daylight, restrained soft shadow. No external images, no audio.
world=bpy.data.worlds.new("Clear sheltered garden sky");world.use_nodes=True;scene.world=world
nd=world.node_tree.nodes;lk=world.node_tree.links;sky=nd.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_rotation=math.radians(148);sky.sun_elevation=math.radians(32);sky.altitude=.28;sky.air_density=1.0;sky.dust_density=.72;sky.ozone_density=1.08
sky.sun_disc=False
lk.new(sky.outputs["Color"],nd["Background"].inputs["Color"]);nd["Background"].inputs["Strength"].default_value=.32
sun_data=bpy.data.lights.new("Soft oblique sunlight",'SUN');sun=obj("Sun • oblique",sun_data,lighting,(0,0,H*2));sun_data.energy=2.5;sun_data.angle=math.radians(7);sun_data.color=(1.,.88,.74);sun.rotation_euler=(math.radians(33),math.radians(-37),math.radians(-28))
area_data=bpy.data.lights.new("Open sky fill",'AREA');area=obj("Sky fill",area_data,lighting,(-H*.65,-H*.9,H*1.2));area_data.energy=900*(H/4.8)**2;area_data.shape='DISK';area_data.size=H*.9;area_data.color=(.80,.88,1.);aim(area,(0,0,H*.54))
markers=[(1,"Tiny rooted seedling"),(85,"Juvenile first laterals"),(180,"Increasing persistent scaffold"),(280,"Growing adult scaffold"),(365,"Mature evergreen winter buds"),(404 if rho else 390,"Spring red trusses" if rho else "Pink early flowering"),(462,"Post bloom new leaves • evergreens retain old foliage"),(533,"Developing fruit and mature leaves"),(594,"Mature autumn foliage retained"),(648,"Winter dormant flower buds"),(708,"Return to bloom")]
for f,label in markers:scene.timeline_markers.new(label,frame=f)
scene["taxon"]=cfg["taxon"];scene["biome"]="Temperate/subtropical evergreen sheltered garden"
scene["growth_model"]="Fixed root, immutable arc length stations, mapped native distal tip taper, independent radial thickening and advancing meristem. Dedicated connected leafy spurs build a real crown volume. No whole-tree scale-up."
scene["phenology_model"]="Illustrative adult seasonal year; keep old leaves, partial spring renewal, open flowers then capsule development and renewed overwintering buds."
scene["app_status"]="Editable authored lifecycle render source, not integrated in application or linked to activity yet."
scene["film_sample_frames"]="1,3,5,...,719 -> 16 fps, duration 22.5s; no interpolation"
scene["primary_reference_1"]="Flora of China species treatment, local botanical-reference ledger"
scene["primary_reference_2"]="Kew POWO; institutional morphology & cultivated phenotype refs"
scene["revision"]="V1e — scout-evidence response, additive source rather than replacement"
scene["source_engine_sha256"]=filehash(HERE/"plant_graph.py")+":"+filehash(HERE/"organs.py")
scene["reference_caption"]="Arafat's attached visual species comparison: crimson Tree Rhododendron and pink Japanese Camellia"
# Embedded source graph for inspection in native Blender (no external dependency during playback).
from dataclasses import asdict
gtext=bpy.data.texts.new("Living tree axial graph.json")
gtext.write(json.dumps(dict(config=cfg,axes=[asdict(a) for a in axes],sites=sites),separators=(',',':')))
# Verify structural/editor state before write. This is source/native evaluation, not visual render proof.
for frame in (1,180,365,410,533,648,710):
 scene.frame_set(frame);bpy.context.view_layer.update()
 if frame>=365:
  assert all(o.data.bevel_factor_end>.99999 for o in wood_objects),"whole wood has not completed"
  assert sum(1 for f in foliage_objects if f.scale.x>.9)>int(len(foliage_objects)*.95),"evergreen foliage loss"
 if frame==180:assert sum(1 for f in pioneer_objects if f.scale.x>.45)>20
 if frame==1:assert wood_objects[0].data.bevel_factor_end<.05 and seed.scale.x>.5
# Stage source ends at flowering frame for pleasant interactive initial inspection; timeline remains at frame 1 on restart? set full bloom for collaborator.
scene.frame_set(407 if rho else 390)
assert len(scene.objects)>1800
scene.camera=cam
scene.render.filepath="//frames/"
name="Rhododendron-Arboreum-Crimson-Corymb-v1e.blend" if rho else "Camellia-Japonica-Winter-Rose-v1e.blend"
target=out/name
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
proof.update(dict(blender_version=bpy.app.version_string,scene=scene.name,editable_axes=len(wood_objects),editable_organs=len(foliage_objects),pioneer_leaf_instances=len(pioneer_objects),open_flower_instances=len(flower_objects),bud_instances=len(bud_objects),fruit_instances=len(fruit_objects),total_objects=len(scene.objects),complete_frames="Odd-source f1..719 at 16 fps; not yet rendered",source_sha256={x:filehash(HERE/x) for x in ("plant_graph.py","organs.py","author.py")},file=name,size_bytes=target.stat().st_size,sha256=filehash(target),scope="Native scene built, structural checks only; not advertised as render, photorealism or application integration",external_image_count=sum(1 for im in bpy.data.images if im.source=='FILE' and not im.packed_file)))
assert proof["external_image_count"]==0
(out/"native-source-receipt.json").write_text(json.dumps(proof,indent=2)+"\n")
print("SEALED_EDITABLE_NATIVE_SOURCE",json.dumps(proof))
