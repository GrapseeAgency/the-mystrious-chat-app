"""Held later-crown offline contact triage; positive BVH hits, not proof of clearance."""
import json
import sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

scene_file, manifest_file = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=scene_file, load_ui=False)
manifest=json.loads(Path(manifest_file).read_text())
wood={s["id"]:s["parent"] for s in manifest["wood"]}
deps=bpy.context.evaluated_depsgraph_get()
entries=[]
for ob in bpy.context.scene.objects:
    role="wood" if ob.name in wood else "flower" if ob.name.endswith("-flower") and any(m and m.name.startswith("outer") for m in ob.data.materials) else "bud" if ob.name.endswith("-flower") and any(m and m.name.startswith("bud") for m in ob.data.materials) else "leaf" if ob.name.endswith(("-leaf","-leaf-falling")) else None
    if role is None: continue
    ev=ob.evaluated_get(deps)
    mesh=ev.to_mesh()
    coords=[ev.matrix_world@q.co for q in mesh.vertices]
    if not coords: continue
    bmin=tuple(min(p[k] for p in coords) for k in range(3)); bmax=tuple(max(p[k] for p in coords) for k in range(3))
    mesh.calc_loop_triangles()
    tree=BVHTree.FromPolygons(coords,[tuple(f.vertices) for f in mesh.loop_triangles],all_triangles=True)
    ev.to_mesh_clear()
    entries.append((bmin,bmax,ob.name,role,"-late" in ob.name,tree))
entries.sort(key=lambda e:e[0][0]); active=[]; counts={}; pairs=[]; exposed_parent=set(); new_parent_hits=set()
for e in entries:
    low,high,name,role,new,tree=e
    active=[p for p in active if p[1][0]>=low[0]]
    for p in active:
        low2,high2,name2,role2,new2,tree2=p
        if role==role2=="flower": kind="flowerFlower"
        elif role==role2=="bud": kind="budBud"
        elif role=="bud" or role2=="bud": kind="budWood" if "wood" in (role,role2) else "budFlower" if "flower" in (role,role2) else "budLeaf"
        elif role==role2=="wood":kind="woodWood"
        elif role==role2=="leaf":kind="leafLeaf"
        elif role=="leaf" or role2=="leaf":kind="leafWood" if role=="wood" or role2=="wood" else "leafFlower"
        else:kind="flowerWood"
        if any(low[k]>high2[k] or low2[k]>high[k] for k in [1,2]): continue
        if not tree.overlap(tree2): continue
        if kind=="woodWood" and (wood[name]==name2 or wood[name2]==name):
            child=name if wood[name]==name2 else name2
            if new or new2: new_parent_hits.add(child)
            exposed_parent.add(child)
            continue
        cat=("new" if new or new2 else "existing")+kind[0].upper()+kind[1:]
        counts[cat]=counts.get(cat,0)+1
        pairs.append([cat,name,name2])
    active.append(e)
bounds=[max(e[1][k] for e in entries)-min(e[0][k] for e in entries) for k in range(3)]
print("TRIAGE_JSON",json.dumps({"surfaces":len(entries),"wood":len(wood),"exactTriangleBVHDetectedPairs":counts,
  "pairIds":pairs,"explicitParentSurfaceIntersections":len(exposed_parent),"newParentSurfaceIntersections":len(new_parent_hits),
  "newWood":sum("-late" in x for x in wood),"boundsXYZm":bounds,
  "limitation":"Sample only; BVH may miss coplanarity or containment. This does not imply wind/interval or contact clearance."}))
