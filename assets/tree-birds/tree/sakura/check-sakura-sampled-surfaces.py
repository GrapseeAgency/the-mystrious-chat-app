import bpy, json, sys
from collections import Counter
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
outfile=Path(args[0]); phase=args[1]
assert phase in ("dormant","bloom","leaf-out")
dg=bpy.context.evaluated_depsgraph_get(); O=bpy.data
def read_mesh(orig):
    o=orig.evaluated_get(dg)
    m=o.to_mesh()
    pts=[o.matrix_world @ q.co for q in m.vertices]
    m.calc_loop_triangles()
    faces=[tuple(t.vertices) for t in m.loop_triangles]
    b=tuple(min(q[k] for q in pts) for k in range(3))+tuple(max(q[k] for q in pts) for k in range(3))
    o.to_mesh_clear()
    return b,BVHTree.FromPolygons(pts,faces,all_triangles=True,epsilon=0)
wood={o.name:o for o in O.collections["01 Woody organs"].objects}
flowers=list(O.collections["03 Single flowers"].objects)
leaves=[o for o in O.collections["04 Alternate blades"].objects if "woody_branch_id" in o]
assert bool(flowers)==(phase=="bloom") and bool(leaves)==(phase=="leaf-out")
if flowers: assert all(o["petals"]==5 and o["woody_branch_id"] in wood for o in flowers)
if leaves: assert all(o["woody_branch_id"] in wood for o in leaves)
def parallel_meshes(objects):
    # Mapped only for actual separate flower/leaf meshes, not pedicels or stamens.
    pairs=0; contacts=0; worst=[]; degree=Counter()
    body=sorted([(o.name,*read_mesh(o)) for o in objects],key=lambda row:row[1][0])
    for i,(name,bb,tree) in enumerate(body):
        for other,b2,t2 in body[i+1:]:
            if b2[0]>bb[3]: break
            if bb[1]>b2[4] or bb[4]<b2[1] or bb[2]>b2[5] or bb[5]<b2[2]: continue
            pairs+=1
            contacts_here=tree.overlap(t2)
            if contacts_here:
                contacts+=1
                degree[name]+=1; degree[other]+=1
                if len(worst)<12: worst.append([name,other,len(contacts_here)])
    return {"evaluated_meshes":len(body),"aabb_candidate_pairs":pairs,"detected_pair_crossings":contacts,"distinct_objects_involved":len(degree),"some_crossings":worst}
wood_mesh={k:read_mesh(o) for k,o in wood.items()}
joins=[]
for name,o in wood.items():
    par=o["parent_id"]
    if not par: continue
    assert par in wood
    hit=wood_mesh[name][1].overlap(wood_mesh[par][1])
    if not hit: joins.append([name,par])
ob=bpy.data.objects["TRUNK"]
bpy.context.scene.frame_set(bpy.context.scene.frame_current)
report={"sample_phase":phase,"wood":len(wood),"flowers":len(flowers),"leaves":len(leaves),
        "woody_parent_links":len(wood)-1,"parent_child_branch_surfaces_without_detected_intersection":joins,
        "basal_graft_vertex_group_counts":{g.name:sum(v.weight>0 for p in ob.data.vertices for v in p.groups if v.group==g.index) for g in ob.vertex_groups},
        "flower_lamina_bvh":parallel_meshes(flowers),"leaf_lamina_bvh":parallel_meshes(leaves),
        "scope":"Evaluated static pose; Blender BVH may miss coplanar cases. Tube cross at parent-child fork is expected (does not alone prove visually smooth fused junctions). No continuous seasonal or wind clearance claim."}
outfile.write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))

