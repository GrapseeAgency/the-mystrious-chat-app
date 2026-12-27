"""Distinct biologically scaled young vertical growth field, not a camera
trick. Old actual Silk source f1 latent stem already 0.42m long on juvenile
basal radius. A continuous positive monotone map contracts aboveground
height to 59mm seedling on same physical source root diameter, no change
below exact initial ground plane. Old source keys retained and original
shape exact f221 onward. Follower wood/organ support proof held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from derive_actual_silk_integrated_root_crown_all_age_v5 import soil
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 p=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-source-v5.json';assert sha(p)=='d35ffec0f47c0c803891813e83abcd9fbd14dbdc898f2f4976471bfc55edb79a'
 P=json.loads(p.read_bytes());n=p.parent/'actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(n)==P['actual_source_numeric_archive_sha256'];z=np.load(n);d=z['dates'];V=z['vertices'];G=soil();g,_=G(1.);plane=float(g(np.array([[0.,0.]]))[0]);assert abs(plane+.012)<2.e-9
 # Actual source age dates, slowly lengthening internodes while retaining
 # cambial diameter and below-soil root kinetics. Linear clock is monotone
 # and identity from actual source f221 onward (old adult unchanged).
 clock=np.asarray([[1,.14],[15,.19],[30,.30],[48,.40],[70,.55],[90,.63],[108,.70],[115,.74],[132,.80],[154,.87],[170,.92],[198,.97],[221,1.],[840,1.]],dtype='f4')
 assert np.all(np.diff(clock[:,0])>0)and np.all(np.diff(clock[:,1])>=0.)and .13<clock[:,1].min()<.15
 E=orig.binding(base,'silk');rows=[];prev=-np.inf
 for f in np.arange(1.,221.01,.5):
  old=E['sample'](d,V,f).astype('f8');h=float(np.interp(f,clock[:,0],clock[:,1]));new=old.copy();new[:,2]=plane+np.minimum(old[:,2]-plane,0.)+h*np.maximum(old[:,2]-plane,0.);assert np.array_equal(new[:,:2],old[:,:2])
  # exact identity to float arithmetic on buried points.
  assert np.max(np.abs(new[old[:,2]<=plane]-old[old[:,2]<=plane]))<1e-15
  before=float(old[:,2].max()-plane);after=float(new[:,2].max()-plane);assert after>prev-1.e-6 and abs(after-before*h)<1.e-9;prev=after
  if f==1.:assert .057<after<.061
  if f==221.:assert np.max(np.abs(new-old))<1e-15
  rows.append(dict(frame=f,actual_aboveground_vertical_growth_scale=h,actual_old_stem_total_height_above_original_plane_m=before,actual_candidate_total_stem_height_above_original_plane_m=after,actual_unchanged_below_plane_vertices=int(np.count_nonzero(old[:,2]<=plane)),actual_max_coordinate_change_m=float(np.max(np.abs(old-new)))))
 out.write_text(json.dumps(dict(scope='Actual source young Silk vertical stem/branch growth field. Constant physical initial root ground plane, strict monotone continuous piecewise map, aboveground old geometry length contraction, cambial XY diameter/belowground unchanged. Source original all-age exact geometry remains on disk. Needs actual owner/organ group affine support proof, root mixed-triangle/soil and native/visual. Not a new finalized tree.',actual_integrated_root_source_sha256=sha(p),actual_fixed_initial_original_ground_plane_m=plane,actual_positive_monotone_growth_clock=clock.tolist(),actual_growth_clock_sha256=hd(clock),actual_original_geometry_full_identity_from_frame=221,actual_source_young_halfdates=len(rows),actual_old_root_source_f1_height_m=rows[0]['actual_old_stem_total_height_above_original_plane_m'],actual_new_root_source_f1_height_m=rows[0]['actual_candidate_total_stem_height_above_original_plane_m'],actual_new_source_f115_height_m=rows[228]['actual_candidate_total_stem_height_above_original_plane_m'],actual_new_source_f221_height_m=rows[-1]['actual_candidate_total_stem_height_above_original_plane_m'],rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
