"""Actual native source root-to-trunk and woody lateral anatomy audit.
Reuses already verified actual SDNA ground/camera source (no native launch).
Current mature frame from matched Jac V33 f474 or Persian dry V4.2 f738.
All root contact comparisons use actual pressure-key soil triangles, not a
flat generated soil formula. Two alternative native face triangulations
bound cap/parent contact. No optical or continuous fused-cambium claim.
"""
from pathlib import Path
import ast,hashlib,json,math,sys,collections
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
d=base/'structural-realism/jacaranda-v33-opaque-continued-bed-study'
ga=d/'audit_actual_bed_and_camera_rays.py';gk=d/'opaque_continued_bed_kernel.py';gw=d/('jacaranda-v33-actual-opaque-bed-candidate-proof.json'if slug=='jac'else'persian-v42-actual-bed-and-camera-limit-proof.json')
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
assert sha(ga)=='72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c'
assert sha(gk)=='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
assert sha(gw)==('b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4'if slug=='jac'else'a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad')
s=ga.read_text();sep="\nif slug=='jac':\n fix=";assert s.count(sep)==1
sys.argv=[str(ga),str(base),slug,str(gk)]
G={};exec(compile(s.split(sep)[0],ga.name,'exec'),G)
old=json.loads(gw.read_text());assert all(old[k]==v for k,v in G['out'].items())
auth=G['auth'];W=auth['stable_axis_history'];M=G['M'];A=G['A']
frame=474 if slug=='jac'else 738
npz=base/'structural-realism/persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
assert sha(npz)==('1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'if slug=='jac'else'2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
support=auth['supported_juvenile_emergence_revision']
assert support['maximum_actual_adult_world_matrix_difference']==0.
if slug=='jac':
 # Current V33 exact independent native source proof plus actual f474
 # genuine render geometry receipt. It does not by itself prove shell seam.
 clean=G['p'].parent
 rp=clean/'native-shared-match-v33-first-decline-f0474-attempt1/frames/v33-first-decline-f0474-source-geometry.json'
 re='13a41cf554db126f2afe303d4c9cd22bf99995946dfc112f5a9df5d21f9080c3'
 assert sha(rp)==re;r=json.loads(rp.read_text())
 assert r['actual_visible_nonzero_source_counts']['wood']==802 and r['actual_full_source_plan_gate_counts_reproduced']
 png=rp.parent/'v33-first-decline-f0474.png';assert sha(png)=='1f2f5674fc4efbb157194f5a93b8d8fa90c211cabf57ba8c26b2388bebe1d43a'
 optical=dict(actual_matched_native_profile_source_frame=474,actual_matched_native_png_sha256=sha(png),actual_matched_native_geometry_sha256=re,source_visible_native_counts=r['actual_visible_nonzero_source_counts'])
else:
 clean=G['p'].parent;rp=clean/'independent-stock-v42-season-attempt1/native-v42-season-reopen.json'
 assert sha(rp)=='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3';r=json.loads(rp.read_text())
 pose=r['actual_reopened_native_pose_checks']['738'];assert pose['visible_wood_axes']==576 and pose['actual_native_world_transform_max_residual']==0. and pose['actual_nonzero_organ_world_support_count']==118
 optical=dict(actual_stock_dry_native_frame=738,actual_stock_season_sha256=sha(rp),actual_source_visible_wood=576,actual_source_visible_dry_fruit=118,no_current_close_native_visual_claim=True)
# Actual soil key is fully applied at both f474/f738; exact pressure
# positions and native triangles from the previous independent source proof.
assert G['relief_weight'][frame-1]==1. and np.array_equal(G['basis'][:,:2],G['pressure'][:,:2])
soil=G['pressure'].astype('f8');sf=G['faces']
def tris2(v,faces,mode):
 a=[]
 for f in faces:
  q=f if mode==0 else f[1:]+f[:1]
  a.extend((q[0],q[k],q[k+1])for k in range(1,len(q)-1))
 return v[np.asarray(a,dtype='i4')]
soiltris=[tris2(soil,sf,k)for k in (0,1)]
# Axis center/ring data are exact current source native absolute float32
# stored key arrays, previously independently stock byte-verified.
def sample(d,a,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j<=0:return a[0].astype('f8')
 if j>=len(d):return a[-1].astype('f8')
 u=(f-d[j-1])/float(d[j]-d[j-1]);return a[j-1].astype('f8')*(1.-u)+a[j].astype('f8')*u
def soil_height(q,t):
 p=np.asarray(q,dtype='f8')[:2]
 a=t[:,0,:2];b=t[:,1,:2]-a;c=t[:,2,:2]-a;x=p-a
 det=b[:,0]*c[:,1]-b[:,1]*c[:,0];assert np.min(det)>0.
 u=(x[:,0]*c[:,1]-x[:,1]*c[:,0])/det
 v=(b[:,0]*x[:,1]-b[:,1]*x[:,0])/det
 mask=(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.+1.e-8)
 assert np.any(mask)
 z=t[mask,0,2]+u[mask]*(t[mask,1,2]-t[mask,0,2])+v[mask]*(t[mask,2,2]-t[mask,0,2])
 assert np.ptp(z)<1.e-7
 return float(np.mean(z))
def skin_batch(points,t):
 # Exact nearest triangle plus closed oriented shell winding, same
 # algorithm independently used in the previous cap integer witness.
 a,b,c=t[:,0],t[:,1],t[:,2];u=b-a;v=c-a;x=points[:,None,:]-a
 dot=lambda x,y:np.einsum('...j,...j->...',x,y)
 ul=dot(u,u);vl=dot(v,v);uv=dot(u,v);ux=np.einsum('ptj,tj->pt',x,u);vx=np.einsum('ptj,tj->pt',x,v)
 denom=ul*vl-uv*uv;assert min(denom)>0.
 r=(vl*ux-uv*vx)/denom;s=(ul*vx-uv*ux)/denom
 q=a[None,:,:]+r[:,:,None]*u[None,:,:]+s[:,:,None]*v[None,:,:]
 dr=q-points[:,None,:];dist2=np.where((r>=0)&(s>=0)&(r+s<=1),dot(dr,dr),np.inf)
 for x0,x1 in ((a,b),(b,c),(c,a)):
  e=x1-x0;z=points[:,None,:]-x0[None,:,:];t0=np.clip(np.einsum('ptj,tj->pt',z,e)/dot(e,e),0.,1.)
  q=x0[None,:,:]+t0[:,:,None]*e[None,:,:];dr=q-points[:,None,:];dist2=np.minimum(dist2,dot(dr,dr))
 dist=np.sqrt(np.maximum(0.,np.min(dist2,axis=1)))
 q0=a[None,:,:]-points[:,None,:];q1=b[None,:,:]-points[:,None,:];q2=c[None,:,:]-points[:,None,:]
 ls=[np.linalg.norm(q,axis=2)for q in (q0,q1,q2)]
 det=dot(q0,np.cross(q1,q2));den=ls[0]*ls[1]*ls[2]+dot(q0,q1)*ls[2]+dot(q1,q2)*ls[0]+dot(q2,q0)*ls[1]
 wind=np.abs(np.sum(2*np.arctan2(det,den),axis=1)/(4*math.pi))
 assert np.all(np.minimum(abs(wind[dist>2.e-6]),abs(wind[dist>2.e-6]-1.))<1.e-5)
 return np.where(wind>.5,-dist,dist)
# Actual native face loops read from the current exact source, not an
# invented idealized cylinder. Validate the native closed ring topology.
OB,ME,ID,CD,CL=(G['T'][k]for k in ('Object','Mesh','ID','CustomData','CustomDataLayer'))
raw=G['raw'];by=G['by'];val=G['val'];iv=G['ints'];txt=G['txt'];objs=G['objs']
def mesh_faces(i,n,k):
 o=objs[W[i]['native_object']];m=by[val(o,OB,'*data')];nv,nf,nl=iv(m,ME,'totvert'),iv(m,ME,'totpoly'),iv(m,ME,'totloop')
 assert nv==n*k;z0=ME['fields']['ldata']['offset'];q=by[val(m,CD,'*layers',shift=z0)];L=[]
 for j in range(iv(m,CD,'totlayer',z0)):
  a=j*CL['sdna_size']
  if txt(q,CL,'name[68]',a)=='.corner_vert':
   assert iv(q,CL,'type',a)==11;db=by[val(q,CL,'*data',shift=a)];assert db['length']==nl*4;L.append(np.frombuffer(raw,dtype='<i4',count=nl,offset=db['off']))
 assert len(L)==1;l=L[0];db=by[val(m,ME,'*poly_offset_indices')];assert db['length']==4*(nf+1)
 off=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=db['off'])
 F=[tuple(l[off[j]:off[j+1]].tolist())for j in range(nf)]
 expected=[(a*k+b,a*k+(b+1)%k,(a+1)*k+(b+1)%k,(a+1)*k+b)for a in range(n-1)for b in range(k)]
 expected.extend([tuple(range(k-1,-1,-1)),tuple((n-1)*k+b for b in range(k))]);assert F==expected
 E=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]))
 assert all(x==2 for x in E.values())
 return F,h(l.tobytes()),h(off.tobytes())
def arc(c):
 lens=np.linalg.norm(np.diff(c,axis=0),axis=1);ss=np.r_[0.,np.cumsum(lens)];return ss,float(ss[-1])
def station(c,t):
 i=min(len(c)-2,int(t*(len(c)-1)));u=t*(len(c)-1)-i;return c[i]*(1.-u)+c[i+1]*u
def distance_at(ss,t):
 i=min(len(ss)-2,int(t*(len(ss)-1)));u=t*(len(ss)-1)-i;return float(ss[i]*(1-u)+ss[i+1]*u)
def stats(a):
 if not len(a):return None
 return [float(x)for x in np.quantile(a,[0,.1,.5,.9,1.])]
W0={};ch=collections.defaultdict(list);depth={};leaves=collections.defaultdict(list);blooms=collections.defaultdict(list);fruits=collections.defaultdict(list)
for i,w in enumerate(W):
 depth[i]=0 if i==0 else depth[w['parent']]+1
 if i:ch[w['parent']].append(i)
for field,t in [('leaf_anchor_witnesses',leaves),('flower_anchor_witnesses',blooms),('fruit_anchor_witnesses',fruits)]:
 for w in auth[field]:t[w['axis']].append(float(w['station']))
roots=[i for i,w in enumerate(W)if 'root toe'in w['native_object']]
primary=[i for i,w in enumerate(W)if w['parent']==0 and w['parent_station']>.5 and i not in roots]
assert len(roots)==6 and len(primary)==(8 if slug=='jac'else 7)
with np.load(npz,allow_pickle=False)as z:
 R={i:sample(z[f'axis_{i:04d}_dates'],z[f'axis_{i:04d}_rings'],frame)for i in range(len(W))}
 C={i:x.mean(axis=1)for i,x in R.items()}
 for i,r in R.items():assert r.ndim==3 and r.shape[2]==3
 # Root-to-trunk contact in actual stored mature tissue, exact current
 # native ground key. Conservative upper/lower soil heights.
 trunk=R[0];tface,tloop,toff=mesh_faces(0,*trunk.shape[:2]);T=[tris2(trunk.reshape(-1,3),tface,j)for j in (0,1)]
 def signed(x,parent):
  return np.maximum(skin_batch(x,parent[0]),skin_batch(x,parent[1]))
 def ground_signed(x):
  a=np.array([soil_height(x,t)for t in soiltris]);return float(x[2]-a.max()),float(x[2]-a.min())
 foot=np.array([ground_signed(x)for x in trunk[0]]);rr=np.sqrt(np.mean(np.sum((trunk-C[0][:,None,:])**2,axis=2),axis=1))
 trunk_rad=np.linalg.norm(trunk[0,:,:2]-C[0][0,:2],axis=1)
 root_rows=[]
 for i in roots:
  a=R[i];F,lh,oh=mesh_faces(i,*a.shape[:2]);first=signed(a[0],T);cap_ground=np.array([ground_signed(x)for x in a[0]])
  top=a[np.arange(len(a)),np.argmax(a[:,:,2],axis=1)];soil_top=np.array([ground_signed(x)for x in top])
  root_rows.append(dict(axis=i,material_station=W[i]['parent_station'],exact_native_loop_sha256=lh,exact_native_face_offsets_sha256=oh,cap_vertex_count=len(first),cap_outside_parent_both_conservative_count=int(np.count_nonzero(first>2.e-6)),cap_outside_parent_and_above_actual_soil_count=int(np.count_nonzero((first>2.e-6)&(cap_ground[:,0]>2.e-6))),cap_max_outside_parent_m=float(first.max()),actual_root_cap_highest_possible_soil_clearance_m=float(cap_ground[:,1].max()),actual_midroot_max_confirmed_above_both_soil_triangulations_m=float(soil_top[2:-3,0].max()),actual_distal_root_highest_possible_soil_clearance_m=float(soil_top[-1,1]),actual_top_soil_clearance_intervals_by_ring_m=soil_top.tolist(),actual_root_axis_length_m=arc(C[i])[1]))
 # Primary and actual neighbouring second-order native closed-shell cap
 # witnesses; f738 Persian largest observed axis246 and its real neighbors.
 join_ids=primary+[i for j in primary for i in ch[j]]if slug=='jac'else primary+list(ch[246])
 joins=[];surfs={0:T};topo={}
 for i in join_ids:
  p=W[i]['parent'];a=R[i];n,k=a.shape[:2];F,lh,oh=mesh_faces(i,n,k)
  if p not in surfs:
   pp=R[p];fp,lp,op=mesh_faces(p,*pp.shape[:2]);surfs[p]=[tris2(pp.reshape(-1,3),fp,j)for j in (0,1)]
  first=signed(a[0],surfs[p]);secon=signed(a[1],surfs[p])
  parent_radius=np.sqrt(np.mean(np.sum((R[p]-C[p][:,None,:])**2,axis=2),axis=1))
  cr=np.sqrt(np.mean(np.sum((a-C[i][:,None,:])**2,axis=2),axis=1))
  t=float(W[i]['parent_station']);sr=float(station(parent_radius,t));st=station(C[p],t)
  gap=max(0.,float(np.linalg.norm(C[i][0]-st))-sr)
  # Closed cap outside any of two diagonal shells (positive conservative
  # distance) is a legitimate local geometry concern, not rendered seam.
  joins.append(dict(axis=i,parent_axis=p,depth=depth[i],material_station=t,actual_native_child_loop_sha256=lh,actual_native_child_offsets_sha256=oh,source_first_cap_vertex_count=k,actual_first_cap_outside_parent_any_diagonal_count=int(np.count_nonzero(first>2.e-6)),actual_first_cap_max_conservative_parent_skin_distance_m=float(first.max()),actual_first_cap_min_conservative_parent_skin_distance_m=float(first.min()),actual_second_ring_inside_parent_any_diagonal_count=int(np.count_nonzero(secon< -2.e-6)),actual_second_ring_max_conservative_parent_skin_distance_m=float(secon.max()),actual_native_parent_radius_m=sr,actual_child_cap_radius_m=float(cr[0]),actual_child_parent_cap_radius_ratio=float(cr[0]/sr),actual_centerline_radius_margin_gap_m=gap))
 # Native source lateral distribution and actual centerline arc. A high
 # chord/arc ratio is a straightness measure, not a universal species rule.
 rows=[];all_lat=[]
 for i,w in enumerate(W):
  if i==0 or i in roots:continue
  c=C[i];ss,L=arc(c)
  assert L>1.e-7
  delta=c[-1]-c[0];chord=float(np.linalg.norm(delta));assert chord>1.e-9
  u=delta/chord;dd=c-c[0];perp=dd-(dd@u)[:,None]*u
  ds=np.diff(c,axis=0);ll=np.linalg.norm(ds,axis=1);valid=ll>1.e-9
  # Some real late-formed terminal source axes have repeated latent
  # stations at the currently displayed age. Measure them explicitly;
  # never divide by zero or invent local tangent angles.
  tan=ds[valid]/ll[valid,None]
  ang=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',tan[1:],tan[:-1]),-1.,1.)))if len(tan)>1 else np.array([0.])
  cs=sorted(float(W[k]['parent_station'])for k in ch[i]);l0=sorted(leaves[i]);b0=sorted(blooms[i]);f0=sorted(fruits[i])
  starts=sorted(cs+l0+b0+f0);first=starts[0]if starts else 1.
  arclat=dict(axis=i,depth=depth[i],parent_axis=w['parent'],parent_material_station=w['parent_station'],actual_source_birth_frame=w['born'],actual_axis_arc_length_m=L,actual_chord_to_arc_ratio=chord/L,actual_max_perpendicular_departure_from_chord_m=float(np.max(np.linalg.norm(perp,axis=1))),actual_zero_or_near_zero_length_latent_segments=int(np.count_nonzero(~valid)),actual_max_consecutive_nonzero_segment_tangent_change_deg=float(ang.max()),actual_child_axes=len(cs),actual_child_material_stations=cs,actual_first_child_axis_station=cs[0]if cs else None,actual_arc_m_before_first_child_axis=distance_at(ss,cs[0])if cs else None,actual_first_any_direct_child_or_organ_station=first,actual_bare_initial_arc_to_first_child_or_organ_m=distance_at(ss,first),actual_max_interchild_station_gap=max(np.diff(cs).tolist())if len(cs)>1 else None,actual_direct_leaf_actors=len(l0),actual_direct_flower_actors=len(b0),actual_direct_fruit_actors=len(f0))
  all_lat.append(arclat)
  if i in primary or (depth[i]==2 and w['parent']in primary):rows.append(arclat)
summarydepth={}
for k in sorted(set(depth.values())):
 a=[x for x in all_lat if x['depth']==k];summarydepth[str(k)]=dict(nonroot_wood_axes=len(a),source_direct_leaf_actor_count=sum(len(leaves[i])for i in depth if depth[i]==k),source_direct_bloom_actor_count=sum(len(blooms[i])for i in depth if depth[i]==k),source_chord_to_arc_ratio_quantiles=stats([x['actual_chord_to_arc_ratio']for x in a]),source_wood_arc_before_first_direct_child_or_organ_m_quantiles=stats([x['actual_bare_initial_arc_to_first_child_or_organ_m']for x in a]),source_axes_with_latent_zero_segments=sum(x['actual_zero_or_near_zero_length_latent_segments']>0 for x in a))
p0=[x for x in rows if x['axis']in primary]
root_proof=dict(scope='Original actual root-to-trunk skin and soil-key contact. Actual ground key triangles and both native trunk shell triangulations used. Exposed root cap point requires both parent outside and above actual soil; hidden below-soil overlap is not visible flaw. No surface weld or photo claim.',actual_trunk_source_loop_sha256=tloop,actual_trunk_source_face_offsets_sha256=toff,actual_trunk_foot_cap_max_possible_above_actual_soil_m=float(foot[:,1].max()),actual_trunk_foot_cap_max_confirmed_above_both_soil_m=float(foot[:,0].max()),actual_trunk_base_radius_m=float(rr[0]),actual_trunk_ring_1_radius_m=float(rr[1]),actual_trunk_ring_2_radius_m=float(rr[2]),actual_trunk_base_to_second_ring_radius_ratio=float(rr[0]/rr[2]),actual_trunk_base_xy_radial_variation_quantiles_m=stats(trunk_rad.tolist()),actual_root_rows=root_rows)
result=dict(scope='Actual current native source root/branch topology and measured shaft anatomy. Provisional Jacaranda taxon remains unconfirmed; visual interpretation is not a field specimen diagnosis. No new source scene, geometry edit, fused bark, native optical or whole collision claim.',source_species=auth['species'],source_master_sha256=M,source_author_sha256=A,source_ground_audit_witness_sha256=sha(gw),source_actual_ring_archive_sha256=sha(npz),actual_source_native_frame=frame,actual_source_optical_provenance=optical,actual_source_root_collars=root_proof,actual_primary_and_adjacent_native_wood_join_rows_sha256=h(canon(joins)),actual_primary_and_adjacent_native_wood_join_count=len(joins),actual_primary_and_adjacent_native_cap_exposure_summary=dict(primary_cap_exposed_count=sum(x['actual_first_cap_outside_parent_any_diagonal_count']>0 for x in joins if x['depth']==1),adjacent_cap_exposed_count=sum(x['actual_first_cap_outside_parent_any_diagonal_count']>0 for x in joins if x['depth']==2),primary_cap_max_skin_distance_m=max(x['actual_first_cap_max_conservative_parent_skin_distance_m']for x in joins if x['depth']==1),adjacent_cap_max_skin_distance_m=max(x['actual_first_cap_max_conservative_parent_skin_distance_m']for x in joins if x['depth']==2),all_actual_source_join_centerline_margin_gap_max_m=max(x['actual_centerline_radius_margin_gap_m']for x in joins)),actual_primary_native_join_rows=[x for x in joins if x['depth']==1],actual_worst_adjacent_native_join_rows=sorted((x for x in joins if x['depth']==2),key=lambda x:x['actual_first_cap_max_conservative_parent_skin_distance_m'],reverse=True)[:8],actual_source_total_wood_axes=len(W),actual_source_primary_mature_scaffolds=len(primary),actual_source_all_nonroot_lateral_rows_digest=h(canon(all_lat)),actual_source_depth_attachment_summary=summarydepth,actual_primary_and_secondary_lateral_rows_sha256=h(canon(rows)),actual_primary_lateral_rows=p0,actual_secondary_native_lateral_row_count=sum(x['depth']==2 for x in rows),actual_secondary_shaft_straightness_quantiles=stats([x['actual_chord_to_arc_ratio']for x in rows if x['depth']==2]),actual_secondary_initial_bare_arc_m_quantiles=stats([x['actual_bare_initial_arc_to_first_child_or_organ_m']for x in rows if x['depth']==2]),actual_secondary_worst_long_bare_shaft_rows=sorted((x for x in rows if x['depth']==2),key=lambda x:x['actual_bare_initial_arc_to_first_child_or_organ_m'],reverse=True)[:6],actual_primary_arc_before_first_child_m_quantiles=stats([x['actual_arc_m_before_first_child_axis']for x in p0 if x['actual_arc_m_before_first_child_axis']is not None]),actual_primary_chord_arc_ratio_quantiles=stats([x['actual_chord_to_arc_ratio']for x in p0]),actual_primary_direct_leaf_actors=sum(x['actual_direct_leaf_actors']for x in p0),actual_primary_direct_bloom_actors=sum(x['actual_direct_flower_actors']for x in p0),actual_primary_first_child_station_quantiles=stats([x['actual_first_child_axis_station']for x in p0 if x['actual_first_child_axis_station']is not None]))
print(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n',end='')
