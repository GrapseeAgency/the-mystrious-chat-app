"""Matched post-training frame checks. Pass Noda’s original verified.json."""
from pathlib import Path
import json,sys,hashlib
old=Path(sys.argv[1]);before=json.loads(old.read_text());after=json.loads(Path('verified.json').read_text())
assert before['sha256']=='816aab33a3492c8ccf94e521b79cd7c1f8a8bef13d14ff59c0398e587c382892'
assert after['sha256']==hashlib.sha256(Path('Wisteria-Kasane.blend').read_bytes()).hexdigest()
dims=(752,1483,752,1483)
rows=[]
for frame,y in after['frames'].items():
 oldframe=int(frame)-288
 if oldframe<239 or str(oldframe) not in before['frames']:continue
 x=before['frames'][str(oldframe)]
 delta=[round((b-a)*d,5) for a,b,d in zip(x['insets']['21'],y['insets']['21'],dims)]
 rows.append({'Noda':oldframe,'Kasane':int(frame),'same_visible_object_counts':x['counts']==y['counts'],'height_change_mm':round(1000*(y['above_grade_m']-x['above_grade_m']),3),'width_change_mm':round(1000*(y['width_m']-x['width_m']),3),'profile_inset_delta_px_LTRB':delta})
assert len(rows)>=25 and all(r['same_visible_object_counts'] for r in rows)
maxdx=max(abs(v) for r in rows for v in r['profile_inset_delta_px_LTRB'])
assert maxdx<2
proof={'base_master_sha256':before['sha256'],'kasane_master_sha256':after['sha256'],'reference_audit_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'scope':'Original programme shifted by 288 frames after training. Compare the common sampled poses, not every vertex or shaded pixel. Bounds are computed from rounded insets in both Blender audits.','compared_frames':len(rows),'max_abs_profile_edge_delta_px':maxdx,'frames':rows}
Path('lineage.json').write_text(json.dumps(proof,indent=2))
print(len(rows),'matched frame pairs. Maximum profile edge difference',maxdx)
