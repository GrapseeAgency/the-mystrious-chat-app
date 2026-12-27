"""Actual Silk root belowgrade compensation GN, exact positive original source age clock. No native save."""
import bpy,numpy as np
GN='Actual Silk root belowground height compensation'
def build_group(clock, plane):
    assert GN not in bpy.data.node_groups
    t = bpy.data.node_groups.new(GN, 'GeometryNodeTree')
    t.is_modifier = True
    t.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = t.nodes
    L = t.links

    def node(typ, name):
        q = N.new(typ)
        q.name = name
        q.label = name
        return q

    def math(op, name, a, b):
        q = node('ShaderNodeMath', name)
        q.operation = op
        for x, s in ((a, q.inputs[0]), (b, q.inputs[1])):
            if isinstance(x, (float, int, np.floating)):
                s.default_value = float(x)
            else:
                L.new(x, s)
        return q.outputs[0]
    i = node('NodeGroupInput', 'Exact existing root mesh')
    o = node('NodeGroupOutput', 'Only original underground root compensation')
    time = node('GeometryNodeInputSceneTime', 'Actual original lifecycle source frame').outputs['Frame']
    h = float(clock[0, 1])
    for j, (a, b) in enumerate(zip(clock[:-1], clock[1:])):
        if a[1] == b[1]:
            continue
        t0 = math('DIVIDE', f'Actual clock interval {j}', math('SUBTRACT', f'Actual source time offset {j}', time, a[0]), b[0] - a[0])
        v = math('MINIMUM', f'Positive interval ceiling {j}', math('MAXIMUM', f'Positive interval floor {j}', t0, 0.0), 1.0)
        term = math('MULTIPLY', f'Exact growth increment {j}', v, float(b[1] - a[1]))
        h = math('ADD', f'Accumulate physical growth {j}', h, term)
    pos = node('GeometryNodeInputPosition', 'Current exact physical source root vertex')
    sep = node('ShaderNodeSeparateXYZ', 'Actual local root Z')
    L.new(pos.outputs['Position'], sep.inputs['Vector'])
    below = math('MINIMUM', 'Only below original soil plane', math('SUBTRACT', 'Root vertex relative original soil', sep.outputs['Z'], plane), 0.0)
    inv = math('SUBTRACT', 'Exact positive inverse affine compensation', math('DIVIDE', 'Inverse actual height scale', 1.0, h), 1.0)
    dz = math('MULTIPLY', 'Zero aboveground; preserve belowground world', below, inv)
    vec = node('ShaderNodeCombineXYZ', 'Only root local Z correction')
    L.new(dz, vec.inputs['Z'])
    p = node('GeometryNodeSetPosition', 'Preserve original buried roots under animated parent')
    L.new(i.outputs['Geometry'], p.inputs['Geometry'])
    L.new(vec.outputs['Vector'], p.inputs['Offset'])
    L.new(p.outputs['Geometry'], o.inputs['Geometry'])
    return t
