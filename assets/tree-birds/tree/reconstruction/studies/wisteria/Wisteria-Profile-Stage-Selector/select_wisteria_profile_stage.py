
"""Resolve one exact independent Wisteria Profile stage from local published inputs.

No network, Blender, playback, asset writing, grade substitution, or interpolation.
"""
import argparse,hashlib,io,json,math,zipfile
from pathlib import Path

MANIFEST_SHA="c8cfed2c926b85ab75cf5e7cf251ca37c0fcf5e9c429689e60b4352c05869b05"

def require(b,m):
    if not b:raise ValueError(m)

def digest(b):return hashlib.sha256(b).hexdigest()
def read_exact(p,h,length=None,max_bytes=2**20):
    require(p is not None,"select the exact expected source file")
    s=p.stat()
    require(0<s.st_size<=max_bytes and (length is None or s.st_size==length),"source file length disagrees")
    b=p.read_bytes()
    require(len(b)==s.st_size and digest(b)==h,"source byte identity disagrees")
    return b
def module(p,h):
    b=read_exact(p,h,max_bytes=128*1024)
    ns=dict(__name__="pinned_wisteria_source_reader",__file__=str(p))
    exec(compile(b,str(p),"exec"),ns)
    return ns

def contain(raster,viewer):
    w,h=raster;x,y=viewer
    scale=min(x/w,y/h);du=w*scale;dv=h*scale
    return {"viewport_px":[x,y],"source_raster_px":[w,h],
            "content_rect_px_top_left": [(x-du)*.5,(y-dv)*.5,du,dv],"policy":"letterbox/pillarbox; no native crop or lens change"}

def as_author_camera(meta,shape,viewport):
    q=meta["camera"]
    require(q["inspection_camera"]==shape["camera"] and q["raster"]==shape["raster_px"] and
         len(q["world"])==len(q["projection"])==16 and all(math.isfinite(v) for v in q["world"]+q["projection"]),"authored camera witness differs")
    return {"kind":"exact_authored_native_inspection_camera","source_scene_camera_binding":q["owning_scene_camera"],
            "name":q["inspection_camera"],"world_row_major":q["world"],"projection_row_major":q["projection"],
            "original_inset_px_left_bottom_right_top":meta["margin_px"],"projection_layout":contain(q["raster"],viewport)}

def validate_f420_draw(path,contract,meta):
    raw=read_exact(path,contract["draw_zip_sha256"],8730553,max_bytes=16*2**20)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        d=json.loads(z.read("profile.json")); batches=d["batches"]
        require(d["source_zip_sha256"]==contract["native_zip_sha256"] and d["frame"]==contract["frame"] and
                d["authored_camera"]==meta["camera"] and d["default_grade"] is None and len(batches)==30,"draw input stage/camera mismatch")
        expected={"profile.json"};T=V=0
        for r in (d["actor_matrix_palette"],d["actors_ndjson"],*(b[k] for b in batches for k in
                    ("vertices","indices","source_triangle_deltas","uv_vertices"))):
            n=r["path"];require(n not in expected and ".." not in n and not n.startswith("/"),"draw package exposure")
            value=z.read(n);expected.add(n)
            require(len(value)==r["bytes"] and digest(value)==r["sha256"],"draw member differs")
        require(set(z.namelist())==expected and z.testzip() is None and d["actor_matrix_palette"]["bytes"]==477*64,"draw ZIP member closure")
        for b in batches:
            T+=b["triangle_count"]; V+=b["vertex_count"]
            require(b["vertices"]["bytes"]==28*b["vertex_count"] and b["indices"]["bytes"]==12*b["triangle_count"],"draw stream dimensions")
        require(T==521724 and V==311269,"draw capture counts")
        return {"kind":"verified_f420_indexed_role_batch_input","sha256":contract["draw_zip_sha256"],
                "source_to_clip_f32_row_major":d["source_world_to_clip_f32"],"asset_manifest_member":"profile.json",
                "batch_count":len(batches),"triangles":T,"packed_render_vertices":V,"placement_count":477,
                "note":"Original viewport role colors only; no renderer or device benchmark."}

def select(manifest,stage,viewport,grade=False,f217_glb=None,f217_handoff=None,
           f420_zip=None,f420_release=None,f420_draw=None,f832_release=None):
    require(len(viewport)==2 and all(type(u) is int and 0<u<=8192 for u in viewport),"viewport needs positive integer page dimensions")
    records=json.loads(read_exact(manifest,MANIFEST_SHA,max_bytes=32*1024))
    stages={r["id"]:r for r in records["stages"]}
    require(len(stages)==3 and stage in stages,"select one known independent Wisteria stage")
    q=stages[stage]; root=manifest.resolve().parent.parent
    require(not grade or stage=="nursery-f217","authored grade opt-in is unique to nursery f217")
    require(f420_draw is None or stage=="cedar-training-f420","f420 draw input cannot be merged into another stage")
    if stage=="nursery-f217":
        base=f217_handoff or root/q["handoff"]
        decoder=module(base/"resolve_f217_profile.py",q["resolver_sha256"])
        handoff=base/"wisteria-f217-profile.json"
        read_exact(handoff,q["handoff_manifest_sha256"],max_bytes=32768)
        r=decoder["resolve"](handoff,f217_glb or root/q["asset"],grade,*viewport)
        require(r["asset_sha256"]==q["asset_sha256"] and r["original_actor_count"]==8,"nursery original identity differs")
        return {"stage":stage,"source_frame":217,"optics":r["camera"],"asset_selection":r,
                "ready_input":"exact existing nursery GLB","ground":"separately authored option" if grade else "none",
                "native_pose_interpolation":False,"app_or_visual_verification":False}
    require(f420_zip is not None,"provide the exact local published f420 ZIP rejoin via --f420-zip")
    if stage=="cedar-training-f420":
        base=f420_release or root/q["release"]
        resolver=module(base/"rejoin_f420_capture.py",q["resolver_sha256"])
        raw=read_exact(f420_zip,q["native_zip_sha256"],11933091,max_bytes=16*2**20)
        evidence=resolver["verify_archive"](raw)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:meta=json.loads(z.read("stage.json"))
        require(evidence["unique_source_placements"]==477 and evidence["inspection_camera"]==q["camera"],"wrong original early training scope")
        draw=validate_f420_draw(f420_draw,q,meta) if f420_draw is not None else {
            "kind":"native_geometry_source_available",
            "optional_recipe":q["draw_source"]+"/generate_f420_profile_draw_pack.py",
            "expected_draw_sha256":q["draw_zip_sha256"]}
        return {"stage":stage,"source_frame":420,"optics":as_author_camera(meta,q,viewport),"native_source":evidence,
                "renderer_input":draw,"ground":"no exported ground; studio sweep ray witness only",
                "clearance":"archived same-stage arm4/batten4 open section gap only, not a fit/load claim",
                "native_pose_interpolation":False,"app_or_visual_verification":False}
    base=f832_release or root/q["release"]
    resolver=module(base/"resolve_f832_components.py",q["resolver_sha256"])
    read_exact(base/"components.json",q["component_manifest_sha256"],max_bytes=16*2**20)
    pred=resolver["Predecessor"](f420_zip)
    try:
        evidence=resolver["full_audit"](base,pred)
        meta,actors=resolver["top_metadata"](base)
    finally:pred.close()
    require(len(actors)==evidence["placements"]==1733 and evidence["packed_sha256"]==q["component_pool_sha256"] and
         evidence["ordered_logical_sha256"]==q["resolved_logical_sha256"] and
         evidence["exact_f420_zip_sha256"]==q["requires_f420_native_zip_sha256"],"wrong original mature geometry closure")
    return {"stage":stage,"source_frame":832,"optics":as_author_camera(meta,q,viewport),"native_source":evidence,
            "renderer_input":{"kind":"exact_native_components_verified","packed_renderer_input":"not supplied by published selector"},
            "ground":"no exported ground; studio sweep ray witness only","clearance":"camera inset only; no physical clearance/seat claim",
            "native_pose_interpolation":False,"app_or_visual_verification":False}

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("stage",choices=("nursery-f217","cedar-training-f420","mature-green-f832"),nargs="?",default="nursery-f217")
    a.add_argument("--manifest",type=Path,default=Path(__file__).with_name("wisteria-profile-stages.json"))
    a.add_argument("--viewport",type=int,nargs=2,default=(390,640),metavar=("WIDTH","HEIGHT"))
    a.add_argument("--authored-grade",action="store_true",help="Explicit optional new art for f217 only")
    for opt in ("f217-glb","f217-handoff","f420-zip","f420-release","f420-draw","f832-release"):a.add_argument("--"+opt,type=Path)
    n=a.parse_args()
    print(json.dumps(select(n.manifest,n.stage,n.viewport,n.authored_grade,n.f217_glb,n.f217_handoff,
                            n.f420_zip,n.f420_release,n.f420_draw,n.f832_release),ensure_ascii=False,allow_nan=False,sort_keys=True,indent=2))
