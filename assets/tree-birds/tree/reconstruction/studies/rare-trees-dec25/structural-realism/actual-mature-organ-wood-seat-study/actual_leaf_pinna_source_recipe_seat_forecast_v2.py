"""Actual original generator + later donor scale source recipe audit.
Use exact original V1 real_leaf_traits and exact later V2 leaf broadening
source, calibrated to independently read actual native donor first-ring
positions. Forecast internal pinna-root-to-central-rachis seat offsets,
not independent readback of every actual pinna coordinate. No new
native source or full contact/optical claim.
"""
from pathlib import Path
import json,hashlib,sys,math
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';folder=root/'actual-mature-organ-wood-seat-study';spp='cerrado-jacaranda-study'if slug=='jac'else'persian-silk-tree'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
gen=base/'author_native_tree.py';assert sha(gen)=='7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837'
v1=base/spp/(spp+'-native-v1.author.json');assert sha(v1)=={'jac':'91ff4794d69441980a0984891df403bc5738c7ab352b96eb657d7e3a887c284d','silk':'c065ece8dc5215cfae703eca9badd224e887415637f5acd136326ee9ac2a38cd'}[slug]
src=base/spp/('v2-additive-source/author_jacaranda_dry_crown_v2_reviewed.py'if slug=='jac'else'v3-1-fruit-binding-source/author_living_crown_v3_1.py')
assert sha(src)=={'jac':'ba9a30cdb3608ae7326e04d6a557226fe68ada3536e5058cc2b485ca0994a5f2','silk':'6f0d0302f57f6b675b2390539594602a06234c1c8ab4dc1799d83aae2e8b034d'}[slug]
audit=folder/'actual-mature-terminal-donor-support-attempt1'/(slug+'-actual-mature-terminal-donor-support.json');assert sha(audit)=={'jac':'06e88f39bb830304204b28778dec1de08453fbe81107af5e4150bc7c574439b5','silk':'4a8ec2ae027e58acad26c3f85a34dd024f7e57ddb077d7d35ba78745a1bcbf60'}[slug]
q=read(audit);L=read(v1)['real_leaf_traits'];assert len(L)==7
assert 'B=V((0,L*ti,.006+.021*ti))'in gen.read_text() and 'g.tube([V((0,0,0)),V((0,L*.16,.006)),V((0,L*.52,.013)),V((0,L,.027))],[L*.006,L*.0045,L*.0033,L*.0009],5,3)'in gen.read_text()
assert ('v[:,0]*=1.17 if j>=2 else 1.10'if slug=='jac'else'v[:,0]*=1.23 if j>=2 else 1.10')in src.read_text()
def nearest(p,c):
 a=c[:-1];d=c[1:]-a;u=np.clip(np.sum((p-a)*d,axis=1)/np.sum(d*d,axis=1),0,1);v=a+u[:,None]*d;r=np.linalg.norm(v-p,axis=1);j=int(np.argmin(r));return j,float(u[j]),v[j],float(r[j])
rows=[]
for n,d in q['actual_native_rooted_leaf_flower_donor_rows'].items():
 if not n.startswith('Native twice-divided compound leaf'):continue
 k=int(n.rsplit(' ',1)[1]);assert k>=2
 P=L[k]['pinna_pairs'];N=L[k]['leaflet_pairs_per_pinna'];ll=L[k]['rachis_length_m']
 # The exact native V1 vector tube at origin has cross-section w=-X,
 # v=(0,-axis.z,axis.y); V2 subsequently scales X,Y. Recover the
 # actual observed Y scale independently from the first-ring positions.
 x=np.asarray(d['actual_root_ring_xyz_m'],dtype='f8');theta=2*math.pi*np.arange(5)/5.;axis=np.array([ll*.16,.006]);axis/=np.linalg.norm(axis);r=ll*.006
 sx=1.17 if slug=='jac'else 1.23
 sy=np.median(-x[1:,1]/x[1:,2]*axis[0]/axis[1])
 assert 1.0<=sy<=1.160001
 expected=np.column_stack((-r*np.cos(theta)*sx,-r*np.sin(theta)*axis[1]*sy,r*np.sin(theta)*axis[0]))
 err=float(np.max(np.linalg.norm(x-expected,axis=1)));assert err<3.e-9
 # Analytic source central axis and each source pinna root. This
 # formula is directly read from source recipe, not assumed botanical.
 c=np.array([[0,0,0],[0,ll*.16*sy,.006],[0,ll*.52*sy,.013],[0,ll*sy,.027]],dtype='f8')
 scale_upper=max(sx,sy,1.)
 cr=np.array([ll*.006,ll*.0045,ll*.0033,ll*.0009])*scale_upper
 child_radius=ll*.0037*scale_upper
 direct=[]
 for i in range(P):
  ti=.19+i*.75/(P-1);B=np.array([0,ll*ti*sy,.006+.021*ti])
  j,u,proj,gap=nearest(B,c)
  # Conservative source central segment max ring extent + nominal
  # pinna root maximum extent. If gap exceeds sum, the source recipe
  # pinna root has no contact even with the largest local ring bounds.
  separation=gap-max(cr[j],cr[j+1])-child_radius
  start=20+2*i*(12+14*N)
  direct.append(dict(source_pinna_pair=i,actual_source_recipe_vertex_group_starts=[start,start+12+14*N],source_recipe_vertices_per_pinna_subtree=12+14*N,source_rachis_material_centerline_segment=j,source_rachis_segment_fraction=u,source_recipe_root_center_gap_m=gap,source_recipe_root_max_radius_m=child_radius,source_recipe_conservative_central_parent_radius_m=float(max(cr[j],cr[j+1])),source_recipe_positive_clearance_beyond_both_max_radius_bounds_m=separation,source_recipe_central_station_m=proj.tolist(),source_recipe_pinna_root_center_m=B.tolist(),potential_rigid_pinna_subtree_translation_m=(proj-B).tolist()))
 rows.append(dict(donor=n,actual_donor_first_root_ring_byte_sha256=d['actual_root_ring_sha256'],actual_first_ring_source_recipe_position_max_residual_m=err,source_original_pinna_pairs=P,source_original_leaflet_pairs_per_pinna=N,source_original_rachis_length_m=ll,actual_native_post_source_recipe_x_scale=sx,source_native_y_scale_recovered_from_actual_root_ring=float(sy),source_recipe_predicted_native_vertex_count=20+2*P*(12+14*N),source_recipe_negative_attachment_pairs=int(sum(x['source_recipe_positive_clearance_beyond_both_max_radius_bounds_m']>0 for x in direct)),source_recipe_pinna_root_seat_rows=direct))
out=dict(scope='Exact old source generator + V2 donor scaling analytical pinna attachment source forecast calibrated to actual independently read native first ring positions. Positive conservative source recipe clearances identify a likely internal leaf pinna attachment gap, but actual native pinna roots must be independently read and matched before correcting source or claiming real geometry. Candidate group translation only forecast, all foliage orientation, leaflets and input shape-key offsets must remain exact.',source_original_generator_sha256=sha(gen),source_original_species_author_receipt_sha256=sha(v1),source_later_native_donor_scaling_author_sha256=sha(src),source_actual_existing_donor_root_census_sha256=sha(audit),species_slug=slug,actual_first_root_ring_calibrated_variants=len(rows),source_recipe_pinna_rows=rows)
print(json.dumps(out,ensure_ascii=False,indent=2))
