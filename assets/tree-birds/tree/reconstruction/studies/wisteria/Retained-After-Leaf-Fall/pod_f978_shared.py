"""Exact f978 detached geometry helpers. Signed runtime only, no original Blender load."""
from pathlib import Path
import bpy,hashlib,json,struct
from array import array

SIG="fcd6b6250cddafe7d6a1a891f9b894b1d3be0a3eaf87db6c9bf69d979dbf5480"
SIGNED="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
HOST="A · arm0.side0.shoot0"; T1="A · arm0.side0"; T2="A · arm0"
POD=HOST+"__n2__pod__9"
EXPECTED_COUNTS=(232,131,466,19,10)
IMAGE=(560,690)

def require(c,s):
    if not c:raise RuntimeError(s)

def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def geometry_hash(v,f):
    h=hashlib.sha256()
    for q in v:h.update(struct.pack("<3f",*q))
    for q in f:h.update(struct.pack(f"<{1+len(q)}I",len(q),*q))
    return h.hexdigest()

def input_doc(path):
    require(bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==SIGNED,"wrong signed detached runtime")
    require(path.is_file() and path.stat().st_size==1333197 and sha(path)==SIG,"wrong exact adaptive f978 detached input")
    d=json.loads(path.read_bytes())
    require(d["schema"]=="anuxeve.wisteria.r20.retained-pod.exact-f978.v1" and d["original_master"]==MASTER
              and d["original_frame"]==978 and d["source_host"]==HOST and d["source_pod"]==POD and
              len(d["exact_absent_local_leaves"])==7 and len(d["real_proximal_pod_contact_pairs"])==70,"wrong f978 provenance")
    require(len(d["scope_exact_selected_meshes"])==7 and sum(len(x["xyz"]) for x in d["scope_exact_selected_meshes"])==9398,
            "changed selected context")
    return d

def selected(doc):
    best=[v for v in doc["scouted_detached_view_not_full_scene_or_beauty"] if v["qualified"] and v["mode"]=="extra_wood_context"
          and v["side"]==0 and v["yaw_from_real_broadside_deg"]==-18 and v["view_elevation_deg"]==-11]
    require(len(best)==1 and best[0]["prospective_window_height_m"]==.205,"wrong admitted camera")
    return best[0]

def attr_fields(src):
    t=src["type"];v=src["values"]
    if t=="FLOAT":return "value",array("f",v)
    if t=="FLOAT_VECTOR":return "vector",array("f",(k for j in v for k in j))
    raise RuntimeError("unknown preserved original attr type "+t)

def mesh_checks(row,ob):
    m=ob.data
    require(geometry_hash([list(v.co) for v in m.vertices],[tuple(p.vertices) for p in m.polygons])==row["geometry_sha256"],
            "exact original frozen topology/positions differ: "+ob.name)
    require(row["face_material_indices"]==[p.material_index for p in m.polygons] and
        row["smoothing"]==[bool(p.use_smooth) for p in m.polygons],"original face slots or smoothing differ: "+ob.name)
    got=[s.material["source_native_slot_id"] if s.material else None for s in ob.material_slots]
    require(got==row["materials"],"original material slot order (including null) differs: "+ob.name)
    checks={}
    for n,v in row["preserved_original_pod_shader_attributes"].items():
        field,want=attr_fields(v);a=m.attributes[n]
        require(a.data_type==v["type"] and a.domain==v["domain"] and len(a.data)==len(v["values"]),"native attribute domain differs: "+n)
        gotarr=array("f",[0])*len(want);a.data.foreach_get(field,gotarr)
        require(gotarr.tobytes()==want.tobytes(),"native attribute bytes differ: "+n)
        checks[n]={"digest":hashlib.sha256(gotarr.tobytes()).hexdigest(),"domain":a.domain,"length":len(a.data),"type":a.data_type}
    return checks

def accepted_cameras_readback(scene,choice):
    from mathutils import Vector
    c=scene.camera
    require(c and c.data.type=="ORTHO" and abs(c.data.ortho_scale-.205)<.0000001
            and (c.matrix_world.translation-Vector(choice["proposed_camera_position_xyz"])).length <.000003,
            "new portrait camera not the admitted exact composition")
    direction=(Vector(choice["aim_xyz"])-c.matrix_world.translation).normalized()
    optical=-(c.matrix_world.to_3x3().col[2])
    require((direction-optical).length<.000003,"admitted camera orientation differed")
    require((scene.render.resolution_x,scene.render.resolution_y)==IMAGE and scene.render.resolution_percentage==100,
            "changed camera ray grid framing aspect")
