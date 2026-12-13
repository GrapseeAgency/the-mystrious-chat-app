"""Check actual evaluated lamina triangles for this one snapshot."""
from pathlib import Path
import json
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

scene=bpy.context.scene
graph=bpy.context.evaluated_depsgraph_get()
rows=[]
for raw in scene.objects:
    if raw.get("kind")!="source-leaf":
        continue
    obj=raw.evaluated_get(graph)
    mesh=obj.data
    xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get("co",xyz.ravel())
    mat=np.array(obj.matrix_world,dtype=float)
    # The original palmate template has a 526-vertex blade before the petiole.
    surface=(xyz[:526]@mat[:3,:3].T+mat[:3,3]).astype(np.float32)
    rows.append((surface.min(0),surface.max(0),surface,mesh,raw["source_organ_id"]))
rows.sort(key=lambda r:r[0][0])
accelerators={}
def tree(i):
    if i not in accelerators:
        row=rows[i]
        mesh=row[3]
        mesh.calc_loop_triangles()
        tri=np.empty((len(mesh.loop_triangles),3),dtype=np.int32)
        mesh.loop_triangles.foreach_get("vertices",tri.ravel())
        tri=tri[np.all(tri<526,axis=1)]
        assert len(tri)==945
        accelerators[i]=BVHTree.FromPolygons(row[2].tolist(),tri.tolist(),all_triangles=True,epsilon=0)
    return accelerators[i]
hits=[]
boxes=0
for i,a in enumerate(rows):
    for j in range(i+1,len(rows)):
        b=rows[j]
        if b[0][0]>a[1][0]:
            break
        if np.any(a[0]>b[1]) or np.any(b[0]>a[1]):
            continue
        boxes+=1
        intersection=tree(i).overlap(tree(j))
        if intersection:
            hits.append([a[4],b[4],len(intersection)])
out={"day":scene["source_day"],"positive_leaf_blades":len(rows),"all_blade_pairs":len(rows)*(len(rows)-1)//2,
     "overlapping_bounds":boxes,"detected_lamina_crossings":hits,
     "scope":"static evaluated membrane triangles only; no continuous animation or bark/bird/stem contact proof"}
if __name__=="__main__":
    target=Path(sys.argv[sys.argv.index("--")+1])
    target.write_text(json.dumps(out,indent=2)+"\n")
    print("Checked",out["positive_leaf_blades"],"blades;",len(hits),"intersecting pairs")
