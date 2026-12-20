"""R11 visit witness worker. One previously unrendered native pose per fresh Blender process."""
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
CANDIDATE="253dfc6b8a23b028e7797f7b75817da4963f3c69638c9a668d177a434aafe28c"
PRIOR="86e7be390620f20c48e87b5daa044ee6887f67235badc1a417ad996730ba2d47"
BINARY_COMMIT="132e22928a3ee7e3981af66b7e35f8f9a3cb076b"
GEOMETRY_COMMIT="e57d031bb0f9ae983a943bd1ace10121c323a6db"
PUBLISHED=(714,726,736,737,751,759)
FRAMES=range(708,763)
ORIGINAL_WORKER_SHA="b1c56d5afb1b75dee75ef2f337243dec50b9ec4b79b620216a1d36cc4de48f70"
W,H=576,324
CUT=737
DEPTH=2.2
ROOT_NAME="Fujidana · Mejiro · native perch frame"
BRANCH="A · arm2.side0"
SCENE="Ochiba • Japanese wisteria"
TWIG_FRAMES=(720,749)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def put(path, v):
    with path.open("x",encoding="utf-8") as f:
        json.dump(v,f,ensure_ascii=False,indent=2,allow_nan=False)
        f.write("\n")


def sample(v,c):
    return [v[len(v)*i//c] for i in range(c)] if len(v)>c else v


def coords(o,dg):
    e=o.evaluated_get(dg)
    assert not e.hide_render and not e.hide_viewport,o.name
    m=e.to_mesh()
    try:
        a=[e.matrix_world@p.co for p in m.vertices]
        assert a and all(math.isfinite(k) for p in a for k in p),o.name
        return a
    finally:
        e.to_mesh_clear()


def votes(s, dg, points, fixed, eligible):
    axis=Vector(fixed["axis"]); aim=Vector(fixed["aim"])
    num=0; blockers={}
    for p in points:
        length=DEPTH+(aim-p).dot(axis)
        assert length>.008
        h,_,_,_,o,_=s.ray_cast(dg,p+axis*length,-axis,distance=length+.003)
        if h and o.original.name in eligible:
            num+=1
        elif h:
            name=o.original.name
            blockers[name]=blockers.get(name,0)+1
    return [num,len(points)],blockers


def light_sig(s,dg):
    return [{"object":o.name,"data":o.data.name,"kind":o.data.type,"energy":o.data.energy,
             "color":list(o.data.color),"native_transform":[list(r) for r in o.evaluated_get(dg).matrix_world],
             "hidden":o.hide_render} for o in sorted(s.objects,key=lambda p:p.name) if o.type=="LIGHT"]


def cgroup(name):
    p=Path("/sys/fs/cgroup")/name
    return p.read_text().strip() if p.exists() else None


def main():
    work, geo_arg, prior_arg, f_arg, stage=sys.argv[sys.argv.index("--")+1:]
    f=int(f_arg)
    out=Path(work).resolve(strict=True)
    geo=Path(geo_arg).resolve(strict=True); prior=Path(prior_arg).resolve(strict=True)
    assert bpy.app.version==(4,3,2)
    source=Path(bpy.data.filepath).resolve(strict=True)
    assert source.stat().st_size==104719949 and sha(source)==MASTER
    assert sha(geo)==CANDIDATE and sha(prior)==PRIOR
    freeze=json.loads(geo.read_bytes())
    assert freeze["source_commit"]==BINARY_COMMIT and freeze["source_sha256"]==MASTER
    assert freeze["passed_full_existing_geometry_gates"] and all(freeze["geometry_gate"].values())
    assert freeze["tested_earlier_cut_at_native_frame"]==CUT and freeze["cut_while_planted"]
    assert len(freeze["per_frame"])==55
    assert freeze["minimum_conservative_margin"]>=.087
    assert freeze["fixed_cameras"]==json.loads(prior.read_bytes())["fixed_cameras"]
    assert freeze["initial_two_view_receipt_sha256"]==PRIOR
    assert stage=="native-visit" and f in FRAMES and f not in PUBLISHED, "the six published signed images are reused, not rendered again"
    assert cgroup("memory.max")=="11811160064" and cgroup("memory.swap.max")=="0"
    started=time.monotonic_ns()
    tag="A" if f<CUT else "B"
    fixed=freeze["fixed_cameras"][tag]
    expected=freeze["per_frame"][str(f)]
    assert expected["shot"]==tag
    scene=bpy.data.scenes[SCENE]
    bpy.context.window.scene=scene
    assert scene.render.engine=="CYCLES" and not scene.use_nodes, "unexpected authored renderer/compositor"
    assert scene.render.fps/scene.render.fps_base==30
    assert all(o.name in scene.objects for o in (scene.objects[ROOT_NAME],scene.objects[BRANCH]))
    root=scene.objects[ROOT_NAME]; branch=scene.objects[BRANCH]
    assert root.parent==branch
    pieces=sorted((o for o in root.children_recursive if o.type in {"MESH","CURVE"}),key=lambda a:a.name)
    assert len(pieces)==8
    names={o.name for o in pieces}
    original_camera=scene.camera.name
    scene.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    h=root.evaluated_get(dg)
    assert not h.hide_render and not h.hide_viewport
    seat=h.matrix_world.translation.copy()
    vertices={o.name:coords(o,dg) for o in pieces}
    sky=scene.world
    assert sky is not None
    lights=light_sig(scene,dg)
    assert len(lights)==4
    cam_data=bpy.data.cameras.new("R11 no-save pinned view "+tag)
    cam_data.type="ORTHO"
    cam_data.clip_start=.008;cam_data.clip_end=150
    cam=bpy.data.objects.new(cam_data.name,cam_data)
    scene.collection.objects.link(cam)
    cam.location=fixed["location"];cam.rotation_euler=fixed["euler"]
    cam_data.ortho_scale=fixed["ortho_width_m"]
    scene.camera=cam
    bpy.context.view_layer.update()
    r=scene.render
    r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.use_border=False;r.use_crop_to_border=False
    uv=world_to_camera_view(scene,cam,seat)
    seat_xy=[uv.x,1-uv.y]
    assert max(abs(x-y) for x,y in zip(seat_xy,expected["root_xy_top_origin"]))<.0003
    world_points=[v for group in vertices.values() for v in group]
    pp=[world_to_camera_view(scene,cam,x) for x in world_points]
    assert all(min(x.x,1-x.x,x.y,1-x.y)>=.087 and .008<x.z<150 for x in pp)
    dg=bpy.context.evaluated_depsgraph_get()
    body=[v for n,vs in vertices.items() if any(piece in n for piece in ("breast to crown","beak","orbital")) for v in vs]
    body_res,body_block=votes(scene,dg,sample(body,12),fixed,names)
    bird_res,bird_block=votes(scene,dg,sample(world_points,24),fixed,names)
    # In-between frames truthfully retain any natural occlusion. This is
    # not a relaxation of the six sampled-witness image gate; those six are
    # repinned and independently checked in the visit assembler.
    assert body_res[1]==12 and bird_res[1]==24
    twig_res=None
    if f in TWIG_FRAMES:
        wood=sorted((v for v in coords(branch,dg) if (v-seat).length<.07),key=lambda v:(v-seat).length)
        assert wood,(f,"missing native bark near seat")
        twig_res,_=votes(scene,dg,sample(wood,12),fixed,{BRANCH})
    print("WISTERIA_R11_FRAME_PREFLIGHT",json.dumps({"frame":f,"shot":tag,"bird":bird_res,"body":body_res,
          "twig":twig_res,"seat":seat_xy,"cap":cgroup("memory.max")},sort_keys=True),flush=True)
    layer=bpy.context.view_layer
    for v in scene.view_layers:
        v.use=v==layer
    frame=out/f"{f:04}"
    frame.mkdir()
    r.use_compositing=True;r.use_sequencer=False;r.use_stamp=False;r.use_persistent_data=False
    r.threads_mode="FIXED";r.threads=2
    r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8"
    cy=scene.cycles
    cy.device="CPU";cy.samples=12;cy.use_denoising=False;cy.seed=29;cy.use_animated_seed=False
    # Preserve author bounce settings, light objects, world and materials.
    scene.use_nodes=True
    tree=scene.node_tree
    tree.nodes.clear()
    layer.use_pass_object_index=True
    src=tree.nodes.new("CompositorNodeRLayers")
    src.scene=scene;src.layer=layer.name
    comp=tree.nodes.new("CompositorNodeComposite")
    tree.links.new(src.outputs["Image"],comp.inputs["Image"])
    for o in scene.objects:
        assert o.pass_index not in (903,904), (o.name,"object-index collision would invalidate masks")
    for o in pieces:
        o.pass_index=903
    branch.pass_index=904
    for name,index in (("bird",903),("twig",904)):
        mask=tree.nodes.new("CompositorNodeIDMask")
        mask.index=index
        tree.links.new(src.outputs["IndexOB"],mask.inputs[0])
        dst=tree.nodes.new("CompositorNodeOutputFile")
        dst.base_path=str(frame)
        dst.format.file_format="PNG";dst.format.color_mode="BW";dst.format.color_depth="8"
        dst.file_slots[0].path=name+"-mask-"
        tree.links.new(mask.outputs[0],dst.inputs[0])
    r.filepath=str(frame/"native.png")
    assert bpy.ops.render.render(write_still=True,layer=layer.name)=={"FINISHED"}
    files=("native.png",f"bird-mask-{f:04}.png",f"twig-mask-{f:04}.png")
    assert all((frame/k).stat().st_size>100 for k in files)
    assert scene.camera==cam and scene.world==sky and light_sig(scene,bpy.context.evaluated_depsgraph_get())==lights
    assert sha(source)==MASTER
    proof={"native_frame":f,"shot":tag,"accepted_cut":CUT,"native_fps":30,
           "source_sha256":MASTER,"source_commit":BINARY_COMMIT,"geometry_sha256":CANDIDATE,"geometry_commit":GEOMETRY_COMMIT,
           "coordinates_px":[W,H],"mount_xy_from_top":seat_xy,"body_rays":body_res,
           "bird_surface_rays":bird_res,"twig_rays_when_seated":twig_res,
           "body_occluders":body_block,"bird_occluders":bird_block,"fixed_camera":fixed,
           "original_camera_name_before_in_memory_override":original_camera,
           "original_lights_preserved":lights,"original_world_preserved":sky.name,
           "renderer":"Cycles CPU native straight color-managed Render Layers + true object-index masks",
           "samples":12,"denoised":False,"master_saved":False,"geometry_changed":False,
           "origin":"fresh_exact_r10_native_render","approved_single_frame_worker_reference_sha256":ORIGINAL_WORKER_SHA,
           "native_worker_monotonic_ms":(time.monotonic_ns()-started)//1_000_000,
           "process_peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
           "cgroup_peak_bytes":cgroup("memory.peak"),"cgroup_limit_bytes":cgroup("memory.max"),
           "files_sha256":{k:sha(frame/k) for k in files}}
    put(frame/"native-frame.json",proof)
    print("WISTERIA_R11_VISIT_FRAME_DONE",f,proof["process_peak_rss_kib"],proof["cgroup_peak_bytes"],flush=True)


if __name__=="__main__":
    main()
