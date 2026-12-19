"""Magnolia R9 Open Dome: co-moving lower stem and shoulder field, Blender 4.3.2.

The two profiles are distinct artist controls; this is a reconstruction, not the
lost original. Large basal roots and first shoot are held exactly. The
saucer-magnolia reference is the low major branching described by NC State:
https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/

Use after the native geometry rig. Set Position moves a mesh point or an
instance origin; an instanced flower does not have its own shape warped.
"""
from dataclasses import dataclass
import numpy as np

FLOOR = 0.58
START = 4200.0  # first shoot and juvenile scenes continue to use the R8 look
FINISH = 8650.0
MODIFIER = "R9 Open Dome | long branches beneath the crown"


@dataclass(frozen=True)
class Profile:
    vertical_gain: float
    begin_upper: float
    end_upper: float
    spread_x: float
    spread_y: float


PROFILES = {
    "orchard": Profile(.23, 2.60, 4.55, .115, .075),
    "profile": Profile(.65, 4.80, 6.30, .210, .135),
}


def smooth(t):
    t = np.clip(t, 0., 1.)
    return t * t * (3. - 2. * t)


def integrated_ramp(q, a, b):
    t = np.clip((q - a) / (b - a), 0., 1.)
    return (b - a) * (t**3 - .5 * t**4) + np.maximum(q - b, 0.)


def displacement(points, frame, profile):
    """Spacetime field mirrored by the editable GN tree; coordinates in metres."""
    xyz = np.asarray(points, dtype=np.float64)
    age = smooth((frame - START) / (FINISH - START))
    q = np.maximum(xyz[..., 2] - FLOOR, 0.)
    lower = profile.vertical_gain * (integrated_ramp(q, 0., .78)
             - integrated_ramp(q, profile.begin_upper, profile.end_upper))
    shoulder = smooth(q / 1.80) * (1. - .45 * smooth((q - 5.40) / 3.0))
    return age * np.stack((xyz[..., 0] * profile.spread_x * shoulder,
                           xyz[..., 1] * profile.spread_y * shoulder, -lower), axis=-1)


def build(name, parameters):
    """Create a single native GN modifier shared by one form's coherent cages."""
    import bpy

    g = bpy.data.node_groups.new("R9 Magnolia | " + name + " | protected collar", "GeometryNodeTree")
    g.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    g.description = "Editable space-time adjustment after old wind/phenology. Ground and youth held."
    nodes, links = g.nodes, g.links
    rows = {}

    def create(kind, label, column):
        n = nodes.new(kind)
        k = rows.get(column, 0)
        rows[column] = k + 1
        n.name = n.label = label
        n.location = (205 * column, -145 * k)
        return n

    def put(v, port):
        if isinstance(v, bpy.types.NodeSocket):
            links.new(v, port)
        else:
            port.default_value = v

    def op(kind, a, b, label, column):
        n = create("ShaderNodeMath", label, column)
        n.operation = kind
        put(a, n.inputs[0]); put(b, n.inputs[1])
        return n.outputs[0]

    def window(v, a, b, label, column, interpolation="SMOOTHSTEP"):
        n = create("ShaderNodeMapRange", label, column)
        n.data_type = "FLOAT"
        n.interpolation_type = interpolation
        n.clamp = True
        for name, value in (("Value", v), ("From Min", a), ("From Max", b), ("To Min", 0.), ("To Max", 1.)):
            put(value, n.inputs[name])
        return n.outputs["Result"]

    def integral(q, a, b, label, column):
        t = window(q, a, b, label + " • normalized", column, "LINEAR")
        t3 = op("POWER", t, 3., label + " • cube", column + 1)
        tail = op("MULTIPLY", t, .5, label + " • half ramp", column + 1)
        factor = op("SUBTRACT", 1., tail, label + " • integral factor", column + 2)
        polynomial = op("MULTIPLY", t3, factor, label + " • smooth area", column + 3)
        area = op("MULTIPLY", polynomial, b - a, label + " • metres", column + 4)
        remaining = op("SUBTRACT", q, b, label + " • above shoulder", column + 1)
        linear = op("MAXIMUM", remaining, 0., label + " • linear region", column + 2)
        return op("ADD", area, linear, label + " • joined area", column + 5)

    i = create("NodeGroupInput", "Existing geometry after motion", -3)
    p = create("GeometryNodeInputPosition", "Native point or organ origin", -3)
    t = create("GeometryNodeInputSceneTime", "Original phenology clock", -3)
    coords = create("ShaderNodeSeparateXYZ", "Do not rotate the artwork", -2)
    self_node = create("GeometryNodeSelfObject", "Current wood or organ carrier", -5)
    info = create("GeometryNodeObjectInfo", "Read only the inherited world transform", -4)
    info.transform_space = "ORIGINAL"
    put(self_node.outputs["Self Object"], info.inputs["Object"])
    point = create("FunctionNodeTransformPoint", "Evaluate shoulder in world metres", -3)
    put(info.outputs["Transform"], point.inputs["Transform"])
    put(p.outputs["Position"], point.inputs["Vector"])
    put(point.outputs["Vector"], coords.inputs["Vector"])
    z = op("SUBTRACT", coords.outputs["Z"], FLOOR, "Below here, roots never move", -1)
    q = op("MAXIMUM", z, 0., "Only above the soil collar", 0)
    age = window(t.outputs["Frame"], START, FINISH, "Spreading begins after juvenile growth", 0)
    low = integral(q, 0., .78, "Ease compression above the collar", 1)
    high = integral(q, parameters.begin_upper, parameters.end_upper, "Give upper forks their original thickness", 1)
    drop = op("SUBTRACT", low, high, "Saturating vertical lowering", 7)
    drop = op("MULTIPLY", drop, -parameters.vertical_gain, "Lower major forks", 8)
    rise = window(q, 0., 1.80, "Widen beyond the root flare", 1)
    fade = window(q, 5.40, 8.40, "Keep the upper leading shoots restrained", 1)
    fade = op("MULTIPLY", fade, .45, "Reduce expansion at crown top", 2)
    fade = op("SUBTRACT", 1., fade, "Shoulder weight", 3)
    spread = op("MULTIPLY", rise, fade, "Wide shoulders, no radial symmetry forced", 4)
    spread = op("MULTIPLY", spread, age, "Mature shoulder weight", 5)
    out = create("ShaderNodeCombineXYZ", "Same space used by wood and organ origins", 10)
    for axis, k in (("X", parameters.spread_x), ("Y", parameters.spread_y)):
        side = op("MULTIPLY", spread, k, "Shoulder gain " + axis, 7)
        side = op("MULTIPLY", coords.outputs[axis], side, "Widen inherited span " + axis, 8)
        put(side, out.inputs[axis])
    put(op("MULTIPLY", drop, age, "Age-weighted lowering", 9), out.inputs["Z"])
    place = create("GeometryNodeSetPosition", "Move organically; preserve donor shape", 11)
    put(i.outputs["Geometry"], place.inputs["Geometry"])
    inv = create("FunctionNodeInvertMatrix", "World vector back to this carrier", 9)
    put(info.outputs["Transform"], inv.inputs["Matrix"])
    vector = create("FunctionNodeTransformDirection", "Convert offset without double translation", 11)
    put(inv.outputs["Matrix"], vector.inputs["Transform"])
    put(out.outputs["Vector"], vector.inputs["Direction"])
    put(vector.outputs["Direction"], place.inputs["Offset"])
    o = create("NodeGroupOutput", "Open Dome • editable result", 12)
    links.new(place.outputs["Geometry"], o.inputs["Geometry"])
    return g


def self_test():
    for name, profile in PROFILES.items():
        p = np.stack((np.ones(5001), np.zeros(5001), np.linspace(0., 12., 5001)), axis=1)
        assert np.array_equal(displacement(p, 3770, profile), np.zeros_like(p))
        d = displacement(p, 9564, profile)
        assert np.array_equal(d[p[:, 2] <= FLOOR], np.zeros_like(d[p[:, 2] <= FLOOR]))
        derivative = np.diff((p + d)[:, 2]) / np.diff(p[:, 2])
        assert derivative.min() >= 1. - profile.vertical_gain - 1e-9
        assert np.max(d[:, 0]) > profile.spread_x * .95
    fork = np.array([[0., 0., 6.20]])
    target = (fork + displacement(fork, 9564, PROFILES["profile"]))[0, 2]
    assert 2.90 < target < 2.97, target
    return float(target)
