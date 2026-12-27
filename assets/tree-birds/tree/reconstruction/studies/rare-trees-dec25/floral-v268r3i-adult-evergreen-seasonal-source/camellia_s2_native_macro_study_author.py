"""Standalone exact Camellia donor specimen macro; not tree master, not lifecycle.
Run only under a separately authorized existing native guard. Author only;
no render, no upload, no overwrite. Input source module hashes pinned."""
import bpy,math,sys,hashlib,argparse,json
from pathlib import Path
from mathutils import Vector,Euler
p=argparse.ArgumentParser();p.add_argument('--engine',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not a.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.engine/'organs.py')=='b174994e61effbd3da134f8e31a319d1cdd6c00ce3b3bf294b14b0b64ab75986' and sha(a.engine/'author.py')=='f194ed00df6b4b9775b203e333f7f9992184f86433d3ceca2ef61e37a7757fd5'
sys.path.insert(0,str(a.engine))
from plant_graph import graph
from organs import foliage_geo,bud_geo
from bark_refinement import refine_bark
slug='camellia-japonica';rho=False;cfg,axes,sites=graph(slug);TAU=2*math.pi
# One actual archived source graph flower owner, anatomical local donor view.
site_id,s=next((i,q) for i,q in enumerate(sites) if q['flower'] and q['variant']==3)
variant=s['variant'];phase=s['phase']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.name='Camellia japonica | distinct anatomical macro (not full tree)'
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.threads_mode='FIXED';scene.render.threads=2
scene.view_settings.view_transform='AgX'
scene.world=bpy.data.worlds.new('Neutral botanical macro light');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.095,.105,.085,1.)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.38
def color(h):
 h=h.lstrip("#"); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1.,)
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

def link(name,g,location=(0,0,0)):
 o=bpy.data.objects.new(name,g.mesh(bpy,name,materials));scene.collection.objects.link(o);o.location=location;return o
fol,L=foliage_geo(False,cfg,variant,M);bud=bud_geo(False,cfg,variant,M)
folob=link('Exact mature local woody leafy spray',fol)
budob=link('Exact S2 imbricate resting flower bud',bud,(.002,0,L*.90))
budob.rotation_euler=(.20*math.sin(phase*TAU),.50*math.cos(phase*TAU),phase*TAU)
for o in (folob,budob):
 o['original_source_site_id']=site_id;o['original_source_variant']=variant
 o['local_anatomical_inspection_only']=True
scene['not_whole_tree_master']=True;scene['not_animated_lifecycle']=True
scene['source_site_id']=site_id;scene['source_organ_sha256']=sha(a.engine/'organs.py')
scene['source_foliage_blades']=fol.leaf_count;scene['source_bud_perules']=len(bud.cam_bud_scale_groups)
def camera(name,position,target,scale):
 d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale;d.clip_start=.001;d.clip_end=10
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=position
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
scene.camera=camera('Full donor anatomy',(.33,-.31,.24),(0,0,L*.58),.29)
camera('Physical free bud scale macro',(.10,-.10,L*.90+.045),(.002,0,L*.90+.010),.065)
camera('Alternate leaf under and edge view',(-.28,.24,.15),(0,0,L*.52),.27)
def area(name,position,energy,size,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=position
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Soft side daylight',(.18,-.28,.42),9,.20,(0,0,L*.60))
area('Pale diffuse botanical fill',(-.25,.10,.24),4,.24,(0,0,L*.55))
assert len(scene.objects)==7
a.output.mkdir(parents=True,exist_ok=False)
target=a.output/'camellia-s2-macro-anatomical-specimen.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
(a.output/'specimen_receipt.json').write_text(json.dumps({'not_whole_tree_master':True,'source_site_id':site_id,'variant':variant,'source_foliage_vertices':len(fol.v),'source_bud_vertices':len(bud.v),'actual_bud_perules':len(bud.cam_bud_scale_groups),'native_file_sha256':sha(target)},sort_keys=True,indent=2)+'\n')
