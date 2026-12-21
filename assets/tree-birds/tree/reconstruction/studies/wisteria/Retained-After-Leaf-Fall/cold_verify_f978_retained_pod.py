"""Independent cold-process readback of the saved selected f978 study; never save or render."""
from pathlib import Path
import bpy,hashlib,json,sys,struct
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pod_f978_shared import input_doc,selected,sha,MASTER,SIG,require,IMAGE

def independent_digest(mesh):
    fields=bytearray()
    for v in mesh.vertices:
        fields.extend(struct.pack("<fff",v.co.x,v.co.y,v.co.z))
    for face in mesh.polygons:
        ids=list(face.vertices)
        fields.extend(struct.pack("<I",len(ids)))
        for i in ids:fields.extend(struct.pack("<I",i))
    return hashlib.sha256(fields).hexdigest()

def raw_attribute_digest(q,expected):
    require(q.domain==expected["domain"] and q.data_type==expected["type"] and len(q.data)==len(expected["values"]),
             "saved native attribute domain/type/length changed")
    if q.data_type=="FLOAT_VECTOR":
        raw=b"".join(struct.pack("<fff",*v.vector) for v in q.data)
        ref=b"".join(struct.pack("<fff",*v) for v in expected["values"])
    elif q.data_type=="FLOAT":
        raw=b"".join(struct.pack("<f",v.value) for v in q.data)
        ref=b"".join(struct.pack("<f",v) for v in expected["values"])
    else: raise RuntimeError("unexpected preserved native attribute type")
    require(raw==ref,"native grain array differs after cold reopen")
    return hashlib.sha256(raw).hexdigest()

def main(src,render_receipt,report):
    from mathutils import Vector
    doc=input_doc(src);view=selected(doc);rows=doc["scope_exact_selected_meshes"]
    render_receipt=Path(render_receipt);report=Path(report)
    require(not report.exists() and render_receipt.parent==report.parent,"new verification receipt in same folder only")
    before=json.loads(render_receipt.read_bytes())
    p=Path(bpy.data.filepath).resolve(strict=True)
    require(p.parent==render_receipt.resolve().parent and p.name.endswith("f978.blend") and len(before["files"])==2,"wrong saved detached study")
    pic=p.with_suffix(".png")
    require(before["original_master"]==MASTER and before["detached_input"]==SIG,"wrong construction receipt")
    for f in (p,pic):
        record=before["files"][f.name]
        require(f.stat().st_size==record["bytes"] and sha(f)==record["sha256"],"actual asset no longer matches construction receipt")
    with pic.open("rb") as file:
        head=file.read(29)
    require(head[:8]==bytes.fromhex("89504e470d0a1a0a") and head[12:16]==b"IHDR"
             and struct.unpack(">II",head[16:24])==IMAGE and head[24:26]==bytes((8,2)),"wrong output PNG raster header")
    s=bpy.context.scene;bpy.context.view_layer.update()
    require(s["source_detached_geometry_sha256"]==SIG and s["origin_pose"]==978 and s["origin_native_master_sha256"]==MASTER,
            "saved source provenance changed")
    require(not bpy.data.libraries and all(q.source!="FILE" or q.packed_file for q in bpy.data.images),"unapproved dependency")
    require({o.name for o in s.objects if o.type=="MESH"}=={r["name"] for r in rows},"incorrect saved selected geometry inventory")
    c=s.camera;e=s.camera.data
    forward=(-c.matrix_world.to_3x3().col[2]).normalized()
    expected=(Vector(view["aim_xyz"])-Vector(view["proposed_camera_position_xyz"])).normalized()
    require(c and e.type=="ORTHO" and abs(e.ortho_scale-.205)<1e-7 and
        (c.matrix_world.translation-Vector(view["proposed_camera_position_xyz"])).length<3e-6 and (forward-expected).length<3e-6,
        "saved camera is not the one precisely admitted by native scout")
    checks={}
    for r in rows:
        o=s.objects[r["name"]];mesh=o.data
        g=independent_digest(mesh)
        require(g==r["geometry_sha256"],"cold geometry fingerprint differs "+o.name)
        require([f.material_index for f in mesh.polygons]==r["face_material_indices"] and
            [bool(f.use_smooth) for f in mesh.polygons]==r["smoothing"],"face material or native smoothing differs "+o.name)
        ids=[a.material.get("source_native_slot_id") if a.material is not None else None for a in o.material_slots]
        require(ids==r["materials"],"face-role slot names/index or original null slot changed "+o.name)
        attrs={name:raw_attribute_digest(mesh.attributes[name],v) for name,v in r["preserved_original_pod_shader_attributes"].items()}
        checks[o.name]={"geometry":g,"face_roles":ids,"attributes":attrs}
    after={"input_sha256":SIG,"frame":978,"exact_native_geometry_face_materials_and_attributes":checks,
           "original_study_only_not_scene_or_source_shader_parity":True,"cold_saved_reopen_no_edit_no_render":True,
           "candidate_files":before["files"],"camera_same_adaptive_admission":True,
           "png_header_rgb8_dimensions":IMAGE,"full_png_decode_and_human_visual_required":True,"no_seed_readability_claim":True}
    with report.open("x",encoding="utf-8") as o:json.dump(after,o,indent=2,ensure_ascii=False)
    print("F978_RETAINED_POD_INDEPENDENT_COLD_REOPEN",len(checks),sha(report),flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==3,"pass exact input JSON, construction receipt, and new verification JSON")
    main(*(Path(x) for x in args))
