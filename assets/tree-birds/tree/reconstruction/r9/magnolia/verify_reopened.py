"""Independent fresh-file gate for Magnolia R9 Open Dome. Blender 4.3.2.

Open exact published R8 as input; after -- pass the freshly retrieved saved R9
native file. No file is written. Final receipt is one JSON line.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
script = Path(__file__).resolve().with_name("open_dome.py")
spec = importlib.util.spec_from_file_location("magnolia_open_dome_author", script)
author = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = author
spec.loader.exec_module(author)
SAMPLED = (1222, 1258, 3770, 5200, 9564, 9614, 9772, 9893)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


if bpy.app.version[:3] != (4, 3, 2):
    raise ValueError("Blender 4.3.2 required")
path, = sys.argv[sys.argv.index("--") + 1:]
saved = Path(path).resolve(strict=True)
parent = Path(bpy.data.filepath).resolve()
parent_hash, saved_hash = digest(parent), digest(saved)
if parent == saved or parent_hash != author.R8_SHA or saved_hash == parent_hash:
    raise ValueError("independent reopen requires exact R8 and different saved R9 bytes")
start = {}
for tag, lead, field_prefix, profile in author.SCOPES:
    scene, = [s for s in bpy.data.scenes if s.name.startswith(tag + " ")]
    bpy.context.window.scene = scene
    targets = author.enroll(scene, lead, field_prefix)
    start[profile] = (author.native_source_signature(scene), tuple(o.name for o in targets),
                      {f:author.snapshot(scene, targets, f) for f in SAMPLED})
if bpy.ops.wm.open_mainfile(filepath=str(saved), load_ui=False, use_scripts=False) != {"FINISHED"}:
    raise ValueError("failed to reopen exact downloaded master")
if Path(bpy.data.filepath).resolve() != saved:
    raise ValueError("Wrong reopened master")
forms = {}
for tag, lead, field_prefix, profile in author.SCOPES:
    scene, = [s for s in bpy.data.scenes if s.name.startswith(tag + " ")]
    bpy.context.window.scene = scene
    source, names, original = start[profile]
    if author.native_source_signature(scene) != source:
        raise ValueError(f"{profile}: inherited R8 mesh/shape-key coordinates changed on disk")
    targets = sorted((x for x in scene.objects if x.modifiers.get(author.field.MODIFIER)),
                     key=lambda x:x.name)
    if tuple(o.name for o in targets) != names:
        raise ValueError(f"{profile}: saved target roster does not match enrolled R8 objects")
    g = {o.modifiers[author.field.MODIFIER].node_group for o in targets}
    if len(g) != 1 or None in g:
        raise ValueError(f"{profile}: expected one native shared evaluator")
    group, = g
    if "protected collar" not in group.name or not all(o.modifiers[author.field.MODIFIER].show_viewport and
          o.modifiers[author.field.MODIFIER].show_render for o in targets):
        raise ValueError(f"{profile}: persisted geometry should be enabled and labeled")
    trunk, = [o for o in targets if o.get("V67 ID")=="trunk"]
    nodes = trunk.modifiers["Axil • bearing the weight"].node_group.nodes
    proxies = []
    for n in nodes:
        if n.bl_idname == "GeometryNodeObjectInfo" and n.name.endswith(" / after pressure"):
            o = n.inputs["Object"].default_value
            label = o.get(author.CONTACT_ROLE, "")
            if (not label or not o.hide_render or not o.hide_viewport or
                o.modifiers.get(author.field.MODIFIER) or o.data != scene.objects[label].data):
                raise ValueError(f"{profile}: original invisible fork input drift")
            proxies.append(label)
    if len(set(proxies)) != 10:
        raise ValueError(f"{profile}: missing original ten linked pre-overlay branch contacts")
    proof = []
    for f in SAMPLED:
        row = author.compare(scene, targets, author.field.PROFILES[profile], f, original[f])
        proof.append(row)
        print("MAGNOLIA FRESH POSE " + json.dumps({"form":profile,**row},sort_keys=True),flush=True)
    forms[profile] = {"source_cage_signature_r8_exact":source,"native_v67_axes":1016,
                      "overlay_targets":len(targets),"original_linked_contacts":len(proxies),"proof":proof}
print("MAGNOLIA R9 FRESH NATIVE " + json.dumps(
    {"parent_sha256":parent_hash,"output_sha256":saved_hash,"output_bytes":saved.stat().st_size,
     "forms":forms,"original_r9_recovered":False},sort_keys=True),flush=True)
