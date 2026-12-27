"""Stable material-space rest atlas for genuine integrated V5 Silk crown.
Preserve exact old upper trunk cylindrical material coordinates. New fine
basal roof uses original sector angle, physical radial mature coordinate
with continuous shoulder bridge, and actual root-surface arclength so bark
flows down bole and along real radial roots without seam or sliding.
Non-root actor ages/donor coords retain exact prior cortical source."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(out):
 assert not out.exists();out.mkdir()
 p=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';old=D/'actual-silk-bark-cortical-source-v1/actual-silk-bark-cortical-atlas-v1.npz'
 assert sha(p)=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a'and sha(old)=='858a62246b49848c7857f02fde9091c9db670d8c7475bd4356a15becf9500494'
 with np.load(p,allow_pickle=False)as z,np.load(old,allow_pickle=False)as q:
  date=z['dates'];v=z['vertices'][np.flatnonzero(date==738.)[0]].astype('f8');a=q['axis_0000_coord'];oldage=q['axis_0000_age'];oldd=q['axis_0000_frame'];oldatlas=a[1:].reshape(-1,3)
  U=132;N=132;M=30;roof=v[U:U+N*M].reshape(M,N,3);under=v[U+N*M:U+N*M+N];center=v[-1,:2]
  # Fine ring azimuth follows exactly the original ring1 sector index via
  # 12 equal subdivisions, not world texture projection.
  theta=np.arange(N)*2*np.pi/N;unit=np.column_stack([np.cos(theta),np.sin(theta)])
  top_r=np.linalg.norm(a[1,:,:2],axis=1);r_top=np.interp(np.arange(N)/12,np.arange(12),np.r_[top_r,top_r[0]])
  oldtop=v[:11];top_interp=np.empty((N,3))
  for j in range(N):
   k=j//12;t=(j%12)/12.;top_interp[j]=oldtop[k]*(1-t)+oldtop[(k+1)%11]*t
  bridge=np.linalg.norm(roof[0]-top_interp,axis=1)
  # Material radial coordinate begins at old cylindrical rest radius;
  # bridge and all subsequent real roof surface arclength are measured.
  radius=np.linalg.norm(roof[:,:,:2]-center[None,None,:],axis=2);rmat=r_top[None]+(radius-radius[0,None])+np.linalg.norm(roof[0,:,:2]-top_interp[:,:2],axis=1)[None]
  length=np.concatenate([np.zeros((1,N)),np.cumsum(np.linalg.norm(np.diff(roof,axis=0),axis=2),axis=0)],axis=0)
  zmat=float(a[1,0,2])-bridge[None]-length
  new=np.concatenate([unit[None]*rmat[:,:,None],zmat[:,:,None]],axis=2)
  u=new[-1].copy();u[:,2]-=np.linalg.norm(under-roof[-1],axis=1);cap=np.array([[0.,0.,float(u[:,2].min())]])
  c=np.concatenate([oldatlas,new.reshape(-1,3),u,cap],axis=0).astype('f4')
  assert c.shape==v.shape and np.array_equal(c[:132],oldatlas)and np.isfinite(c).all()
  # No zero-length or material seams on the actual new continuous
  # circumferential coordinate field. Physical root surface arc retained.
  ds=np.linalg.norm(np.roll(new,-1,axis=1)-new,axis=2);dr=np.linalg.norm(np.diff(new,axis=0),axis=2);assert np.min(ds)>0 and np.min(dr)>0
  arcres=float(np.max(np.abs((new[:-1,:,2]-new[1:,:,2])-np.linalg.norm(np.diff(roof,axis=0),axis=2))));assert arcres<1e-12
  p0=out/'actual-silk-integrated-crown-cortical-atlas-v1.npz';np.savez_compressed(p0,root0_coords=c,root0_age=oldage,root0_dates=oldd)
  r=dict(scope='New integrated actual root crown stable material-space root0 rest atlas. Original upper cylindrical bark coordinates exact, fine radial surface physical arclength and seam-free root azimuth. Other visible nonroot materials/age from exact old atlas, archived previous root objects unchanged.',actual_integrated_source_numeric_sha256=sha(p),actual_old_cortical_atlas_sha256=sha(old),actual_new_integrated_root0_points=len(c),actual_old_upper_unchanged_material_points=132,actual_basal_roof_surface_arclength_max_residual_m=arcres,actual_min_circumferential_material_neighbor_m=float(ds.min()),actual_min_radial_material_neighbor_m=float(dr.min()),actual_integrated_root0_cortical_coord_sha256=hd(c),actual_original_root0_age_curve_sha256=hd(np.column_stack((oldd,oldage)).astype('f4')),actual_atlas_archive_sha256=sha(p0),actual_atlas_archive_bytes=p0.stat().st_size)
  p=out/'actual-silk-integrated-crown-cortical-atlas-receipt.json';p.write_text(json.dumps(r,indent=2)+'\n');print(sha(p))
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
