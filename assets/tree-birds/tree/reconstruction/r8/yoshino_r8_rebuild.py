"""Recreate the R8 Yoshino flower-stalk wind pass from the byte-verified R7 source.

Blender 4.3.2, no saved result unless --write is passed.  This reconstruction
is not the original, lost R8 binary.  A dry run audits native evaluated meshes.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np

BASE = {
    'Yoshino-Before-the-Cups-Open-Studio.blend': '7172f134654e46f3db170e9930c5ac2d30077ab7d7a8422f3820e0f4723e4caa',
    'Yoshino-Before-the-Cups-Open-Profile.blend': '8000f72f6627ddf253b03376b30702d7beb096e53732581e3b581f999149a6d6',
}
NAME = 'Yoshino | r8 recreated corymb wind'
PREFIX = 'r8_yoshino_wind_'
PIN = 'C | Pedicel and flower templates'
# 0.62 mm total maximum travel chosen for this reconstruction, not field measurement.
MAX = .00062

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def fade(k, x, lo, hi, a, b, label, col=0, row=0):
    return k.map(x, lo, hi, a, b, label, col, row)

def build_group(kls, extension):
    g = bpy.data.node_groups.new(NAME, 'GeometryNodeTree')
    g.description = 'Local floret compliance after R7 elongation; no wood or whole-tree motion edits.'
    for direction in ('INPUT', 'OUTPUT'):
        g.interface.new_socket(name='Geometry', in_out=direction, socket_type='NodeSocketGeometry')
    k = kls(g)
    incoming = k.add('NodeGroupInput', 'Original R7 native flower geometry', -1200, 450)
    outgoing = k.add('NodeGroupOutput', 'Same flower and rings; pinned base', 1500, 450)
    # Read exact R7 calendar via a copy of the previous value channel (do not change the source).
    old_clock = extension.nodes.get('Value')
    assert old_clock and extension.animation_data and extension.animation_data.action
    clock = k.add('ShaderNodeValue', 'Inherited R7 cyclical phenology', -1400, 0)
    clock.name = 'Inherited R7 Clock'
    old_curve = next(x for x in extension.animation_data.action.fcurves
                     if x.data_path == old_clock.outputs[0].path_from_id('default_value'))
    assert len(old_curve.keyframe_points) == 30
    for p in old_curve.keyframe_points:
        clock.outputs[0].default_value = p.co.y
        assert clock.outputs[0].keyframe_insert(data_path='default_value', frame=p.co.x)
    nc = g.animation_data.action.fcurves[0]
    nc.extrapolation = old_curve.extrapolation
    for a, b in zip(old_curve.keyframe_points, nc.keyframe_points, strict=True):
        for key in ('interpolation', 'easing', 'handle_left_type', 'handle_right_type',
                    'handle_left', 'handle_right', 'back', 'amplitude', 'period'):
            setattr(b, key, getattr(a, key))
    nc.update()
    p = clock.outputs[0]
    enable = k.math('MULTIPLY', fade(k, p, .085, .18, 0., 1., 'Lift gently as stalks extend', -1160, 0),
                    fade(k, p, .30, .395, 1., 0., 'Quiet after existing bloom stage', -1160, -230),
                    'Only native flower season; exact rest otherwise', -920, 0)
    t = k.add('GeometryNodeInputSceneTime', 'Continuous original scene time', -1400, -490).outputs['Frame']
    first_flower = fade(k, t, 590., 602., 0., 1., 'No response before first recorded flowering', -1150, 280)
    enable = k.math('MULTIPLY', enable, first_flower, 'Preserve first wood and original juvenile onset', -750, 75)
    lag = k.attr(PREFIX+'lag', 'Different floret response', -1400, -730)
    def wave(frequency, local_scale, shift, y):
        q = k.math('MULTIPLY', t, frequency, 'Low-frequency gust', -1160, y)
        l = k.add('ShaderNodeMath', 'Local lag', -1160, y-160)
        l.operation = 'MULTIPLY_ADD'
        k.feed(lag, l.inputs[0]); k.feed(local_scale, l.inputs[1]); k.feed(shift, l.inputs[2])
        q = k.math('ADD', q, l.outputs[0], 'Offset gust response', -920, y)
        return k.math('SINE', q, 0., 'Smooth reversible motion', -690, y)
    a = wave(.26, 1.0, 0.0, -440)
    b = wave(.59, 1.71, 1.2, -800)
    a = k.math('MULTIPLY', a, MAX * .75, 'Primary motion gain', -450, -440)
    b = k.math('MULTIPLY', b, MAX * .25, 'Secondary motion gain', -450, -800)
    u = k.attr(PREFIX+'u', 'Fixed ring 0, middle 0.35, cup and tip 1', -680, 230, typ='FLOAT_VECTOR')
    v = k.attr(PREFIX+'v', 'Second axis (also perpendicular to stalk)', -680, -55, typ='FLOAT_VECTOR')
    x = k.vector('SCALE', u, a, 'First compliance axis', -220, 210)
    y = k.vector('SCALE', v, b, 'Second compliance axis', -220, -70)
    d = k.vector('ADD', x, y, 'Same displacement on tip and cup', 20, 210)
    d = k.vector('SCALE', d, enable, 'Flower-only phase and displacement', 260, 210)
    setpos = k.add('GeometryNodeSetPosition', 'Move original points, not duplicate shapes', 850, 450)
    nz = k.vector('LENGTH', d, None, 'Keep stationary vertices bit-exact', 490, -130)
    active = k.math('GREATER_THAN', nz, 1e-10, 'Write only moving points', 685, -130)
    k.feed(incoming.outputs['Geometry'], setpos.inputs['Geometry'])
    k.feed(d, setpos.inputs['Offset'])
    k.feed(active, setpos.inputs['Selection'])
    k.feed(setpos.outputs['Geometry'], outgoing.inputs['Geometry'])
    return g

def read_pose(objects, frame, coord):
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for o in objects:
        m = o.evaluated_get(dg).data
        assert len(m.vertices) == len(o.data.vertices), o.name
        out[o.name] = coord(m.vertices, 'co', 3).astype('d')
    return out

def run(args):
    assert bpy.app.version[:3] == (4,3,2), bpy.app.version_string
    root = Path(args.r7_dir).resolve()
    sys.path.insert(0, str(root/'Source'))
    from aperture import maps, arr, MOD
    from geometry import Nodes, attribute
    base = Path(bpy.data.filepath).resolve()
    assert base.parent == root
    base_digest = digest(base)
    assert base_digest == BASE.get(base.name), base_digest
    scene = bpy.context.scene
    old_time = (scene.frame_current, scene.frame_subframe)
    objects = sorted(bpy.data.collections[PIN].objects, key=lambda o:o.name)
    assert len(objects) == 21
    assert len(bpy.data.collections[PIN].children) == 0 and NAME not in bpy.data.node_groups
    metas = {}
    for n, o in enumerate(objects):
        assert o.type == 'MESH' and o.data.users == 1 and o.modifiers.get(MOD), o.name
        m = o.data
        _, _, rows, _ = maps(o)
        coords = arr(m.vertices, 'co', 3).astype('d')
        tags = arr(m.attributes['floral_vertex'].data, 'value', 1, 'i') // 100
        u = np.zeros_like(coords)
        v = np.zeros_like(coords)
        lag = np.zeros(len(coords))
        covered = set()
        for i, row in enumerate(rows):
            bot = np.asarray(row['visibly_anchored_proximal_ring'])
            mid = np.asarray(row['actual_middle_ring'])
            top = np.asarray(row['distal_ring_joins_same_cup'])
            cup = np.flatnonzero(tags == row['original_floret_storage_id'])
            assert len(cup) > 0
            index = np.concatenate((bot, mid, top, cup))
            assert len(index) == len(set(index)) and covered.isdisjoint(index)
            covered.update(index)
            axis = coords[top].mean(0) - coords[bot].mean(0)
            axis /= np.linalg.norm(axis)
            basis = np.eye(3)[int(np.argmin(np.abs(axis)))]
            first = np.cross(axis, basis); first /= np.linalg.norm(first)
            second = np.cross(axis, first)
            tips = np.concatenate((top, cup))
            u[mid], v[mid] = .35*first, .35*second
            u[tips], v[tips] = first, second
            lag[index] = .53*n + .73*i
        metas[o.name] = (u, v, lag, rows, tags)
    assert sum(len(d[3]) for d in metas.values()) == 62
    sub = [(m,m.show_viewport) for o in objects for m in o.modifiers if m.type=='SUBSURF']
    for m, _ in sub: m.show_viewport = False
    frames = (1, 603, 616, 624, 627, 660, 691, 928, 1356, 1374, 1375,
              1378, 1383, 1430, 1525, 1567, 1625, 1683, 1807)
    old = {i:read_pose(objects,i,arr) for i in frames}
    g = build_group(Nodes, objects[0].modifiers[MOD].node_group)
    for o in objects:
        u,v,lag,_,_ = metas[o.name]
        attribute(o.data, PREFIX+'u', u, 'FLOAT_VECTOR')
        attribute(o.data, PREFIX+'v', v, 'FLOAT_VECTOR')
        attribute(o.data, PREFIX+'lag', lag)
        m = o.modifiers.new(NAME, 'NODES')
        m.node_group = g
        mods = list(o.modifiers)
        # Must evaluate after R7's extension and before any topology-changing modifier.
        r7 = mods.index(o.modifiers[MOD])
        o.modifiers.move(len(mods)-1, r7+1)
    log = {}
    for frame in frames:
        now = read_pose(objects,frame,arr)
        peaks = []
        for name, (u,v,_,rows,tags) in metas.items():
            disp = now[name] - old[frame][name]
            length = np.linalg.norm(disp,axis=1)
            peaks.append(float(length.max()))
            assert np.array_equal(now[name][~u.any(1)], old[frame][name][~u.any(1)]), (frame,name,'pinned')
            for row in rows:
                top = row['distal_ring_joins_same_cup']
                joint = np.concatenate((top,np.flatnonzero(tags==row['original_floret_storage_id'])))
                assert np.max(np.linalg.norm(disp[joint]-disp[top[0]],axis=1)) < 3e-7, (frame,name,'joint')
        log[frame] = max(peaks)
        assert log[frame] <= MAX+3e-7
    assert all(log[i]==0. for i in (1,660,691,1430,1525,1567,1683,1807)), log
    assert len({round(log[i],7) for i in (1374,1375,1378,1383)}) >= 3, log
    for m, enabled in sub: m.show_viewport = enabled
    scene.frame_set(old_time[0], subframe=old_time[1])
    result = dict(input=base.name,input_sha256=base_digest,
                  authored_stalks=62,templates=21,native_peak_displacement_m=log,
                  original_R8_byte_recovery=False)
    if args.write:
        p = Path(args.write).resolve()
        assert p.suffix == '.blend' and p != base and not p.exists()
        assert p.parent.is_dir()
        bpy.context.preferences.filepaths.save_version = 0
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,check_existing=False)
        result.update(output=p.name,output_sha256=digest(p))
    print(json.dumps(result,sort_keys=True),flush=True)

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--r7-dir',required=True,type=Path)
    p.add_argument('--write',type=Path)
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
