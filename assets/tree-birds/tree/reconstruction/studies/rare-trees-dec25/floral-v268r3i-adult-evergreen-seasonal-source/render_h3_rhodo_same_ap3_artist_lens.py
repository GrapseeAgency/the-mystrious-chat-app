"""One actual previous verified H3 Rhodo frame under the later AP3 absolute
camera. No refit/crop/visibility edit or save; old lighting/wood/organ
geometry retained. Diagnostic baseline, not art acceptance."""
import bpy,argparse,json,hashlib,math,sys,struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=argparse.ArgumentParser()
for k in ('parent-contract','artist-receipt','artist-optic-guard','output'):p.add_argument('--'+k,type=Path,required=True)
for k in ('parent-contract-sha256','artist-receipt-sha256','artist-optic-guard-sha256'):p.add_argument('--'+k,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not a.output.exists() and sha(a.parent_contract)==a.parent_contract_sha256 and sha(a.artist_receipt)==a.artist_receipt_sha256 and sha(a.artist_optic_guard)==a.artist_optic_guard_sha256
c=json.loads(a.parent_contract.read_text());pin=c['actual_prior_H3_parent'];src=Path(pin['baseline_native']['path']);assert sha(src)==pin['baseline_native']['sha256']
r=json.loads(a.artist_receipt.read_text());g=json.loads(a.artist_optic_guard.read_text())
assert r['species']==g['species']=='rhododendron-arboreum'and r['source_frame']==115 and r['artist_source_contract_sha256']==c['AP3_artist_contract_sha256']==g['artist_source_contract_sha256'] and r['source_manifest_sha256']==c['AP3_engine_manifest_sha256']
assert r['sha256']==g['native_source_sha256']and g['native_author_receipt_sha256']==a.artist_receipt_sha256 and r['actual_f115_artist_portrait_fit']==g['camera_fit']
fit=r['actual_f115_artist_portrait_fit'];assert fit['lens_mm']==43. and fit['sensor_height_mm']==24. and fit['resolution']==[384,682]
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);scene=bpy.context.scene;scene.frame_set(115);bpy.context.view_layer.update()
oldcamera=scene.camera
def visibility_hash():return hashlib.sha256(json.dumps([(o.name,bool(o.hide_render))for o in sorted(scene.objects,key=lambda t:t.name)],separators=(',',':')).encode()).hexdigest()
vh=visibility_hash()
d=bpy.data.cameras.new('Absolute AP3 same-lens baseline camera');cam=bpy.data.objects.new('Temporary exact AP3 baseline lens',d);scene.collection.objects.link(cam)
cam.location=Vector(fit['location']);cam.rotation_euler=(Vector(fit['target'])-cam.location).to_track_quat('-Z','Y').to_euler()
d.lens=43.;d.sensor_fit='VERTICAL';d.sensor_height=24.;d.clip_start=.008;d.clip_end=7.4*14;d.dof.use_dof=False
scene.camera=cam;scene.render.resolution_x=384;scene.render.resolution_y=682;scene.render.resolution_percentage=100
scene.cycles.samples=24;scene.cycles.use_denoising=True
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def points(o):
 eo=o.evaluated_get(dg);m=eo.to_mesh()
 try:return [eo.matrix_world@v.co for v in m.vertices]
 finally:eo.to_mesh_clear()
core=scene.objects['Connected cambial wood | roots and scaffold'];fitpoints=[q for q in points(core)if q.z>=-.001]
prefix=('Evergreen leaf cohort ','Juvenile pioneer foliage ','True individual upper photosynthetic leaf ','New flush ','Initial juvenile true leaves','Advancing main apical vegetative bud')
visible=0
for o in scene.objects:
 if o.type=='MESH'and not o.hide_render and max(abs(x)for x in o.scale)>.001 and o.name.startswith(prefix):fitpoints.extend(points(o));visible+=1
assert fitpoints
proj=[world_to_camera_view(scene,cam,q)for q in fitpoints]
p0={'actual_point_count':len(proj),'actual_live_leaf_actor_count':visible,'projected_x_range':[min(v.x for v in proj),max(v.x for v in proj)],'projected_y_range':[min(v.y for v in proj),max(v.y for v in proj)],'minimum_depth_m':min(v.z for v in proj)}
p0['clipped_by_same_absolute_camera']=any(v<0 or v>1 for k in ('projected_x_range','projected_y_range')for v in p0[k])
a.output.mkdir(parents=True,exist_ok=False);target=a.output/'rhododendron-H3-f115-absolute-AP3-lens-baseline.png'
scene.render.filepath=str(target);scene.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
assert target.is_file()and target.stat().st_size>1000 and target.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',target.read_bytes()[16:24])==(384,682)
scene.camera=oldcamera;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(d);bpy.context.view_layer.update();assert visibility_hash()==vh and sha(src)==pin['baseline_native']['sha256']
receipt={'scope':'Actual older verified H3 diagnostic under exact later AP3 absolute camera, no refit or source save','species':r['species'],'frame':115,'baseline_native_sha256':pin['baseline_native']['sha256'],'AP3_native_sha256':r['sha256'],'AP3_artist_receipt_sha256':a.artist_receipt_sha256,'AP3_optic_guard_sha256':a.artist_optic_guard_sha256,'exact_AP3_camera_fit':fit,'actual_baseline_projection':p0,'old_visibility_unchanged':True,'old_source_unchanged':True,'pixel_sha256':sha(target),'pixel_bytes':target.stat().st_size,'dimensions':[384,682],'optical_art_acceptance':False}
(a.output/'same-lens-baseline-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('NATIVE_H3_AP3_SAME_LENS_BASELINE_RENDERED',json.dumps(receipt),flush=True)
