"""Prepare only a distinct botanical macro author. Does not invoke Blender.
It is a two-organ source donor inspection, not a whole tree/lifecycle/master."""
import argparse,pathlib,hashlib
p=argparse.ArgumentParser();p.add_argument('engine',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
assert not a.output.exists()
src=(a.engine/'author.py').read_text();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
color=src[src.index('def color(h):'):src.index('# Fresh scene only;')]
materials=src[src.index('materials=[];M={}'):src.index('stage("materials_ready"')]
prefix='''"""Standalone exact Camellia donor specimen macro; not tree master, not lifecycle.
Run only under a separately authorized existing native guard. Author only;
no render, no upload, no overwrite. Input source module hashes pinned."""
import bpy,math,sys,hashlib,argparse,json
from pathlib import Path
from mathutils import Vector,Euler
p=argparse.ArgumentParser();p.add_argument('--engine',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not a.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.engine/'organs.py')==%r and sha(a.engine/'author.py')==%r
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
'''%(sha(a.engine/'organs.py'),sha(a.engine/'author.py'))
suffix='''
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
(a.output/'specimen_receipt.json').write_text(json.dumps({'not_whole_tree_master':True,'source_site_id':site_id,'variant':variant,'source_foliage_vertices':len(fol.v),'source_bud_vertices':len(bud.v),'actual_bud_perules':len(bud.cam_bud_scale_groups),'native_file_sha256':sha(target)},sort_keys=True,indent=2)+'\\n')
'''
out=prefix+color+materials+suffix;compile(out,str(a.output),'exec');a.output.write_text(out)
