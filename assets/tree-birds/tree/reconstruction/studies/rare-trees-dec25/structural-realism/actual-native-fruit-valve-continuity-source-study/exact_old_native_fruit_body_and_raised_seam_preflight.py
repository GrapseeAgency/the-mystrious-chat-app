"""FUTURE stock Blender exact read-only input gate (one species, no save
and no render). Do not launch independently. Checks *actual* real native
old retained fruit body vs pinned source recipe, both old peer mesh
fingerprints, actual old tube radial envelopes and actual source old
tube-to-body nearest distance. Never treat a joined/covered old seam as
new two-valve proof; subsequent candidate author must still prove
combined local seam, attachment, seed clearance and world source.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
PINS={
 'jac':('8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf','1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60','231ee25d2f589f1df8f6d825022b57cc6b7bf03eaac388ea1f2b1a89870a7a36','30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890','3ab95860cc73fc1a22244debab9d36e9186871bdca7484368e3a073ecfffa45a'),
 'silk':('032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8','a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4','a53ba651701efe55bd72500eeaea3916e99ca6d0f5b7c3b97153f4b605022050','64d3673b6ed74d02276c97aca97b8d8b6feba7aaad6f5d1f42172019aa5a320d','01e4acc2cfc4ceb541b0b642a66caa792846150870b6ba10512dc9b8d032ff7d')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def native(m,f):
 v=cols(m.vertices,'co',3);L=cols(m.loops,'vertex_index',1,'i4').ravel();F=np.r_[cols(m.polygons,'loop_start',1,'i4').ravel(),len(m.loops)].astype('i4')
 assert (len(v),len(m.polygons),len(L))==tuple(f['counts'])==(252,234,936)
 assert hd(v)==f['positions_sha256'] and hd(L)==f['corner_sha256'] and hd(F)==f['face_offset_sha256'] and [x.name for x in m.materials]==f['native_material_names'] and m.shape_keys is None
 return v,L.reshape(-1,4),F
def nearest(K,mid):
 x,n,i,dist=K.find_nearest(Vector(mid));assert x is not None and n is not None and i is not None and dist is not None
 return float(dist),int(i)
def tubes(v,faces,src):
 body=v[:196];polys=faces[:182];assert np.all(polys<196)
 B=BVHTree.FromPolygons(body.tolist(),polys.tolist(),all_triangles=False,epsilon=0.)
 out=[]
 for rr in src:
  k=rr['first_original_vertex'];assert k in (196,224)
  xyz=v[k:k+28].reshape(7,4,3).astype('f8');c=xyz.mean(1);source=np.asarray(rr['station_centerline_xyz_m'],dtype='f8');nom=np.asarray(rr['original_source_radii_m'])
  e=float(np.linalg.norm(c-source,axis=1).max());assert e<2.e-7
  rad=np.linalg.norm(xyz-c[:,None,:],axis=2);assert np.max(abs(rad-nom[:,None]))<2.e-7
  seg=[];free=0;worst=0.
  for j in range(6):
   for t in np.linspace(0.,1.,21):
    ring=xyz[j]*(1.-t)+xyz[j+1]*t;mid=ring.mean(0)
    # The entire interpolated old strip cross section lies inside the
    # ball at its mean with convex envelope radius from corresponding
    # actual old ring vertices. Radius gap to the actual nearest shell
    # is a strong disconnected cross-section witness (not whole mesh
    # contact certification).
    radius=float(np.linalg.norm(ring-mid,axis=1).max());d,i=nearest(B,mid);gap=d-radius;worst=max(worst,gap)
    if gap>2.e-6:free+=1
    seg.append(dict(actual_source_segment=j,actual_source_segment_alpha=float(t),actual_center_to_native_body_nearest_m=d,actual_native_cross_section_convex_ball_radius_m=radius,actual_guaranteed_body_distance_outside_section_ball_m=max(0.,gap),actual_nearest_native_body_face=i))
  out.append(dict(actual_native_raised_seam_start_vertex=k,actual_old_native_ring_centerline_xyz_m=c.tolist(),actual_old_native_source_ring_centerline_residual_m=e,actual_native_old_ring_radii_m=rad.tolist(),actual_original_section_ball_local_samples=len(seg),actual_old_native_disconnected_cross_section_ball_sample_count=free,actual_maximum_disconnected_cross_section_ball_clearance_m=worst,actual_old_native_section_measurements=seg))
 return out
def main():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4
 sp,study0,stock0,out0=args;assert sp in PINS
 study,stock,out=map(Path,(study0,stock0,out0));P=Path(bpy.data.filepath);A=P.with_suffix('.author.json');b=PINS[sp]
 V=study/'actual-fruit-recipe-source-valve-forecast-v2-attempt1'/(sp+'.json');C=study.resolve().parent/'actual-seasonal-organ-continuity-study'/'actual-seasonal-census-v2-attempt1'/(sp+'.json');Q=study/'actual-dry-native-actor-valve-phases-forecast-v2-absolute-attempt2'/(sp+'.json')
 assert tuple(sha(p)for p in (P,A,stock,V,C,Q))==b
 assert out.parent.is_dir()and not out.exists()and not out.is_symlink()
 vv,c,q=read(V),read(C),read(Q);a=read(A);assert a['sha256']==b[0]and q['exact_candidate_local_valve_source_forecast_sha256']==b[3] and q['exact_existing_actual_fruit_census_sha256']==b[4]
 M=bpy.data.meshes;R=[];assert not bpy.data.libraries
 for f in vv['actual_native_old_two_variants_body_recipe_valve_rows']:
  k=f['variant'];ext=('legume'if sp=='silk'else'capsule')+' '+str(k);dry,green=M['Dry actual '+ext],M['Green actual '+ext]
  v,L,O=native(dry,c['actual_old_fruit_donor_geometries'][dry.name]);x,LL,OO=native(green,c['actual_old_fruit_donor_geometries'][green.name])
  assert np.array_equal(v,x)and np.array_equal(L,LL)and np.array_equal(O,OO)
  body=v[:196].reshape(14,14,3);predict=np.asarray(f['exact_pinned_original_recipe_body_xyz_m'],dtype='f4')
  assert hd(body)==f['exact_pinned_original_recipe_body_xyz_float32_sha256']and np.array_equal(body,predict)
  assert all(i<196 for i in L[:182].reshape(-1));pp=L[:182]
  t=np.r_[pp[:,[0,1,2]],pp[:,[0,2,3]]];a0=v[t].astype('f8')
  # Old body is not a closed solid (open polar rings). Source winding
  # direction is shown explicitly with measured radial face normals.
  norm=np.cross(a0[:,1]-a0[:,0],a0[:,2]-a0[:,0]);mean=a0.mean(1)
  center=.5*(body[:,0,:].astype('f8')+body[:,7,:].astype('f8'));mid=np.column_stack([np.interp(mean[:,1],center[:,1],center[:,0]),mean[:,1],np.interp(mean[:,1],center[:,1],center[:,2])]);signed=(norm*(mean-mid)).sum(1)
  rec=tubes(v,L,f['old_native_original_seam_tube_source_centerlines'])
  R.append(dict(variant=k,actual_native_old_dry_donor=dry.name,actual_native_old_green_donor=green.name,actual_full_original_native_donor_positions_sha256=hd(v),actual_full_original_native_donor_xyz_float32_m=v.tolist(),actual_original_native_full_face_quads=L.tolist(),actual_original_native_face_material_index=cols(dry.polygons,'material_index',1,'i4').ravel().tolist(),actual_native_old_green_dry_geometry_byte_equal=True,actual_native_old_body_exact_recipe_bytes=True,actual_old_native_body_face_sample_radial_normal_outward_count=int(np.sum(signed>0)),actual_old_native_body_face_sample_radial_normal_inward_count=int(np.sum(signed<0)),actual_old_native_body_original_open_polar_ring_topology=True,actual_old_native_raised_seam_source_contact_measurements=rec))
 assert sha(P)==b[0]and sha(A)==b[1]and sha(stock)==b[2]
 rep=dict(scope='Actual exact current original native fruit donor/peer geometry and topology only; actual body coordinates must match earlier exact recipe and actual old raised seam convex cross-section distance measured against actual original shell. Native no-save/no-render. No new valve author, seed path or woody root seating acceptance.',species_slug=sp,actual_exact_native_parent_sha256=b[0],actual_exact_native_parent_author_sha256=b[1],exact_previous_stock_sha256=b[2],exact_prior_local_valve_forecast_sha256=b[3],exact_actual_old_fruit_census_sha256=b[4],exact_actual_dry_site_schedule_sha256=b[5],actual_native_old_all_four_peer_meshes_verified=True,actual_native_old_both_variant_body_exact_recipe_bytes=True,actual_native_original_donor_and_contact_rows=R,actual_native_no_save_no_render=True)
 with out.open('x',encoding='utf-8')as w:json.dump(rep,w,ensure_ascii=False,indent=2)
 print('EXACT READ ONLY OLD NATIVE FRUIT BODY AND SEAM PREFLIGHT',sp,sha(out),flush=True)
if __name__=='__main__':main()
