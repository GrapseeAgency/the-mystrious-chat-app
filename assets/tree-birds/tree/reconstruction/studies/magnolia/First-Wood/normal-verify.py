"""Only the 14.45 MB Magnolia study, in a fresh Blender process; no render."""
import hashlib,importlib.util,json
from pathlib import Path
import bpy
base=Path(__file__).resolve().parent
cap=base/"capture.py"
assert hashlib.sha256(cap.read_bytes()).hexdigest()=="253633fd77baad356e7a7206e6a26cf0ead696d1562034d4aee03b75602140f2"
spec=importlib.util.spec_from_file_location("magnolia_r20_capture",cap)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
assert m.digest("/proc/self/exe")==m.EXEC_SHA and bpy.app.version==(4,3,2)
assert bpy.context.scene is not None and bpy.context.scene.name==m.SHOT and bpy.context.window.scene==bpy.context.scene, "default file open did not select authored scene"
assert bpy.context.scene.frame_current==1258, "default frame not f1258"
assert set(bpy.data.scenes.keys())=={m.SHOT} and bpy.context.scene.camera.name.startswith("Captured | ")
m.verify(base/"normal")
expected={
 "grass_ground_diff_2k.jpg":[3787330,"4272bddc71a7fa659d1deeb13a9df8c42e68a5ac8cde7523187e4a081e028258"],
 "grass_ground_disp_1k.jpg":[732755,"7363f35a24809de03f965ca6afaf1786722473c5155b16548cd3f04ea25b3a95"],
 "meadow_2_2k.hdr":[6280107,"18155b1114a567d3abcae29a89a4e8c12cb56fcda1edbb107fa79137f9a673f2"],
}
render_images=[im for im in bpy.data.images if im.source in {"FILE","MOVIE","SEQUENCE","TILED"}]
assert {im.name for im in render_images}==set(expected)
for im in render_images:
 assert len(im.packed_files)==1 and im.packed_file is not None
 raw=im.packed_file.data
 assert [len(raw),hashlib.sha256(raw).hexdigest()]==expected[im.name]
actions=set(bpy.data.actions)
owners=bpy.data.user_map(subset=actions)
assert len(actions)==5 and set(owners)==actions
attach={}
for action,things in owners.items():
 assert things and all(x.bl_rna.identifier in {"ShaderNodeTree","Material","World"} for x in things)
 attach[action.name]=[[x.bl_rna.identifier,x.name] for x in sorted(things,key=lambda x:x.name)]
assert len(bpy.data.objects)==22 and len(bpy.data.meshes)==7 and len(bpy.data.materials)==12
assert len(bpy.data.worlds)==1 and len(bpy.data.cameras)==1 and len(bpy.data.lights)==3
assert not bpy.data.libraries and not bpy.data.movieclips
print("NORMAL_COLD_CLOSURE",json.dumps({"packed_SHA256":expected,"asset_actions":attach,"ids":[22,7,12,1,1,3]},sort_keys=True))
