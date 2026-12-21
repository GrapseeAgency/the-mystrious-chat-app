"""Author an editable four-scene neutral collection from the pinned original age PLYs.

Run in an empty Blender 4.3.2 factory process:
  blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 17 \
    --python make_editable_wood_ages.py -- INPUT_DIR NEW_EMPTY_OUTPUT_DIR
No master is opened, and no native wood/season dependencies are evaluated.
"""
from array import array
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy

RUNTIME = "0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
PIN = "69e5974fa526a36b545ef02942f90bbd1b2764373a1b7d23cda67b191e0a0cf4"
MASTER = "ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
SOURCE_COMMIT = "97f68135fde6e3fef8f859fed245038a32be3acd"
FRAMES = (
    ("f0001", 1., 1, 374, 376),
    ("f0049", 49., 1, 374, 376),
    ("f0454", 454., 5, 597, 556),
    ("f0859-subframe", 859.2738037109375, 331, 16269, 14905),
)
OUT = "Yoshino-R11-Stored-Wood-Source-Age-Scenes.blend"

def need(condition, error):
    if not condition:
        raise ValueError(error)

def sha(content):
    return hashlib.sha256(content).hexdigest()

def encoded(value):
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()+b"\n"

def read_age(rec, expected, inputs):
    label,clock,no,nv,nf=expected
    name=f"Yoshino-R11-original-wood-age-{label}.ply.gz"
    need((rec["artifact"],rec["source_clock_frame"],rec["vertices"],rec["polygons"])==(name,clock,nv,nf),"wrong source age")
    zipdata=(inputs/name).read_bytes()
    need((len(zipdata),sha(zipdata))==(rec["gzip_bytes"],rec["gzip_sha256"]),"wrong compressed age bytes")
    payload=gzip.decompress(zipdata)
    need((len(payload),sha(payload))==(rec["ply_bytes"],rec["ply_sha256"]),"wrong raw age bytes")
    header=(
        f"ply\nformat binary_little_endian 1.0\ncomment Yoshino R11 original pre-modifier saved wood cages at authored clock anchor {clock}\n"
        f"element vertex {nv}\nproperty float x\nproperty float y\nproperty float z\n"
        f"element face {nf}\nproperty list uchar int vertex_indices\nproperty ushort source_part\nend_header\n"
    ).encode("ascii")
    need(payload.startswith(header),"unexpected PLY header")
    vertices=memoryview(payload)[len(header):len(header)+nv*12]
    face_by_role={}
    off=len(header)+nv*12
    observed_roles=[]
    for _ in range(nf):
        n=payload[off]
        need(n>=3,"bad source face")
        q=struct.unpack_from("<"+"i"*n+"H",payload,off+1)
        role=q[-1]
        if not observed_roles or role!=observed_roles[-1]:
            observed_roles.append(role)
        face_by_role.setdefault(role,[]).append(q[:-1])
        off+=1+4*n+2
    need(off==len(payload) and len(face_by_role)==len(observed_roles)==no,"face role coverage invalid")
    rows=rec["exact_exported_original_parts"]
    need(len(rows)==no and observed_roles==[p["source_part"] for p in rows],"original wood ID order/partition mismatch")
    start=0
    out=[]
    for p in rows:
        role,n,fc=p["source_part"],p["vertices"],p["polygons"]
        need(0<=role<1503 and start==p["vertex_start"] and 0<n<=nv-start,"invalid source role point range")
        vbytes=vertices[start*12:(start+n)*12]
        need(sha(vbytes)==p["saved_xyz_sha256"],"source role vertex bytes differ")
        faces=face_by_role[role]
        need(len(faces)==fc and all(start<=i<start+n for face in faces for i in face),
             "source face escapes original object range")
        out.append((p,bytes(vbytes),[tuple(i-start for i in f) for f in faces]))
        start+=n
    need(start==nv,"not all original vertices assigned")
    return out

def add_age(expected, rec, parts):
    label,clock,no,nv,nf=expected
    scene=bpy.data.scenes.new(f"Yoshino R11 | {label} | stored wood only")
    scene.use_fake_user=True
    scene.world=None
    scene["original_clock_coordinate_not_blender_timing"]=clock
    scene["scope"]="Independent stored pre-modifier wood source. No timeline pose, skin, terrain, organ placement or app."
    scene["original_axes"]="original XYZ Z-up, no recenter, rotation, unit conversion or rescale"
    scene["published_input_commit"]=SOURCE_COMMIT
    scene["original_master_sha256"]=MASTER
    scene["source_age_ply_sha256"]=rec["ply_sha256"]
    collection=bpy.data.collections.new(f"{label} | Original editable wood cages")
    scene.collection.children.link(collection)
    seen_n=seen_f=0
    for p,xyz,faces in parts:
        role=p["source_part"]
        display=f"{label} | {role:04d} | {p['source_object']}"
        mesh=bpy.data.meshes.new(f"{label} | mesh {role:04d}")
        mesh.from_pydata(tuple(struct.iter_unpack("<3f",xyz)),[],faces)
        obj=bpy.data.objects.new(display,mesh)
        collection.objects.link(obj)
        obj["original_source_part"]=role
        obj["original_source_object"]=p["source_object"]
        obj["original_absolute_key_name"]=p["saved_key_name"]
        obj["original_key_eval_time"]=p["anchor_eval_time"]
        obj["original_key_xyz_f32le_sha256"]=p["saved_xyz_sha256"]
        own=mesh.attributes.new("source_part","INT","FACE")
        own.data.foreach_set("value",array("i",[role])*len(faces))
        actual=array("f",[0.])*len(mesh.vertices)*3
        mesh.vertices.foreach_get("co",actual)
        need(actual.tobytes()==xyz,"Blender changed source coordinate bytes")
        need(len(mesh.polygons)==len(faces) and all(tuple(f.vertices)==faces[i] for i,f in enumerate(mesh.polygons)),
             "Blender changed source polygon loops")
        attrs=array("i",[0])*len(faces)
        own.data.foreach_get("value",attrs)
        need(all(i==role for i in attrs),"Blender did not retain source part labels")
        need(not obj.parent and len(obj.modifiers)==0 and len(mesh.materials)==0 and not obj.animation_data
             and tuple(obj.location)==(0.,0.,0.) and tuple(obj.scale)==(1.,1.,1.)
             and tuple(obj.rotation_euler)==(0.,0.,0.),"import silently changed role placement or added appearance")
        seen_n+=len(mesh.vertices)
        seen_f+=len(mesh.polygons)
    need((len(scene.objects),seen_n,seen_f)==(no,nv,nf),"incomplete editable age ownership")
    need(not scene.camera and not scene.world and not scene.animation_data,"invented timing or display resource")
    return scene, {"scene":scene.name,"source_clock_coordinate":clock,"input_ply_sha256":rec["ply_sha256"],
                   "editable_mesh_objects":no,"vertices":nv,"polygons":nf,
                   "original_vertex_bytes_polygon_loops_and_face_roles_verified_in_memory":True}

def main():
    argv=sys.argv[sys.argv.index("--")+1:]
    need(len(argv)==2 and bpy.app.background and bpy.app.version==(4,3,2)
         and sys.byteorder=="little","requires pinned offline Blender 4.3.2 factory authoring")
    with Path(bpy.app.binary_path).open("rb") as f:
        need(hashlib.file_digest(f,"sha256").hexdigest()==RUNTIME,"unrecognized Blender binary")
    need(not bpy.data.filepath and len(bpy.data.scenes)==1,"refuse to open or modify an existing project")
    inputs,dest=map(Path,argv)
    need(dest.is_dir() and not dest.is_symlink() and not any(dest.iterdir()),"output directory must be new and empty")
    raw=(inputs/"original-wood-age-anchors.receipt.json").read_bytes()
    need(sha(raw)==PIN,"wrong age input receipt")
    receipts=json.loads(raw)
    need(receipts["source_master_sha256"]==MASTER and len(receipts["frames"])==len(FRAMES),"wrong age input lineage")
    loaded=[read_age(rec,exp,inputs) for exp,rec in zip(FRAMES,receipts["frames"])]
    init=list(bpy.data.scenes)
    bpy.context.preferences.filepaths.save_version=0
    results=[add_age(exp,r,p) for exp,r,p in zip(FRAMES,receipts["frames"],loaded)]
    window=bpy.context.window
    need(window is not None,"cannot select primary stored age")
    window.scene=results[-1][0]
    for old in init:
        bpy.data.scenes.remove(old)
    # Remove automatically generated factory objects/objects outside authored layers.
    for o in list(bpy.data.objects):
        if not o.users_collection or not any(o.name in scene.objects for scene,_ in results):
            bpy.data.objects.remove(o,do_unlink=True)
    for collection in list(bpy.data.collections):
        if collection.users==0:
            bpy.data.collections.remove(collection)
    for group in (bpy.data.meshes,bpy.data.cameras,bpy.data.lights,bpy.data.worlds,bpy.data.materials):
        for item in list(group):
            if item.users==0:
                group.remove(item)
    need(len(bpy.data.scenes)==4 and len(bpy.data.objects)==sum(e[2] for e in FRAMES)
         and len(bpy.data.meshes)==sum(e[2] for e in FRAMES),"unplanned or missing object datablocks")
    need(not bpy.data.actions and not bpy.data.libraries and not bpy.data.cameras and not bpy.data.lights
         and not bpy.data.worlds and not bpy.data.materials,"unplanned authored resource")
    # Supported RNA only. Overwrite the full saved string slots with benign
    # bytes before assigning the short relative value, including the NUL tail.
    render_fill="//"+"m"*1021
    for scene,_ in results:
        scene.render.filepath=render_fill
        need(scene.render.filepath==render_fill,"render path RNA capacity changed")
        scene.render.filepath="//"
        need(scene.render.filepath=="//","render output path not neutral")
    file_spaces={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.browse_mode=="FILES" and space.params is not None:
                    file_spaces[space.as_pointer()]=space
    need(len(file_spaces)==1,"unexpected factory File Browser inventory")
    directory_fill=b"//"+b"m"*1087
    for space in file_spaces.values():
        space.params.directory=directory_fill
        need(space.params.directory==directory_fill,"file directory RNA capacity changed")
        space.params.directory=b"//"
        need(space.params.directory==b"//","file directory not neutral")
    bpy.context.preferences.filepaths.file_preview_type="NONE"
    bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
    result=dest/OUT
    need(bpy.ops.wm.save_as_mainfile(filepath=str(result),check_existing=False,compress=True,relative_remap=False,copy=True)=={"FINISHED"},"save did not finish")
    data=result.read_bytes()
    need(0<len(data)<=5_000_000 and data[:4]==b"\x28\xb5\x2f\xfd","unexpected editable artifact size or format")
    receipt={"artifact":{"name":OUT,"bytes":len(data),"sha256":sha(data)},
             "source_age_commit":SOURCE_COMMIT,"source_age_receipt_sha256":PIN,"native_master_opened":False,
             "authoring_blender_version":"4.3.2","authoring_executable_sha256":RUNTIME,
             "scenes":[r for _,r in results],"default_editor_scene":window.scene.name,
             "original_source_labels_retained":["original object","original face part index","original absolute KeyBlock"],
             "materials_present":False,
             "neutral_path_write":"Supported RNA only; receipt does not substitute for saved SDNA validation",
             "scope":"No source master, timeline, simulation, GN, mounted attachment, appearance, render, or app work; source geometry remains independently editable."}
    with (dest/"editable-wood-source-ages.receipt.json").open("xb") as f:
        f.write(encoded(receipt))
    print("YOSHINO_EDITABLE_AGE_SCENES_WRITTEN",json.dumps(receipt["artifact"],sort_keys=True),flush=True)

if __name__=="__main__":
    main()
