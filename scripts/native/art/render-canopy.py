"""Bake the Three.js GLB to an alpha-masked mobile canopy, not an app build."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
if len(args) != 2:
    raise SystemExit("Usage: blender -b -t 8 --python render-canopy.py -- input.glb output.png")
model, output = map(lambda p: str(Path(p).resolve()), args)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=model)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.use_denoising = False
scene.render.film_transparent = True
scene.render.resolution_x = 720
scene.render.resolution_y = 600
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = -1.05

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

# glTF's Y-up becomes Z-up in Blender, with its flower fronts facing -Y.
bpy.ops.object.camera_add(location=(0.105, -0.59, 0.078))
camera = bpy.context.object
aim(camera, (0.004, 0.025, 0.005))
camera.data.type = "ORTHO"
camera.data.ortho_scale = 0.395
camera.data.clip_start = 0.01
scene.camera = camera

def light(name, location, tint, power, size):
    data = bpy.data.lights.new(name, type="AREA")
    data.color, data.energy, data.shape, data.size = tint, power, "DISK", size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    aim(obj, (0, 0.02, 0))

light("Soft ivory daylight", (-0.24, -0.26, 0.24), (1, .87, .80), 10, .18)
light("Cool skylight", (.22, -.18, .13), (.72, .82, 1), 7, .25)
light("Fine petal rim", (.13, .19, .23), (1, .66, .73), 12, .21)
scene.render.filepath = output
bpy.ops.render.render(write_still=True)
