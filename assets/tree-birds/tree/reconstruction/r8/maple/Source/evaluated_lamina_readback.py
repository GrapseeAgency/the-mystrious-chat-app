"""Optional isolated native before/after lamina readback. Saves no file."""
from five_and_seven import LIVE, DRY, SUBSET, bpy, np, coords, need, pair

d=bpy.data
active = d.scenes.new("Unsaved isolated maple silhouette measurement")
bpy.context.window.scene=active
objects=[]
for i in (0,1,4,7,11,14,17):
    a=d.collections[LIVE].objects[f"Leaf · seven lobes · {i:02d}"]
    b=d.collections[DRY].objects[f"Windrow · {i:02d}"]
    for branch,o in (("living",a),("landed",b)):
        c=o.copy(); c.hide_viewport=False; c.hide_render=False
        active.collection.objects.link(c); c.hide_set(False)
        objects.append((i,branch,c))
def measure():
    result={}
    for label,frame in (("summer",2897),("autumn",2972),("winter",3004)):
        active.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        for i,branch,c in objects:
            obj=c.evaluated_get(graph); m=obj.to_mesh()
            vertices=coords(m.vertices).astype(float)
            need(np.all(np.isfinite(vertices)), "nonfinite evaluated outline")
            m.calc_loop_triangles()
            area=np.array([p.area for p in m.loop_triangles if m.materials[p.material_index] is not None and any(k in m.materials[p.material_index].name for k in ("Lamina at the vascular fan", "Windrows | a winter on the lawn"))])
            need(len(area)>500 and np.all(np.isfinite(area)), (label,i,branch,len(m.vertices),len(m.loop_triangles),len(area),[(q.name if q else None) for q in m.materials], sorted(set(p.material_index for p in m.loop_triangles))))
            r=[round(float(np.sum(area)),8), int(np.count_nonzero(area<=1e-10)), len(area)]
            result[(label,i,branch)]=r
            obj.to_mesh_clear()
    return result
before=measure()
for i in SUBSET:
    a=d.collections[LIVE].objects[f"Leaf · seven lobes · {i:02d}"]
    b=d.collections[DRY].objects[f"Windrow · {i:02d}"]
    # Object.copy shares the source mesh, which is intentional for the readback.
    # Temporarily unlink readback clones from those data during the guarded authoring
    # step, then rebind the probes to the edited original without changing scene scope.
    probes=[(c,c.data) for j,branch,c in objects if j==i]
    for c,dat in probes: c.data=dat.copy()
    pair(a,b)
    for c,dat in probes: c.data=dat
after=measure()
control=[k for k in before if k[1]==0]
need(all(before[k]==after[k] for k in control), "the unchanged control is not exact")
changed=[k for k in before if k[1]!=0]
need(all(after[k][2]==before[k][2] for k in changed), "evaluated lamina topology changed")
need(all(after[k][1]<=before[k][1] for k in changed), "new collapsed triangles")
values=[after[k][0]/before[k][0] for k in changed]
need(all(.5 < x < 1 for x in values), "abnormal area change")
print("NATIVE EVALUATED LAMINA",len(changed),"matched summer/autumn/winter pairs;",
      "area ratios:",round(min(values),5),round(max(values),5),
      "same triangulation counts, no new collapsed triangles; untouched control exact")

