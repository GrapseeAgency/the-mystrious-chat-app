"""Offline numerical witness. Consumes bounded, independently attested native arrays;
does not launch Blender, touch a .blend, prove depsgraph provenance, or approve a render."""
import numpy as np

WOOD = "355b42d31d197a5ea818ad6a"
PARENT = "2e31c1cfebe2b7ef5cd29819"
STATIONS = {12: -100013, 13: -100014}
RING_TOPOLOGY_SHA256 = '502138b85731f36642f9d82de625f135216900451c78defc21bdc7d6f4a6a0ef'
F = "F · From the first fork"
CHECKS = (6, 9, 11, 18)
ARCHIVED_MM = (4.1999978, 26.3592434, 49.5794514, 96.8440733)

def xyz(a):
    a = np.asarray(a, dtype=np.float64)
    if a.ndim != 2 or a.shape[1] != 3 or not np.isfinite(a).all():
        raise ValueError("invalid xyz")
    return a

def indices(a, size, width):
    a = np.asarray(a)
    if a.ndim != 2 or a.shape[1] != width or a.dtype.kind not in "iu":
        raise ValueError("invalid index array")
    if a.size and (a.min() < 0 or a.max() >= size):
        raise ValueError("index out of range")
    return a

def ring_centres(verts, native_ring_indices):
    # Indices must be authenticated against the stored 16-vertex ring topology;
    # caps or other disconnected components cannot be picked to improve lengths.
    p = xyz(verts)
    ring = indices(native_ring_indices, len(p), 16)
    if len(ring) < 2 or len(np.unique(ring)) != ring.size:
        raise ValueError("repeated or insufficient native ring vertices")
    return p[ring].mean(axis=1)

def growth(samples, native_ring_indices):
    if set(samples) != set(CHECKS):
        raise ValueError("require all four distinct original main frames")
    out = []
    for t, old in zip(CHECKS, ARCHIVED_MM):
        p = ring_centres(samples[t], native_ring_indices)
        mm = float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum() * 1000)
        out.append({"main_frame":t, "composite_frame":167+t,
                    "axis_mm":mm, "reference_same_lineage_older_master_mm":old,
                    "difference_from_older_master_mm":mm-old,
                    "root_xyz_m":p[0].tolist(), "tip_xyz_m":p[-1].tolist()})
    if not 0 < out[0]["axis_mm"] < out[1]["axis_mm"] < out[2]["axis_mm"] < out[3]["axis_mm"]:
        raise ValueError("no positive strictly advancing original ring-centre length")
    return out

def projection(points, projection_world_to_clip):
    # Native evaluated F camera must supply its matrix at this exact pose
    # from calc_matrix_camera(..., x=960,y=720,scale_x=1,scale_y=1) and
    # camera_eval.matrix_world.normalized().inverted(). No recenter, no crop.
    p = xyz(points)
    a = np.asarray(projection_world_to_clip, dtype=np.float64)
    if len(p) == 0 or a.shape != (4, 4) or not np.isfinite(a).all():
        raise ValueError("invalid clip projection")
    h = np.c_[p, np.ones(len(p))] @ a.T
    if (h[:,3] <= 0).any():
        raise ValueError("subject crosses or is behind perspective camera")
    n = h[:,:3] / h[:,3,None]
    px = ((n[:,:2]+1.)*.5) * [960,720]
    return {"xy_bounds_px_bottom_left":[*px.min(0),*px.max(0)],
            "z_clip_minmax":[n[:,2].min(),n[:,2].max()],
            "minimum_edge_margin_px":float(min(px.min(0).min(),([960,720]-px.max(0)).min())),
            "inside_view":bool((np.abs(n)<=1.).all()),
            "has_scene_occlusion_test":False}

def proper_hits(source_v, source_edges, target_v, target_tri,
                side_eps_m=2e-7, bary_eps=1e-8):
    # Strict native edge crossing of a target's original-loop-triangulated face.
    # This deliberately rejects tangent/coplanar/end-only contacts. A zero count
    # is HOLD, not a distance measurement or proof that touching is impossible.
    s, v = xyz(source_v), xyz(target_v)
    se, ti = indices(source_edges,len(s),2), indices(target_tri,len(v),3)
    if len(s)>50000 or len(v)>50000 or len(se)*len(ti)>15000000:
        raise ValueError("out of scope for bounded witness")
    A,B,C = np.moveaxis(v[ti],1,0)
    U,V = B-A,C-A
    N = np.cross(U,V); norm=np.linalg.norm(N,axis=1)
    N /= np.where(norm>0,norm,1)[:,None]
    uu=np.einsum("ij,ij->i",U,U); uv=np.einsum("ij,ij->i",U,V)
    vv=np.einsum("ij,ij->i",V,V); det=uu*vv-uv**2
    L,H = np.stack((A,B,C)).min(0),np.stack((A,B,C)).max(0)
    for i,(x,y) in enumerate(s[se]):
        broad = (L<=np.maximum(x,y)+side_eps_m).all(1)&(H>=np.minimum(x,y)-side_eps_m).all(1)&(det>0)
        j=np.flatnonzero(broad)
        d0=np.einsum("ij,ij->i",x-A[j],N[j]); d1=np.einsum("ij,ij->i",y-A[j],N[j])
        inside=((d0>side_eps_m)&(d1 < -side_eps_m))|((d1>side_eps_m)&(d0 < -side_eps_m))
        j,d0,d1 = j[inside],d0[inside],d1[inside]
        hit = x+(y-x)*(d0/(d0-d1))[:,None]; Q=hit-A[j]
        qu,qv=np.einsum("ij,ij->i",Q,U[j]),np.einsum("ij,ij->i",Q,V[j])
        u=(qu*vv[j]-qv*uv[j])/det[j]; w=(qv*uu[j]-qu*uv[j])/det[j]
        for k in j[(u>=-bary_eps)&(w>=-bary_eps)&(u+w<=1+bary_eps)]:
            yield i,int(k)

def seat(leaf, leaf_edges, leaf_tri, original_edge_incident_roles, triangle_roles,
         host, host_edges, host_tri):
    # Roles must come from actual source polygon material, never inferred by pose.
    if len(original_edge_incident_roles)!=len(leaf_edges) or len(triangle_roles)!=len(leaf_tri):
        raise ValueError("missing exact polygon roles")
    f=list(proper_hits(leaf,leaf_edges,host,host_tri))
    r=list(proper_hits(host,host_edges,leaf,leaf_tri))
    f_roles={role for e,_ in f for role in original_edge_incident_roles[e]}
    r_roles={triangle_roles[k] for _,k in r}
    return {"leaf_native_edges_crossing_host":len({e for e,_ in f}),
            "host_native_edges_crossing_leaf":len({e for e,_ in r}),
            "incident_forward_roles":sorted(f_roles),"reverse_hit_roles":sorted(r_roles),
            "petiole_only_both_directions":bool(f and r and
              all(set(original_edge_incident_roles[e])=={"Living petiole cuticle"} for e,_ in f)
              and r_roles=={"Living petiole cuticle"})}

def self_test():
    A = [[0.,0.,0.],[1.,0.,0.],[0.,1.,0.]]
    E=[[0,1]]; T=[[0,1,2]]
    assert list(proper_hits([[.2,.3,-.1],[.2,.3,.1]],E,A,T)) == [(0,0)]
    assert list(proper_hits([[.2,.3,0],[.2,.3,.1]],E,A,T)) == []
    assert list(proper_hits([[.8,.8,-.1],[.8,.8,.1]],E,A,T)) == []
    assert projection([[.1,.2,0.]],np.eye(4))["inside_view"]
    assert not projection([[1.1,.2,0.]],np.eye(4))["inside_view"]
    rings=np.arange(32).reshape(2,16)
    assert [q["main_frame"] for q in growth({t:[[0.,0.,0.]]*16+[[0.,0.,t/1000]]*16 for t in CHECKS},rings)]==list(CHECKS)
    try:
        growth({t:[[0.,0.,0.]]*16+[[0.,0.,.001]]*16 for t in CHECKS},rings)
    except ValueError:
        pass
    else:
        raise AssertionError("non-growth fixture was accepted")
    print("NUMERICAL FIXTURES ONLY; NO CURRENT MAPLE EVALUATION")


def capture_current_wood_and_camera(scene, layer, dg, t):
    """Snapshot only the already-evaluated frame. It never opens, appends, sets
    a frame, switches the scene, or evaluates depsgraph itself. Caller remains
    responsible for bounded exact dependency admission and provenance."""
    import hashlib
    from array import array
    if scene.name != "Maple | Between the Lobes" or layer.name != "ViewLayer":
        raise ValueError("not the authored main F scene and active render layer")
    if float(scene.frame_current)+float(scene.frame_subframe) != t or dg.scene != scene or dg.view_layer.name != layer.name:
        raise ValueError("wrong native frame/context")
    if not (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage,
            scene.render.pixel_aspect_x,scene.render.pixel_aspect_y)==(1344,1008,100,1.,1.):
        raise ValueError("original main frame dimensions do not agree")
    if not scene.camera or scene.camera.name!=F:
        raise ValueError("wrong scene camera")
    camera=scene.camera.evaluated_get(dg)
    if camera.data.type!="PERSP":
        raise ValueError("not the authentic F perspective optics")
    proj=camera.calc_matrix_camera(dg,x=960,y=720,scale_x=1,scale_y=1)
    view=camera.matrix_world.normalized().inverted()
    def ci(seq,key,n):
        a=array("i",[0])*n
        seq.foreach_get(key,a)
        return np.asarray(a,dtype="<i4")
    out={"frame":t,"mode":dg.mode,"camera_world_to_clip":np.asarray(proj@view,dtype=float),
         "camera_world":np.asarray(camera.matrix_world,dtype=float),
         "optics":{"lens_mm":float(camera.data.lens),"shift":[float(camera.data.shift_x),float(camera.data.shift_y)],
                   "near_far_m":[float(camera.data.clip_start),float(camera.data.clip_end)]}}
    for uid,expected_parent in ((WOOD,PARENT),(PARENT,"21eb96442b45c2013317a22b")):
        k="Wood "+uid
        if k not in layer.objects:
            raise ValueError(("source actor absent from exact view layer",k))
        orig=layer.objects[k]
        if orig.get("source_organ_id")!=uid or orig.get("source_parent_id")!=expected_parent:
            raise ValueError(("unexpected original source IDs",k))
        o=orig.evaluated_get(dg)
        if o.hide_render or orig.hide_get(view_layer=layer):
            raise ValueError(("source actor not visibly available for geometry sample",k))
        # Exact topology is mandatory for interpreting the 12 original rings.
        m=o.data
        if len(m.vertices)!=192 or len(m.edges)!=368 or len(m.polygons)!=178 or len(m.loops)!=736:
            raise ValueError(("evaluated topology changed",k))
        off=np.r_[ci(m.polygons,"loop_start",178),np.int32(736)].astype("<i4",copy=False)
        e=ci(m.edges,"vertices",736)
        c=ci(m.loops,"vertex_index",736); le=ci(m.loops,"edge_index",736)
        sha=hashlib.sha256(off.tobytes()+e.tobytes()+c.tobytes()+le.tobytes()).hexdigest()
        if sha!=RING_TOPOLOGY_SHA256:
            raise ValueError(("evaluated native ring order mismatch",k,sha))
        local=np.empty(576,dtype=np.float32); m.vertices.foreach_get("co",local)
        M=np.asarray(o.matrix_world,dtype=float)
        world=local.reshape(-1,3) @ M[:3,:3].T + M[:3,3]
        m.calc_loop_triangles()
        tri=ci(m.loop_triangles,"vertices",3*len(m.loop_triangles)).reshape(-1,3)
        out[uid]={"source_topology_sha256":sha,"world_m":xyz(world),"mesh_edges":e.reshape(-1,2),"triangles":tri}
    return out


if __name__=="__main__": self_test()
