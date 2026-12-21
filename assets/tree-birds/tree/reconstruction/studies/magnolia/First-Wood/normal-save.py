"""Convert the proven compact appendable scene to normal-open, not the full original."""
import hashlib, json, os, runpy
from pathlib import Path
import bpy
base=Path(__file__).resolve().parent
cold=base/"cold.py"
assert hashlib.sha256(cold.read_bytes()).hexdigest()=="b1fef8af7304321baed28c01186515b8ffe8d8107dea9a6b6fa6ffa4210457dc"
stage=runpy.run_path(str(cold))
m=stage["m"]
old=base/"artifact"/m.BLEND
assert Path(bpy.data.filepath).resolve()==old and m.digest(old)=="c9023d365e3bc3da8b9951d24619883eab978683997d6fc94e7ccd3f13ce732f"
normal=base/"normal"
file=normal/m.BLEND
assert normal.is_dir() and not list(normal.iterdir())
s=bpy.data.scenes[m.SHOT]
assert bpy.context.window.scene==s and bpy.context.scene==s and s.frame_current==1258
areas=[a for screen in bpy.data.screens for a in screen.areas if a.type=="VIEW_3D"]
for area in areas:
 space=area.spaces.active
 if space.region_3d:
  space.region_3d.view_perspective="CAMERA"
  space.region_3d.view_camera_zoom=9.0
s.render.filepath="//Magnolia-First-Wood.png"
assert bpy.ops.wm.save_as_mainfile(filepath=str(file),check_existing=False,compress=True,copy=True)=={"FINISHED"}
assert 8192<file.stat().st_size<20*1024**2
receipt=json.loads((base/"artifact"/m.JSON).read_text())
receipt.update(byte_length=file.stat().st_size,edit_SHA256=m.digest(file),
               packaging="standalone; native default scene bound on save",canonical_compact_input_SHA256=m.digest(old))
with (normal/m.JSON).open("x",encoding="utf-8") as f:
 json.dump(receipt,f,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":"));f.write("\n")
print("MAGNOLIA_STANDALONE_WRITTEN",file.stat().st_size,m.digest(file),m.digest(normal/m.JSON),len(areas),flush=True)
