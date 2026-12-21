"""Bounded original R11 frame-6 diagnostic. No download, save, export or render."""
from hashlib import file_digest
import json
from math import isfinite
import os
from pathlib import Path
import sys
import types

FRAME=6
SOURCE="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
BINARY="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
HELPERS={"maple_f_witness":"537ab5aa7c76a56e36428188e8482c3e0f70b9051ea1f310c9d9f33216cb772a",
         "maple_f_native":"875bbaf0eccc18ae346ce3bfa5f364fd0bebef61de44a0e3376855ba5845ebdf"}
STAGES=("opt_in","runtime","containment","input_preflight","helper_import",
        "open_original","opened_original_path","external_dependencies","main_scene",
        "main_view_layer","composite_scene","sequencer_strip","strip_source_mode","strip_scene","strip_camera",
        "cut_frame_mapping","composite_viewport","authored_gate_parity","viewport_context","viewport_mode",
        "source_bindings","depsgraph","wood_snapshot","root_intersections","f_camera_rays",
        "public_evidence","input_postflight")
WOOD="355b42d31d197a5ea818ad6a"
PARENT="2e31c1cfebe2b7ef5cd29819"
RINGS="502138b85731f36642f9d82de625f135216900451c78defc21bdc7d6f4a6a0ef"

def need(ok):
    if not ok: raise ValueError()

def digest(p):
    with p.open("rb") as f: return file_digest(f,"sha256").hexdigest()

def locked(p):
    return bool(os.statvfs(p).f_flag & os.ST_RDONLY)

def frame_record(mm,seat,view,topology,mode):
    a=seat["original_child_edges_through_parent_at_root"]
    b=seat["original_parent_edges_through_child_root"]
    hit=sum(x["accepted"] is True for x in view["viewport_first_hits"])
    clip=view["projection"]["inside_view"] is True
    need(type(a) is int and type(b) is int and 0<a<=368 and 0<b<=368)
    need(seat["strict_reciprocal_root_contact"] is True and type(mm) is float and isfinite(mm) and mm>0)
    need(1<=hit<=4 and clip and view["any_first_hit"] is True and topology==RINGS and mode=="VIEWPORT")
    return {"axis_mm":mm,"child_root_crossings":a,"parent_root_crossings":b,
            "first_hit_samples":hit,"fully_in_f_frustum":clip,"original_topology_sha256":RINGS}

def failure(stage,exc):
    kind=type(exc).__name__
    allowed={"ValueError","RuntimeError","TypeError","AttributeError","KeyError","IndexError",
             "ImportError","ModuleNotFoundError","OSError","FileNotFoundError","AssertionError","StopIteration"}
    return {"status":"HOLD","stage":stage if stage in STAGES else "unknown",
            "exception":kind if kind in allowed else "unclassified"}

def output(doc):
    body=json.dumps({"schema":"maple-r11-native-f006-diagnostic/2","frame":6,**doc},
                    allow_nan=False,separators=(",",":"),sort_keys=True)
    need(len(body.encode("ascii"))<=2048)
    print("MAPLE_F006_DIAGNOSTIC "+body,flush=True)

def self_test():
    seat={"original_child_edges_through_parent_at_root":2,
          "original_parent_edges_through_child_root":1,"strict_reciprocal_root_contact":True}
    view={"projection":{"inside_view":True},"viewport_first_hits":[{"accepted":True}],"any_first_hit":True}
    assert frame_record(4.0,seat,view,RINGS,"VIEWPORT")["axis_mm"]==4
    for args in ((float("nan"),seat,view,RINGS,"VIEWPORT"),
                 (4.0,{**seat,"original_parent_edges_through_child_root":0},view,RINGS,"VIEWPORT"),
                 (4.0,seat,{**view,"viewport_first_hits":[]},RINGS,"VIEWPORT"),
                 (4.0,seat,{**view,"projection":{"inside_view":False}},RINGS,"VIEWPORT"),
                 (4.0,seat,view,"fake","VIEWPORT"),(4.0,seat,view,RINGS,"RENDER")):
        try: frame_record(*args)
        except ValueError: pass
        else: raise AssertionError("bad evidence accepted")
    assert failure("unauthorized path",ValueError("private message"))=={
        "status":"HOLD","stage":"unknown","exception":"ValueError"}
    print("Offline output-contract checks only; no native pose evaluated")

def check_authored_context(bpy,p,F,mark):
    # Split the same left-to-right authored_context checks; no save, retry or fallback.
    mark("open_original")
    need(bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)=={"FINISHED"})
    mark("opened_original_path")
    need(Path(bpy.data.filepath).resolve()==p)
    mark("external_dependencies")
    need(not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False))
    mark("main_scene")
    scene=bpy.data.scenes["Maple | Between the Lobes"]
    mark("main_view_layer")
    layer=scene.view_layers["ViewLayer"]
    mark("composite_scene")
    life=bpy.data.scenes["Maple | One continuous life"]
    mark("sequencer_strip")
    q,=(x for x in life.sequence_editor.sequences if x.name=="SQ02 · Same seedling across the years")
    need(q.type=="SCENE")
    mark("strip_source_mode")
    need(q.scene_input=="CAMERA")
    mark("strip_scene")
    need(q.scene.name=="Maple | Between the Lobes" and q.scene==scene)
    mark("strip_camera")
    need(q.scene_camera.name==F and q.scene_camera==scene.camera)
    mark("cut_frame_mapping")
    need(q.frame_start==168 and q.frame_final_start==168 and q.frame_final_end==3288)
    mark("composite_viewport")
    r=life.render
    need((r.resolution_x,r.resolution_y,r.resolution_percentage,r.pixel_aspect_x,r.pixel_aspect_y)
         ==(960,720,100,1.,1.))
    return scene,layer


def native():
    p=None
    admitted=False
    stage="opt_in"
    def mark(label):
        nonlocal stage
        stage=label
    try:
        args=sys.argv[sys.argv.index("--")+1:]
        need(len(args)==2 and args[0]=="--review-approved-once")
        stage="runtime"
        import bpy
        need(tuple(bpy.app.version)==(4,3,2) and digest(Path(bpy.app.binary_path))==BINARY)
        need(not bpy.data.filepath)
        stage="containment"
        cg=Path("/sys/fs/cgroup")
        need((cg/"memory.max").read_text().strip()=="11811160064")
        need((cg/"memory.swap.max").read_text().strip()=="0")
        folder=Path(__file__).resolve().parent
        p=Path(args[1]).resolve(strict=True)
        need(locked(p) and locked(folder))
        stage="input_preflight"
        need(p.is_file() and p.stat().st_size==104056687 and digest(p)==SOURCE)
        admitted=True
        stage="helper_import"
        modules={}
        for name,want in HELPERS.items():
            b=(folder/(name+".py")).read_bytes()
            from hashlib import sha256
            need(sha256(b).hexdigest()==want)
            module=types.ModuleType(name)
            module.__file__=folder.as_posix()+"/"+name+".py"
            sys.modules[name]=module
            exec(compile(b,name+".py","exec"),module.__dict__)
            modules[name]=module
        v=modules["maple_f_native"]
        s,l=check_authored_context(bpy,p,v.F,mark)
        stage="authored_gate_parity"
        v.genuine_cut_camera()
        stage="source_bindings"
        v.source_bindings(s,l)
        stage="viewport_context"
        win=bpy.context.window
        need(win is not None)
        win.scene=s
        win.view_layer=l
        stage="depsgraph"
        s.frame_set(FRAME)
        g=bpy.context.evaluated_depsgraph_get()
        stage="viewport_mode"
        need(g.mode=="VIEWPORT")
        stage="wood_snapshot"
        a=v.capture_current_wood_and_camera(s,l,g,FRAME)
        a["child_world_matrix"]=v.np.asarray(l.objects["Wood "+WOOD].evaluated_get(g).matrix_world)
        c,parent=a[WOOD],a[PARENT]
        rings=v.ring_centres(c["world_m"],v.np.arange(192).reshape(12,16))
        mm=float(v.np.linalg.norm(v.np.diff(rings,axis=0),axis=1).sum()*1e3)
        stage="root_intersections"
        seat=v.wood_contact(c,parent)
        need(seat["strict_reciprocal_root_contact"] is True)
        stage="f_camera_rays"
        view=v.visible_wood(s,g,a,c)
        stage="public_evidence"
        ev=frame_record(mm,seat,view,c["source_topology_sha256"],g.mode)
        doc={"status":"PASS_WOOD_VIEWPORT_ONLY","source_sha256":SOURCE,
             "child":WOOD,"parent":PARENT,"display_frame":173,"evidence":ev}
    except Exception as err:
        doc=failure(stage,err)
    if admitted:
        try:
            need(locked(p) and digest(p)==SOURCE)
        except Exception as err:
            doc=failure("input_postflight",err)
    output(doc)
    if doc["status"]=="HOLD":
        raise SystemExit(17)

if __name__=="__main__":
    if sys.argv[1:]==["--self-test"]: self_test()
    else: native()
