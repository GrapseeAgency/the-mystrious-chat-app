"""Cinder Seal — Anuxeve's original brass, ash and ember motion plates.

Run in Blender 4.3+ as a regular Python authoring script. The saved scene holds
the editable mesh, lighting, materials and every authored pose. It does not
replace any input logic; it provides rear and front atmosphere for the native UI.
"""
import math
import random
import sys
from pathlib import Path
import bpy

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
random.seed(7641)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Cinder Seal • ember and brass"
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.cycles.transparent_max_bounces = 8
scene.render.threads_mode = 'FIXED'
scene.render.threads = 1
scene.render.resolution_x = 288
scene.render.resolution_y = 192
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.color_depth = '8'
scene.render.film_transparent = True
scene.view_settings.view_transform = 'AgX'
scene.frame_start, scene.frame_end = 1, 50
scene.timeline_markers.new("Impact · 0.83 s", frame=1)
scene.timeline_markers.new("Afterglow · 1.25 s loop", frame=21)

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

c_set = collection("00 · optical bench")
c_rear = collection("01 · atmosphere behind the type")
c_shaped = collection("02 · overlapping copper thread")
c_front = collection("03 · embers nearest the reader")

def move(obj, target):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    target.objects.link(obj)
    return obj

world = bpy.data.worlds.new("Warm studio")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (.20, .14, .085, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = .28
scene.world = world

def camera():
    data = bpy.data.cameras.new("Orthographic portrait optics")
    data.type, data.ortho_scale = 'ORTHO', 3.22
    cam = bpy.data.objects.new("Orthographic portrait optics", data)
    c_set.objects.link(cam)
    cam.location = (0, 0, 6)
    scene.camera = cam

def light(name, xy, rgb, watts, size):
    from mathutils import Vector
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.size, data.color = watts, size, rgb
    obj = bpy.data.objects.new(name, data)
    c_set.objects.link(obj); obj.location = (*xy, 3.3)
    obj.rotation_euler = (Vector((0, 0, 0)) - obj.location).to_track_quat('-Z', 'Y').to_euler()

camera()
light("Softbox · honey reflection", (-2.1, 2.5), (1.0, .63, .31), 130, 3.8)
light("Bounce · smoke blue", (2.6, -1.4), (.40, .70, .88), 82, 3.2)

def copper(name, lo, hi, strength):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    mat.diffuse_color = (*hi, 1)
    n = mat.node_tree.nodes; L = mat.node_tree.links
    p = n.get("Principled BSDF"); p.inputs["Metallic"].default_value = .65
    p.inputs["Roughness"].default_value = .30
    p.inputs["Emission Strength"].default_value = strength
    tex = n.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 19
    tex.inputs["Roughness"].default_value = .66
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .16
    ramp.color_ramp.elements[0].color = (*lo, 1)
    ramp.color_ramp.elements[1].position = .86
    ramp.color_ramp.elements[1].color = (*hi, 1)
    L.new(tex.outputs["Fac"], ramp.inputs[0])
    L.new(ramp.outputs[0], p.inputs["Base Color"])
    L.new(ramp.outputs[0], p.inputs["Emission Color"])
    return mat

gold = copper("Honey brass", (.23, .067, .023), (.96, .54, .19), .86)
ivory = copper("Pale ash", (.25, .16, .075), (1.0, .84, .57), .87)
rose = copper("Older red copper", (.135, .034, .017), (.65, .25, .097), .78)
blue = copper("Cool reflected steel", (.052, .14, .14), (.31, .67, .59), .71)

def glow(name, rgb, amt, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; n.clear(); L = m.node_tree.links
    coord = n.new("ShaderNodeTexCoord")
    distance = n.new("ShaderNodeVectorMath"); distance.operation = 'DISTANCE'
    distance.inputs[1].default_value = (.5, .5, 0)
    L.new(coord.outputs["UV"], distance.inputs[0])
    falloff = n.new("ShaderNodeMapRange"); falloff.interpolation_type = 'SMOOTHERSTEP'
    falloff.inputs["From Min"].default_value = .045
    falloff.inputs["From Max"].default_value = .48
    falloff.inputs["To Min"].default_value = amt
    falloff.inputs["To Max"].default_value = 0
    L.new(distance.outputs["Value"], falloff.inputs["Value"])
    tr = n.new("ShaderNodeBsdfTransparent")
    em = n.new("ShaderNodeEmission"); em.inputs[0].default_value = (*rgb, 1); em.inputs[1].default_value = strength
    mix = n.new("ShaderNodeMixShader"); output = n.new("ShaderNodeOutputMaterial")
    L.new(falloff.outputs["Result"], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], output.inputs["Surface"])
    return m

halo_gold = glow("Gold stardust · smooth opacity", (.66, .235, .06), .38, 1.15)
halo_blue = glow("Teal stardust · smooth opacity", (.06, .33, .33), .30, .84)

def plane(name, material, target):
    bpy.ops.mesh.primitive_plane_add(size=1)
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(material)
    return move(ob, target)

def ribbon(name, r, start, arc, width, ripple, material, z):
    coords, polys = [], []
    segments = 52
    for s in range(segments + 1):
        f = s / segments
        a = start + arc * f
        mid = r + .052 * math.sin(2.0 * a + ripple) + .022 * math.cos(8 * a - ripple)
        taper = .10 + .90 * math.pow(max(0, math.sin(math.pi * f)), .8)
        for border in (-1, 1):
            v = mid + width * taper * .5 * border
            coords.append((math.cos(a) * v, math.sin(a) * v * .63,
                           z + .047 * math.sin(a - .45) + border * width * .6))
        if s:
            q = (s - 1) * 2
            polys.append((q, q + 1, q + 3, q + 2))
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(coords, [], polys); mesh.update()
    ob = bpy.data.objects.new(name, mesh); c_shaped.objects.link(ob); mesh.materials.append(material)
    for p in mesh.polygons: p.use_smooth = True
    return ob

ribbons = []
for i, (r, start, arc, width, ripple, mat, z) in enumerate([
    (.52, -1.78, 2.4, .025, 0.3, ivory, .1),
    (.59, .44, 2.8, .023, 1.1, gold, .14),
    (.71, 1.55, 2.65, .031, 2.3, rose, -.1),
    (.83, -.92, 2.38, .020, 1.8, gold, -.14),
    (.92, 2.77, 1.47, .024, 2.8, blue, -.18),
    (1.02, .66, 1.25, .014, .8, ivory, -.29),
    (1.16, -.57, 1.20, .018, 1.6, rose, -.23),
    (1.09, 3.33, 1.75, .014, 1.1, gold, -.24),
    (.72, -.78, .71, .014, 1.9, blue, .22),
]):
    ribbons.append(ribbon(f"Thread {i+1:02}", r, start, arc, width, ripple, mat, z))

motes = []
for i in range(29):
    angle = i * 2.399963 + random.uniform(-.145, .145)
    size = random.uniform(.009, .026) * (1.25 if i % 8 == 0 else 1)
    dst = random.uniform(.60, 1.29)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
    chip = bpy.context.object; chip.name = f"Ash flake {i+1:02}"
    chip.data.materials.append([gold, ivory, rose, blue][i % 4]); move(chip, c_front)
    cloud = plane(f"Diffraction veil {i+1:02}", halo_blue if i % 6 == 3 else halo_gold, c_rear) if i % 3 == 0 else None
    motes.append((angle, size, dst, chip, cloud))

def mix(a, b, p): return a + (b - a) * p
def open_curve(p): return 1 - (1 - p) ** 3
def key(obj, f, names):
    for name in names:
        obj.keyframe_insert(data_path=name, frame=f)

for f in range(1, 51):
    intro = f <= 20
    t = (f-1)/19 if intro else (f-21)/30
    phase = 2 * math.pi * t
    eased = open_curve(t)
    for i, ob in enumerate(ribbons):
        bias = (-1) ** i
        rw = .65 + .20 * (1 + math.sin(phase + .39 * i)) if not intro else min(1, 8*t) * (1 - .36 * t)
        scl = mix(.38, 1.11, eased) if intro else (.90 + .045 * math.sin(phase + .38*i))
        ob.scale = (max(.0001, scl * rw), max(.0001, scl * rw), 1)
        ob.rotation_euler = (.05 * math.sin(phase + i), .09 * math.cos(phase + i),
                             bias * mix(-.51, .39, eased) if intro else bias * .22 + .10 * math.sin(phase + i*.3))
        ob.location.z = .017 * i
        key(ob, f, ("scale", "rotation_euler", "location"))
    for i, (a, size, dst, chip, cloud) in enumerate(motes):
        lag = .11 * ((i * 7) % 13) / 12
        q = max(0, min(1, (t - lag) / (1 - lag))) if intro else t
        lift = open_curve(q)
        rad = mix(.12 + .05 * i/28, dst, lift) if intro else dst * (.81 + .06 * math.cos(phase + a))
        theta = a + (mix(.56, -.18, lift) if intro else -.18 + .12 * math.sin(phase + i*.56))
        twinkle = (min(1, q * 13) * (1 - .72 * q ** 2)) if intro else .54 + .40 * math.cos(phase + i * 1.3)
        x = math.cos(theta) * rad
        y = math.sin(theta) * rad * .62 - (q*q*.10 if intro else .037 * math.sin(phase + i * .6))
        chip.location = (x, y, .28 + .013 * i)
        chip.rotation_euler = (.28 + i * .31, .90 * math.sin(phase + a), a + phase)
        chip.scale = (max(.00008, size * twinkle * 1.70), max(.00008, size * twinkle * .51), max(.00008, size * twinkle * .67))
        key(chip, f, ("location", "rotation_euler", "scale"))
        if cloud:
            cloud.location = (x, y, -.47)
            s = max(.0001, size * (4.1 + 1.4 * tri) * twinkle) if (tri := (1 + math.cos(phase + a))*.5) else max(.0001, size * 4.1 * twinkle)
            cloud.scale = (s, s, 1)
            key(cloud, f, ("location", "scale"))

scene["AnuxeveProvenance"] = "Original Blender-generated geometry, animated poses, metal materials and optical transparency. No imported source footage, names or chat content."
scene["PlateBands"] = "Frames 1–20: input-triggered impact. Frames 21–50: afterglow loop. The app handles tap, drag, audio and permissions separately."
scene.frame_set(7)
scene.render.filepath = "//plates/cinder-"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Cinder-Seal.blend"), compress=True)
