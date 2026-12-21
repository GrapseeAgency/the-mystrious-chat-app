"""Build and verify a compact, editable Magnolia R10 Orchard f1258 shot.
Blender 4.3.2 command line (uses immutable master in capture only):
  blender -b --factory-startup --disable-autoexec MASTER -t 2 --python-exit-code 17 --python THIS -- capture REFERENCE OUTDIR
  blender -b --factory-startup --disable-autoexec OUTDIR/Magnolia-First-Wood.blend -t 2 --python-exit-code 17 --python THIS -- verify OUTDIR
Verify is no-render. Render is separate, only after verify; it runs verify again in the same process:
  blender -b --factory-startup --disable-autoexec OUTDIR/Magnolia-First-Wood.blend -t 2 --python-exit-code 17 --python THIS -- render OUTDIR
"""
import bpy
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np

SHA = "9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7"
EXEC_SHA = "0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
REF_SHA = "bf994db787310eee735f959170dbeaaf9d8a254f13ab80b229792ad846d4889a"
ORCHARD = "01 • Magnolia | Orchard"
SHOT = "Magnolia • First Wood | f1258"
FLOOR = "Orchard floor • 01 only"
STEM = "trunk"
CAM = "First Wood • orchard"
LEAVES = "Field / Nursery flush"
BLEND = "Magnolia-First-Wood.blend"
JSON = "Magnolia-First-Wood.geometry.json"
PNG = "Magnolia-First-Wood.png"
LIGHTS = {"Fill", "Key", "Raking daylight"}
DONORS = {
    "Velvet / half A • folded skin and fibres",
    "Velvet / half B • folded skin and fibres",
    "Young lamina / trunk-0-0-0-0:n0-leaf",
    "Young lamina / trunk-0-0-0-1:n2-leaf",
    "Young lamina / trunk-0-0-0:n0-leaf",
}
EXPECTED = {"from_actual_scene": 2, "instance_parts": 16, "instancer": LEAVES}
T = 2e-6


def need(ok, why):
    if not ok:
        raise RuntimeError(why)


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def mat(m):
    return np.array(m, dtype=float)


def close(a, b):
    return a is not None and b is not None and bool(np.allclose(a, b, rtol=0.0, atol=T))


def foreach(collection, name, n, dtype):
    a = np.empty(len(collection)*n, dtype=dtype)
    collection.foreach_get(name, a)
    return a


def mesh_record(mesh):
    counts = [len(x) for x in (mesh.vertices, mesh.edges, mesh.loops, mesh.polygons)]
    need(counts[0] > 0 and counts[3] > 0, f"{mesh.name}: empty mesh")
    fields = {
        "vertices": foreach(mesh.vertices, "co", 3, "<f4"),
        "edges": foreach(mesh.edges, "vertices", 2, "<i4"),
        "loops_verts": foreach(mesh.loops, "vertex_index", 1, "<i4"),
        "loops_edges": foreach(mesh.loops, "edge_index", 1, "<i4"),
        "face_start": foreach(mesh.polygons, "loop_start", 1, "<i4"),
        "face_count": foreach(mesh.polygons, "loop_total", 1, "<i4"),
        "face_material": foreach(mesh.polygons, "material_index", 1, "<i4"),
        "face_smooth": foreach(mesh.polygons, "use_smooth", 1, "?"),
    }
    for uv in mesh.uv_layers:
        fields["uv:"+uv.name] = foreach(uv.uv, "vector", 2, "<f4")
    vectors = fields["vertices"].reshape(-1, 3)
    fields["corner_normals"] = foreach(mesh.corner_normals, "vector", 3, "<f4")
    need(len(fields["corner_normals"])==3*counts[2], f"{mesh.name}: incomplete corner normals")
    extra = {}
    structural = {"position", ".edge_verts", ".corner_vert", ".corner_edge", "material_index"}
    leaf_types = {
        "FLOAT": ("value", 1, "<f4"), "INT": ("value", 1, "<i4"),
        "BOOLEAN": ("value", 1, "?"), "FLOAT_VECTOR": ("vector", 3, "<f4"),
        "FLOAT2": ("vector", 2, "<f4"), "FLOAT_COLOR": ("color", 4, "<f4"),
        "BYTE_COLOR": ("color", 4, "<f4"), "INT8": ("value", 1, "<i4"),
    }
    for attr in mesh.attributes:
        if attr.name in structural or not len(attr.data):
            continue
        if attr.data_type not in leaf_types:
            extra[attr.name] = [attr.domain, attr.data_type, len(attr.data), False]
            continue
        fields["attr:"+attr.name] = foreach(attr.data, *leaf_types[attr.data_type])
        extra[attr.name] = [attr.domain, attr.data_type, len(attr.data), True]
    need(np.isfinite(vectors).all(), f"{mesh.name}: non-finite geometry")
    return {
        "counts": counts,
        "geometry_fields_sha256": {k: hashlib.sha256(v.tobytes()).hexdigest() for k,v in fields.items()},
        "attributes": extra,
        "materials": steered_materials(mesh),
        "uv_layers": [x.name for x in mesh.uv_layers],
        "custom_normals_flag": bool(mesh.has_custom_normals),
        "local_bounds_min_max": [vectors.min(axis=0).tolist(), vectors.max(axis=0).tolist()],
    }


def steered_materials(mesh):
    return [x.name if x else None for x in mesh.materials]


def light_record(data):
    r = {"type":data.type,"energy":data.energy,"color":list(data.color),"use_nodes":bool(data.use_nodes),
         "use_shadow":bool(data.use_shadow)}
    if data.type == "AREA":
        r.update(shape=data.shape,size=data.size,size_y=data.size_y,spread=data.spread)
    if data.type == "SUN":
        r["angle"] = data.angle
    return r


def copy_props(old, new, keys):
    for key in keys:
        setattr(new, key, getattr(old,key))


def fingerprints_reopen(s, items):
    need(set(s.objects.keys()) == set(items), "compact object inventory drift")
    need(not bpy.data.libraries, "dependent .blend Library ID")
    external = [x.name for x in bpy.data.images if x.source in {"FILE","MOVIE","SEQUENCE","TILED"}
                and bool(x.filepath) and not x.packed_file]
    need(not external, f"unpacked image dependencies: {external}")
    dg = bpy.context.evaluated_depsgraph_get()
    for name, rec in items.items():
        ob = s.objects[name]
        e = ob.evaluated_get(dg)
        need(ob.type == rec["type"] and close(mat(e.matrix_world), rec["world"]), f"{name}: frozen world or type differs")
        if ob.type == "MESH":
            need(mesh_record(e.data) == rec["mesh"], f"{name}: geometry/attributes/material slots drift")
            need(not ob.modifiers and not ob.animation_data and not ob.parent, f"{name}: missing baked isolation")
        if ob.type == "LIGHT":
            need(light_record(e.data) == rec["light"], f"{name}: light settings differ")
    return dg


def capture(reference, dest):
    path = Path(bpy.data.filepath)
    need(path.stat().st_size == 103_964_138 and digest(path) == SHA, "untrusted capture input")
    need(reference.stat().st_size == 15831 and digest(reference) == REF_SHA, "untrusted geometry witness")
    exact = json.loads(reference.read_text())
    need(exact["all_stage_checks_passed"] and exact["frame"] == 1258, "wrong original ground witness")
    blend, receipt = dest/BLEND, dest/JSON
    need(dest.is_dir() and not any(x.exists() for x in [blend,receipt,dest/PNG]), "private empty output folder required")
    s = bpy.data.scenes[ORCHARD]
    bpy.context.window.scene = s
    s.frame_set(1258)
    dg = bpy.context.evaluated_depsgraph_get()
    r = s.render
    need(s.camera.name == CAM and bpy.context.view_layer.name == "ViewLayer", "original Orchard camera/ViewLayer drift")
    need((r.resolution_x,r.resolution_y,r.resolution_percentage) == (1240,1180,100) and
         not (r.use_border or r.use_crop_to_border or r.use_multiview or s.use_nodes or r.use_motion_blur or r.film_transparent)
         and s.world.name == "Meadow • cool skylight", "unsupported original scene render state")
    cam = s.camera.evaluated_get(dg)
    P = mat(cam.calc_matrix_camera(dg, x=r.resolution_x, y=r.resolution_y, scale_x=1.0, scale_y=1.0))
    expected = exact["native_render_controls"]
    need(close(P,expected["evaluated_camera_projection"]) and
         close(mat(cam.matrix_world),expected["evaluated_camera_matrix_world"]), "original projection/control mismatch")
    lights = [o.evaluated_get(dg) for o in s.objects if o.type=="LIGHT" and not o.hide_render]
    need({o.name for o in lights} == LIGHTS, "light membership drift")
    for o in lights:
        pin = next(x for x in expected["evaluated_lights"] if x[0]==o.name)
        need(o.data.type==pin[1] and close(o.data.energy,pin[2]) and close(list(o.data.color),pin[3])
             and close(mat(o.matrix_world),pin[4]), f"source light {o.name} differs")
    camera_values={k:getattr(cam.data,k) for k in ("lens","shift_x","shift_y","clip_start","clip_end")}
    camera_world=cam.matrix_world.copy()
    native_lights=[(e.name,e.original,e.matrix_world.copy(),light_record(e.data)) for e in lights]
    shared_donors={}
    def freeze_live(e,name,instance=False):
        need(e is not None and e.data is not None,f"{name}: evaluated mesh not live at extraction")
        source=e.data
        expected=mesh_record(source)
        # Only share copies for the exact same live donor Mesh ID when every
        # named attribute in the equality test is supported and byte-verified.
        complete=all(entry[3] for entry in expected["attributes"].values())
        key=(source.as_pointer(),source.name) if instance and complete else None
        prior=shared_donors.get(key) if key is not None else None
        if prior and expected==prior[1]:
            return prior
        # A depsgraph iterator can use an emitter-backed temporary Object
        # whose live evaluated Mesh is the donor. Never re-evaluate that Object.
        frozen=source.copy() if instance else bpy.data.meshes.new_from_object(
                e,preserve_all_data_layers=True,depsgraph=dg)
        if instance:
            need(frozen is not None and frozen.as_pointer()!=source.as_pointer() and not frozen.is_evaluated,
                 f"{name}: donor data copy is not an independent non-evaluated Mesh")
        need(mesh_record(frozen)==expected,f"{name}: extraction does not preserve exact fields")
        pair=(frozen,expected)
        if key is not None and prior is None:
            shared_donors[key]=pair
        return pair
    direct = []
    for name in (STEM,FLOOR):
        original = s.objects[name]
        e = original.evaluated_get(dg)
        need(e.visible_camera and original.visible_get(view_layer=bpy.context.view_layer) and not e.hide_render
             and all(m.show_viewport==m.show_render for m in original.modifiers), f"source {name} visibility/scope mismatch")
        need((original.get("V67 ID") == "trunk") if name==STEM else original.data.name=="Plane.001", f"source {name} identity")
        matrix=e.matrix_world.copy()
        identity={"source_object":e.original.name,"source_mesh":e.data.name}
        frozen,fields=freeze_live(e,name)
        direct.append((name,frozen,matrix,identity,fields))
    stem_world = foreach(direct[0][1].vertices,"co",3,"<f4").reshape(-1,3)
    M = mat(direct[0][2])
    z = stem_world@M[2,:3]+M[2,3]
    need(abs(np.ptp(z)-exact["stem"]["height_m"])<T, "source living leader height drift")
    specimen = []
    for it in dg.object_instances:
        if not it.is_instance or not it.parent or not it.object or it.parent.original.name != LEAVES:
            continue
        donor = it.object
        if donor.type!="MESH" or not len(donor.data.polygons) or donor.hide_render:
            continue
        b = mat(donor.bound_box)
        M = mat(it.matrix_world)
        vp = P @ np.linalg.inv(mat(cam.matrix_world))
        clips = np.c_[b @ M[:3,:3].T+M[:3,3],np.ones(len(b))] @ vp.T
        need(np.all(clips[:,3]>0) and np.max(np.abs(clips[:,:3]/clips[:,3,None]))<1,
             "authenticated nursery instance out of original frustum")
        need(np.min(np.ptp(b,axis=0) @ np.abs(M[:3,:3]).T)>1.e-5 and donor.visible_camera,
             "collapsed or invisible nursery instance")
        metadata={"persistent_id":list(it.persistent_id),"source_object":donor.original.name,
                  "source_mesh":donor.data.name,"emitter":LEAVES}
        matrix=it.matrix_world.copy()
        frozen,fields=freeze_live(donor,metadata["source_mesh"],instance=True)
        specimen.append((frozen,matrix,metadata,fields))
    need(len(specimen)==16 and {x[2]["source_mesh"] for x in specimen}==DONORS and
         len({tuple(x[2]["persistent_id"]) for x in specimen})==16, "source nursery instance lineage drift")
    specimen.sort(key=lambda x:(x[2]["source_mesh"],x[2]["persistent_id"]))
    requested = direct + [(f"Nursery {i:02d} | {st['source_mesh']}",mesh,m,st,fields)
                          for i,(mesh,m,st,fields) in enumerate(specimen,1)]
    distinct_mesh_count=len({item[1].as_pointer() for item in requested})
    print("LIVE_CAPTURE",len(direct),len(specimen),"DISTINCT_MESHES",distinct_mesh_count,flush=True)
    # Only the new scene and its linked dependencies will be written.
    shot = bpy.data.scenes.new(SHOT)
    shot.world = s.world
    shot.frame_start=shot.frame_end=1258
    sr = shot.render
    sr.engine="CYCLES"
    copy_props(r,sr,["resolution_x","resolution_y","pixel_aspect_x","pixel_aspect_y","fps","fps_base",
                     "film_transparent"])
    copy_props(s.view_settings,shot.view_settings,["view_transform","look","exposure","gamma"])
    shot["source_r10_sha256"]=SHA
    shot["source_scene"]=ORCHARD
    shot["source_frame"]=1258
    shot["scope"]="Exact frozen leader, floor and nursery mesh subset; other Orchard context deliberately omitted"
    rec={}
    for name,frozen,M,identity,expected_mesh in requested:
        outname = "Captured | "+name
        o = bpy.data.objects.new(outname,frozen)
        shot.collection.objects.link(o)
        o.matrix_world=M
        saved_name = o.name
        o["native_id"]=identity["source_object"]
        o["source_frame"]=1258
        if "persistent_id" in identity:
            o["native_instance_path"]=json.dumps(identity["persistent_id"])
            o["native_emitter"]=LEAVES
        rec[saved_name]={"type":"MESH","world":mat(M).tolist(),"mesh":expected_mesh,"lineage":identity}
    camdat = s.camera.data.copy()
    camdat.animation_data_clear()
    for key,value in camera_values.items():
        setattr(camdat,key,value)
    need(not camdat.dof.use_dof or camdat.dof.focus_object is None,"camera DOF depends on omitted object")
    co = bpy.data.objects.new("Captured | "+CAM,camdat)
    shot.collection.objects.link(co);co.matrix_world=camera_world;shot.camera=co
    rec[co.name]={"type":"CAMERA","world":mat(camera_world).tolist()}
    for n,orig,matrix,record in sorted(native_lights,key=lambda x:x[0]):
        data=orig.data.copy();data.animation_data_clear()
        for key,value in record.items():
            if key!="type" and getattr(data,key)!=value:
                setattr(data,key,value)
        need(light_record(data)==record,f"{n}: copied light source differs")
        ob=bpy.data.objects.new("Captured | "+n,data)
        shot.collection.objects.link(ob);ob.matrix_world=matrix
        rec[ob.name]={"type":"LIGHT","world":mat(matrix).tolist(),"light":record}
    # The depsgraph from source is not used after this line.
    bpy.context.window.scene=shot
    shot.frame_set(1258)
    for name,item in rec.items():
        ob=shot.objects[name]
        need(close(mat(ob.matrix_world),item["world"]), f"{name}: transforms not representable by static Blender object")
    need(bpy.data.libraries.write(str(blend),{shot},path_remap="NONE",fake_user=True,compress=True) is None,
         "unexpected Blender library-write status")
    need(8192<blend.stat().st_size<20*1024**2,"compact shot size outside declared release budget")
    result={"schema":"anuxeve.magnolia.first-wood-editable.v1","source_SHA256":SHA,"source_commit":"e61e1e44f10e8cec011ff05e6fff7f66e6aea969",
            "original_scene":ORCHARD,"original_frame":1258,"projection":P.tolist(),"camera":co.name,
            "render_world":shot.world.name,"view":list(expected["view"]),"filename":BLEND,
            "byte_length":blend.stat().st_size,"edit_SHA256":digest(blend),"objects":rec,"capture":EXPECTED,
            "distinct_mesh_count":distinct_mesh_count,
            "original_receipt_SHA256":REF_SHA,"stem_world_height_m":float(np.ptp(z)),
            "render_context":"Connected geometry subset, not full Orchard render or exact pixel match; static evaluated pose only.",
            "omitted":"Orchard dressing, other emitter and hidden geometry, original timeline; no app or production readiness claim."}
    with receipt.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":"));f.write("\n")
    need(digest(path)==SHA,"immutable master altered")
    print("CAPTURE",blend.stat().st_size,digest(blend),digest(receipt),flush=True)


def verify(dest, render=False):
    receipt=dest/JSON
    result=json.loads(receipt.read_text())
    source=Path(bpy.data.filepath).resolve()
    need(source==(dest/BLEND).resolve() and source.stat().st_size==result["byte_length"] and
         digest(source)==result["edit_SHA256"] and result["source_SHA256"]==SHA and
         result["original_receipt_SHA256"]==REF_SHA,"cold read input authentication failed")
    need(set(bpy.data.scenes.keys())=={SHOT},"cold read carries unplanned scenes")
    s=bpy.data.scenes[SHOT]
    bpy.context.window.scene=s
    s.frame_set(1258)
    dg=fingerprints_reopen(s,result["objects"])
    e=s.camera.evaluated_get(dg)
    r=s.render
    actual=mat(e.calc_matrix_camera(dg,x=r.resolution_x,y=r.resolution_y,scale_x=r.pixel_aspect_x,scale_y=r.pixel_aspect_y))
    view=s.view_settings
    need((r.resolution_x,r.resolution_y,r.pixel_aspect_x,r.pixel_aspect_y)==(1240,1180,1.0,1.0) and
         s.world.name==result["render_world"] and s.camera.name==result["camera"] and
         [view.view_transform,view.look]==result["view"][:2] and close([view.exposure,view.gamma],result["view"][2:])
         and close(actual,result["projection"]),"compact camera/delivery world parity failed")
    kinds=[o.type for o in s.objects]
    need((kinds.count("MESH"),kinds.count("LIGHT"),kinds.count("CAMERA"))==(18,3,1),"cold object counts differ")
    need(len({o.data.as_pointer() for o in s.objects if o.type=="MESH"})==result["distinct_mesh_count"],
         "cold donor Mesh sharing changed")
    print("COLD_VERIFIED",source.stat().st_size,digest(source),len(s.objects),flush=True)
    if render:
        final=dest/PNG
        need(not final.exists(),"render target exists")
        r.resolution_percentage=40
        r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8"
        r.filepath=str(final);r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False
        s.cycles.device="CPU";s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.seed=29
        need(bpy.ops.render.render(write_still=True)=={"FINISHED"} and final.stat().st_size>8192,"still failed")
        print("STILL",final.stat().st_size,digest(final),flush=True)


def main():
    need(bpy.app.version==(4,3,2) and digest("/proc/self/exe")==EXEC_SHA, "wrong Blender executable")
    mode,*args=sys.argv[sys.argv.index("--")+1:]
    if mode=="capture" and len(args)==2:
        capture(*map(lambda a:Path(a).resolve(),args))
    elif mode in {"verify","render"} and len(args)==1:
        verify(Path(args[0]).resolve(),render=(mode=="render"))
    else:
        raise SystemExit("usage: capture REFERENCE OUTDIR | verify OUTDIR | render OUTDIR")


if __name__=="__main__":
    main()
