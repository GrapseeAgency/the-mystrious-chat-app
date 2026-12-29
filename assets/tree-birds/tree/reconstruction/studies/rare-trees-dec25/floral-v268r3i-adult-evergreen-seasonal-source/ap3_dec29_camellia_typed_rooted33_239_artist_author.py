"""Root-coordinated native static f188 Cam source diagnostic (not whole
canopy / lifecycle master). Exact original AP material and habitat
source, 33/239 qualified actor adapter; no render; unique output."""
import bpy,math,random,json,sys,argparse,hashlib,time
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
p=argparse.ArgumentParser()
for n in ('engine','manifest','source-contract','pack-dir','output'):p.add_argument('--'+n,type=Path,required=True)
for n in ('manifest-sha256','source-contract-sha256'):p.add_argument('--'+n,required=True)
native_cli=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not native_cli.output.exists()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(native_cli.manifest)==native_cli.manifest_sha256 and sha(native_cli.source_contract)==native_cli.source_contract_sha256
C=json.load(open(native_cli.source_contract));assert C['engine_manifest_sha256']==native_cli.manifest_sha256 and C['ordinary_files'][Path(__file__).name]==sha(__file__)
D=Path(__file__).resolve().parent
for n,h in C['ordinary_files'].items():assert sha(D/n)==h,n
pins=json.load(open(native_cli.manifest))['prepared_source_sha256'];assert set(pins)=={p.name for p in native_cli.engine.glob('*.py')}and all(sha(native_cli.engine/n)==h for n,h in pins.items())
sys.path.insert(0,str(native_cli.engine));sys.path.insert(0,str(D));source_code=(native_cli.engine/'author.py').read_text()
exec(compile(source_code[source_code.index('from plant_graph import'):source_code.index('p=argparse.ArgumentParser(')],'<exact AP source imports>','exec'),globals())
from floral_ap3_camellia_rooted33_239_native_adapter_dec29 import build
from floral_ap3_camellia_immutable_graph_replay_dec29 import install as install_exact_graph_replay
exact_cache,exact_aliases=install_exact_graph_replay()
from floral_ap3_camellia_living_periderm_surface_dec28 import apply as apply_periderm
from juvenile_artist_camera import portrait_fit,visible_core_points,RESOLUTION
slug='camellia-japonica';rho=False;cfg,axes,sites=graph(slug);H=cfg['adult_height_m'];R=cfg['canopy_radius'];S=cfg['shoot_length'];rng=random.Random(cfg['seed']+503)
T0=time.monotonic()
def stage(name,**metrics):print('ARTIST_STAGE '+json.dumps(dict(stage=name,elapsed_seconds=round(time.monotonic()-T0,3),**metrics)),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.name=cfg['taxon']+' | exact rooted f188 33/239 diagnostic, incomplete canopy'
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.;scene.frame_start=scene.frame_end=188;scene.render.fps=32
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.cycles.max_bounces=6;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3;scene.cycles.transparent_max_bounces=4
scene.render.resolution_x,scene.render.resolution_y=RESOLUTION;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False;scene.render.threads_mode='FIXED';scene.render.threads=2;scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
def collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
def obj(name,data,coll,location=(0,0,0)):
 o=bpy.data.objects.new(name,data);o.location=location;coll.objects.link(o);return o
wood=collection('01 exact rooted material');leafc=collection('02 exact 239 qualified original actors');environment=collection('03 original AP habitat');cameras=collection('04 diagnostic camera');lighting=collection('05 original AP light')
exec(compile(source_code[source_code.index('def color('):source_code.index('# Fresh scene only')],'<exact AP color>','exec'),globals())
exec(compile(source_code[source_code.index('materials=[];M={}'):source_code.index('scale_templates={};')],'<exact AP material source>','exec'),globals())
apply_periderm(materials,M,color)
native=build(scene,bpy,materials,M,wood,leafc,native_cli.pack_dir);assert len(native['actual_native_donors'])==239;stage('qualified_rooted_33_239_ready')
# Original exact static habitat, no artificial replacement soil plane.
exec(compile(source_code[source_code.index('terrain_model=RootTerrain(cfg,axes)'):source_code.index('# The representative adult old leaves and petals/corollas detach from')],'<exact AP rooted habitat>','exec'),globals())
scene.frame_set(188);bpy.context.view_layer.update()
core=scene.objects['Exact f188 typed rooted cambial source'];pts=visible_core_points([tuple(v.co)for v in core.data.vertices],mesh_grade)
for o in leafc.objects:
 if o.type=='MESH':pts.extend(V(tuple(o.matrix_world@v.co))for v in o.data.vertices)
fit=portrait_fit(pts);camdata=bpy.data.cameras.new('Rooted f188 diagnostic lens 43mm');cam=obj('Exact visible 33/239 source portrait diagnostic',camdata,cameras,fit['location']);camdata.lens=fit['lens_mm'];camdata.sensor_fit='VERTICAL';camdata.sensor_height=fit['sensor_height_mm'];camdata.clip_start=.008;camdata.clip_end=H*14;camdata.dof.use_dof=False
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
aim(cam,fit['target']);scene.camera=cam;cam['actual_f188_typed_diagnostic_portrait_fit']=json.dumps(fit,sort_keys=True)
exec(compile(source_code[source_code.index('# Daylight, restrained soft shadow.'):source_code.index('markers=[(1,')],'<exact AP daylight>','exec'),globals())
scene['actual_rooted_typed_source_contract_sha256']=native_cli.source_contract_sha256;scene['actual_exact_source_manifest_sha256']=native_cli.manifest_sha256
scene['not_whole_tree_master']=True;scene['not_animated_lifecycle']=True;scene['actual_source_frame']=188
scene['actual_scope']='Diagnostic only: roots2/3, 33 original branch patches, 239 original foliage actors; remaining70 original visible actors (69 foliage plus 1 nonleaf) and whole native life held'
assert all(im.source!='FILE'or im.packed_file for im in bpy.data.images)
scene.frame_set(188);bpy.context.view_layer.update();native_cli.output.mkdir(parents=True,exist_ok=False);target=native_cli.output/'camellia-japonica-AP3-dec29-rooted33-239-f188-diagnostic.blend'
stage('native_save_begin',objects=len(scene.objects));bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
receipt=dict(scope='Root-coordinated exact f188 rooted 33/239 native diagnostic author; no whole master, no lifecycle or visual acceptance',species=slug,source_frame=188,not_whole_tree_master=True,not_animated_lifecycle=True,actual_branch_patches=33,actual_visible_foliage_actors=239,actual_remaining_original_visible_actors=70,actual_remaining_original_visible_foliage=69,actual_remaining_original_visible_nonleaf=1,source_manifest_sha256=native_cli.manifest_sha256,artist_source_contract_sha256=native_cli.source_contract_sha256,actual_native_source=native,actual_diagnostic_portrait_fit=fit,actual_native_objects=len(scene.objects),actual_static_floor_grass_blades=len(shade_rows),actual_static_moss_cushions=len(moss_rows),actual_static_forest_litter_shells=len(litter.v)//130,sha256=sha(target),size_bytes=target.stat().st_size,file=target.name)
(native_cli.output/'artist-specimen-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('SEALED_EDITABLE_NATIVE_SOURCE '+json.dumps(receipt),flush=True)
