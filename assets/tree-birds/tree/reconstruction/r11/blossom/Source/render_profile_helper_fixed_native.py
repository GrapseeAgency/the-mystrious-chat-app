"""Render only two diagnostic ID witnesses from the freshly cold-certified packed derivative."""
import json,math,sys
from hashlib import file_digest
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

WIDTH,HEIGHT=390,844
COMPANION="Yoshino | Age-fit portrait companion"
HELPER,SKIN,RIG="Icosphere","Articulated Common chaffinch","BirdAsset"
OBJECT_IDS={"helper":27777,"skin":27778,"bark":27779}
BARK=("TRUNK",*(f"B{i:02}" for i in range(1,9)))
def sha(p):
    with p.open("rb") as f:return file_digest(f,"sha256").hexdigest()
def bounds(scene,cam,actor):
    mesh=actor.to_mesh()
    try:
        assert len(mesh.vertices)>0 and len(mesh.polygons)>0
        vs=[world_to_camera_view(scene,cam,actor.matrix_world@v.co) for v in mesh.vertices]
        return [[fn(v[i] for v in vs) for i in range(3)] for fn in (min,max)]
    finally:actor.to_mesh_clear()
def authored_setup(s,L):
    assert s.camera.name=="Profile | 390 × 844" and s.frame_current==203 and s.frame_subframe==0
    assert len(s.view_layers)==1 and L.name=="ViewLayer" and L.use and not any(m.camera for m in s.timeline_markers)
    r=s.render
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(780,1688,50) and r.engine=="CYCLES"
    assert not r.film_transparent and not r.use_border and not s.use_nodes
    old=s.camera;cam=s.objects[COMPANION]
    assert cam.type=="CAMERA" and old.data.type==cam.data.type=="ORTHO"
    assert not old.animation_data and not old.data.animation_data
    return old,cam
def run(mode,out):
    assert mode in ("young","adult")
    expected=json.loads((out/"helper-packed-author.json").read_bytes())
    verified=json.loads((out/"helper-native-cold.json").read_bytes())
    current=Path(bpy.data.filepath)
    assert expected["candidate_out_sha256"]==verified["exact_cold_verified_candidate_sha256"]==sha(current)
    assert expected["candidate_bytes"]==verified["candidate_bytes"]==current.stat().st_size
    assert expected["lossless_pack"]["decoded_stream_byte_equality"] and bpy.app.version==(4,3,2)
    s=bpy.data.scenes["Fork / Portrait"];bpy.context.window.scene=s;L=bpy.context.view_layer
    old,cam=authored_setup(s,L)
    toy=s.objects[HELPER];skin=s.objects[SKIN];rig=s.objects[RIG]
    assert toy.hide_render and not toy.hide_viewport and toy.visible_camera and toy!=skin
    assert len([b for b in rig.pose.bones if b.custom_shape==toy])==11
    assert toy.parent.get("source_asset_sha256")=="4fa568674d48026db591533bd174a4aedf2792d30285f54015fe82fe54059f08"
    assert skin.data.shape_keys and not toy.data.shape_keys and len(toy.data.vertices)==42
    target=203 if mode=="young" else 1385
    s.frame_set(target); s.camera=cam; L.update()
    dg=bpy.context.evaluated_depsgraph_get()
    e=cam.evaluated_get(dg);vskin=skin.evaluated_get(dg);gizmo=toy.evaluated_get(dg)
    assert vskin.original==skin and len(vskin.data.vertices)==3893 and vskin.hide_render==(mode=="young") and gizmo.hide_render
    assert (e.matrix_world.to_quaternion()@Vector((0.,0.,1.))-old.matrix_world.to_quaternion()@Vector((0.,0.,1.))).length<2e-6
    root=list(world_to_camera_view(s,e,Vector((0.,0.,0.))))
    assert abs(root[0]-.5)<2e-6 and abs(root[1]-.08575)<2e-6
    r=s.render
    bird=None
    if mode=="adult":
        # Same camera and image aperture; only sample at authored full resolution and crop a padded ROI.
        r.resolution_percentage=100
        bird=bounds(s,e,vskin)
        assert .0<bird[0][0]<bird[1][0]<1 and .0<bird[0][1]<bird[1][1]<1 and .1<bird[0][2]<bird[1][2]<1000
        ww,hh=780,1688; pad=12
        x0=max(0,math.floor(bird[0][0]*ww)-pad);x1=min(ww,math.ceil(bird[1][0]*ww)+pad)
        y0=max(0,math.floor(bird[0][1]*hh)-pad);y1=min(hh,math.ceil(bird[1][1]*hh)+pad)
        assert 15<=x1-x0<=100 and 15<=y1-y0<=100
        r.use_border=True;r.use_crop_to_border=True
        r.border_min_x=(x0+.01)/ww;r.border_max_x=(x1+.01)/ww
        r.border_min_y=(y0+.01)/hh;r.border_max_y=(y1+.01)/hh
    else:
        assert abs(e.data.ortho_scale-9.101727485656738)<2e-6
        ww,hh=390,844;x0,y0,x1,y1=0,0,ww,hh
    assert not set(OBJECT_IDS.values()).intersection(o.pass_index for o in s.objects)
    toy.pass_index=OBJECT_IDS["helper"];skin.pass_index=OBJECT_IDS["skin"]
    for k in BARK:s.objects[k].pass_index=OBJECT_IDS["bark"]
    r.use_compositing=False;r.use_sequencer=False;r.use_persistent_data=False;r.use_stamp=False
    r.threads_mode="FIXED";r.threads=2
    r.image_settings.file_format="OPEN_EXR_MULTILAYER";r.image_settings.color_depth="32";r.image_settings.exr_codec="NONE"
    exr=out/(mode+".exr");assert not exr.exists();r.filepath=str(exr)
    s.cycles.device="CPU";s.cycles.use_denoising=False;s.cycles.samples=4;s.cycles.max_bounces=4
    s.cycles.use_animated_seed=False;s.cycles.seed=29
    L.use_pass_object_index=True;L.use_pass_z=True;L.pass_alpha_threshold=.5
    def pre(w):
        assert w.name==s.name and w.camera.name==COMPANION and w.frame_current==target
        assert w.objects[HELPER].hide_render and L.use_pass_object_index and L.use_pass_z
    bpy.app.handlers.render_pre.append(pre)
    m={"master_sha256":sha(current),"current_exact_camera":e.name,"native_default_unchanged_from_input":old.name,
        "view_layer":L.name,"sample":mode,"frame":target,"original_camera_axis_matches":True,"root_uv":root,
        "camera_ortho_scale":e.data.ortho_scale,"size_px":[ww,hh],"border_xyxy_bottom_left_px":[x0,y0,x1,y1],
        "projected_actual_skin_full_aperture_uvz":bird,"id":OBJECT_IDS,"helper_hide_render":gizmo.hide_render,
        "actual_skin_hide_render":vskin.hide_render,"bone_shape_refs":11,"no_file_saved_no_display_boost_no_material_edit":True}
    print("YOSHINO_FIXED_NATIVE_PREFLIGHT",json.dumps(m,sort_keys=True),flush=True)
    assert bpy.ops.render.render(write_still=True,layer=L.name)=={"FINISHED"}
    assert sha(current)==m["master_sha256"] and exr.is_file()
    m["exr_sha256"]=sha(exr)
    with (out/(mode+".json")).open("x") as f:json.dump(m,f,sort_keys=True,indent=2)
if __name__=="__main__":
    mode,folder=sys.argv[sys.argv.index("--")+1:];run(mode,Path(folder))
