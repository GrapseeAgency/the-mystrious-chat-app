"""Distinct exact composition: new asymmetric physically qualified V3
basal source plus both independently qualified lower collar junctions
451/459. All 4225 earlier root points are retained exactly in joined
mesh; map V3 real root points only, retain exact collar geometry and
source material. Separate originals protected."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 A=need(D/'dec29-silk-mature-measured-root-shoulder-v2/silk-mature-measured-root-shoulder.npz','e4f16f34a4d187c4840fd609bb0154cd6e6213ab10a75f03fbfb93202de615a8')
 B=need(D/'dec29-silk-mature-measured-root-shoulder-v3/silk-mature-measured-root-shoulder.npz','9b93a6db25ec4c7f6fa1b40cc4e8f490c0f337f16fd7ffee1d548db878b3a95a')
 BC=need(D/'dec29-silk-mature-measured-root-shoulder-contacts-v3/silk-mature-measured-root-shoulder-contact-receipt.json','dd2cc3f3c8f11e506d47aabde1bceb93648972a63607651ac5f93924147dce18')
 BM=need(D/'dec29-silk-mature-measured-root-bark-v3/silk-mature-measured-root-bark.npz','a54d82cbc85713560eea303f2518071d85adff94f955b7ad1b05c2c0c05a021a')
 C=need(D/'dec29-silk-actual-low-branch459-local-collar-v1/actual-silk-low-branch459-local-collar.npz','40d9a102a803f57d29252afcf41db418a3b5a1a27db7d65f36f97f6ce9c8b2bc')
 CC=need(D/'dec29-silk-actual-low-branch459-local-collar-contacts-v1/actual-silk-low-branch459-local-collar-contact-receipt.json','274b4a48f600db2d4b5063691b5603f3e521a72829e116eae998c6d563aed51d')
 CM=need(D/'dec29-silk-measured-root-two-living-collars-material-v1/silk-two-living-collars-material.npz','1da0058a9dfe2847213a6a11f87e1a6259c142655271cefa1eabd7e6fd1d3f14')
 assert json.loads(BC.read_bytes())['actual_changed_basal_scope_pass']and json.loads(CC.read_bytes())['actual_local_collar_contacts_pass'];a=np.load(A,allow_pickle=False);b=np.load(B,allow_pickle=False);c=np.load(C,allow_pickle=False);m=np.load(BM,allow_pickle=False);q=np.load(CM,allow_pickle=False);av=a['vertices'];bv=b['vertices'];cv=c['vertices'];F=c['triangles'];assert np.array_equal(a['faces_flat'],b['faces_flat'])and np.array_equal(a['face_offsets'],b['face_offsets'])
 d,ix=cKDTree(cv).query(av);assert len(av)==4225 and np.all(d==0)and len(np.unique(ix))==len(av);changed=np.flatnonzero(np.any(av!=bv,axis=1));assert len(changed)==4074 and changed.min()>=132
 v=cv.copy();v[ix[changed]]=bv[changed];keep=np.setdiff1d(np.arange(len(v)),ix[changed]);assert np.array_equal(v[keep],cv[keep])and np.array_equal(v[ix],bv)
 # Both independently sculpted branch collar neighborhoods must stay
 # byte-exact; source prior 459 changed triangles and all new points
 # around 451 are outside changed basal root variable region.
 assert not np.any(np.isin(c['new_seam_vertices'],ix[changed])) and not np.any(np.isin(F[c['changed_triangle_indices']],ix[changed]))
 data={}
 for k in q.files:
  v0=q[k].copy();v0[ix[changed]]=m[k][changed];assert np.array_equal(v0[keep],q[k][keep]);data[k]=v0
 # Smooth connected normals on exact new combined geometry.
 t=v.astype('f8')[F];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);acc=np.zeros_like(v,dtype='f8')
 for i in range(3):np.add.at(acc,F[:,i],nn)
 norm=np.linalg.norm(acc,axis=1);assert np.min(norm)>1e-12;data['actual_continuous_vertex_normals']=(acc/norm[:,None]).astype('f4')
 # Same closed oriented source connectivity and exact unaffected
 # triangles; positive face area and volume after root composition.
 e=np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));u,ic,count=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True);bal=np.bincount(ic,weights=np.where(e[:,0]<e[:,1],1,-1));area=np.linalg.norm(nn,axis=1)*.5;vol=float(np.sum(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])))/6)
 assert np.all(count==2)and np.all(bal==0)and len(v)-len(u)+len(F)==2 and area.min()>1e-12 and vol>0
 ff=np.flatnonzero(np.any(np.isin(F,ix[changed]),axis=1));data.update(vertices=v,triangles=F,actual_changed_root_triangle_indices=ff.astype('i4'),actual_prior_basal_root_point_mapping=ix.astype('i4'),actual_unchanged_collar_point_indices=keep.astype('i4'))
 assert not out.exists();out.mkdir();p=out/'silk-asymmetric-root-two-qualified-collars.npz';np.savez_compressed(p,**data);r=out/'silk-asymmetric-root-two-qualified-collars-receipt.json';r.write_text(json.dumps(dict(scope='Distinct exact composition of local-qualified asymmetric V3 basal root and two source-proven mature collars451/459. All original prior basal points mapped exactly, only changed basal root source replaced, previous collar and old surviving geometry/material preserved. Closed actual topology; changed combined contact proof pending and native/optical/full lifecycle held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(A,B,BC,BM,C,CC,CM)},actual_source_closed_composition=True,actual_prior_basal_source_vertices_exact_mapped=len(av),actual_replaced_basal_points=len(changed),actual_unchanged_existing_joined_points=len(keep),actual_changed_root_faces=len(ff),actual_min_triangle_area_m2=float(area.min()),actual_signed_volume_m3=vol,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_sha256={k:hd(x)for k,x in data.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
