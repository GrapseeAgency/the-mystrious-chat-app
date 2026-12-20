"""Exactly one f52 original camera bordered Cycles Object Index witness, no save."""
from hashlib import file_digest
from pathlib import Path
import json, math, sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

PIN = "8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203"
def sha(path):
    with path.open("rb") as f: return file_digest(f, "sha256").hexdigest()
def write(path,x):
    with path.open('x') as f: json.dump(x,f,indent=2,sort_keys=True)
def main(folder):
    source=Path(bpy.data.filepath)
    exr=folder/"profile-gizmo-original-f52.exr"
    state=folder/"profile-gizmo-original-f52-state.json"
    assert not exr.exists() and not state.exists()
    assert bpy.app.version==(4,3,2) and sha(source)==PIN
    scene=bpy.data.scenes["Fork / Portrait"]
    bpy.context.window.scene=scene
    assert len(scene.view_layers)==1
    layer=bpy.context.view_layer
    scene.frame_set(52); layer.update()
    cam=scene.camera
    assert cam.name=="Profile | 390 × 844" and cam.data.type=="ORTHO"
    obj=scene.objects["Icosphere"]; rig=scene.objects["BirdAsset"]
    skin=scene.objects["Articulated Common chaffinch"]
    bones=sorted(b.name for b in rig.pose.bones if b.custom_shape==obj)
    assert len(bones)==11 and len(obj.data.vertices)==42 and len(obj.data.polygons)==80
    assert obj.parent.name.startswith("Ordinary chaffinch | verified Yoshino branch seat")
    assert not obj.data.materials and obj.data.shape_keys is None
    assert skin.data.shape_keys and skin!=obj
    def paths(c,seq=()):
        row=(c.name,c.exclude,c.collection.hide_render,c.hide_viewport,c.collection.hide_viewport)
        path=(*seq,row)
        if obj.name in c.collection.objects: yield path
        for child in c.children:yield from paths(child,path)
    route=list(paths(layer.layer_collection))
    dg=bpy.context.evaluated_depsgraph_get()
    eo=obj.evaluated_get(dg)
    direct_instances=sum(q.object==eo and not q.is_instance for q in dg.object_instances)
    uv=[list(world_to_camera_view(scene,cam,eo.matrix_world@v.co)) for v in eo.data.vertices]
    rr=scene.render; ww,hh=(v*rr.resolution_percentage//100 for v in (rr.resolution_x,rr.resolution_y))
    assert (ww,hh)==(390,844)
    lo=[min(v[k] for v in uv) for k in range(3)]; hi=[max(v[k] for v in uv) for k in range(3)]
    clip=[cam.data.clip_start,cam.data.clip_end]
    assert clip[0]<lo[2]<=hi[2]<clip[1] and lo[0]<1 and lo[1]<1
    left=max(0,math.floor(lo[0]*ww)-3); bot=max(0,math.floor(lo[1]*hh)-3)
    right=min(ww,math.ceil(hi[0]*ww)+3);top=min(hh,math.ceil(hi[1]*hh)+3)
    old_index={q.pass_index:q.name for q in scene.objects if q.pass_index}
    helper_id,skin_id=27777,27778
    assert not ({helper_id,skin_id} & old_index.keys())
    receipt={"source_sha256":PIN,"original_camera":cam.name,"frame":52,"layer":layer.name,
       "no_original_hide_edit_or_save":True,"original_engine":rr.engine,"original_film_transparency":rr.film_transparent,
       "original_border_enabled":rr.use_border,"original_motion_blur":getattr(rr,'use_motion_blur',None),
       "original_compositing_enabled":rr.use_compositing,"original_nodes_enabled":scene.use_nodes,
       "original_compositor_nodes":[n.bl_idname for n in scene.node_tree.nodes] if scene.node_tree else [],
       "visibility":{"custom_shape_native_bones":bones,"object_hide_render":obj.hide_render,"camera_ray_visible":obj.visible_camera,
       "direct_viewport_depsgraph_objects":direct_instances,"collection_paths_name_excluded_hide_render_layer_hide_viewport_collection_hide_viewport":route,
       "separate_actual_skin_hide_render_at_frame":skin.hide_render},
       "real_mesh_vertices_uvz_bounds":[lo,hi],"original_camera_clip":clip,
       "original_output_px":[ww,hh],"border_xyxy_bottom_left_px":[left,bot,right,top],
       "raw_object_id":{"helper":helper_id,"real_skin":skin_id},
       "raw_no_compositor_no_sequencer":True}
    write(state,receipt)
    print("YOSHINO_PROFILE_EXACT_F52_RENDER_ELIGIBILITY",json.dumps(receipt,sort_keys=True),flush=True)
    assert route and any(not any(q[1] or q[2] for q in p) for p in route)
    assert not obj.hide_render and obj.visible_camera
    obj.pass_index,skin.pass_index=helper_id,skin_id
    layer.use_pass_object_index=True
    rr.engine="CYCLES"
    rr.use_compositing=False;rr.use_sequencer=False;rr.use_persistent_data=False;rr.use_stamp=False
    rr.threads_mode="FIXED";rr.threads=2
    rr.use_border=True;rr.use_crop_to_border=True
    rr.border_min_x=(left+0.01)/ww;rr.border_max_x=(right+0.01)/ww if right<ww else 1.
    rr.border_min_y=(bot+0.01)/hh;rr.border_max_y=(top+0.01)/hh if top<hh else 1.
    rr.image_settings.file_format="OPEN_EXR_MULTILAYER";rr.image_settings.color_depth="32";rr.image_settings.exr_codec="NONE"
    rr.filepath=str(exr)
    scene.cycles.device="CPU";scene.cycles.use_denoising=False
    scene.cycles.samples=4;scene.cycles.max_bounces=4
    assert bpy.ops.render.render(write_still=True,layer=layer.name)=={"FINISHED"}
    assert exr.is_file() and sha(source)==PIN and bpy.data.filepath==str(source)
    print("YOSHINO_PROFILE_ORIGINAL_F52_BORDER_DONE",sha(exr),exr.stat().st_size,flush=True)
if __name__=="__main__":main(Path(sys.argv[sys.argv.index("--")+1]))
