"""Two original Wisteria poses; no authoring/saving. Render each in a fresh process."""
from pathlib import Path
import hashlib,json,math,resource,sys,time
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SCENE="Ochiba • Japanese wisteria"
CAMERA="Fujidana · matched front"
W,H=390,640
ROLES={
    "stake": (911,("Fujidana · first split stake",)),
    "left": (912,("Fujidana · cedar upright 1.1",)),
    "right": (913,("Fujidana · cedar upright 2.1",)),
    "upper": (914,("Fujidana · long mortised header 1","Fujidana · long mortised header 2")),
    "stem": (915,("A · stem",)),
    "collar": (916,("A · root0","A · root1","A · root2")),
}
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def sig(e):
    return [e.name,e.data.name,[list(x) for x in e.matrix_world],e.data.type,e.data.sensor_fit,
            e.data.ortho_scale,e.data.shift_x,e.data.shift_y,e.data.clip_start,e.data.clip_end]
def app(e):
    return [e.name,e.data.name,e.data.type,e.data.energy,list(e.data.color),
            [list(x) for x in e.matrix_world],bool(e.hide_render)]
def verify_cam(e):
    expect=Vector((-.25,-10.5,3.12))
    look=(Vector((-.79,.11,2.43))-expect).normalized()
    forward=(e.matrix_world.to_3x3() @ Vector((0,0,-1))).normalized()
    assert e.name==CAMERA and e.data.type=="ORTHO" and e.data.sensor_fit=="AUTO"
    assert abs(e.data.ortho_scale-6.52)<.0001 and abs(e.data.shift_x)+abs(e.data.shift_y)<.0001
    assert abs(e.data.clip_end-80)<.001 and abs(e.data.clip_start-.1)<.001
    assert (e.matrix_world.translation-expect).length<.00005 and (forward-look).length<.00005
def world_box(scene,cam,e):
    m=e.to_mesh()
    try:
        xyz=[world_to_camera_view(scene,cam,e.matrix_world @ v.co) for v in m.vertices]
        if not xyz:return None
        assert all(math.isfinite(k) for z in xyz for k in z)
        return [min(z.x for z in xyz)*W,(1-max(z.y for z in xyz))*H,
                max(z.x for z in xyz)*W,(1-min(z.y for z in xyz))*H,
                min(z.z for z in xyz),max(z.z for z in xyz),len(xyz)]
    finally:e.to_mesh_clear()
def group_states(s,dg,c,objects):
    graph={o.original.name for o in dg.objects}
    out={}
    for role,os in objects.items():
        out[role]={}
        for o in os:
            e=o.evaluated_get(dg)
            visible=bool(o.name in graph and not e.hide_viewport and not e.hide_render and
                         o.visible_get(view_layer=bpy.context.view_layer))
            out[role][o.name]={"in_graph":o.name in graph,"hide_viewport":bool(e.hide_viewport),
                               "hide_render":bool(e.hide_render),"native_visible_flags":visible,
                               "projection_box_px_top_origin":world_box(s,c,e) if visible else None}
    return out
def main():
    work,frame_arg=sys.argv[sys.argv.index("--")+1:];f=int(frame_arg)
    assert f in (319,320)
    source=Path(bpy.data.filepath).resolve(strict=True)
    assert source.stat().st_size==104719949 and sha(source)==MASTER and bpy.app.version==(4,3,2)
    cg=Path("/sys/fs/cgroup")
    assert (cg/"memory.max").read_text().strip()=="11811160064"
    assert (cg/"memory.swap.max").read_text().strip()=="0"
    start=time.monotonic_ns()
    base=Path(work); out=base/f"f{f}";out.mkdir()
    s=bpy.data.scenes[SCENE]; bpy.context.window.scene=s
    assert s.render.fps==30 and s.render.fps_base==1 and s.frame_start==1
    assert s.render.engine=="CYCLES" and not s.use_nodes and s.world is not None
    cam=s.objects[CAMERA];use={k:[s.objects[n] for n in vv] for k,(_,vv) in ROLES.items()}
    loops=[s.objects[f"Fujidana · loose young loop {i}"] for i in (1,2,3)]
    assert len({o.name for group in use.values() for o in group})==sum(map(len,use.values()))
    s.frame_set(f); assert s.frame_current==f and s.frame_subframe==0
    author_binding=s.camera.name
    s.camera=cam
    r=s.render
    r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
    r.pixel_aspect_x=1;r.pixel_aspect_y=1;r.use_border=False;r.use_crop_to_border=False
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ce=cam.evaluated_get(dg)
    verify_cam(cam);verify_cam(ce)
    cams={"raw":sig(cam),"evaluated":sig(ce)}
    assert cams["raw"]==cams["evaluated"],cams
    def doublehide(o):
        e=o.evaluated_get(dg); assert e.hide_render==e.hide_viewport,o.name
        return bool(e.hide_render)
    stage={"stake":not doublehide(use["stake"][0]),"three_young_loops":[not doublehide(o) for o in loops],
           "front_posts":[not doublehide(use[k][0]) for k in ("left","right")],
           "native_headers":[not doublehide(o) for o in use["upper"]]}
    expected={"stake":f==319,"three_young_loops":[f==319]*3,
              "front_posts":[f==320]*2,"native_headers":[f==320]*2}
    assert stage==expected,(f,stage)
    world=s.world
    lights=[app(o.evaluated_get(dg)) for o in sorted(s.objects,key=lambda o:o.name) if o.type=="LIGHT"]
    assert len(lights)==4
    states=group_states(s,dg,ce,use)  # optical classification comes AFTER both native photos.
    print("WISTERIA_TRAINING_PREFLIGHT",f,stage,flush=True)
    layer=bpy.context.view_layer
    for v in s.view_layers:v.use=v==layer
    r.use_persistent_data=False;r.use_compositing=True;r.use_sequencer=False;r.use_stamp=False
    r.threads_mode="FIXED";r.threads=2
    r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8"
    cy=s.cycles;cy.device="CPU";cy.samples=12;cy.use_denoising=False;cy.seed=29;cy.use_animated_seed=False
    ids={k:i for k,(i,_) in ROLES.items()}
    assert not any(o.pass_index in ids.values() for o in s.objects)
    for role,os in use.items():
        for o in os:o.pass_index=ids[role]
    layer.use_pass_object_index=True;s.use_nodes=True
    tree=s.node_tree;tree.nodes.clear()
    rea=tree.nodes.new("CompositorNodeRLayers");rea.scene=s;rea.layer=layer.name
    comp=tree.nodes.new("CompositorNodeComposite");tree.links.new(rea.outputs["Image"],comp.inputs["Image"])
    for role,i in ids.items():
        m=tree.nodes.new("CompositorNodeIDMask");m.index=i;tree.links.new(rea.outputs["IndexOB"],m.inputs[0])
        dst=tree.nodes.new("CompositorNodeOutputFile");dst.base_path=str(out);dst.file_slots[0].path=role+"-ID-"
        dst.format.file_format="PNG";dst.format.color_mode="BW";dst.format.color_depth="8"
        tree.links.new(m.outputs[0],dst.inputs[0])
    beauty=out/"native.png";r.filepath=str(beauty)
    assert bpy.ops.render.render(write_still=True,layer=layer.name)=={"FINISHED"}
    dg=bpy.context.evaluated_depsgraph_get()
    assert sha(source)==MASTER and s.world==world and s.camera==cam and cams["evaluated"]==sig(cam.evaluated_get(dg))
    assert lights==[app(o.evaluated_get(dg)) for o in sorted(s.objects,key=lambda o:o.name) if o.type=="LIGHT"]
    files=[beauty]+[out/f"{k}-ID-{f:04}.png" for k in ids]
    assert set(out.iterdir())==set(files) and all(p.stat().st_size>100 for p in files)
    row={"native_frame":f,"fps":[30,1],"offset_from_native_start_seconds_fraction":f"{f-1}/30",
         "source_sha256":MASTER,"scene":SCENE,"author_camera_binding_before_existing_camera_selection":author_binding,
         "actual_camera":cams,"dimensions":[W,H],"samples":12,"native_support_stage":stage,
         "native_original_world":world.name,"native_original_lights":lights,"graph_states":states,
         "true_id_assignment":{k:[n,*ns] for k,(n,ns) in ROLES.items()},"geometry_master_or_camera_changed":False,
         "renderer":"Cycles CPU straight original color-managed pass + native object indices",
         "worker_ms_after_load":(time.monotonic_ns()-start)//1000000,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
         "cgroup_peak_bytes":int((cg/"memory.peak").read_text().strip()),"files":{p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in files}}
    (out/"native-frame.json").write_text(json.dumps(row,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print("WISTERIA_TRAINING_AUTHENTIC_FRAME",f,sha(beauty),flush=True)
if __name__=="__main__":main()
