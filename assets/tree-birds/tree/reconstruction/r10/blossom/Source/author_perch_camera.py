"""Yoshino R10: On the Living Lateral (Studio).
Add a reusable eye-level camera looking into the native bird's spring perch, at
verified wood contact, without changing the source tree, actors, or playback.
Use Blender 4.3.2 in background mode, loading the published R9 Studio first:
  blender -b R9-Studio.blend --python-exit-code 17 --python author_perch_camera.py \\
    -- --master Yoshino-R10-Studio.blend --receipt camera-receipt.json
"""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from hashlib import file_digest
import json
import math
from mathutils import Matrix,Vector
from pathlib import Path
import sys

import argparse
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--master", type=Path, required=True, help="A new output .blend path")
parser.add_argument("--receipt", type=Path, required=True)
a = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
assert bpy.app.background, "Use background Blender to keep the authored scene untouched until save"
assert a.master.suffix == ".blend" and not a.master.exists() and not a.receipt.exists()
cfg={"sha":"b8ee1d0b313a1464782108d3d0900dc16a09b67219842f8ba9ce43c6b0b6e25f",
     "close_scene":"Fork / Yoshino", "frame":1385,
     "camera":"Yoshino | at the garden wall", "close_branch":"Yoshino R9 | Living outer lateral"}
source=Path(bpy.data.filepath)
with source.open("rb") as f:
    assert file_digest(f,"sha256").hexdigest()==cfg["sha"],source.name
assert bpy.app.version==(4,3,2)
scene=bpy.data.scenes[cfg["close_scene"]]
old_scene = bpy.context.window.scene
old_frame = (scene.frame_current, scene.frame_subframe)
old_cam = scene.camera
prior_objects = set(scene.objects.keys())
old_controls = [(l.name,l.use) for l in scene.view_layers]
bpy.context.window.scene = scene
scene.frame_set(cfg["frame"])
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
original_camera=scene.objects[cfg["camera"]] if cfg["camera"] else scene.camera
assert original_camera is not None and original_camera.type=="CAMERA"
group=bpy.data.collections["Yoshino R9 | Verified mature woodland perch"]
mount,=[o for o in group.objects if o.type=="EMPTY" and o.get("native_branch")==cfg["close_branch"]]
branch=scene.objects[cfg["close_branch"]]
assert mount.name in scene.objects and branch.name in scene.objects and branch.type=="MESH"
def descend(root):
    stack=list(root.children)
    found=[]
    while stack:
        o=stack.pop()
        stack.extend(o.children)
        found.append(o)
    return found
bird=[o for o in descend(mount) if o.type=="MESH" and o.name in scene.objects
      and not o.evaluated_get(deps).hide_render]
assert bird and not branch.evaluated_get(deps).hide_render
rig,=[o for o in descend(mount) if o.type=="ARMATURE"]
assert len(rig.data.bones)==11
bird=[o for o in bird if o.data.shape_keys is not None and o.find_armature()==rig]
assert len(bird)==1, "Locate original feathered skin, not a rig witness"
def vertices(o):
    e=o.evaluated_get(deps)
    mesh=e.to_mesh()
    try:
        return [e.matrix_world @ v.co for v in mesh.vertices]
    finally:
        e.to_mesh_clear()
def spread(rows, limit):
    return [rows[(len(rows)*k)//limit] for k in range(limit)] if len(rows)>limit else rows
bird_points=[p for o in sorted(bird,key=lambda o:o.name) for p in spread(vertices(o),42)]
assert len(bird_points)>=25
lo=Vector(tuple(min(p[i] for p in bird_points) for i in range(3)))
hi=Vector(tuple(max(p[i] for p in bird_points) for i in range(3)))
span=(hi-lo).length
assert .075<=span<=.28,("Yoshino Studio",span)
seat=mount.evaluated_get(deps).matrix_world.translation.copy()
wood=vertices(branch)
wood_points=sorted((p for p in wood if (p-seat).length<.105),key=lambda p:(p-seat).length)
assert len(wood_points)>=12,("Yoshino Studio","no evaluated native perch surfaces near mount")
center=(lo+hi)*.5
aim=center.lerp(seat,.18)
view=original_camera.evaluated_get(deps).matrix_world.translation-aim
xy=Vector((view.x,view.y,0))
assert xy.length>.10
xy.normalize()
bird_set={o.name for o in bird}
btests=spread(bird_points,30)
wtests=spread(wood_points,14)
def visible(name_set, points, axis):
    count=0
    for p in points:
        hit,_,_,_,ob,_=scene.ray_cast(deps,p+axis*.64,-axis,distance=.648)
        if hit and ob is not None and ob.original.name in name_set:
            count+=1
    return count
ranked=[]
for angle in (0,35,-35,70,-70,112,-112,170):
    side=Matrix.Rotation(math.radians(angle),3,"Z") @ xy
    axis=Vector((side.x,side.y,.14)).normalized()
    b=visible(bird_set,btests,axis)
    k=visible({branch.name},wtests,axis)
    if b>=12 and k>=3:
        ranked.append((b*2+k,-abs(angle),angle,b,k,axis))
    if b>=26 and k>=9:
        break
assert ranked,("Yoshino Studio","no genuinely unobstructed native bird and branch")
_,_,angle,b,k,axis=max(ranked,key=lambda item:item[:2])

# A portrait-safe study camera. It is intentionally not the default camera and
# has no timeline bindings. The observer stays still while the branch lives.
camera_name = "Yoshino R10 | On the Living Lateral"
assert camera_name not in bpy.data.objects
cameras = bpy.data.collections.new("Yoshino R10 | Supplementary field studies")
scene.collection.children.link(cameras)
data = bpy.data.cameras.new(camera_name)
data.type = "PERSP"
data.lens = 65
data.sensor_fit = "VERTICAL"
data.sensor_height = 24
data.clip_start = .012
data.clip_end = original_camera.data.clip_end
cam = bpy.data.objects.new(camera_name, data)
cameras.objects.link(cam)

# Select a fixed real perspective eye rather than assuming that a parallel-ray
# angle remains clear at the actual distance or at opening/closing.
poses=[]
for dyaw in (0, 14, -14, 28, -28, 55, -55, 120, 180):
    flat=Matrix.Rotation(math.radians(angle+dyaw),3,"Z") @ xy
    for pitch in (.14,):
        direction=Vector((flat.x,flat.y,pitch)).normalized()
        for dist in (.54,.64,.76):
            poses.append((dyaw,pitch,dist,aim+direction*dist,direction))
score=[[] for _ in poses]
def camera_hits(location, deps, objects, points):
    count=0
    for p in points:
        d=p-location
        hit,_,_,_,o,_=scene.ray_cast(deps,location,d.normalized(),distance=d.length+.006)
        if hit and o is not None and o.original.name in objects:
            count+=1
    return count
survey_frames=(1385,)
for frame in survey_frames:
    assert scene.frame_current == frame
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    current_seat=mount.evaluated_get(deps).matrix_world.translation.copy()
    p_skin=spread(vertices(bird[0]),18)
    p_bark=spread(sorted((p for p in vertices(branch) if (p-current_seat).length<.10),
                           key=lambda p:(p-current_seat).length),12)
    assert len(p_bark)==12
    for j, (_,_,_,location,_) in enumerate(poses):
        score[j].append((camera_hits(location,deps,bird_set,p_skin),
                         camera_hits(location,deps,{branch.name},p_bark)))
    print("YOSHINO CAMERA SCAN",frame,max(s[-1] for s in score),flush=True)
# Keep the strongest minimum over the whole active window, with a plausible
# profile/level angle and spring opening weighting as tie-breakers.
for indices in ((0,),):
    valid=[(j,min(score[j][i][0] for i in indices),min(score[j][i][1] for i in indices)) for j in range(len(poses))]
    valid=[v for v in valid if v[1]>=9 and v[2]>=3]
    if valid:break
assert valid, "No static location reliably shows the real bird and native bark"
j,_,_=max(valid,key=lambda t:(min(t[1],t[2]*2),2*t[1]+t[2],-abs(poses[t[0]][0]),-abs(poses[t[0]][1]-.14)))
yaw_delta, pitch, distance, cam.location, direction=poses[j]
cam.rotation_euler=(-direction).to_track_quat("-Z","Y").to_euler()
data.lens=65*distance/.99
data.dof.focus_distance=(cam.location-center).length
print("YOSHINO SELECTED EYE",j,poses[j][:3],score[j],flush=True)

cam["recommended_frame"] = 1385
cam["authored_perch_window"] = str(mount["verified_window"])
cam["suggested_aspect"] = "4:5 portrait; branch and feet before background"
cam["source_native_branch"] = branch.name

# Verify look and visibility through the actual perspective camera, not the
# parallel-rays candidate test used to find the profile side. Keep the old
# cameras and frames untouched on disk. Render dimensions are only simulated.
r=scene.render
old_res=(r.resolution_x,r.resolution_y)
r.resolution_x,r.resolution_y=(480,600)
results=[]
for frame in (survey_frames[i] for i in indices):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    seat=mount.evaluated_get(deps).matrix_world.translation.copy()
    uv=world_to_camera_view(scene,cam,seat)
    assert .17 < uv.x < .83 and .15 < uv.y < .76 and uv.z > 0, (frame,tuple(uv))
    samples = spread(vertices(bird[0]),96)
    bounds=[world_to_camera_view(scene,cam,p) for p in samples]
    assert all(.055 < q.x < .945 and .055 < q.y < .945 and q.z > 0 for q in bounds), frame
    local=sorted((p for p in vertices(branch) if (p-seat).length<.10),key=lambda p:(p-seat).length)
    survey=spread(local,18)
    animal=camera_hits(cam.location,deps,bird_set,spread(samples,32))
    support=camera_hits(cam.location,deps,{branch.name},survey)
    assert animal>=13 and support>=4,(frame,animal,support)
    results.append({"frame":frame, "visible_native_skin_surface_rays":animal,
        "native_skin_rays":32,"visible_near_foot_bark_rays":support,
        "near_foot_bark_rays":len(survey), "seat_uv":list(uv),
        "sampled_bird_uv_extents":[min(q.x for q in bounds),min(q.y for q in bounds),max(q.x for q in bounds),max(q.y for q in bounds)]})

r.resolution_x,r.resolution_y=old_res
scene.frame_set(old_frame[0],subframe=old_frame[1])
bpy.context.window.scene=old_scene
assert scene.camera == old_cam
assert set(scene.objects.keys()) == prior_objects | {camera_name}
assert [(l.name,l.use) for l in scene.view_layers] == old_controls
bpy.context.preferences.filepaths.save_version=0
assert bpy.ops.wm.save_as_mainfile(filepath=str(a.master.resolve()),compress=True)=={"FINISHED"}
with a.master.open("rb") as f:
    output_sha=file_digest(f,"sha256").hexdigest()
receipt={"source_sha256":cfg["sha"],"blender_version":bpy.app.version_string,"source_scene":scene.name,
         "preserved_default_camera":old_cam.name,"preserved_playhead":list(old_frame),
         "new_camera":camera_name,"authoring":"single added camera and collection; no loaded source objects modified",
         "camera_world_location":list(cam.location),"camera_rotation_euler":list(cam.rotation_euler),
         "candidate_yaw_offset_deg":yaw_delta,"candidate_pitch_gradient":pitch,
         "candidate_distance_m":distance,"survey_frames":list(survey_frames),
         "candidate_visual_ray_counts":score[j],"samples":results,"output_bytes":a.master.stat().st_size,"output_sha256":output_sha}
with a.receipt.open("x",encoding="utf-8") as f:
    json.dump(receipt,f,sort_keys=True,indent=2)
print("YOSHINO_R10_CAMERA_OK",json.dumps(receipt,sort_keys=True),flush=True)
