"""Author exactly two editable saved-cage studies from the published portable inputs."""
import hashlib, json, math, os, struct, sys
from pathlib import Path

import bpy

BLENDER = "0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
OUTPUT = "Wisteria-Separate-Young-and-Mature-Saved-Cage-Studies.blend"
SOURCES = (
    ("01 · Young vine and first stake", 37364,
     "d62ae5fb45da584fc139688627aac98ee8edb7ad228281d431cc5aa484c14a07", 2,
     "Original Year 4.00 stored shape peak at f210.84774780273438; not native f217.",
     (1472,2936)),
    ("02 · Mature cedar and central braid", 336104,
     "d8c6724f261f56ef753c5298222eb9464b8823bb26dc243b106e75d8f5e4e1f6", 35,
     "Original mature stored cages associated with authored show state f832; not native evaluation.",
     (12924,25708)),
)
def need(ok, message):
    if not ok:
        raise ValueError(message)
def filehash(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
def zup(v):
    x,y,z = v
    return (x,-z,y)
def grab(glb, spec):
    name,size,sha,nodes,note,counts = spec
    need(glb.is_file() and not glb.is_symlink() and glb.stat().st_size == size and filehash(glb) == sha,
         "unverified portable input")
    b = glb.read_bytes()
    need(hashlib.sha256(b).hexdigest() == sha and len(b) == size
         and struct.unpack_from("<4sII",b) == (b"glTF",2,size), "wrong portable bytes")
    jl,jt = struct.unpack_from("<I4s",b,12)
    j = json.loads(b[20:20+jl]); bl,bt = struct.unpack_from("<I4s",b,20+jl); binary = b[28+jl:]
    need(jt == b"JSON" and bt == b"BIN\0" and len(binary) == bl and j["buffers"] == [{"byteLength":bl}]
         and not ({"animations","skins","cameras","images","textures"} & set(j)) and len(j["scenes"]) == 1
         and j["scenes"][0]["nodes"] == list(range(nodes))
         and len(j["nodes"]) == len(j["meshes"]) == nodes and j["asset"]["version"] == "2.0", "unsupported portable structure")
    def take(i,typ,ctype,component,fmt):
        a = j["accessors"][i]; w = j["bufferViews"][a["bufferView"]]
        need(a["type"] == typ and a["componentType"] == ctype and not ({"sparse","normalized"} & set(a))
             and w["buffer"] == 0 and "byteStride" not in w, "unsupported portable accessor")
        start = w["byteOffset"] + a.get("byteOffset",0)
        nb = struct.calcsize("<"+fmt) * a["count"] * component
        need(a.get("byteOffset",0) == 0 and nb == w["byteLength"] and 0 <= start <= start+nb <= len(binary),
             "unverified portable byte range")
        return struct.unpack_from(f"<{a['count']*component}{fmt}",binary,start)
    records = []
    for i,o in enumerate(j["nodes"]):
        need(set(o) == {"mesh","name","rotation","translation"} and o["mesh"] == i,"not a 1:1 root actor")
        mesh = j["meshes"][i]; children = []
        for part in mesh["primitives"]:
            need(set(part) == {"attributes","indices","material","mode"} and part["mode"] == 4
                 and set(part["attributes"]) == {"POSITION"},"unexpected mesh primitive")
            xyz = take(part["attributes"]["POSITION"],"VEC3",5126,3,"f")
            idx = take(part["indices"],"SCALAR",5123,1,"H")
            need(len(idx)%3 == 0 and max(idx) < len(xyz)//3, "source triangle indices invalid")
            children.append((tuple(zup(v) for v in zip(xyz[::3],xyz[1::3],xyz[2::3])),
                             tuple(zip(idx[::3],idx[1::3],idx[2::3])),part["material"]))
        need(len(children)==1,"must have one role per original actor")
        x,y,z,w = o["rotation"]
        need(abs(math.hypot(w,x,y,z)-1.) < 1e-8,"non-unit input quaternion")
        records.append((o["name"],mesh["name"],zup(o["translation"]),(w,x,-z,y),children[0]))
    need(len({r[0] for r in records}) == nodes and
         (sum(len(r[-1][0]) for r in records),sum(len(r[-1][1]) for r in records)) == counts,
         "portable actor counts differ")
    return j["materials"],records

def populate(scene, source, spec):
    nm,nbytes,sha,nn,nt,counts = spec
    scene.name = nm
    scene.unit_settings.system = "METRIC"
    scene.render.filepath = "//"
    scene["Portable source SHA-256"] = sha
    scene["Original saved geometry scope"] = nt
    scene["Not claimed"] = "Blender-native evaluation, combined frame, soil, seats, full tree, or age interpolation."
    mats,records = source
    materials = []
    for m in mats:
        r = bpy.data.materials.new(m["name"])
        v = m["pbrMetallicRoughness"]["baseColorFactor"]
        need(m["extensions"] == {"KHR_materials_unlit":{}} and len(v) == 4,"unexpected display role")
        r.diffuse_color = v
        r.use_backface_culling = not m["doubleSided"]
        r.use_nodes = True
        r.node_tree.nodes.clear()
        emit = r.node_tree.nodes.new("ShaderNodeEmission")
        emit.inputs["Color"].default_value = v
        out = r.node_tree.nodes.new("ShaderNodeOutputMaterial")
        r.node_tree.links.new(emit.outputs[0],out.inputs["Surface"])
        materials.append(r)
    witnesses = []
    for name,mname,loc,q,(xyz,faces,material) in records:
        mt = bpy.data.meshes.new(mname)
        mt.from_pydata(xyz,[],faces)
        mt.materials.append(materials[material])
        mt.update()
        ob = bpy.data.objects.new(name,mt)
        scene.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = q
        need(ob.name == name and ob.parent is None and not ob.modifiers and not ob.constraints
             and tuple(ob.scale) == (1.,1.,1.) and len(mt.polygons)==len(faces)
             and tuple(tuple(p.vertices) for p in mt.polygons) == faces
             and tuple(tuple(v.co) for v in mt.vertices) == xyz
             and math.dist(tuple(ob.location),loc) < 2e-7 and math.dist(tuple(ob.rotation_quaternion),q) < 1e-7
             and mt.materials[0] == materials[material], "editable in-memory mesh differs from source")
        witnesses.append({"actor":name,"vertices":len(xyz),"triangles":len(faces),"source_material_label":mats[material]["name"]})
    return dict(scene=scene.name, source_sha256=sha, coordinates="restored original Z-up metre basis from GLB",
                stored_shape_context=nt, vertices=counts[0], triangles=counts[1], objects=witnesses)

def main():
    need(bpy.app.version == (4,3,2) and filehash(Path(bpy.app.binary_path)) == BLENDER, "wrong pinned Blender")
    args = sys.argv[sys.argv.index("--")+1:]
    need(len(args)==2 and bpy.data.filepath == "" and len(bpy.data.libraries)==0,"factory-only authoring")
    need(os.getcwd() == os.environ["HOME"] and not Path(OUTPUT).exists(),"invalid isolated output directory")
    sources = [grab(Path(f),spec) for f,spec in zip(args,SOURCES)]
    first = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c,do_unlink=True)
    for dt in (bpy.data.meshes,bpy.data.cameras,bpy.data.lights,bpy.data.materials,bpy.data.worlds,bpy.data.images):
        for d in list(dt): dt.remove(d,do_unlink=True)
    first.world = None
    second = bpy.data.scenes.new(SOURCES[1][0])
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type == "VIEW_3D":
                sp = area.spaces.active
                sp.shading.type = "SOLID"
                sp.shading.color_type = "MATERIAL"
                sp.overlay.show_floor = False
                sp.overlay.show_axis_x = False
                sp.overlay.show_axis_y = False
    # Full-width supported RNA rewrites prevent a private NUL-tail in the save dialog.
    for scene in (first,second):
        render_fill = "//" + "m"*1021
        scene.render.filepath = render_fill
        need(scene.render.filepath == render_fill,"render filepath capacity changed")
        scene.render.filepath = "//"
        need(scene.render.filepath == "//","render filepath not neutral")
    browser = {}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.browse_mode == "FILES" and space.params is not None:
                    browser[space.as_pointer()] = space
    need(len(browser)==1,"unexpected factory file-browser inventory")
    for space in browser.values():
        fill = b"//" + b"m"*1087
        space.params.directory = fill
        need(space.params.directory == fill,"file-browser directory capacity changed")
        space.params.directory = b"//"
        need(space.params.directory == b"//","file-browser directory not neutral")
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    bpy.context.preferences.filepaths.save_version = 0
    data = [populate(s,src,sp) for s,src,sp in zip((first,second),sources,SOURCES)]
    need(len(bpy.data.scenes)==2 and set(first.objects).isdisjoint(second.objects)
         and len(bpy.data.objects)==37 and len(bpy.data.meshes)==37
         and len(bpy.data.libraries)==len(bpy.data.images)==len(bpy.data.texts)==0
         and len(bpy.data.actions)==len(bpy.data.cameras)==len(bpy.data.lights)==0
         and not first.world and not second.world and first.camera is None and second.camera is None,
         "cross-scene link or external asset")
    done = bpy.ops.wm.save_as_mainfile(filepath=OUTPUT,relative_remap=False,compress=False,copy=True)
    need(done=={"FINISHED"} and Path(OUTPUT).is_file() and Path(OUTPUT).stat().st_size < 8_000_000, "artifact not saved")
    print("WISTERIA_AUTHOR_RECEIPT",json.dumps(dict(output_sha256=filehash(Path(OUTPUT)),output_bytes=Path(OUTPUT).stat().st_size,
                                     pinned_blender_executable_sha256=BLENDER,scenes=data,
                                     no_master_opened=True,no_camera_or_render=True,external_links=0),ensure_ascii=False),flush=True)

if __name__ == "__main__":
    main()
