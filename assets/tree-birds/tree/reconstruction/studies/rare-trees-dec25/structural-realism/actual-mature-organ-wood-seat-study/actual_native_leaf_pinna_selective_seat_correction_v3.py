"""Actual V3 selective shared native leaf donor proximal pinna seat correction.
Read only five existing adult leaf donor meshes per species through
exact native SDNA source, fixed original recipe vertex/face ordering,
actual basic/nyctinasty shape keys. No graph-wide donor crawl. For an
actually detached pinna root, move ONLY its first native root ring
to the true nearest central rachis centerline. The second and third
tube rings and every leaflet vertex remain exactly unchanged. Local
bent proximal collar, not a pinna subtree translation. Every central
tube, organ origin, leaf blade, fold action, clock and owner retained. Actual
donor-local root seat witness only; full internal leaf collisions,
native source author and close art remain separate.
"""
from pathlib import Path
import json,hashlib,sys,ast,math
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';folder=root/'actual-mature-organ-wood-seat-study'
forecast=folder/'actual-leaf-pinna-source-recipe-seat-forecast-v2-attempt1'/(slug+'-source-recipe-seat-forecast.json')
prior=folder/'actual-mature-terminal-donor-support-attempt1'/(slug+'-actual-mature-terminal-donor-support.json')
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
assert sha(forecast)=={'jac':'2b1a1c2e1542a35f2b724d63a219f3bc0323c78fcecee3fbe3e7239afe64ffcc','silk':'de1684148db92ccb26b8ac7b7767765764a996f3bf69963860e8ed42c974e51f'}[slug]
f=read(forecast);q=read(prior);assert sha(prior)==f['source_actual_existing_donor_root_census_sha256']
previous=folder/'actual-native-leaf-pinna-selective-seat-v2-attempt1'/(slug+'-actual-leaf-pinna-seat-candidate.json')
prevfocal=folder/'actual-leaf-pinna-internal-contact-focal-v2-attempt1'/('jac-donor-6-actual-focal.json'if slug=='jac'else'silk-donor-3-actual-focal.json')
assert sha(previous)=={'jac':'cf4c78ec4d492d6ff09864a3de982b08a89e668170af7a5edfa36eb92644dd89','silk':'8d225104ec5e95c0b0fedf72b36e58a320721090dfdcc6980afea92042467273'}[slug]
assert sha(prevfocal)=={'jac':'a14b911b40817f59934a3864f5a59e5e7eee53a22da9ab83a4942fea27fcf366','silk':'3a766dbbf2e45b72c4dbec22dbe5a4c2ee1311c3797aa8b22dd12b0943e68a3c'}[slug]
assert read(prevfocal)['actual_failure_count']==(85 if slug=='jac'else 0)
src=folder/'audit_actual_mature_terminal_organ_donor_support.py';assert sha(src)=='34b2aa50453a53210cc66eaa9400acb99dacab5cf87ce3ad6fe10a4453efcab3'
text=src.read_text();mark='dates=np.array(';assert text.count(mark)==1
S={};argv=sys.argv[:];sys.argv=[str(src),str(base),slug];exec(compile(text.split(mark)[0],src.name,'exec'),S);sys.argv=argv
G=S['G'];raw=S['raw'];by=S['by'];val=S['val'];iv=S['iv'];seq=S['seq'];txt=S['txt'];objs=S['objs'];O,ME,ID,CD,CL,KEY,KB=(S[k]for k in('O','ME','ID','CD','CL','KEY','KB'))
assert G['M']==q['source_master_sha256']and G['A']==q['source_author_sha256']
inter=root/'persian-v42-bare-union-source-audit/verify_primary_cap_seating_all_integer_interstage.py'
assert sha(inter)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8'
ns={'np':np,'math':math};fn=[n for n in ast.parse(inter.read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='batch_distance'];assert len(fn)==1;exec(compile(ast.Module(body=fn,type_ignores=[]),inter.name,'exec'),ns);dist=ns['batch_distance']
def layer(m,dom,n,typ,dt,count):
 off=ME['fields'][dom]['offset'];b=by[val(m,CD,'*layers',shift=off)];a=[]
 for j in range(iv(m,CD,'totlayer',off)):
  k=j*CL['sdna_size']
  if txt(b,CL,'name[68]',k)==n:
   assert iv(b,CL,'type',k)==typ;t=by[val(b,CL,'*data',shift=k)];assert t['length']==(count*np.dtype(dt).itemsize+3)//4*4
   a.append(np.frombuffer(raw,dtype=dt,count=count,offset=t['off']))
 assert len(a)==1;return a[0]
def faces(start,n,k):
 a=[(start+j*k+i,start+j*k+(i+1)%k,start+(j+1)*k+(i+1)%k,start+(j+1)*k+i)for j in range(n-1)for i in range(k)]
 a.extend([tuple(start+i for i in range(k-1,-1,-1)),tuple(start+(n-1)*k+i for i in range(k))]);return a
def nearest(x,c):
 a=c[:-1];d=c[1:]-a;u=np.clip(np.sum((x-a)*d,axis=1)/np.sum(d*d,axis=1),0,1);v=a+u[:,None]*d;r=np.linalg.norm(v-x,axis=1);j=int(np.argmin(r))
 return j,float(u[j]),v[j],float(r[j])
kernel=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py'
assert sha(kernel)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'
K={};exec(compile(kernel.read_bytes(),kernel.name,'exec'),K)
def cap_intersects(central,ring):
 count=0
 for fan in(0,1):
  p=central[K['indices'](4,5,fan)]
  z=ring[np.asarray([(fan,(fan+1)%4,(fan+2)%4),(fan,(fan+2)%4,(fan+3)%4)],dtype='i4')]
  a=np.repeat(z,len(p),axis=0);b=np.tile(p,(len(z),1,1));count+=int(np.count_nonzero(K['sat'](a,b)))
 return count
def shell(v,points):
 fs=faces(0,4,5);tris=[]
 for mode in(0,1):
  out=[]
  for a in fs:
   q=a if mode==0 else a[1:]+a[:1]
   out.extend((q[0],q[j],q[j+1])for j in range(1,len(q)-1))
  tris.append(v[np.array(out,dtype='i4')])
 a=dist(points,tris[0]);b=dist(points,tris[1]);return np.minimum(a,b),np.maximum(a,b)
rows=[];all_before=all_after=0
for r in f['source_recipe_pinna_rows']:
 name=r['donor'];k=int(name.rsplit(' ',1)[1]);o=objs['Leaf morphology template %02d'%k];m=by[val(o,O,'*data')];assert txt(m,ID,'name[66]')[2:]==name
 nv,nf,nl=[iv(m,ME,k)for k in('totvert','totpoly','totloop')]
 v=layer(m,'vdata','position',48,'<f4',nv*3).reshape(-1,3);l=layer(m,'ldata','.corner_vert',11,'<i4',nl);b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==(nf+1)*4
 off=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=b['off'])
 assert hd(v)==q['actual_native_rooted_leaf_flower_donor_rows'][name]['actual_mesh_vertex_sha256']and nv==r['source_recipe_predicted_native_vertex_count']
 ct=faces(0,4,5);assert len(ct)==17 and [tuple(l[off[j]:off[j+1]].tolist())for j in range(17)]==ct
 P=r['source_original_pinna_pairs'];N=r['source_original_leaflet_pairs_per_pinna'];stride=12+14*N;face_stride=10+12*N;assert nf==17+2*P*face_stride
 central=v[:20].astype('f8');c=central.reshape(4,5,3).mean(1);assert np.linalg.norm(c[0])<1.e-8
 y=v.copy();trans=[];seats=[];j0=0
 for recipe in r['source_recipe_pinna_root_seat_rows']:
  for vi in recipe['actual_source_recipe_vertex_group_starts']:
   assert vi==20+j0*stride;fs=17+j0*face_stride;j0+=1
   expect=faces(vi,3,4)
   for t in range(2*N):
    a=vi+12+7*t;expect.extend((a+j,a+(j+1)%6,a+6)for j in range(6))
   assert len(expect)==face_stride and [tuple(l[off[j]:off[j+1]].tolist())for j in range(fs,fs+face_stride)]==expect
   z=v[vi:vi+4].astype('f8');ct=z.mean(0);j,u,station,gap=nearest(ct,c)
   assert np.linalg.norm(ct-np.asarray(recipe['source_recipe_pinna_root_center_m']))<1.e-6 and abs(gap-recipe['source_recipe_root_center_gap_m'])<1.e-6
   a0,a1=shell(central,z);centre0=shell(central,ct[None,:])[1][0];cap0=cap_intersects(central,z);detach=bool(np.all(a0>.0001)and centre0>.0001 and cap0==0)
   delta=station-ct if detach else np.zeros(3);all_before+=int(detach)
   if detach:
    y[vi:vi+4]=(v[vi:vi+4].astype('f8')+delta).astype('f4');trans.append((vi,delta))
   assert np.array_equal(y[vi+4:vi+stride],v[vi+4:vi+stride])
   rr0=v[vi:vi+12].astype('f8');rr1=y[vi:vi+12].astype('f8');ma=1.;mn=1.
   if detach:
    for fan in(0,1):
     ti=K['indices'](3,4,fan);ti=ti[np.any(ti<4,axis=1)];aa=rr0[ti];bb=rr1[ti]
     u=np.cross(aa[:,1]-aa[:,0],aa[:,2]-aa[:,0]);v0=np.cross(bb[:,1]-bb[:,0],bb[:,2]-bb[:,0])
     l0=np.linalg.norm(u,axis=1);l1=np.linalg.norm(v0,axis=1);assert min(l0)>0. and min(l1)>0.
     ma=min(ma,float(np.min(l1/l0)));mn=min(mn,float(np.min(np.sum(u*v0,axis=1)/(l0*l1))))
   assert ma>.65 and mn>.80
   z1=y[vi:vi+4].astype('f8');ct1=z1.mean(0);b0,b1=shell(central,z1);centre1=shell(central,ct1[None,:])[1][0];cap1=cap_intersects(central,z1)
   if detach:assert abs(centre1)<.01 and centre1<-.0001 and np.linalg.norm(ct1-station)<2.e-7
   missing=bool(np.all(b0>.0001)and centre1>.0001 and cap1==0);all_after+=int(missing)
   seats.append(dict(actual_source_pinna_vertex_start=vi,actual_source_pinna_subtree_vertex_count=stride,actual_native_root_center_m=ct.tolist(),actual_nearest_true_rachis_station_m=station.tolist(),actual_native_old_pinna_root_shell_distance_m=centre0,actual_candidate_root_shell_distance_m=centre1,actual_original_all_cap_vertices_outside_both_native_fans=bool(np.all(a0>.0001)),actual_candidate_all_cap_vertices_outside_both_native_fans=bool(np.all(b0>.0001)),actual_original_candidate_cap_shell_intersection_pairs=[cap0,cap1],actual_original_pinna_root_cap_physically_detached=detach,actual_candidate_pinna_root_cap_physically_detached=missing,actual_original_all_cap_signed_skin_m=a0.tolist(),actual_candidate_all_cap_signed_skin_m=b0.tolist(),actual_exact_candidate_first_pinna_ring_center_xyz_shift_m=delta.tolist(),actual_first_native_root_ring_vertex_count=4,actual_all_original_second_third_pinna_rings_and_leaflets_exact=True,actual_minimum_touched_proximal_tube_triangle_area_ratio=ma,actual_minimum_touched_proximal_tube_triangle_normal_cosine=mn,actual_max_old_candidate_native_position_relative_delta_residual_m=float(np.max(np.abs((y[vi:vi+4].astype('f8')-v[vi:vi+4].astype('f8'))-delta)))))
 assert j0==2*P and np.array_equal(y[:20],v[:20])
 # Every existing shape key receives the exact same per-pinna rigid
 # subtree translation. Relative fold displacement is retained within
 # native float32 rounding; old source shape actions are untouched.
 shape=[];candidate_basis=None;kp=val(m,ME,'*key')
 if kp:
  key=by[kp]
  for kb in seq(val(key,KEY,'block'),KB):
   b=by[val(kb,KB,'*data')];assert b['length']==nv*12
   old=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=b['off']).reshape(-1,3);new=old.copy()
   assert np.array_equal(old[:20],v[:20])
   for vi,d in trans:new[vi:vi+4]=(old[vi:vi+4].astype('f8')+d).astype('f4')
   rel=float(np.max(np.abs((new.astype('f8')-y.astype('f8'))-(old.astype('f8')-v.astype('f8')))))
   assert rel<4.e-7 and np.array_equal(old[:20],new[:20])
   shape.append(dict(name=txt(kb,KB,'name[64]'),original_position_float32_sha256=hd(old),candidate_position_float32_sha256=hd(new),actual_relative_fold_geometry_delta_max_float32_m=rel))
 assert all(row['actual_max_old_candidate_native_position_relative_delta_residual_m']<4.e-7 for row in seats)
 rows.append(dict(donor=name,actual_native_vertex_count=nv,actual_native_face_count=nf,actual_original_position_float32_sha256=hd(v),actual_exact_candidate_position_float32_sha256=hd(y),actual_all_original_main_rachis_vertex_bytes_exact=True,actual_source_reachable_pinna_count=2*P,actual_detached_original_pinna_root_count=sum(r['actual_original_pinna_root_cap_physically_detached']for r in seats),actual_candidate_detached_root_count=sum(r['actual_candidate_pinna_root_cap_physically_detached']for r in seats),actual_root_seat_rows=seats,actual_existing_native_shape_key_target_payloads=shape,actual_all_unedited_pinna_tubes_and_leaflet_positions_byte_exact=True))
assert all_before>0 and all_after<all_before
out=dict(scope='Actual exact existing native leaf donor pinna/root support source candidate, all first central rachis coordinates and all non-selected source groups unchanged. Only detached existing pinna first native ring moved to actual central rachis centerline, true gently bent proximal tubular collar, every subsequent pinna/leaflet untouched; relative fold geometry retains float32 tolerance, source donor and source actor unchanged on disk. Donor-local root seat established at both actual tube triangle fans, not full internal donor contact or visual/native acceptance.',source_master_sha256=G['M'],source_author_sha256=G['A'],exact_actual_native_donor_root_census_sha256=sha(prior),exact_source_recipe_forecast_sha256=sha(forecast),exact_previous_rigid_subtree_candidate_sha256=sha(previous),exact_previous_actual_internal_donor_focal_contact_sha256=sha(prevfocal),actual_source_adult_shared_leaf_mesh_donors=len(rows),actual_total_detached_pinna_roots_before=all_before,actual_total_detached_pinna_roots_after_candidate=all_after,actual_source_donor_root_seat_rows=rows,actual_no_native_source_author_or_render=True)
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
