"""Distinct source correction of original inherited young latent trunk apex
collapsed-ring contact (not root crown regression). On actual old upper
source only before new juvenile leader leaf cohort birth f115, make a small
living terminal bud on actual active tip center/tangent and smoothly tapered
monotone ring cluster rather than coincident latent needles. All basal crown
geometry and all mature original source unchanged. Source contact/attachment
checks required before native."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def main(base,out):
 assert not out.exists();out.mkdir()
 prev=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-source-v5.json';zpath=prev.parent/'actual-silk-integrated-root-crown-all-age-arrays-v5.npz'
 diag=D/'actual-silk-integrated-root-crown-early-old-transition-contact-diagnostic-v2.json';assert sha(prev)=='d35ffec0f47c0c803891813e83abcd9fbd14dbdc898f2f4976471bfc55edb79a'and sha(zpath)=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a'and sha(diag)=='8e04382b8767b1eb7e7b7369477552ec4837a72c4d905e728af9db43ecc75702'
 z=np.load(zpath,allow_pickle=False);d=z['dates'];V=z['vertices'];W=V.copy();E=orig.binding(base,'silk');ds,old=E['original'][0];old=E['combined'].get(0,old);rows=[]
 for j,f in enumerate(d):
  if f>=115.:continue
  a=E['sample'](ds,old,float(f)).astype('f8');c=a.mean(1);r=np.linalg.norm(a-c[:,None],axis=2).mean(1);seg=np.linalg.norm(np.diff(c,axis=0),axis=1);L=int(np.flatnonzero(seg>.015)[-1]+1)
  assert 2<=L<12 and np.max(seg[L:])<.003
  # Actual growing apical point and actual preceding longitudinal tangent,
  # keep all centerline stations through active apex L exact.
  tan=c[L]-c[L-1];tan/=np.linalg.norm(tan);u=a[L-1,0]-c[L-1];u-=np.dot(u,tan)*tan;u/=np.linalg.norm(u);vv=np.cross(tan,u)
  v1=a[L-1,1]-c[L-1]
  if np.dot(v1,vv)<0.:vv=-vv
  phi=np.arange(11)*2*np.pi/11;side=np.cos(phi)[:,None]*u+np.sin(phi)[:,None]*vv
  fade=float(1.-smooth((float(f)-70.)/45.));bud=max(5e-5,float(r[L-1])*(.48+.18*(1.-min(1.,seg[L-1]/.28)))*fade);length=max(.00015,3.0*bud)
  n=13-L;t=np.linspace(0.,1.,n);shape=.10+.90*np.power(np.cos(t*np.pi/2),.80);rad=bud*shape
  q=(c[L][None,None]+t[:,None,None]*tan[None,None]*length+rad[:,None,None]*side[None]).astype('f4')
  start=(L-1)*11;W[j,start:132]=q.reshape(-1,3)
  assert np.array_equal(W[j,:start],V[j,:start])and np.array_equal(W[j,132:],V[j,132:])
  rows.append(dict(frame=float(f),actual_first_latent_original_ring=L,actual_replaced_dormant_ring_count=n,actual_old_source_active_apex_world=c[L].tolist(),actual_new_bud_base_radius_m=bud,actual_new_bud_length_m=length,actual_exact_active_apex_center_max_error_m=float(np.max(np.abs(q[0].astype('f8').mean(0)-c[L]))),actual_max_new_tip_vertex_change_m=float(np.max(np.linalg.norm(W[j,start:132].astype('f8')-V[j,start:132],axis=1)))))
 assert all(np.array_equal(W[j],V[j])for j,f in enumerate(d)if f>=115.)
 p=out/'actual-silk-early-apical-bud-arrays-v1.npz';np.savez_compressed(p,dates=d,vertices=W,faces_flat=z['faces_flat'],face_offsets=z['face_offsets'])
 j=out/'actual-silk-early-apical-bud-source-receipt.json';j.write_text(json.dumps(dict(scope='Actual source early living apex candidate from real original tip center/tangent, latent ring microbud instead of coincident needles before new juvenile upper leaf cohort. Basal integrated V5 source unaffected and all f115+ source exact keys. Source old organ attachment/full physical contact/native held.',actual_source_v5_root_crown_sha256=sha(prev),actual_prior_inherited_negative_diagnostic_sha256=sha(diag),actual_candidate_numeric_sha256=sha(p),actual_candidate_numeric_bytes=p.stat().st_size,actual_changed_original_source_dates=len(rows),rows=rows),indent=2)+'\n');print(sha(j))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
