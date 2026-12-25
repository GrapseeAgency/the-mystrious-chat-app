"""Actual pure Persian V4.2 mature bare union shell source audit.
Exact current native polygon loops and source independently stock-checked
stored ring payloads. Twelve persistent primary branch shells (seven mature crown scaffold and five original juvenile) vs trunk at f738.
Conservative two quad diagonal triangulations, not a fused mesh, render, BVH
scene-ray, collision simulation or photographic optical assessment.
"""
from pathlib import Path
import hashlib,json,sys,math,collections
import numpy as np
base=Path(sys.argv[1]);sys.argv=[sys.argv[0],str(base),'persian-silk-tree']
def fd(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
src=base/'structural-realism/persian-jacaranda-intrinsic-bark-study/actual-native-bark-and-leaf-source-census.py'
assert fd(src)=='e1722a8ff660c49a6d3bbe2a576b2041c932231dbf1e95e32a8cef16afb1c436'
s=src.read_text().split('mt={};counts=')[0]
exec(compile(s,src.name,'exec'))
array=base/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz'
assert fd(array)=='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
stock=p.parent/'independent-stock-v42-season-attempt1/native-v42-season-reopen.json'
assert fd(stock)=='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3'
proof=json.loads(stock.read_text());assert proof['native_master_sha256']==M and proof['native_author_sha256']==A
pose=proof['actual_reopened_native_pose_checks']['738'];assert pose['visible_wood_axes']==576 and pose['actual_native_world_transform_max_residual']==0. and pose['actual_supported_wood_max_gap_m']==0.
assert pose['actual_nonzero_organ_world_support_count']==118
assert author['supported_juvenile_emergence_revision']['maximum_actual_adult_world_matrix_difference']==0.
def h(a):return hashlib.sha256(a.tobytes()).hexdigest()
def attr(m,d,name,typ,dtype,n):
 off=ME['fields'][d]['offset'];N=intfield(m,CD,'totlayer',off);b=by[val(m,CD,'*layers',shift=off)];out=[]
 for j in range(N):
  u=j*CL['sdna_size']
  if txt(b,CL,'name[68]',u)==name:
   assert intfield(b,CL,'type',u)==typ;k=by[val(b,CL,'*data',shift=u)]
   assert k['length']==n*np.dtype(dtype).itemsize
   out.append(np.frombuffer(raw,dtype=dtype,count=n,offset=k['off']).copy())
 assert len(out)==1
 return out[0]
def topology(i,n,k):
 o=objs[W[i]['native_object']];m=by[val(o,OB,'*data')];nv,edge,nf,nl=(intfield(m,ME,x)for x in ('totvert','totedge','totpoly','totloop'))
 assert nv==n*k
 ed=attr(m,'edata','.edge_verts',46,'<i4',edge*2).reshape(-1,2)
 loop=attr(m,'ldata','.corner_vert',11,'<i4',nl)
 b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==4*(nf+1)
 offs=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=b['off']).copy()
 faces=[tuple(loop[offs[j]:offs[j+1]])for j in range(nf)]
 expect=[(a*k+i,a*k+(i+1)%k,(a+1)*k+(i+1)%k,(a+1)*k+i)for a in range(n-1)for i in range(k)]
 expect.extend([tuple(range(k-1,-1,-1)),tuple((n-1)*k+i for i in range(k))])
 assert faces==expect,(i,faces[:1],expect[:1])
 E=collections.Counter()
 for f in faces:
  for a,b in zip(f,f[1:]+f[:1]):E[tuple(sorted((a,b)))]+=1
 assert all(v==2 for v in E.values())and set(E)==set(tuple(sorted(x))for x in ed.tolist())
 return dict(faces=faces,edges=ed,source_loop_sha256=h(loop),source_face_offsets_sha256=h(offs),source_edge_vertices_sha256=h(ed),individual_native_shell_all_edges_two_faces=True,native_wood_mesh_name=txt(m,ID,'name[66]')[2:])
def sample(d,v,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j==len(d):return v[-1].astype('f8')
 u=(f-d[j-1])/float(d[j]-d[j-1]);return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
def triangles(v,faces,mode):
 rows=[];fi=[]
 for j,f in enumerate(faces):
  q=f if mode==0 else f[1:]+f[:1]
  for k in range(1,len(q)-1):rows.append((q[0],q[k],q[k+1]));fi.append(j)
 t=v[np.asarray(rows,dtype='i4')]
 cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);norm=np.linalg.norm(cross,axis=1)
 assert np.min(norm)>1.e-13
 return t,cross/norm[:,None],np.asarray(fi,dtype='i4')
def nearest(p,t,n):
 a,b,c=t[:,0],t[:,1],t[:,2];u=b-a;v=c-a;x=p-a
 dot=lambda x,y:np.einsum('ij,ij->i',x,y)
 u2=dot(u,u);v2=dot(v,v);uv=dot(u,v);ux=dot(u,x);vx=dot(v,x)
 denom=u2*v2-uv*uv;assert np.min(denom)>0.
 r=(v2*ux-uv*vx)/denom;s=(u2*vx-uv*ux)/denom
 q=a+r[:,None]*u+s[:,None]*v
 inside=(r>=0)&(s>=0)&(r+s<=1)
 d=np.where(inside,dot(q-p,q-p),np.inf)
 for start,end in ((a,b),(b,c),(c,a)):
  e=end-start;t0=np.clip(dot(p-start,e)/dot(e,e),0.,1.);m=start+t0[:,None]*e
  d=np.minimum(d,dot(m-p,m-p))
 j=int(np.argmin(d));return float(np.sqrt(max(0.,d[j]))),n[j]
def classify(p,t,n):
 # Closed oriented shell winding. No nearest-normal inside shortcut at
 # strongly curved, faceted cambial tissue. Mark near-surface ambiguities.
 v=t-p;u0,u1,u2=v[:,0],v[:,1],v[:,2]
 a,b,c=(np.linalg.norm(x,axis=1)for x in (u0,u1,u2))
 dot=lambda x,y:np.einsum('ij,ij->i',x,y)
 det=dot(u0,np.cross(u1,u2));den=a*b*c+dot(u0,u1)*c+dot(u1,u2)*a+dot(u2,u0)*b
 wind=abs(float(np.sum(2*np.arctan2(det,den)))/(4*math.pi))
 dist,normal=nearest(p,t,n)
 if dist>2.e-6:assert min(abs(wind),abs(wind-1.))<1.e-5
 return bool(wind>.5),dist,normal
def face_normal(v,f):
 a=v[list(f)];b=np.roll(a,-1,axis=0);x=np.sum(np.cross(a,b),axis=0);q=np.linalg.norm(x);assert q>1.e-11
 return x/q
def profile(parent,child,t,n,diag):
 V=child.reshape(-1,3);k=child.shape[1]
 ans=[classify(x,t,n)for x in V]
 inside=np.asarray([q[0]for q in ans]);dist=np.asarray([q[1]for q in ans]);signed=np.where(inside,-dist,dist)
 out=[]
 for i in range(len(child)):
  a=signed[i*k:(i+1)*k];near=np.sum(np.abs(a)<=2.e-6)
  out.append(dict(ring=i,inside_parent_shell_vertices=int(np.sum(a< -2.e-6)),outside_parent_shell_vertices=int(np.sum(a>2.e-6)),within_two_um_surface_band_vertices=int(near),signed_parent_skin_distance_m_quantiles=[float(x)for x in np.quantile(a,[0,.5,1])]))
 return out,inside,dist
primary=[i for i,w in enumerate(W)if w['parent']==0 and 'root toe'not in w['native_object']]
assert len(primary)==12 and 246 in primary and sum(W[i]['parent_station']>.5 for i in primary)==7
frame=738
with np.load(array,allow_pickle=False)as z:
 rr={}
 for i in [0]+primary:
  d=z['axis_%04d_dates'%i];v=z['axis_%04d_rings'%i];r=sample(d,v,frame);assert r.shape[:2]==(13,11)
  rr[i]=(r,topology(i,*r.shape[:2]))
 parent,pt=rr[0];pa=parent.reshape(-1,3);parent_tris=[triangles(pa,pt['faces'],mode)for mode in (0,1)]
 centers=parent.mean(1);rad=np.sqrt(np.mean(np.sum((parent-centers[:,None,:])**2,axis=2),axis=1))
 rows=[]
 for i in primary:
  child,ct=rr[i];v=child.reshape(-1,3);w=W[i];t0=float(w['parent_station'])*(len(centers)-1);j=min(len(centers)-2,int(t0));seat=centers[j]*(1-t0+j)+centers[j+1]*(t0-j)
  err=float(np.linalg.norm(child[0].mean(0)-seat));owner_radius=float(rad[j]*(1-t0+j)+rad[j+1]*(t0-j));gap=max(0.,err-owner_radius);assert gap<.001
  results=[profile(parent,child,t,n,mode)for mode,(t,n,_)in enumerate(parent_tris)]
  q0,inside0,d0=results[0];q1,inside1,d1=results[1]
  p0,n0,_=parent_tris[0]
  # Actual child shell edge crossing candidates. Estimate junction surface
  # tangent mismatch at one conservative polygon-surface triangulation; no
  # assertion of continuous welded seam or real observed surface normals.
  faceedges=collections.defaultdict(list)
  normals=[face_normal(v,f)for f in ct['faces']]
  for no,f in enumerate(ct['faces']):
   for a,b in zip(f,f[1:]+f[:1]):faceedges[tuple(sorted((a,b)))].append(no)
  crossing=[]
  for a,b in ct['edges']:
   a=int(a);b=int(b)
   if inside0[a]==inside0[b]or min(d0[a],d0[b])<2.e-6:continue
   a0=v[a].copy();b0=v[b].copy();sign=inside0[a]
   for _ in range(20):
    q=(a0+b0)*.5;inside,_,_=classify(q,p0,n0)
    if inside==sign:a0=q
    else:b0=q
   q=(a0+b0)*.5;gap,normal=nearest(q,p0,n0)
   faces=faceedges[tuple(sorted((a,b)))];assert len(faces)==2
   cn=normals[faces[0]]+normals[faces[1]];length=np.linalg.norm(cn)
   if length<1.e-8:continue
   cn/=length;acute=math.degrees(math.acos(float(np.clip(abs(cn@normal),0.,1.))))
   crossing.append(dict(edge=[a,b],child_ring_indices=[a//11,b//11],approximate_parent_child_skin_crossing_m=q.tolist(),sampled_parent_surface_distance_m=gap,approximate_acute_surface_normal_separation_deg=acute))
  angles=[q['approximate_acute_surface_normal_separation_deg']for q in crossing]
  compact={k:v for k,v in ct.items()if k not in ('faces','edges')}
  rows.append(dict(axis=i,parent_axis=0,material_station=w['parent_station'],actual_primary_class='mature_crown_scaffold'if w['parent_station']>.5 else 'persistent_juvenile_primary',exact_native_child_topology=compact,actual_stored_child_first_ring_centerline_to_parent_centerline_m=err,actual_owner_station_rms_radius_m=owner_radius,actual_centerline_radius_margin_seat_gap_m=gap,child_first_cap_inside_parent_shell_count_diagonal0=q0[0]['inside_parent_shell_vertices'],child_first_cap_inside_parent_shell_count_diagonal1=q1[0]['inside_parent_shell_vertices'],child_ring_vertex_count=11,actual_primary_shell_ring_classification_diagonal0=q0,actual_primary_shell_ring_classification_diagonal1=q1,diagonal_choice_inside_classification_differences=int(np.count_nonzero(inside0!=inside1)),diagonal_choice_max_surface_distance_difference_m=float(np.max(np.abs(d0-d1))),actual_sampled_child_shell_crossings=len(crossing),approximate_sampled_surface_normal_separation_degrees_quantiles=[float(x)for x in np.quantile(angles,[0,.1,.5,.9,1])]if angles else None,actual_sampled_surface_crossings=crossing))
res=dict(scope='Actual current Persian V4.2 bare f738 individual closed trunk and primary branch shell geometry. Two conservative triangulations of exact native polygon loops plus independently byte-verified source absolute ring arrays. Sampled shell crossings/acute tangent separation only; no welded/continuous cambium, visual seam, actual photo, or whole collision proof.',native_master_sha256=M,native_author_sha256=A,exact_stock_season_receipt_sha256=fd(stock),exact_stored_ring_array_sha256=fd(array),source_frame=frame,actual_native_wood_axes=576,actual_visible_dry_crop_actors=118,actual_primary_nonroot_branches=len(primary),actual_mature_crown_scaffold_primary_branches=7,actual_persistent_juvenile_primary_branches=5,source_trunk_exact_topology={k:v for k,v in pt.items()if k not in ('faces','edges')},actual_all_individual_parent_child_shells_closed_and_not_shared_mesh=True,actual_primary_bare_union_rows=rows)
for q in res['actual_primary_bare_union_rows']:
 x=q.pop('actual_sampled_surface_crossings');q['all_crossing_rows_sha256']=hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 if q['axis']==246:
  q['actual_selected_crossing_rows']=sorted(x,key=lambda y:y['approximate_acute_surface_normal_separation_deg'])[:4]+sorted(x,key=lambda y:y['approximate_acute_surface_normal_separation_deg'])[-4:]
 else:
  z=q.pop('actual_primary_shell_ring_classification_diagonal1')
  q['actual_diagonal1_ring_inside_counts']=[r['inside_parent_shell_vertices']for r in z]
  q['actual_diagonal1_ring_outside_counts']=[r['outside_parent_shell_vertices']for r in z]
res['crossing_scope']='Compact source witness retains every ring profile/diagonal counts plus exact per-branch crossing list digest; selected actual largest fork samples only. Full lists exist in pure run and are generated deterministically by the source before this summary.'
print(json.dumps(res,ensure_ascii=False,separators=(',',':')))
