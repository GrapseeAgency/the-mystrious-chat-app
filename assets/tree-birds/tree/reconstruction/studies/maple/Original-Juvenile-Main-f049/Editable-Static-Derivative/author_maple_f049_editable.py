"""One-shot editable Blender derivative of the pinned neutral Maple main f49 GLB.

This script opens no .blend and evaluates no archived scene. Use an empty
factory session, the pin-matched Blender executable, and one scratch cwd.
"""
import bpy
from array import array
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

GLB_NAME = "Maple-R11-Original-Juvenile-f049.glb"
GLB_HASH = "3db5468b6aa0eeb8b523745abe50b85b3cf40b3ff7b28fef02d89225a052af6c"
BLENDER_SHA = "0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
OUT = "Maple-R11-Main-f049-Editable-Static-Derivative.blend"
PUBLISHED = "900e4b2edc9d0915729e3c4a7db3fd3ae0532f7b"
ROOT = "1c73bbb2b483902c68e1709e"
SCOPE = ("Editable static derivative from the published neutral Maple main f49 GLB. "
         "Not the original Blender master, evaluated tree, visible season, render, animation or app asset.")

def demand(ok, reason):
    if not ok:
        raise ValueError(reason)

def hashfile(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def strict_json(x):
    return json.dumps(x,separators=(",",":"),ensure_ascii=True,allow_nan=False)

def source_axes(p):
    # Blender inverse of the published right-handed glTF axis mapping.
    return p[0],-p[2],p[1]

def mapped_float_bytes(seq):
    a=array("f",seq)
    if sys.byteorder!="little":a.byteswap()
    return a.tobytes()

def read_glb(path):
    demand(path.name==GLB_NAME and path.is_file() and path.stat().st_size==313988,"input path/basename/length")
    b=path.read_bytes()
    demand(hashlib.sha256(b).hexdigest()==GLB_HASH,"source digest")
    demand(struct.unpack_from("<4sII",b)==(b"glTF",2,len(b)),"GLB header")
    js, jt=struct.unpack_from("<I4s",b,12)
    bl, bt=struct.unpack_from("<I4s",b,20+js)
    demand(jt==b"JSON" and bt==b"BIN\0" and 28+js+bl==len(b),"GLB chunks")
    d=json.loads(b[20:20+js]);raw=memoryview(b)[28+js:]
    demand(d["asset"]["version"]=="2.0" and d["asset"]["extras"]["original_clock_frame"]==49
           and d["asset"]["extras"]["original_scene"]=="Maple | Between the Lobes"
           and d["scene"]==0 and len(d["scenes"])==1 and d["scenes"][0]["nodes"]==list(range(55))
           and len(d["nodes"])==len(d["meshes"])==55 and d["buffers"]==[{"byteLength":bl}],"source scope")
    def readacc(i,n,typ,comp):
        a=d["accessors"][i]; v=d["bufferViews"][a["bufferView"]]
        fmt="<3f" if typ=="VEC3" else "<H"
        size=struct.calcsize(fmt)
        demand(a["type"]==typ and a["componentType"]==comp and v["buffer"]==0
               and v.get("byteStride",size)==size and a.get("byteOffset",0)==0
               and a["count"]==n and size*n==v["byteLength"],"unexpected accessor layout")
        o=v["byteOffset"]
        demand(0<=o and o%4==0 and o+size*n<=len(raw),"accessor out of range")
        return struct.iter_unpack(fmt,raw[o:o+size*n])
    out=[]; ids={}
    for i,node in enumerate(d["nodes"]):
        x=node["extras"]; oid=x["source_organ_id"]; pid=x["source_parent_id"]
        demand(set(node)=={"name","mesh","translation","extras"} and node["name"]=="Wood "+oid
               and len(oid)==24 and oid not in ids and node["mesh"]==i,"source object identity")
        ids[oid]=pid
        prim=d["meshes"][i]["primitives"]
        demand(len(prim)==1 and prim[0]["mode"]==4 and prim[0]["material"]==0
               and set(prim[0]["attributes"])=={"POSITION"},"mesh/material scope")
        pos=prim[0]["attributes"]["POSITION"]; idx=prim[0]["indices"]
        v=[source_axes(c) for c in readacc(pos,d["accessors"][pos]["count"],"VEC3",5126)]
        flat=[c[0] for c in readacc(idx,d["accessors"][idx]["count"],"SCALAR",5123)]
        demand(len(flat)%3==0 and all(0<=q<len(v) for q in flat) and
               all(math.isfinite(c) for q in v for c in q),"point and triangle domain")
        f=[tuple(flat[j:j+3]) for j in range(0,len(flat),3)]
        loc=source_axes(node["translation"])
        demand(len(loc)==3 and all(math.isfinite(x0) for x0 in loc),"source translation")
        out.append((node["name"],oid,pid,x,i,v,f,loc))
    demand([k for k,p in ids.items() if p is None]==[ROOT],"source root")
    for oid in ids:
        seen=set()
        while oid is not None:
            demand(oid in ids and oid not in seen,"source lineage")
            seen.add(oid); oid=ids[oid]
        demand(ROOT in seen,"source ancestry closure")
    demand(sum(len(q[5]) for q in out)==10080 and sum(len(q[6]) for q in out)==19940,"source totals")
    return d,out

def author(rows,asset):
    demand(bpy.app.version==(4,3,2) and bpy.app.background and not bpy.data.filepath,"unapproved Blender context")
    exe=Path(bpy.app.binary_path).resolve(strict=True)
    demand(hashfile(exe)==BLENDER_SHA,"unapproved Blender binary")
    cwd=Path.cwd()
    out=cwd/OUT
    demand(not out.exists() and not out.is_symlink(),"refusing overwrite or alias")
    demand(bpy.ops.wm.read_factory_settings(use_empty=True)=={"FINISHED"} and not bpy.data.filepath,"empty factory scene")
    demand(not bpy.data.objects and not bpy.data.meshes and not bpy.data.libraries,"unexpected initial state")
    sc=bpy.context.scene
    demand(len(bpy.data.scenes)==1,"extra initial scene")
    sc.name="Maple | Editable juvenile wood (static f49)"
    sc.world=None
    sc.camera=None
    sc.frame_start=49;sc.frame_end=49;sc.frame_set(49)
    sc.unit_settings.system="METRIC"
    sc.unit_settings.scale_length=1.0
    sc["study_scope"]=SCOPE
    sc["portable_source_sha256"]=GLB_HASH
    sc["portable_source_commit"]=PUBLISHED
    sc["author_main_frame"]=49
    sc["portable_asset_metadata_json"]=strict_json(asset["extras"])
    group=bpy.data.collections.new("Maple | Original juvenile wood surfaces")
    sc.collection.children.link(group)
    material=bpy.data.materials.new("Neutral source wood, flat faces")
    material.diffuse_color=(0.34,0.25,0.17,1.0)
    material.roughness=0.9
    material.metallic=0.0
    material.use_backface_culling=False
    for name,oid,pid,x,i,verts,faces,loc in rows:
        mesh=bpy.data.meshes.new("Mesh "+oid)
        # No weld, normal generation override, smoothing, tessellation or modifier.
        mesh.from_pydata(verts,[],faces,shade_flat=True)
        mesh.update()
        mesh.materials.append(material)
        mesh["source_organ_id"]=oid
        mesh["portable_mesh_index"]=i
        o=bpy.data.objects.new(name,mesh)
        group.objects.link(o)
        o.rotation_mode="XYZ";o.location=loc
        o["source_organ_id"]=oid
        o["source_parent_id"]=pid or ""
        o["source_parent_is_null"]=pid is None
        o["portable_mesh_index"]=i
        o["portable_node_metadata_json"]=strict_json(x)
        demand(o.name==name and mesh.name=="Mesh "+oid and o.type=="MESH"
               and o.parent is None and not o.constraints and not o.modifiers and not o.animation_data
               and tuple(o.location)==loc and tuple(o.rotation_euler)==(0.,0.,0.) and tuple(o.scale)==(1.,1.,1.)
               and tuple(o.delta_location)==(0.,0.,0.) and tuple(o.delta_scale)==(1.,1.,1.),"editable identity/transform")
        demand(json.loads(o["portable_node_metadata_json"])==x and len(mesh.vertices)==len(verts)
               and len(mesh.polygons)==len(faces) and all(not p.use_smooth for p in mesh.polygons),"point/face/metadata contract")
        coords=array("f",[0.])*3*len(verts)
        mesh.vertices.foreach_get("co",coords)
        demand(mapped_float_bytes(coords)==mapped_float_bytes(c for v in verts for c in v),"editable position bytes")
        demand(all(tuple(p.vertices)==f and p.material_index==0 for p,f in zip(mesh.polygons,faces)),
               "editable face index ordering")
    demand(len(group.objects)==len(sc.objects)==len(bpy.data.objects)==len(bpy.data.meshes)==55
           and not bpy.data.actions and not bpy.data.texts and not bpy.data.images and not bpy.data.libraries,
           "editable object closure or extraneous data")
    # The only two serialized path slots in the previous unshared scratch
    # candidate. Fill their full RNA capacity with benign bytes before assigning
    # the neutral relative value, so C strings cannot retain a private NUL tail.
    render_fill = "//"+"m"*1021
    sc.render.filepath=render_fill
    demand(sc.render.filepath==render_fill,"render filepath capacity changed")
    sc.render.filepath="//"
    demand(sc.render.filepath=="//","render filepath not neutral")
    file_spaces={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.browse_mode=="FILES" and space.params is not None:
                    file_spaces[space.as_pointer()]=space
    demand(len(file_spaces)==1,"unexpected factory file-browser inventory")
    for space in file_spaces.values():
        directory_fill=b"//"+b"m"*1087
        space.params.directory=directory_fill
        demand(space.params.directory==directory_fill,"file-browser directory capacity changed")
        space.params.directory=b"//"
        demand(space.params.directory==b"//","file-browser directory not neutral")
    # Avoid inherited metadata in the file browser thumbnail or any prior-save backup.
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type="NONE"
    bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
    status=bpy.ops.wm.save_as_mainfile(filepath=OUT,check_existing=False,compress=True,relative_remap=False,copy=True)
    demand(status=={"FINISHED"} and out.is_file() and 0<out.stat().st_size<2_000_000,"small derivative was not saved")
    return {"scope":SCOPE,"source_commit":PUBLISHED,"source_glb_sha256":GLB_HASH,"author_blender":"4.3.2",
            "author_executable_sha256":BLENDER_SHA,"original_master_opened":False,
            "objects":55,"vertices":10080,"triangles":19940,"presave_coordinates_and_face_indices_exact":True,
            "presave_metadata_and_transforms_exact":True,"original_parent_ids_are_metadata_only":True,
            "rna_neutralized_paths":["FileSelectParams.dir","Scene.r.pic"],"smoothing":False,"rendered":False,"whole_tree_evaluated":False,"cold_reopened":False,
            "blend_basename":OUT,"blend_bytes":out.stat().st_size,"blend_sha256":hashfile(out)}

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    demand(len(args)==1,"input arguments")
    d,rows=read_glb(Path(args[0]))
    print("MAPLE_EDITABLE_RECEIPT "+strict_json(author(rows,d["asset"])),flush=True)

if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError,IndexError,RuntimeError) as e:
        # Do not send exception path text to a portable receipt.
        print("MAPLE_EDITABLE_HOLD "+type(e).__name__,file=sys.stderr,flush=True)
        raise
