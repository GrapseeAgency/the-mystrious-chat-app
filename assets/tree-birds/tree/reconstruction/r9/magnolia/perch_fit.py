"""Magnolia branches: nominate an actual two-foot resting site, or return none.

The ordinary chaffinch is an existing repository asset, not generated art.
This tests only small ambient adult-winter birds, with no account, runtime or
social activation. Dimensions below are the asset's modeled grip, not a field
load measurement. Use the resulting branch/ring/u to resample after wind.
"""
from dataclasses import dataclass
import math

import numpy as np

GRIP = (0.0028070470564730307, 0.003845269940374015, 0.004883492824274999)
FOOT_SPACING = .018773965003002543
BODY_LENGTH = .145
MAX_RADIUS_DIFFERENCE = .00015
UP = np.array((0., 0., 1.))
BANK_SHA256 = "4fa568674d48026db591533bd174a4aedf2792d30285f54015fe82fe54059f08"
BANK_PATH = "assets/tree-birds/avifauna/art/ordinary/canopy.glb"
SIDES = {3: 8, 4: 6}


@dataclass
class Mount:
    branch_id: str
    ring: int
    u: float
    points: tuple
    origin: np.ndarray
    tangent: np.ndarray
    radial: np.ndarray
    radius: float
    gap: float
    slope_deg: float

    def blender_basis(self):
        # glTF X tangent/Y up/-Z beak -> Blender X tangent/Z up/+Y beak.
        return np.column_stack((self.tangent, np.cross(self.radial, self.tangent), self.radial))

    def grip_correction(self):
        low, nominal, high = GRIP
        return max(0., (nominal - self.radius) / (nominal - low)), max(0., (self.radius - nominal) / (high - nominal))


def fit_segment(axis, ring, u, branch_id, raycast):
    """Given actual world-space ring-centres, seat both feet on the real bark."""
    a, b = axis[ring:ring + 2]
    step = b - a
    length = np.linalg.norm(step)
    margin = FOOT_SPACING * .5 + .004
    if length <= 2 * margin or not margin <= u * length <= length - margin:
        return None
    tangent = step / length
    slope = math.degrees(math.asin(np.clip(abs(tangent[2]), 0., 1.)))
    if slope > 25.:
        return None
    radial = UP - tangent * np.dot(UP, tangent)
    radial /= np.linalg.norm(radial)
    center = a + u * step
    radii, hit_points = [], []
    for k in (-.5, .5):
        seat = center + (k * FOOT_SPACING) * tangent
        hit = raycast(seat + .020 * radial, -radial, .020, .025)
        if hit is None:
            return None
        radius = float(np.dot(hit - seat, radial))
        if not GRIP[0] <= radius <= GRIP[2]:
            return None
        radii.append(radius)
        hit_points.append(hit)
    gap = abs(radii[0] - radii[1])
    if gap > MAX_RADIUS_DIFFERENCE:
        return None
    radius = sum(radii) * .5
    return Mount(branch_id, ring, u, tuple(hit_points), center + radius * radial, tangent, radial,
                 radius, gap, slope)


def available(scene, latest_winter_frame):
    """In-memory evaluated candidates only; no import/save or pose claim."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    old_scene = bpy.context.window.scene
    old_frame, subframe = scene.frame_current, scene.frame_subframe
    bpy.context.window.scene = scene
    try:
        scene.frame_set(latest_winter_frame)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        axes = {o["V67 ID"]: o for o in scene.objects if o.get("V67 ID")}
        if len(axes) != 1016 or scene.camera is None:
            raise ValueError("expected actual native Magnolia form")
        cam = scene.camera.evaluated_get(deps)
        def in_camera(pos):
            c = world_to_camera_view(scene, cam, Vector(pos))
            min_u = .63 if scene.name.startswith("04 ") else .10
            return c.z > 0. and min_u <= c.x <= .94 and .16 <= c.y <= .88

        def array(obj):
            e = obj.evaluated_get(deps)
            if e.hide_render or not len(e.data.vertices):
                return e, None
            coords = np.empty(len(e.data.vertices)*3, dtype=np.float32)
            e.data.vertices.foreach_get("co", coords)
            M = np.asarray(e.matrix_world, dtype=np.float64)
            return e, coords.reshape(-1,3).astype(float) @ M[:3,:3].T + M[:3,3]

        # Nearby nursery branches, fruit and spur wood can occlude the breast,
        # even when two feet fit the primary twig. Use live measured centers of
        # all graph-derived surfaces in this cone, not invented props.
        woody = {k:array(o) for k,o in axes.items()}
        clouds = [v[1][::2] for v in woody.values() if v[1] is not None]
        prefix = "Profile / " if scene.name.startswith("04 ") else "Field / "
        for name in ("Spur wood", "Feather shoots"):
            v = array(scene.objects[prefix + name])[1]
            if v is not None:
                clouds.append(v[::2])
        from mathutils.kdtree import KDTree
        near = KDTree(sum(map(len, clouds)))
        index = 0
        for arr in clouds:
            for pos in arr:
                near.insert(Vector(pos), index)
                index += 1
        near.balance()

        out = []
        for name, obj in sorted(axes.items()):
            sections = SIDES.get(obj["branch order"])
            e, pts = woody[name]
            if not sections or pts is None or obj["support"] not in axes or len(pts) != len(obj.data.vertices) or len(pts) % sections:
                continue
            if not 30 <= len(pts) <= 90:
                continue
            verts = pts.reshape(-1, sections, 3)
            center = verts.mean(axis=1)
            radius = np.linalg.norm(verts - center[:,None,:], axis=2).mean(axis=1)
            arc = np.r_[0., np.linalg.norm(np.diff(center, axis=0), axis=1).cumsum()]
            if not .15 <= arc[-1] <= .75 or radius[0] < .006:
                continue
            if not in_camera(center[len(center)//2]):
                continue
            bvh = BVHTree.FromPolygons([Vector(v) for v in pts], [tuple(p.vertices) for p in e.data.polygons])
            def cast(origin, direction, reach, _unused):
                hit, normal, _, _ = bvh.ray_cast(Vector(origin), Vector(direction), reach)
                if hit is None or normal is None or normal.dot(Vector(-direction)) < .70:
                    return None
                return np.asarray(hit, dtype=np.float64)
            for i in range(1, len(center)-2):
                if arc[i] < .17 * arc[-1] or arc[i+1] > .88 * arc[-1]:
                    continue
                for u in (.33, .50, .67):
                    m = fit_segment(center, i, u, name, cast)
                    if m is None or not in_camera(m.origin):
                        continue
                    front = np.cross(m.radial, m.tangent)
                    body = m.origin + .056 * m.radial + .015 * front
                    _, _, d = near.find(Vector(body))
                    if d < .041:
                        continue
                    out.append((m, float(d)))
        return sorted(out, key=lambda item:(item[0].gap, -item[1], item[0].slope_deg,
                                           item[0].branch_id, item[0].ring, item[0].u))
    finally:
        scene.frame_set(old_frame, subframe=subframe)
        bpy.context.window.scene = old_scene
