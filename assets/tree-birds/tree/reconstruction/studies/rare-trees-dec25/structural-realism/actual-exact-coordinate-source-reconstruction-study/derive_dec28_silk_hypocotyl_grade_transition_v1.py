"""Distinct source-only correction to early welded roof. Exact original
ring0/ring1 determine hypocotyl; no invented root or leaf clock. Preserve
distal roof rings 24–29, underside, true stem and .070 fan material points.
"""
from pathlib import Path
import json,sys
import numpy as np
from derive_dec28_silk_actual_070_cambial_fan_reseat_v1 import load_inputs,sample,screen,faces2tris,unit,hits,need,sha,hd,K
from measure_dec28_silk_early_root_grade_and_living_cortex_v1 import terrain,smooth,D,S
def candidate(E,f,v,ground,gt):
 g=next(r for r in E.field['rows']if r['frame']==f)['actual_aboveground_vertical_growth_scale'];pl=E.field['actual_fixed_initial_original_ground_plane_m']
 a=sample(E.dr,E.raw,f).astype('f8');a[:,2]=np.where(a[:,2]>pl,pl+(a[:,2]-pl)*g,a[:,2])
 b=v[:11];a0=a.mean(0);b0=b.mean(0);roof=v[132:4092].reshape(30,132,3);new=v.copy();r=new[132:4092].reshape(30,132,3)
 # Start from actual lower hypocotyl at source half-station; use actual
 # angular correspondence (the source fan has 12 sectors per coarse edge).
 u=np.arange(132)/12;j=u.astype(int);t=u-j
 a1=(1-t[:,None])*a[j]+t[:,None]*a[(j+1)%11];b1=(1-t[:,None])*b[j]+t[:,None]*b[(j+1)%11]
 # Interpolated source ring plane passes through actual hypocotyl, not
 # the previous polar root-origin center; radial tissue tapers as authored.
 z0=float(roof[0,:,2].mean());alpha=(z0-a0[2])/(b0[2]-a0[2]);assert 0<alpha<.84
 # Source root0 is below true grade; use a short monotonically descending
 # neck to ground crossing, then expand the buried actual root footprint.
 # No new root axes and no change to old distal material points.
 h0=max(float(terrain(a0[None,:2],ground,tt)[0])for tt in gt)
 ag=np.clip((h0-a0[2])/(b0[2]-a0[2]),0.,alpha)
 for k in range(24):
  if k<=10:
   p=k/10.;s=alpha*(1-p)+ag*p;target=(1-s)*a1+s*b1
   # Align root roof to actual hypocotyl with measured true soil at ring
   # coordinates; restrict terminal emergence to genuine root0 radius.
   zground=np.maximum(*[terrain(target[:,:2],ground,tt)for tt in gt])
   target[:,2]=(1-p)*target[:,2]+p*zground
   r[k]=target
  else:
   p=(k-10)/14.;s=smooth(p);base=r[10];q=roof[k]
   r[k]=(1-s)*base+s*q
 # Exact source changes only selected old roof rows.
 assert np.array_equal(new[:132],v[:132])and np.array_equal(new[132+24*132:],v[132+24*132:])
 return new
def main(out):
 assert not out.exists();E=load_inputs();Z=np.load(need(S/'early-specimen-native-source-input.npz','8ee623ef47b38602e76794d40366772aee10fb93acf4a77f8dbdfe8199ce64d4'),allow_pickle=False)
 F=[Z['root_faces_flat'][x:y].tolist()for x,y in zip(Z['root_face_offsets'][:-1],Z['root_face_offsets'][1:])];tf=[faces2tris(F,k)for k in (0,1)]
 G=[Z['ground_faces_flat'][x:y].tolist()for x,y in zip(Z['ground_face_offsets'][:-1],Z['ground_face_offsets'][1:])];gt=[faces2tris(G,k)for k in (0,1)]
 q={};exec(compile(K.read_bytes(),K.name,'exec'),q);rows=[]
 for f in (1.,2.,15.,22.):
  i=list(Z['sample_frames']).index(f);v=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i]);n=candidate(E,f,v,ground,gt);changed=np.any(n!=v,1);checks=[]
  for t in tf:
   p=n[t];area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
   scr=screen(v,n,t,changed,q);scr['min_changed_area']=float(area[np.any(changed[t],1)].min());checks.append(scr)
  rows.append(dict(frame=f,changed=int(changed.sum()),old_sha=hd(v),candidate_sha=hd(n),screens=checks));print(f,checks,flush=True)
 out.write_text(json.dumps(dict(scope='Selected actual early roof source correction; any new contact held, not native or accepted. All old clocks/ground/upper stem/.070 fan/distal material exact.',rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]))
