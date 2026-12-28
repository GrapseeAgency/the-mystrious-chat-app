"""Actual early source root/soil exposure and source material field candidate.
No geometry/clock changes; no native shader loaded. Preserve actual dark
wedge optic rejection and diagnose physical scale/terrain, not cover it up.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import faces,faces2tris
D=Path(__file__).resolve().parent
R=D.parent.parent
S=D/'dec28-silk-early-specimen-source-input-v1'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(p,h):assert p.is_file()and sha(p)==h;return p
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def terrain(q,V,tri):
 x=V[tri];xy=x[:,:,:2];m=np.all((xy.max(1)>=q.min(0)-1e-8)&(xy.min(1)<=q.max(0)+1e-8),axis=1);x=x[m];xy=xy[m]
 a=xy[:,0];u=xy[:,1]-a;v=xy[:,2]-a;den=u[:,0]*v[:,1]-u[:,1]*v[:,0];good=np.abs(den)>1e-14;a=a[good];u=u[good];v=v[good];den=den[good];z=x[good,:,2]
 rows=[]
 for i in range(0,len(q),256):
  w=q[i:i+256,None]-a[None];b=(w[:,:,0]*v[:,1]-w[:,:,1]*v[:,0])/den;c=(u[:,0]*w[:,:,1]-u[:,1]*w[:,:,0])/den
  inside=(b>=-1e-9)&(c>=-1e-9)&(b+c<=1+1e-9);assert np.all(inside.any(1));h=z[:,0]+b*(z[:,1]-z[:,0])+c*(z[:,2]-z[:,0]);rows.extend(np.max(np.where(inside,h,-np.inf),axis=1))
 return np.asarray(rows)
def main(out):
 assert not out.exists()
 p=need(S/'early-specimen-native-source-input.npz','8ee623ef47b38602e76794d40366772aee10fb93acf4a77f8dbdfe8199ce64d4')
 r=need(S/'early-specimen-source-composition-receipt.json','15ac5c40482aeb2c34614cac9d7569d6f89cac73618141dda3946e70cc4200d0')
 rr=need(D/'DEC28-SILK-ACTUAL-070-CAMBIAL-FAN-RESEAT-v1.json','52ca64758574915739e537bc0b2fd5750f6c3f5153ed4742c9369a2d58083a89')
 src=need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837')
 Z=np.load(p,allow_pickle=False);J=json.loads(r.read_bytes());A=json.loads(rr.read_bytes());plane=J['fixed_ground_plane_m'];rows=[]
 # Exact old source mature shader distance, not an inferred pixel size.
 assert "bu.inputs['Distance'].default_value=.018" in src.read_text()
 gt=[faces2tris(faces(Z['ground_faces_flat'],Z['ground_face_offsets']),k)for k in (0,1)]
 rawp=need(R/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
 with np.load(rawp,allow_pickle=False)as raw:d=raw['axis_0000_dates'];a0=raw['axis_0000_rings'][:,0].mean(1)
 radii=np.asarray([x['actual_min_radial_exit_m']for x in A['rows']]);dates=np.asarray([x['frame']for x in A['rows']])
 assert radii.min()>0
 # Physically bounded microrelief relative to earliest actual finite host
 # radius; not a biological measured roughness. Keep mature source old
 # shader untouched; applies only to candidate early f1–22 field.
 bump=float(radii.min()*.05)
 for i,f in enumerate(Z['sample_frames']):
  f=float(f);v=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i])
  h0=terrain(v[:,:2],ground,gt[0]);h1=terrain(v[:,:2],ground,gt[1]);h=np.maximum(h0,h1);above=v[:,2]-h
  r0=np.asarray([np.interp(f,d,a0[:,j])for j in range(3)]);xy=r0[:2];rad=np.linalg.norm(v[:,:2]-xy,axis=1)
  radhost=float(np.interp(f,dates,radii))
  # Source anatomical root partition: original upper trunk + true new
  # material fan; fine roof rows follow actual crown grade. Smooth field
  # grounded in measured local soil distance and radial proximity to
  # actual original stem line, no height-only color stripe.
  upper=np.r_[np.arange(132),np.arange(4225,len(v))];roof=np.arange(132,4092);under=np.arange(4092,4225)
  # Closest actual young stem centerline at world z; only actual
  # source root ring center and first reconstructed stable upper stem.
  c=v[:132].reshape(12,11,3).mean(1);zr=np.r_[float(np.median(h[roof])),c[0,2]];cr=np.vstack((xy,c[0,:2]))
  assert zr[1]>zr[0]
  t=np.clip((v[:,2]-zr[0])/(zr[1]-zr[0]),0.,1.);center=cr[0]*(1-t[:,None])+cr[1]*t[:,None];rd=np.linalg.norm(v[:,:2]-center,axis=1)
  shade=smooth(above/(2*radhost))
  mask=np.zeros(len(v),dtype='f4');mask[upper]=shade[upper];mask[roof]=(shade[roof]*np.exp(-(rd[roof]/(2*radhost))**2)).astype('f4');assert not mask[under].any()and np.all(mask[above<=0]==0)
  # Raised roof wedges are geometric, not repaired by a material mask.
  exposed=[]
  for q in(.0005,.002,.010,.020):
   ids=roof[above[roof]>q];exposed.append(dict(grade_height_threshold_m=q,actual_roof_points=len(ids),actual_max_radial_extent_m=float(rad[ids].max())if len(ids)else 0.,actual_max_radial_to_host_min_radius=float(rad[ids].max()/radhost)if len(ids)else 0.))
  rows.append(dict(frame=f,actual_cambial_min_radius_reference_m=radhost,actual_ground_fan_height_max_difference_m=float(np.max(abs(h0-h1))),actual_abovegrade_root_world_height_m=float(above.max()),actual_roof_abovegrade_max_height_m=float(above[roof].max()),actual_roof_exposed_wedge_metrics=exposed,original_mature_bump_distance_to_early_radius_ratio=.018/radhost,proposed_seedling_bump_distance_m=bump,source_material_mask_sha256=hd(mask),source_material_mask_green_weight_range=[float(mask.min()),float(mask.max())],abovegrade_upper_green_mean=float(mask[upper].mean()),buried_vertices_exact_zero_weight=int(np.sum(above<=0)),source_vertices_unchanged=True))
 # No binary output: source mask derivation deterministic from exact archive.
 out.write_text(json.dumps(dict(scope='Actual f1–22 root crown and exact original ground geometry audit at 13 source poses. Original user-rejected dark folded base remains; material field is a distinct source candidate, not geometric or optical solution. Actual source values diagnose mature bark microrelief disproportionate to early stem. No native material or source geometry/clock edit.',exact_inputs={str(x.relative_to(R)):sha(x)for x in(p,r,rr,src,rawp)},reference='NCSU exact Albizia julibrissin young stems bright green then light brown; Kanagawa photographed seedlings printed p31 shows green slender shoot, irregular dark organic ground. https://plants.ces.ncsu.edu/plants/albizia-julibrissin/ ; https://www.agri-kanagawa.jp/tebiki/mishou-zukan2011.pdf#page=34',candidate_material_source='Use exact original young twig/Rachis and rachillae/Sun leaf upper color family on living aboveground stem; lower root original bark palette. Both early materials microrelief capped at 5% minimum measured source host radius as conservative artistic bound. Smooth source mask follows exact ground/leader proximity; mature material held unchanged. No arbitrary texture color sampled from photograph.',rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]))
