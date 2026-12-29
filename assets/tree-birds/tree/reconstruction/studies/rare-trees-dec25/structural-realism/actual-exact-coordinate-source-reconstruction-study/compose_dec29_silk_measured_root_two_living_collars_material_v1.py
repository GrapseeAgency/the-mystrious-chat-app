"""Actual distinct two joined lower lateral Silk source material field.
All surviving original root and branch positions/materials exact; only
new union/collar points smoothly blend existing sampled source fields."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 H=D/'dec29-silk-actual-low-branch459-local-collar-v1';h=need(H/'actual-silk-low-branch459-local-collar.npz','40d9a102a803f57d29252afcf41db418a3b5a1a27db7d65f36f97f6ce9c8b2bc');hr=need(H/'actual-silk-low-branch459-local-collar-receipt.json','7ab1cacec471f8b17ff5e5ee0cfcde783a12b7f3be15f7efe837ad4c2baf21c5');hc=need(D/'dec29-silk-actual-low-branch459-local-collar-contacts-v1/actual-silk-low-branch459-local-collar-contact-receipt.json','274b4a48f600db2d4b5063691b5603f3e521a72829e116eae998c6d563aed51d')
 B=D/'dec29-silk-mature-measured-root-shoulder-v2';b=need(B/'silk-mature-measured-root-shoulder.npz','e4f16f34a4d187c4840fd609bb0154cd6e6213ab10a75f03fbfb93202de615a8')
 M=need(D/'dec29-silk-mature-measured-root-bark-v2/silk-mature-measured-root-bark.npz','60491c740b004196f92a12cbbdf9e0659f7d1ca39891026b9783a155d7c39a16')
 C=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 A=need(D/'dec29-silk-mature-actual-bole-bark-field-v1/silk-mature-actual-bole-bark-field.npz','d3f2752e3172dedd9bb4c964df27bdb1c1f5733bca8209442f5dc22d6b0938e1')
 assert json.loads(hc.read_bytes())['actual_local_collar_contacts_pass'];X=np.load(h,allow_pickle=False);B0=np.load(b,allow_pickle=False);Z=np.load(C,allow_pickle=False);F=np.load(A,allow_pickle=False);Q=np.load(M,allow_pickle=False)
 W=X['vertices'];old=Z['actual_wood_ring_world'][0];o=Z['actual_wood_ring_offsets'];s=[slice(int(o[i]),int(o[i+1]))for i in(451,459)];P=np.concatenate((B0['vertices'],*[old[x]for x in s]));d,ix=cKDTree(P).query(W,k=6);exact=d[:,0]==0;assert exact.sum()>4300;w=1/np.maximum(d,.0002)**2;w/=w.sum(1,keepdims=True)
 data={}
 for k in Q.files:
  oldvals=np.concatenate((Q[k],*[F['wood_'+k][0,x]for x in s]));v=oldvals[ix];new=(v*w[...,None]).sum(1)if v.ndim==3 else (v*w).sum(1);new=new.astype('f4');new[exact]=oldvals[ix[exact,0]];assert np.array_equal(new[exact],oldvals[ix[exact,0]]);data[k]=new
 assert not out.exists();out.mkdir();p=out/'silk-two-living-collars-material.npz';np.savez_compressed(p,**data);r=out/'silk-two-living-collars-material-receipt.json';r.write_text(json.dumps(dict(scope='Actual two locally cleared mature Silk living collar candidate material. Existing parent and children451/459 positions and numeric bark fields exact wherever original point retained; interpolated only real inserted seam/sculpt vertices. No geometry change; prior root and separate branches preserved; no native art claim.',source_hashes={str(v.relative_to(R)):sha(v)for v in(h,hr,hc,b,M,C,A)},actual_source_material_pass=True,actual_total_vertices=len(W),actual_exact_old_material_points=int(exact.sum()),actual_new_interpolated_material_points=int((~exact).sum()),actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in data.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
