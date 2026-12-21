"""Author one independent mature Yoshino Blender reference from published original wood endpoints.

Run with the signed Blender 4.3.2 factory executable and auto-exec off:
    blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 17 \
        --python make_editable_mature_wood.py -- INPUT_DIR NEW_EMPTY_OUTPUT_DIR
The input is the original neutral PLY and receipt, never a source master.
"""
from array import array
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

import bpy

RUNTIME="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
COMMIT="46bd11f602bcb2717f8701a71c013f18f5c17d5c"
GZ_PLY="Yoshino-R11-wood-scaffold-saved-endpoints.ply.gz"
GZ_RECEIPT="wood-scaffold-saved-endpoints.receipt.json.gz"
PINS={
    GZ_PLY:(1843389,"7f3a909530c2396caabe59625ead38d14ae0d7520f9a2b48c5ac5c63a40c685a",
            3494120,"45b48925ac520e703c5589b9c5a746fd8d46e094130ea0ec729d5303133d0aa4"),
    GZ_RECEIPT:(74924,"bb0a8abed76b8ebe3a708365b92dbf049243e53a2d6d73ccb877363a7b7485d1",
                663517,"dd34181bc60eb8f4b68cec39bbd74205138e844b8419e0fd6c7bcc4d9e13152f"),
}
NV,NF,PARTS=116419,108157,1503
OUT="Yoshino-R11-Mature-Wood-Saved-Endpoints-Editable.blend"
SCENE="Yoshino R11 | mature stored wood endpoints"
FAMILY={"TRUNK":1,"B01":209,"B02":287,"B03":332,"B04":186,"B05":129,"B06":236,"B07":57,"B08":66}

def need(ok,why):
    if not ok:
        raise ValueError(why)

def sha(x):
    return hashlib.sha256(x).hexdigest()

def resource(directory,name):
    a,az,b,bz=PINS[name]
    encoded=(directory/name).read_bytes()
    need((len(encoded),sha(encoded))==(a,az),"wrong published mature source bytes")
    payload=gzip.decompress(encoded)
    need((len(payload),sha(payload))==(b,bz),"wrong decompressed mature source bytes")
    return payload

def family(name):
    if name=="TRUNK":
        return name
    m=re.fullmatch(r"(B0[1-8])(?:\..+)?",name)
    need(m is not None,"unadmitted original source name prefix")
    return m[1]

def parse(directory):
    receipt=json.loads(resource(directory,GZ_RECEIPT))
    ply=resource(directory,GZ_PLY)
    need(receipt["source_master_sha256"]==MASTER and receipt["source_collection"]=="01 Woody organs"
         and receipt["admitted_actors"]==PARTS and not receipt["held_actors"]
         and receipt["absolute_key_local_action_summary"]["latest_recorded_end_keyframe"]==1320.0,
         "wrong original wood lineage")
    h=("ply\nformat binary_little_endian 1.0\ncomment Yoshino R11 exact saved wood KeyBlock endpoints; original XYZ\n"
       f"element vertex {NV}\nproperty float x\nproperty float y\nproperty float z\n"
       f"element face {NF}\nproperty list uchar int vertex_indices\nproperty ushort source_part\nend_header\n").encode()
    need(ply.startswith(h),"wrong original mature PLY header")
    points=memoryview(ply)[len(h):len(h)+12*NV]
    off=len(h)+12*NV
    by_role={}
    seen=[]
    for _ in range(NF):
        n=ply[off]
        need(n>=3,"wrong polygon loop")
        row=struct.unpack_from("<"+"i"*n+"H",ply,off+1)
        role=row[-1]
        if not seen or seen[-1]!=role:
            seen.append(role)
        by_role.setdefault(role,[]).append(row[:-1])
        off+=1+4*n+2
    need(off==len(ply) and seen==list(range(PARTS)),"original face ownership incomplete or not ordered")
    roles=receipt["source_parts_in_face_part_index_order"]
    names=[p["source_object"] for p in roles]
    need(len(roles)==len(set(names))==PARTS and Counter(map(family,names))==FAMILY,"wrong source object inventory")
    loaded=[]
    start=0
    for i,p in enumerate(roles):
        n=p["vertex_count"]
        need(start==p["vertex_start_zero_based"] and 0<n<=NV-start,"incorrect original role vertex span")
        v=bytes(points[12*start:12*(start+n)])
        need(sha(v)==p["last_saved_key_xyz_sha256"],"original part XYZ digest mismatch")
        faces=by_role[i]
        need(len(faces)==p["polygon_count"] and all(start<=j<start+n for f in faces for j in f),
             "cross-owner original PLY loop")
        loaded.append((i,p,v,[tuple(j-start for j in f) for f in faces]))
        start+=n
    need(start==NV,"original PLY points not fully attributed")
    return loaded

def neutralize_saved_ui_paths(scene):
    # Supported stock RNA setters, not raw file editing. Write benign bytes
    # to the complete capacity first so the short setting leaves no private tail.
    render_fill="//"+"m"*1021
    scene.render.filepath=render_fill
    need(scene.render.filepath==render_fill,"render path capacity changed")
    scene.render.filepath="//"
    need(scene.render.filepath=="//","render path is not relative")
    file_spaces={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.browse_mode=="FILES" and space.params is not None:
                    file_spaces[space.as_pointer()]=space
    need(len(file_spaces)==1,"unexpected factory File Browser inventory")
    for space in file_spaces.values():
        fill=b"//"+b"m"*1087
        space.params.directory=fill
        need(space.params.directory==fill,"File Browser directory capacity changed")
        space.params.directory=b"//"
        need(space.params.directory==b"//","File Browser directory is not relative")
    prefs=bpy.context.preferences.filepaths
    prefs.save_version=0
    prefs.file_preview_type="NONE"
    prefs.use_auto_save_temporary_files=False

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    need(len(args)==2 and bpy.app.background and bpy.app.version==(4,3,2) and sys.byteorder=="little",
         "requires pinned factory Blender 4.3.2")
    with Path(bpy.app.binary_path).open("rb") as f:
        need(hashlib.file_digest(f,"sha256").hexdigest()==RUNTIME,"unrecognized authoring executable")
    need(not bpy.data.filepath and len(bpy.data.scenes)==1,"refuse to open or overwrite an existing project")
    inputs,dest=map(Path,args)
    need(dest.is_dir() and not dest.is_symlink() and not any(dest.iterdir()),"new output directory required")
    roles=parse(inputs)
    initial=list(bpy.data.scenes)
    scene=bpy.data.scenes.new(SCENE)
    scene.use_fake_user=True
    scene.world=None
    scene["scope"]="Original stored final local wood KeyBlock cages only; no common authored pose or evaluated crown."
    scene["coordinate_basis"]="authored Blender XYZ, Z-up, unchanged basis and scale"
    scene["source_ply_sha256"]=PINS[GZ_PLY][3]
    scene["source_receipt_sha256"]=PINS[GZ_RECEIPT][3]
    scene["published_neutral_source_commit"]=COMMIT
    scene["latest_distinct_local_endpoint_not_scene_timing"]=1320
    collections={}
    for group in FAMILY:
        coll=bpy.data.collections.new(group+" | Original wood name family")
        scene.collection.children.link(coll)
        collections[group]=coll
    nv=nf=0
    for role,p,xyz,faces in roles:
        name=p["source_object"]
        group=family(name)
        mesh=bpy.data.meshes.new(f"Mature original part {role:04d}")
        mesh.from_pydata(tuple(struct.iter_unpack("<3f",xyz)),[],faces)
        obj=bpy.data.objects.new(f"{role:04d} | {name}",mesh)
        collections[group].objects.link(obj)
        obj["original_source_part"]=role
        obj["original_source_object"]=name
        obj["original_absolute_key_name"]=p["last_saved_key"]
        obj["original_key_xyz_f32le_sha256"]=p["last_saved_key_xyz_sha256"]
        obj["original_local_endpoint_control_frame"]=p["last_eval_time_control"][0]
        obj["original_local_endpoint_eval_time"]=p["last_eval_time_control"][1]
        own=mesh.attributes.new("source_part","INT","FACE")
        own.data.foreach_set("value",array("i",[role])*len(faces))
        actual=array("f",[0.])*len(mesh.vertices)*3
        mesh.vertices.foreach_get("co",actual)
        need(actual.tobytes()==xyz,"Blender altered original XYZ")
        need(len(mesh.polygons)==len(faces) and all(tuple(face.vertices)==faces[i] for i,face in enumerate(mesh.polygons)),
             "Blender altered original polygon loops")
        owners=array("i",[0])*len(faces)
        own.data.foreach_get("value",owners)
        need(all(x==role for x in owners),"original face labels lost")
        need(not obj.parent and not obj.animation_data and not len(obj.modifiers) and not len(mesh.materials)
             and tuple(obj.location)==(0.,0.,0.) and tuple(obj.rotation_euler)==(0.,0.,0.) and tuple(obj.scale)==(1.,1.,1.),
             "unexpected parenting, deformation, timing, material or placement")
        nv+=len(mesh.vertices)
        nf+=len(mesh.polygons)
    need((len(scene.objects),nv,nf)==(PARTS,NV,NF) and {k:len(c.objects) for k,c in collections.items()}==FAMILY,
         "editable mature owner inventory differed")
    need(not scene.camera and not scene.world and not scene.animation_data,"invented camera or timing")
    w=bpy.context.window
    need(w is not None,"cannot select editable mature scene")
    w.scene=scene
    for old in initial:
        bpy.data.scenes.remove(old)
    for obj in list(bpy.data.objects):
        if obj.name not in scene.objects:
            bpy.data.objects.remove(obj,do_unlink=True)
    for c in list(bpy.data.collections):
        if c.users==0:
            bpy.data.collections.remove(c)
    for group in (bpy.data.meshes,bpy.data.cameras,bpy.data.lights,bpy.data.worlds,bpy.data.materials):
        for item in list(group):
            if item.users==0:
                group.remove(item)
    need(len(bpy.data.scenes)==1 and len(bpy.data.objects)==len(bpy.data.meshes)==PARTS and
         not bpy.data.actions and not bpy.data.libraries and not bpy.data.cameras and not bpy.data.lights
         and not bpy.data.worlds and not bpy.data.materials,"unexpected saved resources")
    neutralize_saved_ui_paths(scene)
    target=dest/OUT
    need(bpy.ops.wm.save_as_mainfile(filepath=str(target),check_existing=False,compress=True,relative_remap=False,copy=True)=={"FINISHED"},
         "mature derivative save did not finish")
    need(0<target.stat().st_size<=10_000_000,"mature editable derivative size outside approval")
    data=target.read_bytes()
    need(data[:4]==b"\x28\xb5\x2f\xfd","wrong native compression")
    receipt={"artifact":{"name":OUT,"bytes":len(data),"sha256":sha(data)},
             "published_source_commit":COMMIT,"canonical_ply_sha256":PINS[GZ_PLY][3],"canonical_receipt_sha256":PINS[GZ_RECEIPT][3],
             "source_master_opened":False,"authoring_blender_version":"4.3.2","authoring_executable_sha256":RUNTIME,
             "scene":SCENE,"editable_original_parts":PARTS,"vertices":NV,"polygons":NF,"name_family_editor_groups":FAMILY,
             "group_scope":"Prefix-based editor organization only; no branch parenting or changed placements",
             "xyz_polygons_and_local_face_provenance_verified_presave":True,
             "scope":"Stored final local endpoints only. No common native frame, full tree, foliage, physical seats, terrain, materials, render or app readiness."}
    with (dest/"editable-mature-wood.receipt.json").open("x") as f:
        json.dump(receipt,f,indent=2,sort_keys=True)
        f.write("\n")
    print("YOSHINO_EDITABLE_MATURE_WRITTEN",json.dumps(receipt["artifact"],sort_keys=True),flush=True)
if __name__=="__main__":
    main()
