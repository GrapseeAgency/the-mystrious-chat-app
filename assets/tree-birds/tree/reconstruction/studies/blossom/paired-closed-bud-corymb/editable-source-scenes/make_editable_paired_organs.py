"""Author two original local template scenes in a fresh stock Blender 4.3.2 process."""
from array import array
import hashlib,json
from pathlib import Path
import struct,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paired_organs_inputs import inputs, need, sha, OUT, MASTER, BUD_COMMIT, BLOOM_COMMIT
import bpy
RUNTIME="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    need(len(args)==3 and bpy.app.background and bpy.app.version==(4,3,2) and sys.byteorder=="little","wrong factory authoring runtime")
    with Path(bpy.app.binary_path).open("rb") as f:
        need(hashlib.file_digest(f,"sha256").hexdigest()==RUNTIME,"unrecognized Blender binary")
    need(not bpy.data.filepath and len(bpy.data.scenes)==1,"refuse existing .blend")
    bud,bloom,dest=map(Path,args)
    need(dest.is_dir() and not dest.is_symlink() and not any(dest.iterdir()),"require new empty output")
    init=list(bpy.data.scenes); results=[]
    bpy.context.preferences.filepaths.save_version=0
    for spec,xyz,faces in inputs(bud,bloom):
        scene,name,bank,idx,_,_,pin,nv,nf,*_=spec
        sc=bpy.data.scenes.new(scene); sc.use_fake_user=True; sc.world=None
        sc["scope"]="Stored detached local template, not evaluated appearance, attachment or a timeline."
        col=bpy.data.collections.new(bank); sc.collection.children.link(col)
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(tuple(struct.iter_unpack("<3f",xyz)),[],faces)
        obj=bpy.data.objects.new(name,mesh); col.objects.link(obj)
        obj["original_source_template"]=name; obj["original_template_bank"]=bank; obj["original_template_bank_index"]=idx
        obj["original_template_ply_sha256"]=pin
        obj["authored_same_station_not_applied"]="raw row 2; young spur 43; internode 5"
        actual=array("f",[0.])*nv*3;mesh.vertices.foreach_get("co",actual)
        need(actual.tobytes()==xyz and len(mesh.polygons)==nf and
             all(tuple(p.vertices)==faces[i] for i,p in enumerate(mesh.polygons)),"original template geometry changed")
        need(not obj.parent and not obj.animation_data and not len(obj.modifiers) and not len(mesh.materials)
             and tuple(obj.location)==(0.,0.,0.) and tuple(obj.rotation_euler)==(0.,0.,0.) and tuple(obj.scale)==(1.,1.,1.),"unexpected transform or appearance")
        results.append((sc,{"scene":scene,"original_bank":bank,"original_bank_index":idx,"input_ply_sha256":pin,"vertices":nv,"polygons":nf}))
    window=bpy.context.window
    need(window is not None,"factory window unavailable")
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
    need(len(bpy.data.scenes)==len(bpy.data.objects)==len(bpy.data.meshes)==2,"unplanned saved IDs")
    need(not bpy.data.actions and not bpy.data.libraries and not bpy.data.cameras and not bpy.data.lights
         and not bpy.data.worlds and not bpy.data.materials,"unplanned studio/appearance IDs")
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
    target=dest/OUT
    need(bpy.ops.wm.save_as_mainfile(filepath=str(target),check_existing=False,compress=True,relative_remap=False,copy=True)=={"FINISHED"},"could not save derivative")
    data=target.read_bytes()
    need(0<len(data)<=2_000_000 and data[:4]==b"\x28\xb5\x2f\xfd","invalid compressed derivative")
    receipt={"artifact":{"name":OUT,"bytes":len(data),"sha256":sha(data)},"scenes":[r for _,r in results],
             "original_master_sha256":MASTER,"bud_commit":BUD_COMMIT,"bloom_commit":BLOOM_COMMIT,
             "authored_station":{"row":2,"spur":43,"internode":5,"applied":False},"author_executable_sha256":RUNTIME,
             "scope":"Two original detached editable template cages only. No placed occurrence, interpolation, material assignment, runtime, or timeline."}
    with (dest/"editable-paired-organs.receipt.json").open("x") as f: json.dump(receipt,f,indent=2,sort_keys=True); f.write("\n")
    print("YOSHINO_EDITABLE_PAIRED_ORGANS_WRITTEN",json.dumps(receipt["artifact"],sort_keys=True),flush=True)
if __name__=="__main__":
    main()
