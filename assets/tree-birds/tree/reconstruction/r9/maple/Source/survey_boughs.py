"""R9 reconstruction inventory, read only. Run against the published Maple R8.
blender -b Maple-Five-and-Seven-R8-Rebuilt.blend -t 2 --python-exit-code 1 \
  --python survey_boughs.py -- source-inventory.json
"""
from collections import Counter
from hashlib import file_digest
from pathlib import Path
import json
import sys

import bpy
import numpy as np

COMMIT = "e296f72819ddd423cef80e3402069a67ca5f6fdc"
MASTER = "8390cacdf609c9b590521bf9754dda123ef452071ff66724d57c5cd96b8d9a8d"
SCENE = "Maple | Between the Lobes"
ORIGIN = "Maple | Where the Wing Fell · origin"
LEDGER = "Maple | Staying with the Moss · Edit ledger"
IFIT = "Maple | Five and Seven reconstruction"

def export_inventory(target):
    d = bpy.data
    with Path(d.filepath).open("rb") as f:
        sha = file_digest(f, "sha256").hexdigest()
    if sha != MASTER or d.texts.get(IFIT) is None:
        raise RuntimeError("The published R8 master and its editable leaf variants are required")
    s = d.scenes[SCENE]
    original = d.scenes[ORIGIN]
    branch = [o for o in s.objects if o.type == "MESH" and o.name.startswith("Wood ")]
    if len(branch) < 2:
        raise RuntimeError("No original Maple branches")
    def meta(o):
        return dict(name=o.name, parent=o.parent.name if o.parent else None,
                    source_id=o.get("source_organ_id"), owner=o.get("source_parent_id"),
                    location=list(o.location), matrix=[list(x) for x in o.matrix_world],
                    vertex_count=len(o.data.vertices) if o.type == "MESH" else None,
                    modifiers=[(m.name, m.type, getattr(getattr(m, "node_group", None), "name", None))
                               for m in o.modifiers])
    def positions(o):
        a = np.empty((len(o.data.vertices),3),np.float32)
        o.data.vertices.foreach_get("co",a.ravel())
        m = np.array(o.matrix_world,dtype=float)
        return a.astype(float)@m[:3,:3].T+m[:3,3]
    source_crown={}
    for o in branch:
        pos=positions(o)
        if not len(pos):
            raise RuntimeError("empty original wood "+o.name)
        source_crown[o.name]={**meta(o),"basis_bounds":[pos.min(0).tolist(),pos.max(0).tolist()]}
    props=Counter()
    for o in s.objects:
        if o.type in ("MESH","CURVE","LATTICE","EMPTY"):
            props.update(o.keys())
    actors=[]
    for row in json.loads(d.texts[LEDGER].as_string())["actors"]:
        o=s.objects[row["actor"]]
        actors.append({**meta(o),"attributes":[(a.name,a.data_type,a.domain) for a in o.data.attributes]})
    if len(actors)!=12:
        raise RuntimeError("Unexpected source Maple carrier count")
    result=dict(input_commit=COMMIT,input_sha256=sha,root_id=s["tree_root_id"],
                origin_scene=original.name,origin_count=len(original.objects),
                original_scene=s.name,original_camera=s.camera.name if s.camera else None,
                branch_bases=source_crown,leaf_actors=actors,
                collection_counts={c.name:dict(Counter(o.type for o in c.all_objects)) for c in s.collection.children},
                source_property_counts=dict(sorted(props.items())),
                seed_candidates=[meta(o) for o in s.objects if o.type in ("MESH","CURVE") and
                    any(token in o.name.lower() for token in ("samara","wing","seed","sling","key ·"))],
                ledger_names=[t.name for t in d.texts if any(k in t.name.lower() for k in ("seed","wing","crown","wood","fork"))])
    with target.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
        f.write("\n")
    print("MAPLE R9 EXACT R8 INVENTORY",len(branch),"wood sources",len(actors),"leaf carriers")

if __name__=="__main__":
    (out,)=sys.argv[sys.argv.index("--")+1:]
    export_inventory(Path(out))
