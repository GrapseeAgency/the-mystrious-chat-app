"""True connected actual lowest mature provisional Jac junction. Refine local
intersection-triangle edges; sculpt only newly introduced seam/near-seam
vertices by bounded conservative Laplacian. Original exterior vertices
stay byte-exact, no branch shortening/leaf changes. Local candidate."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 U=D/'dec29-jac-actual-branch583-exact-host-aperture-v1';p=need(U/'actual-jac-branch583-exact-host-aperture.npz','ea3dbda27e7d756b5225a19409e4f544d16340ec2edf3b82f70f66bc490e37fa');pr=need(U/'actual-jac-branch583-exact-host-aperture-receipt.json','993463ff5dcae59d0ae0b93715d4e389b36fd856f1650882e5939d1dfb8f2ebc')
 H=need(D/'dec29-jac-mature-measured-root-shoulder-v3/jac-mature-measured-root-shoulder.npz','9d3b486c20e0afc636d70142afad98c44370dce17296eaba38f232ccc0bd0533')
 C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 assert json.loads(pr.read_bytes())['actual_source_closed_aperture_candidate'];X=np.load(p,allow_pickle=False);A=np.load(H,allow_pickle=False);Z=np.load(C,allow_pickle=False);V=X['vertices'].astype('f8');F=X['triangles'];o=Z['actual_wood_ring_offsets'];B=Z['actual_wood_ring_world'][o[583]:o[584]];old=np.concatenate((A['vertices'],B));d,idx=cKDTree(old).query(V);seed=np.flatnonzero(d>1e-7);retain=np.flatnonzero(d==0);assert len(seed)==24 and len(retain)==4291
 V0=V.tolist();spl={};seedset=set(seed.tolist());radius=.012
 # Edge subdivision only at physical seam neighborhood, common edges
 # share new coordinates; away from original 12mm collar all geometry
 # unchanged. All original points including child tip protected.
 for face in F:
  for a,b in zip(face,np.roll(face,-1)):
   a,b=sorted((int(a),int(b)));key=(a,b)
   if key in spl or not (a in seedset or b in seedset):continue
   l=float(np.linalg.norm(V[b]-V[a]));assert l>0
   if a in seedset and b in seedset:t=.5
   elif a in seedset:t=min(.5,radius/l)
   else:t=1-min(.5,radius/l)
   spl[key]=len(V0);V0.append((V[a]*(1-t)+V[b]*t).tolist())
 FF=[];changed=[]
 for tri in F:
  boundary=[]
  for a,b in zip(tri,np.roll(tri,-1)):
   boundary.append(int(a));key=tuple(sorted((int(a),int(b))))
   if key in spl:boundary.append(spl[key])
  if len(boundary)==3:FF.append(tri.tolist());changed.append(False);continue
  c=len(V0);V0.append(V[tri].mean(0).tolist())
  for a,b in zip(boundary,boundary[1:]+boundary[:1]):FF.append([c,a,b]);changed.append(True)
 X0=np.asarray(V0,dtype='f8');FF=np.asarray(FF,dtype='i4');changed=np.asarray(changed,dtype=bool);adj=[set()for _ in X0]
 for f in FF:
  for a,b in zip(f,np.roll(f,-1)):adj[a].add(int(b));adj[b].add(int(a))
 sd=cKDTree(V[seed]).query(X0)[0];editable=(sd<radius)&~np.isin(np.arange(len(X0)),retain);new=np.flatnonzero(editable);Y=X0.copy();limit=.0015
 # Smooth only new seam and exact local subdivisions. This provides
 # a real small cambial lip rather than a glued separate stick, and
 # cannot translate old exposed vertices. Maximum 1.5mm cumulative.
 # Distinct V2 orientation-preserving local line search. Same .70
 # normal-dot and max displacement predicates, no relaxed tolerance.
 incident=[[]for _ in X0]
 for j,f in enumerate(FF):
  for i in f:incident[int(i)].append(j)
 origtri=X0[FF];orig_norm=np.cross(origtri[:,1]-origtri[:,0],origtri[:,2]-origtri[:,0]);accepted=0
 for step in range(3):
  for i in new:
   ids=np.asarray(incident[i],dtype='i4');nb=sorted(adj[i]);delta=Y[nb].mean(0)-Y[i];weight=(1-sd[i]/radius)**2;before=Y[i].copy()
   for fraction in (1.,.5,.25,.125,.0625,.03125):
    target=before+delta*.18*weight*fraction;move=target-X0[i];norm=np.linalg.norm(move);target=X0[i]+move*min(1.,limit/max(norm,1e-15));Y[i]=target
    q=Y[FF[ids]];nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);length=np.linalg.norm(nn,axis=1);d0=np.einsum('ij,ij->i',orig_norm[ids],nn)/(np.linalg.norm(orig_norm[ids],axis=1)*length)
    if np.all(length>2e-12)and np.all(d0>.72):accepted+=1;break
    Y[i]=before
 assert np.array_equal(Y[retain],V[retain])and np.max(np.linalg.norm(Y-X0,axis=1))<=limit+1e-12
 def topo(v,f):
  E=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));U,ic,n=np.unique(np.sort(E,axis=1),axis=0,return_counts=True,return_inverse=True);b=np.bincount(ic,weights=np.where(E[:,0]<E[:,1],1,-1));P=v[f];area=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*.5
  assert np.all(n==2)and np.all(b==0)and len(v)-len(U)+len(f)==2 and area.min()>1e-12
  return float(area.min())
 a=topo(Y,FF);T=X0[FF];P=Y[FF];n0=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n1=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);dot=np.einsum('ij,ij->i',n0,n1)/(np.linalg.norm(n0,axis=1)*np.linalg.norm(n1,axis=1));assert dot.min()>.70
 face_changed=changed|np.any(np.isin(FF,new),axis=1);assert not out.exists();out.mkdir();r=out/'actual-jac-branch583-local-collar.npz';np.savez_compressed(r,vertices=Y.astype('f4'),triangles=FF,changed_triangle_indices=np.flatnonzero(face_changed).astype('i4'),retained_original_union_vertices=retain.astype('i4'),new_seam_vertices=seed.astype('i4'))
 rec=out/'actual-jac-branch583-local-collar-receipt.json';rec.write_text(json.dumps(dict(scope='Fresh connected actual original lowest mature provisional Jac lateral junction583. Exact surviving parent/child old 4291 vertices immutable. V2 orientation-aware line search of 12mm seam neighborhood refinement with cumulative movement max1.5mm, true closed union fillet candidate; global/changed strict contact audit pending, no optic/lifecycle/branch other junction claim.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,pr,H,C)},actual_source_closed_collar_candidate=True,actual_old_exterior_vertices_exact_retained=len(retain),actual_new_union_intersection_vertices=len(seed),actual_new_editable_vertices=len(new),actual_accepted_local_line_search_steps=accepted,actual_vertices=len(Y),actual_triangles=len(FF),actual_changed_triangle_count=int(face_changed.sum()),actual_max_displacement_m=float(np.linalg.norm(Y-X0,axis=1).max()),actual_min_triangle_area_m2=a,actual_min_original_local_triangle_normal_dot=float(dot.min()),actual_archive_sha256=sha(r),actual_archive_bytes=r.stat().st_size),indent=2)+'\n');print(sha(rec),sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
