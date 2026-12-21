"""Author/save one clean material-only factory derivative after exact RNA gates."""
import bpy, hashlib, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_independent_branchlet_material import build_branchlet_material
argv=sys.argv[sys.argv.index("--")+1:]
assert len(argv)==2 and bpy.app.background
inp,out=map(Path,argv)
assert out.is_dir() and not any(out.iterdir()) and not out.is_symlink()
assert not bpy.data.filepath
bpy.ops.wm.read_factory_settings(use_empty=True)
mat,clock=build_branchlet_material(inp)
mat.use_fake_user=True
sc=bpy.context.scene
sc.name="Yoshino R11 | original branchlet material library"
sc.world=None
sc.frame_start=clock["original_frame_start"]
sc.frame_end=clock["original_frame_end"]
sc.render.fps=clock["fps"]
sc.render.fps_base=clock["fps_base"]
sc["scope"]="Original detached-material source only; unassigned, no branch geometry and no render parity."
assert len(bpy.data.scenes)==len(bpy.data.materials)==len(bpy.data.node_groups)==len(bpy.data.actions)==1
assert not bpy.data.objects and not bpy.data.meshes and not bpy.data.libraries
sc.render.filepath="//"+"m"*1021
assert sc.render.filepath=="//"+"m"*1021
sc.render.filepath="//"
spaces={}
for screen in bpy.data.screens:
    for area in screen.areas:
        for sp in area.spaces:
            if sp.type=="FILE_BROWSER" and sp.browse_mode=="FILES" and sp.params is not None:
                spaces[sp.as_pointer()]=sp
assert len(spaces)==1
for sp in spaces.values():
    sp.params.directory=b"//"+b"m"*1087
    assert sp.params.directory==b"//"+b"m"*1087
    sp.params.directory=b"//"
    assert sp.params.directory==b"//"
preferences=bpy.context.preferences.filepaths
preferences.save_version=0
preferences.file_preview_type="NONE"
preferences.use_auto_save_temporary_files=False
target=out/"Yoshino-R11-Detached-Branchlet-Material-Library.blend"
assert bpy.ops.wm.save_as_mainfile(filepath=str(target),check_existing=False,compress=True,relative_remap=False,copy=True)=={"FINISHED"}
data=target.read_bytes()
assert 0<len(data)<=2_000_000 and data[:4]==b"\x28\xb5\x2f\xfd"
r={"artifact":{"name":target.name,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()},
   "portable_source_sha256":"af2122140a502d66c369b0e6a0eb0ad293b870332351b251f34f9346cdc9f053","clock":clock,
   "graph_nodes_links":[[35,43],[86,120]],"exact_keys":30,"presave_rna_and_bez_handle_checks_passed":True,
   "scope":"Unassigned source material only, no original/native append, geometry, render or parity claim."}
with (out/"branchlet-material-library.receipt.json").open("x") as f:json.dump(r,f,indent=2,sort_keys=True);f.write("\n")
print("YOSHINO_MATERIAL_LIBRARY_WRITTEN",r["artifact"],flush=True)
