"""Exact opaque continued-bed geometric plan, metres; read-only pure kernel.
Preserve every actual old bed vertex, edge, face and both native shape
keys in place. Add only a separate annulus sharing the exact outer boundary
in the old outer ring plane, without overlapping faces. Original object-space
texture mapping is unaffected by a larger mesh bbox. No render/native claim.
"""
import hashlib,math,collections
import numpy as np
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smoothstep(x):
 t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def projection(loc,rot,scale,width,height,clip_start,clip_end,plane_z):
 x,y,z=rot
 cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
 RX=np.array(((1,0,0),(0,cx,-sx),(0,sx,cx)),dtype='f8');RY=np.array(((cy,0,sy),(0,1,0),(-sy,0,cy)),dtype='f8');RZ=np.array(((cz,-sz,0),(sz,cz,0),(0,0,1)),dtype='f8')
 R=RZ@RY@RX;M=np.eye(4);M[:3,:3]=R;M[:3,3]=loc
 return matrix_projection(M,scale,width,height,clip_start,clip_end,plane_z)
def matrix_projection(M,scale,width,height,clip_start,clip_end,plane_z):
 M=np.asarray(M,dtype='f8');R=M[:3,:3];loc=M[:3,3]
 assert np.max(np.abs(R.T@R-np.eye(3)))<1.e-6
 aspect=width/height
 sx=scale*min(1.,aspect)*.5;sy=scale*min(1.,1./aspect)*.5
 d=-R[:,2];assert abs(np.linalg.norm(d)-1.)<1.e-6 and d[2]<-.02
 samples=[]
 for y in (-sy,0.,sy):
  for x in (-sx,0.,sx):
   o=loc+R[:,0]*x+R[:,1]*y
   t=(plane_z-o[2])/d[2]
   xy=o+d*t
   ok=bool(clip_start<=t<=clip_end)
   samples.append(dict(local_frame_xy_m=[x,y],origin_z_m=float(o[2]),hit_distance_m=float(t),flat_continuation_xy_m=xy[:2].tolist(),ray_hits_plane_in_source_clip=ok,ray_origin_below_plane=bool(o[2]<plane_z)))
 return dict(matrix_world=M.tolist(),camera_ortho_scale_m=float(scale),frame_dimensions=[width,height],ray_direction=d.tolist(),clip_start_m=clip_start,clip_end_m=clip_end,minimum_origin_z_m=min(x['origin_z_m']for x in samples),maximum_forward_plane_hit_radius_m=max((math.hypot(*x['flat_continuation_xy_m'])for x in samples if x['ray_hits_plane_in_source_clip']),default=0.),any_sample_origin_below_plane=any(x['ray_origin_below_plane']for x in samples),all_sample_rays_hit_plane_in_clip=all(x['ray_hits_plane_in_source_clip']for x in samples),samples=samples)
def cubic(a,b,c,d,t):
 u=1.-t;return u*u*u*a+3*u*u*t*b+3*u*t*t*c+t*t*t*d
def eval_bezier(keys,dates):
 """Pure evaluate actual stored native BezTriple linear/constant/Bezier
 data. For BEZ, honor Blender-style segment handle overlap x correction,
 then invert monotone cubic time by bisection. Fail on unsupported keys."""
 k=np.asarray(keys,dtype='f8');assert k.ndim==3 and k.shape[1:]==(3,3) # handle-left/co/right xyz
 t=k[:,1,0];assert np.all(np.diff(t)>0)
 def at(f):
  if f<=t[0]:return float(k[0,1,1])
  if f>=t[-1]:return float(k[-1,1,1])
  j=int(np.searchsorted(t,f,side='right'))-1
  a=k[j,1,:2].copy();b=k[j,2,:2].copy();c=k[j+1,0,:2].copy();d=k[j+1,1,:2].copy()
  # Handle correction reduces overlapping x extents using connecting
  # slopes, same mathematical correction as native cubic segment.
  dt=d[0]-a[0];left=b[0]-a[0];right=d[0]-c[0]
  assert left>=-1.e-6 and right>=-1.e-6
  if left+right>dt:
   f0=dt/(left+right);b=a+(b-a)*f0;c=d+(c-d)*f0
  assert a[0]<=b[0]+1.e-6 and b[0]<=c[0]+1.e-6 and c[0]<=d[0]+1.e-6
  lo=0.;hi=1.
  for _ in range(45):
   m=(lo+hi)*.5
   if cubic(a[0],b[0],c[0],d[0],m)<f:lo=m
   else:hi=m
  return float(cubic(a[1],b[1],c[1],d[1],(lo+hi)*.5))
 return np.asarray([at(float(f))for f in dates],dtype='f8')
def old_topology(v,edges,loops,offset,smooth):
 v=np.asarray(v,dtype='<f4');edges=np.asarray(edges,dtype='<i4');loops=np.asarray(loops,dtype='<i4');offset=np.asarray(offset,dtype='<i4');smooth=np.asarray(smooth,dtype='?')
 assert v.shape==(3937,3) and edges.shape==(7872,2) and len(loops)==15648 and len(offset)==3937 and len(smooth)==3936
 assert np.isfinite(v).all()and offset[0]==0 and offset[-1]==len(loops) and smooth.all()
 faces=[tuple(int(x)for x in loops[offset[i]:offset[i+1]])for i in range(len(offset)-1)]
 # Actual previous source mesh consists of 41x96 circular stations.
 K=96;expected=[(0,1+j,1+(j+1)%K)for j in range(K)]
 for i in range(40):
  a=1+i*K;b=a+K
  expected.extend((a+j,b+j,b+(j+1)%K,a+(j+1)%K)for j in range(K))
 assert faces==expected
 radii=np.linalg.norm(v[1:,:2].astype('f8').reshape(41,96,2),axis=-1)
 assert np.max(np.ptp(radii,axis=1))<5.e-6 and np.all(np.diff(radii.mean(axis=1))>0)
 assert abs(radii[-1].mean()-22.)<2.e-6
 outer=v[-K:].astype('f8');assert np.max(np.abs(outer[:,2]-outer[0,2]))==0.
 return faces,outer,radii
def disk_proof(v,faces,edges=None,boundary_count=96,euler_expected=1):
 e=collections.defaultdict(list);old_min=float('inf');signed=0.
 for idx,f in enumerate(faces):
  assert len(f)in (3,4) and len(set(f))==len(f)
  for j in range(len(f)):
   a,b=f[j],f[(j+1)%len(f)];e[tuple(sorted((a,b)))].append((a,b))
  q=v[list(f)].astype('f8')
  for j in range(1,len(f)-1):
   n=np.cross(q[j]-q[0],q[j+1]-q[0]);assert n[2]>0. and np.isfinite(n).all(),idx
   old_min=min(old_min,float(n[2]*.5));signed+=float(n[2]*.5)
 boundary=[list(x[0])for x in e.values()if len(x)==1]
 assert all(len(x)==1 or(len(x)==2 and x[0]==x[1][::-1])for x in e.values())
 assert len(boundary)==boundary_count
 ids=sorted(set(k for f in faces for k in f));assert ids==list(range(len(v)))
 euler=len(v)-len(e)+len(faces);assert euler==euler_expected
 if edges is not None:assert set(e)==set(tuple(sorted(x))for x in edges.tolist()) and len(e)==len(edges)
 return dict(vertices=len(v),faces=len(faces),edges=len(e),boundary_edges=len(boundary),oriented_connected_disk_euler_characteristic=euler,minimum_positive_projected_triangle_area_m2=old_min,actual_total_projected_area_m2=signed),e,boundary
def outer_polygon_margin(p,ring):
 P=np.asarray(p,dtype='f8');R=np.asarray(ring,dtype='f8')[:,:2]
 Q=np.roll(R,-1,axis=0)-R;dist=(Q[:,0,None]*(P[:,1]-R[:,1,None])-Q[:,1,None]*(P[:,0]-R[:,0,None]))/np.linalg.norm(Q,axis=1)[:,None]
 return float(np.min(dist))
def plan(v,edges,loops,offset,smooth,pressure,ray_rows):
 v=np.asarray(v,dtype='<f4');edges=np.asarray(edges,dtype='<i4')
 old,outer,rs=old_topology(v,edges,loops,offset,smooth)
 pressure=np.asarray(pressure,dtype='<f4');assert pressure.shape==v.shape and np.array_equal(pressure[:,:2],v[:,:2]) and np.array_equal(pressure[-96:],v[-96:])
 assert np.max(pressure[:,2]-v[:,2])<=.0061 and np.min(pressure[:,2]-v[:,2])>=0.
 before,edge0,b0=disk_proof(v,old,edges)
 assert set(tuple(sorted(x))for x in b0)=={tuple(sorted((len(v)-96+j,len(v)-96+(j+1)%96)))for j in range(96)}
 assert ray_rows and all(r['all_sample_rays_hit_plane_in_clip']for r in ray_rows), 'Original portrait camera has rays below/outside ground; hold automatic geometry extension'
 pts=np.asarray([x['flat_continuation_xy_m']for r in ray_rows for x in r['samples']],dtype='f8')
 maxr=float(np.max(np.linalg.norm(pts,axis=-1)))
 # A convex polygon needs real edge clearance, not a guessed radial number.
 # Old radius 22; select final radius so every proven source corner/ray
 # remains inside, plus 8–16m margin. A few planar rings are sufficient.
 Rfinal=math.ceil((maxr+10.)/8.)*8.
 assert 22.<Rfinal<=250.
 radii=[]
 r=22.
 while r*1.48<Rfinal-2.:
  r=float(math.ceil(r*1.48));radii.append(r)
 radii.append(Rfinal);assert np.all(np.diff([22.]+radii)>0)
 coords=[v];F=list(old);prev=len(v)-96
 for r in radii:
  a=outer.copy();a[:,:2]*=r/rs[-1].mean()
  start=sum(len(x)for x in coords);coords.append(a.astype('<f4'))
  F.extend((prev+j,start+j,start+(j+1)%96,prev+(j+1)%96)for j in range(96))
  prev=start
 V=np.concatenate(coords,axis=0);SM=np.r_[smooth,np.ones(len(F)-len(old),dtype='?')]
 off=np.r_[0,np.cumsum([len(f)for f in F])].astype('<i4');lp=np.asarray([k for f in F for k in f],dtype='<i4')
 assert np.array_equal(V[:len(v)],v) and F[:len(old)]==old and np.array_equal(lp[:len(loops)],loops)and np.array_equal(off[:len(offset)],offset)and np.array_equal(SM[:len(smooth)],smooth)
 after,edge1,b1=disk_proof(V,F)
 new_edges=[x for x in edge1 if x not in edge0]
 E=np.vstack([edges,np.asarray(new_edges,dtype='<i4')])
 assert set(edge0)<=set(edge1)and len(E)==len(edge1)and np.array_equal(E[:len(edges)],edges)
 assert all(i>=len(v)-96 for f in F[len(old):]for i in f)
 margin=outer_polygon_margin(pts,V[-96:])
 assert margin>=8. and np.all(V[len(v):,2]==v[-1,2])
 # Actual proposed new object: the old bed is NOT rebuilt. The exterior
 # annulus duplicates only 96 source boundary coordinates; two surfaces
 # meet at their exact common edges. Both old relative key blocks have
 # identical boundary coordinates, so the seam stays fixed all dates.
 annV=V[len(v)-96:].copy()
 annF=[tuple(i-(len(v)-96)for i in f)for f in F[len(old):]]
 annSM=np.ones(len(annF),dtype='?')
 annOff=np.r_[0,np.cumsum([len(f)for f in annF])].astype('<i4')
 annLoop=np.asarray([i for f in annF for i in f],dtype='<i4')
 annProof,annE,annBoundary=disk_proof(annV,annF,boundary_count=192,euler_expected=0)
 assert np.array_equal(annV[:96],v[-96:])and np.array_equal(annV[:96],pressure[-96:])
 assert set(tuple(sorted(x))for x in annBoundary)=={tuple(sorted((j,(j+1)%96)))for j in range(96)}|{tuple(sorted((len(annV)-96+j,len(annV)-96+(j+1)%96)))for j in range(96)}
 assert np.all(annV[:,2]==v[-1,2])
 return annV,annF,annSM,dict(scope='Exact source-ground-only opaque continuation geometric candidate. Every original stored soil vertex, original face/corner/offset, original edge and smooth flag retained, no added local ground or overlapping cap. Only exterior same-plane rings added. Source support surfaces unchanged. Camera rays on the exterior reference plane, not actual optical or whole-landscape acceptance.',original_geometry=before,virtual_coincident_seam_union_geometry=after,actual_candidate_separate_exterior_annulus_geometry=annProof,original_vertex_sha256=digest(v),original_edge_vertices_sha256=digest(edges),original_corner_vertices_sha256=digest(loops),original_face_offsets_sha256=digest(offset),original_smooth_face_sha256=digest(smooth),virtual_union_vertex_sha256=digest(V),virtual_union_edge_vertices_in_original_plus_appended_order_sha256=digest(E),virtual_union_corner_vertices_sha256=digest(lp),virtual_union_face_offsets_sha256=digest(off),virtual_union_smooth_face_sha256=digest(SM),actual_separate_annulus_vertex_sha256=digest(annV),actual_separate_annulus_corner_vertices_sha256=digest(annLoop),actual_separate_annulus_face_offsets_sha256=digest(annOff),actual_separate_annulus_smooth_face_sha256=digest(annSM),source_original_basis_positions_sha256=digest(v),source_original_animated_pressure_key_positions_sha256=digest(pressure),actual_exact_seam_positions_sha256=digest(annV[:96]),actual_original_two_pressure_key_outer_ring_byte_equal=True,all_original_vertices_faces_edges_and_smooth_flags_exact=True,all_existing_root_contact_surfaces_exact=True,existing_bed_mesh_and_shape_key_action_never_replaced=True,outer_original_boundary_vertex_count=96,original_outer_radius_m=float(rs[-1].mean()),original_outer_height_m=float(outer[0,2]),appended_ring_radii_m=radii,appended_vertices=len(V)-len(v),appended_faces=len(F)-len(old),appended_edges=len(E)-len(edges),minimum_actual_candidate_boundary_margin_m=margin,actual_max_source_flat_plane_ray_hit_radius_m=maxr,source_ray_samples=len(pts),source_full_frame_ground_plane_hit_at_every_sample=True)
def material_plan(ramp,sky):
 """Actual source colors measured in linear scene units. Propose one
 opaque soil shader; preserve original color and bump at local root.
 Distant low-contrast tint is a material study, not atmospheric physics."""
 ramp=np.asarray(ramp,dtype='f8');sk=np.asarray(sky,dtype='f8')
 assert ramp.shape==(2,4)and sk.shape==(4,)and np.all(ramp[:,3]==1.)and sk[3]==1.
 mean=ramp[:,:3].mean(axis=0);w=np.array([.2126,.7152,.0722]);Y=float(mean@w);L=float(sk[:3]@w)
 far=sk[:3]*(Y*1.45/L);assert (far>0).all()and (far<.8).all()
 def weight(rad,dist):
  return float(smoothstep((rad-5.5)/(13.-5.5))*smoothstep((dist-25.)/(92.-25.))*.62)
 checks=[]
 for r in (0.,2.,4.,5.5,8.,13.,22.,40.,90.):
  for d in (0.,20.,25.,40.,60.,92.,130.):
   alpha=weight(r,d);assert 0<=alpha<=.62
   if r<=5.5 or d<=25.:assert alpha==0.
   checks.append([r,d,alpha,.27*(1.-.65*alpha)])
 return dict(scope='Source-anchored material proposal: actual copied Principled remains the sole active surface, alpha1 and transmission0; old radial Transparent closure no longer feeds output. Existing Object coordinate noise/ramp/bump preserved, no bounding-box Generated-coordinate remapping. Only outer-distance pigment and bump attenuation. Near root material branch exact for r<=5.5m; source always opaque. Artistic distance color approximation, not actual atmospheric transport or rendered comparison.',source_linear_soil_ramp_colors=ramp.tolist(),actual_world_sky_linear_rgba=sk.tolist(),actual_source_mean_soil_linear_RGB=mean.tolist(),proposed_far_opaque_tint_linear_RGBA=[*map(float,far),1.],distance_guard_world_radial_m=[5.5,13.],distance_haze_camera_m=[25.,92.],maximum_far_color_mix=.62,far_bump_strength_at_max_mix=.27*(1.-.65*.62),source_local_bump_strength=.27,original_near_color_bump_exact_at_all_tested_r_le_5_5=True,source_texture_coordinates='Texture Coordinate.Object, same existing ground object',target_surface_active='Original copied Principled BSDF directly into Material Output Surface',target_surface_alpha=1.,target_surface_transmission_weight=0.,explicit_no_transparent_surface_shader=True,sampled_guard_values=checks)
