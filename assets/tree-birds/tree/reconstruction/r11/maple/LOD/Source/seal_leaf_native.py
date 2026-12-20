"""Native assembly and independent reopen for the measured detached Maple leaf."""
import json
from hashlib import file_digest,sha256
from pathlib import Path
import sys
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"pilot-v2"
PILOT=ROOT/"contraction-v1"
OUTPUT=PILOT/"Maple-R11-Summer-Leaf-Prototype-LOD.blend"
RECEIPT=PILOT/"native-assembly.json"
REOPEN=PILOT/"independent-cold.receipt.json"
OBJ="Maple R11 | summer leaf 01 · detached LOD"
REFERENCE=(ROOT/"leaf_lod_native_v2.py").read_text().rsplit("\nmain()",1)[0]
exec(compile(REFERENCE,str(ROOT/"leaf_lod_native_v2.py"),"exec"))

def file_sha(path):
    with path.open("rb") as f:return file_digest(f,"sha256").hexdigest()

def digest_np(d):
    return {k:sha256(v.tobytes()).hexdigest() for k,v in d.items()}

def arrays(m):
    p=coords(m)
    t,mi=tris(m)
    smooth_data=np.empty(len(m.polygons),dtype=bool);m.polygons.foreach_get("use_smooth",smooth_data)
    return dict(coords=p,triangles=t,material_index=mi,smooth=smooth_data)

def seal():
    require(not OUTPUT.exists() and not RECEIPT.exists(),"refuse overwriting a scratch candidate")
    path=Path(bpy.data.filepath)
    require(file_sha(path)==ARCHIVE,"input master SHA mismatch")
    req=json.loads((PILOT/"comparison.json").read_text())
    key=req["selected"]
    require(key=="target-040" and all(req["stages"][key]["diagnostic_guard"].values()),"no accepted offline proof")
    archive=PILOT/(key+".npz")
    require(file_sha(archive)==req["stages"][key]["digest"],"contract geometry digest mismatch")
    with np.load(archive,allow_pickle=False) as data:
        vv,tt,mm,ids,face_id=(data[k] for k in ("xyz","tri","mat","source_id","source_face_id"))
    expected=json.loads((SOURCE/"native-source-and-candidate.json").read_text())
    source=SOURCE/"exact-source-geometry.npz"
    require(file_sha(source)==req["geometry_source_sha256"],"detached source geometry digest mismatch")
    s=bpy.data.scenes[SCENE];o=bpy.data.objects[LEAF]
    bpy.context.window.scene=s;s.frame_set(STAGED_FRAME);bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dep)
    m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dep)
    require(m and not m.has_custom_normals and m.shape_keys is None,
            "candidate would discard an authored custom normal field or active shape keys")
    meta=public_attrs(m);pa=point_arrays(m,meta)
    require(len(meta)==12 and all(dom=="POINT" for dom,dt in meta.values()),"author mesh has unsupported field domain")
    material_defs=material_record(tuple(m.materials))
    require(material_defs==expected["source_materials"],"expected materials and clock evidence changed")
    mp=coords(m);mt,mi=tris(m)
    with np.load(source,allow_pickle=False) as data:
        require(np.array_equal(mp,data["xyz"]) and np.array_equal(mt,data["tri"]) and
                np.array_equal(mi,data["mat"]),"evaluated original detached proof source differs")
    require(np.array_equal(mp[ids],vv) and np.array_equal(mi[face_id],mm),"retained identity proof drifted")
    pidx=np.empty(len(m.loop_triangles),dtype=np.int32)
    m.loop_triangles.foreach_get("polygon_index",pidx)
    sm=np.empty(len(m.polygons),dtype=bool);m.polygons.foreach_get("use_smooth",sm)
    tsm=sm[pidx[face_id]]
    mesh=bpy.data.meshes.new(OBJ+" • mesh")
    mesh.from_pydata(vv.tolist(),[],tt.tolist())
    for mat in m.materials:mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index",mm)
    mesh.polygons.foreach_set("use_smooth",tsm)
    for key,(domain,typ) in meta.items():
        a=mesh.attributes.new(key,typ,domain)
        prop="vector" if typ=="FLOAT_VECTOR" else "value"
        require(typ in {"FLOAT_VECTOR","FLOAT"},(key,typ))
        a.data.foreach_set(prop,np.ascontiguousarray(pa[key][ids]).ravel())
    mesh.update()
    require(not mesh.validate(verbose=False), "mesh assembly needed repair")
    qa=arrays(mesh)
    require(np.array_equal(qa["coords"],vv) and np.array_equal(qa["triangles"],tt) and
            np.array_equal(qa["material_index"],mm) and np.array_equal(qa["smooth"],tsm),
            "unexpected topology or primitive/material drift in Blender")
    fields=point_arrays(mesh,meta)
    require(public_attrs(mesh)==meta and all(np.array_equal(v,pa[k][ids]) for k,v in fields.items()),
            "not all semantic fields are exactly retained")
    require(bmesh_boundary(mesh)==expected["source_open_boundary_edges"],
            "native boundary does not match detached proof")
    obj=bpy.data.objects.new(OBJ,mesh)
    obj["native_source_commit"]="5593abf167cb595431aa0c5a9ca3071004fd7b8c"
    obj["native_source_frame"]=STAGED_FRAME
    obj["scope"]="One detached summer prototype. Modifiers, transform instancing and season/growth animation are not ported."
    require(material_record(tuple(mesh.materials))==material_defs,"native material and clock semantics changed")
    bpy.data.libraries.write(str(OUTPUT),{obj},fake_user=True,compress=True)
    require(file_sha(path)==ARCHIVE,"sealed original file changed")
    RECEIPT.write_text(json.dumps(dict(native_file_sha256=file_sha(OUTPUT),bytes=OUTPUT.stat().st_size,
         published_master_sha256=ARCHIVE,exact_offline_comparison_sha256=file_sha(PILOT/"comparison.json"),
         object=OBJ,triangles=len(tt),vertices=len(vv),boundary_edges=bmesh_boundary(mesh),
         geometry=digest_np(qa),point_attributes=meta,authored_fields_digest=digest_np(fields),
         material_and_clock_defs=material_defs,
         caveat="Native material definitions and authored fields retained on surviving vertices; fixed authored summer geometry; not dynamic growth/season or glTF material equivalence."),
         indent=2,sort_keys=True)+"\n")
    print("MAPLE_LOD_NATIVE_ASSEMBLY_PASS",len(tt),len(fields),OUTPUT.stat().st_size,flush=True)

def cold():
    require(not REOPEN.exists(),"refuse replacing cold receipt")
    expected=json.loads(RECEIPT.read_text())
    require(file_sha(OUTPUT)==expected["native_file_sha256"],"candidate digest mismatch")
    with bpy.data.libraries.load(str(OUTPUT),link=False) as (src,dst):
        require(src.objects==[OBJ],("unexpected scratch asset membership",list(src.objects)))
        dst.objects=[OBJ]
    z=dst.objects[0]
    require(z and z.type=="MESH" and len(z.modifiers)==0 and z.data.shape_keys is None,"not the detached editable mesh")
    m=z.data;meta=public_attrs(m);qa=arrays(m)
    require(digest_np(qa)==expected["geometry"] and bmesh_boundary(m)==expected["boundary_edges"],
            "cold topology/material indices mismatch")
    require(digest_np(point_arrays(m,meta))==expected["authored_fields_digest"] and
             material_record(tuple(m.materials))==expected["material_and_clock_defs"],
            "cold semantics mismatched")
    REOPEN.write_text(json.dumps(dict(schema="maple-r11-detached-leaf-cold/1",
        native_file_sha256=file_sha(OUTPUT),assembly_receipt_sha256=file_sha(RECEIPT),
        triangles=len(qa["triangles"]),vertices=len(qa["coords"]),point_fields=len(meta),
        boundary_edges=expected["boundary_edges"],native_shaders_and_action_definitions_match=True,
        editable=True,blender=bpy.app.version_string,native_file_bytes=OUTPUT.stat().st_size),indent=2,sort_keys=True)+"\n")
    print("MAPLE_LOD_NATIVE_COLD_PASS",len(qa["triangles"]),len(meta),flush=True)

require(tuple(bpy.app.version)==(4,3,2),bpy.app.version)
{"seal":seal,"cold":cold}[sys.argv[sys.argv.index("--")+1]]()
