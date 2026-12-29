"""Exact mature Albizia wood and retained root-candidate material coordinates.
Distinct living twig/older grey-brown cortex; metric relief capped on actual
radius, soil-contact darkening from actual grade. No geometry/source clock
alteration, no empirical reflectance or global root contact claim."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 c=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 a=need(D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3/fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')
 C=np.load(c,allow_pickle=False);A=np.load(a,allow_pickle=False);F=C['source_frames'];W=C['actual_wood_ring_world'];O=C['actual_wood_ring_offsets'];S=C['actual_wood_ring_shapes'];B=A['separate_old_integrated_root_candidate_world'];G=A['exact_original_ground_selected_world']
 assert np.array_equal(F,A['source_frames']) and len(S)==576
 # Source material world metric positions are immutable. Derive smooth
 # radius-dependent maturity instead of imposing identical bark on twigs.
 def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
 def field(V,R0,H):
  x,y,z=V.T;age=smooth((R0-.002)/.07)
  # subdued olive/cinnamon current cortex and grey-brown older surfaces.
  # Long axial irregularity is low contrast (actual fine relief is shader).
  patch=.55+.18*np.sin(5*x+1.7*y+.6*z)+.14*np.cos(7*y-2.1*x+.37*z)+.09*np.sin(11*x+9*y+1.1*z)
  patch=np.clip(patch,0,1);young=np.array([.115,.109,.065]);older=np.array([.167,.142,.109])
  color=young[None,:]*(1-age[:,None])+older[None,:]*age[:,None]
  color*= (.81+.32*patch[:,None]);damp=smooth((.055-H)/.09);color*=1-.28*damp[:,None]
  rough=np.clip(.56+.24*age+.06*patch-.07*damp,.48,.88)
  # Never impose a global 18mm bump on a 1mm twig. Actual radius gives
  # ceiling below 4% of local radius, and <=1.3mm old bark.
  relief=np.minimum(R0*.04,.000075+.001225*age)
  return color.astype('f4'),rough.astype('f4'),relief.astype('f4'),age.astype('f4'),H.astype('f4')
 Q={};rows=[]
 for fi,f in enumerate(F):
  gg=G[fi].astype('f8');grade=LinearNDInterpolator(gg[:,:2],gg[:,2]);wood=W[fi].astype('f8');bas=B[fi].astype('f8')
  radii=np.empty(len(wood));centers=[];center_rad=[]
  for ai,(nr,ns) in enumerate(S):
   lo,hi=O[ai:ai+2];v=wood[lo:hi].reshape(nr,ns,3);mid=v.mean(1);r=np.linalg.norm(v-mid[:,None],axis=2).mean(1);radii[lo:hi]=np.repeat(r,ns)
   if ai<7:centers.extend(mid);center_rad.extend(r)
  assert np.min(radii)>0
  # Candidate connected bole-roof inherits trunk radius as smoothly
  # decreasing from actual centerline; use nearest basal axis only for
  # distal roots, not a synthetic root geometry.
  centers=np.asarray(centers);center_rad=np.asarray(center_rad);dist=((bas[:,None,:]-centers[None,:,:])**2).sum(2);rr=center_rad[np.argmin(dist,axis=1)]
  ww=zfield=wood[:,2]-grade(wood[:,:2]);bb=bas[:,2]-grade(bas[:,:2]);assert np.isfinite(ww).all()and np.isfinite(bb).all()
  for label,v,r,h in [('wood',wood,radii,ww),('retained_root_candidate',bas,rr,bb)]:
   vals=field(v,r,h)
   for name,e in zip(('color_linear','roughness','relief_m','old_cortex_weight','above_grade_m'),vals):Q.setdefault(label+'_'+name,[]).append(e)
   rows.append(dict(frame=int(f),scope=label,actual_vertex_count=len(v),radius_min=float(r.min()),radius_max=float(r.max()),relief_min_m=float(vals[2].min()),relief_max_m=float(vals[2].max()),roughness_range=[float(vals[1].min()),float(vals[1].max())],actual_grade_finite=True))
 Q={k:np.asarray(v)for k,v in Q.items()};Q['source_frames']=F;Q['actual_wood_ring_offsets']=O
 assert all(np.isfinite(v).all()for v in Q.values())and not out.exists();out.mkdir()
 p=out/'silk-mature-actual-bole-bark-field.npz';np.savez_compressed(p,**Q)
 r=out/'silk-mature-actual-bole-bark-field-receipt.json';r.write_text(json.dumps(dict(scope='Material only, exact five old mature date source wood/rings/root-candidate poses and grade preserved. Old original broad 18mm material bump replaced by per-vertex physically scale-limited bark relief independent of tree geometry. Illustrative bark reflectance/roughness, exact grade-relative soil contact, root candidate prior global contact hold unchanged. No native or optical acceptance.',source_hashes={str(x.relative_to(R)):sha(x)for x in(a,c)},actual_exact_geometry_retained=True,actual_original_root_candidate_hold_retained=True,actual_source_pass=True,actual_rows=rows,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in Q.items()}),indent=2)+'\n')
 print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
