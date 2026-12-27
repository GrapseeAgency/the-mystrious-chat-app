"""Silk all early source halfdates exact physical root growth map: XY and
belowgrade root points unchanged, full distal skirt remains buried; actual
coarse/fine trunk connector above the fixed affine plane and soil. Source
root roof fresh topology same XY, no new upward terrain penetration.
Native/optic held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from derive_actual_silk_integrated_root_crown_all_age_v5 import soil
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 g=D/'actual-silk-young-vertical-growth-field-v1.json';assert sha(g)=='0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2';G=json.loads(g.read_bytes());p=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-source-v5.json';assert sha(p)==G['actual_integrated_root_source_sha256'];P=json.loads(p.read_bytes());n=p.parent/'actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(n)==P['actual_source_numeric_archive_sha256']
 z=np.load(n);dd=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];top=[triangulate(F,f)for f in(0,1)]
 E=orig.binding(base,'silk');B=soil();plane=G['actual_fixed_initial_original_ground_plane_m'];rows=[];held=[]
 for r in G['rows']:
  f=r['frame'];h=r['actual_aboveground_vertical_growth_scale'];old=E['sample'](dd,V,f).astype('f8');v=old.copy();v[:,2]=plane+np.minimum(old[:,2]-plane,0.)+h*np.maximum(old[:,2]-plane,0.);assert np.array_equal(v[:,:2],old[:,:2])and np.max(v[:,2]-old[:,2])<=1e-15
  ground,_=B(f);root_ids=np.r_[np.arange(11),np.arange(132,264),np.arange(132+132*29,132+132*31),len(v)-1];height=ground(v[root_ids,:2]);gaps=v[root_ids,2]-height
  upper=float(gaps[:143].min());burial=float(-gaps[143:].max());conn=[];geo=[]
  for t in top:
   bridge=t[np.any(t<11,axis=1)];conn.append(float(old[bridge,2].min()-plane))
   a=v[t];b=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);mask=np.any((t<11)|(t>=132),axis=1);geo.append(float(b[mask].min())*.5)
  bad=upper<=0.00015 or burial<=.00015 or min(conn)<=0.00015 or min(geo)<=1e-14
  row=dict(frame=f,actual_min_live_collar_connector_above_true_soil_m=upper,actual_min_distal_skirt_under_true_soil_m=burial,actual_old_bridge_min_above_shared_affine_plane_m=min(conn),actual_new_min_changed_face_area_m2=min(geo),actual_pass=not bad);rows.append(row)
  if bad:held.append(row)
 R=dict(scope='Actual early Silk root soil/height source. All fixed XY, below-plane geometry unchanged and no vertex raised. Actual ground triangles ray collar connector remains above true soil, distal root skirt below both fan ground envelope; all bridge triangles above common affine plane and nondegenerate. Root-old self contacts preserved, no new native art acceptance.',actual_young_growth_source_sha256=sha(g),actual_early_halfdates=len(rows),actual_min_true_collar_clearance_m=min(x['actual_min_live_collar_connector_above_true_soil_m']for x in rows),actual_min_true_distal_burial_m=min(x['actual_min_distal_skirt_under_true_soil_m']for x in rows),actual_min_bridge_affine_plane_clearance_m=min(x['actual_old_bridge_min_above_shared_affine_plane_m']for x in rows),actual_min_changed_face_area_m2=min(x['actual_new_min_changed_face_area_m2']for x in rows),actual_held_count=len(held),actual_held_rows=held,actual_pass=not held,rows=rows)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps({k:v for k,v in R.items()if k not in ('rows','actual_held_rows')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
