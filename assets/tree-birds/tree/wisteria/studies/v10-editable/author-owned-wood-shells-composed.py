"""Build editable Wisteria wood shells without deleting their editable source objects.

Usage:
  blender -b -t 2 --factory-startup --python-exit-code 2 \
    --python author-owned-wood-shells.py -- INPUT.obj [NEW-OUTPUT.blend]

Only the selected mature capture is edited. Without an output path the program
validates complete in-memory authoring objects and emits evidence; no file is written.
"""
import bpy
import bmesh
import hashlib
import json
import sys
from pathlib import Path
from mathutils.bvhtree import BVHTree

GROUPS={
    "Wisteria | Root collar": ("stem","root0","root1","root2","root3"),
    "Wisteria | Arm 2 shoulder": ("arm2","arm2.bridge","arm2.side1"),
}
SOURCE_OWNER="wisteria_source_owner"

def solid_stats(obj):
    bm=bmesh.new(); bm.from_mesh(obj.data)
    pending=set(bm.verts); components=0
    while pending:
        components+=1; walk=[pending.pop()]
        while walk:
            v=walk.pop()
            for e in v.link_edges:
                other=e.other_vert(v)
                if other in pending:pending.remove(other);walk.append(other)
    m={"components":components,"nonmanifold":sum(not e.is_manifold for e in bm.edges),
       "degenerateFaces":sum(f.calc_area()<1e-12 for f in bm.faces),
       "faces":len(bm.faces),"euler":len(bm.verts)-len(bm.edges)+len(bm.faces)}
    bm.free()
    return m

def digest(obj):
    return hashlib.sha256(repr(([tuple(v.co) for v in obj.data.vertices],
        [tuple(f.vertices) for f in obj.data.polygons])).encode()).hexdigest()

def shape(obj, face_labels=None):
    m=obj.data;m.calc_loop_triangles()
    v=[obj.matrix_world@p.co for p in m.vertices]
    q=[tuple(t.vertices) for t in m.loop_triangles]
    tri_owner=[face_labels[t.polygon_index] if face_labels is not None else obj.name for t in m.loop_triangles]
    a=[(min(x[k] for x in v),max(x[k] for x in v)) for k in range(3)]
    return {"bounds":a,"tree":BVHTree.FromPolygons(v,q,all_triangles=True,epsilon=0),"owners":tri_owner}

def touching(l,r):
    if any(x[1]<y[0] or y[1]<x[0] for x,y in zip(l["bounds"],r["bounds"])):return set()
    return {tuple(sorted((l["owners"][i],r["owners"][j]))) for i,j in l["tree"].overlap(r["tree"])}

def owner_shell(label, originals, existing):
    if label.endswith("Arm 2 shoulder"):
        # Arm 2's independently proven planar-ngon union needs no numerical
        # stabilization. Keep the tested route, rather than re-triangulating it.
        result=originals[0].copy();result.data=originals[0].data.copy();result.name=label
        bpy.context.scene.collection.objects.link(result)
        for o in originals[1:]:
            bpy.context.view_layer.objects.active=result
            mod=result.modifiers.new("Owned solid union","BOOLEAN")
            mod.operation='UNION';mod.solver='EXACT';mod.object=o
            if bpy.ops.object.modifier_apply(modifier=mod.name)!={'FINISHED'}:raise RuntimeError("Boolean failed")
        max_stabilization=0
    else:
        # Boolean operands are triangulated authoring copies, preserving the
        # exact rendered input triangles while leaving all source meshes intact.
        operands=[]
        for o in originals:
            source=o.data;source.calc_loop_triangles()
            tris=[tuple(t.vertices) for t in source.loop_triangles]
            paint=[source.polygons[t.polygon_index].material_index for t in source.loop_triangles]
            mesh=bpy.data.meshes.new(o.name+" triangle operand")
            mesh.from_pydata([tuple(v.co) for v in source.vertices],[],tris);mesh.update()
            for m in source.materials:
                if m is not None:mesh.materials.append(m)
            for f,mi in zip(mesh.polygons,paint):f.material_index=mi
            c=o.copy();c.data=mesh
            bpy.context.scene.collection.objects.link(c);operands.append(c)
        result=operands[0];result.name=label
        for o in operands[1:]:
            bpy.context.view_layer.objects.active=result
            b=result.modifiers.new("Owned solid union","BOOLEAN");b.operation='UNION';b.solver='EXACT';b.object=o
            if bpy.ops.object.modifier_apply(modifier=b.name)!={'FINISHED'}:raise RuntimeError("Boolean failed")
            bpy.data.objects.remove(o,do_unlink=True)
        # Ear clipping follows actual shell boundary edges, unlike sampling the
        # arithmetic centroid of a non-convex Boolean polygon.
        bm=bmesh.new(); bm.from_mesh(result.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
        bm.to_mesh(result.data);bm.free();result.data.update()
        # Numerically stabilize only outlier sub-millimetre Boolean triangles.
        # The shared mesh vertices are moved together and a separate exterior
        # contact equality check must still pass.
        nominal=[v.co.copy() for v in result.data.vertices]
        inv_basis=result.matrix_world.inverted().to_3x3()
        for _ in range(4):
            proposals={}
            for poly in result.data.polygons:
                center=result.matrix_world@poly.center
                closest=min((existing[o.name]["tree"].find_nearest(center) for o in originals),key=lambda x:x[3])
                if closest[3]<=0.000013:continue
                step=inv_basis@(closest[0]-center)*min(1,0.000010/closest[3])
                for k in poly.vertices:
                    if k in proposals:proposals[k]=(proposals[k][0]+step,proposals[k][1]+1)
                    else:proposals[k]=(step.copy(),1)
            if not proposals:break
            for i,(d,count) in proposals.items():
                target=result.data.vertices[i].co+d/count
                travel=target-nominal[i]
                if travel.length>0.000010:target=nominal[i]+travel.normalized()*0.000010
                result.data.vertices[i].co=target
            result.data.update()
        max_stabilization=max((v.co-nominal[i]).length for i,v in enumerate(result.data.vertices))
    s=solid_stats(result)
    if s["components"]!=1 or s["nonmanifold"] or s["degenerateFaces"] or s["euler"]!=2:
        raise ValueError(f"Shell failed topology: {label}: {s}")
    # This preparation does not invent or move the shell surface. Each polygon
    # receives one ID from the spatially nearest editable source surface.
    labels={}
    attrs=result.data.attributes.new(name=SOURCE_OWNER,type="INT",domain="FACE")
    counts={o.name:0 for o in originals}
    max_deviation=0
    for f in result.data.polygons:
        c=result.matrix_world@f.center
        ds=[existing[o.name]["tree"].find_nearest(c)[3] for o in originals]
        chosen=min(range(len(ds)),key=lambda j:ds[j])
        max_deviation=max(max_deviation,ds[chosen])
        labels[f.index]=originals[chosen].name
        attrs.data[f.index].value=chosen+1
        counts[originals[chosen].name]+=1
    if not all(counts.values()) or sum(counts.values())!=s["faces"] or max_deviation>0.000015:
        raise ValueError(f"Incomplete or inaccurate source owner map: {label}: {counts}, {max_deviation}")
    result["wisteria_owner_lookup"]=json.dumps({str(i+1):o.name for i,o in enumerate(originals)})
    return result,shape(result,labels),{"label":label,"topology":s,"ownerFaces":counts,"maxDeviationM":max_deviation,"maxNumericalStabilizationM":max_stabilization}

def run(input_obj, output=None):
    if output:
        out=Path(output)
        if out.suffix.lower()!=".blend" or out.exists():raise ValueError("Choose a new .blend file; no overwrite.")
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete()
    if bpy.ops.wm.obj_import(filepath=input_obj,forward_axis='Y',up_axis='Z',use_split_objects=True,use_split_groups=False)!={'FINISHED'}:
        raise ValueError("Unable to load OBJ")
    originals={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"}
    affected={n for source_ids in GROUPS.values() for n in source_ids}
    missing=affected-set(originals)
    if missing:raise ValueError(f"This mode expects all named mature support parts. Absent: {sorted(missing)}")
    group_membership={n:label for label,group in GROUPS.items() for n in group}
    original_digest={n:digest(originals[n]) for n in affected}
    trees={k:shape(o) for k,o in originals.items()}
    locked={k:v for k,v in trees.items() if k not in affected}
    before=set()
    for key in sorted(affected):
        for other,piece in locked.items():before.update(touching(trees[key],piece))
        for peer in sorted(affected):
            if key<peer and group_membership[key]!=group_membership[peer]:
                before.update(touching(trees[key],trees[peer]))
    built=[owner_shell(label,[originals[n] for n in group],trees) for label,group in GROUPS.items()]
    after=set()
    for i,(_,section,_) in enumerate(built):
        for piece in locked.values():after.update(touching(section,piece))
        for _,peer,_ in built[:i]:after.update(touching(section,peer))
    if before!=after:
        raise RuntimeError(f"Outside/cross-shell contacts changed; held. Added {sorted(after-before)}; removed {sorted(before-after)}")
    if original_digest!={n:digest(originals[n]) for n in affected}:raise RuntimeError("Editable source objects changed")
    source=bpy.data.collections.new("Wisteria | Eight editable original meshes (hidden)")
    bpy.context.scene.collection.children.link(source)
    for n in sorted(affected):
        obj=originals[n]
        for c in list(obj.users_collection):c.objects.unlink(obj)
        source.objects.link(obj)
        obj.hide_render=True
        obj.hide_set(True)
    visible=bpy.data.collections.new("Wisteria | Two owned wood shells")
    bpy.context.scene.collection.children.link(visible)
    for obj,_,_ in built:
        for c in list(obj.users_collection):c.objects.unlink(obj)
        visible.objects.link(obj)
    if len(source.objects)!=8 or len(visible.objects)!=2:raise RuntimeError("Authoring split changed")
    if any(not o.hide_render or not o.hide_get() for o in source.objects):raise RuntimeError("Source visibility changed")
    if output:
        bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()))
    print("OWNED_WOOD_SHELLS",json.dumps({"sourceMeshes":len(source.objects),"visibleShells":len(visible.objects),
        "originalOutsideAndCrossPairs":len(before),"newOutsideAndCrossPairs":len(after),
        "outsideAndCrossPairSetExact":before==after,"shells":[x[2] for x in built],"saved":bool(output)}))

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    if len(args) not in (1,2):raise SystemExit("Pass INPUT.obj and optionally a new output.blend")
    run(*args)
