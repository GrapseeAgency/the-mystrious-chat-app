"""Distinct actual Jac original latent apex source correction f1–15,
smooth identity by f22 before old leaf0004 source first f24. Original root
crown and actual active upper station centerline untouched. Physically
rounded tip bud source lengths account for approved new young height
field, giving real ~1–2mm abovegrade bud instead of collapsed 20um rings.
Actual contact/organ support source separate."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def main(base,out):
 assert not out.exists();out.mkdir()
 p=D/'actual-jac-integrated-root-crown-all-age-source-v1/actual-jac-integrated-root-crown-all-age-source-v1.json';assert sha(p)=='a05b347e83ec036702e958e24c03c148ea8e4f189a328269866d9192f2185397';P=json.loads(p.read_bytes());n=p.parent/'actual-jac-integrated-root-crown-all-age-arrays-v1.npz';assert sha(n)==P['actual_source_numeric_archive_sha256']
 neg=D/'actual-jac-integrated-root-crown-early-old-transition-contact-diagnostic-v1.json';assert sha(neg)=='18dd95786d93a3ab306735fe03081af27f975e3bdb56a25d79da4ec7f4702cea'
 gp=D/'actual-jac-young-vertical-growth-field-v1.json';assert sha(gp)=='6aba40d0dd13e80b022234079f15525b11789d963681f6daecaac4c4301e7ef5';G=json.loads(gp.read_bytes());clock=np.asarray(G['actual_positive_monotone_growth_clock'],dtype='f4')
 z=np.load(n,allow_pickle=False);d=z['dates'];V=z['vertices'];E=orig.binding(base,'jac');m=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(m)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(m,allow_pickle=False)as mm:dd=mm['axis_0000_dates'];old=mm['axis_0000_rings']
 delta=[];rows=[]
 for f in (1.,15.):
  a=E['sample'](dd,old,f).astype('f8');c=a.mean(1);r=np.linalg.norm(a-c[:,None],axis=2).mean(1);seg=np.linalg.norm(np.diff(c,axis=0),axis=1);L=int(np.flatnonzero(seg>.015)[-1]+1);assert L==2 and np.max(seg[L:])<.003
  tan=c[L]-c[L-1];tan/=np.linalg.norm(tan);u=a[L-1,0]-c[L-1];u-=np.dot(u,tan)*tan;u/=np.linalg.norm(u);vv=np.cross(tan,u)
  if np.dot(a[L-1,1]-c[L-1],vv)<0.:vv=-vv
  phi=np.arange(11)*2*np.pi/11;side=np.cos(phi)[:,None]*u+np.sin(phi)[:,None]*vv
  bud=float(r[L-1])*.54;h=float(np.interp(f,clock[:,0],clock[:,1]));length=max(.0009,2.4*bud)/h
  t=np.linspace(0.,1.,13-L);rad=bud*(.08+.92*np.power(np.cos(t*np.pi/2),.82));q=(c[L][None,None]+t[:,None,None]*tan[None,None]*length+rad[:,None,None]*side[None]).astype('f4')
  ix=np.flatnonzero(d==f)[0];v=V[ix].copy();start=(L-1)*11;v[start:132]=q.reshape(-1,3);D0=v.astype('f8')-V[ix].astype('f8');assert not D0[:start].any()and not D0[132:].any();delta.append(D0.astype('f4'))
  rows.append(dict(frame=f,actual_active_original_root_tip_ring=L,actual_bud_base_radius_m=bud,actual_bud_source_length_m=length,actual_young_height_field_scale=h,actual_physical_final_vertical_bud_length_m=length*h*abs(float(tan[2])),actual_replaced_original_latent_ring_count=13-L,actual_old_active_tip_centerline_world=c[L].tolist(),actual_old_active_tip_center_retained_residual_m=float(np.max(np.abs(q[0].astype('f8').mean(0)-c[L])))))
 dates=np.asarray([1.,15.,17.,19.,21.,22.],dtype='f4')
 for f in dates[2:]:delta.append((delta[1].astype('f8')*(1.-smooth((float(f)-15.)/7.))).astype('f4'))
 delta=np.asarray(delta,dtype='f4');assert not np.any(delta[:,132:])and not np.any(delta[-1]);p=out/'actual-jac-early-apical-bud-local-delta-v1.npz';np.savez_compressed(p,dates=dates,deltas=delta)
 j=out/'actual-jac-early-apical-bud-local-delta-source-v1.json';j.write_text(json.dumps(dict(scope='True tiny living Jac apex source correction of inherited original latent geometry, exact f1/15 active tip center and original old trunk station through first active tip. Rounded ovate taper physically1–2mm vertical after young height field; six local offset keys fade to zero before original old leaf0004 f24. Original basal geometry/old source actions untouched. Strict self/organ contact and native/optic held.',actual_source_integrated_root_crown_sha256=sha(n),actual_prior_inherited_old_negative_diagnostic_sha256=sha(neg),actual_young_height_source_sha256=sha(gp),actual_source_delta_archive_sha256=sha(p),actual_source_delta_bytes=p.stat().st_size,actual_source_delta_float32_sha256=hd(delta),actual_source_key_dates=dates.tolist(),actual_new_source_bud_zero_from_frame=22.,rows=rows),indent=2)+'\n');print(sha(j))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
