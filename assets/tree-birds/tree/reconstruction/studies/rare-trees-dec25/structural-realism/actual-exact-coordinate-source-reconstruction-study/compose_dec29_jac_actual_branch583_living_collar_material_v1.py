"""Actual local-qualified provisional Jac branch583 material + connected
smooth geometry normals. Old surviving exact points preserve their
actual source material, only inserted collar points blend nearby values."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 H=D/'dec29-jac-actual-branch583-local-collar-v1';h=need(H/'actual-jac-branch583-local-collar.npz','8596314d7a1a546f8641b3e030ffa0e0a0475fba822b3f5ecec33203b73fde81');hr=need(H/'actual-jac-branch583-local-collar-receipt.json','62e9bc0c9877e0419ed4fadd3f4fc253c67196cebc604cf075c865df578caddc');hc=need(D/'dec29-jac-actual-branch583-local-collar-contacts-v1/actual-jac-branch583-local-collar-contact-receipt.json','3c8e10021fb617ae16c6021c8d4b2b020cc611fd4a58e57947e41d9e73aec96c')
 B=need(D/'dec29-jac-mature-measured-root-shoulder-v3/jac-mature-measured-root-shoulder.npz','9d3b486c20e0afc636d70142afad98c44370dce17296eaba38f232ccc0bd0533')
 M=need(D/'dec29-jac-mature-measured-root-bark-v3/jac-mature-measured-root-bark.npz','e5135c02e4091f1a696f4cce8458da9b0bec015c2740cba734461b0783a198cc')
 C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 A=need(D/'dec29-jac-fresh-mature-whole-specimen-source-v1/fresh-jac-mature-whole-specimen-source.npz','3da08d91419e8973bf87980a9b08714864cf90145d748c8f07fa2ceec39b33f9')
 assert json.loads(hc.read_bytes())['actual_local_collar_contacts_pass'];X=np.load(h,allow_pickle=False);B0=np.load(B,allow_pickle=False);Q=np.load(M,allow_pickle=False);Z=np.load(C,allow_pickle=False);F=np.load(A,allow_pickle=False);W=X['vertices'];o=Z['actual_wood_ring_offsets'];s=slice(int(o[583]),int(o[584]));P=np.concatenate((B0['vertices'],Z['actual_wood_ring_world'][s]));d,ix=cKDTree(P).query(W,k=6);exact=d[:,0]==0;assert exact.sum()==4291;w=1/np.maximum(d,.0002)**2;w/=w.sum(1,keepdims=True)
 data={}
 for k in Q.files:
  if k=='actual_continuous_vertex_normals':continue
  old=np.concatenate((Q[k],F[k][s]));v=old[ix];new=(v*w[...,None]).sum(1)if v.ndim==3 else (v*w).sum(1);new=new.astype('f4');new[exact]=old[ix[exact,0]];assert np.array_equal(new[exact],old[ix[exact,0]]);data[k]=new
 f=X['triangles'];v=W.astype('f8');t=v[f];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);acc=np.zeros_like(v)
 for i in range(3):np.add.at(acc,f[:,i],nn)
 norm=np.linalg.norm(acc,axis=1);assert np.min(norm)>1e-12;data['actual_continuous_vertex_normals']=(acc/norm[:,None]).astype('f4')
 assert not out.exists();out.mkdir();p=out/'actual-jac-branch583-living-collar-material.npz';np.savez_compressed(p,**data);r=out/'actual-jac-branch583-living-collar-material-receipt.json';r.write_text(json.dumps(dict(scope='Actual local physically qualified provisional Jac branch583 collar source exact surviving original mature basal+child material, new collar source field blended, complete smooth connected geometry normals. Actual geometry unchanged and original candidate preserved. No native optics or lifecycle acceptance.',source_hashes={str(v.relative_to(R)):sha(v)for v in(h,hr,hc,B,M,C,A)},actual_source_material_pass=True,actual_exact_old_material_points=int(exact.sum()),actual_new_interpolated_material_points=int((~exact).sum()),actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in data.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
