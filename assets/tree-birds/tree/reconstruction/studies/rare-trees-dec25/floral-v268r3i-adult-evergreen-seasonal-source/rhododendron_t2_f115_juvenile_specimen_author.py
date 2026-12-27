"""Distinct T2 f115 native botanical specimen, not full tree or lifecycle.
Exact actual source raw wood+leaves; no terrain, no future dates, no render.
Run only under separately authorized native guard; never overwrite."""
import bpy,math,random,json,sys,argparse,hashlib,struct
from pathlib import Path
from array import array
from mathutils import Vector,Euler,Quaternion
p=argparse.ArgumentParser();p.add_argument('--engine',required=True,type=Path);p.add_argument('--plan',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not a.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pins={'animation_plan.py': 'fc286cef68ade8728156a4d23569d6ec23b43d9ecb20d93f6b25d7508444e1c7', 'author.py': 'dd7f95de2fd2e3940487e9d7eba263a81f8672e3966edca3f95f01a6d7058ec1', 'bark_refinement.py': '4a61bcdecfade2b094d6121974581b73b49b037dfd218cf9ba813e01e67a1ac5', 'graph_text_codec.py': 'b9d15c3f33d4b5e5794023c1b51928971722b50e47f4ad6207431681f3e7c641', 'legacy_plant_graph.py': '2d300beca75c3ebbffc29b8ed2fb0c132fe28f17ec5ac581ce801db62147a406', 'native_anatomy.py': '41464b04b058a11d8f2c0663a1ec1d8f34163881da3b7a2813b9b65ac8ab1a80', 'native_metric_source_cache.py': '5774e76cfefe0239ef2a7f55e633a9e35b6d962914255739f18e8c2b7be5671d', 'organs.py': '20d4d63339441e24d72eb79f0438e16d7c4fef6f27c49c3d675213cb26e743f3', 'physical_bark_flakes.py': '2fbfe1b636cbc22354f9ce2b678aca98178649a70d0c14c2784801080e1f5517', 'plant_graph.py': '58d6ca0a49842916c7cec78d2389edd64375ce29ff664c54fd6b776fe0614686', 'prior_plant_graph.py': '820dec2fde34c8165bfdd5aac2d513ff3c9ba6934748bdd6b95dd693fa9e6fb8', 'root_refinement.py': '17ad7b95a7eebeb0ecc6fb231287a208777d96d3a1200523b27abb7eb57d976f', 'seasonal_tip_renewal.py': '6806a4e247b98f3d0219def9aad6e83cb927721ec2ead651027f164923c17ffb', 'surface_floor.py': '98dd5e07f431ba2f7357839c8a01618757fa52fd90f198f38cc41a611f39a3bd', 'vascular_skin.py': '42334478690845a255257e9b7a308e5daaa2888b897ce9e4a578b41f28d964a0', 'vascular_skin_final.py': '3ef18c09a4ca868dea7a85df2baeadb7446fccf97e11886f276168311979cc4f'}
assert all(sha(a.engine/n)==v for n,v in pins.items()) and sha(a.plan)=='78220f42c339313eeb0db4dc55c1b175018c3d5329c6066bd1b6c7147db39084'
sys.path.insert(0,str(a.engine))
import importlib.util
sp=importlib.util.spec_from_file_location('specimen_plan',a.plan);plan=importlib.util.module_from_spec(sp);sp.loader.exec_module(plan)
from organs import Geo,tube,leaf,ellipsoid,pioneer_geo,juvenile_upper_leaf_geo,adult_annual_foliage_geo
from plant_graph import along
from animation_plan import scale_rows,evaluated_scalar_rows
from native_anatomy import make_native_tissue_senescence
from bark_refinement import refine_bark
z=plan.build_plan();cfg=z['cfg'];axes=z['axes'];skin=z['skin'];FRAME=plan.FRAME;rho=True;slug=plan.SLUG;TAU=2*math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.name='Rhododendron arboreum | exact T2 f115 juvenile botanical specimen (not master)'
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.threads_mode='FIXED';scene.render.threads=2
scene.view_settings.view_transform='AgX'
scene.world=bpy.data.worlds.new('Neutral specimen shade');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.08,.10,.075,1.)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.40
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

def link(name,data,location=(0,0,0)):
 o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=location;return o
# The complete original connected raw wood mesh at the actual native f115
# source key, including all dormant topology; one original subdivision.
me=bpy.data.meshes.new('Exact source f115 connected cambial wood');me.from_pydata(z['points'],[],skin.faces);me.update()
me.materials.append(materials[M['rho_bark']]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
attr=me.attributes.new('source_axis_id','INT','POINT');attr.data.foreach_set('value',[i for i,k,j in skin.descriptors])
attr=me.attributes.new('living_tissue_birth','FLOAT','POINT');attr.data.foreach_set('value',z['birth'])
co=array('f',[0.]*(len(me.vertices)*3));me.vertices.foreach_get('co',co)
assert hashlib.sha256(co.tobytes()).hexdigest()==z['vertex_float32_sha256']
assert hashlib.sha256(json.dumps([tuple(f.vertices)for f in me.polygons],separators=(',',':')).encode()).hexdigest()==z['faces_sha256']
core=link('Exact f115 connected living cambial source',me)
sub=core.modifiers.new('Continuous bark and collar surface refinement','SUBSURF');sub.subdivision_type='CATMULL_CLARK';sub.levels=1;sub.render_levels=1;sub.show_only_control_edges=False
core['actual_source_frame']=FRAME;core['exact_source_input_vertices']=len(me.vertices);core['exact_source_input_faces']=len(me.polygons)
# Only actual visible native actor donors, all 54; no fake leaf clusters.
donors={};group,socket=make_native_tissue_senescence(bpy)
for row in z['active']:
 k=row['kind'];v=row['variant'];key=(k,v)
 if key not in donors:
  g=juvenile_upper_leaf_geo(True,cfg,v,M) if k=='upper' else pioneer_geo(True,cfg,v,M) if k=='pioneer' else adult_annual_foliage_geo(True,cfg,v,M)[0]
  donors[key]=g.mesh(bpy,'Actual source %s %d'%key,materials)
 root=link('Exact source owner %04d'%row['site'],None,row['location']);root.rotation_mode='QUATERNION'
 root.rotation_quaternion=Vector((0,0,1)).rotation_difference(Vector(row['tangent']).normalized())
 # Native quaternion component key interpolation, evaluated at the exact
 # source frame; Blender applies the same base and delta rotations.
 q=[(f,tuple(Euler(x,'XYZ').to_quaternion())) for f,x in row['wind_samples']]
 root.delta_rotation_quaternion=tuple(evaluated_scalar_rows([(f,x[j])for f,x in q],FRAME)for j in range(4))
 o=link('Exact visible source %s %04d'%(k,row['site']),donors[key]);o.parent=root;o.rotation_euler=(0,0,row['azimuth']);o.scale=(row['scale'],)*3
 root['source_site_id']=row['site'];root['source_parent_axis_id']=row['axis'];o['source_variant']=v;o['source_site_id']=row['site']
 if row['seasonal_zero']:
  mod=o.modifiers.new('Actual native tissue senescence','NODES');mod.node_group=group;mod[socket]=0.
# Exact source initial juvenile leaf donor and apical vegetative meristem.
rng=random.Random(cfg['seed']+503);q,tan=along(axes[0].points,.0125);g=Geo();S0=.026
tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho'],7)
for k in range(3):leaf(g,True,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012,.006,.05+.10*k,rng,M,True)
seed=link('Exact source initial juvenile true leaves',g.mesh(bpy,'Exact original seed leaves',materials),q)
seed.rotation_mode='QUATERNION';seed.rotation_quaternion=Vector((0,0,1)).rotation_difference(Vector(tan).normalized())
w=evaluated_scalar_rows(scale_rows([(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)]),FRAME);seed.scale=(w,)*3
mer=Geo();ellipsoid(mer,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
for k in range(3):leaf(mer,True,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045,.002,rng.uniform(.8,1.1),rng,M,True)
tip=z['leader_tip'];merob=link('Exact source advancing apical vegetative bud',mer.mesh(bpy,'Exact source meristem',materials),tip)
merob.rotation_mode='QUATERNION';merob.rotation_quaternion=Vector((0,0,1)).rotation_difference(Vector(z['leader_tangent']).normalized())
w=evaluated_scalar_rows(scale_rows([(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)]),FRAME);merob.scale=(w,)*3
# Each camera is a separate art-study lens. Full rooted tree, soil, ecology,
# seasonal motion, render acceptance and editable full skeleton are excluded.
H=tip[2]
def camera(name,pos,target,scale):
 d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale;d.clip_start=.001;d.clip_end=20
 o=link(name,d,pos);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
scene.camera=camera('Juvenile upper living leader and leaf flush',(2.1,-2.5,H*.83),(tip[0],tip[1],H*.72),1.00)
camera('Whole young source silhouette without soil',(2.3,-3.1,H*.7),(tip[0]*.5,tip[1]*.5,H*.50),H*1.12)
# Select an actual recovery branch with the greatest active-leaf census.
from collections import Counter
counts=Counter(row['axis']for row in z['active']if row['axis']!=0)
branch_id=min(counts,key=lambda i:(-counts[i],i));branch=[row for row in z['active']if row['axis']==branch_id]
target=tuple(sum(row['location'][j]for row in branch)/len(branch)for j in range(3))
camera('Real lower branch collar and photosynthetic leaves',(target[0]+1.6,target[1]-2.0,target[2]+.55),target,.70)
def area(name,pos,target,energy,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size
 o=link(name,d,pos);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Soft specimen daylight',(1.8,-2.2,H+1.5),(0,0,H*.70),110,2.0)
area('Diffuse specimen fill',(-1.4,.7,H+.7),(0,0,H*.62),42,1.8)
scene.frame_start=scene.frame_end=FRAME;scene.frame_set(FRAME)
scene['not_whole_tree_master']=True;scene['not_animated_lifecycle']=True;scene['not_rooted_habitat']=True
scene['actual_source_frame']=FRAME;scene['exact_visible_source_site_count']=len(z['active']);scene['exact_individual_upper_leaf_count']=sum(q['kind']=='upper'for q in z['active'])
scene['actual_raw_wood_sha256']=z['vertex_float32_sha256']
assert len(scene.objects)==116
a.output.mkdir(parents=True,exist_ok=False);target=a.output/'rhododendron-t2-f115-juvenile-botanical-specimen.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
(a.output/'specimen_receipt.json').write_text(json.dumps({'source_only_specimen':False,'not_whole_tree_master':True,'not_animated_lifecycle':True,'source_frame':FRAME,'exact_source_site_ids':[r['site']for r in z['active']],'actual_raw_wood_sha256':z['vertex_float32_sha256'],'actual_raw_wood_faces_sha256':z['faces_sha256'],'actual_native_objects':len(scene.objects),'native_file_sha256':sha(target)},sort_keys=True,indent=2)+'\n')
