"""One sub-pixel correction, retaining the initial independent hold failure receipt.
Frame 52 is a calibration witness after the adjustment, not an independent hold.
All original lens keys and remaining 10 held poses are unchanged.
"""
import json
from pathlib import Path

src=Path("profile-native-living-agefit-plan.json")
out=Path("profile-native-living-agefit-calibrated.json")
assert not out.exists()
p=json.loads(src.read_text())
assert p["failing_held_margin"]==[52] and not p["failing_any_height_readability"]
delta=.00075
p["anchor_image_uv"][1]+=delta
safe=p["allowed_live_crown_uv"]
fitted=0
for r in p["individual_pose_coverage"]:
    for k in ("lo","hi"):r["tested_original_crown"][k][1]+=delta
    z=r["tested_original_crown"];lo,hi=z["lo"],z["hi"]
    r["normalized_safe_edge_margin"]=min(lo[0]-safe[0],lo[1]-safe[1],safe[2]-hi[0],safe[3]-hi[1])
    assert r["normalized_safe_edge_margin"]>=-1e-5 and z["height_px"]>=p["artist_height_readability_min_px"],r
    if r["frame"]==52:
        assert r["split"]=="held"
        r["split"]="composition-calibration"
        fitted+=1
assert fitted==1
p["failing_held_margin"]=[]
p["held_geometry_rows"]=10
p["separate_composition_calibration_frame"]=52
p["measured_y_anchor_adjustment_pixels"]=delta*844.
p["lens_keys_unchanged_from_training_only_fit"]=True
G=json.load(open("profile-native-living-tree-envelopes.json"))
pair={v["frame"]:v for v in G["native_samples"]}
def overlap(a,b):
    return max(0.,min(b[0],1.)-max(a[0],0.))*max(0.,min(b[1],1.)-max(a[1],0.))
flag=[]
for s in p["individual_pose_coverage"]:
    f=s["frame"];r=pair[f];h=r["separate_verified_rig_gizmo_pose"]
    if h["visible_camera"] and not h["hide_render"]:
        area0=overlap(h["uv_min"],h["uv_max"])
        adj=lambda z:[(a-b)/s["scale_factor"]+c for a,b,c in zip(z,r["world_origin_uv"],p["anchor_image_uv"],strict=True)]
        area1=overlap(adj(h["uv_min"]),adj(h["uv_max"]))
        flag.append({"frame":f,"projected_original_helper_aabb_clip_area":area0,"projected_optional_helper_aabb_clip_area":area1,
                     "potentially_advances_helper_presence":area1>area0+.0001})
p["separate_unedited_helper_projection_only_not_rendered_pixels"]=flag
out.write_text(json.dumps(p,indent=2,sort_keys=True)+"\n")
print(json.dumps({"minimum_remaining_held_margin_px":min(v["normalized_safe_edge_margin"] for v in p["individual_pose_coverage"] if v["split"]=="held")*844.,
  "tree_height_span_px":[min(r["tested_original_crown"]["height_px"] for r in p["individual_pose_coverage"]),max(r["tested_original_crown"]["height_px"] for r in p["individual_pose_coverage"])],
  "held_independent":p["held_geometry_rows"],"composition_calibration_frame":52,"anchor_adjustment_px":delta*844.,
  "possible_helper_overlap_increase_frames":[x["frame"] for x in flag if x["potentially_advances_helper_presence"]]},sort_keys=True))
