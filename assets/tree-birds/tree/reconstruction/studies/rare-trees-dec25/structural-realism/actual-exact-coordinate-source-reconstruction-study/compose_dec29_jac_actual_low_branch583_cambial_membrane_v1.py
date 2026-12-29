"""Repair actual VTK seam-local 13-edge hole on provisional Jac branch583
union, not by deleting geometry or changing tolerances. Source hole bounds
~12x25x19mm. Consistent orientation and constrained existing-boundary
triangulation; actual original mesh coordinates unchanged. Local candidate."""
import json,sys,collections
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha
def main(out):
 P=D/'dec29-jac-actual-low-branch583-living-union-v1';p=need(P/'actual-jac-low-branch583-living-union.npz','610dccad1dadbc0a50a2eedc919279e249b6728ce87987778733ca5c17786764');pr=need(P/'actual-jac-low-branch583-living-union-receipt.json','f1602a0aabdb4187082e0d53764d54a123025eb6bc7c4bf864ab111457128ff8');J=json.loads(pr.read_bytes());assert not J['actual_closed_source_union_pass']and J['actual_union_topology']['undirected_open_edges']==13 and J['actual_union_topology']['nonmanifold_edges']==0
 Z=np.load(p,allow_pickle=False);V=Z['vertices'].astype('f8');F=Z['triangles'].copy();E=collections.defaultdict(list)
 for i,f in enumerate(F):
  for a,b in zip(f,np.roll(f,-1)):E[tuple(sorted((int(a),int(b))))].append((i,int(a),int(b)))
 adj=collections.defaultdict(list)
 for e,rows in E.items():
  assert len(rows)in(1,2)
  if len(rows)==2:
   (i,a,b),(j,c,d)=rows;same=(a==c and b==d);adj[i].append((j,same));adj[j].append((i,same))
 sign={0:False};queue=[0]
 while queue:
  i=queue.pop()
  for j,same in adj[i]:
   v=sign[i]^same
   if j in sign:assert sign[j]==v
   else:sign[j]=v;queue.append(j)
 assert len(sign)==len(F);flipped=np.asarray([i for i,v in sign.items()if v],dtype='i4');F[flipped]=F[flipped,::-1]
 # Existing boundary directed loop after original face orientation
 # repair; membrane uses reversed edge winding, no point insertion.
 boundary={}
 for i,f in enumerate(F):
  for a,b in zip(f,np.roll(f,-1)):
   if len(E[tuple(sorted((int(a),int(b))))])==1:assert int(a)not in boundary;boundary[int(a)]=int(b)
 assert len(boundary)==13 and set(boundary)==set(boundary.values());loop=[next(iter(boundary))]
 while boundary[loop[-1]]!=loop[0]:loop.append(boundary[loop[-1]]);assert len(loop)<=13
 assert len(loop)==13;loop=loop[::-1];boundaryv=V[loop];center=boundaryv.mean(0);_,sv,axes=np.linalg.svd(boundaryv-center,full_matrices=False);q=(boundaryv-center)@axes[:2].T
 # Signed orientation and exact simple ear clipping in best-fit
 # seam plane; all real 3-D boundary points retained.
 def cross(a,b,c):return float(np.cross(b-a,c-a))
 area=sum(np.cross(q[i],q[(i+1)%len(q)])for i in range(len(q)));direction=1 if area>0 else -1
 def inside(p,a,b,c):return direction*cross(a,b,p)>=-1e-12 and direction*cross(b,c,p)>=-1e-12 and direction*cross(c,a,p)>=-1e-12
 remaining=list(range(len(loop)));fill=[]
 while len(remaining)>3:
  found=False
  for i,b in enumerate(remaining):
   a=remaining[i-1];c=remaining[(i+1)%len(remaining)]
   if direction*cross(q[a],q[b],q[c])<=1e-12:continue
   if any(inside(q[j],q[a],q[b],q[c])for j in remaining if j not in(a,b,c)):continue
   fill.append((loop[a],loop[b],loop[c]));remaining.pop(i);found=True;break
  assert found,'actual membrane polygon ear clipping held'
 fill.append(tuple(loop[i]for i in remaining));fill=np.asarray(fill,dtype='i4');F0=np.concatenate((F,fill));E0=np.concatenate((F0[:,[0,1]],F0[:,[1,2]],F0[:,[2,0]]));U,ic,n=np.unique(np.sort(E0,axis=1),axis=0,return_counts=True,return_inverse=True);balance=np.bincount(ic,weights=np.where(E0[:,0]<E0[:,1],1,-1));T=V[F0];areas=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)*.5;vol=float(np.sum(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])))/6)
 assert np.all(n==2)and np.all(balance==0)and len(V)-len(U)+len(F0)==2 and areas.min()>1e-12 and vol>0
 assert not out.exists();out.mkdir();a=out/'actual-jac-low-branch583-cambial-membrane.npz';np.savez_compressed(a,vertices=Z['vertices'],triangles=F0,actual_new_membrane_triangle_indices=np.arange(len(F),len(F0),dtype='i4'),actual_flipped_original_face_indices=flipped,actual_membrane_boundary_vertex_ids=np.asarray(loop,dtype='i4'))
 r=out/'actual-jac-low-branch583-cambial-membrane-receipt.json';r.write_text(json.dumps(dict(scope='Distinct fresh actual union repair: one genuine 13-edge VTK branch interface hole closed by constrained 11-face cambial membrane with existing 3-D boundary vertices, no input vertex changes, exact original held union preserved. Connected orientation, closed Euler2, true geometry, strict contact and source sculpt still awaiting.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,pr)},actual_source_closed_candidate=True,actual_original_vertices_exact=True,actual_original_faces_orientation_corrected=len(flipped),actual_new_membrane_triangles=len(fill),actual_boundary_bounds_m=[boundaryv.min(0).tolist(),boundaryv.max(0).tolist()],actual_boundary_bestfit_planarity_max_residual_m=float(np.max(abs((boundaryv-center)@axes[2]))),actual_min_triangle_area_m2=float(areas.min()),actual_signed_volume_m3=vol,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size),indent=2)+'\n');print(sha(r),sha(a),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
