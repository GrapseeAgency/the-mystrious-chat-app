"""Reconstruct Maple Five and Seven on the exact published R7 master, not lost R8 bytes.

Dry run (no .blend persisted):
  blender -b Maple-Where-Years-Settle.blend -t 2 --python-exit-code 1 \
    --python five_and_seven.py -- receipt.json
Append a fresh .blend destination only on the verified GitHub persistence pipeline.
"""
import argparse
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path
import sys

import bpy
import numpy as np

R7 = "864fbca97fff8195c9feb0525d9ecb1609c163a883996b75b4ff254d051f7fdb"
R7_COMMIT = "ae7025417ea8b970620a3bb5cebb45eec799f677"
LIVE = "07 | Inherited leaf palette · hidden in scene"
DRY = "21 | In the litter · nineteen folded fans"
SCENE = "Maple | Between the Lobes"
LEDGER = "Maple | Staying with the Moss · Edit ledger"
MARK = "Maple | Five and Seven reconstruction"
SUBSET = (1, 4, 7, 11, 14, 17)
RAYS, OUTER = 105, 421

def need(condition, label):
    if not condition:
        raise RuntimeError(label)

def coords(points):
    result = np.empty((len(points), 3), dtype=np.float32)
    points.foreach_get("co", result.ravel())
    return result

def guide(mesh):
    a = mesh.attributes["sv_guide"]
    need(a.domain == "POINT" and a.data_type == "FLOAT_VECTOR", "native side-vein guide changed")
    result = np.empty((len(a.data), 3), dtype=np.float32)
    a.data.foreach_get("vector", result.ravel())
    return result

def topology(mesh):
    row = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get("vertex_index", row)
    mats = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("material_index", mats)
    return row.tobytes(), mats.tobytes()

def selector(node, expected_collection):
    pin = node.inputs["Instance Index"]
    need(len(pin.links) == 1 and node.inputs["Pick Instance"].default_value,
         f"{node.name}: missing instance selection")
    source = pin.links[0].from_node
    need(source.bl_idname == "GeometryNodeInputNamedAttribute" and source.data_type == "INT"
         and source.inputs["Name"].default_value == "variant", f"{node.name}: not the original variant field")
    collection = node.inputs["Instance"].links[0].from_node
    need(collection.bl_idname == "GeometryNodeCollectionInfo"
         and collection.inputs["Collection"].default_value.name == expected_collection
         and collection.inputs["Separate Children"].default_value, f"{node.name}: palette mismatch")

def verify_actor_routes():
    d = bpy.data
    scene = d.scenes[SCENE]
    ledger = json.loads(d.texts[LEDGER].as_string())
    counts = Counter()
    need(len(ledger["actors"]) == 12, "expected the 12 native leaf event actors")
    for row in ledger["actors"]:
        obj = scene.objects[row["actor"]]
        g = obj.modifiers[row["modifier"]].node_group
        selector(g.nodes["Current cohort · never realize"], LIVE)
        landed = g.nodes["The previous leaf is still here"].node_tree.nodes["A leaf remains after the tree moves on"]
        selector(landed, DRY)
        need(landed.inputs["Selection"].links[0].from_node.name == "Resting on the leaves", "lost the resting gate")
        attr = obj.data.attributes["variant"]
        need(attr.domain == "POINT" and attr.data_type == "INT", "variant attribute not native")
        ids = np.empty(len(attr.data), dtype=np.int32)
        attr.data.foreach_get("value", ids)
        need(np.all((0 <= ids) & (ids < 19)), "invalid variant index")
        counts.update(int(i) for i in ids)
    need(set(counts) == set(range(19)), "one or more palette entries are not in use")
    return counts

def radial_profile(living):
    """Reduce only the two basal lobes, between their authored sinuses."""
    mesh = living.data
    basis = coords(mesh.shape_keys.reference_key.data).astype(np.float64)
    r = np.linalg.norm(basis[OUTER:OUTER + RAYS] - basis[0], axis=1)
    g = guide(mesh).astype(np.int32)
    ratio = np.ones(RAYS)
    ledger = []
    for lo, hi in ((168, 169), (180, 181)):  # outermost ring, two flanks of lobe 0 and 6
        left, right = sorted((g[lo, 0] - OUTER, g[hi, 0] - OUTER))
        crest = g[lo, 2] - OUTER
        need(0 <= left < crest < right < RAYS and g[hi, 2] - OUTER == crest,
             f"{living.name}: original basal lobe guide changed")
        angles = np.unwrap(np.arctan2(basis[OUTER + left:OUTER + right + 1, 0] - basis[0, 0],
                                      basis[OUTER + left:OUTER + right + 1, 1] - basis[0, 1]))
        t = (angles - angles[0]) / (angles[-1] - angles[0])
        need(np.all(np.diff(t) > 0), f"{living.name}: basal rays have unexpected order")
        shoulder = (1-t)*r[left] + t*r[right] + .075*min(r[left], r[right])*4*t*(1-t)
        segment = r[left:right+1]
        selected = 1 - .96*np.maximum(0., 1 - shoulder/segment)
        selected[[0, -1]] = 1
        ratio[left:right+1] = selected
        need(.16 < ratio[crest] < .78, f"{living.name}: not a readable basal reduction")
        ledger.append({"first_sinus_ray": int(left), "last_sinus_ray": int(right),
                       "original_basal_crest_ray": int(crest), "crest_ratio": float(ratio[crest])})
    weight = np.ones(len(basis), dtype=np.float64)
    weight[1:526] = np.tile(ratio, 5)
    # Align each original fine vein with the same radial map as its lamina. Use
    # living Basis directions for both states so folding cannot change identity.
    outer = basis[OUTER:OUTER + RAYS, :2] - basis[0, :2]
    vein = basis[582:, :2] - basis[0, :2]
    theta = np.arctan2(outer[:, 0], outer[:, 1])
    phi = np.arctan2(vein[:, 0], vein[:, 1])
    order = np.argsort(theta)
    xp, yp = theta[order], ratio[order]
    need(np.min(np.diff(xp)) > 1e-6, f"{living.name}: ambiguous ray directions")
    weight[582:] = np.interp(phi, xp, yp, period=2*np.pi)
    need(np.all(weight[526:582] == 1), "petiole seat must not move")
    return weight, ledger

def deform(points, weight):
    old = coords(points)
    fresh = (old[0] + (old - old[0]) * weight[:, None]).astype(np.float32)
    fixed = weight == 1.
    fresh[fixed] = old[fixed]   # preserve exact authored float bytes outside scope
    need(np.array_equal(fresh[526:582], old[526:582]) and np.all(np.isfinite(fresh)), "invalid seat/positions")
    points.foreach_set("co", fresh.ravel())
    return int(np.count_nonzero(np.any(fresh != old, axis=1)))

def pair(living, litter):
    a, b = living.data, litter.data
    need(len(a.vertices) == len(b.vertices) == 694 and topology(a) == topology(b),
         f"{living.name}: live/dry index lineage changed")
    need(a.shape_keys is not None and b.shape_keys is None, "unexpected inherited shape layers")
    need(np.array_equal(guide(a), guide(b)), "live/dry landmark correspondence differs")
    need(a.users == b.users == 1, "unexpected unrelated mesh user")
    w, lobes = radial_profile(living)
    meshes = {}
    for obj in (living, litter):
        m = obj.data
        saved = topology(m)
        layers = {}
        # A Mesh datablock and its reference shape are distinct stored coordinate
        # arrays in this master. Preserve both, plus each independently posed key.
        layers["mesh"] = deform(m.vertices, w)
        if m.shape_keys:
            for key in m.shape_keys.key_blocks:
                layers[key.name] = deform(key.data, w)
        m.update()
        need(topology(m) == saved, "topology or material slots changed")
        meshes[obj.name] = layers
    return {"basal_lobes": lobes, "stored_coordinates_changed": meshes}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("receipt", type=Path)
    p.add_argument("out_blend", nargs="?", type=Path)
    args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    d = bpy.data
    with Path(d.filepath).open("rb") as f:
        master = file_digest(f, "sha256").hexdigest()
    need(master == R7, f"Open the exact published R7 master, not {master}")
    need(not any(p.exists() for p in (args.receipt, args.out_blend) if p is not None), "Never overwrite a prior file")
    need(d.texts.get(MARK) is None, "Do not repeat a prior patch")
    counts = verify_actor_routes()
    live = d.collections[LIVE].objects
    dry = d.collections[DRY].objects
    need(len(live) == len(dry) == 19, "expected both original nineteen-shape collections")
    audit = {}
    for i in SUBSET:
        branch, litter = live[f"Leaf · seven lobes · {i:02d}"], dry[f"Windrow · {i:02d}"]
        need(litter["from_lamina"] == branch.name and litter["variant_id"] == i, "paired identity mismatch")
        audit[i] = pair(branch, litter)
    need(verify_actor_routes() == counts, "original carrier indices changed")
    result = {
        "reconstruction": MARK, "input_commit": R7_COMMIT, "input_sha256": master,
        "five_lobed_indices": list(SUBSET), "seven_lobed_indices": sorted(set(range(19))-set(SUBSET)),
        "original_carrier_variant_point_counts": dict(sorted(counts.items())), "edit": audit,
        "kept": "Original palette and object names/order, carrier indices, attached/falling/landed selectors, wood, petiole seats, timing, stored keys and material topology.",
        "limits": "Scripted reconstruction, not the original R8 bytes; metrics are in-memory structural checks, not a render or application test.",
    }
    d.texts.new(MARK).from_string(json.dumps(result, indent=2, ensure_ascii=False))
    if args.out_blend:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.out_blend.resolve()), compress=True)
        with args.out_blend.open("rb") as f:
            result["saved_sha256"] = file_digest(f, "sha256").hexdigest()
    with args.receipt.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Maple Five and Seven: {len(audit)} paired authoring edits; untouched station identities {sum(counts.values()):,}.")

if __name__ == "__main__":
    main()

