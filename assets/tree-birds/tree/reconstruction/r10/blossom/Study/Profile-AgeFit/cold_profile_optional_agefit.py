"""Cold verify a scratch-only native companion, not a render or publication."""
from hashlib import file_digest
from pathlib import Path
import json,sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

(receipt_path,)=sys.argv[sys.argv.index("--")+1:]
r=json.loads(Path(receipt_path).read_text());p=Path(bpy.data.filepath)
with p.open("rb") as f: actual=file_digest(f,"sha256").hexdigest()
assert actual==r["new_master_sha256"] and p.stat().st_size==r["new_master_bytes"]
assert bpy.app.version==(4,3,2) and r["original_objects_and_plant_unchanged"]
assert r["optional_separate_camera"]=="Yoshino | Age-fit portrait companion" and r["original_active_camera_retained"]=="Profile | 390 × 844"
s=bpy.data.scenes["Fork / Portrait"]
assert len(bpy.data.scenes)==1 and s.camera.name=="Profile | 390 × 844" and s.frame_current==203
assert abs(s.camera.data.ortho_scale-6.64)<1e-6
assert "Yoshino R10 | On the Living Lateral" not in bpy.data.objects
assert s.world.name=="Muted sky" and not any(m.camera for m in s.timeline_markers)
c,=bpy.data.collections["Yoshino | Optional age-fit profile study"].objects
assert s.objects[c.name]==c and s.camera!=c and c.data.type=="ORTHO"
assert len(c.animation_data.action.fcurves)==3
scale,=c.data.animation_data.action.fcurves
assert scale.data_path=="ortho_scale" and len(scale.keyframe_points)==12
q=bpy.data.objects["Icosphere"]; assert q.visible_camera and not q.hide_render
assert q.name==r["unmodified_verified_rig_helper_not_fitted"]["name"]
trial=bpy.data.scenes.new("Temporary cold optics check")
trial.collection.objects.link(c);trial.camera=c
trial.render.resolution_x,trial.render.resolution_y,trial.render.resolution_percentage=(780,1688,50)
bpy.context.window.scene=trial
check=[]
for f in (22,350,1403,1702):
    e,=[d for d in r["actual_camera_optics_probe"] if d["frame"]==f]
    trial.frame_set(f);bpy.context.view_layer.update()
    ev=c.evaluated_get(bpy.context.evaluated_depsgraph_get())
    root=world_to_camera_view(trial,ev,Vector((0,0,0)))
    assert max(abs(u-v) for u,v in zip(root[:2],e["root_uv"],strict=True))<2e-6
    assert abs(ev.data.ortho_scale-e["camera_optical_scale"])<2e-6
    check.append(f)
print("YOSHINO_OPTIONAL_PROFILE_AGEFIT_COLD_OK",actual,p.stat().st_size,check,flush=True)
