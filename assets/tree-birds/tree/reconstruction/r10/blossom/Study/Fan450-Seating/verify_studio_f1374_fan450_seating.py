"""Read-only one-frame Fan450 seating check, Blender 4.3.2 on Linux x86-64.

Usage (run from a shell; input must be the exact pinned published master):
  timeout --signal=TERM --kill-after=10s 290s blender -b --disable-autoexec \
    Yoshino-R10-Nursery-Cork-Studio.blend -t 2 --python-exit-code 1 \
    --python verify_studio_f1374_fan450_seating.py

Allow sufficient available/shared RAM for the native depsgraph; the time limit
is not a memory guard. No render or save. A temporary geometry-node copy and
in-memory Face provenance attribute are restored; only stdout is emitted.
The adjacent receipt records the prior native measurement. This standalone
packaging uses the same native operations; it was not separately run in Blender.
"""
from hashlib import file_digest, sha256
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SOURCE = "65a8d5cb9feba69f8ed11c8cd3019bae9f7d791fadd524e36570f517f31922c2"
STUDIO = "Fork / Yoshino"
BANK = "Fan | clustered flowers"
DEFAULT = "Yoshino | from a single bud"
ID, FRAME = 450, 1374
OWNER = "Fan 01 | B03"
TAG = "_fan450_axis_face_provenance_only"
AXES = (100, 98, 0)
EXPECTED = {100: [100, 5271, 5, 9, 98, 6, 252.4724, 13.3446],
            98: [98, 5142, 7, 12, 0, 24, 229.5245, 16],
            0: [0, 0, 10, 27, -1, 3, 149, 73]}
EXPECTED_COMPOSITE_SHA256 = "a331bcb89a0a9f1cdfe97e0b9b33d6fb5d2b00673735a8ff9ff4d379e8d4997b"
EXPECTED_INSTANCE = [450, 2147483647, 2147483647, 2147483647, 2147483647, 2147483647, 2147483647, 2147483647]
EXPECTED_ORIGIN = [-2.525068759918213, -3.3010289669036865, 4.091166019439697]


def sha(p):
    with p.open("rb") as f:return file_digest(f,"sha256").hexdigest()

def input_socket(s,name):
    z=[a for a in s if a.enabled and a.name==name]
    assert len(z)==1,(name,len(z))
    return z[0]

def readonly_station_tap(bank,L):
    mod,=[m for m in bank.modifiers if m.type=="NODES" and m.node_group and m.node_group.name.startswith("Light Along the Spurs | same return sites | Fan | clustered")]
    original=mod.node_group; G=original.copy()
    nodes=G.nodes; links=G.links
    def put(geo,label,data_type,v,constant=None):
        node=nodes.new("GeometryNodeStoreNamedAttribute");node.domain="POINT";node.data_type=data_type
        input_socket(node.inputs,"Name").default_value=label
        links.new(geo,input_socket(node.inputs,"Geometry"))
        target=input_socket(node.inputs,"Value")
        if v is not None:links.new(v,target)
        else:target.default_value=constant
        return input_socket(node.outputs,"Geometry")
    raw=input_socket(nodes["Group Input"].outputs,"Geometry")
    later=[li.to_socket for li in raw.links]
    stamped=put(raw,"__studio_one_corymb_storage_id","INT",nodes.new("GeometryNodeInputIndex").outputs[0])
    for to in later:links.new(stamped,to)
    instance=nodes["Instance on Points"]
    point,=input_socket(instance.inputs,"Points").links
    selection=input_socket(instance.inputs,"Selection")
    g0=put(point.from_socket,"__studio_one_corymb_selected","BOOLEAN",selection.links[0].from_socket if selection.links else None,selection.default_value)
    active,=[n for n in nodes if n.type=="GROUP_OUTPUT" and n.is_active_output]
    links.new(g0,input_socket(active.inputs,"Geometry"))
    try:
        mod.node_group=G;L.update()
        dg=bpy.context.evaluated_depsgraph_get(); e=bank.evaluated_get(dg); m=e.to_mesh()
        try:
            at=m.attributes["__studio_one_corymb_storage_id"].data
            indices=[j for j in range(len(at)) if at[j].value==ID]
            j,=indices
            return e.matrix_world@m.vertices[j].co,bool(m.attributes["__studio_one_corymb_selected"].data[j].value),j
        finally:e.to_mesh_clear()
    finally:
        mod.node_group=original;L.update();bpy.data.node_groups.remove(G)

def invariant(mesh, ob):
    xs=np.empty(len(mesh.vertices)*3,"f4");ii=np.empty(len(mesh.loops),"i4");nt=np.empty(len(mesh.polygons),"i4")
    mesh.vertices.foreach_get("co",xs);mesh.loops.foreach_get("vertex_index",ii);mesh.polygons.foreach_get("loop_total",nt)
    M=np.asarray(ob.matrix_world,dtype="<f8")
    h=sha256()
    for a in (xs,ii,nt,M):h.update(a.tobytes())
    return {"mesh_local_topology_positions_world_SHA256":h.hexdigest(),"vertices":len(mesh.vertices),"loops":len(mesh.loops),"polygons":len(mesh.polygons)}

def snapshot(wood, layer, tagged=False):
    layer.update();dg=bpy.context.evaluated_depsgraph_get();e=wood.evaluated_get(dg)
    assert e.original==wood and not e.hide_render and not e.hide_viewport and e.type=="MESH"
    mesh=e.to_mesh()
    try:
        sig=invariant(mesh,e)
        if not tagged:return sig,None
        label=mesh.attributes.get(TAG)
        assert label and label.domain=="FACE" and label.data_type=="INT"
        ids=np.empty(len(mesh.polygons),"i4");label.data.foreach_get("value",ids)
        assert all(int(x) in {-1,*AXES} for x in np.unique(ids))
        got={k:int(np.sum(ids==k)) for k in AXES}
        assert all(x>10 for x in got.values()),got
        mesh.calc_loop_triangles(); points=[e.matrix_world@p.co for p in mesh.vertices]
        tri={k:[] for k in AXES}
        for f in mesh.loop_triangles:
            k=int(ids[f.polygon_index])
            if k not in tri:continue
            v=tuple(f.vertices)
            a,b,c=(points[j] for j in v)
            if (b-a).cross(c-a).length>2e-11:tri[k].append(v)
        assert all(len(x)>10 for x in tri.values())
        return sig,(points,tri,got)
    finally:e.to_mesh_clear()

def face_provenance(wood,layer):
    table={r[0]:r for r in json.loads(wood["axis_table"])}
    assert all(table[k]==EXPECTED[k] for k in AXES)
    assert wood.get("parent_id")=="B03" and TAG not in wood.data.attributes
    # Only rows with fully-owned original faces are measured. No inferred bridge faces.
    count=len(wood.data.vertices); owner=np.full(count,-1,"i4"); ranges={}
    for k in AXES:
        row=table[k];first=int(row[1]);end=first+int(row[2])*int(row[3])
        assert 0<=first<end<=count and np.all(owner[first:end]==-1)
        owner[first:end]=int(k);ranges[k]=[first,end]
    ids=np.full(len(wood.data.polygons),-1,"i4")
    for p in wood.data.polygons:
        codes={int(owner[v]) for v in p.vertices}
        if len(codes)==1:ids[p.index]=codes.pop()
    raw={k:int(np.sum(ids==k)) for k in AXES}
    assert all(v>10 for v in raw.values()),raw
    baseline,_=snapshot(wood,layer)
    a=wood.data.attributes.new(TAG,"INT","FACE")
    original_sig=invariant(wood.data,wood)
    try:
        a.data.foreach_set("value",ids);wood.data.update()
        tagged,parts=snapshot(wood,layer,True)
        assert baseline==tagged,("face provenance changed the actual native evaluated geometry",baseline,tagged)
    finally:
        wood.data.attributes.remove(a);wood.data.update();layer.update()
    restored,_=snapshot(wood,layer)
    assert baseline==restored and TAG not in wood.data.attributes and invariant(wood.data,wood)==original_sig
    return parts,{"stored_axis_rows":EXPECTED,"axis_vertex_ranges_half_open":ranges,"stored_axis_pure_faces":raw,
                 "evaluated_same_geometry_before_during_after_probe":baseline,
                 "authored_owner":OWNER,"owner_parent":wood["parent_id"],"temporary_preview_face_attribute_restored":True}

def tree(v,t):
    return BVHTree.FromPolygons(v,t,all_triangles=True,epsilon=0.)

def exact_instance(s,L):
    bank=s.objects[BANK]
    assert bank.data.attributes["parent_index"].data[450].value==35 and bank.data.attributes["fan_axis"].data[450].value==100
    assert bank.data.attributes["flight_socket"].data[450].value==450
    p,selected,row=readonly_station_tap(bank,L)
    assert selected and row==450
    d=bpy.context.evaluated_depsgraph_get();q=[]
    for i in d.object_instances:
        if not i.is_instance or not i.parent or i.parent.original.name!=BANK:continue
        M=i.matrix_world.copy();n=i.object.original.name
        if (M.translation-p).length<=.001 and n.startswith("Cluster") and abs(M.to_3x3().determinant())>=1e-12:q.append((n,list(i.persistent_id),M))
    assert len(q)==1,len(q)
    n,ident,M=q[0]
    assert n=="Cluster 05 | 3 flowers" and ident==EXPECTED_INSTANCE and (M.translation-Vector(EXPECTED_ORIGIN)).length<.00015
    e=bpy.data.objects[n].evaluated_get(d)
    m=e.to_mesh()
    try:
        m.calc_loop_triangles()
        v=[M@z.co for z in m.vertices]
        tri=[tuple(t.vertices) for t in m.loop_triangles if len(m.materials)>t.material_index and m.materials[t.material_index] and m.materials[t.material_index].name=="Cherry | pedicel"]
    finally:e.to_mesh_clear()
    assert len(tri)==400,("no actual native pedicel triangle",n)
    return p,n,ident,M,v,tri


def run():
    assert not sys.flags.optimize, "Refusing disabled assertions"
    src = Path(bpy.data.filepath)
    assert bpy.app.version == (4, 3, 2) and sha(src) == SOURCE
    scene = bpy.data.scenes[STUDIO]
    window = bpy.context.window
    previous_scene = window.scene
    window.scene = scene
    layer = bpy.context.view_layer
    camera = scene.camera
    start = (scene.frame_current, scene.frame_subframe)
    assert layer.name == "ViewLayer" and camera.name == DEFAULT and start == (203, 0.0)
    try:
        scene.frame_set(FRAME)
        layer.update()
        station, _, _, M, flower_vertices, pedicel_triangles = exact_instance(scene, layer)
        assert (station - M.translation).length == 0.0
        (wood_vertices, tris, face_counts), provenance = face_provenance(scene.objects[OWNER], layer)
        composite = provenance["evaluated_same_geometry_before_during_after_probe"]
        assert composite["mesh_local_topology_positions_world_SHA256"] == EXPECTED_COMPOSITE_SHA256
        assert face_counts == {100: 42, 98: 79, 0: 262}
        trees = {k: tree(wood_vertices, v) for k, v in tris.items()}
        basal = [f for f in pedicel_triangles
                 if min((flower_vertices[j] - station).length for j in f) <= .020]
        assert len(basal) == 190
        counts = [len(trees[100].overlap(tree(flower_vertices, basal))),
                  len(trees[100].overlap(trees[98])),
                  len(trees[98].overlap(trees[0]))]
        assert counts == [26, 25, 54], ("unexpected triangle overlap counts", counts)
    finally:
        scene.frame_set(start[0], subframe=start[1])
        layer.update()
        window.scene = previous_scene
    assert scene.camera == camera and (scene.frame_current, scene.frame_subframe) == start
    assert sha(src) == SOURCE
    print(json.dumps({"status": "pass", "frame": FRAME, "master_sha256": SOURCE,
                      "triangle_overlap_pairs": dict(zip(
                         ["basal_pedicel_to_100", "100_to_98", "98_to_0"], counts))},
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    run()
