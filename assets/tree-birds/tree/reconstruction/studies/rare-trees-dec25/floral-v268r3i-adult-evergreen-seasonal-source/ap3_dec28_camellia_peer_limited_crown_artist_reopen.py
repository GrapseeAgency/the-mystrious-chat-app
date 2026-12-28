"""Independent read-only native reopen of the separate AP f115 rooted study.
No save or render. Compare exact source raw geometry, native actor transforms,
all visible donor arrays, and actual packed terrain data readback."""
import bpy,math,json,sys,argparse,hashlib,struct
from pathlib import Path
from array import array
from mathutils import Vector,Euler,Quaternion
p=argparse.ArgumentParser()
for k in ('engine','manifest','input','receipt','artist-contract','root-proof','baseline-proof'):p.add_argument('--'+k,type=Path,required=True)
for k in ('manifest-sha256','input-sha256','receipt-sha256','artist-contract-sha256'):p.add_argument('--'+k,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.manifest)==a.manifest_sha256 and sha(a.input)==a.input_sha256 and sha(a.receipt)==a.receipt_sha256 and sha(a.artist_contract)==a.artist_contract_sha256
artist_contract=json.loads(a.artist_contract.read_text());assert artist_contract['AP_engine_manifest_sha256']==a.manifest_sha256 and artist_contract['compact_source_sha256'][Path(__file__).name]==sha(Path(__file__))
pins=json.loads(a.manifest.read_text())['prepared_source_sha256'];assert set(pins)=={p.name for p in a.engine.glob('*.py')} and all(sha(a.engine/n)==v for n,v in pins.items())
ar=json.loads(a.receipt.read_text());assert ar['sha256']==a.input_sha256 and ar['source_manifest_sha256']==a.manifest_sha256 and ar['source_sha256']==pins and ar['artist_source_contract_sha256']==a.artist_contract_sha256
sys.path.insert(0,str(a.engine));sys.path.insert(0,str(Path(__file__).resolve().parent))
from floral_ap3_juvenile_root_transition_dec28 import transition,topology
from floral_ap3_camellia_dual_root_compact_composed_dec28 import compose_root
from floral_ap3_camellia_compact_crown_native_source_dec28 import expected as compact_expected
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import expected as peer_expected
from floral_ap3_camellia_active_2614_alternate_unfold_dec28 import apply as cam_secondary,TARGETS as CAM_SECONDARY
PEER=Path(__file__).resolve().parent/'floral-ap3-camellia-peer-limited-crown-composed-dec28-proof.json';PEER_SHA='dd0a925d16fe0c430c43cf3beccc3632238e97b4498d64f40d2cc4eeb5f76f97'
PEER_LOCAL=Path(__file__).resolve().parent/'floral-ap3-camellia-upper-leader-peer-limited-moved-organs-dec28-proof.json';PEER_LOCAL_SHA='256cd5b6425fb00dcfa14f11c793347e8cd887b55b1a3a4c779ea471e179a59c'
assert sha(PEER)==PEER_SHA and sha(PEER_LOCAL)==PEER_LOCAL_SHA
assert json.loads(PEER.read_text())['pass_compose']and json.loads(PEER_LOCAL.read_text())['pass_local']

from floral_ap3_camellia_young_alternate_blade_unfold_dec28 import apply as cam_unfold,TARGETS as CAM_PREFORMED
COMPACT=Path(__file__).resolve().parent/'floral-ap3-camellia-compact-crown-composed-dec28-proof.json';COMPACT_SHA='bc46191abf567c377483cd4b04b6e34bed9ce7aeca879533df2dc9283e4fb8a7'
assert sha(COMPACT)==COMPACT_SHA
compact_proof=json.loads(COMPACT.read_text());assert compact_proof['pass_compose']

DUAL=Path(__file__).resolve().parent/'floral-ap3-camellia-dual-root-left-apex-composed-dec28-proof.json';DUAL_SHA='ecdef93a8bfed73495093628912c788b96f4d8bf06c926bc1c9dd9b49fc8c868'
ATTR=Path(__file__).resolve().parent/'floral-ap3-camellia-dual-root-attribute-source-dec28-proof.json';ATTR_SHA='9967c5e50c11c08fc392755337f3eda804bcf08bba498be068d0a08e09f634e7'
assert sha(DUAL)==DUAL_SHA and sha(ATTR)==ATTR_SHA
dual_proof=json.loads(DUAL.read_text());attribute_proof=json.loads(ATTR.read_text())
assert dual_proof['pass_compose'] and attribute_proof['pass_attributes']

from floral_ap3_camellia_left_rest_apex_native_source_dec28 import expected as cam_expected,verify_actual_obj,PROOF,PROOF_SHA
from floral_ap3_camellia_existing_left_leaf_rest_dec28 import apply as cam_rest,SITES as CAM_REST
from floral_ap3_camellia_pointed_apex_existing_donor_v2_dec28 import pose as cam_apex_pose,reshape as cam_apex_shape

from floral_ap3_root_transition_native_attribute_adapter_dec28 import extend_numeric,extend_axis_id
from plant_graph import graph,source_mounted_tracks,depth_fraction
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
slug=ar['species'];rho=slug.startswith('rho');cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);base=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])
assert slug=='camellia-japonica' and sha(a.root_proof)=='8699fdfbcfd6bef34b121f322581930baf3737b06278e55ec95544a0f5a0b041' and sha(a.baseline_proof)=='4640f7eebc0e1e71f2a1789efcf7f0a24426363fe19196f15827ccb456915682'
rootproof=json.loads(a.root_proof.read_text());baseproof=json.loads(a.baseline_proof.read_text())
assert ar['root_transition_source_proof_sha256']==sha(a.root_proof) and ar['baseline_native_author_receipt_sha256']==sha(a.baseline_proof)
assert ar['actual_cam_dual_root_source_proof_sha256']==DUAL_SHA and ar['actual_cam_dual_root_attribute_source_proof_sha256']==ATTR_SHA and ar['actual_cam_compact_crown_source_proof_sha256']==COMPACT_SHA and ar['actual_cam_peer_limited_crown_source_proof_sha256']==PEER_SHA
bpy.ops.wm.open_mainfile(filepath=str(a.input));scene=bpy.context.scene
assert scene['not_whole_tree_master'] and scene['not_animated_lifecycle'] and scene.frame_current==FRAME and scene['source_manifest_sha256']==a.manifest_sha256 and scene['artist_source_contract_sha256']==a.artist_contract_sha256
assert len(scene.objects)==ar['actual_native_objects']
rr=ar['actual_visible_source_actors'];first=scene.objects['Exact visible source %s %04d'%(rr[0]['kind'],rr[0]['site'])]
M={m.name:i for i,m in enumerate(first.data.materials)}
geometry_skin,candidate,double_expected,owner_moves,cap_delta=peer_expected(a.engine,skin,base,tracks,sites,M,PEER_LOCAL);assert topology(candidate)==dual_proof['topology']
raw=candidate.points
def mesh_sha(me):
 arr=array('f',[0.]*(len(me.vertices)*3));me.vertices.foreach_get('co',arr);return hashlib.sha256(arr.tobytes()).hexdigest()
def faces_sha(me):return hashlib.sha256(json.dumps([tuple(f.vertices)for f in me.polygons],separators=(',',':')).encode()).hexdigest()
def source_mesh_sha(g):return hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in g.v)).hexdigest()
def source_faces_sha(g):return hashlib.sha256(json.dumps(g.f,separators=(',',':')).encode()).hexdigest()
core=scene.objects['Exact f115 connected living cambial source'];rawsha=hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in raw)).hexdigest();faces=hashlib.sha256(json.dumps(candidate.faces,separators=(',',':')).encode()).hexdigest()
assert mesh_sha(core.data)==rawsha==ar['actual_raw_wood_sha256']=='4b0769210e478e1d959bc0924f046a0c1587f78f6241c728a4aed9a85e3c9638' and faces_sha(core.data)==faces==ar['actual_raw_faces_sha256']=='b7153c70f11090ff98615be2abd964c14aa4178c94bca142274b5b376773c08e'
ids=extend_axis_id([i for i,k,j in geometry_skin.descriptors],candidate);arr=array('i',[0]*len(ids));core.data.attributes['source_axis_id'].data.foreach_get('value',arr);assert arr==array('i',ids)
assert core.modifiers['Continuous bark and collar surface refinement'].render_levels==1
weights,born,distal,metrics=emergence_fields(geometry_skin)
for name,values in (('juvenile_emerging_collar',weights),('juvenile_branch_birth',born),('juvenile_distal_tissue',distal)):
 values=extend_numeric(values,candidate);at=core.data.attributes[name];arr=array('f',[0.]*len(values));at.data.foreach_get('value',arr);assert arr==array('f',values)
from plant_graph import reach_frame
from camellia_wood_surface import camellia_collar_fields
from floral_ap3_root_transition_native_attribute_adapter_dec28 import extend_vector
cw,ct,cc=camellia_collar_fields(geometry_skin)
tb=[float(reach_frame(geometry_skin.axes[i],geometry_skin.plans[i]['us'][k]))for i,k,j in geometry_skin.descriptors]
for name,values in (('living_tissue_birth',tb),('cam_collar_tissue',cw)):
 values=extend_numeric(values,candidate);arr=array('f',[0.]*len(values));core.data.attributes[name].data.foreach_get('value',arr);assert arr==array('f',values)
values=[x for v in extend_vector(ct,candidate)for x in v];arr=array('f',[0.]*len(values));core.data.attributes['cam_bark_axis_tangent'].data.foreach_get('vector',arr);assert arr==array('f',values)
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
 expected.append(i);v=s['variant'];specific=i if i in upper or i in fol or i in CAM_REST or i in CAM_PREFORMED or i in CAM_SECONDARY else None;key=(k,v,specific)
 if key not in donors:
  g=juvenile_upper_leaf_geo(rho,cfg,v,M)if k=='upper'else pioneer_geo(rho,cfg,v,M)if k=='pioneer'else adult_annual_foliage_geo(rho,cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for j,pitch,roll in fol[i]:flex_foliage_member(g,rho,j,pitch,roll)
  if i in CAM_REST:cam_rest(g,i,s,w,FRAME)
  if i in CAM_PREFORMED:cam_unfold(g,i,s,w,FRAME)
  if i in CAM_SECONDARY:cam_secondary(g,i,s,w,FRAME)
  donors[key]=g
 g=donors[key];o=scene.objects['Exact visible source %s %04d'%(k,i)];root=scene.objects['Exact source owner %04d'%i]
 record=next(q for q in rr if q['site']==i)
 assert o.parent==root and o['source_site_id']==i and root['source_parent_axis_id']==s['axis'] and o['source_variant']==v
 assert mesh_sha(o.data)==source_mesh_sha(g)==record['mesh_sha256'] and faces_sha(o.data)==source_faces_sha(g)==record['faces_sha256']
 expectedroll=s['real_leaf_azimuth']if k=='upper'else (rho_crown_roll(s,rho_cluster_signature(g))if rho else camellia_crown_roll(s,cluster_signature(g)))if k=='foliage'else 0.
 assert abs(o.rotation_euler.z-expectedroll)<2e-6 and max(abs(x-w)for x in o.scale)<2e-6
 offset=dict(tracks[i])[FRAME]if i in tracks else (0.,0.,0.);loc=Vector(s['point'])+Vector(offset)+Vector(owner_moves[i]);assert tuple(record['actual_compact_owner_delta'])==owner_moves[i]
 posemax=max(posemax,(root.location-loc).length);assert (root.location-loc).length<2e-6
 q=Vector((0,0,1)).rotation_difference(Vector(s['tangent']).normalized());assert abs(abs(q.dot(root.rotation_quaternion.normalized()))-1)<2e-6
 samples=[(f,tuple(Euler(x,'XYZ').to_quaternion()))for f,x in wind_samples(wind_bin(s['phase']))]
 dq=Quaternion(tuple(evaluated_scalar_rows([(f,x[j])for f,x in samples],FRAME)for j in range(4))).normalized()
 assert abs(abs(dq.dot(root.delta_rotation_quaternion.normalized()))-1)<2e-6
assert expected==[x['site']for x in rr] and len(expected)==(54 if rho else 55)
scene.frame_set(FRAME);bpy.context.view_layer.update()
extra=[verify_actual_obj(scene.objects['Exact visible source %s %04d'%(r['kind'],r['site'])],'leaf-'+str(r['site']),double_expected)for r in rr]
extra.append(verify_actual_obj(scene.objects['Exact source advancing apical vegetative bud'],'main-meristem',double_expected));assert len(extra)==56 and extra==ar['actual_cam_changed_native_source_readback']

# Actual packed grade data readback, no external file dependency.
terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
inner,rgba=(rho_grade_samples if rho else cam_grade_samples)(cfg,terrain,grade)
im=next(im for im in bpy.data.images if 'existing root grade' in im.name)
assert tuple(im.size)==(len(inner),len(inner)) and im.packed_file and im.colorspace_settings.name=='Non-Color'
pixels=array('f',[0.]*len(rgba));im.pixels.foreach_get(pixels)
grade_error=max(abs(pixels[i]-rgba[i])*.1 for i in range(len(rgba))if i%4 in (0,2));green_error=max(abs(pixels[i]-rgba[i])for i in range(1,len(rgba),4))
assert grade_error<=.00005 and green_error<=.0005
assert not [im for im in bpy.data.images if im.source=='FILE'and not im.packed_file]
cam=scene.camera;fit=json.loads(cam['actual_f115_comparable_portrait_fit']);assert fit==ar['actual_f115_artist_portrait_fit']==baseproof['actual_f115_artist_portrait_fit']
assert cam.data.lens==43 and cam.data.sensor_height==24 and tuple((scene.render.resolution_x,scene.render.resolution_y))==RESOLUTION
assert (cam.location-Vector(fit['location'])).length<2e-6
assert sha(a.input)==a.input_sha256 and sha(a.receipt)==a.receipt_sha256
r={'actual_cam_peer_limited_crown_source_proof_sha256':PEER_SHA,'actual_cam_compact_crown_source_proof_sha256':COMPACT_SHA,'actual_cam_dual_root_source_proof_sha256':DUAL_SHA,'actual_cam_dual_root_attribute_source_proof_sha256':ATTR_SHA,'actual_cam_native_dual_root_attributes_exact':True,'actual_cam_composed_source_proof_sha256':PROOF_SHA,'actual_cam_changed_native_source_readback':extra,'species':slug,'source_frame':FRAME,'sha256':a.input_sha256,'source_manifest_sha256':a.manifest_sha256,'artist_source_contract_sha256':a.artist_contract_sha256,'actual_raw_wood_sha256':rawsha,'actual_raw_faces_sha256':faces,'actual_source_site_ids':expected,'actual_native_objects':len(scene.objects),'actual_pose_max_error_m':posemax,'actual_root_grade_packed_readback_max_height_error_m':grade_error,'actual_root_grade_green_readback_max_error':green_error,'actual_f115_artist_portrait_fit':fit,'not_whole_tree_master':True,'not_animated_lifecycle':True,'native_optical_acceptance':False}
print('NATIVE_REOPEN_VERIFIED',json.dumps(r),flush=True)
