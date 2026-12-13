"""Follow one attached, living shoot in A Flower Opens. Never save the scene.
blender -b Yoshino-A-Flower-Opens.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/branch.py -- Proof/Studio
"""
import sys,time
from pathlib import Path
import bpy
out=Path(sys.argv[sys.argv.index("--")+1]).resolve()
out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
assert scene.get("pedicel_hubs") and scene.frame_end==1702
scene.camera=bpy.data.objects["Yoshino | two summers"]
assert scene.camera.get("same_wood")
for ob in bpy.data.collections["C | Pedicel and flower templates"].objects:
    assert ob.modifiers[0].render_levels==1
scene.render.resolution_x=432
scene.render.resolution_y=324
scene.render.resolution_percentage=100
scene.render.use_persistent_data=True
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGB"
scene.cycles.samples=4
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=1
for f in (1327,1391,1403,1456,1522,1567,1623,1702):
    start=time.monotonic()
    scene.frame_set(f)
    scene.render.filepath=str(out/f"tip-{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("SHOOT", f, round(time.monotonic()-start,2),flush=True)
