"""Reconstruct Yasumi on R7 Nenrin in stock Blender 4.3.2; not an original R8 file.

blender -b Wisteria-Nenrin.blend --disable-autoexec --python-exit-code 17 --python yasumi.py
Set YASUMI_SAVE to a new .blend path to save after checks. Without it, audit only.
"""
import hashlib
import itertools
import os
from pathlib import Path

import bpy
from mathutils import Euler

R7 = "69210b2a3c74d0e99a70acd08aa93acb73aec7de6107cf8e07989000be417684"
ENTRY, CALM, STILL, EXIT = 137, 151, 159, 176
ANCHOR = 155
PATH = "rotation_euler"
DELTA = "delta_rotation_euler"
HOOKS = [f"Hooked apex • {i:02}" for i in range(4)]
COLLAR = "Collar • growing apex"
FRAMES = (1, 129, 137, 143, 151, 153, 155, 157, 159, 169, 171, 173, 175,
          176, 217, 253, 254, 726, 978)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (10.0 + x * (-15.0 + 6.0 * x))


def rest_weight(frame):
    return ease((frame-ENTRY)/(CALM-ENTRY)) * ease((EXIT-frame)/(EXIT-STILL))


def descendants(hook):
    queue = list(hook.children)
    result = []
    while queue:
        node = queue.pop()
        result.append(node)
        queue.extend(node.children)
    return tuple(sorted(result, key=lambda node: node.name))


def frozen_geometry(e):
    return tuple(tuple(v.co) for v in e.data.vertices)


def close_matrix(a, b):
    return max(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)) < 3e-6


def world_samples(scene, hooks, passengers):
    results = {}
    for f in FRAMES:
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        c = bpy.data.objects[COLLAR].evaluated_get(dg).matrix_world.translation.copy()
        nodes = [bpy.data.objects[n].evaluated_get(dg) for n in (COLLAR, "A · stem", "A · root0")]
        controls = [
            (e.hide_render, e.hide_viewport,
             None if (e.hide_render and e.hide_viewport) else e.matrix_world.copy(),
             None if (e.hide_render and e.hide_viewport) else frozen_geometry(e))
            for e in nodes
        ]
        hooks_world = []
        for h, family in zip(hooks, passengers):
            e = h.evaluated_get(dg)
            m = None if (e.hide_render and e.hide_viewport) else e.matrix_world.copy()
            attached = []
            inverse = m.inverted() if m is not None and abs(m.determinant()) > 1e-10 else None
            for original in family:
                child = original.evaluated_get(dg)
                # Blender may leave a doubly hidden organ's evaluated matrix
                # stale, or at its last visible pose, while scrubbing. That is
                # not an attachment position. Compare visibility at every
                # sample, and compare actual matrices whenever visible.
                culled = child.hide_render and child.hide_viewport
                pose = None if culled else child.matrix_world.copy()
                local = inverse @ pose if inverse is not None and pose is not None else None
                attached.append((child.name, local, pose, child.hide_render, child.hide_viewport))
            assert m is not None or all(pose is None for _, _, pose, _, _ in attached)
            poses = tuple(m @ v.co - c for v in e.data.vertices) if m is not None else ()
            hooks_world.append((m, poses, attached, e.hide_render, e.hide_viewport))
        results[f] = (controls, hooks_world)
    return results


def max_arc(samples, hook_idx, frames=(151,153,155,157,159)):
    poses = [samples[f][1][hook_idx][1] for f in frames]
    return max((a-b).length for x,y in itertools.combinations(poses,2)
               for a,b in zip(x,y)) * 1000


def reconstruct():
    with open(bpy.data.filepath, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == R7, "not exact R7 Nenrin"
    scene = bpy.context.scene
    assert (scene.frame_start, scene.frame_end) == (1, 1092)
    assert scene.timeline_markers["Young dormant vine"].frame == ANCHOR
    hooks = [bpy.data.objects[n] for n in HOOKS]
    previous_frame = scene.frame_current
    passengers = tuple(map(descendants, hooks))
    print('Yasumi original hook passengers:', [[o.name for o in x] for x in passengers], flush=True)
    for h in hooks:
        assert h.type == "MESH" and h.parent is None and not h.constraints
        assert h.rotation_mode == "XYZ" and h.animation_data and h.animation_data.action
        assert not h.animation_data.nla_tracks and not h.animation_data.drivers
        assert not h.data.shape_keys and not h.modifiers
        assert all(abs(v) < 1e-8 for v in h.delta_rotation_euler)
        assert not any(c.data_path == DELTA for c in h.animation_data.action.fcurves)
    if os.environ.get('YASUMI_ISOLATED_AUDIT') == '1':
        assert not os.environ.get('YASUMI_SAVE'), 'isolated audit does not create a full master'
        keep = set(HOOKS + [COLLAR, 'A · stem', 'A · root0'])
        keep.update(o.name for group in passengers for o in group)
        scene.camera = None
        bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.name not in keep])
    def original_attachment(child):
        action = child.animation_data.action
        return (child.parent.name, child.parent_type, tuple(tuple(v) for v in child.matrix_parent_inverse),
                action.name, tuple((c.data_path, c.array_index,
                                   tuple((tuple(k.co), tuple(k.handle_left), tuple(k.handle_right),
                                          k.interpolation) for k in c.keyframe_points))
                                  for c in action.fcurves))
    original_seats = {child.name: original_attachment(child)
                      for family in passengers for child in family}
    before = world_samples(scene, hooks, passengers)
    for h in hooks:
        old = h.animation_data.action
        orig = [old.fcurves.find(PATH, index=i) for i in range(3)]
        assert all(c and c.range().x <= ENTRY <= EXIT <= c.range().y for c in orig)
        copy = old.copy()
        copy.name = f"Yasumi · {h.name} · original channels plus winter rest"
        old.use_fake_user = True
        h.animation_data.action = copy
        h["Yasumi · original action"] = old.name
        correction = [copy.fcurves.new(DELTA, index=i, action_group="Yasumi · young dormant rest")
                      for i in range(3)]
        settled = [c.evaluate(ANCHOR) for c in orig]
        history = None
        for i in range((EXIT - ENTRY)*4+1):
            t = ENTRY + i/4
            w = rest_weight(t)
            orig_pose = [c.evaluate(t) for c in orig]
            orig_q = Euler(orig_pose,"XYZ").to_quaternion()
            target = Euler([(1-w)*p+w*q for p,q in zip(orig_pose,settled)],"XYZ").to_quaternion()
            q_delta = target @ orig_q.inverted()
            delta = q_delta.to_euler("XYZ", history) if history is not None else q_delta.to_euler("XYZ")
            history = delta
            for c, val in zip(correction,delta):
                key = c.keyframe_points.insert(t, float(val) if w else 0.0, options={'FAST'})
                key.interpolation = "LINEAR"
        for c in correction:
            c.extrapolation = "CONSTANT"
            c.update()
    after = world_samples(scene, hooks, passengers)
    assert original_seats == {child.name: original_attachment(child)
                              for family in passengers for child in family}
    for f in FRAMES:
        assert before[f][0] == after[f][0], f"protected growth changed at {f}"
        for idx,(old,new) in enumerate(zip(before[f][1],after[f][1])):
            assert old[3:] == new[3:], (f, "hook visibility", idx)
            if old[0] is not None:
                assert new[0] is not None and old[0].translation == new[0].translation, (f,"hook base",idx)
            assert len(old[1]) == len(new[1]), (f,"topology",idx)
            assert len(old[2]) == len(new[2]), (f, "attached organ count", idx)
            for a, b in zip(old[2], new[2]):
                assert a[0] == b[0] and a[3:] == b[3:], (f, "attachment or visibility", a[0])
                assert (a[1] is None) == (b[1] is None), (f, "degenerate hook", a[0])
                if a[1] is not None:
                    assert close_matrix(a[1], b[1]), (f, "organ drift relative to hook", a[0])
            if f <= ENTRY or f >= EXIT:
                assert old == new, (f,"outside rest",idx)
    for i,n in enumerate(HOOKS):
        raw = max_arc(before,i)
        damped = max_arc(after,i)
        assert raw > 1.0 and damped < 1.0 and damped < raw * .2, (n,raw,damped)
        print(f"{n}: collar-relative motion {raw:.4f} mm to {damped:.4f} mm")
    print(f"Exact original seats and visibility; visible seats follow unchanged parent-local pose at {len(FRAMES)} sampled source dates.")
    scene.frame_set(previous_frame)
    out = os.environ.get("YASUMI_SAVE")
    if out:
        out = Path(out).resolve()
        assert out.suffix == ".blend" and not out.exists() and out != Path(bpy.data.filepath).resolve()
        bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, copy=True)


if __name__ == "__main__":
    reconstruct()
