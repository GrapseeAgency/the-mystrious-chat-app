"""One-frame f726 native worker. No public CLI launch: requires supervisor sentry.

The launcher applies Landlock and seccomp before exec. This module remains
source-only until a separately authorized root reviewer supplies an exact permit.
"""
import hashlib
import json
import os
from pathlib import Path
import resource
import sys
import time

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BIN="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
WALK="df4986d8cbe086c2b7d142c33235ad080e69e27166e4479de21864ab2b116e56"
STREAM="14c45ada1fbb4b4d408fc27283ef01677c3022e960c876a328cbf6ced8cc34c0"
SCENE="Ochiba • Japanese wisteria"
MASTER_BYTES=104719949

def need(ok,why):
    if not ok:raise RuntimeError(why)

def exact(p,size,hexdigest):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size==size,"Exact native input unavailable")
    before=p.stat()
    with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    after=p.stat()
    need(h==hexdigest and key(before)==key(after),"Native input changed or incorrect")
    return key(after)

def key(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def module(p,hexdigest,limit):
    need(p.is_file() and not p.is_symlink(),"Missing exact source module")
    with p.open("rb") as f:b=f.read(limit+1)
    need(0<len(b)<=limit and hashlib.sha256(b).hexdigest()==hexdigest,"Unchecked source module")
    n={"__name__":"f726_verified_"+p.stem,"__file__":str(p)}
    exec(compile(b,str(p),"exec"),n)
    return n

def phase(n,**kw):
    print(json.dumps({"phase":n,**kw},ensure_ascii=False,allow_nan=False,sort_keys=True),flush=True)

def main():
    need(os.environ.get("F726_NATIVE_SUPERVISOR")=="f726-wisteria-v2-armed","f726 native worker is not armed")
    need("--" in sys.argv and len(sys.argv[sys.argv.index("--")+1:])==2,"Missing exact supervisor config")
    permit,deadline=sys.argv[sys.argv.index("--")+1:];deadline=float(deadline)
    pr=Path(permit)
    need(pr.is_file() and not pr.is_symlink() and pr.stat().st_size<=8192,"Missing exact review grant")
    raw=pr.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==os.environ.get("F726_PERMIT_SHA256"),"Review permit changed")
    c=json.loads(raw)
    need(c["frame"]==726 and c["scope"]=="one-wisteria-r10-f726-native-evaluated-capture-v2"
         and 0<deadline-time.monotonic()<=210 and resource.getrlimit(resource.RLIMIT_AS)==(7*2**30,7*2**30),
         "Wrong or unbounded one-frame native authorization")
    status={x.split(":",1)[0]:x.split(":",1)[1].strip() for x in Path("/proc/self/status").read_text().splitlines() if ":" in x}
    need(status.get("NoNewPrivs")=="1" and status.get("Seccomp")=="2","Missing inherited native offline policy")
    master=Path(c["master"]);out=Path(c["output"])
    m=exact(master,MASTER_BYTES,MASTER)
    base=Path(__file__).resolve().parent
    walk=module(base.parent/"v2-admission/walk_f726_original_scene_v2.py",WALK,48*1024)
    stream=module(base/"f726_component_stream.py",STREAM,48*1024)
    args=dict(role_path=c["roles"],seed_path=c["seeds"],camera=c["camera"],hide=c["hide"],
              fibre_folder=c["fibre_folder"],preflight=str(base.parent/"v2-admission/admit_f726_whole_bloom_v2.py"))
    pre,bloom,support,_,seeds=walk["verify_inputs"](**args)
    phase("f726_immutable_inputs",stored_floral_rows=len(bloom),original_supports=len(support))
    import bpy
    need(bpy.app.background and bpy.app.version==(4,3,2) and not bpy.data.filepath
         and not bpy.context.preferences.filepaths.use_scripts_auto_execute and
         Path(bpy.app.binary_path)==Path(c["runtime"]), "Not the signed offline factory runtime")
    exact(Path(bpy.app.binary_path),Path(bpy.app.binary_path).stat().st_size,BIN)
    need(time.monotonic()<deadline-31,"Missing original load/eval budget")
    phase("f726_original_load_begin")
    need(bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=True,use_scripts=False)=={"FINISHED"}
         and Path(bpy.data.filepath)==master and not bpy.context.preferences.filepaths.use_scripts_auto_execute,
         "Original signed load/autoexec gate")
    s=bpy.data.scenes.get(SCENE); need(s is not None and bpy.context.window is not None,"No original full scene")
    bpy.context.window.scene=s
    need((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base,s.unit_settings.scale_length)==(1,1092,30,1.,1.)
         and s.render.resolution_percentage==100, "Incorrect original lifecycle/raster scale")
    phase("f726_original_frame_eval_begin")
    s.frame_set(726,subframe=0.0)
    dg=bpy.context.evaluated_depsgraph_get();layer=bpy.context.view_layer
    phase("f726_original_frame_eval_ready")
    cutoff=min(deadline-30,time.monotonic()+170)
    need(time.monotonic()<cutoff,"Native author frame used remaining admission budget")
    def native_rows(until):
        return walk["rows"](scene=s,layer=layer,dg=dg,flower=bloom,support=support,seeds=seeds,
                           fibre_folder=c["fibre_folder"],deadline_monotonic=until,phase=phase)
    witness=stream["Witness"]()
    a=pre["admit"](bp=bpy,scene=s,layer=layer,dg=dg,bound_rows=stream["observe"](native_rows(cutoff),witness),
                    master=master,roles=c["roles"],camera=c["camera"],hide=c["hide"],deadline_monotonic=cutoff,phase=phase)
    camera=pre["read_pinned"](c["camera"],pre["CAMERA"],1457)
    identity=dict(source_sha256=MASTER,scene=SCENE,mode="VIEWPORT",
                  stage="Bloom / Noda canopy",coordinates="source Z-up metres; column-vector positions & row-major matrices",
                  camera=dict(owning_scene_camera=camera["original_camera"],inspection_camera=camera["original_camera"],
                              world=camera["matching_evaluated_f832_world_reference"],
                              projection=camera["matching_evaluated_f832_projection_reference"],raster=camera["stored_raster"]),
                  source_roster_sha256=walk["ROLE"],source_hide_sha256=walk["HIDE"],source_camera_sha256=walk["CAMERA_PIN"],
                  authored_fibre_source_sha256=walk["FIBRE"],original_carrier_proof_sha256=walk["CARRIER"],
                  archive_scope="Exact original Profile studio context; sweep intentionally ray-only, never a soil mesh.")
    phase("f726_typed_stream_begin",rows=a["rows"],lower_bound_bytes=a["typed_payload_lower_bound_bytes"])
    partial,receipt=stream["write_partial"](out,native_rows(deadline),a,witness,identity,deadline,phase)
    try:
        need(key(master.stat())==m and s.frame_current==726 and s.frame_subframe==0. and
             Path(bpy.data.filepath)==master and time.monotonic()<deadline,"Original changed or source clock exhausted")
        need(exact(master,MASTER_BYTES,MASTER)==m,"Original failed final exact source readback")
        with partial.open("rb") as fp:dgst=hashlib.file_digest(fp,"sha256").hexdigest()
        need(time.monotonic()<deadline,"Native archive final clock cap")
        phase("f726_archive_candidate",archive_sha256=dgst,identity=identity,**receipt)
        # Never final-promote inside Blender. Parent independently audits same bytes.
    except BaseException:
        partial.unlink(missing_ok=True)
        raise

if __name__=="__main__":
    main()

