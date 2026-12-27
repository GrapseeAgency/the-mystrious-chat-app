"""Actual persistent pod source body own living host contact key-date
screen at true green/dry overlap. Compare original old two body host
contacts and proposed new one body source; only proximal real donor stem
region can be considered a seat. No whole crown/native/optic assertion."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
from root_source_triangle_closest_witness_v1 import closest
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists();p=D/'actual-silk-persistent-pod-single-body-source-v1/actual-silk-persistent-pod-single-body-source-receipt-v1.json';assert sha(p)=='7b2acb78cf58715e6655aef5b6a952eef2af2d5ef613ef8d517b27b707325ce6';P=json.loads(p.read_bytes());pn=p.parent/'actual-silk-persistent-pod-single-body-source-v1.npz';assert sha(pn)==P['actual_new_source_numeric_sha256'];op=D/'actual-silk-native-fruit-pair-actions-pure-v1/actual-silk-fruit-pair-source-actions-receipt.json';assert sha(op)==P['actual_original_native_pair_source_sha256'];O=json.loads(op.read_bytes());on=op.parent/'actual-silk-fruit-pair-source-actions.npz';assert sha(on)==O['actual_source_archive_sha256'];E=orig.binding(base,'silk');K=E['K'];z=np.load(pn);q=np.load(on);rows=[];held=[];tests=0
 def contact(a,b):
  al=a.min(1);ah=a.max(1);bl=b.min(1);bh=b.max(1);A=np.flatnonzero(((al<=bh.max(0)+K['TOL'])&(ah>=bl.min(0)-K['TOL'])).all(1));B=np.flatnonzero(((bl<=ah.max(0)+K['TOL'])&(bh>=al.min(0)-K['TOL'])).all(1));i,j=np.nonzero(((al[A,None]<=bh[B][None]+K['TOL'])&(bl[B][None]<=ah[A,None]+K['TOL'])).all(2));ix=A[i];jx=B[j];hits=[]
  if len(ix):
   h=K['sat'](a[ix],b[jx]);
   for i,j in zip(ix[h],jx[h]):
    x,_,_=closest(a[i],b[j]);
    if x<=K['TOL']+1e-10:hits.append((int(i),int(j)))
  return len(ix),hits
 with np.load(E['arr'],allow_pickle=False)as raw:
  for R,old in zip(P['rows'],O['rows']):
   i=R['axis'];assert i==old['axis'];k=R['actual_new_single_pod_archive'];dd=z[k+'_dates'];sc=z[k+'_scale'];g=z[k+'_old_green_scale'];d=z[k+'_old_dry_scale'];rot=z[k+'_rotation'];loc=z[k+'_location'];don=O['donors'][R['green_donor']];v=q[don['tag']+'_v'].astype('f8');c=q[don['tag']+'_corner'];of=q[don['tag']+'_off'];ff=[c[of[j]:of[j+1]].tolist()for j in range(len(of)-1)];T=[triangulate(ff,f)for f in(0,1)];length=float(v[:,1].max());tk=f'axis_{i:04d}';rd=raw[tk+'_dates'];rr=E['combined'].get(i,raw[tk+'_rings']);hostt=[K['indices'](*rr.shape[1:3],f)for f in(0,1)];rot0=[]
   for x in (old['green'],old['dry']):
    C=x['actual_native_curves'];rot0.append(np.column_stack([q[C[f'rotation_euler:{j}']['array']][:,1]for j in range(3)]))
   active=(g.max(1)>1e-8)&(d.max(1)>1e-8)
   for j in np.flatnonzero(active):
    f=float(dd[j]);h=E['sample'](rd,rr,f).reshape(-1,3).astype('f8');cnt=[0,0,0];far=[0.,0.,0.];world=[]
    for ii,(scale,rotation)in enumerate(((g[j],rot0[0][j]),(d[j],rot0[1][j]),(sc[j],rot[j]))):
     x=Rotation.from_euler('xyz',rotation).apply(v*scale)+loc[j];world.append(x)
     for fan in(0,1):
      n,hit=contact(x[T[fan]],h[hostt[fan]]);tests+=n;cnt[ii]+=len(hit)
      if hit:
       ar=T[fan][[a for a,b in hit]];far[ii]=max(far[ii],float(v[ar,1].max()/length))
    row=dict(axis=i,frame=f,actual_old_green_dry_new_host_contact_pairs=cnt,actual_old_green_dry_new_max_local_pod_axis_contact_fraction=far);rows.append(row)
    # Proximal stem/seat first 2% only. Any actual pod-valve body source
    # contact, including old inherited ones, is explicitly reported held.
    if far[2]>.02:held.append(row)
 R=dict(scope='Actual own host wood both fans strict source tri witness at actual original green/dry overlap key dates; new one body compared old paired actors. Proximal seat only first2% actual donor length; other actual valve-host contacts held, including old inherited cases. No native/optic.',actual_single_pod_source_sha256=sha(p),actual_original_pair_source_sha256=sha(op),actual_source_pair_overlap_key_poses=len(rows),actual_narrow_pairs=tests,actual_new_host_body_held_poses=len(held),actual_held_rows=held,actual_new_host_source_key_screen_pass=not held,rows=rows);out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps({k:v for k,v in R.items()if k not in ('rows','actual_held_rows')}),flush=True)
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
