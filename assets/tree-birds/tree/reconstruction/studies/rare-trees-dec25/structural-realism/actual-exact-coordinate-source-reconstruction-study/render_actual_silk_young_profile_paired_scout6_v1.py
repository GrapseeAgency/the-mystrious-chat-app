"""Actual saved Silk early profile comparison at true original native camera,
no reframing. Baseline actual old ecology root V5 and cumulative finegrain,
physical grade, litter and biologically smaller safe apex height. Same exact
f1/43.5/115/221 native pose camera, portrait6spp, no native save/final art."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from verify_reauthored_v1_native_editable_stock_v1 import coords
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(mode,frame,master,ms,stock,ss,prior,out,permit):
 assert mode in ('baseline','young')and frame in (1.,43.5,115.,221.)and permit=='ROOT_COORDINATED_SILK_YOUNG_PROFILE_MATCHED_SCOUT6_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and sha(stock)==ss
 a=json.loads(master.with_suffix('.author.json').read_bytes());r=json.loads(stock.read_bytes());assert a['sha256']==ms==r['actual_native_master_sha256'];assert r['actual_native_ecological_artist_stock_pass']if mode=='baseline' else r['actual_native_young_apex_height_stock_pass'];S=bpy.context.scene;S.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update();assert S.camera.name==a['full_profile_camera'];cam=S.camera;root=bpy.data.objects[a['stable_axis_history'][0]['native_object']];dg=bpy.context.evaluated_depsgraph_get();obj=root.evaluated_get(dg);m=obj.to_mesh()
 try:
  c=coords(m.vertices,'co',3).astype('f8');A=np.asarray(obj.matrix_world,dtype='f8');world=c@A[:3,:3].T+A[:3,3];plane=-.012000000104308128;actual_height=float(world[:,2].max()-plane)
 finally:obj.to_mesh_clear()
 if mode=='baseline':assert np.array_equal(A,np.eye(4))and not root.modifiers
 else:
  q=next(x for x in r['actual_native_source_root_world_samples']if x['frame']==frame);assert abs(actual_height-q['actual_native_world_root_height_m'])<5e-6
 settings=dict(frame=frame,camera_name=cam.name,camera_matrix=[list(row)for row in cam.matrix_world],camera_type=cam.data.type,ortho_scale_m=float(cam.data.ortho_scale),clip_start=float(cam.data.clip_start),clip_end=float(cam.data.clip_end),lens_mm=float(cam.data.lens),sensor_width=float(cam.data.sensor_width),sensor_height=float(cam.data.sensor_height),dimensions=[384,682],samples=6,seed=579,denoiser='OPENIMAGEDENOISE')
 if mode=='young':
  k=f'{frame:g}'.replace('.','p');p=D/f'actual-silk-young-profile-scout6-baseline-f{k}'/'actual-silk-young-profile-receipt.json';assert sha(p)==prior;P=json.loads(p.read_bytes());assert P['settings']==settings and P['mode']=='baseline'and P['actual_png_sha256']==sha(p.parent/'actual-silk-young-profile.png');assert actual_height<=P['actual_root_world_height_above_original_plane_m']+1e-5
 else:assert prior=='0'*64
 S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S.render.pixel_aspect_x=S.render.pixel_aspect_y=1.;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=False;S.cycles.seed=579
 if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
 S.render.use_motion_blur=False;S.render.film_transparent=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';png=out/'actual-silk-young-profile.png';rec=out/'actual-silk-young-profile-receipt.json';assert not png.exists()and not rec.exists();S.render.filepath=str(png);S.render.use_file_extension=True;bpy.ops.render.render(write_still=True);assert png.is_file()and sha(master)==ms and sha(stock)==ss
 rec.write_text(json.dumps(dict(scope='Actual Silk early true original native profile camera matched diagnostic, no camera reframing or crop; original and physically smaller growing real seedling native source, no final artwork acceptance.',mode=mode,actual_native_master_sha256=ms,actual_native_stock_sha256=ss,actual_paired_baseline_receipt_sha256=prior if mode=='young'else None,actual_root_world_height_above_original_plane_m=actual_height,actual_png_sha256=sha(png),actual_png_bytes=png.stat().st_size,settings=settings),indent=2)+'\n')
if __name__=='__main__':
 mode,f,m,h,s,ss,p,o,t=sys.argv[sys.argv.index('--')+1:];main(mode,float(f),Path(m).resolve(),h,Path(s).resolve(),ss,p,Path(o).resolve(),t)
