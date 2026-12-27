"""Build an original, editable Blender scene. Build-only; never renders.
Usage: blender -b -t 1 --factory-startup --python-exit-code 5 --python author.py -- --species SLUG --output NEW_DIR
Native source uses no external image files, scripts, text drivers, or runtime dependency.
"""
import bpy,math,random,json,sys,argparse,hashlib,os,time
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from plant_graph import graph,validate,along,SPECIES,length_fraction,depth_fraction,living_mount_site,mounted_site_offset,source_mounted_tracks
from vascular_skin_final import Skin
from native_anatomy import make_connected_wood,make_bloom_geometry,bloom_modifier,shape_frames,make_fixed_renewal_geometry,make_native_tissue_senescence,make_native_fruit_maturity,make_native_capsule_dehiscence
from seasonal_tip_renewal import renewal_branch_plan,leaf_scale_rows,leaf_seat_rows
from graph_text_codec import encode_graph,check_stored_graph
from native_metric_source_cache import Cache
from root_refinement import RootTerrain
from bark_refinement import refine_bark
from rhododendron_mature_surface import refine_rhododendron_mature_anatomy
from camellia_flower_surface import refine_camellia_flower_surface
from camellia_wood_surface import refine_camellia_wood_surface
from camellia_leaf_surface import refine_camellia_leaf_surface,set_camellia_leaf_state
from rhododendron_flower_surface import refine_rhododendron_flower_surface
from rhododendron_crown_orientation import rho_cluster_signature,rho_crown_roll
from camellia_crown_orientation import cluster_signature,camellia_crown_roll
from juvenile_artist_camera import full_source_f115_fit,RESOLUTION
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from leafy_shoot_transition import refine_leafy_shoot_transition
from juvenile_emergence_surface import refine_juvenile_emergence
from rhododendron_grade_contact import refine_rhododendron_grade_contact
from camellia_grade_contact import refine_camellia_grade_contact
from camellia_forest_floor import cam_grass_dimensions,cam_grass_clear,cam_shade_rows,cam_litter_profile,cam_litter_clear,cam_floor_plan,add_cam_moss_cushion,refine_camellia_floor
from rhododendron_forest_floor import rho_floor_blade_dimensions,rho_floor_blade_clear,adjust_rho_shade_rows,rho_floor_litter_clear,rho_litter_footprint,rho_forest_floor_plan,add_rho_moss_cushion,refine_rhododendron_forest_floor
from surface_floor import MeshGrade,litter_profile,litter_world,LITTER_THICKNESS,add_curved_local_grass,shade_blade_rows,root_cylinders,root_corridor_clear,flight_center,seated_shell_height,shell_grade_min
from animation_plan import branch_rows,scale_rows,visibility_rows,wind_bin,wind_samples,pioneer_rows,foliage_rows,renewal_rows,flower_rows,flower_open_rows,upper_individual_leaf_rows,seasonal_renewal_site,foliage_turnover_rows,flower_senescence_rows,fruit_maturity_rows,capsule_dehiscence_rows,evaluated_scalar_rows,member_detachment_date,representative_seasonal_members,second_year_reproductive_plan
from organs import Geo,tube,ellipsoid,leaf,foliage_geo,rho_truss,cam_flower,bud_geo,fruit_geo,rose_bell,pioneer_geo,shell_grid,upper_individual_leaf_geo,juvenile_upper_leaf_geo,local_anthesis_donor,adult_annual_foliage_geo,detached_original_member_geo,capsule_dehiscence_geo,second_year_branchlet_geo,supported_new_individual_leaf_geo
V=Vector; PI=math.pi; TAU=2*PI
p=argparse.ArgumentParser();p.add_argument("--species",required=True,choices=SPECIES);p.add_argument("--output",required=True);p.add_argument("--metric-cache",required=True,type=Path);p.add_argument("--metric-cache-sha256",required=True)
if "--" not in sys.argv: raise SystemExit("arguments must follow --")
args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
T0=time.monotonic()
def stage(name,**metrics):
 print("AUTHOR_STAGE "+json.dumps(dict(stage=name,elapsed_seconds=round(time.monotonic()-T0,3),**metrics)),flush=True)
slug=args.species
metric_cache=Cache(slug,args.metric_cache,args.metric_cache_sha256)
cfg,axes,sites=graph(slug);proof=metric_cache.proof;rho=slug.startswith("rhodo");rng=random.Random(cfg["seed"]+503)
H=cfg["adult_height_m"];R=cfg["canopy_radius"];S=cfg["shoot_length"]
skin=Skin(cfg,axes,slug)
precomputed_graph_doc,precomputed_graph_text_proof=metric_cache.bind(cfg,axes,sites,skin)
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
material("capsule_inner","9c815d",.87,.19,noise=(85,"655339","baa07a"),bump=(340,.17,.0003))
material("capsule_seed","5d3321",.46,.28,noise=(48,"382318","774c2b"),bump=(370,.10,.0002))
# Subtle local biological senescence colour. Absent field defaults to
# zero and precisely preserves original H3 juvenile material base.
def seasonal_material_colour(name,attribute,target,weight,reverse=False):
 ma=materials[M[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get("Principled BSDF");socket=bs.inputs["Base Color"]
 original=socket.links[0].from_socket if socket.is_linked else None;original_color=tuple(socket.default_value)
 at=nd.new('ShaderNodeAttribute');at.attribute_name=attribute;at.label='Actual native local living tissue clock'
 fac=nd.new('ShaderNodeMath');fac.operation='MULTIPLY';fac.inputs[1].default_value=weight
 if reverse:
  inv=nd.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1.;lk.new(at.outputs['Fac'],inv.inputs[1]);lk.new(inv.outputs[0],fac.inputs[0])
 else:lk.new(at.outputs['Fac'],fac.inputs[0])
 mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MIX';lk.new(fac.outputs[0],mix.inputs[0])
 if original:lk.new(original,mix.inputs[1])
 else:mix.inputs[1].default_value=original_color
 mix.inputs[2].default_value=color(target);lk.new(mix.outputs[0],socket)
for name in ('leaf_dark','leaf_green','leaf_deep','rho_under','cam_under','vein_rho','vein_cam','leaf_vein_shadow'):
 seasonal_material_colour(name,'native_senescence_amount','96723b' if rho else '887540',.67)
for name in ('rho_petals','rho_petals_inside','rho_throat','rho_fleck','cam_petal','cam_petal_light','cam_petal_back'):
 seasonal_material_colour(name,'native_senescence_amount','6e4142' if rho else '976f68',.53)
seasonal_material_colour('leaf_new','native_leaf_maturity','315637' if rho else '21492c',.78)
seasonal_material_colour('rho_capsule','native_capsule_maturity','687a49',.85,True)
seasonal_material_colour('cam_capsule','native_capsule_maturity','796141',.80)
material("actual_species_bark_flake","735b47" if rho else "8b8172",.86 if rho else .72,.22,noise=(45,"544336" if rho else "71695e","917963" if rho else "a29583"),bump=(115,.25,.00028 if rho else .00012),metric_colour=True)
if not rho:
 material("cam_bud_outer_scale","756a47",.68,.25,noise=(21,"514937","89905a"),bump=(85,.11,.00008),metric_colour=True)
 material("cam_bud_inner_scale","8b965a",.63,.27,noise=(24,"67723f","a5ad73"),bump=(95,.10,.00006),metric_colour=True)
 material("cam_bud_scale_edge","786045",.70,.23)
if rho:
 material("rho_mature_leaf_dark","243f2b",.37,.36,.025,translucency=.075)
 material("rho_mature_leaf_green","355439",.37,.36,.025,translucency=.085)
 material("rho_mature_leaf_deep","1c3425",.39,.34,.022,translucency=.065)
 material("rho_mature_indumentum","c2baa1",.87,.20,.012,translucency=.025)
 material("rho_mature_petiole","958c6c",.70,.23,noise=(710,"74684a","b4a886"),bump=(2200,.17,.00010),metric_colour=True)
 material("rho_mature_lower_midrib","acaa89",.68,.23,noise=(850,"8c886c","bcb69a"),metric_colour=True)
 material("rho_mature_lower_lateral","b7b29a",.75,.20)
 material("rho_mature_shoot","77745d",.70,.24,noise=(260,"655a43","92907a"),metric_colour=True)
 refine_rhododendron_mature_anatomy(materials,M,color)
 for name in ("rho_mature_leaf_dark","rho_mature_leaf_green","rho_mature_leaf_deep","rho_mature_indumentum","rho_mature_petiole","rho_mature_lower_midrib","rho_mature_lower_lateral"):
  seasonal_material_colour(name,'native_senescence_amount','96723b',.67)
if not rho:
 material("cam_leaf_mature_dark","264729",.25,.40,.025,translucency=.085)
 material("cam_leaf_mature_green","365b35",.25,.40,.025,translucency=.09)
 material("cam_leaf_mature_deep","1d3927",.26,.38,.025,translucency=.075)
 material("cam_leaf_young_top","799d4c",.34,.36,.025,translucency=.12)
 material("cam_leaf_mature_under","83a05f",.46,.27,.025,translucency=.075)
 material("cam_leaf_young_under","a0b975",.53,.27,.025,translucency=.10)
 material("cam_leaf_mature_vein","9aaf68",.40,.28)
 material("cam_leaf_young_vein","b4c47a",.44,.28)
 refine_camellia_leaf_surface(materials,M,color)
 refine_camellia_wood_surface(materials,M,color)
 refine_camellia_flower_surface(materials,M,color)
 seasonal_material_colour('cam_anther','native_senescence_amount','a77538',.38)
 seasonal_material_colour('cam_filament','native_senescence_amount','c4a88a',.23)
if rho:
 material("rho_ovary_tomentum","c5bd9f",.84,.20,noise=(1400,"9e9177","d8d4b7"),bump=(2400,.14,.00010),metric_colour=True)
 refine_rhododendron_flower_surface(materials,M,color)
if rho:
 material("rho_floor_moss_dark","536346",.88,.18)
 material("rho_floor_moss_olive","697e50",.86,.19)
 refine_rhododendron_forest_floor(materials,M,color)
if not rho:
 material("cam_floor_moss_dark","4c6040",.89,.18)
 material("cam_floor_moss_olive","71824b",.87,.18)
 material("cam_litter_ocra","987046",.82,.14)
 material("cam_litter_wet","695035",.72,.13)
 material("cam_litter_umber","4d392b",.90,.12)
 refine_camellia_floor(materials,M,color)
refine_leafy_shoot_transition(materials,M,color,rho)
stage("materials_ready",materials=len(materials))
scale_templates={};branch_templates={};wind_templates={};bloom_templates={}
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
 if not rho:set_camellia_leaf_state(o,rows)
 if share and rows in scale_templates:return attach_action(o,scale_templates[rows])
 bulk_rows(o,'scale',[(f,(s,s,s)) for f,s in rows],3)
 bulk_rows(o,'hide_render',[(f,bool(v)) for f,v in visibility_rows(rows)],1,'CONSTANT')
 if share:
  scale_templates[rows]=action_ref(o)
  o.animation_data.action.name="Shared exact organ growth %04d"%len(scale_templates)

bloom_nodes,bloom_socket=make_bloom_geometry(bpy,camellia_smooth=True)
renewal_nodes,renewal_socket=make_fixed_renewal_geometry(bpy)
renewal_templates={};senescence_templates={};fruit_templates={}
senescence_nodes,senescence_socket=make_native_tissue_senescence(bpy)
fruit_nodes,fruit_socket=make_native_fruit_maturity(bpy)
dehi_nodes,dehi_socket=make_native_capsule_dehiscence(bpy)
def scalar_modifier_keys(o,mod,socket,rows):
 global components_written
 prop='modifiers["%s"]["%s"]'%(mod.name,socket)
 f,x=rows[0];mod[socket]=x;assert o.keyframe_insert(data_path=prop,frame=f)
 fc=next(fc for fc in o.animation_data.action.fcurves if fc.data_path==prop);kp=fc.keyframe_points;assert len(kp)==1
 kp.remove(kp[0],fast=True);kp.add(len(rows));kp.foreach_set('co',[float(x)for row in rows for x in row])
 for v in kp:v.interpolation='LINEAR'
 fc.update();components_written+=len(rows)
def tissue_modifier(o):
 mod=o.modifiers.new('Adult tissue member senescence','NODES');mod.node_group=senescence_nodes;mod[senescence_socket]=0.;o['native_member_senescence_socket']=senescence_socket;return mod
def adult_foliage_keys(o,growth,senescence):
 mod=tissue_modifier(o);track=(scale_rows(growth),tuple(senescence))
 if not rho:set_camellia_leaf_state(o,track[0])
 if track in senescence_templates:return attach_action(o,senescence_templates[track])
 scale_keys(o,growth,share=False);scalar_modifier_keys(o,mod,senescence_socket,track[1]);senescence_templates[track]=action_ref(o)
def fruit_life_keys(o,growth,maturity,dehiscence):
 mod=o.modifiers.new('Actual capsule ripening','NODES');mod.node_group=fruit_nodes;mod[fruit_socket]=0.;o['native_capsule_maturity_socket']=fruit_socket
 dehi=o.modifiers.new('Actual capsule valve dehiscence','NODES');dehi.node_group=dehi_nodes;dehi[dehi_socket]=0.;o['native_capsule_dehiscence_socket']=dehi_socket
 track=(scale_rows(growth),tuple(maturity),tuple(dehiscence))
 if track in fruit_templates:return attach_action(o,fruit_templates[track])
 scale_keys(o,growth,share=False);scalar_modifier_keys(o,mod,fruit_socket,track[1]);scalar_modifier_keys(o,dehi,dehi_socket,track[2]);fruit_templates[track]=action_ref(o)

def fixed_renewal_keys(o,rows):
 global components_written
 track=scale_rows(rows);mod=o.modifiers.new('Native spring leaf fixed petiole expansion','NODES');mod.node_group=renewal_nodes;mod[renewal_socket]=0.
 if not rho:set_camellia_leaf_state(o,track,True)
 o['native_fixed_renewal_socket']=renewal_socket;o['original_individual_petiole_expansion']=True
 if track in renewal_templates:return attach_action(o,renewal_templates[track])
 # Original size/visibility dates remain, but never whole-object scaling.
 bulk_rows(o,'hide_render',[(f,bool(v)) for f,v in visibility_rows(track)],1,'CONSTANT')
 prop='modifiers["Native spring leaf fixed petiole expansion"]["%s"]'%renewal_socket
 f,x=track[0];mod[renewal_socket]=x;assert o.keyframe_insert(data_path=prop,frame=f)
 action=o.animation_data.action;fc=next(fc for fc in action.fcurves if fc.data_path==prop);kp=fc.keyframe_points;assert len(kp)==1
 kp.remove(kp[0],fast=True);kp.add(len(track));kp.foreach_set('co',[float(x) for row in track for x in row])
 for v in kp:v.interpolation='LINEAR'
 fc.update();components_written+=len(track);renewal_templates[track]=action_ref(o);action.name='Native fixed renewal real petiole expansion %04d'%len(renewal_templates)
def blooming_keys(o,rows,opening,senescence):
 global components_written
 mod=bloom_modifier(o,bloom_nodes,bloom_socket);senmod=tissue_modifier(o);growth=scale_rows(rows);opening=tuple(opening);track=(growth,opening,tuple(senescence))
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
 fc.update();components_written+=len(opening);scalar_modifier_keys(o,senmod,senescence_socket,track[2]);bloom_templates[track]=action_ref(o);action.name='Staggered actual corolla opening %04d'%len(bloom_templates)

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
 return o
wood_objects=[curve_for(a) for a in axes]
stage("metric_wood_ready",axes=len(wood_objects),shared_wood_actions=len(branch_templates),components_written=components_written)
core=make_connected_wood(bpy,skin,materials,M['rho_bark' if rho else 'cam_bark'],obj,wood,stage,M['actual_species_bark_flake'],metric_cache)
# Shared editable mesh prototypes; instances remain ordinary mesh objects, not proxy cards.
FOL=[];NEW=[];PIONEER=[];UPPER=[];BLOOM=[];BUD=[];FRUIT=[];shoot_lengths=[];foliage_leaf_counts=[];FOL_SOURCE=[];BLOOM_SOURCE=[];SECOND=[];SECOND_SOURCE=[];SECOND_LEAF={}
for j in range(8):
 PIONEER.append(pioneer_geo(rho,cfg,j,M).mesh(bpy,slug+" | pioneer leaf %d"%j,materials))
 g,l=adult_annual_foliage_geo(rho,cfg,j,M);FOL_SOURCE.append(g);FOL.append(g.mesh(bpy,slug+" | shoot foliage %d"%j,materials));shoot_lengths.append(l);foliage_leaf_counts.append(g.leaf_count)
 g,l2=foliage_geo(rho,cfg,j,M,True);NEW.append(g.mesh(bpy,slug+" | replacement flush %d"%j,materials))
 UPPER.append(juvenile_upper_leaf_geo(rho,cfg,j,M).mesh(bpy,slug+" | individual living upper leaf %d"%j,materials))
 g=local_anthesis_donor(cfg,j,rho,M);BLOOM_SOURCE.append(g)
 BLOOM.append(g.mesh(bpy,slug+" | flower anatomy %d"%j,materials))
 BUD.append(bud_geo(rho,cfg,j,M).mesh(bpy,slug+" | flower bud %d"%j,materials))
 FRUIT.append(capsule_dehiscence_geo(rho,cfg,j,M).mesh(bpy,slug+" | capsule %d"%j,materials))
 g,tip,tangent,leaves=second_year_branchlet_geo(rho,cfg,j,M)
 SECOND.append(g.mesh(bpy,slug+" | true second-year postflower branchlet %d"%j,materials));SECOND_SOURCE.append((tip,tangent,leaves))
 for member,host_r in enumerate((.00125*.76+.0009*.24,.0009*.45+.00062*.55)):
  g=supported_new_individual_leaf_geo(rho,cfg,j,M,host_r)
  SECOND_LEAF[j,member]=g.mesh(bpy,slug+" | actual second annual physically supported fixed leaf %d-%d"%(j,member),materials)
upper_flex_sites=JUVENILE_ARRANGEMENT.get(slug,{})
UPPER_FLEX={}
for sid,key in upper_flex_sites.items():
 variant,pitch,roll=key;assert sites[sid]["individual_upper"] and sites[sid]["variant"]==variant
 if key not in UPPER_FLEX:
  g=juvenile_upper_leaf_geo(rho,cfg,variant,M);flex_upper_blade(g,pitch,roll)
  UPPER_FLEX[key]=g.mesh(bpy,slug+" | fixed-petiole juvenile spatial flex %d %.3f %.3f"%key,materials)
juvenile_foliage_spacing=JUVENILE_FOLIAGE_SPACING.get(slug,{})
FOL_FLEX={}
for sid,rows in juvenile_foliage_spacing.items():
 s=sites[sid];assert s["juvenile"] and not s.get("interim") and not s.get("individual_upper") and not s["flower"] and not seasonal_renewal_site(s,rho)
 g,_=adult_annual_foliage_geo(rho,cfg,s["variant"],M)
 for member,pitch,roll in rows:flex_foliage_member(g,rho,member,pitch,roll)
 FOL_FLEX[sid]=g.mesh(bpy,slug+" | actual juvenile foliage spacing %04d"%sid,materials)
cam_crown_signatures=[cluster_signature(g)for g in FOL_SOURCE] if not rho else []
rho_crown_signatures=[rho_cluster_signature(g)for g in FOL_SOURCE] if rho else []
stage("native_organ_prototypes_ready",mesh_prototypes=len(FOL)+len(FOL_FLEX)+len(NEW)+len(PIONEER)+len(UPPER)+len(UPPER_FLEX)+len(BLOOM)+len(BUD)+len(FRUIT),actual_terminal_spray_leaf_counts=foliage_leaf_counts)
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
living_owner_tracks=metric_cache.owners
assert set(living_owner_tracks)=={i for i,s in enumerate(sites)if living_mount_site(s)}
foliage_objects=[];pioneer_objects=[];flower_objects=[];bud_objects=[];fruit_objects=[];support_groups=[];adult_turnover_objects=[]
flower_support=[];adult_fall_leaf_actors={};adult_fall_flower_actors={};second_year_buds=[];second_year_flowers=[];second_year_stems=[];second_year_leaves=[]
fall_leaf_ids,fall_flower_ids=representative_seasonal_members(sites,rho,8)
for i,s in enumerate(sites):
 if i%400==0:stage("shoot_batch",sites_processed=i,shared_organ_actions=len(scale_templates),shared_wind_actions=len(wind_templates))
 variant=s["variant"];b=s["birth"];phase=s["phase"]
 root=obj("Shoot seat %04d | axis %d"%(i,s["axis"]),None,leafc,s["point"])
 if living_mount_site(s):
  # Actual owner motion is a separate native empty with exact same
  # sampled cambial dates and linear interpolation as the wood surface.
  # The root seat retains its local authored position and shared wind.
  mount=obj("Living cambial site mount %04d"%i,None,leafc)
  mount["living_host_axis"]=s["axis"];mount["living_host_station"]=s["station"];mount["source_site_id"]=i
  bulk_rows(mount,'location',living_owner_tracks[i],3)
  root.parent=mount;root["living_cambial_mount"]=True
 root.rotation_mode='QUATERNION';root.rotation_quaternion=V((0,0,1)).rotation_difference(V(s["tangent"]).normalized())
 root["parent_axis_id"]=s["axis"];root["source_seat_m"]=s["point"];root["birth_frame"]=b
 wind=root;wind_keys(root,phase)
 support_groups.append(root)
 if s.get("individual_upper"):
  root["parent_arc_station"]=s["station"]
  root["real_individual_upper_leaf"]=True
  key=upper_flex_sites.get(i)
  f=mesh_link("True individual upper photosynthetic leaf %04d"%i,UPPER_FLEX[key] if key else UPPER[variant],leafc,wind)
  if key:f["actual_fixed_petiole_blade_pitch_rad"]=key[1];f["actual_fixed_petiole_blade_roll_rad"]=key[2]
  f.rotation_euler=(0.,0.,s["real_leaf_azimuth"]);scale_keys(f,upper_individual_leaf_rows(s))
  pioneer_objects.append(f)
  continue
 if s.get("interim"):
  root["parent_arc_station"]=s["station"]
  f=mesh_link("Juvenile pioneer foliage %04d"%i,PIONEER[variant],leafc,wind)
  # Only a leaf mesh is renewed; persistent source wood is never scaled down.
  scale_keys(f,pioneer_rows(s))
  pioneer_objects.append(f)
  continue
 f=mesh_link("Evergreen leaf cohort %04d"%i,FOL_FLEX[i] if i in FOL_FLEX else FOL[variant],leafc,wind)
 if i in FOL_FLEX:f["actual_fixed_petiole_spacing_member_count"]=len(juvenile_foliage_spacing[i])
 foliage_objects.append(f)
 cam_roll=camellia_crown_roll(s,cam_crown_signatures[variant]) if not rho else 0.
 if cam_roll:
  f.rotation_euler=(0.,0.,cam_roll);f["cam_crown_light_roll_rad"]=cam_roll
 rho_roll=rho_crown_roll(s,rho_crown_signatures[variant]) if rho else 0.
 if rho_roll:
  f.rotation_euler=(0.,0.,rho_roll);f["rho_crown_natural_roll_rad"]=rho_roll
 # Retained actual old cohort and fixed-petiole new cohort overlap. Only
 # complete older primary leaf units are removed; original woody spray and
 # all other true leaf geometry remain. No H3 juvenile actor changes.
 if seasonal_renewal_site(s,rho):
  adult_foliage_keys(f,foliage_rows(s),foliage_turnover_rows(s,rho));adult_turnover_objects.append(f)
  if i in fall_leaf_ids:adult_fall_leaf_actors[i]=f
  n=mesh_link("New flush %04d"%i,NEW[variant],leafc,wind)
  if cam_roll:n.rotation_euler=(0.,0.,cam_roll);n["cam_crown_light_roll_rad"]=cam_roll
  if rho_roll:n.rotation_euler=(0.,0.,rho_roll);n["rho_crown_natural_roll_rad"]=rho_roll
  fixed_renewal_keys(n,renewal_rows(s,rho))
 else:scale_keys(f,foliage_rows(s))
 if not s["flower"]:continue
 L=shoot_lengths[variant];shift=round((phase-.5)*22); 
 point=(0,0,L) if rho else (.002,0,L*.90)
 bud=mesh_link("Resting bud %04d"%i,BUD[variant],flowers,wind,point);bl=mesh_link("Open flower %04d"%i,BLOOM[variant],flowers,wind,point)
 capsule=mesh_link("Fruit capsule %04d"%i,FRUIT[variant],flowers,wind,point)
 if not rho:bl.rotation_euler=(.20*math.sin(phase*TAU),.50*math.cos(phase*TAU),phase*TAU);bud.rotation_euler=bl.rotation_euler;capsule.rotation_euler=bl.rotation_euler
 # Young stages have no decorative premature bloom. Both are broadleaf evergreens.
 annual=second_year_reproductive_plan(i,s,rho);first_end=annual['actual_first_end']
 scale_keys(bud,annual['old_bud']);blooming_keys(bl,annual['old_flower'],annual['old_opening'],flower_senescence_rows(s,rho));fruit_life_keys(capsule,annual['fruit'],fruit_maturity_rows(s,rho),capsule_dehiscence_rows(s,rho))
 # True postflower shoot from a different old vegetative node; the previous
 # flower/calyx and dry mature fruit stay at their original location.
 if annual['selected']:
  base=V((0,0,L*.975));tip,tangent,newleaves=SECOND_SOURCE[variant]
  stem=mesh_link("Second annual living reproductive branchlet %04d"%i,SECOND[variant],leafc,wind,base)
  scale_keys(stem,annual['wood']);stem["actual_prior_site_id"]=i;second_year_stems.append(stem)
  for j,(q,t,r,az,v) in enumerate(newleaves):
   rot=V((0,0,1)).rotation_difference(V(t).normalized())
   radial=rot@V((math.cos(az),math.sin(az),0.));seat=base+V(q)+radial*(r*.78)
   ln=mesh_link("Second annual separate new leaf %04d-%02d"%(i,j),SECOND_LEAF[v,j],leafc,wind,seat)
   ln.rotation_mode='QUATERNION';ln.rotation_quaternion=rot@Quaternion((0,0,1),az)
   fixed_renewal_keys(ln,annual['leaf']);second_year_leaves.append(ln)
  tip=base+V(tip);rot=V((0,0,1)).rotation_difference(V(tangent).normalized())
  if not rho:rot=rot@Euler((.16*math.sin(phase*TAU),.32*math.cos(phase*TAU),phase*TAU),'XYZ').to_quaternion()
  nbud=mesh_link("Second annual actual new bud %04d"%i,BUD[variant],flowers,wind,tip)
  nbl=mesh_link("Second annual actual new flower %04d"%i,BLOOM[variant],flowers,wind,tip)
  for ob in (nbud,nbl):ob.rotation_mode='QUATERNION';ob.rotation_quaternion=rot;ob["actual_new_reproductive_site"]=i
  scale_keys(nbud,annual['new_bud']);blooming_keys(nbl,annual['new_flower'],annual['new_opening'],((1,0.),(720,0.)))
  second_year_buds.append(nbud);second_year_flowers.append(nbl)
 flower_objects.append(bl);bud_objects.append(bud);fruit_objects.append(capsule);flower_support.append((s,bl,first_end))
 if i in fall_flower_ids:adult_fall_flower_actors[i]=bl
# Separate true adult terminal shoot actors on the existing H3 low laterals.
# Their ordinary native spline controls and leaf seats are editable and
# leave every original graph owner/index and juvenile frame unchanged.
adult_tip_extensions=[];adult_tip_leaves=[]
for branch,members in renewal_branch_plan(axes,sites,rho):
 o=curve_for(branch);o["adult_renewal_extension"]=True
 o["real_existing_host_axis"]=branch.parent
 o["source_parent_overlap_station"]=branch.station
 o.hide_render=True;o.keyframe_insert(data_path='hide_render',frame=1)
 o.keyframe_insert(data_path='hide_render',frame=branch.birth-1)
 o.hide_render=False;o.keyframe_insert(data_path='hide_render',frame=branch.birth)
 o.keyframe_insert(data_path='hide_render',frame=720)
 adult_tip_extensions.append(o)
 for j,m in enumerate(members):
  o=obj("Adult live renewal petiole seat %04d-%02d"%(branch.id,j),None,leafc,m['point'])
  o.rotation_mode='QUATERNION';o.rotation_quaternion=V((0,0,1)).rotation_difference(V(m['tangent']).normalized())
  o["adult_renewal_extension_id"]=branch.id;o["actual_arc_station"]=m['station']
  radial=o.rotation_quaternion@V((math.cos(m['azimuth']),math.sin(m['azimuth']),0.))
  rows=[(f,tuple(V(m['point'])+radial*r)) for f,r in leaf_seat_rows(branch,m)]
  bulk_rows(o,'location',rows,3)
  # Exact leaf blade donor, independently proportioned finite petiole
  # rings to actual mature new branchlet radius and same physical seat.
  g=supported_new_individual_leaf_geo(rho,cfg,m['variant'],M,m['radius']*.96)
  donor=g.mesh(bpy,slug+" | actual supported adult tip fixed leaf %04d-%02d"%(branch.id,j),materials)
  leafob=mesh_link("Adult true new branch tip leaf %04d-%02d"%(branch.id,j),donor,leafc,o)
  leafob.rotation_euler=(0.,0.,m['azimuth']);fixed_renewal_keys(leafob,leaf_scale_rows(m))
  leafob["persistent_adult_new_leaf"]=True;adult_tip_leaves.append(leafob)
scene["adult_live_renewal_extension_count"]=len(adult_tip_extensions)
scene["adult_live_renewal_individual_leaf_count"]=len(adult_tip_leaves)
scene["actual_second_year_reproductive_branchlets"]=len(second_year_stems)
scene["actual_second_year_new_flower_sites"]=len(second_year_flowers)
scene["actual_second_year_new_vegetative_leaf_sites"]=len(second_year_leaves)
stage("all_shoot_instances_ready",shoots=len(support_groups),scale_templates=len(scale_templates),bloom_templates=len(bloom_templates),wind_templates=len(wind_templates),components_written=components_written)
# Tiny natural seedling at first frame, supported on already revealed lower trunk.
q,tan=along(axes[0].points,.0125);g=Geo();S0=.026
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
if not rho:meristem["cam_leaf_permanent_young"]=True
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
if not rho:refine_camellia_grade_contact(bpy,materials,M,color,cfg,terrain_model,mesh_grade)
else:refine_rhododendron_grade_contact(bpy,materials,M,color,cfg,terrain_model,mesh_grade)
refine_juvenile_emergence(materials,M,color,rho)
rho_floor_cylinders=root_cylinders(axes)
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
  mat=M[rng.choice(("grass_shadow","grass_shadow","grass_light","grass_dry"))]
  floorL,floorw=rho_floor_blade_dimensions(cfg,px,py,L,w*.66) if rho else cam_grass_dimensions(cfg,px,py,L,w*.66)
  floorz=mesh_grade.low(px,py)-.00008
  if (rho_floor_blade_clear(cfg,rho_floor_cylinders,px,py,floorz,phi,floorL,floorw) if rho else cam_grass_clear(cfg,rho_floor_cylinders,px,py,floorz,phi,floorL,floorw)):
   add_curved_local_grass(grass,px,py,floorz,phi,floorL,floorw,mat)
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
   floorL,floorw=rho_floor_blade_dimensions(cfg,px,py,L,w) if rho else cam_grass_dimensions(cfg,px,py,L,w)
   floorz=mesh_grade.low(px,py)-.00008
   if (rho_floor_blade_clear(cfg,rho_floor_cylinders,px,py,floorz,theta,floorL,floorw) if rho else cam_grass_clear(cfg,rho_floor_cylinders,px,py,floorz,theta,floorL,floorw)):
    add_curved_local_grass(grass,px,py,floorz,theta,floorL,floorw,mat);curved_local_blades+=1
for i in range(73):
 a=rng.random()*TAU;r=rng.uniform(.12,.83)*H;x=r*math.cos(a);y=r*math.sin(a);sz=rng.uniform(.016,.061)*(1 if rho else .8)
 ellipsoid(stones,(x,y,terrain(x,y)+sz*.2),(sz,sz*rng.uniform(.6,1.35),sz*.34),M["stone"],8,5)
gobj=obj("Sedge and grass • real blades",grass.mesh(bpy,"Understory blade mesh",materials),environment);gobj["v23_curved_local_grass_blades"]=curved_local_blades
# True woodland shade understory: independent RNG and separate editable mesh,
# original terrain/old grass/litter placements and age clock remain exact.
shade=Geo();shade_rows=shade_blade_rows(cfg,axes,mesh_grade,rho)
if rho:shade_rows=adjust_rho_shade_rows(cfg,axes,shade_rows)
else:shade_rows=cam_shade_rows(cfg,axes,shade_rows)
for tuft,x,y,z,phi,L,w,material_name in shade_rows:
 add_curved_local_grass(shade,x,y,z,phi,L,w,M[material_name])
shade_object=obj("Woodland shade sedge • organic irregular living blades",shade.mesh(bpy,"Species garden shade sedge actual geometry",materials),environment)
shade_object["original_groundcover_preserved"]=True;shade_object["new_shade_real_blades"]=len(shade_rows);shade_object["root_corridor_clearance_m"]=.002
stage("root_surround_shade_sedge_ready",actual_new_blades=len(shade_rows),actual_new_tufts=len({r[0] for r in shade_rows}))
obj("Weathered small stones",stones.mesh(bpy,"Gravel field",materials),environment);stage("ground_grass_stones_ready",root_surround_local_tufts=local_tufts,curved_local_blades=curved_local_blades)
# Attached ground litter has curled individual blades with finite thickness, not a texture or a flat card.
litter=Geo();rho_existing_litter_footprints=[];cam_existing_litter_footprints=[]
for j in range(255):
 phi=rng.random()*TAU;r=(rng.random()**.52)*R*1.18;x=r*math.cos(phi);y=r*math.sin(phi)
 if r<cfg["base_radius"]*1.4:continue
 th=rng.random()*TAU;L=rng.uniform(cfg["leaf_min"]*.60,cfg["leaf_max"]*.92);W=L*(.31 if rho else .50);curl=rng.uniform(.15,.40)*L
 def blade(u,v,_i):return litter_profile(L,W,curl,th,u,v) if rho else cam_litter_profile(L,W,curl,th,u,v)
 def tx(p):return V(litter_world(mesh_grade,x,y,th,p))
 # Same placement/size/material random draws as V2.2. Skip only a leaf lying
 # directly on a strong structural root shoulder, not any exposed root mesh.
 m=M[rng.choice(("litter_deep","litter_tan","litter_decay"))]
 if terrain_model.root_influence(x,y)[0]<.46 and (rho_floor_litter_clear(cfg,rho_floor_cylinders,mesh_grade,x,y,th,L,W,curl) if rho else cam_litter_clear(cfg,rho_floor_cylinders,mesh_grade,x,y,th,L,W,curl)):
  shell_grid(litter,blade,12,4,m,m,LITTER_THICKNESS,tx)
  if rho:rho_existing_litter_footprints.append(rho_litter_footprint(x,y,th,L,W))
  else:cam_existing_litter_footprints.append(rho_litter_footprint(x,y,th,L,W))
if rho:
 # Small original-source static woodland pockets. Existing actual dated
 # detached leaf/corolla actors and terrain/wood chronology unchanged.
 moss_rows,new_litter_rows=rho_forest_floor_plan(cfg,axes,mesh_grade,rho_existing_litter_footprints)
 moss=Geo()
 for row in moss_rows:add_rho_moss_cushion(moss,row,M)
 mo=obj("Low woodland moss pockets | exact terrain seats",moss.mesh(bpy,"Irregular low real moss cushion shells",materials),environment)
 mo["actual_static_moss_cushions"]=len(moss_rows);mo["root_corridor_clearance_m"]=.006
 for row in new_litter_rows:
  L,W,curl,th=row['L'],row['W'],row['curl'],row['theta'];x,y=row['x'],row['y']
  def blade(u,v,_i):return litter_profile(L,W,curl,th,u,v)
  def tx(p):return V(litter_world(mesh_grade,x,y,th,p))
  mm=M[row['material']];shell_grid(litter,blade,12,4,mm,mm,LITTER_THICKNESS,tx)
 stage("rho_forest_floor_pockets_ready",actual_static_moss_cushions=len(moss_rows),actual_static_weathered_leaf_shells=len(new_litter_rows))
if not rho:
 moss_rows,new_litter_rows=cam_floor_plan(cfg,axes,mesh_grade,cam_existing_litter_footprints)
 moss=Geo()
 for row in moss_rows:add_cam_moss_cushion(moss,row,M)
 mo=obj("Camellia low shaded moss pockets",moss.mesh(bpy,"Camellia irregular thin moss cushion shells",materials),environment)
 mo["actual_static_moss_cushions"]=len(moss_rows);mo["root_corridor_clearance_m"]=.006
 for row in new_litter_rows:
  L,W,curl,th=row["L"],row["W"],row["curl"],row["theta"];x,y=row["x"],row["y"]
  def blade(u,v,_i):return cam_litter_profile(L,W,curl,th,u,v)
  def tx(p):return V(litter_world(mesh_grade,x,y,th,p))
  mm=M[row["material"]];shell_grid(litter,blade,12,4,mm,mm,LITTER_THICKNESS,tx)
 stage("cam_forest_floor_pockets_ready",actual_static_moss_cushions=len(moss_rows),actual_static_weathered_leaf_shells=len(new_litter_rows))
lobj=obj("Weathered leaf litter",litter.mesh(bpy,"Forest floor fallen evergreen leaves",materials),environment);lobj["v23_grounded_litter_shells"]=len(litter.v)//130;stage("ground_litter_ready",grounded_litter_shells=len(litter.v)//130)
# The representative adult old leaves and petals/corollas detach from
# their own actual native donor only after all parent actors are linked and
# evaluated. Generic falling bell/full Cam flower proxies no longer used.
fall_plans=[]
for kind,ids,actor_map,donors in (('leaf',fall_leaf_ids,adult_fall_leaf_actors,FOL_SOURCE),('corolla',fall_flower_ids,adult_fall_flower_actors,BLOOM_SOURCE)):
 for sid in ids:
  site=sites[sid];donor=donors[site['variant']];member=0;threshold=donor.senescence_members[member][2]
  rows=foliage_turnover_rows(site,rho) if kind=='leaf' else flower_senescence_rows(site,rho)
  drop=member_detachment_date(rows,threshold)
  fall_plans.append((drop,kind,sid,actor_map[sid],donor,member,rows))
stage("actual_source_detachment_plans_ready",actual_leaf_releases=len(fall_leaf_ids),actual_corolla_releases=len(fall_flower_ids))
# Fixed root lens for real relative scale: explicit secondary close inspection camera, never cuts hidden in main film.
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
cam_data=bpy.data.cameras.new("Profile portrait | fixed root lens")
cam=obj("Main fixed root portrait",cam_data,cameras,(H*.82,-H*2.68,H*.68))
cam_data.lens=46 if rho else 43;cam_data.sensor_fit='VERTICAL';cam_data.sensor_height=24;cam_data.clip_start=.03;cam_data.clip_end=H*18
aim(cam,(0,0,H*.51))
cam_data.dof.use_dof=False
# Explicit separate young inspection optic, no replacement or crop of the
# preserved adult fixed-root camera. Lens and target framed in metric scale.
young_h=H*.195; yd=bpy.data.cameras.new('V268R rooted young inspection f115')
yc=obj('Detail camera • grounded young V268R f115',yd,cameras,(young_h*.66,-young_h*2.36,young_h*.65))
yd.lens=43;yd.sensor_fit='VERTICAL';yd.sensor_height=24;yd.clip_start=.008;yd.clip_end=H*14
aim(yc,(0,0,young_h*.49));yd.dof.use_dof=False
young_fit=full_source_f115_fit(cfg,slug,axes,sites,metric_cache,mesh_grade,FOL,PIONEER,UPPER,UPPER_FLEX,FOL_FLEX,upper_flex_sites,cam_crown_signatures,rho_crown_signatures,seed,meristem)
yc.location=young_fit["location"];aim(yc,young_fit["target"]);yc["actual_f115_comparable_portrait_fit"]=json.dumps(young_fit,sort_keys=True)
yc["comparison_render_resolution"]=list(RESOLUTION)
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
scene["revision"]="V268R3ap3 integrated artist AL/AM/AN/AO1 true source geometry and periderm, exact initialized native scalar data before full link, continued from V268R3r1 exact initialized dormant viewport state, continued from V268R3r exact memory-aware native author full scene preservation, continued from V268R3n21 exact separable core/bark metric source cache, continued from V268R3n2 integrated true measured branch, physical bark and distinct adult seasonal life, continued from V268R3m3 actual new leaf petiole-to-host proportions, continued from V268R3m2 actually clear distal second-year branchlets, continued from V268R3m1 fixed individual second annual leaf maturity, continued from V268R3m distinct new second annual reproductive shoots and persistent dry capsule cohort, continued from V268R3k51a juvenile collar anatomy + adult seasonal life, continued from V268R3i53d live adult terminal renewal axes and actual separate leaves, actual spring leaf maturation, exact native-timed release query, natural release batches, actual woody valve dehiscence and representative seeds, unique actual corolla member abscission, native source member release and terrain flight, exact attached basal ring wilt, species evergreen old/new cohorts, real tissue senescence and capsule ripening, measured raw petiole seats and actual bounded root face grade, genuine early ramification, low-crest age-sized juvenile root collars, clear early lateral anatomies and bounded reproductive bud formation, exact shade query, woodland understory and soil-seated juvenile roots, live individual upper-leader flush, fixed-seat spring renewal, staggered original corolla anthesis from preserved V2.3, compact cambial clock, persistent early laterals and true species calyx"
scene["source_engine_sha256"]=":".join(filehash(HERE/n) for n in ("legacy_plant_graph.py","prior_plant_graph.py","plant_graph.py","root_refinement.py","bark_refinement.py","surface_floor.py","vascular_skin.py","vascular_skin_final.py","native_anatomy.py","organs.py","animation_plan.py","graph_text_codec.py","seasonal_tip_renewal.py","physical_bark_flakes.py","native_metric_source_cache.py"))
scene["connected_cambial_skin"]=json.dumps(skin.proof,sort_keys=True)
scene["v22_root_contact_model"]="Different root lengths and curved buried distal tissues, asymmetric actual welded flare, continuous locally fine soil contact surface, species-specific mature bark and native keyed tissue age."
scene["v23_root_rib_model"]="Unequal load-bearing surface ribs with subordinate embedded roots; structurally welded asymmetrical transition, metric bark micro-albedo, grounded litter shells and native curved local sedges."
scene["reference_caption"]="Arafat's attached visual species comparison: crimson Tree Rhododendron and pink Japanese Camellia"
# Embedded source graph for inspection in native Blender (no external dependency during playback).
stage("axial_graph_text_begin")
document,graph_text_proof=precomputed_graph_doc,precomputed_graph_text_proof
stage("axial_graph_bounded_json_ready",**graph_text_proof)
gtext=bpy.data.texts.new("Living tree axial graph.json");gtext.use_module=False
# Bulk replace native Text with bounded standard JSON records. The previous
# one-line multi-MiB Text.write stalled despite complete geometry and materials.
gtext.from_string(document)
stage("axial_graph_native_text_stored")
assert check_stored_graph(gtext.as_string(),graph_text_proof)==graph_text_proof["canonical_graph_sha256"]
scene["canonical_axial_graph_sha256"]=graph_text_proof["canonical_graph_sha256"]
stage("axial_graph_native_text_roundtrip_verified")
# EXACT actual source release donor capture on the same authored objects,
# before linking the full scene. Each selected donor's only external native
# transform dependency is its actual parent chain. All GN inputs are local
# geometry/attributes and native scalar actions (no scene/object references).
# No cloned donor/preview scene or altered final render actor is introduced.
stage("deferred_scene_ready",objects_waiting=len(pending_links),components_written=components_written)
original_pending=len(pending_links)
destination={o.as_pointer():(coll,o) for coll,o in pending_links};assert len(destination)==original_pending
capture_ids=set();capture_actors=[];capture_chains=[]
for _,kind,sid,actor,donor,member,rows in fall_plans:
 capture_actors.append(dict(kind=kind,source_site_id=sid,actual_actor_name=actor.name))
 chain=[];ob=actor
 while ob is not None:
  ident=ob.as_pointer();assert ident in destination and not len(ob.constraints)
  assert ob.parent is None or ob.parent_type=='OBJECT'
  ad=ob.animation_data
  assert ad is None or (len(ad.drivers)==0 and len(ad.nla_tracks)==0)
  for mod in ob.modifiers:
   assert mod.type=='NODES'
   assert all(n.bl_idname not in ('GeometryNodeObjectInfo','GeometryNodeCollectionInfo','GeometryNodeInputSceneTime','GeometryNodeGroup') for n in mod.node_group.nodes)
  chain.append(ob.name);capture_ids.add(ident);ob=ob.parent
 capture_chains.append(chain)
assert len(capture_actors)==16 and 16<=len(capture_ids)<100 and len(scene.objects)==0
for ident,(coll,o) in destination.items():
 if ident in capture_ids:coll.objects.link(o)
assert len(scene.objects)==len(capture_ids)
stage("actual_release_native_dependency_closure_linked",actual_same_source_objects=len(capture_ids),actual_original_donors=len(capture_actors),full_scene_objects_deferred=original_pending-len(capture_ids))
fall_receipts=[];cylinders=root_cylinders(axes)
# Capture actual last-attached native geometry and transform at each actual
# source-selected tissue member's discrete release. Interleave batches by
# date to avoid repeated dependency rebuilds where multiple share a frame.
for drop in sorted({row[0] for row in fall_plans}):
 group=[row for row in fall_plans if row[0]==drop]
 scene.frame_set(drop-1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 pending=[]
 for _,kind,sid,actor,donor,member,rows in group:
  eo=actor.evaluated_get(dg);mod=eo.modifiers['Adult tissue member senescence'];socket=actor['native_member_senescence_socket']
  progress=float(mod[socket]);expected=evaluated_scalar_rows(rows,drop-1);assert abs(progress-expected)<3e-6
  threshold=donor.senescence_members[member][2];assert progress<=threshold+1e-7
  exact=eo.data;assert len(exact.vertices)==len(donor.v), 'first original member already removed before source detachment'
  if kind=='corolla':
   opening=float(eo.modifiers['Botanical petal unfold'][actor['corolla_open_socket']]);assert opening>.999
  actual={i:tuple(exact.vertices[i].co) for i in donor.senescence_members[member][0]}
  geo,base,inds,th=detached_original_member_geo(donor,member,progress,actual)
  matrix=eo.matrix_world.copy();scale0=matrix.to_scale();assert max(abs(t-1.)for t in scale0)<3e-5
  q0=matrix.to_quaternion();p0=matrix@V(base)
  # Actual donor quaternion/translation at the final attached frame.
  err=max((p0+q0@V(tuple(geo.v[j][k]*scale0[k]for k in range(3)))-(matrix@V(actual[i]))).length for j,i in enumerate(inds));assert err<3e-6
  pending.append((kind,sid,actor,geo,base,inds,th,progress,p0,q0,scale0,err))
 scene.frame_set(drop);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for kind,sid,actor,geo,base,inds,th,progress,p0,q0,scale0,err in pending:
  eo=actor.evaluated_get(dg);val=float(eo.modifiers['Adult tissue member senescence'][actor['native_member_senescence_socket']]);assert val>th
  donor=FOL_SOURCE[sites[sid]['variant']] if kind=='leaf' else BLOOM_SOURCE[sites[sid]['variant']]
  assert len(eo.data.vertices)<=len(donor.v)-len(inds), 'actual selected old tissue did not detach'
  # The actual detached unit has precisely the original selected face
  # topology and its last attached evaluated local geometry.
  me=geo.mesh(bpy,slug+' | actual detached '+kind+' %04d'%sid,materials)
  at=me.attributes.new('native_senescence_amount','FLOAT','POINT');at.data.foreach_set('value',[min(1.,progress/th)]*len(me.vertices))
  fobj=bpy.data.objects.new(('Detached evergreen leaf ' if kind=='leaf' else 'Detached flower actual member ')+f'{sid:04d}',me);pending_links.append((environment,fobj))
  if not rho and kind=='leaf':fobj.color=actor.color
  fobj.rotation_mode='QUATERNION';fobj.scale=scale0;fobj['actual_source_site_id']=sid;fobj['actual_original_member_index']=0;fobj['actual_release_frame']=drop
  # Plane normal of the actual evaluated organ, not a stock card; the
  # curved shell keeps its own geometry and lands with a natural orientation.
  import numpy as np
  sample=np.array(geo.v);centroid=sample.mean(axis=0);_,_,vh=np.linalg.svd(sample-centroid,full_matrices=False)
  normal=V(vh[-1]);normal.normalize()
  if normal.z<0:normal=-normal
  yaw=(sid*2.399963229728653)%TAU;qend=Quaternion((0,0,1),yaw)@normal.rotation_difference(V((0,0,1)))
  def rotv(q):return [tuple(q@V(tuple(v[k]*scale0[k]for k in range(3)))) for v in geo.v]
  endv=rotv(qend);landing=None
  # Actual geometric footprint clearance from the original root atlas.
  # Bounded drift directions try the first physically admissible endpoint.
  for k in range(24):
   a=yaw+k*2.399963229728653;dist=.18+.025*k+min(.40,p0.z*.08)
   x=p0.x+dist*math.cos(a);y=p0.y+dist*math.sin(a)
   if math.hypot(x,y)<cfg['base_radius']*1.6:continue
   if not all(root_corridor_clear(x+v[0],y+v[1],cylinders,.004) for v in endv):continue
   landing=(x,y,seated_shell_height(mesh_grade,(x,y),endv));break
  assert landing is not None
  # Actual upper triangulated grade of all shell vertices at every flight
  # key, no intersection with soil. Orientation settles at the final seat.
  span=max(13,min(42,int(12+p0.z*5)));phase=yaw;locs=[];rots=[];mingrade=1e9
  for j in range(span+1):
   t=j/span;frame=drop-1+j
   q=q0.slerp(qend,t);q=Quaternion((0,0,1),.55*math.sin(math.pi*t)*math.sin(3*TAU*t+phase))@q
   if j==0:q=q0
   if j==span:q=qend
   vs=rotv(q);center=flight_center(tuple(p0),landing,t,phase,min(.16,.035+p0.z*.018))
   if j==0:center=tuple(p0)
   elif j==span:center=landing
   else:center=(center[0],center[1],max(center[2],seated_shell_height(mesh_grade,center[:2],vs)))
   gap=shell_grade_min(mesh_grade,center,vs);mingrade=min(mingrade,gap);assert gap>=-.000002
   locs.append((frame,center));rots.append((frame,tuple(q)))
  locs=[(1,locs[0][1])]+locs+[(720,landing)];rots=[(1,rots[0][1])]+rots+[(720,tuple(qend))]
  bulk_rows(fobj,'location',locs,3);bulk_rows(fobj,'rotation_quaternion',rots,4)
  # Invisible until actual first detached frame, without a visible scale
  # tween. Viewport scales remain tiny at pre-release, full size thereafter.
  bulk_rows(fobj,'hide_render',[(1,True),(drop-1,True),(drop,False),(720,False)],1,'CONSTANT')
  bulk_rows(fobj,'scale',[(1,(.00001,.00001,.00001)),(drop-1,(.00001,.00001,.00001)),(drop,tuple(scale0)),(720,tuple(scale0))],3,'CONSTANT')
  final_gap=shell_grade_min(mesh_grade,landing,endv);assert .00010<=final_gap<=.00020
  fall_receipts.append(dict(source_site_id=sid,kind=kind,member_index=0,actual_detachment_frame=drop,last_attached_actual_vertex_error_m=err,actual_original_donor_vertices=len(inds),actual_original_donor_faces=len(geo.f),actual_release_pose_world_m=tuple(p0),actual_skin_terrain_min_flight_margin_m=mingrade,actual_ground_support_margin_m=final_gap,landing=landing,actual_fall_frames=span))
stage("actual_original_detached_members_ready",count=len(fall_receipts))
# Original full author scalar predicates still checked directly on every
# actual stored native FCurve/constant; no source-clock proxy and no large
# dependency graph allocation for scalar-only questions. The independent
# full native stock must still evaluate/reopen the real complete scene.
def actual_channel(owner,path,frame,index=0):
 ad=owner.animation_data
 if ad is not None:
  assert len(ad.drivers)==0 and len(ad.nla_tracks)==0
  if ad.action is not None:
   rows=[fc for fc in ad.action.fcurves if fc.data_path==path and fc.array_index==index]
   if rows:assert len(rows)==1;return float(rows[0].evaluate(frame))
 v=owner.path_resolve(path)
 return float(v[index] if hasattr(v,'__len__') else v)
author_scalar_checks=[]
for frame in (1,180,365):
 wood_ok=True;foliage_count=0;pioneer_count=0
 if frame>=365:
  wood_ok=all(actual_channel(o.data,'bevel_factor_end',frame)>.99999 for o in wood_objects if not bool(actual_channel(o,'hide_render',frame)))
  assert wood_ok,"visible distal wood has not completed"
  foliage_count=sum(1 for f in foliage_objects if actual_channel(f,'scale',frame,0)>.9)
  assert foliage_count>int(len(foliage_objects)*.95),"evergreen foliage loss"
 if frame<=180:assert all(actual_channel(o,'hide_render',frame)>.5 for o in bud_objects),"premature visible reproductive bud at juvenile date"
 if frame==180:
  pioneer_count=sum(1 for f in pioneer_objects if actual_channel(f,'scale',frame,0)>.45);assert pioneer_count>20
 if frame==1:assert length_fraction(axes[0],frame)<.05 and actual_channel(seed,'scale',frame,0)>.5 and all(actual_channel(o,'hide_render',frame)>.5 for o in flower_objects)
 author_scalar_checks.append(dict(frame=frame,actual_native_wood_scalar_pass=wood_ok,actual_native_full_evergreen_scalar_count=foliage_count,actual_native_pioneer_scalar_count=pioneer_count))
 stage("actual_native_author_scalar_tracks_verified",frame=frame)
# Exact viewport-only acceleration for actual dormant organs. Existing
# constant render visibility FCurves are never edited; copy their exact
# key values/interpolation onto hide_viewport on the same native action.
# Static skeleton/bark visibility and all visible actor geometry remain.
mirror_actions=set();mirror_objects=0;mirrored_curves=0
for coll,o in pending_links:
 ad=o.animation_data
 if ad is None or ad.action is None:continue
 act=ad.action;fc=[x for x in act.fcurves if x.data_path=='hide_render']
 if not fc:continue
 assert len(fc)==1
 fc=fc[0]
 if not all(x.interpolation=='CONSTANT' for x in fc.keyframe_points):continue
 key=act.as_pointer()
 if key not in mirror_actions:
  assert not any(x.data_path=='hide_viewport'for x in act.fcurves)
  original_key_data=[(float(x.co.x),float(x.co.y),x.interpolation)for x in fc.keyframe_points]
  rows=[(f,bool(v>.5))for f,v,_ in original_key_data]
  bulk_rows(o,'hide_viewport',rows,1,'CONSTANT')
  vfc=next(x for x in act.fcurves if x.data_path=='hide_viewport')
  assert [(float(x.co.x),float(x.co.y),x.interpolation)for x in vfc.keyframe_points]==original_key_data
  mirror_actions.add(key);mirrored_curves+=1
 # Shared action instances also have their present viewport flag
 # initialized before full scene link, using actual saved frame1 curve.
 vfc=next(x for x in act.fcurves if x.data_path=='hide_viewport')
 o.hide_viewport=bool(vfc.evaluate(1)>.5)
 o['exact_dormant_viewport_render_visibility_mirror']=True;mirror_objects+=1
# Original action-generated scalar data at the actual saved seedling
# frame. This is not retiming or deleting actors; it prevents default
# adult scale or adult cambium from being allocated before animation.
initial_curve_values=0;initial_shape_values=0;initial_object_values=0
for o in wood_objects:
 o.data.bevel_factor_end=actual_channel(o.data,'bevel_factor_end',1)
 o.data.bevel_depth=actual_channel(o.data,'bevel_depth',1);initial_curve_values+=2
for coll,o in pending_links:
 ad=o.animation_data
 if ad is not None and ad.action is not None:
  paths={fc.data_path for fc in ad.action.fcurves}
  if 'scale' in paths:
   o.scale=tuple(actual_channel(o,'scale',1,j)for j in range(3));initial_object_values+=3
  if 'hide_render' in paths:
   o.hide_render=bool(actual_channel(o,'hide_render',1)>.5);initial_object_values+=1
  if 'location' in paths:
   o.location=tuple(actual_channel(o,'location',1,j)for j in range(3));initial_object_values+=3
  if 'rotation_quaternion' in paths:
   o.rotation_quaternion=tuple(actual_channel(o,'rotation_quaternion',1,j)for j in range(4));initial_object_values+=4
  if 'delta_rotation_quaternion' in paths:
   o.delta_rotation_quaternion=tuple(actual_channel(o,'delta_rotation_quaternion',1,j)for j in range(4));initial_object_values+=4
 data=o.data
 if data is not None and getattr(data,'shape_keys',None) is not None:
  keys=data.shape_keys;adk=keys.animation_data
  if adk is not None and adk.action is not None:
   for block in keys.key_blocks[1:]:
    path='key_blocks["%s"].value'%block.name
    fc=next(x for x in adk.action.fcurves if x.data_path==path)
    block.value=float(fc.evaluate(1));initial_shape_values+=1
stage("actual_native_saved_frame1_source_values_initialized",actual_curve_scalars=initial_curve_values,actual_shape_key_values=initial_shape_values,actual_object_scalars=initial_object_values)
# Start the saved complete editable lifecycle at its actual seedling age.
# Set the source date while only the precise capture closure is linked;
# every original render frame, camera, actor, geometry and action is kept.
scene.frame_set(1)
bpy.context.view_layer.update()
assert len(scene.objects)==len(capture_ids)
# Only temporary source capture references, not final authored objects,
# can be released here. No host-global cache/process manipulation.
del dg,pending
import gc
gc.collect()
for coll,o in pending_links:
 if o.as_pointer() in capture_ids:
  assert o.name in coll.objects
 else:
  assert o.name not in coll.objects
  coll.objects.link(o)
assert len(pending_links)==original_pending+len(fall_receipts)
assert len(scene.objects)==len(pending_links) and len({o.as_pointer()for _,o in pending_links})==len(pending_links)>1800
scene.camera=cam
stage("all_complete_final_objects_linked_without_full_update",objects=len(scene.objects),action_datablocks=len(bpy.data.actions),actual_viewport_mirrored_objects=mirror_objects,actual_viewport_mirrored_action_curves=mirrored_curves)
scene.render.filepath="//frames/"
name="Rhododendron-Arboreum-Grounded-Young-V268R3ap3.blend" if rho else "Camellia-Japonica-Grounded-Young-V268R3ap3.blend"
target=out/name
stage("begin_native_save")
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
stage("native_save_finished",bytes=target.stat().st_size)
proof.update(dict(actual_metric_source_cache_sha256=metric_cache.manifest_sha256,actual_author_release_dependency_subset_count=len(capture_ids),actual_release_same_original_actor_chains=capture_chains,actual_all_final_native_objects_count=len(pending_links),actual_native_scalar_author_checks=author_scalar_checks,actual_viewport_only_mirrored_objects=mirror_objects,actual_viewport_only_mirrored_actions=mirrored_curves,actual_initial_saved_lifecycle_frame=1,actual_initial_native_curve_scalars=initial_curve_values,actual_initial_native_shape_values=initial_shape_values,actual_initial_native_object_scalars=initial_object_values,blender_version=bpy.app.version_string,scene=scene.name,editable_axes=len(wood_objects),editable_organs=len(foliage_objects),pioneer_leaf_instances=len(pioneer_objects),open_flower_instances=len(flower_objects),bud_instances=len(bud_objects),fruit_instances=len(fruit_objects),total_objects=len(scene.objects),complete_frames="Odd-source f1..719 at 16 fps; not yet rendered",source_sha256={p.name:filehash(p) for p in sorted(HERE.glob("*.py"))},actual_f115_artist_portrait_fit=young_fit,connected_cambial_skin=skin.proof,root_contact_grid_nodes=len(grid)**2,root_surround_local_tufts=local_tufts,curved_local_grass_blades=curved_local_blades,grounded_litter_shells=len(litter.v)//130,new_shade_real_blades=len(shade_rows),new_shade_real_tufts=len({r[0] for r in shade_rows}),actual_original_member_fall_receipts=fall_receipts,actual_adult_turnover_actors=len(adult_turnover_objects),actual_local_old_leaf_units_per_renewal=(3 if rho else 2),actual_senescence_actions=len(senescence_templates),actual_capsule_maturity_actions=len(fruit_templates),actual_native_dehiscent_valves_per_donor=[int(x["actual_dehiscent_valves"])for x in FRUIT],actual_native_representative_seeds_per_donor=[int(x["representative_seed_count"])for x in FRUIT],v23_root_rib_source=True,v22_root_contact_and_bark_source=True,metric_wood_shape_frames=shape_frames(),native_cup_or_bell_morph_vertices=[int(x.get("true_morph_vertex_count",0)) for x in BLOOM],native_unfold_modifier_instances=sum(o.modifiers.get("Botanical petal unfold") is not None for o in flower_objects),native_bloom_actions=len(bloom_templates),file=name,size_bytes=target.stat().st_size,sha256=filehash(target),stored_axial_graph_text_proof=graph_text_proof,actual_terminal_spray_leaf_counts=foliage_leaf_counts,mature_leaf_blade_geometry_instances=sum(foliage_leaf_counts[x["variant"]] for x in sites if not x.get("interim") and not x.get("juvenile")),animation_templates=dict(wood=len(branch_templates),organ=len(scale_templates),wind=len(wind_templates),written_key_components=components_written,scene_objects=len(scene.objects)),scope="Complete native editable source, exact actual donor dependency closure capture and stored native scalar checks. Full evaluated native reopen and optics required before acceptance.",external_image_count=sum(1 for im in bpy.data.images if im.source=='FILE' and not im.packed_file)))
assert proof["external_image_count"]==0
(out/"native-source-receipt.json").write_text(json.dumps(proof,indent=2)+"\n")
print("SEALED_EDITABLE_NATIVE_SOURCE",json.dumps(proof))
