"""Inspect native Maple R7 instance-selection routes without writing a Blender master.

Run with Blender 4.3.2:
  blender -b Maple-Where-Years-Settle.blend --python-exit-code 1 \
      --python survey_palette.py -- palette-r7.json
"""
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path
import json
import sys
import bpy

MASTER = "864fbca97fff8195c9feb0525d9ecb1609c163a883996b75b4ff254d051f7fdb"
SCENE = "Maple | Between the Lobes"
LEDGER = "Maple | Staying with the Moss · Edit ledger"
LIVE = "07 | Inherited leaf palette · hidden in scene"
LANDED = "21 | In the litter · nineteen folded fans"
SOCKETS = ("Points", "Selection", "Instance", "Pick Instance", "Instance Index", "Rotation", "Scale")

def default(socket):
    val = getattr(socket, "default_value", None)
    if isinstance(val, (str, int, float, bool)) or val is None:
        return val
    if hasattr(val, "name"):
        return val.name
    return list(val) if hasattr(val, "__iter__") else type(val).__name__

def links(socket):
    return [[edge.from_node.name, edge.from_socket.identifier, edge.from_socket.name]
            for edge in socket.links if edge.is_valid]

def link_tree(socket, seen=None):
    """Follow only ancestors of this socket; preserve shared edges by identifier."""
    if seen is None:
        seen = set()
    records = []
    for edge in socket.links:
        if not edge.is_valid:
            continue
        node = edge.from_node
        key = (node.name, edge.from_socket.identifier)
        if key in seen:
            records.append({"shared": list(key)})
            continue
        seen.add(key)
        record = {
            "node": node.name, "type": node.bl_idname,
            "output": edge.from_socket.identifier,
            "operation": getattr(node, "operation", None),
            "domain": getattr(node, "domain", None),
            "child_group": getattr(getattr(node, "node_tree", None), "name", None),
            "inputs": [],
        }
        for inp in node.inputs:
            if inp.enabled and not inp.is_unavailable:
                record["inputs"].append({
                    "name": inp.name, "identifier": inp.identifier,
                    "default": default(inp), "inputs": link_tree(inp, seen),
                })
        records.append(record)
    return records

def palette(name):
    coll = bpy.data.collections[name]
    meshes = [o for o in coll.objects if o.type == "MESH"]
    if len(meshes) != 19 or len(coll.objects) != 19:
        raise RuntimeError(f"Unexpected objects in {name}")
    return [{"name": o.name, "mesh": o.data.name, "vertex_count": len(o.data.vertices),
             "materials": [mat.name if mat else None for mat in o.data.materials],
             "identity_properties": {k: str(o[k]) for k in o.keys() if not k.startswith("_")}}
            for o in sorted(meshes, key=lambda o: o.name)]

def describe(group, report):
    if group.name in report:
        return
    report[group.name] = {"instance_routes": [], "calls": []}
    layer = report[group.name]
    for node in group.nodes:
        if node.type == "GROUP" and node.node_tree:
            layer["calls"].append({"node": node.name, "group": node.node_tree.name,
                                   "inputs": {i.identifier: links(i) for i in node.inputs}})
            describe(node.node_tree, report)
        if node.bl_idname != "GeometryNodeInstanceOnPoints":
            continue
        row = {k: {"default": default(node.inputs[k]), "direct": links(node.inputs[k])}
               for k in SOCKETS}
        for k in ("Instance", "Instance Index"):
            row[k]["ancestors"] = link_tree(node.inputs[k])
        layer["instance_routes"].append({"node": node.name, "sockets": row})

def main():
    args = sys.argv[sys.argv.index("--")+1:]
    if len(args) != 1:
        raise SystemExit("Expected one report path after --")
    out = Path(args[0])
    if out.exists():
        raise FileExistsError(out)
    with Path(bpy.data.filepath).open("rb") as f:
        sha = file_digest(f, "sha256").hexdigest()
    if sha != MASTER:
        raise RuntimeError(f"Not the exact published Maple R7 master: {sha}")
    scene = bpy.data.scenes[SCENE]
    old = json.loads(bpy.data.texts[LEDGER].as_string())
    groups = {}
    actors = defaultdict(list)
    for r in old["actors"]:
        obj = scene.objects[r["actor"]]
        mod = obj.modifiers[r["modifier"]]
        if mod.type != "NODES" or mod.node_group is None:
            raise RuntimeError(f"Missing active Blender graph for {obj.name}/{mod.name}")
        actors[mod.node_group.name].append({
            "object": obj.name, "modifier": mod.name,
            "point_attributes": sorted(a.name for a in obj.data.attributes if a.domain=="POINT"),
        })
        describe(mod.node_group, groups)
    if sum(map(len, actors.values())) != 12:
        raise RuntimeError("Unexpected number of published Maple leaf-event actors")
    fall = [r for g in groups.values() for r in g["instance_routes"]
            if r["node"] == "A leaf remains after the tree moves on"]
    if len(fall) != 1 or fall[0]["sockets"]["Selection"]["direct"][0][0] != "Resting on the leaves":
        raise RuntimeError("Original active ground selector not found")
    receipt = {"master_sha256": sha, "scene": scene.name,
               "root_id": scene["tree_root_id"], "palettes": {n: palette(n) for n in (LIVE, LANDED)},
               "active_actors": dict(actors), "group_routes": groups}
    with out.open("x", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Maple R7 palette route audit: {len(groups)} graphs, 12 actors, two 19-shape palettes")

if __name__ == "__main__":
    main()
