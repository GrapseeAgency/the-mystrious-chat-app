"""Held later-crown offline contact triage; positive BVH hits, not proof of clearance."""
import json
import sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

scene_file, manifest_file, graph_file = sys.argv[sys.argv.index("--")+1:]
parts={x["id"]:x for x in json.loads(Path(graph_file).read_text())["allParts"]}
bpy.ops.wm.open_mainfile(filepath=scene_file, load_ui=False)
manifest=json.loads(Path(manifest_file).read_text())
wood={s["id"]:s["parent"] for s in manifest["wood"]}
deps=bpy.context.evaluated_depsgraph_get()
entries=[]
for ob in bpy.context.scene.objects:
    role=parts.get(ob.name,{}).get("role")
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
entries.sort(key=lambda e:e[0][0]); active=[]; counts={}; pairs=[]; exposed_parent=set(); new_parent_hits=set(); floral_assembly_joins=set()
for e in entries:
    low,high,name,role,new,tree=e
    active=[p for p in active if p[1][0]>=low[0]]
    for p in active:
        low2,high2,name2,role2,new2,tree2=p
        kind="–".join(sorted((role,role2)))
        if any(low[k]>high2[k] or low2[k]>high[k] for k in [1,2]): continue
        if not tree.overlap(tree2): continue
        if parts[name]["rigParent"]==name2 or parts[name2]["rigParent"]==name:
            child=name if parts[name]["rigParent"]==name2 else name2
            if new or new2: new_parent_hits.add(child)
            exposed_parent.add(child)
            continue
        # The central receptacle physically grows directly on its own
        # stalk and the corolla surrounds it; the saved rig separately
        # parents the receptacle beneath the shared editable corolla.
        # Only this exact same-floral-station assembly relation is intended.
        if {role,role2}=={"flowerStalk","receptacle"}:
            stalk=name if role=="flowerStalk" else name2
            receptacle=name if role=="receptacle" else name2
            if stalk.removesuffix("-stalk")==receptacle.removesuffix("-receptacle"):
                floral_assembly_joins.add((stalk,receptacle))
                continue
        cat=("new" if new or new2 else "existing")+kind[0].upper()+kind[1:]
        counts[cat]=counts.get(cat,0)+1
        pairs.append([cat,name,name2])
    active.append(e)
bounds=[max(e[1][k] for e in entries)-min(e[0][k] for e in entries) for k in range(3)]
print("TRIAGE_JSON",json.dumps({"surfaces":len(entries),"wood":len(wood),"exactTriangleBVHDetectedPairs":counts,
  "pairIds":pairs,"explicitParentSurfaceIntersections":len(exposed_parent),"newParentSurfaceIntersections":len(new_parent_hits),
  "newWood":sum("-late" in x for x in wood),"boundsXYZm":bounds,
  "sameNamedFloralStalkReceptacleJoinCount":len(floral_assembly_joins),
  "edgeExclusions":"Only exactly named directly articulated parent-child joints and the explicitly same-named flower stalk/receptacle assembly.",
  "limitation":"Sample only; BVH may miss coplanarity or containment. This does not imply wind/interval or contact clearance."}))
