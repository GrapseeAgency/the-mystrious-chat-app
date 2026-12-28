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
sys.path.insert(0,str(a.engine));sys.path.insert(0,str(Path(__file__).resolve().parent))
from floral_ap3_juvenile_root_transition_dec28 import transition,topology
from floral_ap3_root_transition_native_attribute_adapter_dec28 import extend_numeric,extend_axis_id
from floral_ap3_rhodo_dec28_qualified_artist_candidate import compose_grade_and_tips,apply_existing_leaf,QUALIFIED_LEAVES
from floral_ap3_rhodo_terminal_v3_native_f115_source_dec28 import composition,expected as distal_expected,verify_actual_obj,FIT,MOVED,phash,fhash,TERMINAL_IDS,apply_terminal
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source as cogrowth_source
PROOF=Path(__file__).resolve().parent/'floral-ap3-rhodo-terminal-v3-native-composed-source-dec28-proof.json';PROOF_SHA='c0fd8e74b178c890ec99df1daf2a4dd9ef903cbca0c9bbf71c4342f5ae4a0f77'
def check_expected(expected):
 assert sha(PROOF)==PROOF_SHA
 d=json.loads(PROOF.read_text());by={x['name']:x for x in d['actual_compound_actor_geometry']}
 assert set(expected)==set(by) and len(expected)==20
 for n,x in expected.items():
  y=by[n];assert phash(x['points'])==y['raw_f32_hash'] and fhash(x['faces'])==y['faces_sha256'] and len(x['points'])==y['vertex_count'] and len(x['faces'])==y['face_count'],n

from plant_graph import graph,source_mounted_tracks,depth_fraction
from vascular_skin_final import Skin
from juvenile_artist_camera import FRAME,RESOLUTION,source_rows,visible_core_points,portrait_fit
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
slug=ar['species'];assert slug=='rhododendron-arboreum' and ar['composed_source_proof_sha256']==PROOF_SHA and ar['exact_previous_matched_camera_preserved'] and not ar['historical_native_recovery_claim']
rho=True;cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);base=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])
basal=cfg['base_radius']*depth_fraction(axes[0],FRAME)
changed,station_shift,meta=cogrowth_source(skin,base,FRAME)
candidate=transition(skin,changed,FRAME,basal);raw=candidate.points
assert sha(PROOF)==PROOF_SHA and topology(candidate)==json.loads(PROOF.read_text())['new_root_topology']

bpy.ops.wm.open_mainfile(filepath=str(a.input));scene=bpy.context.scene
assert scene['not_whole_tree_master'] and scene['not_animated_lifecycle'] and scene.frame_current==FRAME and scene['source_manifest_sha256']==a.manifest_sha256 and scene['artist_source_contract_sha256']==a.artist_contract_sha256
assert len(scene.objects)==ar['actual_native_objects']
def mesh_sha(me):
 arr=array('f',[0.]*(len(me.vertices)*3));me.vertices.foreach_get('co',arr);return hashlib.sha256(arr.tobytes()).hexdigest()
def faces_sha(me):return hashlib.sha256(json.dumps([tuple(f.vertices)for f in me.polygons],separators=(',',':')).encode()).hexdigest()
def source_mesh_sha(g):return hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in g.v)).hexdigest()
def source_faces_sha(g):return hashlib.sha256(json.dumps(g.f,separators=(',',':')).encode()).hexdigest()
core=scene.objects['Exact f115 connected living cambial source'];rawsha=hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in raw)).hexdigest();faces=hashlib.sha256(json.dumps(candidate.faces,separators=(',',':')).encode()).hexdigest()
assert mesh_sha(core.data)==rawsha==ar['actual_raw_wood_sha256']=='1cfd9197f0d29f6759a408cd713df9108db7559aebecbf6840eadee14238bd99' and faces_sha(core.data)==faces==ar['actual_raw_faces_sha256']=='6a22d11a42f32ecfc8b0d0eab00c2a223338dde5523056d495653d96aedf2315'
ids=extend_axis_id([i for i,k,j in skin.descriptors],candidate);arr=array('i',[0]*len(ids));core.data.attributes['source_axis_id'].data.foreach_get('value',arr);assert arr==array('i',ids)
assert core.modifiers['Continuous bark and collar surface refinement'].render_levels==1
weights,born,distal,metrics=emergence_fields(skin)
for name,values in (('juvenile_emerging_collar',weights),('juvenile_branch_birth',born),('juvenile_distal_tissue',distal)):
 values=extend_numeric(values,candidate);at=core.data.attributes[name];arr=array('f',[0.]*len(values));at.data.foreach_get('value',arr);assert arr==array('f',values)
# Native material order exactly current source author, stored mesh material
# slots act as source indices. Build actual source donor using native mathutils.
M={m.name:i for i,m in enumerate(core.data.materials)} # replace from actual donor full slot order
rr=ar['actual_visible_source_actors'];first=scene.objects['Exact visible source %s %04d'%(rr[0]['kind'],rr[0]['site'])]
M={m.name:i for i,m in enumerate(first.data.materials)}
upper=JUVENILE_ARRANGEMENT.get(slug,{});fol=JUVENILE_FOLIAGE_SPACING.get(slug,{})
expected=[];donors={};posemax=0.;baseline_coords={};baseline_actors=[]
for i,s in enumerate(sites):
 k,rows,w,hidden=source_rows(s)
 if hidden:continue
 expected.append(i);v=s['variant'];specific=i if i in upper or i in fol or i in QUALIFIED_LEAVES or i in TERMINAL_IDS else None;key=(k,v,specific)
 if key not in donors:
  g=juvenile_upper_leaf_geo(rho,cfg,v,M)if k=='upper'else pioneer_geo(rho,cfg,v,M)if k=='pioneer'else adult_annual_foliage_geo(rho,cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for j,pitch,roll in fol[i]:flex_foliage_member(g,rho,j,pitch,roll)
  if i in QUALIFIED_LEAVES:
   assert k=='upper' and i not in upper and i not in fol;baseline_coords[i]=list(g.v);apply_existing_leaf(g,i,v,FRAME)
  if i in TERMINAL_IDS:apply_terminal(g,i,s,w,FRAME)
  donors[key]=g
 g=donors[key];o=scene.objects['Exact visible source %s %04d'%(k,i)];root=scene.objects['Exact source owner %04d'%i]
 baseline_actors.append(o)
 record=next(q for q in rr if q['site']==i)
 assert o.parent==root and o['source_site_id']==i and root['source_parent_axis_id']==s['axis'] and o['source_variant']==v
 assert mesh_sha(o.data)==source_mesh_sha(g)==record['mesh_sha256'] and faces_sha(o.data)==source_faces_sha(g)==record['faces_sha256']
 expectedroll=s['real_leaf_azimuth']if k=='upper'else (rho_crown_roll(s,rho_cluster_signature(g))if rho else camellia_crown_roll(s,cluster_signature(g)))if k=='foliage'else 0.
 assert abs(o.rotation_euler.z-expectedroll)<2e-6 and max(abs(x-w)for x in o.scale)<2e-6
 offset=dict(tracks[i])[FRAME]if i in tracks else (0.,0.,0.);loc=Vector(s['point'])+Vector(offset)+Vector(station_shift(s['axis'],s['station']))
 posemax=max(posemax,(root.location-loc).length);assert (root.location-loc).length<2e-6
 q=Vector((0,0,1)).rotation_difference(Vector(s['tangent']).normalized());assert abs(abs(q.dot(root.rotation_quaternion.normalized()))-1)<2e-6
 samples=[(f,tuple(Euler(x,'XYZ').to_quaternion()))for f,x in wind_samples(wind_bin(s['phase']))]
 dq=Quaternion(tuple(evaluated_scalar_rows([(f,x[j])for f,x in samples],FRAME)for j in range(4))).normalized()
 assert abs(abs(dq.dot(root.delta_rotation_quaternion.normalized()))-1)<2e-6
assert expected==[x['site']for x in rr] and len(expected)==54
# Independent native source rebuild and exact independent source-double
# world comparison for actual changed actor geometry.
import organs as native_organs
root2,tip_data,_,cap_shift=composition(skin,base,FRAME,basal,native_organs,M);assert root2.points==raw and root2.faces==candidate.faces
expected_root,double_expected=distal_expected(a.engine,skin,base,tracks,sites,M,basal);assert expected_root.points==raw and expected_root.faces==candidate.faces
check_expected(double_expected)
scene.frame_set(FRAME);bpy.context.view_layer.update();extra=[]
for i,t in tip_data.items():
 o=scene.objects['Dec28 actual living terminal %d'%i]
 assert o['actual_source_tip_axis']==i and o.parent is None and o.location.length<2e-6 and all(abs(x-1)<2e-6 for x in o.scale)
 assert mesh_sha(o.data)==hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in t['points'])).hexdigest() and faces_sha(o.data)==hashlib.sha256(json.dumps(t['faces'],separators=(',',':')).encode()).hexdigest()
 assert [f.material_index for f in o.data.polygons]==t['material_indices']
 extra.append(verify_actual_obj(o,'tip-'+str(i),double_expected))
for i in sorted(MOVED|set(QUALIFIED_LEAVES)|TERMINAL_IDS):
 k=next(r['kind']for r in rr if r['site']==i)
 extra.append(verify_actual_obj(scene.objects['Exact visible source %s %04d'%(k,i)],'leaf-'+str(i),double_expected))
extra.append(verify_actual_obj(scene.objects['Exact source initial juvenile true leaves'],'seed',double_expected))
extra.append(verify_actual_obj(scene.objects['Exact source advancing apical vegetative bud'],'main-meristem',double_expected))
assert extra==ar['actual_qualified_new_actor_native_source_readback'] and len(extra)==20

# Actual packed grade data readback, no external file dependency.
terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
inner,rgba=(rho_grade_samples if rho else cam_grade_samples)(cfg,terrain,grade)
im=next(im for im in bpy.data.images if 'existing root grade' in im.name)
assert tuple(im.size)==(len(inner),len(inner)) and im.packed_file and im.colorspace_settings.name=='Non-Color'
pixels=array('f',[0.]*len(rgba));im.pixels.foreach_get(pixels)
grade_error=max(abs(pixels[i]-rgba[i])*.1 for i in range(len(rgba))if i%4 in (0,2));green_error=max(abs(pixels[i]-rgba[i])for i in range(1,len(rgba),4))
assert grade_error<=.00005 and green_error<=.0005
assert not [im for im in bpy.data.images if im.source=='FILE'and not im.packed_file]
# Exact previous matched camera independently read back, no new fit.
cam=scene.camera;fit=json.loads(cam['actual_f115_comparable_portrait_fit']);assert fit==FIT==ar['actual_f115_artist_portrait_fit']
assert cam.data.lens==43 and cam.data.sensor_height==24 and tuple((scene.render.resolution_x,scene.render.resolution_y))==RESOLUTION
assert (cam.location-Vector(fit['location'])).length<2e-6
assert sha(a.input)==a.input_sha256 and sha(a.receipt)==a.receipt_sha256
r={'composed_source_proof_sha256':PROOF_SHA,'actual_qualified_new_actor_native_source_readback':extra,'exact_previous_matched_camera_preserved':True,'historical_native_recovery_claim':False,'species':slug,'source_frame':FRAME,'sha256':a.input_sha256,'source_manifest_sha256':a.manifest_sha256,'artist_source_contract_sha256':a.artist_contract_sha256,'actual_raw_wood_sha256':rawsha,'actual_raw_faces_sha256':faces,'actual_source_site_ids':expected,'actual_native_objects':len(scene.objects),'actual_pose_max_error_m':posemax,'actual_root_grade_packed_readback_max_height_error_m':grade_error,'actual_root_grade_green_readback_max_error':green_error,'actual_f115_artist_portrait_fit':fit,'not_whole_tree_master':True,'not_animated_lifecycle':True,'native_optical_acceptance':False}
print('NATIVE_REOPEN_VERIFIED',json.dumps(r),flush=True)
