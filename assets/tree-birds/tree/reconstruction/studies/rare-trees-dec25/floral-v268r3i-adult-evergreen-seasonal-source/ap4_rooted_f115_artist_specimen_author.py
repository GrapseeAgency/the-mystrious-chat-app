"""AP distinct rooted f115 artist specimen of actual integrated source.
One actual native age only, not full editable lifecycle or final art.
Current raw welded mesh + every actual visible source leaf actor/owner,
AL/AM/AN/AO1 donors, real existing material and AA/Z2 full static floor.
No render. Run only in root-coordinated original native author guard."""
import bpy,math,random,json,sys,argparse,hashlib,struct,time
from pathlib import Path
from array import array
from mathutils import Vector,Euler,Quaternion,Matrix
p=argparse.ArgumentParser()
for k in ('engine','manifest','output','artist-contract'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--manifest-sha256',required=True);p.add_argument('--artist-contract-sha256',required=True);p.add_argument('--species',required=True,choices=('camellia-japonica',))
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not args.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(args.manifest)==args.manifest_sha256
assert sha(args.artist_contract)==args.artist_contract_sha256
artist_contract=json.loads(args.artist_contract.read_text());assert artist_contract['AP_engine_manifest_sha256']==args.manifest_sha256 and artist_contract['compact_source_sha256'][Path(__file__).name]==sha(Path(__file__))
pins=json.loads(args.manifest.read_text())['prepared_source_sha256'];assert set(pins)=={p.name for p in args.engine.glob('*.py')} and all(sha(args.engine/n)==v for n,v in pins.items())
sys.path.insert(0,str(args.engine));sys.path.insert(0,str(Path(__file__).parent))
from juvenile_collar_inset_candidate import topology,topology_proof,apply_points,apply_point_field,COLLARS
base_file=Path(__file__).parent/artist_contract['baseline_author_receipt_path'];assert sha(base_file)==artist_contract['baseline_author_receipt_sha256'];baseline=json.loads(base_file.read_text());assert args.species==baseline['species']=='camellia-japonica'
from juvenile_artist_camera import FRAME,RESOLUTION,portrait_fit,source_rows,site_pose,visible_core_points
from juvenile_emergence_surface import emergence_fields
from camellia_wood_surface import camellia_collar_fields
# Reuse the exact AP import/material and floor source slices, not older
# reconstructed material recipes; full engine digest was checked above.
source=(args.engine/'author.py').read_text()
exec(compile(source[source.index('from plant_graph import'):source.index('p=argparse.ArgumentParser(')],'<exact AP source imports>','exec'),globals())
cfg,axes,sites=graph(args.species);slug=args.species;rho=slug.startswith('rho');H=cfg['adult_height_m'];R=cfg['canopy_radius'];S=cfg['shoot_length'];rng=random.Random(cfg['seed']+503)
skin=Skin(cfg,axes,slug);old_points=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME]);inset_plan=topology(skin);inset_topology=topology_proof(inset_plan);points=apply_points(inset_plan,old_points,FRAME)
assert points[:len(old_points)]==old_points and inset_topology==artist_contract['inset_topology']
old_rawsha=hashlib.sha256(b''.join(struct.pack('<fff',*q)for q in old_points)).hexdigest();assert old_rawsha==baseline['actual_raw_wood_sha256']==artist_contract['original_raw_wood_sha256']
assert all(evaluated_scalar_rows(branch_rows(axis)[0],FRAME)==0 for axis in axes if axis.id not in skin.plans)
T0=time.monotonic()
def stage(name,**metrics):print('ARTIST_STAGE '+json.dumps(dict(stage=name,elapsed_seconds=round(time.monotonic()-T0,3),**metrics)),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
scene.name=cfg['taxon']+' | AP4 rooted f115 artist specimen (not lifecycle master)'
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.;scene.frame_start=scene.frame_end=FRAME;scene.render.fps=32
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.cycles.max_bounces=6;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3;scene.cycles.transparent_max_bounces=4
scene.render.resolution_x,scene.render.resolution_y=RESOLUTION;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.render.threads_mode='FIXED';scene.render.threads=2;scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except Exception:pass
def collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
wood=collection('01 exact current raw cambial wood');leafc=collection('02 exact visible source organs');environment=collection('03 exact source rooted floor');cameras=collection('04 comparable art optics');lighting=collection('05 exact source lighting')
def obj(name,data,coll,location=(0,0,0)):
 o=bpy.data.objects.new(name,data);o.location=location;coll.objects.link(o);return o
exec(compile(source[source.index('def color('):source.index('# Fresh scene only')],'<exact AP color>','exec'),globals())
exec(compile(source[source.index('materials=[];M={}'):source.index('scale_templates={};')],'<exact AP materials>','exec'),globals())
# Actual raw welded mesh at original native source frame f115.
me=bpy.data.meshes.new('Exact AP f115 welded cambial source');me.from_pydata(points,[],inset_plan['faces']);me.update()
me.materials.append(materials[M['rho_bark'if rho else 'cam_bark']]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
def float_attr(name,values):
 at=me.attributes.new(name,'FLOAT','POINT');at.data.foreach_set('value',apply_point_field(inset_plan,values,'FLOAT'))
def vec_attr(name,values):
 at=me.attributes.new(name,'FLOAT_VECTOR','POINT');at.data.foreach_set('vector',[x for q in apply_point_field(inset_plan,values,'FLOAT_VECTOR') for x in q])
at=me.attributes.new('source_axis_id','INT','POINT');at.data.foreach_set('value',apply_point_field(inset_plan,[i for i,k,j in skin.descriptors],'SOURCE_AXIS_ID'))
from plant_graph import reach_frame
float_attr('living_tissue_birth',[float(reach_frame(skin.axes[i],skin.plans[i]['us'][k]))for i,k,j in skin.descriptors])
if not rho:
 c,t,counts=camellia_collar_fields(skin);float_attr('cam_collar_tissue',c);vec_attr('cam_bark_axis_tangent',t)
w,born,distal,metrics=emergence_fields(skin)
for n,v in (('juvenile_emerging_collar',w),('juvenile_branch_birth',born),('juvenile_distal_tissue',distal)):float_attr(n,v)
for k,v in metrics.items():me[k]=v
me.update()
def mesh_sha(me):
 ar=array('f',[0.]*(len(me.vertices)*3));me.vertices.foreach_get('co',ar)
 return hashlib.sha256(ar.tobytes()).hexdigest()
def faces_sha(me):return hashlib.sha256(json.dumps([tuple(f.vertices)for f in me.polygons],separators=(',',':')).encode()).hexdigest()
rawsha=hashlib.sha256(b''.join(struct.pack('<fff',*q)for q in points)).hexdigest()
fsha=hashlib.sha256(json.dumps(inset_plan['faces'],separators=(',',':')).encode()).hexdigest()
assert mesh_sha(me)==rawsha==artist_contract['inset_raw_wood_sha256'] and faces_sha(me)==fsha==artist_contract['inset_raw_faces_sha256']
core=obj('Exact f115 connected living cambial source',me,wood)
sub=core.modifiers.new('Continuous bark and collar surface refinement','SUBSURF');sub.subdivision_type='CATMULL_CLARK';sub.levels=1;sub.render_levels=1;sub.show_only_control_edges=False
core['actual_source_frame']=FRAME;core['actual_source_raw_sha256']=rawsha;core['actual_original_source_wood_sha256']=old_rawsha;core['actual_inset_collars']=json.dumps(list(COLLARS[slug]));core['actual_original_wood_vertex_count']=len(old_points)
stage('actual_root_wood_ready',vertices=len(me.vertices),faces=len(me.polygons))
# Original actor site, exact mount, wind quaternion and scale. Use current
# AP AL curved sprays/AM blades/AN upper flex/AO1 selected juvenile foliage.
donors={};active=[];plant_objects=[];group,socket=make_native_tissue_senescence(bpy)
upper_map=JUVENILE_ARRANGEMENT.get(slug,{});fol_map=JUVENILE_FOLIAGE_SPACING.get(slug,{})
for i,s in enumerate(sites):
 k,rows,w,hidden=source_rows(s)
 if hidden:continue
 assert w>.00001 and s['axis'] in skin.plans and not s['flower']
 v=s['variant'];specific=i if i in upper_map or i in fol_map else None;key=(k,v,specific)
 if key not in donors:
  g=juvenile_upper_leaf_geo(rho,cfg,v,M)if k=='upper'else pioneer_geo(rho,cfg,v,M)if k=='pioneer'else adult_annual_foliage_geo(rho,cfg,v,M)[0]
  if i in upper_map:
   v0,pitch,roll=upper_map[i];assert k=='upper' and v0==v;flex_upper_blade(g,pitch,roll)
  if i in fol_map:
   assert k=='foliage' and s['juvenile'] and not seasonal_renewal_site(s,rho)
   for member,pitch,roll in fol_map[i]:flex_foliage_member(g,rho,member,pitch,roll)
  roll=s['real_leaf_azimuth']if k=='upper'else (rho_crown_roll(s,rho_cluster_signature(g))if rho else camellia_crown_roll(s,cluster_signature(g)))if k=='foliage'else 0.
  donors[key]=(g.mesh(bpy,'Actual AP source %s'%str(key),materials),roll)
 mesh,roll=donors[key]
 if k=='upper':roll=s['real_leaf_azimuth']
 elif k=='pioneer':roll=0.
 # Foliage roll may vary by exact site despite shared native donor; use
 # original unmodified source signature per site, not first shared roll.
 if k=='foliage' and not s.get('juvenile')and not s.get('interim'):
  g=adult_annual_foliage_geo(rho,cfg,v,M)[0];roll=rho_crown_roll(s,rho_cluster_signature(g))if rho else camellia_crown_roll(s,cluster_signature(g))
 off=dict(tracks[i])[FRAME]if i in tracks else (0.,0.,0.);loc=V(s['point'])+V(off)
 root=obj('Exact source owner %04d'%i,None,leafc,loc);root.rotation_mode='QUATERNION';root.rotation_quaternion=V((0,0,1)).rotation_difference(V(s['tangent']).normalized())
 q=[(f,tuple(Euler(x,'XYZ').to_quaternion()))for f,x in wind_samples(wind_bin(s['phase']))];root.delta_rotation_quaternion=tuple(evaluated_scalar_rows([(f,x[j])for f,x in q],FRAME)for j in range(4))
 o=obj('Exact visible source %s %04d'%(k,i),mesh,leafc);o.parent=root;o.location=(0,0,0);o.rotation_euler=(0,0,roll);o.scale=(w,)*3
 if not rho:set_camellia_leaf_state(o,rows)
 seasonal=k=='foliage'and seasonal_renewal_site(s,rho)
 if seasonal:
  assert evaluated_scalar_rows(foliage_turnover_rows(s,rho),FRAME)==0.
  assert next(v for f,v in reversed(visibility_rows(scale_rows(renewal_rows(s,rho))))if f<=FRAME)
  mod=o.modifiers.new('Actual native tissue senescence','NODES');mod.node_group=group;mod[socket]=0.
 o['source_site_id']=i;o['source_variant']=v;root['source_site_id']=i;root['source_parent_axis_id']=s['axis']
 plant_objects.append(o);active.append(dict(site=i,axis=s['axis'],kind=k,variant=v,scale=w,location=tuple(loc),roll=roll,mesh_sha256=mesh_sha(mesh),faces_sha256=faces_sha(mesh),source_flex=bool(specific is not None)))
assert len(active)==55 and sum(x['kind']=='upper'for x in active)==41
assert json.loads(json.dumps(active))==baseline['actual_visible_source_actors']
stage('actual_juvenile_actors_ready',sites=len(active),prototypes=len(donors))
# Exact same RNG draw order as AP full source for seed, meristem and floor.
q,tan=along(axes[0].points,.0125);g=Geo();S0=.026
tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho']if rho else M['twig_cam'],7)
for k in range(3):leaf(g,rho,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012 if rho else .022,.006,.05+.10*k,rng,M,True)
seed=obj('Exact source initial juvenile true leaves',g.mesh(bpy,'Exact source seed leaves',materials),leafc,q);seed.rotation_mode='QUATERNION';seed.rotation_quaternion=V((0,0,1)).rotation_difference(V(tan).normalized())
rows=scale_rows([(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)]);seed.scale=(evaluated_scalar_rows(rows,FRAME),)*3
if not rho:set_camellia_leaf_state(seed,rows)
mer=Geo();ellipsoid(mer,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
for k in range(3):leaf(mer,rho,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045 if rho else .007,.002,rng.uniform(.8,1.1),rng,M,True)
q,tan=along(axes[0].points,length_fraction(axes[0],FRAME));meristem=obj('Exact source advancing apical vegetative bud',mer.mesh(bpy,'Exact source meristem',materials),leafc,q);meristem.rotation_mode='QUATERNION';meristem.rotation_quaternion=V((0,0,1)).rotation_difference(V(tan).normalized())
rows=scale_rows([(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)]);meristem.scale=(evaluated_scalar_rows(rows,FRAME),)*3
if not rho:meristem['cam_leaf_permanent_young']=True;set_camellia_leaf_state(meristem,rows)
plant_objects.extend((seed,meristem))
# Exact current full static environment source; no artificial sample plane.
exec(compile(source[source.index('terrain_model=RootTerrain(cfg,axes)'):source.index('# The representative adult old leaves and petals/corollas detach from')],'<exact AP rooted floor>','exec'),globals())
# Separate comparable young lens fitted to actual current visible raw plant
# bounds. Actual evaluated donor owner matrices from native, not fake proxy.
scene.frame_set(FRAME);bpy.context.view_layer.update()
fitpoints=visible_core_points(old_points,mesh_grade)
for o in plant_objects:fitpoints.extend(o.matrix_world@v.co for v in o.data.vertices)
computed_fit=portrait_fit(fitpoints);assert json.loads(json.dumps(computed_fit))==baseline['actual_f115_artist_portrait_fit'];fit=baseline['actual_f115_artist_portrait_fit'];d=bpy.data.cameras.new('AP comparable rooted young 43mm f115');cam=obj('Whole grounded young source | comparable AP f115 portrait',d,cameras,fit['location'])
d.lens=fit['lens_mm'];d.sensor_fit='VERTICAL';d.sensor_height=fit['sensor_height_mm'];d.clip_start=.008;d.clip_end=H*14;d.dof.use_dof=False
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
aim(cam,fit['target']);scene.camera=cam
cam['actual_f115_comparable_portrait_fit']=json.dumps(fit,sort_keys=True)
# Same AP light setup, retained real-scale field.
exec(compile(source[source.index('# Daylight, restrained soft shadow.'):source.index('markers=[(1,')],'<exact AP daylight>','exec'),globals())
scene['not_whole_tree_master']=True;scene['not_animated_lifecycle']=True;scene['actual_source_frame']=FRAME;scene['actual_visible_source_sites']=len(active);scene['actual_raw_wood_sha256']=rawsha;scene['source_manifest_sha256']=args.manifest_sha256;scene['artist_source_contract_sha256']=args.artist_contract_sha256
scene['source_residual_scope']='Seven source-proven Camellia collars only; old wood/organ clocks preserved. Original Cam leaf inter-site residual 186; not full lifecycle or final art.'
scene['actual_ap3_absolute_lens_retained']=True;scene['actual_ap3_baseline_receipt_sha256']=artist_contract['baseline_author_receipt_sha256']
assert all(im.source!='FILE'or im.packed_file for im in bpy.data.images)
scene.frame_set(FRAME);bpy.context.view_layer.update()
args.output.mkdir(parents=True,exist_ok=False);target=args.output/(slug+'-AP4-rooted-f115-artist-specimen.blend')
stage('begin_native_save',objects=len(scene.objects));bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
receipt={'species':slug,'source_frame':FRAME,'not_whole_tree_master':True,'not_animated_lifecycle':True,'scope':'actual rooted f115 AP4 Camellia specimen with seven inset collars; original AP3 actor/lens/soil preserved; native author only','original_raw_wood_sha256':old_rawsha,'inset_topology':inset_topology,'inset_collars':list(COLLARS[slug]),'baseline_author_receipt_sha256':artist_contract['baseline_author_receipt_sha256'], 'source_manifest_sha256':args.manifest_sha256,'artist_source_contract_sha256':args.artist_contract_sha256,'source_sha256':pins,'actual_raw_wood_sha256':rawsha,'actual_raw_faces_sha256':fsha,'actual_visible_source_site_count':len(active),'actual_upper_count':sum(x['kind']=='upper'for x in active),'actual_visible_source_actors':active,'actual_prototype_count':len(donors),'actual_native_objects':len(scene.objects),'actual_static_floor_grass_blades':len(shade_rows),'actual_static_moss_cushions':len(moss_rows),'actual_static_forest_litter_shells':len(litter.v)//130,'actual_f115_artist_portrait_fit':fit,'sha256':sha(target),'size_bytes':target.stat().st_size,'file':target.name}
assert receipt['actual_native_objects']==baseline['actual_native_objects'] and receipt['actual_static_floor_grass_blades']==baseline['actual_static_floor_grass_blades'] and receipt['actual_static_moss_cushions']==baseline['actual_static_moss_cushions'] and receipt['actual_static_forest_litter_shells']==baseline['actual_static_forest_litter_shells']
(args.output/'artist-specimen-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('SEALED_EDITABLE_NATIVE_SOURCE',json.dumps(receipt),flush=True)
