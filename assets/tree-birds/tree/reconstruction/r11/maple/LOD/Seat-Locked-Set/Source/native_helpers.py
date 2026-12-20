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

