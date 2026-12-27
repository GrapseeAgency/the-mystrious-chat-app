"""Independent read-only native reopen of the separate AP f115 rooted study.
No save or render. Compare exact source raw geometry, native actor transforms,
all visible donor arrays, and actual packed terrain data readback."""
import bpy,math,json,sys,argparse,hashlib,struct
from pathlib import Path
from array import array
from mathutils import Vector,Euler,Quaternion
p=argparse.ArgumentParser()
for k in ('engine','manifest','input','receipt','artist-contract'):p.add_argument('--'+k,type=Path,required=True)
for k in ('manifest-sha256','input-sha256','receipt-sha256','artist-contract-sha256'):p.add_argument('--'+k,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.manifest)==a.manifest_sha256 and sha(a.input)==a.input_sha256 and sha(a.receipt)==a.receipt_sha256 and sha(a.artist_contract)==a.artist_contract_sha256
artist_contract=json.loads(a.artist_contract.read_text());assert artist_contract['AP_engine_manifest_sha256']==a.manifest_sha256 and artist_contract['compact_source_sha256'][Path(__file__).name]==sha(Path(__file__))
pins=json.loads(a.manifest.read_text())['prepared_source_sha256'];assert set(pins)=={p.name for p in a.engine.glob('*.py')} and all(sha(a.engine/n)==v for n,v in pins.items())
ar=json.loads(a.receipt.read_text());assert ar['sha256']==a.input_sha256 and ar['source_manifest_sha256']==a.manifest_sha256 and ar['source_sha256']==pins and ar['artist_source_contract_sha256']==a.artist_contract_sha256
sys.path.insert(0,str(a.engine));sys.path.insert(0,str(Path(__file__).parent))
from juvenile_collar_inset_candidate import topology,topology_proof,apply_points,apply_point_field,COLLARS
from camellia_wood_surface import camellia_collar_fields
from plant_graph import reach_frame
base_file=Path(__file__).parent/artist_contract['baseline_author_receipt_path'];assert sha(base_file)==artist_contract['baseline_author_receipt_sha256'];baseline=json.loads(base_file.read_text());assert ar['species']==baseline['species']=='camellia-japonica' and ar['actual_visible_source_actors']==baseline['actual_visible_source_actors']
from plant_graph import graph,source_mounted_tracks
from vascular_skin_final import Skin
from juvenile_artist_camera import FRAME,RESOLUTION,source_rows
from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
from camellia_crown_orientation import cluster_signature,camellia_crown_roll
from rhododendron_crown_orientation import rho_cluster_signature,rho_crown_roll
from organs import juvenile_upper_leaf_geo,pioneer_geo,adult_annual_foliage_geo
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from camellia_grade_contact import cam_grade_samples
from rhododendron_grade_contact import rho_grade_samples
from juvenile_emergence_surface import emergence_fields
slug=ar['species'];rho=slug.startswith('rho');cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);old_raw=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME]);inset_plan=topology(skin);inset_topology=topology_proof(inset_plan);raw=apply_points(inset_plan,old_raw,FRAME);assert inset_topology==ar['inset_topology']==artist_contract['inset_topology'];assert raw[:len(old_raw)]==old_raw
bpy.ops.wm.open_mainfile(filepath=str(a.input));scene=bpy.context.scene
assert scene['not_whole_tree_master'] and scene['not_animated_lifecycle'] and scene.frame_current==FRAME and scene['source_manifest_sha256']==a.manifest_sha256 and scene['artist_source_contract_sha256']==a.artist_contract_sha256
assert len(scene.objects)==ar['actual_native_objects']
def mesh_sha(me):
 arr=array('f',[0.]*(len(me.vertices)*3));me.vertices.foreach_get('co',arr);return hashlib.sha256(arr.tobytes()).hexdigest()
def faces_sha(me):return hashlib.sha256(json.dumps([tuple(f.vertices)for f in me.polygons],separators=(',',':')).encode()).hexdigest()
def source_mesh_sha(g):return hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in g.v)).hexdigest()
def source_faces_sha(g):return hashlib.sha256(json.dumps(g.f,separators=(',',':')).encode()).hexdigest()
core=scene.objects['Exact f115 connected living cambial source'];rawsha=hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in raw)).hexdigest();faces=hashlib.sha256(json.dumps(inset_plan['faces'],separators=(',',':')).encode()).hexdigest()
assert mesh_sha(core.data)==rawsha==ar['actual_raw_wood_sha256']==artist_contract['inset_raw_wood_sha256'] and faces_sha(core.data)==faces==ar['actual_raw_faces_sha256']==artist_contract['inset_raw_faces_sha256']
a0=array('f',[0.]*(len(core.data.vertices)*3));core.data.vertices.foreach_get('co',a0);prefix=hashlib.sha256(a0[:len(old_raw)*3].tobytes()).hexdigest();assert prefix==baseline['actual_raw_wood_sha256']==ar['original_raw_wood_sha256']==artist_contract['original_raw_wood_sha256']
assert len(core.data.vertices)==inset_topology['vertices'] and len(core.data.polygons)==inset_topology['faces'] and json.loads(core['actual_inset_collars'])==ar['inset_collars']==list(COLLARS[slug])
assert core.modifiers['Continuous bark and collar surface refinement'].render_levels==1
weights,born,distal,metrics=emergence_fields(skin)
c,t,_=camellia_collar_fields(skin)
for name,values in (('juvenile_emerging_collar',weights),('juvenile_branch_birth',born),('juvenile_distal_tissue',distal),('living_tissue_birth',[float(reach_frame(axes[i],skin.plans[i]['us'][k])) for i,k,j in skin.descriptors]),('cam_collar_tissue',c)):
 values=apply_point_field(inset_plan,values,'FLOAT');at=core.data.attributes[name];arr=array('f',[0.]*len(values));at.data.foreach_get('value',arr);assert arr==array('f',values)
vec=apply_point_field(inset_plan,t,'FLOAT_VECTOR');arr=array('f',[0.]*(len(vec)*3));core.data.attributes['cam_bark_axis_tangent'].data.foreach_get('vector',arr);assert arr==array('f',[x for q in vec for x in q])
intfield=apply_point_field(inset_plan,[i for i,k,j in skin.descriptors],'SOURCE_AXIS_ID');arr=array('i',[0]*len(intfield));core.data.attributes['source_axis_id'].data.foreach_get('value',arr);assert arr==array('i',intfield)
# Native material order exactly current source author, stored mesh material
# slots act as source indices. Build actual source donor using native mathutils.
M={m.name:i for i,m in enumerate(core.data.materials)} # replace from actual donor full slot order
rr=ar['actual_visible_source_actors'];first=scene.objects['Exact visible source %s %04d'%(rr[0]['kind'],rr[0]['site'])]
M={m.name:i for i,m in enumerate(first.data.materials)}
upper=JUVENILE_ARRANGEMENT.get(slug,{});fol=JUVENILE_FOLIAGE_SPACING.get(slug,{})
expected=[];donors={};posemax=0.
for i,s in enumerate(sites):
 k,rows,w,hidden=source_rows(s)
 if hidden:continue
 expected.append(i);v=s['variant'];specific=i if i in upper or i in fol else None;key=(k,v,specific)
 if key not in donors:
  g=juvenile_upper_leaf_geo(rho,cfg,v,M)if k=='upper'else pioneer_geo(rho,cfg,v,M)if k=='pioneer'else adult_annual_foliage_geo(rho,cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for j,pitch,roll in fol[i]:flex_foliage_member(g,rho,j,pitch,roll)
  donors[key]=g
 g=donors[key];o=scene.objects['Exact visible source %s %04d'%(k,i)];root=scene.objects['Exact source owner %04d'%i]
 record=next(q for q in rr if q['site']==i)
 assert o.parent==root and o['source_site_id']==i and root['source_parent_axis_id']==s['axis'] and o['source_variant']==v
 assert mesh_sha(o.data)==source_mesh_sha(g)==record['mesh_sha256'] and faces_sha(o.data)==source_faces_sha(g)==record['faces_sha256']
 expectedroll=s['real_leaf_azimuth']if k=='upper'else (rho_crown_roll(s,rho_cluster_signature(g))if rho else camellia_crown_roll(s,cluster_signature(g)))if k=='foliage'else 0.
 assert abs(o.rotation_euler.z-expectedroll)<2e-6 and max(abs(x-w)for x in o.scale)<2e-6
 offset=dict(tracks[i])[FRAME]if i in tracks else (0.,0.,0.);loc=Vector(s['point'])+Vector(offset)
 posemax=max(posemax,(root.location-loc).length);assert (root.location-loc).length<2e-6
 q=Vector((0,0,1)).rotation_difference(Vector(s['tangent']).normalized());assert abs(abs(q.dot(root.rotation_quaternion.normalized()))-1)<2e-6
 samples=[(f,tuple(Euler(x,'XYZ').to_quaternion()))for f,x in wind_samples(wind_bin(s['phase']))]
 dq=Quaternion(tuple(evaluated_scalar_rows([(f,x[j])for f,x in samples],FRAME)for j in range(4))).normalized()
 assert abs(abs(dq.dot(root.delta_rotation_quaternion.normalized()))-1)<2e-6
assert expected==[x['site']for x in rr] and len(expected)==(54 if rho else 55)
# Actual packed grade data readback, no external file dependency.
terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
inner,rgba=(rho_grade_samples if rho else cam_grade_samples)(cfg,terrain,grade)
im=next(im for im in bpy.data.images if 'existing root grade' in im.name)
assert tuple(im.size)==(len(inner),len(inner)) and im.packed_file and im.colorspace_settings.name=='Non-Color'
pixels=array('f',[0.]*len(rgba));im.pixels.foreach_get(pixels)
grade_error=max(abs(pixels[i]-rgba[i])*.1 for i in range(len(rgba))if i%4 in (0,2));green_error=max(abs(pixels[i]-rgba[i])for i in range(1,len(rgba),4))
assert grade_error<=.00005 and green_error<=.0005
assert not [im for im in bpy.data.images if im.source=='FILE'and not im.packed_file]
cam=scene.camera;fit=json.loads(cam['actual_f115_comparable_portrait_fit']);assert fit==ar['actual_f115_artist_portrait_fit']==baseline['actual_f115_artist_portrait_fit'] and scene['actual_ap3_absolute_lens_retained']
assert cam.data.lens==43 and cam.data.sensor_height==24 and tuple((scene.render.resolution_x,scene.render.resolution_y))==RESOLUTION
assert (cam.location-Vector(fit['location'])).length<2e-6
assert sha(a.input)==a.input_sha256 and sha(a.receipt)==a.receipt_sha256
r={'species':slug,'source_frame':FRAME,'sha256':a.input_sha256,'source_manifest_sha256':a.manifest_sha256,'artist_source_contract_sha256':a.artist_contract_sha256,'actual_raw_wood_sha256':rawsha,'actual_raw_faces_sha256':faces,'original_raw_wood_sha256':prefix,'inset_topology':inset_topology,'inset_collars':list(COLLARS[slug]),'baseline_author_receipt_sha256':artist_contract['baseline_author_receipt_sha256'],'actual_source_site_ids':expected,'actual_native_objects':len(scene.objects),'actual_pose_max_error_m':posemax,'actual_root_grade_packed_readback_max_height_error_m':grade_error,'actual_root_grade_green_readback_max_error':green_error,'actual_f115_artist_portrait_fit':fit,'not_whole_tree_master':True,'not_animated_lifecycle':True,'native_optical_acceptance':False}
print('NATIVE_REOPEN_VERIFIED',json.dumps(r),flush=True)
