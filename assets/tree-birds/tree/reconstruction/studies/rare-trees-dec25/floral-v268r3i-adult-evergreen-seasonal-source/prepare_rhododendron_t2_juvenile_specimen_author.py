"""Prepare separate static exact T2 f115 native specimen author. No execution."""
import argparse,pathlib,hashlib
p=argparse.ArgumentParser();p.add_argument('engine',type=pathlib.Path);p.add_argument('plan',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists()
src=(a.engine/'author.py').read_text();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={p.name:sha(p) for p in sorted(a.engine.glob('*.py'))};assert len(pins)==16
color=src[src.index('def color(h):'):src.index('# Fresh scene only;')]
materials=src[src.index('materials=[];M={}'):src.index('stage("materials_ready"')]
prefix='''"""Distinct T2 f115 native botanical specimen, not full tree or lifecycle.
Exact actual source raw wood+leaves; no terrain, no future dates, no render.
Run only under separately authorized native guard; never overwrite."""
import bpy,math,random,json,sys,argparse,hashlib,struct
from pathlib import Path
from array import array
from mathutils import Vector,Euler,Quaternion
p=argparse.ArgumentParser();p.add_argument('--engine',required=True,type=Path);p.add_argument('--plan',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not a.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pins=%r
assert all(sha(a.engine/n)==v for n,v in pins.items()) and sha(a.plan)==%r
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
'''%(pins,sha(a.plan))
suffix='''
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
(a.output/'specimen_receipt.json').write_text(json.dumps({'source_only_specimen':False,'not_whole_tree_master':True,'not_animated_lifecycle':True,'source_frame':FRAME,'exact_source_site_ids':[r['site']for r in z['active']],'actual_raw_wood_sha256':z['vertex_float32_sha256'],'actual_raw_wood_faces_sha256':z['faces_sha256'],'actual_native_objects':len(scene.objects),'native_file_sha256':sha(target)},sort_keys=True,indent=2)+'\\n')
'''
out=prefix+color+materials+suffix;compile(out,str(a.output),'exec');a.output.write_text(out)
