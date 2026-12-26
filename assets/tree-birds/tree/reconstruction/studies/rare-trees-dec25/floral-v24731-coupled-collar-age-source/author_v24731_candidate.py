"""V24731 actual coupled species-specific living juvenile cambium candidate.
Preserve exact previous V246 rooted graph, adult coordinates and biology.
Age-local coupled cambial physical radii on true parent/child junctions,
independent same bundled full body KeyBlock byte contract, genuine original
shoot/curve physical source owner movement and five precise early Camellia
leaf unfolding pose corrections without new foliage or retiming. Source only,
no native launch or transfer without separately reviewed guard.
"""
import bpy,math,random,json,sys,argparse,hashlib,os,time
from array import array
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
HERE=Path(__file__).resolve().parent;ENGINE=HERE.parent/"floral-pair-engine-v2.3-root-ribs";JUVENGINE=HERE.parent/"floral-v24-juvenile-persistence";SURFENGINE=HERE.parent/"floral-v241-juvenile-surface-seats";APICAL=HERE.parent/"floral-v2421-apical-runtime-source";REFINE=HERE.parent/"floral-v243-branch-flush-bark-source";PHYS=HERE.parent/"floral-v244-apical-evaluated-skin-source";V243=HERE.parent/"floral-v243-integrated-candidate";V244=HERE.parent/"floral-v244-integrated-physical-candidate";V2441=HERE.parent/"floral-v2441-runtime-metadata-candidate"
sys.path.insert(0,str(ENGINE));sys.path.insert(0,str(JUVENGINE));sys.path.insert(0,str(SURFENGINE));sys.path.insert(0,str(APICAL));sys.path.insert(0,str(REFINE));sys.path.insert(0,str(V243));sys.path.insert(0,str(PHYS));sys.path.insert(0,str(V244));sys.path.insert(0,str(V2441));V245=HERE.parent/"floral-v245-young-branch-anatomy-source";sys.path.insert(0,str(V245));V246=HERE.parent/"floral-v246-mature-cambial-union-source";sys.path.insert(0,str(V246));sys.path.insert(0,str(HERE))
from plant_graph import graph,validate,along,SPECIES,length_fraction,depth_fraction
from coupled_collar_age_skin_v24731 import CoupledCollarAgeSkinV24731 as Skin
from native_anatomy import make_connected_wood,make_bloom_geometry,bloom_modifier,shape_frames
from graph_text_codec import encode_graph,check_stored_graph
from root_refinement import RootTerrain
from bark_refinement import refine_bark
from surface_floor import MeshGrade,litter_profile,litter_world,LITTER_THICKNESS,add_curved_local_grass
from animation_plan import branch_rows,scale_rows,visibility_rows,wind_bin,wind_samples,pioneer_rows,foliage_rows,renewal_rows,flower_rows,flower_open_rows
from organs_traced import Geo,tube,ellipsoid,leaf,foliage_geo,rho_truss,cam_flower,bud_geo,fruit_geo,rose_bell,pioneer_geo,shell_grid
from juvenile_living_organs_v241 import build_models,native_juvenile_shoot
from surface_seats import plan_surface_seats,native_surface_support
from apical_node_plan import plan_leader_nodes,surface_plan
from apical_native_organs_v244 import native_apical_nodes,make_vegetative_meristem
from branch_flush_plan import candidate_rows as branch_flush_rows,target as is_branch_flush_target
from local_cambial_tissue_codec_v2441 import add_native_local_cambial_tissue
from floor_continuation import outer_floor_source,add_existing_near_floor_blade
from chronological_flower_bud_source import corrected_flower_rows
from terminal_branch_leaf_nodes import make_candidate_plan
from native_branch_leaf_nodes import native_branch_flush_nodes
from physical_apical_emergence_pitch_v24731 import display_node,exact_new_opening_source
from physical_apical_emergence_pitch_v246 import display_node as prior_display_node
from native_owner_motion_v24731 import native_owner_controllers,native_parent_original_curve,native_parent_original_shoot,SOURCE as OWNER_SOURCE
from body_native_contract_v24731 import verify_all_native_body_keys,source_body_contract
from growing_floral_bud_support import native_apply_growing_bud_support
V=Vector; PI=math.pi; TAU=2*PI
p=argparse.ArgumentParser();p.add_argument("--species",required=True,choices=SPECIES);p.add_argument("--output",required=True)
if "--" not in sys.argv: raise SystemExit("arguments must follow --")
args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
T0=time.monotonic()
def stage(name,**metrics):
 print("AUTHOR_STAGE "+json.dumps(dict(stage=name,elapsed_seconds=round(time.monotonic()-T0,3),**metrics)),flush=True)
slug=args.species
cfg,axes,sites=graph(slug);proof=validate(slug);rho=slug.startswith("rhodo");rng=random.Random(cfg["seed"]+503)
H=cfg["adult_height_m"];R=cfg["canopy_radius"];S=cfg["shoot_length"]
skin=Skin(cfg,axes,slug,sites)
source_body_contract(slug)
if not rho:exact_new_opening_source()
stage("metric_graph_validated",axes=len(axes),sites=len(sites),connected_skin=skin.proof)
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
wood=collection("01 • welded cambial wood & editable axial skeleton")
leafc=collection("02 • evergreen distal organs")
flowers=collection("03 • phenology | bud, corolla & capsule")
environment=collection("04 • rooted garden floor")
cameras=collection("05 • portrait & botanical optics")
lighting=collection("06 • natural daylight")
# All objects and actions are built OFF the scene, then linked once. This avoids
# growing a live dependency graph during thousands of RNA edits.
pending_links=[]
def obj(name,data,coll,location=(0,0,0)):
 o=bpy.data.objects.new(name,data);o.location=location;pending_links.append((coll,o));return o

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
material("rho_bark","57463a",.83,.23,noise=(14,"46372d","826c59"),bump=(39,.47,.0031,(1.5,1.5,.62)),metric_colour=True)
material("rho_twig_brown","6e5943",.62,.25,noise=(7,"4c4a37","826e4e"),bump=(71,.50,.0035,(1,1,.60)))
material("twig_rho","797341",.52,.29,noise=(11,"414d2b","999151"),bump=(90,.24,.001,(1,1,1)))
material("cam_bark","675d50",.76,.26,noise=(12,"51483b","8b7d69"),bump=(57,.33,.0014,(1.1,1.1,.75)),metric_colour=True)
material("cam_twig_brown","685348",.52,.31,noise=(8,"443d39","8b6257"),bump=(86,.35,.0019,(1,1,.72)))
material("twig_cam","685547",.47,.33,noise=(11,"4a4a32","8e6157"),bump=(89,.25,.0012,(1,1,.85)))
# Genuine layered species and age coherent native bark refinement.
refine_bark(materials,M,color)

material("leaf_dark","21472c",.29 if rho else .24,.42,.026,noise=(13,"193b24","3c5831"),bump=(290,.14,.00043),translucency=.09)
material("leaf_green","315f36",.30 if rho else .25,.40,.027,noise=(15,"24472d","496b39"),bump=(260,.12,.00040),translucency=.115)
material("leaf_deep","1b3a27",.32 if rho else .27,.39,.02,noise=(16,"163421","314d31"),bump=(310,.15,.0004),translucency=.07)
material("leaf_new","6d8b3b",.35,.38,.028,noise=(15,"496b32","94a34c"),bump=(240,.10,.00035),translucency=.14)
material("rho_under","958568",.67,.22,noise=(36,"706148","b3a281"),bump=(590,.28,.00052),translucency=.02)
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
soil_mat=material("soil","4e4735",.96,.10,noise=(3.7,"312d24","71634b"),bump=(83,.67,.0026,(1,1,1)),metric_colour=True)
nd=soil_mat.node_tree.nodes;lk=soil_mat.node_tree.links;bs=nd.get("Principled BSDF")
colour_ramp=next(n for n in nd if n.bl_idname=="ShaderNodeValToRGB")
co=nd.new("ShaderNodeTexCoord");tex=nd.new("ShaderNodeTexNoise");tex.inputs["Scale"].default_value=58;tex.inputs["Detail"].default_value=2.1;lk.new(co.outputs["Object"],tex.inputs["Vector"])
ramp=nd.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].position=.17;ramp.color_ramp.elements[0].color=color("3a332a");ramp.color_ramp.elements[1].position=.83;ramp.color_ramp.elements[1].color=color("88785d");lk.new(tex.outputs["Fac"],ramp.inputs[0])
mix=nd.new("ShaderNodeMixRGB");mix.blend_type="MIX";mix.inputs[0].default_value=.46;lk.new(colour_ramp.outputs["Color"],mix.inputs[1]);lk.new(ramp.outputs["Color"],mix.inputs[2]);lk.new(mix.outputs[0],bs.inputs["Base Color"])
material("litter_deep","4f4030",.90,.10);material("litter_tan","87714f",.86,.12);material("litter_decay","6d5f3f",.91,.12)
material("grass_light","8c9054",.65,.21,translucency=.09);material("grass_shadow","53603a",.72,.17,translucency=.07);material("grass_dry","aa9761",.78,.16)
material("stone","8a8775",.84,.18,noise=(12,"534e45","aba698"),bump=(54,.4,.008))
stage("materials_ready",materials=len(materials))
scale_templates={};branch_templates={};wind_templates={};bloom_templates={};growth_bud_templates={};growth_bud_sites=[]
components_written=0

def animation_interpolation(owner,mode='LINEAR'):
 ad=owner.animation_data
 if ad and ad.action:
  for fc in ad.action.fcurves:
   for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else mode

def key(owner,prop,frame,value):
 setattr(owner,prop,value);owner.keyframe_insert(data_path=prop,frame=max(1,int(frame)))

def bulk_rows(owner,prop,rows,components=1,interp='LINEAR'):
 """Establish RNA animation with one documented keyframe_insert, then fill the
 actual native FCurve in one bounded co-array write. No per-frame property setter.
 This also creates correct Blender 4.3 Action/slot compatibility on the first ID.
 """
 global components_written
 dedup={max(1,int(f)):v for f,v in rows};rows=sorted(dedup.items());assert rows
 f,v=rows[0];setattr(owner,prop,v)
 assert owner.keyframe_insert(data_path=prop,frame=f),"cannot establish native animation channel "+prop
 ad=owner.animation_data;action=ad.action;assert action is not None
 for i in range(components):
  matches=[fc for fc in action.fcurves if fc.data_path==prop and fc.array_index==i]
  assert len(matches)==1,"unexpected native FCurve channel "+prop
  fc=matches[0];kp=fc.keyframe_points
  # This property has exactly one seeded point; preserve other action channels.
  assert len(kp)==1
  kp.remove(kp[0],fast=True);kp.add(len(rows))
  kp.foreach_set('co',[float(x) for f,v in rows for x in (f,v[i] if components>1 else v)])
  for k in kp:k.interpolation=interp
  fc.update();fc.update_autoflags(owner);components_written+=len(rows)

def action_ref(owner):
 ad=owner.animation_data;assert ad and ad.action
 return ad.action,getattr(ad,'action_slot',None)

def attach_action(owner,ref):
 action,slot=ref;ad=owner.animation_data_create();assert ad.action is None
 ad.action=action
 # Blender 4.3 can use legacy curves or slotted Actions. If the creating ID has
 # an explicit slot, bind that exact compatible slot, never rely on name guesses.
 if slot is not None:
  ad.action_slot=slot;assert ad.action_slot==slot
 assert ad.action==action

def scale_keys(o,rows,share=True):
 rows=scale_rows(rows)
 if share and rows in scale_templates:return attach_action(o,scale_templates[rows])
 bulk_rows(o,'scale',[(f,(s,s,s)) for f,s in rows],3)
 bulk_rows(o,'hide_render',[(f,bool(v)) for f,v in visibility_rows(rows)],1,'CONSTANT')
 if share:
  scale_templates[rows]=action_ref(o)
  o.animation_data.action.name="Shared exact organ growth %04d"%len(scale_templates)

bloom_nodes,bloom_socket=make_bloom_geometry(bpy)
def blooming_keys(o,rows,opening):
 global components_written
 mod=bloom_modifier(o,bloom_nodes,bloom_socket);growth=scale_rows(rows);opening=tuple(opening);track=(growth,opening)
 if track in bloom_templates:return attach_action(o,bloom_templates[track])
 scale_keys(o,rows,share=False)
 # A genuine linked Geometry Nodes field interpolates the positions of each
 # actual corolla shell vertex; all calyx/stamen vertices keep their coordinates.
 # The float is an ordinary native modifier animation channel, not a driver.
 prop='modifiers["Botanical petal unfold"]["%s"]'%bloom_socket
 f,x=opening[0];mod[bloom_socket]=x;assert o.keyframe_insert(data_path=prop,frame=f)
 action=o.animation_data.action;fc=next(fc for fc in action.fcurves if fc.data_path==prop);kp=fc.keyframe_points;assert len(kp)==1
 kp.remove(kp[0],fast=True);kp.add(len(opening));kp.foreach_set('co',[float(x) for row in opening for x in row])
 for v in kp:v.interpolation='LINEAR'
 fc.update();components_written+=len(opening);bloom_templates[track]=action_ref(o);action.name='Staggered actual corolla opening %04d'%len(bloom_templates)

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
owner_motion=native_owner_controllers(slug,wood,obj,bulk_rows)
stage("v24731_true_source_owner_translation_groups",native_original_owner_groups=len(owner_motion["controllers"]),exact_original_curve_actors=len(owner_motion["curves"]),exact_original_shoot_actors=len(owner_motion["sites"]))
def curve_for(a):
 c=bpy.data.curves.new("axis-%04d "%a.id+a.kind,'CURVE');c.dimensions='3D'
 c.resolution_u=1;c.bevel_resolution=3 if a.order<=1 else 1;c.fill_mode='FULL';c.use_fill_caps=True
 c.bevel_factor_mapping_start='SPLINE';c.bevel_factor_mapping_end='SPLINE'
 if a.order>=0:c.taper_object=taper;c.taper_radius_mode='MULTIPLY';c.use_map_taper=True
 sp=c.splines.new('POLY');sp.points.add(len(a.points)-1);rmax=max(a.radii)
 for b,p,r in zip(sp.points,a.points,a.radii):b.co=(*p,1);b.radius=r if a.order>=1 else r/rmax
 m="root_bark" if a.order<0 else ("rho_bark" if rho else "cam_bark") if a.order<=1 else ("rho_twig_brown" if rho else "cam_twig_brown") if a.order<=3 else ("twig_rho" if rho else "twig_cam")
 c.materials.append(materials[M[m]])
 o=obj("%04d | %s | parent %d"%(a.id,a.kind,a.parent),c,wood);o["axis_id"]=a.id;o["parent_axis"]=a.parent;o["arc_station"]=a.station;o["growth_birth_frame"]=a.birth;o["growth_end_frame"]=a.end
 # The hidden editable axial skeleton and visible distal curve paths share
 # the exact age/length schedule that drives the integrated cambial tissue.
 length,depth=branch_rows(a);depth_mul=rmax if a.order<=0 else 1.
 rows=(length,tuple((f,v*depth_mul) for f,v in depth))
 if rows in branch_templates:attach_action(c,branch_templates[rows])
 else:
  bulk_rows(c,'bevel_factor_end',rows[0]);bulk_rows(c,'bevel_depth',rows[1]);branch_templates[rows]=action_ref(c)
  c.animation_data.action.name="Shared exact woody growth %04d"%len(branch_templates)
 if a.id in skin.plans:
  # Preserve the real source paths for editor access but never render an
  # overlapping tube beneath the welded wood mesh.
  o.hide_render=True;o.hide_viewport=True;o["welded_core_skeleton_only"]=True
 native_parent_original_curve(o,a.id,owner_motion)
 return o
wood_objects=[curve_for(a) for a in axes]
stage("metric_wood_ready",axes=len(wood_objects),shared_wood_actions=len(branch_templates),components_written=components_written)
core=make_connected_wood(bpy,skin,materials,M['rho_bark' if rho else 'cam_bark'],obj,wood,stage)
actual_body_byte_proof=verify_all_native_body_keys(core,slug)
stage('v24731_all_actual_float32_body_shape_keys_equal',native_key_count=actual_body_byte_proof['actual_native_full_body_shape_frame_count'])
local_cambial_fields=add_native_local_cambial_tissue(core,materials,M,skin,axes,slug,color);stage('v243_local_real_cambial_tissue_fields',native_control_vertices=len(local_cambial_fields),root_masked_vertices=sum(y==0. for x,y in local_cambial_fields))
# Shared editable mesh prototypes; instances remain ordinary mesh objects, not proxy cards.
FOL=[];NEW=[];PIONEER=[];BLOOM=[];BUD=[];FRUIT=[];shoot_lengths=[];foliage_leaf_counts=[]
JUV={};juvenile_age_materials={};juvenile_variants={q["variant"] for q in sites if q.get("juvenile")}
assert sum(q.get("juvenile",False) for q in sites)==6
for j in range(8):
 PIONEER.append(pioneer_geo(rho,cfg,j,M).mesh(bpy,slug+" | pioneer leaf %d"%j,materials))
 g,l=foliage_geo(rho,cfg,j,M);FOL.append(g.mesh(bpy,slug+" | shoot foliage %d"%j,materials));shoot_lengths.append(l);foliage_leaf_counts.append(g.leaf_count)
 if j in juvenile_variants:JUV[j]=build_models(bpy,g,l,rho,Geo,materials,M,j,juvenile_age_materials)
 g,l2=foliage_geo(rho,cfg,j,M,True);NEW.append(g.mesh(bpy,slug+" | replacement flush %d"%j,materials))
 g=rho_truss(cfg,j,M) if rho else cam_flower(cfg,j,M)
 BLOOM.append(g.mesh(bpy,slug+" | flower anatomy %d"%j,materials))
 BUD.append(bud_geo(rho,cfg,j,M).mesh(bpy,slug+" | flower bud %d"%j,materials))
 FRUIT.append(fruit_geo(rho,cfg,j,M).mesh(bpy,slug+" | capsule %d"%j,materials))
stage("native_organ_prototypes_ready",mesh_prototypes=len(FOL)+len(NEW)+len(PIONEER)+len(BLOOM)+len(BUD)+len(FRUIT),actual_terminal_spray_leaf_counts=foliage_leaf_counts)
def mesh_link(name,data,coll,parent=None,location=(0,0,0)):
 o=obj(name,data,coll,location)
 if parent:o.parent=parent;o.location=location
 return o
def wind_keys(o,phase):
 # One root-seat empty carries base quaternion, shared delta quaternion and all
 # its actual child organs. Eliminates a redundant per-site wind-only empty.
 slot=wind_bin(phase);o['wind_phase_slot']=slot
 if slot in wind_templates:return attach_action(o,wind_templates[slot])
 vals=[(f,tuple(Euler(v,'XYZ').to_quaternion())) for f,v in wind_samples(slot)]
 bulk_rows(o,'delta_rotation_quaternion',vals,4)
 wind_templates[slot]=action_ref(o);o.animation_data.action.name="Native breeze phase %02d"%slot
foliage_objects=[];pioneer_objects=[];flower_objects=[];bud_objects=[];fruit_objects=[];support_groups=[]
flower_support=[];juvenile_wood=[];juvenile_attached=[];juvenile_fallen=[];juvenile_native_supports=[];changed_branch_flush_count=0
juvenile_seat_plans={x["site_index"]:x for x in plan_surface_seats(skin,sites,slug)}
apical_planned,apical_old=plan_leader_nodes(cfg,axes,sites,slug);apical_nodes,apical_omitted=surface_plan(skin,apical_planned)
legacy_leader_display_ids={i for i,q in apical_old}
juvenile_terrain=RootTerrain(cfg,axes);juvenile_grid=juvenile_terrain.grid();juvenile_grade=MeshGrade(juvenile_grid,[(x,y,juvenile_terrain.height(x,y)) for x in juvenile_grid for y in juvenile_grid])
for i,s in enumerate(sites):
 if i%400==0:stage("shoot_batch",sites_processed=i,shared_organ_actions=len(scale_templates),shared_wind_actions=len(wind_templates))
 variant=s["variant"];b=s["birth"];phase=s["phase"]
 root=obj("Shoot seat %04d | axis %d"%(i,s["axis"]),None,leafc,s["point"])
 root.rotation_mode='QUATERNION';root.rotation_quaternion=V((0,0,1)).rotation_difference(V(s["tangent"]).normalized())
 root["parent_axis_id"]=s["axis"];root["source_seat_m"]=s["point"];root["birth_frame"]=b
 native_parent_original_shoot(root,i,s,owner_motion)
 wind=root;wind_keys(root,phase)
 support_groups.append(root)
 if s.get("interim"):
  root["parent_arc_station"]=s["station"]
  if i in legacy_leader_display_ids:
   # Original graph and owner retained. Only its old sparse main-leader
   # display is superseded by individually real bark-seated apical organs.
   root["v242_legacy_leader_pioneer_display_replaced"]=True
   continue
  f=mesh_link("Juvenile pioneer foliage %04d"%i,PIONEER[variant],leafc,wind)
  # The same actual old nonleader donor mesh now reaches substantial size
  # closer to its original real axial station. Every physical birth,
  # eventual old fade, source geometry, and adult organ remains.
  if is_branch_flush_target(axes[s["axis"]],s):
   f["v243_existing_branch_flush_source_site"]=i;changed_branch_flush_count+=1
   scale_keys(f,branch_flush_rows(axes[s["axis"]],s,rho))
  else:scale_keys(f,pioneer_rows(s))
  pioneer_objects.append(f)
  continue
 if s.get("juvenile"):
  assert not s["flower"] and variant in JUV
  true_support=native_surface_support(bpy,wind,s,juvenile_seat_plans[i],skin,core,axes,leafc,obj,bulk_rows,wind_samples,Euler,Vector)
  juvenile_native_supports.append(true_support)
  ww,ll,ff=native_juvenile_shoot(bpy,true_support,s,i,JUV[variant],leafc,environment,obj,bulk_rows,scale_keys,scale_rows,juvenile_grade,juvenile_terrain,Vector,Quaternion)
  juvenile_wood.append(ww);juvenile_attached.extend(ll);juvenile_fallen.extend(ff)
  continue
 f=mesh_link("Evergreen leaf cohort %04d"%i,FOL[variant],leafc,wind)
 scale_keys(f,foliage_rows(s));foliage_objects.append(f)
 # Distributed spring replacement: at adult stage only some shoots add a small new cohort; virtually all older foliage survives.
 if not s.get("juvenile") and phase<.42:
  n=mesh_link("New flush %04d"%i,NEW[variant],leafc,wind)
  scale_keys(n,renewal_rows(s,rho))
 if not s["flower"]:continue
 L=shoot_lengths[variant];shift=round((phase-.5)*22); 
 point=(0,0,L) if rho else (.002,0,L*.90)
 bud=mesh_link("Resting bud %04d"%i,BUD[variant],flowers,wind,point);bl=mesh_link("Open flower %04d"%i,BLOOM[variant],flowers,wind,point)
 capsule=mesh_link("Fruit capsule %04d"%i,FRUIT[variant],flowers,wind,point)
 if not rho:bl.rotation_euler=(.20*math.sin(phase*TAU),.50*math.cos(phase*TAU),phase*TAU);bud.rotation_euler=bl.rotation_euler;capsule.rotation_euler=bl.rotation_euler
 # Young stages have no decorative premature bloom. Both are broadleaf evergreens.
 bud_rows,bloom_rows,fruit_rows,first_end=corrected_flower_rows(s,rho)
 bplan=native_apply_growing_bud_support(bud,s,rho,L,bud_rows,scale_keys,bulk_rows,action_ref,attach_action,growth_bud_templates)
 if bplan["dynamic"]:growth_bud_sites.append(i)
 blooming_keys(bl,bloom_rows,flower_open_rows(s,rho));scale_keys(capsule,fruit_rows)
 flower_objects.append(bl);bud_objects.append(bud);fruit_objects.append(capsule);flower_support.append((s,bl,first_end))
assert len(growth_bud_sites)==(142 if rho else 199)
prior_apical_display_nodes=[prior_display_node(n,slug)for n in apical_nodes]
assert sum(x!=y for x,y in zip(prior_apical_display_nodes,apical_nodes))==(0 if rho else 3)
actual_apical_display_nodes=[display_node(n,slug)for n in apical_nodes]
assert sum(x!=y for x,y in zip(actual_apical_display_nodes,prior_apical_display_nodes))==(0 if rho else 5)
apical_native=native_apical_nodes(bpy,scene,core,cfg,axes,slug,actual_apical_display_nodes,leafc,environment,obj,bulk_rows,scale_keys,M,materials,juvenile_grade,juvenile_terrain,Matrix,Vector,Quaternion,skin)
stage("v244_physical_limit_apical_organs_authored",planned_source_nodes=len(apical_planned),actual_control_face_plans=len(apical_nodes),omitted_collar_plans=len(apical_omitted),native_support_objects=len(apical_native["supports"]),native_attached_objects=len(apical_native["attached"]),native_fallen_objects=len(apical_native["fallen"]))
# New source closure on exact existing early woody branch topology. Separate
# actual source IDs/ledger from the earlier original main-leader work.
branch_plan=make_candidate_plan(cfg,axes,sites,skin,slug)
branch_nodes=branch_plan["nodes"]
branch_doc=dict(species=slug,nodes=branch_nodes,source_existing_branch_axes=sorted({n["source_axis"]for n in branch_nodes}))
branch_sha=hashlib.sha256(json.dumps(branch_doc,sort_keys=True,separators=(",",":")).encode()).hexdigest()
assert branch_sha==("6c8468f6c563353a4bc44239b6c8c7d8902125e92a49a13df07f48e4eadcbe6c" if rho else "35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174")
assert len(branch_nodes)==(64 if rho else 17)
branch_native=native_branch_flush_nodes(bpy,scene,core,cfg,axes,slug,branch_nodes,leafc,environment,obj,bulk_rows,scale_keys,M,materials,juvenile_grade,juvenile_terrain,Matrix,Vector,Quaternion,skin,apical_native["age_materials"])
branch_track_samples=sum(x["source_support_samples"]for x in branch_native["physical_limit_surface_track_proof"].values())
assert branch_track_samples==(10878 if rho else 2935)
assert len(branch_native["supports"])==len(branch_native["attached"])==len(branch_native["fallen"])==len(branch_nodes)
stage("v245_actual_fixed_branch_leaf_nodes_authored",exact_source_nodes=len(branch_nodes),actual_source_support_samples=branch_track_samples,source_existing_branch_axes=len(branch_doc["source_existing_branch_axes"]),native_individual_attached=len(branch_native["attached"]),native_individual_fallen=len(branch_native["fallen"]))

assert len(juvenile_wood)==len(juvenile_native_supports)==6 and len(juvenile_attached)==len(juvenile_fallen)==(135 if rho else 56)
assert changed_branch_flush_count==(1623 if rho else 1555);stage('v243_existing_branch_flush_timing',existing_source_cohorts_retimed=changed_branch_flush_count,new_leaf_cohort_instances=0)
stage("all_shoot_instances_ready",juvenile_persistent_wood=len(juvenile_wood),juvenile_attached=len(juvenile_attached),juvenile_fallen=len(juvenile_fallen),shoots=len(support_groups),scale_templates=len(scale_templates),bloom_templates=len(bloom_templates),wind_templates=len(wind_templates),components_written=components_written)
# Tiny natural seedling at first frame, supported on already revealed lower trunk.
q,tan=along(axes[0].points,.0125);g=Geo();S0=.026
tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M["twig_rho"] if rho else M["twig_cam"],7)
for k in range(3):
 leaf(g,rho,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012 if rho else .022,.006,.05+.10*k,rng,M,True)
seed=obj("Initial juvenile true leaves",g.mesh(bpy,"Seedling | actual true leaf shells",materials),leafc,q);seed.rotation_mode='QUATERNION';seed.rotation_quaternion=V((0,0,1)).rotation_difference(V(tan).normalized())
scale_keys(seed,[(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)])
# Vegetative terminal meristem follows only the actual advancing main leader.
# It is a small true bud with young protective sheaths, not a decorative full-size leaf.
# Preserve the exact prior RNG stream for all later original soil/grass,
# litter and detached-flower geometry. This unlinked Python-only legacy
# meristem geometry is generated and discarded solely for that source RNG
# accounting; no old/native scene file or actual deliverable is removed.
original_rng_mer=Geo();ellipsoid(original_rng_mer,(0,0,.012),(.0055,.0050,.013),M["leaf_new"],10,7)
for k in range(3):
 leaf(original_rng_mer,rho,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045 if rho else .007,.002,rng.uniform(.8,1.1),rng,M,True)
del original_rng_mer
mer=make_vegetative_meristem(cfg,rho,M,Vector)
meristem=obj("Advancing main apical vegetative bud",mer.mesh(bpy,"Main growth meristem | true miniature tissues",materials),leafc)
meristem.rotation_mode='QUATERNION';meristem["attached_axis"]=0
loc=[];rot=[]
for f in range(1,axes[0].end+1):
 u=length_fraction(axes[0],f);q,v=along(axes[0].points,u);loc.append((f,q));rot.append((f,tuple(V((0,0,1)).rotation_difference(V(v).normalized()))))
bulk_rows(meristem,'location',loc,3);bulk_rows(meristem,'rotation_quaternion',rot,4)
scale_keys(meristem,[(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)],share=False)
stage("vegetative_meristem_ready")
# Soft natural understory. Continuous grade holds root and does not reveal floating trunk.
terrain_model=RootTerrain(cfg,axes);terrain=terrain_model.height
# One continuous nonuniform grid, concentrated in the root-contact region.
gg=Geo();grid=terrain_model.grid();N=len(grid)-1
for x in grid:
 for y in grid:gg.vertex((x,y,terrain(x,y)))
for i in range(N):
 for j in range(N):
  a=i*(N+1)+j;gg.quad(a,a+N+1,a+N+2,a+1,M["soil"])
o=obj("Rooted terrain • shade soil",gg.mesh(bpy,"Undulating humus with fine root plate grade",materials),environment);o['v22_root_contact_grid_nodes']=len(grid)**2;stage("metric_soil_ready",root_contact_grid_nodes=len(grid)**2)
mesh_grade=MeshGrade(grid,gg.v)
# Actual physically continuous exterior soil annulus OUTSIDE exact prior
# 129x129 root-contact grade only. No change to the native local contact mesh.
outer_v,outer_f=outer_floor_source(terrain_model);outer_geo=Geo()
for pos in outer_v:outer_geo.vertex(pos)
for face in outer_f:outer_geo.quad(*face,M["soil"])
outer_obj=obj("Continuous outer garden soil | beyond unchanged root plate",outer_geo.mesh(bpy,"V243 exterior soil annulus",materials),environment)
outer_obj["v243_exact_inner_perimeter_vertices"]=4*(len(grid)-1);outer_obj["v243_outer_source_grid_vertices"]=len(outer_v);outer_obj["v243_outer_source_grid_faces"]=len(outer_f);stage("v243_actual_outer_floor_mesh",vertices=len(outer_v),faces=len(outer_f),unchanged_inner_root_grid_nodes=len(grid)**2)
# Set local soil grade to root base exactly via raised central litter radius; butt flare stays on ground.
# Grass blades and understated stones, no canopy placeholders.
grass=Geo();stones=Geo();grass_source_ids=[];old_field_blade_count=0;converted_near_blade_count=0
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
  px=x+rng.uniform(-.026,.026);py=y+rng.uniform(-.026,.026)
  # Same old exact random draw order, same original field positions, colors,
  # dimensions and population. Only nearest individual blade geometry becomes
  # the existing source curved form, seated to actual same soil mesh grade.
  mat=M[rng.choice(("grass_shadow","grass_shadow","grass_light","grass_dry"))]
  first=len(grass.v);old_field_blade_count+=1
  near=add_existing_near_floor_blade(grass,V,terrain_model,mesh_grade,H,cfg["base_radius"],px,py,phi,L,w,mat)
  added=len(grass.v)-first;assert added==(11 if near else 5)
  converted_near_blade_count+=int(near);grass_source_ids.extend([old_field_blade_count]*added)
# Extra irregular small sedge patches around, never on, the exposed root collar.
local=random.Random(cfg['seed']+39471);bb=cfg['base_radius'];local_tufts=0;curved_local_blades=0
for i in range(130):
 phi=local.random()*TAU;r=bb*local.uniform(2.0,5.4);x=r*math.cos(phi);y=r*math.sin(phi)
 if not terrain_model.undergrowth_mask(x,y):continue
 local_tufts+=1;amount=local.randint(2,4)
 for k in range(amount):
  theta=local.random()*TAU;L=bb*local.uniform(.13,.44);w=bb*local.uniform(.012,.036);e=V((math.cos(theta),math.sin(theta),0));perp=V((-e.y,e.x,0));px=x+local.uniform(-.018,.018);py=y+local.uniform(-.018,.018);p=V((px,py,terrain(px,py)))
  mat=M[local.choice(("grass_shadow","grass_shadow","grass_dry","grass_light"))]
  if terrain_model.undergrowth_mask(px,py):
   first=len(grass.v);add_curved_local_grass(grass,px,py,mesh_grade.low(px,py)-.00008,theta,L,w,mat);curved_local_blades+=1
   assert len(grass.v)-first==11;grass_source_ids.extend([-curved_local_blades]*11)
for i in range(73):
 a=rng.random()*TAU;r=rng.uniform(.12,.83)*H;x=r*math.cos(a);y=r*math.sin(a);sz=rng.uniform(.016,.061)*(1 if rho else .8)
 ellipsoid(stones,(x,y,terrain(x,y)+sz*.2),(sz,sz*rng.uniform(.6,1.35),sz*.34),M["stone"],8,5)
gobj=obj("Sedge and grass • real blades",grass.mesh(bpy,"Understory blade mesh",materials),environment);gobj["v23_curved_local_grass_blades"]=curved_local_blades
# Exact actual independently extracted V241 native mesh counts establish the
# prior field population 10663/10702 + existing local curved 255/228.
assert old_field_blade_count==(10702 if rho else 10663) and curved_local_blades==(228 if rho else 255)
assert len(grass_source_ids)==len(grass.v)==5*(old_field_blade_count-converted_near_blade_count)+11*converted_near_blade_count+11*curved_local_blades
assert len(grass.f)==2*(old_field_blade_count-converted_near_blade_count)+5*converted_near_blade_count+5*curved_local_blades
ga=gobj.data.attributes.new('V243 actual existing ground blade id','INT','POINT');ga.data.foreach_set('value',array('i',grass_source_ids));gobj.data.update()
gobj["v243_actual_existing_field_blade_count"]=old_field_blade_count;gobj["v243_actual_same_existing_near_blades_curved"]=converted_near_blade_count;gobj["v243_total_original_grass_blade_population"]=old_field_blade_count+curved_local_blades
stage("v243_actual_ground_blade_population",existing_field_blades=old_field_blade_count,converted_near_existing_blades=converted_near_blade_count,existing_curved_local_blades=curved_local_blades,identifiable_native_grass_vertices=len(grass_source_ids))
obj("Weathered small stones",stones.mesh(bpy,"Gravel field",materials),environment);stage("ground_grass_stones_ready",root_surround_local_tufts=local_tufts,curved_local_blades=curved_local_blades)
# Attached ground litter has curled individual blades with finite thickness, not a texture or a flat card.
litter=Geo()
for j in range(255):
 phi=rng.random()*TAU;r=(rng.random()**.52)*R*1.18;x=r*math.cos(phi);y=r*math.sin(phi)
 if r<cfg["base_radius"]*1.4:continue
 th=rng.random()*TAU;L=rng.uniform(cfg["leaf_min"]*.60,cfg["leaf_max"]*.92);W=L*(.31 if rho else .50);curl=rng.uniform(.15,.40)*L
 def blade(u,v,_i):return litter_profile(L,W,curl,th,u,v)
 def tx(p):return V(litter_world(mesh_grade,x,y,th,p))
 # Same placement/size/material random draws as V2.2. Skip only a leaf lying
 # directly on a strong structural root shoulder, not any exposed root mesh.
 m=M[rng.choice(("litter_deep","litter_tan","litter_decay"))]
 if terrain_model.root_influence(x,y)[0]<.46:shell_grid(litter,blade,12,4,m,m,LITTER_THICKNESS,tx)
lobj=obj("Weathered leaf litter",litter.mesh(bpy,"Forest floor fallen evergreen leaves",materials),environment);lobj["v23_grounded_litter_shells"]=len(litter.v)//130;stage("ground_litter_ready",grounded_litter_shells=len(litter.v)//130)
# Individual falling blossoms/corollas selected from real seats; authored time-compressed arc to moist ground.
# No recycled stock video or fake particle overlay.
bell_drop=None
if rho:
 drop_geo=Geo();rose_bell(drop_geo,(0,0,0),(0,0,1),rng,M);bell_drop=drop_geo.mesh(bpy,"Detached individual true fused corolla",materials)
for j,(s,orig,fe) in enumerate(flower_support[::max(1,len(flower_support)//12)][:12]):
 v=s["variant"];pt=V(s["point"])+V(s["tangent"]).normalized()*shoot_lengths[v]
 landing=V((pt.x+.12*math.sin(j*2),pt.y+.15*math.cos(j*2),terrain(pt.x,pt.y)+.018))
 fo=obj("Detached flower %02d"%j,bell_drop if rho else BLOOM[v],environment,pt);f0=fe-2;f1=f0+max(11,int(10+pt.z*3));	
 scale_keys(fo,[(1,.00001),(f0-1,.00001),(f0,.58 if rho else .93),(f1,.55 if rho else .89),(571,.30),(605,.00001),(720,.00001)],share=False)
 key(fo,"location",1,pt);key(fo,"location",f0,pt);key(fo,"location",f0+(f1-f0)//2,(pt+landing)*.5+V((.05*math.sin(j),.035,0)));key(fo,"location",f1,landing);key(fo,"location",720,landing)
 key(fo,"rotation_euler",1,(0,0,0));key(fo,"rotation_euler",f0,(.2,.4,j));key(fo,"rotation_euler",f1,(1.22,1.05,j+.5));animation_interpolation(fo)
stage("detached_corollas_ready")
# Fixed root lens for real relative scale: explicit secondary close inspection camera, never cuts hidden in main film.
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
cam_data=bpy.data.cameras.new("Profile portrait | fixed root lens")
cam=obj("Main fixed root portrait",cam_data,cameras,(H*.82,-H*2.68,H*.68))
cam_data.lens=46 if rho else 43;cam_data.sensor_fit='VERTICAL';cam_data.sensor_height=24;cam_data.clip_start=.03;cam_data.clip_end=H*18
aim(cam,(0,0,H*.51))
cam_data.dof.use_dof=False
# Optional real macro camera focuses the first favorable front-facing bloom seat; explicit separate review.
front=min(flower_support,key=lambda x: x[0]["point"][1]-.4*x[0]["point"][2])
peer=front[0];center=V(peer["point"])+V(peer["tangent"]).normalized()*shoot_lengths[peer["variant"]]
detaild=bpy.data.cameras.new("Botanical inspection | independent");detail=obj("Detail camera • authored bloom anatomy",detaild,cameras,center+V((.31,-.47,.18) if rho else (.19,-.34,.13)));detaild.lens=58;detaild.clip_start=.008;detaild.clip_end=H*12;aim(detail,center+V((0,0,.018)))
detaild.dof.use_dof=True;detaild.dof.focus_distance=(detail.location-center).length;detaild.dof.aperture_fstop=7.1

rootcenter=V((0,0,cfg['base_radius']*.24));ad=bpy.data.cameras.new('Root flare anatomy | actual welded mesh');aroot=obj('Detail camera • living root flare',ad,cameras,rootcenter+V((.79,-1.48,.52))*(cfg['base_radius']/.205));ad.lens=43;ad.clip_start=.008;ad.clip_end=H*12;aim(aroot,rootcenter)
branch=min((a for a in axes if a.id in skin.plans and a.order==1),key=lambda a:a.points[0][1]);jcenter=V(branch.points[0]);jd=bpy.data.cameras.new('Branch collar anatomy | actual parent skin');jcam=obj('Detail camera • welded branch collar',jd,cameras,jcenter+V((.30,-.78,.17))*(H/7.4));jd.lens=55;jd.clip_start=.008;jd.clip_end=H*12;aim(jcam,jcenter+V((0,0,.025)))
# Daylight, restrained soft shadow. No external images, no audio.
world=bpy.data.worlds.new("Clear sheltered garden sky");world.use_nodes=True;scene.world=world
nd=world.node_tree.nodes;lk=world.node_tree.links;sky=nd.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_rotation=math.radians(148);sky.sun_elevation=math.radians(32);sky.altitude=.28;sky.air_density=1.0;sky.dust_density=.72;sky.ozone_density=1.08
sky.sun_disc=False
lk.new(sky.outputs["Color"],nd["Background"].inputs["Color"]);nd["Background"].inputs["Strength"].default_value=.32
sun_data=bpy.data.lights.new("Soft oblique sunlight",'SUN');sun=obj("Sun • oblique",sun_data,lighting,(0,0,H*2));sun_data.energy=2.5;sun_data.angle=math.radians(7);sun_data.color=(1.,.88,.74);sun.rotation_euler=(math.radians(33),math.radians(-37),math.radians(-28))
area_data=bpy.data.lights.new("Open sky fill",'AREA');area=obj("Sky fill",area_data,lighting,(-H*.65,-H*.9,H*1.2));area_data.energy=900*(H/4.8)**2;area_data.shape='DISK';area_data.size=H*.9;area_data.color=(.80,.88,1.);aim(area,(0,0,H*.54))
stage("native_cameras_light_ready")
markers=[(1,"Tiny rooted seedling"),(85,"Juvenile first laterals"),(180,"Increasing persistent scaffold"),(280,"Growing adult scaffold"),(365,"Mature evergreen winter buds"),(404 if rho else 390,"Spring red trusses" if rho else "Pink early flowering"),(462,"Post bloom new leaves • evergreens retain old foliage"),(533,"Developing fruit and mature leaves"),(594,"Mature autumn foliage retained"),(648,"Winter dormant flower buds" if rho else "Winter buds and early unfolding corollas"),(708,"Return to bloom")]
for f,label in markers:scene.timeline_markers.new(label,frame=f)
scene["taxon"]=cfg["taxon"];scene["biome"]="Temperate/subtropical evergreen sheltered garden"
scene["growth_model"]="Metric rooted growth with one welded parent-hole/child-collar manifold skin for stem, buttresses and primary/secondary wood. Connected tissue vertex animation, persistent tapering distal paths, distinct radial cambial age and advancing meristem; no whole-tree scale-up."
scene["phenology_model"]="Illustrative sourced evergreen seasonal sequence with gradual protective bud swell, actual linked native corolla position unfolding, local staggered spring flush and retained mature foliage, capsule development and renewed overwintering buds."
scene["app_status"]="Editable authored lifecycle render source, not integrated in application or linked to activity yet."
scene["film_sample_frames"]="1,3,5,...,719 -> 16 fps, duration 22.5s; no interpolation"
scene["primary_reference_1"]="Flora of China species treatment, local botanical-reference ledger"
scene["primary_reference_2"]="Kew POWO; institutional morphology & cultivated phenotype refs"
scene["mature_leaf_spray_geometry"]="Individual calibrated leathery leaf blades on real central and staggered fork shoots; no density card, generic leaf enlargement or opacity mask."
scene["native_action_sharing"]="Identical organ/wood/corolla timing actions shared; 48 breeze phase slots; one anchored parent per shoot; all wood and corolla vertex fields native editable."
scene["revision"]="V2.4.7.3.1 actual coupled living juvenile cambium and source owner continuity candidate — exact prior root points, mature body, axial graph, V246 mixed seam topology and original real organ clock; gradual age-local physical radius and coupled parent-child junction support, original real visible owner motion and five early leaf-opening poses."
scene["v24731_actual_coupled_living_cambium_source"]=True
scene["v24731_original_root_and_mature_point_source_exact"]=True
scene["v24731_actual_early_pose_overlay"]=True
scene["v24731_new_early_pose_overlay_count"]=0 if rho else 5
scene["v24731_actual_native_body_float32_source_contract_sha256"]=actual_body_byte_proof["actual_same_bundled_source_contract_sha256"]
scene["v24731_actual_native_body_all_shape_keys_exact_source"]=True
scene["v24731_original_actual_owner_source_ledger_sha256"]=OWNER_SOURCE[slug][1]
scene["v24731_actual_native_owner_group_count"]=len(owner_motion["controllers"])
scene["v24731_actual_original_minor_curve_parent_actor_count"]=len(owner_motion["curves"])
scene["v24731_actual_original_shoot_parent_actor_count"]=len(owner_motion["sites"])
scene["v24731_actual_original_owner_source_axis_count"]=len(owner_motion["axes"])
scene["v246_exact_cambial_union_patch_sha256"]=filehash(V246/"v246-exact-readable-seam-patches.json")
scene["v246_actual_union_target_count"]=len(skin.v246_patches)
scene["v246_actual_early_apical_display_pose_overlay"]=True
scene["v246_actual_early_pose_overlay_count"]=0 if rho else 3
scene["v246_growing_bud_support_source"]=True
scene["v246_actual_dynamic_bud_support_count"]=len(growth_bud_sites)
scene["v245_chronological_bud_source"]=True
scene["v245_actual_terminal_branch_leaf_source"]=True
scene["v245_branch_node_count"]=len(branch_nodes)
scene["v245_branch_support_sample_count"]=branch_track_samples
scene["v243_existing_branch_flush_source"]="Same original measured nonleader pioneer leaf sites only; precise physical source birth and old mature/fade retained. No added leaf/axis."
scene["v243_local_cambial_tissue_source"]="Actual unchanged connected core ring reach-frame attributes and native local age shader; same old physical relief and root stain."
scene["v243_ground_source"]="Exact existing root contact grid retained; genuine same-grade exterior annex beyond old perimeter and same original near curved blades without added population."
scene["v244_actual_limit_surface_seats"]=True
scene["v244_physical_support_sample_count"]=sum(x['source_support_samples']for x in apical_native['physical_limit_surface_track_proof'].values())
scene["v242_apical_emergence_source"]="Original 18 main-leader transitional displays replaced by measured actual surface-seated individual alternating Camellia leaves or clustered Rhododendron developing flush leaves. No adult foliage, flower or winter bud additions."
scene["v241_surface_seat_model"]="Six actual lateral shoots follow fixed real source face triangle of the evolving trunk cambial tissue, with subtle inside-bark insertion. Original axial graph seats preserved. Adult wood/crown/root unchanged."
scene["v24_juvenile_persistence_model"]="Six original low juvenile sites retain woody donor geometry on true moving bark surface lateral supports. Every existing leaf expands at its measured insertion, ages and transfers full size to a matching ground-contact leaf; adult evergreen tissue and major growth clock unchanged."
scene["source_engine_sha256"]=":".join(filehash(ENGINE/n) for n in ("legacy_plant_graph.py","prior_plant_graph.py","plant_graph.py","root_refinement.py","bark_refinement.py","surface_floor.py","vascular_skin.py","vascular_skin_final.py","native_anatomy.py","organs.py","animation_plan.py","graph_text_codec.py"))+":"+":".join(filehash(APICAL/n) for n in ("apical_node_plan.py","apical_native_organs.py"))+":"+":".join(filehash(REFINE/n) for n in ("branch_flush_plan.py","floor_continuation.py"))+":"+filehash(V243/"local_cambial_tissue_bounded.py")+":"+filehash(V2441/"local_cambial_tissue_codec_v2441.py")+":"+":".join(filehash(PHYS/n)for n in ("subdivided_apical_seats.py","limit_apical_seats.py"))+":"+":".join(filehash(V244/n)for n in ("limit_support_track.py","apical_native_organs_v244.py"))+":"+filehash(V2441/"author_v2441_candidate.py")+":"+":".join(filehash(SURFENGINE/n) for n in ("juvenile_living_organs_v241.py","surface_seats.py"))+":"+filehash(JUVENGINE/"organs_traced.py")+":"+":".join(filehash(V245/x)for x in ("chronological_flower_bud_source.py","terminal_branch_leaf_nodes.py","branch_limit_support_tracks.py","native_branch_leaf_nodes.py","author_v245_candidate.py"))+":"+":".join(filehash(V246/x)for x in ("sealed_cambial_skin_v246.py","v246-exact-readable-seam-patches.json","physical_apical_emergence_pitch_v246.py","growing_floral_bud_support.py","author_v246_candidate.py"))+":"+":".join(filehash(HERE/x)for x in ("coupled_collar_age_skin_v24731.py","native_owner_motion_v24731.py","physical_apical_emergence_pitch_v24731.py","body_native_contract_v24731.py","v24731-exact-bundled-body-owner-contract.json","author_v24731_candidate.py",OWNER_SOURCE[slug][0]))
scene["connected_cambial_skin"]=json.dumps(skin.proof,sort_keys=True)
scene["v22_root_contact_model"]="Different root lengths and curved buried distal tissues, asymmetric actual welded flare, continuous locally fine soil contact surface, species-specific mature bark and native keyed tissue age."
scene["v23_root_rib_model"]="Unequal load-bearing surface ribs with subordinate embedded roots; structurally welded asymmetrical transition, metric bark micro-albedo, grounded litter shells and native curved local sedges."
scene["reference_caption"]="Arafat's attached visual species comparison: crimson Tree Rhododendron and pink Japanese Camellia"
# Embedded source graph for inspection in native Blender (no external dependency during playback).
stage("axial_graph_text_begin")
document,graph_text_proof=encode_graph(cfg,axes,sites)
stage("axial_graph_bounded_json_ready",**graph_text_proof)
gtext=bpy.data.texts.new("Living tree axial graph.json");gtext.use_module=False
# Bulk replace native Text with bounded standard JSON records. The previous
# one-line multi-MiB Text.write stalled despite complete geometry and materials.
gtext.from_string(document)
stage("axial_graph_native_text_stored")
assert check_stored_graph(gtext.as_string(),graph_text_proof)==graph_text_proof["canonical_graph_sha256"]
scene["canonical_axial_graph_sha256"]=graph_text_proof["canonical_graph_sha256"]
stage("axial_graph_native_text_roundtrip_verified")
# New separate apical support ledger does not edit or extend original graph
# document. It records the actual chosen trunk face plans/omitted collars
# and exact source leaf development tracks. Plain bounded readable JSON.
apical_doc=dict(species=slug,old_main_leader_pioneer_sites=sorted(legacy_leader_display_ids),active_nodes=apical_nodes,omitted_collar_nodes=apical_omitted)
apical_text=json.dumps(apical_doc,indent=1,sort_keys=True)
assert max(map(len,apical_text.splitlines()))<4096
atext=bpy.data.texts.new("V242 apical emergence node ledger.json");atext.use_module=False;atext.from_string(apical_text)
apical_sha=hashlib.sha256(json.dumps(apical_doc,sort_keys=True,separators=(",",":")).encode()).hexdigest()
assert hashlib.sha256(json.dumps(json.loads(atext.as_string()),sort_keys=True,separators=(",",":")).encode()).hexdigest()==apical_sha
scene["v242_apical_node_ledger_sha256"]=apical_sha
branch_text=json.dumps(branch_doc,indent=1,sort_keys=True)
assert max(map(len,branch_text.splitlines()))<4096
btext=bpy.data.texts.new("V245 true branch flush node ledger.json");btext.use_module=False;btext.from_string(branch_text)
assert hashlib.sha256(json.dumps(json.loads(btext.as_string()),sort_keys=True,separators=(",",":")).encode()).hexdigest()==branch_sha
scene["v245_branch_node_ledger_sha256"]=branch_sha


# Bring the entire authored scene into the dependency graph only after all
# geometry, actions, exact parent relationships and property writes are complete.
stage("deferred_scene_ready",objects_waiting=len(pending_links),components_written=components_written)
for coll,o in pending_links:coll.objects.link(o)
scene.camera=cam
stage("all_objects_linked",objects=len(scene.objects),action_datablocks=len(bpy.data.actions))
# Essential author state checks; separate read-only reopen checks all seasonal states.
for frame in (1,180,365):
 scene.frame_set(frame);bpy.context.view_layer.update();stage("evaluated_author_state",frame=frame)
 if frame>=365:
  assert all(o.data.bevel_factor_end>.99999 for o in wood_objects if not o.hide_render),"visible distal wood has not completed"
  assert sum(1 for f in foliage_objects if f.scale.x>.9)>int(len(foliage_objects)*.95),"evergreen foliage loss"
  assert all(abs(o.scale.x-1.)<1e-6 and not o.hide_render for o in juvenile_wood),"juvenile actual wood disappeared"
  assert all(o.hide_render for o in juvenile_attached) and all(not o.hide_render and abs(o.scale.x-1.)<1e-6 for o in juvenile_fallen),"physical juvenile leaf transfer missing"
 if frame==180:
  assert sum(1 for f in pioneer_objects if f.scale.x>.45)>20
  # Actual source gate: previous phantom future buds cannot be visible.
  assert all(x.hide_render and x.scale.x<=.000011 for x in bud_objects)
  assert sum(not o.hide_render and o.scale.x>.05 for o in branch_native["attached"])==(25 if rho else 7)
  assert sum(not o.hide_render and o.scale.x>.45 for o in branch_native["attached"])==(23 if rho else 7)
 if frame>=365:
  assert all(o.hide_render for o in branch_native["attached"]) and all(not o.hide_render and abs(o.scale.x-1.)<1e-6 for o in branch_native["fallen"])

 if frame==1:assert length_fraction(axes[0],frame)<.05 and seed.scale.x>.5 and all(o.hide_render for o in flower_objects)
# Stage source ends at flowering frame for pleasant interactive initial inspection; timeline remains at frame 1 on restart? set full bloom for collaborator.
scene.frame_set(407 if rho else 390);stage("bloom_state_ready")
assert len(scene.objects)>1800
scene.camera=cam
scene.render.filepath="//frames/"
name="Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend" if rho else "Camellia-Japonica-Winter-Rose-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend"
target=out/name
stage("begin_native_save")
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
stage("native_save_finished",bytes=target.stat().st_size)
proof.update(dict(blender_version=bpy.app.version_string,scene=scene.name,editable_axes=len(wood_objects),editable_organs=len(foliage_objects),pioneer_leaf_instances=len(pioneer_objects),open_flower_instances=len(flower_objects),bud_instances=len(bud_objects),fruit_instances=len(fruit_objects),total_objects=len(scene.objects),complete_frames="Odd-source f1..719 at 16 fps; not yet rendered",source_sha256=dict({x:filehash(ENGINE/x) for x in ("legacy_plant_graph.py","prior_plant_graph.py","plant_graph.py","root_refinement.py","bark_refinement.py","surface_floor.py","vascular_skin.py","vascular_skin_final.py","native_anatomy.py","organs.py","animation_plan.py","graph_text_codec.py")},**{x:filehash(APICAL/x) for x in ("apical_node_plan.py","apical_native_organs.py")},**{x:filehash(REFINE/x) for x in ("branch_flush_plan.py","floor_continuation.py")},**{"local_cambial_tissue_bounded.py":filehash(V243/"local_cambial_tissue_bounded.py"),"author_v2441_candidate.py":filehash(V2441/"author_v2441_candidate.py"),"local_cambial_tissue_codec_v2441.py":filehash(V2441/"local_cambial_tissue_codec_v2441.py"),"apical_native_organs_v244.py":filehash(V244/"apical_native_organs_v244.py"),"limit_support_track.py":filehash(V244/"limit_support_track.py"),"subdivided_apical_seats.py":filehash(PHYS/"subdivided_apical_seats.py"),"limit_apical_seats.py":filehash(PHYS/"limit_apical_seats.py")}),v243_existing_branch_flush_site_count=changed_branch_flush_count,v243_added_leaf_instances=0,v243_local_cambial_source_field_sha256=core["v243_local_cambial_source_field_sha256"],v243_actual_local_cambial_field_vertices=len(local_cambial_fields),v243_exact_outer_floor_vertices=len(outer_v),v243_exact_outer_floor_faces=len(outer_f),v243_exact_outer_perimeter_vertices=4*(len(grid)-1),v243_actual_existing_field_blade_count=old_field_blade_count,v243_actual_existing_near_blades_converted=converted_near_blade_count,v243_actual_existing_grass_population=old_field_blade_count+curved_local_blades,v243_native_ground_grass_vertices=len(grass_source_ids),v244_limit_track_source_sha256=filehash(V244/"limit_support_track.py"),v2441_bark_metadata_json_scalar_codec=True,v2441_bark_metadata_source_sha256=filehash(V2441/"local_cambial_tissue_codec_v2441.py"),v244_smooth_limit_source_sha256=filehash(PHYS/"limit_apical_seats.py"),v244_native_corrected_physical_supports=len(apical_native["physical_limit_surface_track_proof"]),v244_native_corrected_source_support_samples=scene["v244_physical_support_sample_count"],v244_minimum_native_support_tissue_inset_m=min(x["minimum_local_true_bark_inset_m"] for x in apical_native["physical_limit_surface_track_proof"].values()),v244_maximum_native_support_tissue_inset_m=max(x["maximum_local_true_bark_inset_m"] for x in apical_native["physical_limit_surface_track_proof"].values()),v242_source_surface_seats_sha256=filehash(SURFENGINE/"surface_seats.py"),v242_native_organs_parent_sha256=filehash(SURFENGINE/"juvenile_living_organs_v241.py"),v242_apical_node_ledger_sha256=apical_sha,v242_legacy_main_leader_display_count=len(legacy_leader_display_ids),v242_apical_plan_count=len(apical_planned),v242_source_actual_control_face_plan_count=len(apical_nodes),v242_omitted_collar_plan_count=len(apical_omitted),v242_native_support_object_count=len(apical_native["supports"]),v242_native_attached_leaf_object_count=len(apical_native["attached"]),v242_native_fallen_leaf_object_count=len(apical_native["fallen"]),v241_native_surface_support_count=len(juvenile_native_supports),v241_traced_organs_sha256=filehash(JUVENGINE/"organs_traced.py"),v241_actual_surface_seat_source=True,v24_native_juvenile_wood_count=len(juvenile_wood),v24_native_individual_attached_leaf_count=len(juvenile_attached),v24_native_individual_fallen_leaf_count=len(juvenile_fallen),v24_native_distinct_juvenile_mesh_variants=len(JUV),v24_native_juvenile_age_material_count=len(juvenile_age_materials),v24_same_adult_crown_and_root_source=True,connected_cambial_skin=skin.proof,root_contact_grid_nodes=len(grid)**2,root_surround_local_tufts=local_tufts,curved_local_grass_blades=curved_local_blades,grounded_litter_shells=len(litter.v)//130,v23_root_rib_source=True,v22_root_contact_and_bark_source=True,metric_wood_shape_frames=shape_frames(),native_cup_or_bell_morph_vertices=[int(x.get("true_morph_vertex_count",0)) for x in BLOOM],native_unfold_modifier_instances=sum(o.modifiers.get("Botanical petal unfold") is not None for o in flower_objects),native_bloom_actions=len(bloom_templates),file=name,size_bytes=target.stat().st_size,sha256=filehash(target),stored_axial_graph_text_proof=graph_text_proof,actual_terminal_spray_leaf_counts=foliage_leaf_counts,mature_leaf_blade_geometry_instances=sum(foliage_leaf_counts[x["variant"]] for x in sites if not x.get("interim") and not x.get("juvenile")),animation_templates=dict(wood=len(branch_templates),organ=len(scale_templates),wind=len(wind_templates),written_key_components=components_written,scene_objects=len(scene.objects)),scope="Native scene built, structural checks only; not advertised as render, photorealism or application integration",external_image_count=sum(1 for im in bpy.data.images if im.source=='FILE' and not im.packed_file)))
proof.update(dict(v245_chronological_bud_source=True,v245_source_bud_clock_sha256=filehash(V245/"chronological_flower_bud_source.py"),v245_branch_node_ledger_sha256=branch_sha,v245_source_branch_node_count=len(branch_nodes),v245_source_existing_branch_axes_count=len(branch_doc["source_existing_branch_axes"]),v245_native_branch_supports=len(branch_native["supports"]),v245_native_branch_attached_leaves=len(branch_native["attached"]),v245_native_branch_fallen_leaves=len(branch_native["fallen"]),v245_native_branch_support_track_samples=branch_track_samples,v245_f180_visible_future_buds=0,v245_exact_old_adult_axial_graph_source_preserved=True))
proof["source_sha256"].update({n:filehash(V245/n)for n in ("chronological_flower_bud_source.py","terminal_branch_leaf_nodes.py","branch_limit_support_tracks.py","native_branch_leaf_nodes.py","author_v245_candidate.py")})
proof["source_sha256"].update({n:filehash(V246/n)for n in ("sealed_cambial_skin_v246.py","v246-exact-readable-seam-patches.json","physical_apical_emergence_pitch_v246.py","growing_floral_bud_support.py","author_v246_candidate.py")})
proof["source_sha256"].update({n:filehash(HERE/n)for n in ("coupled_collar_age_skin_v24731.py","native_owner_motion_v24731.py","physical_apical_emergence_pitch_v24731.py","body_native_contract_v24731.py","v24731-exact-bundled-body-owner-contract.json","author_v24731_candidate.py",OWNER_SOURCE[slug][0])})
proof.update(dict(v246_exact_cambial_union_patch_sha256=scene["v246_exact_cambial_union_patch_sha256"],v246_actual_optimized_mixed_source_seam_count=len(skin.v246_patches),v246_exact_original_metric_wood_point_states_retained=False,v246_actual_early_apical_display_pose_overlay=True,v246_actual_early_pose_overlay_count=scene["v246_actual_early_pose_overlay_count"],v246_actual_growing_bud_support_source=True,v246_actual_dynamic_bud_support_count=len(growth_bud_sites),v246_actual_dynamic_bud_source_sites=growth_bud_sites,v246_growing_bud_action_templates=len(growth_bud_templates),v246_exact_original_adult_flower_fruit_and_foliage_actors_retained=True))
proof.update(dict(v24731_actual_coupled_living_cambium_source=True,v24731_original_root_and_mature_point_source_exact=True,v24731_actual_early_pose_overlay=True,v24731_new_early_pose_overlay_count=scene["v24731_new_early_pose_overlay_count"],v24731_actual_full_native_body_float32_proof=actual_body_byte_proof,v24731_actual_native_original_owner_source_ledger_sha256=OWNER_SOURCE[slug][1],v24731_actual_native_owner_group_count=len(owner_motion["controllers"]),v24731_actual_original_minor_curve_parent_actor_count=len(owner_motion["curves"]),v24731_actual_original_shoot_parent_actor_count=len(owner_motion["sites"]),v24731_actual_original_owner_source_axis_count=len(owner_motion["axes"]),v24731_exact_original_adult_and_root_point_source_unchanged=True))
assert proof["external_image_count"]==0
(out/"native-source-receipt.json").write_text(json.dumps(proof,indent=2)+"\n")
print("SEALED_EDITABLE_NATIVE_SOURCE",json.dumps(proof))
