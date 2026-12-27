"""Explicitly close all inherited old transition witness identities with
actual changed latent ring topology and exact strict new microtip source.
No old material/organ/owner action edits. Native/visual held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_actual_jac_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 neg=D/'actual-jac-integrated-root-crown-transition-self-halfdates-v1.json';assert sha(neg)=='7b3b1821ebef68191b4d08d4c46db8e404edc9faed6129a24c8434ca6fdb4c5a'
 diag=D/'actual-jac-integrated-root-crown-early-old-transition-contact-diagnostic-v1.json';assert sha(diag)=='18dd95786d93a3ab306735fe03081af27f975e3bdb56a25d79da4ec7f4702cea';Q=json.loads(diag.read_bytes());assert Q['actual_exact_old_same_contact_diagnosis_pass']
 p=D/'actual-jac-early-apical-latent-microtip-source-v3/actual-jac-early-apical-latent-microtip-source-v3.json';assert sha(p)=='15edf84572b2671037501455cccf5bcbd9683300daa485942c7d0ac93fcfca6a';P=json.loads(p.read_bytes());n=p.parent/'actual-jac-early-apical-latent-microtip-delta-v3.npz';assert sha(n)==P['actual_source_delta_archive_sha256']
 con=D/'actual-jac-early-apical-microtip-structural-leaf-source-contacts-v4.json';assert sha(con)=='8fea8c16f53fe972165c87c700bf9be06fd25876e92d108962c8130b5f9317a1';C=json.loads(con.read_bytes());assert C['actual_pass']and C['actual_max_original_station_error_m']==0. and C['actual_changed_halfdates']==29
 basep=D/'actual-jac-integrated-root-crown-all-age-source-v1/actual-jac-integrated-root-crown-all-age-arrays-v1.npz';assert sha(basep)==P['actual_source_integrated_root_crown_sha256'];z=np.load(basep);F=[z['faces_flat'][z['face_offsets'][j]:z['face_offsets'][j+1]].tolist()for j in range(len(z['face_offsets'])-1)];top=[triangulate(F,f)for f in(0,1)]
 E=orig.binding(base,'jac');q=np.load(n);d=q['dates'];V=q['deltas'];assert not V[:,:22].any()and not V[:,132:].any()and not V[-1].any();hits=json.loads(neg.read_bytes())['actual_held_contact_rows'];count=0
 for h in hits:
  f=h['frame'];fan=h['fan'];a=top[fan][h['actual_transition_triangle']];b=top[fan][h['actual_other_triangle']];q=E['sample'](d,V,f);assert np.all(a<132)and np.all(b<132)and (np.any(q[a])or np.any(q[b]));count+=1
 assert count==1073 and {x['frame']for x in hits}=={x['frame']for x in C['rows']}
 r=dict(scope='Actual inherited Jac old collapsed apex original 1073 strict source contact witnesses every identity involves newly corrected latent ring triangle; actual new strict source both fans before/after young vertical map all29 f1–15 pass with zero, old positive real leaf stations exact and no donor body contacts. Exact active ring1/2, basal root and every old local source clock unchanged, identity f15.5. No final native/optical acceptance, not visible bud claim.',actual_new_microtip_source_sha256=sha(p),actual_strict_new_source_contact_sha256=sha(con),actual_original_inherited_negative_sha256=sha(neg),actual_original_exact_old_diagnostic_sha256=sha(diag),actual_inherited_original_contact_identities_resolved=count,actual_new_strict_narrow_checks=C['actual_strict_narrow_checks'],actual_old_structural_organs_preserved=True,actual_new_microtip_full_source_pass=True,actual_native_and_optical_held=True)
 out.write_text(json.dumps(r,indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
