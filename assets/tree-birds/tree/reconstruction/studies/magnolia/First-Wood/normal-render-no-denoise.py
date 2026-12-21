"""Render only verified standalone f1258 subset, no native source master or Blender write."""
import hashlib,runpy
from pathlib import Path
import bpy
base=Path(__file__).resolve().parent
verify=base/"normal-verify.py"
def digest(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
assert digest(verify)=="7e5e3cb28352a6b388c46a3484c6ce8ae66210051ac9b35cfadca35b67c2b0f0"
runpy.run_path(str(verify))
input_file=base/"normal"/"Magnolia-First-Wood.blend"
assert digest(input_file)=="a9f9e207995b6667c2f696853e3d7883a9ed3949b9dfde57fb8eb861c3dae4f6"
s=bpy.context.scene
r=s.render
out=base/"normal"/"Magnolia-First-Wood.native.png"
assert not out.exists() and s.frame_current==1258 and r.engine=="CYCLES"
assert (r.resolution_x,r.resolution_y)==(1240,1180) and not r.film_transparent and not r.use_border
r.resolution_percentage=40
r.image_settings.file_format="PNG"
r.image_settings.color_mode="RGB"
r.image_settings.color_depth="8"
r.filepath=str(out)
r.threads_mode="FIXED"
r.threads=2
r.use_persistent_data=False
s.cycles.device="CPU"
s.cycles.samples=32
s.cycles.use_denoising=False
s.cycles.max_bounces=5
s.cycles.seed=29
assert bpy.ops.render.render(write_still=True)=={"FINISHED"}
assert 8192<out.stat().st_size<4*1024**2
assert digest(input_file)=="a9f9e207995b6667c2f696853e3d7883a9ed3949b9dfde57fb8eb861c3dae4f6"
print("MAGNOLIA_STILL",out.stat().st_size,digest(out),flush=True)
