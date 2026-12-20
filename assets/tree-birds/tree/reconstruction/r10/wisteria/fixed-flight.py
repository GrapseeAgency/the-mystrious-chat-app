"""No-save R10 Wisteria flight proof on the exact editable R9 Blender master.

blender -b --disable-autoexec wisteria.blend -t 4 --python-exit-code 17 \
  --python fixed-flight.py -- fit OUT
blender -b --disable-autoexec wisteria.blend -t 4 --python-exit-code 17 \
  --python fixed-flight.py -- stills OUT
blender -b --disable-autoexec wisteria.blend -t 4 --python-exit-code 17 \
  --python fixed-flight.py -- movie OUT

Use a dedicated output directory. No .blend save, original light/art/keys unchanged.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

SHA = "b46a87e60edb7032f768e84161f7a4c26959bd7b4a16fbe096b873d0ff2401e7"
SCENE = "Ochiba • Japanese wisteria"
BRANCH = "A · arm2.side0"
BIRD = "Fujidana · Mejiro · "
VISIBLE = range(708, 763)
STILLS = (708, 714, 719, 726, 748, 751, 756, 762)
RAYS = (708, 711, 714, 716, 719, 726, 748, 751, 754, 756, 759, 762)
WIDTH, HEIGHT = 960, 540
CAM_DIST = 2.20
MARGIN = 0.09
UP = Vector((0, 0, 1))


def finite(points):
    assert points and all(math.isfinite(x) for p in points for x in p)
    return points


def sample(points, count):
    return [points[i * len(points) // count] for i in range(count)] if len(points) > count else points


def geometry(ob, dg):
    evaluated = ob.evaluated_get(dg)
    assert not evaluated.hide_render and not evaluated.hide_viewport, ob.name
    mesh = evaluated.to_mesh()
    try:
        return finite([evaluated.matrix_world @ v.co for v in mesh.vertices])
    finally:
        evaluated.to_mesh_clear()


def box(points):
    return tuple((min(p[i] for p in points), max(p[i] for p in points)) for i in range(len(points[0])))


def corners(points):
    x, y, z = box(points)
    return [Vector((a, b, c)) for a in x for b in y for c in z]


def mk_camera(scene):
    data = bpy.data.cameras.new("R10 no-save fixed flight camera")
    data.type = "ORTHO"
    data.clip_start = .008
    data.clip_end = 150
    camera = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(camera)
    # A scene with camera timeline markers can replace the shot on frame_set.
    # Change only this in-memory binding; preserve the authored marker list.
    scene.camera = camera
    return camera


def reset_camera(scene, camera, fit):
    camera.location = fit["location"]
    camera.rotation_euler = fit["euler"]
    camera.data.ortho_scale = fit["width_m"]
    scene.camera = camera
    bpy.context.view_layer.update()


def write_json(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")


def setup():
    source = Path(bpy.data.filepath).resolve(strict=True)
    with source.open("rb") as f:
        before = hashlib.file_digest(f, "sha256").hexdigest()
    assert bpy.app.version == (4, 3, 2) and before == SHA and source.stat().st_size == 104721496
    scene = bpy.data.scenes[SCENE]
    bpy.context.window.scene = scene
    root = scene.objects[BIRD + "native perch frame"]
    branch = scene.objects[BRANCH]
    assert root.parent == branch and branch.type == "MESH"
    parts = sorted((o for o in root.children_recursive if o.type in {"MESH", "CURVE"}), key=lambda o: o.name)
    assert len(parts) >= 8 and all(o.name.startswith(BIRD) for o in parts)
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = WIDTH, HEIGHT, 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.0
    r.use_border = r.use_crop_to_border = False
    return source, scene, root, branch, parts


def fit_study(source, scene, root, branch, parts, out):
    camera = mk_camera(scene)
    summary = {}
    endpoints = {}
    planted = {}
    bird_names = {o.name for o in parts}
    per_frame = {}
    twig = []
    # Measure every actual visible frame, bracket by the native visibility guards.
    for frame in range(707, 764):
        scene.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        e = root.evaluated_get(dg)
        live = frame in VISIBLE
        assert (not e.hide_render and not e.hide_viewport) == live, frame
        flags = [(o.evaluated_get(dg).hide_render, o.evaluated_get(dg).hide_viewport) for o in parts]
        assert all(a == b == (not live) for a, b in flags), (frame, flags)
        summary[frame] = {"visible": live}
        if not live:
            continue
        if 720 <= frame <= 749:
            host = branch.evaluated_get(dg)
            assert not (host.hide_render or host.hide_viewport), (frame, "planted host not visible")
            world = e.matrix_world.translation.copy()
            planted[frame] = (world, host.matrix_world.inverted() @ world)
        if frame in (708, 720, 726, 749, 762):
            endpoints[frame] = e.matrix_world.translation.copy()
        points = [geometry(o, dg) for o in parts]
        # Mesh vertices are tighter than an AABB. Also retain per-part
        # world AABB corners to independently test conservative margins.
        per_frame[frame] = ([p for group in points for p in group],
                            [p for group in points for p in corners(group)])
        if frame in (720, 726, 749):
            seat = e.matrix_world.translation
            contact = sorted((p for p in geometry(branch, dg) if (p - seat).length < .16),
                             key=lambda p: (p - seat).length)
            assert len(contact) >= 12
            twig.extend(contact)
        if frame % 8 == 0:
            print("Measured", frame, flush=True)

    travel = endpoints[762] - endpoints[708]
    horizontal = Vector((travel.x, travel.y, 0))
    normal = UP.cross(horizontal).normalized()
    assert 2.3 < travel.length < 2.9
    assert len(planted) == 30
    max_world_sway = max((world - planted[726][0]).length for world, _ in planted.values())
    max_bark_local_drift = max((local - planted[726][1]).length for _, local in planted.values())
    print("Planted root, 30 native frames: world sway", max_world_sway,
          "m; supporting-bark-local drift", max_bark_local_drift, "m", flush=True)
    # A perched bird follows the live branch. World motion is not foot slide.
    # Match the published R9 verifier's 0.2 mm branch-local gate, now on every
    # native integer frame of the planted hold instead of its three samples.
    assert max_bark_local_drift < .0002, ("bird slides relative to the supporting bark", max_bark_local_drift)
    points = twig + [p for _, bounds in per_frame.values() for p in bounds]
    candidates = []
    for sign in (1, -1):
        for yaw in (0, 23, -23, 42, -42):
            side = Matrix.Rotation(math.radians(yaw), 3, "Z") @ normal * sign
            for pitch in (.10, .29):
                axis = (side + UP * pitch).normalized()
                q = (-axis).to_track_quat("-Z", "Y")
                inv = q.inverted()
                bounds = box([inv @ p for p in points])
                aim = q @ Vector([(a + b) * .5 for a, b in bounds])
                width = max(bounds[0][1] - bounds[0][0],
                            (bounds[1][1] - bounds[1][0]) * WIDTH / HEIGHT) / (1 - 2*MARGIN)
                fit = {"location": list(aim + axis * CAM_DIST),
                       "euler": list(q.to_euler()), "width_m": width,
                       "side": sign, "yaw_deg_from_side": yaw, "pitch_rise": pitch}
                assert abs((inv @ travel).x) > 1.5
                candidates.append((fit, axis, aim, {}))

    def visible_points(dg, points, axis, aim, target):
        votes = 0
        for p in points:
            distance = CAM_DIST + (aim - p).dot(axis)
            hit, _, _, _, ob, _ = scene.ray_cast(dg, p + axis * distance, -axis,
                                                 distance=distance + .003)
            if hit and ob.original.name in target:
                votes += 1
        return [votes, len(points)]

    # Two full-scene passes: score viewing directions at the same evaluated
    # frames; no global render isolation, cutout foreground or per-frame zoom.
    for frame in RAYS:
        scene.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        pv, _ = per_frame[frame]
        body = [p for o in parts if o.type == "MESH" and
                any(tag in o.name for tag in ("breast to crown", "beak", "orbital"))
                for p in geometry(o, dg)]
        assert body
        for fit, axis, aim, counts in candidates:
            counts[frame] = {"bird": visible_points(dg, sample(pv, 24), axis, aim, bird_names),
                             "body": visible_points(dg, sample(body, 12), axis, aim, bird_names)}
            if frame == 726:
                local_twig = [p for p in twig if (p - endpoints[726]).length < .07]
                counts[frame]["twig"] = visible_points(dg, sample(local_twig, 12), axis, aim, {branch.name})
        print("Scene ray check", frame, flush=True)

    def score(row):
        fit, _, _, counts = row
        body = [counts[f]["body"][0] for f in RAYS]
        bird = [counts[f]["bird"][0] for f in RAYS]
        twig_n = counts[726]["twig"][0]
        # Favor any direction that resolves the twig, head and whole flight.
        return (min(min(body), twig_n * 2), min(bird), sum(body) + sum(bird) + twig_n * 2, -fit["width_m"])

    ranked = sorted(candidates, key=score, reverse=True)
    fit, _, _, counts = ranked[0]
    reset_camera(scene, camera, fit)
    all_margins = []
    phone = []
    for frame, (vertices, bounds) in per_frame.items():
        # The camera is fixed; projection can use cached evaluated world geometry.
        uv = [world_to_camera_view(scene, camera, p) for p in vertices]
        bb = box([tuple(v) for v in uv])
        assert bb[2][0] > camera.data.clip_start and bb[2][1] < camera.data.clip_end
        outer = box([tuple(world_to_camera_view(scene, camera, p)) for p in bounds])
        margin = min(outer[0][0], 1 - outer[0][1], outer[1][0], 1 - outer[1][1])
        all_margins.append(margin)
        phone.append([(bb[0][1]-bb[0][0])*390, (bb[1][1]-bb[1][0])*390*HEIGHT/WIDTH])
        summary[frame].update({"uv_image_box": bb[:2], "conservative_edge_margin": margin,
                               "box_at_390px_width": phone[-1]})
        if frame in planted:
            summary[frame]["planted_root_in_supporting_branch"] = list(planted[frame][1])
    twig_uv = [world_to_camera_view(scene, camera, p) for p in twig]
    assert all(MARGIN-.001 <= p.x <= 1-MARGIN+.001 and MARGIN-.001 <= p.y <= 1-MARGIN+.001 for p in twig_uv)
    assert min(all_margins) >= MARGIN-.001
    for f, p in endpoints.items():
        summary[f]["root_world_m"] = list(p)
        projected = world_to_camera_view(scene, camera, p)
        summary[f]["root_uv_from_top"] = [projected.x, 1 - projected.y]
    receipt = {"source_sha256": SHA, "source_bytes": source.stat().st_size,
               "scene": scene.name, "branch": branch.name, "part_count": len(parts),
               "visible_frames": len(VISIBLE), "guard_frames": [707, 763],
               "size": [WIDTH, HEIGHT], "native_fps": scene.render.fps / scene.render.fps_base,
               "flight_endpoint_travel_m": travel.length, "camera": fit,
               "planted_bark_local_proof": {"first_frame": 720, "last_frame": 749, "samples": len(planted),
                    "max_world_root_displacement_m": max_world_sway,
                    "max_branch_local_root_displacement_m": max_bark_local_drift},
               "min_conservative_margin": min(all_margins),
               "smallest_phone_box_px": [min(p[i] for p in phone) for i in (0, 1)],
               "ray_counts": counts, "frame_data": summary,
               "meets_ray_gate": min(v["body"][0] for v in counts.values()) >= 3 and counts[726]["twig"][0] >= 3,
               "alternate_ray_rank": [{"camera": row[0], "score": list(score(row))} for row in ranked[:5]]}
    write_json(out / "Wisteria-R10-Fixed-Flight.geometry.json", receipt)
    print("R10 measured fixed camera", receipt["camera"], "minimum margin", receipt["min_conservative_margin"],
          "390px bbox min", receipt["smallest_phone_box_px"], "ray_counts", counts, flush=True)


def render_study(scene, mode, out):
    receipt = json.loads((out / "Wisteria-R10-Fixed-Flight.geometry.json").read_text(encoding="utf-8"))
    assert receipt["source_sha256"] == SHA and receipt["scene"] == SCENE and receipt["meets_ray_gate"]
    camera = mk_camera(scene)
    r = scene.render
    # Render geometric masks alongside the straight native beauty through one
    # explicit Render Layers node; do not inherit an ambiguous Composite link.
    r.use_compositing = mode == "stills"
    r.use_sequencer = False
    r.use_stamp = False
    r.engine = "CYCLES"
    r.threads_mode = "FIXED"
    r.threads = 4
    r.use_persistent_data = False
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    c = scene.cycles
    c.device = "CPU"
    c.use_denoising = False
    c.use_animated_seed = False
    c.seed = 29
    c.samples = 12 if mode == "stills" else 16
    target = out / mode
    target.mkdir(exist_ok=True)
    layer = bpy.context.view_layer
    for scene_layer in scene.view_layers:
        scene_layer.use = scene_layer == layer
    if mode == "stills":
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        source_layer = tree.nodes.new("CompositorNodeRLayers")
        source_layer.scene = scene
        source_layer.layer = layer.name
        composite = tree.nodes.new("CompositorNodeComposite")
        tree.links.new(source_layer.outputs["Image"], composite.inputs["Image"])
        layer.use_pass_object_index = True
        root = scene.objects[BIRD + "native perch frame"]
        branch = scene.objects[BRANCH]
        for ob in root.children_recursive:
            if ob.type in {"MESH", "CURVE"}:
                ob.pass_index = 903
        branch.pass_index = 904
        for tag, index in (("bird", 903), ("twig", 904)):
            mask = tree.nodes.new("CompositorNodeIDMask")
            mask.index = index
            tree.links.new(source_layer.outputs["IndexOB"], mask.inputs[0])
            dest = tree.nodes.new("CompositorNodeOutputFile")
            dest.base_path = str(target)
            dest.format.file_format = "PNG"
            dest.format.color_mode = "BW"
            dest.format.color_depth = "8"
            dest.file_slots[0].path = tag + "-mask-"
            tree.links.new(mask.outputs[0], dest.inputs[0])
    frames = STILLS if mode == "stills" else VISIBLE
    for frame in frames:
        file = target / f"flight-{frame:04}.png"
        assert not file.exists(), file
        scene.frame_set(frame)
        reset_camera(scene, camera, receipt["camera"])
        assert scene.camera == camera
        r.filepath = str(file)
        assert bpy.ops.render.render(write_still=True) == {"FINISHED"} and file.is_file()
        if mode == "stills":
            for tag in ("bird", "twig"):
                assert (target / f"{tag}-mask-{frame:04}.png").is_file(), (tag, frame)
        print("R10 native frame", frame, file.stat().st_size, flush=True)


def main():
    mode, output = sys.argv[sys.argv.index("--") + 1:]
    assert mode in ("fit", "stills", "movie")
    out = Path(output).resolve(strict=True)
    source, scene, root, branch, parts = setup()
    if mode == "fit":
        fit_study(source, scene, root, branch, parts, out)
    else:
        render_study(scene, mode, out)
    with source.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA


if __name__ == "__main__":
    main()
