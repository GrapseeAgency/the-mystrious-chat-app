"""Pure actual-source orthographic camera-axis relief for Persian Silk.
Shift exact original location key values and Bezier handle values along
the original constant backward optical axis. Preserve original target
framing (same ray lines), rotations, apertures and all clocks. The copied
camera's near ray starts now lie physically above existing soil. No native.
"""
import math,hashlib
import numpy as np
def h(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def correction(G,ob,ca,old_projections,plane_z,maximum_native_ground_height,world_plant_radius):
 dates=np.arange(1,841)
 assert len(old_projections)==840 and all(x['source_frame']==i+1 for i,x in enumerate(old_projections))
 ds=np.array([x['ray_direction']for x in old_projections]);d=ds[0]
 assert np.max(np.linalg.norm(ds-d,axis=1))<1.e-8 and abs(np.linalg.norm(d)-1.)<1.e-8 and d[2]<-.05
 mn=min(x['minimum_origin_z_m']for x in old_projections)
 clip0=old_projections[0]['clip_start_m'];clip1=old_projections[0]['clip_end_m']
 assert clip0>0. and clip1>100. and all(x['clip_start_m']==clip0 and x['clip_end_m']==clip1 for x in old_projections)
 # Preserve every original orthographic ray line; move start upstream
 # enough to clear the HIGHEST actual existing soil key (not just plane).
 # 0.25m physical headroom at the near plane; round length upward by 0.25m.
 required=(maximum_native_ground_height+.25-mn-d[2]*clip0)/(-d[2])
 length=math.ceil(required/.25)*.25;assert 0.<length<20.
 offset=-d*length
 old={};new={};key_rows=[]
 for i in range(3):
  r=np.asarray(ob['location',i],dtype='<f4');assert r.shape==(55,3,3)
  q=r.copy();q[:,:,1]=(r[:,:,1].astype('f8')+offset[i]).astype('<f4')
  assert np.array_equal(q[:,:,0],r[:,:,0])and np.array_equal(q[:,:,2],r[:,:,2])
  old[i]=r;new[i]=q
  key_rows.append(dict(component=i,original_actual_location_handles_sha256=h(r),corrected_native_float32_location_handles_sha256=h(q),maximum_float32_offset_rounding_error_m=float(np.max(np.abs(q[:,:,1].astype('f8')-r[:,:,1].astype('f8')-offset[i]))),corrected_key_control_points=q.tolist()))
 L=np.column_stack([G['eval_bezier'](old[i].astype('f8'),dates)for i in range(3)])
 C=np.column_stack([G['eval_bezier'](new[i].astype('f8'),dates)for i in range(3)])
 R=np.column_stack([G['eval_bezier'](ob['rotation_euler',i],dates)for i in range(3)])
 aperture=G['eval_bezier'](ca['ortho_scale',0],dates)
 assert np.max(np.abs(L-np.array([r['matrix_world']for r in old_projections])[:,:3,3]))<1.e-9
 assert np.max(np.abs(aperture-np.array([r['camera_ortho_scale_m']for r in old_projections])))<1.e-9
 candidate=[];bounds=[];errors=[];old_clips=[]
 for i in range(840):
  a=old_projections[i];M=np.array(a['matrix_world']);r=G['projection'](C[i],R[i],aperture[i],*a['frame_dimensions'],clip0,clip1,plane_z);r['source_frame']=i+1
  assert np.array_equal(M[:3,:3],np.asarray(r['matrix_world'])[:3,:3])
  assert aperture[i]==r['camera_ortho_scale_m'] and a['frame_dimensions']==r['frame_dimensions']
  diff=C[i]-L[i];local=M[:3,:3].T@diff
  scale=aperture[i];w,h0=a['frame_dimensions'];px=np.abs(local[:2])*max(w,h0)/scale
  assert np.max(px)<.02 and abs(float(local[2])-length)<1.e-5
  assert r['all_sample_rays_hit_plane_in_clip']and not r['any_sample_origin_below_plane']
  near_clear=r['minimum_origin_z_m']+d[2]*clip0-maximum_native_ground_height
  assert near_clear>=.24999
  # The corrected ray line's plane intersection must be identical in
  # world XY to the old mathematical intersection, including formerly
  # negative t. This proves actual missing pixels are now physical ground
  # intersections, not newly selected projected terrain locations.
  hitdiff=max(float(np.linalg.norm(np.asarray(x['flat_continuation_xy_m'])-np.asarray(y['flat_continuation_xy_m'])))for x,y in zip(a['samples'],r['samples']))
  dt=[y['hit_distance_m']-x['hit_distance_m']for x,y in zip(a['samples'],r['samples'])]
  assert hitdiff<2.e-5 and max(abs(x-length)for x in dt)<2.e-5
  # Independent conservative sphere bound from every actual native
  # wood/leaf/flower/fruit actor. Every source vertex remains forward and
  # within original near/far clip distances for corrected camera.
  depth=float(-np.dot(np.asarray(r['ray_direction']),C[i]))
  lo=depth-world_plant_radius;hi=depth+world_plant_radius
  assert lo>clip0 and hi<clip1
  olddepth=float(-np.dot(np.asarray(a['ray_direction']),L[i]));old_clips.append([olddepth-world_plant_radius,olddepth+world_plant_radius])
  bounds.append([i+1,lo,hi,near_clear])
  errors.append([i+1,float(abs(local[0])),float(abs(local[1])),float(np.max(px)),float(abs(local[2]-length)),hitdiff,max(abs(x-length)for x in dt)])
  candidate.append(r)
 # Pose differences in a camera's local XY are independent of world point:
 # for any source point X, R^T(X-Cnew) - R^T(X-Cold) = -R^T(Cnew-Cold).
 # This is the exact mathematical no-new-framing-shift proof at all dates.
 em=np.asarray(errors);bd=np.asarray(bounds);cl=np.asarray(old_clips)
 return new,candidate,dict(scope='Actual source stored orthographic Bezier control correction proposal. No native scene saved. Source rotation and aperture curves unchanged, all 840 source frames and camera ray lines evaluated; float32 location keys/handles translated backward along the original constant axis. Projection difference is uniform for every world point, independently bounded by camera transform. Not independent native image acceptance or proof existing old framing never cropped.',actual_source_original_camera_frames=840,actual_source_original_camera_location_curves_count=3,actual_source_original_location_key_count_per_curve=55,actual_source_preserved_rotation_scale_frame_times=True,actual_source_original_min_camera_ray_origin_z_m=mn,actual_source_max_existing_soil_key_height_m=float(maximum_native_ground_height),actual_source_original_ray_direction=d.tolist(),actual_proposed_camera_backward_offset_m=offset.tolist(),actual_proposed_optical_axis_backward_distance_m=length,actual_min_required_backward_distance_m=required,actual_corrected_min_near_plane_clearance_above_highest_soil_m=float(np.min(bd[:,3])),actual_all_corrected_ray_samples_forward_within_clip=True,actual_all_840_camera_xy_projection_error_m_max=[float(em[:,1].max()),float(em[:,2].max())],actual_all_840_camera_projection_shift_pixels_max=float(em[:,3].max()),actual_max_corrected_depth_offset_error_m=float(em[:,4].max()),actual_max_plane_intersection_world_xy_change_m=float(em[:,5].max()),actual_max_ray_hit_distance_offset_error_m=float(em[:,6].max()),actual_original_camera_mathematical_projection_axis_preserved=True,actual_source_plant_conservative_world_radius_m=float(world_plant_radius),actual_corrected_source_plant_conservative_clip_depth_interval_m=[float(bd[:,1].min()),float(bd[:,2].max())],actual_original_source_plant_conservative_clip_depth_interval_m=[float(cl[:,0].min()),float(cl[:,1].max())],actual_all_plant_vertices_conservatively_inside_corrected_camera_clip=True,actual_source_clip_distances_unchanged_m=[clip0,clip1],native_corrected_location_key_arrays=key_rows,actual_selected_pose_and_projection_checks=[dict(source_frame=f,original_camera_matrix=old_projections[f-1]['matrix_world'],corrected_camera_matrix=candidate[f-1]['matrix_world'],same_original_ortho_scale_m=candidate[f-1]['camera_ortho_scale_m'],projection_error_xy_m=errors[f-1][1:3],projection_shift_pixel_max=errors[f-1][3],forward_plane_hit_world_xy_error_m=errors[f-1][5],conservative_corrected_plant_clip_depth_m=bounds[f-1][1:3],corrected_lowest_near_start_clearance_m=bounds[f-1][3],actual_original_ray_samples_that_miss=sum(not x['ray_hits_plane_in_source_clip']for x in old_projections[f-1]['samples']),actual_corrected_all_ray_samples_hit=True)for f in (1,30,175,315,343,350,451,474,534,594,738,840)])
