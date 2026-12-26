"""Actual dynamic preleaf source cap transition continuity: new material
rings emerge at f48->48.25. Tessellate previous cap's exact first
planar strip into three sub-strips WITHOUT adding visible surface,
then interpolate same connected topology toward the actual next
physical source pose. This is a true ring insertion bridge, not a
hard visual geometry swap or static filler. Local source only.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
PINS={'jac':'5dcc12f1c69a13b8e9318c01047ad00609fd8a3893802bcf8d16c0e6e6b3ebf1','silk':'7e50982e1b4099915447e42288491017aa94be44032a9d0c783a3e6ca4306aff'}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,slug):
 root=base/'structural-realism';study=root/'actual-young-shoot-advancing-tip-taper-source-study';q=study/'actual-preleaf-dynamic-pointed-source-topology-v2-attempt1'/(slug+'.json');assert sha(q)==PINS[slug];R=json.loads(q.read_text());assert R['actual_local_candidate_source_dynamic_gate_pass']
 S=R['source_candidate_all_local_states'];a=next(x for x in S if x['source_date']==48.);b=next(x for x in S if x['source_date']==48.25)
 assert a['actual_source_physical_front_idx']==2 and b['actual_source_physical_front_idx']==4
 A=np.asarray(a['source_local_topology_xyz_float32_m'],dtype='f4');B=np.asarray(b['source_local_topology_xyz_float32_m'],dtype='f4')
 assert A.shape==(67,3)and B.shape==(89,3)
 ra=A[:-1].reshape(6,11,3).astype('f8');rb=B[:-1].reshape(8,11,3).astype('f8')
 # Add two genuine intermediate material rings within an old planar
 # cap strip. Original polygon surface retained: same old boundary,
 # same parallel circumferential edges, all inserted coordinates are
 # on old corresponding axial edges. Every prior cap ring is retained.
 n1=(ra[2]*2+ra[3])/3;n2=(ra[2]+ra[3]*2)/3
 bridge=np.concatenate([ra[:3],n1[None],n2[None],ra[3:]],axis=0).astype('f4');V=np.concatenate([bridge.reshape(-1,3),A[-1:]],axis=0)
 assert V.shape==(89,3) and np.array_equal(bridge[:3],ra[:3].astype('f4')) and np.array_equal(bridge[5:],ra[3:].astype('f4'))and np.array_equal(V[-1],A[-1])
 q0=ra[2];q1=ra[3];maxdist=0.;maxsplitres=0.;maxarea=0.
 for j in range(11):
  k=(j+1)%11;quad=np.array([q0[j],q0[k],q1[k],q1[j]])
  nn=np.cross(quad[1]-quad[0],quad[2]-quad[0]);nn/=np.linalg.norm(nn)
  maxdist=max(maxdist,float(np.max(abs((quad-quad[0])@nn))))
  for z in (bridge[3].astype('f8'),bridge[4].astype('f8')):maxsplitres=max(maxsplitres,abs(float((z[j]-quad[0])@nn)),abs(float((z[k]-quad[0])@nn)))
  def ar(z):return .5*(np.linalg.norm(np.cross(z[1]-z[0],z[2]-z[0]))+np.linalg.norm(np.cross(z[2]-z[0],z[3]-z[0])))
  area0=ar(quad);area1=sum(ar(np.array([bridge[z,j],bridge[z,k],bridge[z+1,k],bridge[z+1,j]],dtype='f8'))for z in (2,3,4))
  maxarea=max(maxarea,abs(area1-area0)/area0)
 assert maxdist<2.e-7 and maxsplitres<2.e-7 and maxarea<.025
 dep=study/'actual_pioneer_growing_tip_local_taper_candidate_v1.py';F={'__name__':'source_bridge'};exec(compile(dep.read_bytes(),dep.name,'exec'),F);p=F['P'][slug];tp=root/p['trans'];assert sha(tp)==p['T'];tx=np.load(tp);prefix='axis_%04d_'%p['axis'];d=tx[prefix+'dates'];sc=tx[prefix+'uniform_scale']
 kernel=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(kernel)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kernel.read_bytes(),kernel.name,'exec'),K)
 faces=[tuple(f)for f in b['source_local_topology_faces']];tests=[];bad=0
 for t in np.linspace(0.,1.,17):
  f=48.+.25*t;s=float(np.interp(f,d,sc));xyz=(V.astype('f8')*(1.-t)+B.astype('f8')*t)*s
  rows=[]
  for fan in (0,1):
   tris=[]
   for z in faces:
    u=z if fan==0 else z[1:]+z[:1];tris.extend((u[0],u[j],u[j+1])for j in range(1,len(u)-1))
   T0=np.asarray(tris,dtype='i4');tri=xyz[T0];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(n,axis=1)
   vol=float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6.)
   assert area.min()>1.e-18 and vol>0.
   lo=tri.min(1);hi=tri.max(1);i,j=np.nonzero(np.all((lo[:,None]<=hi[None,:]+K['TOL'])&(lo[None,:]<=hi[:,None]+K['TOL']),axis=2));m=(i<j)&~np.any(T0[i,:,None]==T0[j,None,:],axis=(1,2));i=i[m];j=j[m];hit=K['sat'](tri[i],tri[j]);bad+=int(hit.sum())
   rows.append(dict(fan=fan,source_all_local_nonadjacent_aabb_pairs=len(i),source_actual_candidate_local_contact_pairs=np.column_stack([i[hit],j[hit]]).tolist(),source_positive_signed_volume_m3=vol,source_min_triangle_double_area_m2=float(area.min())))
  tests.append(dict(source_actual_date=f,source_source_owner_uniform_scale=s,source_candidate_both_fan_checks=rows))
 out=dict(scope='Actual source preleaf cap topology ring insertion only. Same prior local physical cap surface divided along its nearly planar strip before new real material rings grow. Full local 17 sub-samples of actual f48–48.25 bridge, both fans. No native author, other source growth interval interpolation, neighboring tree contact or production claim. Actual entry/exit old stock endpoints unchanged; effective microscopic surface handoff and native sequence proof remain separate.',species_slug=slug,source_exact_actual_dynamic_preleaf_topology_proof_sha256=sha(q),actual_source_old_and_new_physical_ring_counts=[2,4],actual_previous_cap_geometry_sha256=hd(A),actual_next_cap_geometry_sha256=hd(B),actual_material_ring_insertion_start_geometry_sha256=hd(V),actual_old_existing_cap_strip_planarity_residual_m=maxdist,actual_new_two_inserted_ring_surface_plane_residual_m=maxsplitres,actual_old_new_strip_area_relative_difference=maxarea,actual_all_original_retained_cap_ring_coordinates_byte_exact_at_bridge_start=True,actual_local_subframe_source_bridge_samples=tests,actual_candidate_local_bridge_nonadjacent_pair_count=bad,actual_candidate_local_bridge_pass=bad==0,actual_native_no_save_or_launch=True)
 if bad==0:out['actual_native_candidate_same_topology_bridge_start_xyz_float32_m']=V.tolist();out['actual_native_candidate_same_topology_bridge_end_xyz_float32_m']=B.tolist();out['actual_native_candidate_same_topology_bridge_face_list']=faces
 return out
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PINS
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
