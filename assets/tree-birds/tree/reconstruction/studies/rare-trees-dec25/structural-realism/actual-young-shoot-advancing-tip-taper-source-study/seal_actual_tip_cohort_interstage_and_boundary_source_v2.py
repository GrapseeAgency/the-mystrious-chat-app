"""Source complete sampled local cohort interstage and real material
insertion plan from exact previous dynamic and bridge receipts. All
same-topology midpoint local fan contacts, original stock local source
handoff region distance bounded. Boundary is a measured small geometry
difference, not exact surface continuity or optical/native acceptance.
No Blender/native/Git.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
PINS={'jac':('5dcc12f1c69a13b8e9318c01047ad00609fd8a3893802bcf8d16c0e6e6b3ebf1','fd0d73f3c4a2c6ef53e66470067506defc1332b43a7445233967a53ebfa5f274'),'silk':('7e50982e1b4099915447e42288491017aa94be44032a9d0c783a3e6ca4306aff','7a3369b5c9f317497609f9aa8f4a24c845ba8a8202e8daad53b3dac0f96fbb29')}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def tris(f,mode):
 out=[]
 for z in f:
  q=z if mode==0 else z[1:]+z[:1];out.extend((q[0],q[j],q[j+1])for j in range(1,len(q)-1))
 return np.asarray(out,dtype='i4')
def distance_points_to_triangles(p,T):
 out=[];a=T[:,0];u=T[:,1]-a;v=T[:,2]-a;uu=np.sum(u*u,1);vv=np.sum(v*v,1);uv=np.sum(u*v,1);den=uu*vv-uv*uv;n=np.cross(u,v);nn=np.sum(n*n,1);valid=(den>1.e-40)&(nn>1.e-40)
 for start in range(0,len(p),128):
  x=p[start:start+128,None,:]-a[None,:,:];q=np.einsum('pti,ti->pt',x,u);r=np.einsum('pti,ti->pt',x,v)
  z=(q*vv-r*uv)/np.where(valid,den,1.);w=(r*uu-q*uv)/np.where(valid,den,1.);inside=valid[None,:]&(z>=0.)&(w>=0.)&(z+w<=1.)
  n0=np.einsum('pti,ti->pt',x,n);best=np.where(inside,n0*n0/np.where(valid,nn,1.),np.inf)
  for j in range(3):
   b=T[:,j];c=T[:,(j+1)%3];edge=c-b;ee=np.sum(edge*edge,1);x0=p[start:start+128,None,:]-b[None,:,:];k=np.clip(np.einsum('pti,ti->pt',x0,edge)/np.where(ee>0.,ee,1.),0.,1.);z0=x0-k[:,:,None]*edge
   best=np.minimum(best,np.sum(z0*z0,axis=2))
  out.append(np.sqrt(best.min(1)))
 return np.concatenate(out)
def sample(T,N):
 w=np.array([(i/N,j/N,1.-(i+j)/N)for i in range(N+1)for j in range(N+1-i)])
 return np.einsum('si,tij->tsj',w,T).reshape(-1,3)
def edge(T):return float(np.linalg.norm(np.roll(T,1,axis=1)-T,axis=2).max())
def local_contact(x,f,k,K):
 rows=[];bad=0
 for fan in (0,1):
  T=tris(f,fan);Q=x[T];n=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);area=np.linalg.norm(n,axis=1);vol=float(np.einsum('ij,ij->i',Q[:,0],np.cross(Q[:,1],Q[:,2])).sum()/6.)
  edited=np.max(T//11,axis=1)>=k;L=Q.min(1);H=Q.max(1);i,j=np.nonzero(np.all((L[:,None]<=H[None,:]+K['TOL'])&(L[None,:]<=H[:,None]+K['TOL']),axis=2));m=(i<j)&(edited[i]|edited[j])&~np.any(T[i,:,None]==T[j,None,:],axis=(1,2));i=i[m];j=j[m];hit=K['sat'](Q[i],Q[j]);b=int(hit.sum())+int(np.sum(edited&(area<1.e-18)))+int(vol<=0.);bad+=b
  rows.append(dict(fan=fan,actual_local_changed_pair_tests=len(i),actual_local_new_cap_contact_triangle_pairs=np.column_stack([i[hit],j[hit]]).tolist(),actual_local_signed_volume_m3=vol,actual_local_changed_degenerate_count=int(np.sum(edited&(area<1.e-18)))))
 return bad,rows
def main(base,slug):
 root=base/'structural-realism';study=root/'actual-young-shoot-advancing-tip-taper-source-study';dyn=study/'actual-preleaf-dynamic-pointed-source-topology-v2-attempt1'/(slug+'.json');bridge=study/'actual-material-ring-insertion-bridge-source-attempt1'/(slug+'.json');assert (sha(dyn),sha(bridge))==PINS[slug]
 D=read(dyn);B=read(bridge);assert D['actual_local_candidate_source_dynamic_gate_pass']and B['actual_candidate_local_bridge_pass']
 code=study/'actual_pioneer_growing_tip_local_taper_candidate_v1.py';assert sha(code)=='06fe19f3ffe62e7dd19764c941fae826569a6832703c135189a66e7582bd9438';F={'__name__':'source_cohort'};exec(compile(code.read_bytes(),code.name,'exec'),F);p=F['P'][slug];g=root/p['ring'];tx=root/p['trans'];assert sha(g)==p['R']and sha(tx)==p['T'];G=np.load(g);T=np.load(tx);st='axis_%04d_'%p['axis'];d=G[st+'dates'];v=G[st+'rings'];td=T[st+'dates'];sc=T[st+'uniform_scale']
 kern=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(kern)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kern.read_bytes(),kern.name,'exec'),K)
 live=[r for r in D['source_candidate_all_local_states']if 'source_local_topology_xyz_float32_m'in r]
 co=[];checks=[];bad=0
 for k in (2,4):
  Q=[r for r in live if r['actual_source_physical_front_idx']==k];times=[r['source_date']for r in Q];X=[np.asarray(r['source_local_topology_xyz_float32_m'],dtype='f4')for r in Q];f=[tuple(z)for z in Q[0]['source_local_topology_faces']]
  assert all(tuple(tuple(z)for z in r['source_local_topology_faces'])==tuple(f)for r in Q)
  if k==4:
   x0=np.asarray(B['actual_native_candidate_same_topology_bridge_start_xyz_float32_m'],dtype='f4');assert hd(x0)==B['actual_material_ring_insertion_start_geometry_sha256']and B['actual_native_candidate_same_topology_bridge_face_list']==[list(z)for z in f]and hd(X[0])==B['actual_next_cap_geometry_sha256']
   times=[48.]+times;X=[x0]+X
  for j in range(len(X)-1):
   assert abs(times[j+1]-times[j]-.25)<1.e-12;mt=(times[j]+times[j+1])*.5;u=(X[j].astype('f8')+X[j+1].astype('f8'))*.5;s=float(np.interp(mt,td,sc))
   old=F['interp'](d,v,mt).reshape(-1,3);assert np.max(abs(u[:11*(2 if k==4 and j==0 else k)]-old[:11*(2 if k==4 and j==0 else k)]))<2.e-7
   aa,rr=local_contact(u*s,f,k,K);bad+=aa;checks.append(dict(source_midpoint_native_date=mt,source_candidate_cohort_front=k,actual_source_changed_local_contact_or_degenerate_count=aa,source_actual_local_proof=rr))
  co.append(dict(candidate_topology_cohort_front=k,actual_original_actor_id=p['axis'],source_native_helper_absolute_key_source_frames=times,source_native_helper_mesh_face_list=f,source_native_helper_complete_key_xyz_float32_sha256=[hd(x)for x in X],source_native_helper_all_point_count=len(X[0]),source_native_helper_first_key_sha256=hd(X[0]),source_native_helper_last_key_sha256=hd(X[-1]),source_native_helper_point_values= [x.tolist()for x in X]))
 bounds=[]
 for r in (live[0],live[-1]):
  t=r['source_date'];k=r['actual_source_physical_front_idx'];s=float(np.interp(t,td,sc));old=F['interp'](d,v,t).reshape(-1,3)*s;new=np.asarray(r['source_local_topology_xyz_float32_m'],dtype='f8')*s
  formed=float(np.linalg.norm(new[:11*(k+1)]-old[:11*(k+1)],axis=1).max());checks0=[]
  for fan in (0,1):
   T0=K['indices'](13,11,fan);T1=tris([tuple(z)for z in r['source_local_topology_faces']],fan)
   # Region beyond root live-front ring only; retained preceding stem
   # faces have an explicit corresponding-coordinate bound above.
   a0=old[T0[np.min(T0//11,axis=1)>=k]];b0=new[T1[np.min(T1//11,axis=1)>=k]]
   assert len(a0)>0 and len(b0)>0
   N=6;q0=sample(a0,N);q1=sample(b0,N)
   # Closest point on opposite tail triangles is a distance upper bound
   # for full opposite surface. Any point on a sampled triangle lies
   # within max-edge/N of a sample, by barycentric microtriangle diameter.
   da=float(distance_points_to_triangles(q0,b0).max());db=float(distance_points_to_triangles(q1,a0).max());ba=da+edge(a0)/N;bb=db+edge(b0)/N
   checks0.append(dict(fan=fan,old_stock_tail_to_new_cap_sampled_max_m=da,new_cap_to_old_stock_tail_sampled_max_m=db,old_stock_tail_to_new_cap_continuous_surface_distance_upper_bound_m=ba,new_cap_to_old_stock_tail_continuous_surface_distance_upper_bound_m=bb,corresponding_existing_formed_surface_displacement_upper_bound_m=formed))
  bounds.append(dict(actual_candidate_boundary_nearby_source_date=t,actual_source_unchanged_stock_boundary_date=38. if r is live[0]else 64.,source_measured_local_bidirectional_handoff_surface_distance_bounds=checks0,source_boundary_surface_not_exact_identical=True))
 return dict(scope='Actual prior source dynamic young cap local topology and exact physical ring insertion bridge, all same-cohort new local source half-quarter midpoint changed contacts and original local tail-to-cap boundary geometry distance bound. Exact helper geometry cohort positions and source keys ready for future native isolation/readback. Old original source unchanged before f38 and after f64. Boundary handoff is a bounded local source micro-geometry change, not exact surface or actual rendered continuity. No native/Git.',species_slug=slug,actual_original_source_axis=p['axis'],exact_actual_dynamic_local_source_gate_sha256=sha(dyn),exact_actual_material_ring_insertion_bridge_gate_sha256=sha(bridge),actual_new_local_same_cohort_interstage_bad_count=bad,actual_all_local_same_cohort_midpoint_checks=checks,actual_candidate_original_stock_interval_source_boundaries_exact=[38.,64.],actual_candidate_native_helper_active_source_interval=[38.25,64.],actual_candidate_native_helper_cohort_switch_source_date=48.,actual_local_stock_candidate_boundary_bounds=bounds,actual_full_new_raw_native_helper_cohort_source_geometry_plans=co,actual_no_native_decode_or_launch=True,actual_candidate_sampled_local_interstage_source_pass=bad==0)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PINS
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
