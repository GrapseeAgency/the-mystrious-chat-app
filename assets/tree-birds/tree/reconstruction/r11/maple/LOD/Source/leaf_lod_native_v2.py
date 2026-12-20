"""One representative exact R11 leaf prototype, detached reversible LOD candidates."""
from collections import Counter
from hashlib import file_digest,sha256
import json, math
from pathlib import Path
import sys

import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

ARCHIVE="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
SCENE="Maple | Between the Lobes"
LEAF="Leaf · seven lobes · 01"
VINDEX="maple_scratch_original_index"
ANGLES=(3,7,12,20,32)
COORD_TOL_M=1e-9
STAGED_FRAME=2897 # Original native summer, not application stage timing.

def require(ok,why):
    if not ok:raise RuntimeError(repr(why))

def coords(m):
    p=np.empty((len(m.vertices),3),dtype=np.float32)
    m.vertices.foreach_get("co",p.ravel())
    return p

def tris(m):
    m.calc_loop_triangles()
    t=np.empty((len(m.loop_triangles),3),dtype=np.int32)
    m.loop_triangles.foreach_get("vertices",t.ravel())
    i=np.empty(len(m.loop_triangles),dtype=np.int32)
    m.loop_triangles.foreach_get("material_index",i)
    return t,i

INTERNAL={"position",".edge_verts",".corner_vert",".corner_edge","material_index",
          ".select_vert",".select_edge",".select_poly",".hide_vert",".hide_edge",".hide_poly",
          "sharp_edge","sharp_face",VINDEX}

def public_attrs(m):
    return {a.name:(a.domain,a.data_type) for a in m.attributes if a.name not in INTERNAL
            and not a.name.startswith(".")}

def point_arrays(m,meta):
    val={}
    for name,(domain,dt) in meta.items():
        if domain!="POINT":continue
        a=m.attributes[name]
        kinds={"FLOAT":("value",1,"f"),"INT":("value",1,"i"),
               "INT8":("value",1,"i"),"BOOLEAN":("value",1,"?"),
               "FLOAT_VECTOR":("vector",3,"f"),"FLOAT2":("vector",2,"f"),
               "FLOAT_COLOR":("color",4,"f"),"BYTE_COLOR":("color_srgb",4,"f")}
        require(dt in kinds,("unhandled native point format",name,dt))
        prop,w,dtype=kinds[dt]
        q=np.empty((len(a.data),w),dtype=dtype);a.data.foreach_get(prop,q.ravel())
        val[name]=q
    return val

def material_record(mats):
    out={}
    for m in mats:
        g=m.node_tree if m and m.use_nodes else None
        gmeta=[[(n.name,n.bl_idname) for n in g.nodes],
               [(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in g.links]] if g else []
        ad=g.animation_data if g else None
        action=ad.action if ad else None
        timeline=[] if not action else [(f.data_path,f.array_index,len(f.keyframe_points),
                     [round(float(f.evaluate(fn)),9) for fn in (760,2897,3004)]) for f in getattr(action,"fcurves",[])]
        fields=[] if not g else sorted(n.attribute_name for n in g.nodes if n.type=="ATTRIBUTE")
        out[m.name if m else "<empty>"]=dict(nodes=len(g.nodes) if g else 0,links=len(g.links) if g else 0,
            graph_sha256=sha256(repr(gmeta).encode()).hexdigest(),fields=fields,
            action=action.name if action else None,clock_keys_sha256=sha256(repr(timeline).encode()).hexdigest())
    return out

def surface_stats(p,t,mat,ns):
    xyz=p[t]
    area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
    return [float(area[mat==i].sum(dtype=np.float64)) for i in range(ns)]

def samples(p,t):
    v=p[t]
    return np.vstack((p,v.mean(axis=1),(v[:,0]+v[:,1])*.5,(v[:,1]+v[:,2])*.5,(v[:,2]+v[:,0])*.5))

def dist_stats(points,bvh):
    d=np.array([bvh.find_nearest(q)[3] for q in points],dtype=float)
    return dict(max_m=float(d.max()),p95_m=float(np.quantile(d,.95)),p99_m=float(np.quantile(d,.99)),mean_m=float(d.mean()))

def bmesh_boundary(m):
    bm=bmesh.new();bm.from_mesh(m)
    n=sum(x.is_boundary for x in bm.edges)
    bm.free()
    return n

def material_seam_count(m):
    bm=bmesh.new();bm.from_mesh(m)
    n=sum(len({f.material_index for f in e.link_faces})>1 for e in bm.edges)
    bm.free()
    return n

def main():
    out=Path(sys.argv[sys.argv.index("--")+1]);out.mkdir(exist_ok=False)
    with Path(bpy.data.filepath).open("rb") as f:
        require(file_digest(f,"sha256").hexdigest()==ARCHIVE,"not published R11")
    require(tuple(bpy.app.version)==(4,3,2),bpy.app.version)
    s=bpy.data.scenes[SCENE]; o=bpy.data.objects[LEAF]
    # The geometry is a prototype, not the owner actor's seasonal GN stack. Do
    # not evaluate the whole tree or substitute a mesh that only looks similar.
    require(o.type=="MESH",o.type)
    motion=[(m.name,m.type,m.node_group.name if m.type=="NODES" and m.node_group else None) for m in o.modifiers]
    require([x[0] for x in motion]==["Side Veins | petiole to the last tooth",
                                     "Between the Lobes | Follow the same stalk and blade"],motion)
    bpy.context.window.scene=s
    s.frame_set(STAGED_FRAME)
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    candidate_ids=set()
    sources=Counter()
    for item in dep.object_instances:
        if item.is_instance and item.object and item.object.original==o and item.show_self:
            candidate_ids.add(item.object.data.as_pointer())
            sources[item.parent.original.name if item.parent else "<unowned>"]+=1
    require(sum(sources.values())==1727 and len(candidate_ids)==1,
            ("source is not the exact uniquely shared summer prototype",sources,candidate_ids))
    evaluated=o.evaluated_get(dep)
    require(evaluated.data.as_pointer() in candidate_ids,"direct prototype and evaluated instances differ")
    m=bpy.data.meshes.new_from_object(evaluated,preserve_all_data_layers=True,depsgraph=dep)
    require(m is not None and m.shape_keys is None,"evaluated detach failed")
    strong=tuple(m.materials)
    original_xyz=coords(m); original_tri,original_matidx=tris(m)
    require(len(original_tri)==7006,(m.name,len(original_tri)))
    original_attrs=public_attrs(m);original_point=point_arrays(m,original_attrs);original_mats=material_record(strong)
    original_bound=bmesh_boundary(m); original_seams=material_seam_count(m)
    original_areas=surface_stats(original_xyz,original_tri,original_matidx,len(strong))
    span=float(np.ptp(original_xyz,axis=0).max())
    require(span>0 and strong and all(a is not None for a in strong),(span,strong))
    np.savez_compressed(out/"exact-source-geometry.npz",xyz=original_xyz,tri=original_tri,mat=original_matidx)
    base_bvh=BVHTree.FromPolygons(original_xyz.tolist(),original_tri.tolist(),all_triangles=True)
    base_samples=samples(original_xyz,original_tri)
    print("MAPLE_LOD_SOURCE",m.name,len(original_xyz),len(original_tri),original_bound,original_seams,span,original_attrs,flush=True)
    results={}
    for angle in ANGLES:
        target=m.copy()
        target.name=f"R11 diagnostic | seven lobes 01 | dissolve {angle} deg"
        first=target.attributes.new(VINDEX,"INT","POINT")
        first.data.foreach_set("value",np.arange(len(original_xyz),dtype=np.int32))
        bm=bmesh.new();bm.from_mesh(target)
        # Preserve mesh boundaries, material transitions, UV seams and explicit
        # sharp edges. Do not drive a ratio-oriented whole-plant decimator.
        bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(angle),
              verts=list(bm.verts),edges=list(bm.edges),use_dissolve_boundaries=False,
              delimit={'MATERIAL','SEAM','SHARP','UV'})
        bm.to_mesh(target);bm.free();target.update()
        txyz=coords(target);ttri,tmatidx=tris(target)
        order=np.empty(len(txyz),dtype=np.int32)
        target.attributes[VINDEX].data.foreach_get("value",order)
        require(len(set(order.tolist()))==len(txyz) and len(txyz)<=len(original_xyz) and order.min()>=0
                and order.max()<len(original_xyz),(angle,"source point identity loss"))
        max_coord=float(np.abs(txyz-original_xyz[order]).max())
        require(max_coord<=COORD_TOL_M,(angle,max_coord,"survivor vertices moved"))
        target.attributes.remove(target.attributes[VINDEX])
        attrs=public_attrs(target)
        require(original_attrs==attrs,(angle,original_attrs,attrs))
        vals=point_arrays(target,attrs)
        point_delta={k:float(np.max(np.abs(v.astype(float)-original_point[k][order].astype(float))))
                     for k,v in vals.items()}
        require(all(v<=1e-7 for v in point_delta.values()),(angle,point_delta))
        require(material_record(tuple(target.materials))==original_mats,(angle,"material/clock links changed"))
        require(np.array_equal(np.unique(original_matidx),np.unique(tmatidx)),(angle,"material partition disappeared"))
        target_areas=surface_stats(txyz,ttri,tmatidx,len(strong))
        bvh=BVHTree.FromPolygons(txyz.tolist(),ttri.tolist(),all_triangles=True)
        q=dict(triangles=len(ttri),vertices=len(txyz),max_retained_vertex_coordinate_delta_m=max_coord,
             retained_named_point_field_deltas=point_delta,open_boundary_edges=bmesh_boundary(target),
             material_seam_edges=material_seam_count(target),
             material_area_relative_delta=[(b-a)/a if a else None for a,b in zip(original_areas,target_areas)],
             directed_source_to_candidate=dist_stats(base_samples,bvh),
             directed_candidate_to_source=dist_stats(samples(txyz,ttri),base_bvh),
             format="scratch evaluated mesh and named Blender material references; not entire native procedural animation")
        stem=f"angle-{angle:02d}"
        np.savez_compressed(out/(stem+".npz"),xyz=txyz,tri=ttri,mat=tmatidx)
        if q["open_boundary_edges"]==original_bound and len(ttri)<len(original_tri):
            z=bpy.data.objects.new(target.name,target)
            bpy.data.libraries.write(str(out/(stem+".blend")),{z},fake_user=True,compress=True)
        results[stem]=q
        print("MAPLE_LOD_ANGLE",angle,q["triangles"],q["open_boundary_edges"],q["material_seam_edges"],
              q["directed_source_to_candidate"],flush=True)
    (out/"native-source-and-candidate.json").write_text(json.dumps(dict(
        input_sha256=ARCHIVE,source_scene=s.name,source_prototype=o.name,source_mesh=m.name,adult_summer_inventory_frame=STAGED_FRAME,
        source_triangles=len(original_tri),source_vertices=len(original_xyz),source_longest_aabb_m=span,
        source_open_boundary_edges=original_bound,source_material_seam_edges=original_seams,
        source_attributes=original_attrs,source_materials=original_mats,
        source_triangle_area_by_material_m2=original_areas,source_motion_modifiers=motion,summer_native_instance_owners=dict(sources),
        baked_sample_limit="Evaluated summer prototype only. Native geometry modifiers and shape keys are frozen, not portable animation. Native material datablocks retain their linked shader tree and clock action.",
        source_shape_keys=bool(o.data.shape_keys), candidates=results),indent=2,sort_keys=True)+"\n")
    print("MAPLE_LOD_NATIVE_PASS",flush=True)

main()
