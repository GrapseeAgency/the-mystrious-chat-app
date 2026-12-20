"""Reproduce the native Magnolia R10 Orchard f1258 signed-grade/visibility witness.

Open the exact immutable R10 master (specified in the companion receipt) with:
  blender --background --factory-startup --disable-autoexec -t 2 /path/to/Magnolia-R10-Lower-Bough-Succession.blend --python-exit-code 17       --python verify_orchard_f1258_native_geometry.py
This prints a MAG_ORCHARD_F1258_COMBINED JSON record; no render, save, or network.
Only in-memory authored scene/frame evaluation is selected. Camera rays use the
same full-frame prospective sample spacing recorded in the receipt, not a crop.
For exact toolchain matching, compare runtime_executable_sha256 with the receipt;
local OS builds can report the same version with a different executable digest.
"""
import hashlib
import json
from pathlib import Path

SOURCE_SHA = "9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7"
SCENE, FLOOR, CAMERA = "01 • Magnolia | Orchard", "Orchard floor • 01 only", "First Wood • orchard"
TAG = "MAG_ORCHARD_F1258_COMBINED "


def need(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()



def native():
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    src = Path(bpy.data.filepath).resolve()
    need(src.is_file() and src.stat().st_size == 103964138 and sha(src) == SOURCE_SHA, "wrong input master")
    need(bpy.app.version == (4, 3, 2), "wrong Blender version")
    s = bpy.data.scenes[SCENE]
    bpy.context.window.scene = s
    need(bpy.context.view_layer.name == "ViewLayer", "unexpected active native ViewLayer")
    vlayer = bpy.context.view_layer
    need([x.name for x in s.view_layers if x.use] == ["ViewLayer"], "multiple/no enabled native render layers")
    s.frame_set(1258)
    dg = bpy.context.evaluated_depsgraph_get()
    r = s.render
    c = s.camera.evaluated_get(dg)
    need(s.camera.name == CAMERA and c.original == s.camera and c.data.type == "PERSP",
         "not original evaluated Orchard perspective camera")
    need(not r.use_border and not r.use_crop_to_border and not r.use_multiview,
         "authored border/crop/multiview blocks promised whole-camera inference")
    floor, stem = s.objects[FLOOR], s.objects["trunk"]
    need(floor.data.name == "Plane.001" and [sc.name for sc in bpy.data.scenes if FLOOR in sc.objects] == [SCENE],
         "terrain identity/ownership mismatch")
    need("03   /   Light & cameras" in [x.name for x in floor.users_collection] and stem.get("V67 ID") == "trunk",
         "terrain collection or living leader ID mismatch")
    def camera_member(o):
        e = o.evaluated_get(dg)
        return bool(o.name in vlayer.objects and o.visible_get(view_layer=vlayer) and not e.hide_render and e.visible_camera)
    for o in (floor, stem):
        need(camera_member(o), f"{o.name}: not camera-accessible in original ViewLayer")
        need(all(m.show_viewport == m.show_render for m in o.modifiers),
             f"{o.name}: viewport/render modifier inclusion mismatch; no render inference")

    need(r.engine == "CYCLES" and not s.use_nodes and not r.use_motion_blur,
         "not the supported untouched native Cycles beauty path")
    pct=min(r.resolution_percentage, int(48000/max(r.resolution_x,r.resolution_y)))
    width,height_px=[n*pct//100 for n in (r.resolution_x,r.resolution_y)]
    need(min(width,height_px)>=240 and pct>=1, "original full native frame is too small within budget")
    w = np.asarray(c.matrix_world, dtype=float)
    p = np.asarray(c.calc_matrix_camera(dg, x=r.resolution_x, y=r.resolution_y,
                   scale_x=r.pixel_aspect_x, scale_y=r.pixel_aspect_y), dtype=float)
    need(np.allclose(p[3], [0., 0., -1., 0.], atol=1e-6, rtol=0.), "not pinhole perspective projection")
    vp, inv = p @ np.linalg.inv(w), w @ np.linalg.inv(p)
    def ndc(q):
        u = np.c_[q, np.ones(len(q))] @ vp.T
        need(np.isfinite(u).all() and np.all(u[:,3] > 0), "witness outside camera forward half-space")
        return u[:,:3]/u[:,3:]
    def mesh(o):
        e = o.evaluated_get(dg)
        need(e.original == o and e.type == "MESH", f"{o.name}: unexpected evaluated source mesh")
        m = np.asarray(e.matrix_world, dtype=float)
        a = np.empty(3*len(e.data.vertices), dtype=np.float32)
        e.data.vertices.foreach_get("co", a)
        a = a.reshape(-1,3).astype(float) @ m[:3,:3].T + m[:3,3]
        need(len(a) and np.isfinite(a).all(), f"{o.name}: missing/nonfinite surface")
        return e, a, [tuple(f.vertices) for f in e.data.polygons]
    g, gv, gf = mesh(floor)
    t, tv, tf = mesh(stem)
    need(gf and tf, "floor/leader surface has no native faces")
    g.data.calc_loop_triangles()
    triangles=[tuple(t.vertices) for t in g.data.loop_triangles]
    polys=[int(t.polygon_index) for t in g.data.loop_triangles]
    floor_matrix=np.asarray(g.matrix_world,dtype=float)
    inv_floor=np.linalg.inv(floor_matrix)
    local=np.asarray([tuple(v.co) for v in g.data.vertices],dtype=float)
    terrain=BVHTree.FromPolygons(local.tolist(),triangles,all_triangles=True)
    tol=2e-5
    def exact_floor_ray(origin,direction,length):
        o=np.asarray(origin,dtype=float)
        d=np.asarray(direction,dtype=float)
        lo=(inv_floor@np.r_[o,1])[:3]
        dl=(inv_floor@np.r_[o+d*length,1])[:3]-lo
        span=float(np.linalg.norm(dl))
        q,n,i,_=terrain.ray_cast(Vector(lo),Vector(dl/span),span)
        if q is None:
            return None,None,None
        point=(floor_matrix@np.r_[q,1])[:3]
        normal=inv_floor[:3,:3].T@np.asarray(n)
        normal/=np.linalg.norm(normal)
        need(float(np.linalg.norm(np.cross(point-o,d)))<tol,"native floor intersection not on the same world ray")
        return point,normal,polys[i]

    height = float(np.ptp(tv[:,2]))
    need(.15 < height < .65, f"evaluated leader height {height} m not supported sapling pose")
    low = tv[:,2] < tv[:,2].min() + .25*height
    idx = np.flatnonzero(low)
    zhi, zlo = float(tv[:,2].max()+.16), float(tv[:,2].min()-.22)
    def floor_face(i):
        slot = g.data.polygons[i].material_index
        mat = g.material_slots[slot].material if slot < len(g.material_slots) else None
        need(mat, "actual floor hit has no native material")
        return [int(i), int(slot), mat.name]
    faces, offsets, verified = [], {}, {}
    for i in idx:
        x,y,z = tv[i]
        hit,n,fi = exact_floor_ray((x,y,zhi),(0,0,-1),zhi-zlo)
        if hit is not None:
            faces.append(floor_face(fi))
            if n[2] > .1:  # authored upward face, no substitute plane or normal inversion
                offsets[int(i)] = float(z-hit[2])
                verified[int(i)] = tuple(hit)
    need(offsets and len(offsets) >= .9*len(idx), "actual upward floor faces do not cover >=90% of sampled basal vertex XY")
    continuous = []
    for e in t.data.edges:
        a,b = e.vertices
        if a in offsets and b in offsets and offsets[a]*offsets[b] <= 0:
            x,y=tv[a].copy(),tv[b].copy()
            length=float(np.linalg.norm(y-x))
            if length<=1e-7: continue
            if offsets[a]<offsets[b]: x,y=y,x
            q,n,j=exact_floor_ray(x,(y-x)/length,length)
            if q is not None and n[2]>.1:
                continuous.append(q.tolist())
    need(continuous,"no actual stem mesh edges intersect the authenticated native ground")
    near = min(offsets, key=lambda i: abs(offsets[i]))
    contact = np.mean(continuous,axis=0)
    cor = ndc(np.array([contact]))[0]
    base_xy = ndc(tv[idx])
    def fit(a):
        return bool(np.all(np.abs(a) < 1))
    def ray(origin, direction, dist, match_floor=False):
        ok, hit, _n, fi, ob, _mx = s.ray_cast(dg, Vector(origin), Vector(direction), distance=float(dist))
        if not ok:
            return {"owner": None}
        o = ob.original
        ans = {"owner": o.name, "ray_face_index": int(fi), "camera_member": camera_member(o)}
        if o == floor and match_floor:
            q, _n, j = exact_floor_ray(origin,direction,dist)
            err=float(np.linalg.norm(q-np.asarray(hit))) if q is not None else None
            need(np.allclose(np.asarray(_mx),floor_matrix,rtol=0.,atol=1e-6) and err is not None and err<tol,
                 f"first-hit original floor differs from trusted same-ray triangle path: {err}")
            ans.update(face=floor_face(j), hit_world_m=list(hit),same_ray_loop_error_m=err)
        return ans
    # Whole-scene first hits around the base, not floor-only BVH evidence nor fabricated ground.
    center = contact[:2]
    grade = [ray((*tuple(center+[dx,dy]),zhi), (0,0,-1), zhi-zlo, True)
             for dx in (-.018,0,.018) for dy in (-.018,0,.018)]
    def camera_ray(xy):
        a = inv @ [*xy,-1.,1.]
        b = inv @ [*xy,1.,1.]
        start, end = a[:3]/a[3], b[:3]/b[3]
        direction = end-start
        length = np.linalg.norm(direction)
        from_eye = start-w[:3,3]
        need(np.linalg.norm(np.cross(direction/length,from_eye/np.linalg.norm(from_eye))) < 1e-6,
             "perspective camera rays do not emanate from original optical center")
        return ray(start,direction/length,length,True)
    cam = [camera_ray(cor[:2]+[2*dx/width,2*dy/height_px])
           for dx in (-9,-4,0,4,9) for dy in (-6,-2,2,6,12)]
    donors = {}
    for it in dg.object_instances:
        if not it.is_instance or not it.parent or not it.object:
            continue
        emitter = it.parent.original.name
        if "Nursery flush" not in emitter and "Young tips" not in emitter:
            continue
        if it.object.type != "MESH" or not len(it.object.data.polygons) or it.object.hide_render:
            continue
        bounds = np.asarray(it.object.bound_box, dtype=float)
        points = np.asarray(it.matrix_world, dtype=float)
        if not np.isfinite(bounds).all() or min(np.ptp(bounds, axis=0) @ np.abs(points[:3,:3]).T) <= 1e-5:
            continue
        q = ndc(bounds @ points[:3,:3].T + points[:3,3])
        bank = donors.setdefault(emitter, {"parts": 0, "inside_native_frustum": 0, "donor_mesh_ids": set()})
        bank["parts"] += 1
        bank["inside_native_frustum"] += int(fit(q))
        bank["donor_mesh_ids"].add(it.object.data.name)
    for d in donors.values():
        d["donor_mesh_ids"] = sorted(d["donor_mesh_ids"])
    leaf = any("Nursery flush" in key and d["inside_native_frustum"] for key,d in donors.items())
    named_organs = [o.name for o in s.objects if "root flare" in o.name.casefold() and
                    o.type == "MESH" and camera_member(o)]
    authentic_cam_floor = [a for a in cam if a.get("face") and a["camera_member"]]
    authentic_ground = [a for a in grade if a.get("face") and a["camera_member"]]
    camera_stem_count = sum(a["owner"] == stem.name and a["camera_member"] for a in cam)
    distinct_terrain = sorted({tuple(z) for z in faces})
    # This gate supports a future still, not finished render/contact QA.
    min_gap,max_gap = min(offsets.values()),max(offsets.values())
    checks = {"real_floor_first_hit_at_base_from_above":bool(authentic_ground),
              "real_floor_and_stem_both_first_hit_in_original_camera":bool(authentic_cam_floor and camera_stem_count),
              "positive_and_negative_grade_on_connected_stem_edges":
                   bool(min_gap < 0 < max_gap and continuous),
              "live_leaf_donor_fits":bool(leaf),
              "base_and_leader_in_native_crop":fit(base_xy) and fit(ndc(tv))}
    record = {"genuine_stem_floor_edge_intersections_ndc":ndc(np.asarray(continuous)).tolist(),
       "signed_grade_defined_on_actual_evaluated_surface":True,"tolerance_m":tol,
       "all_stage_checks_passed":all(checks.values()),"checks":checks,"source_sha256":SOURCE_SHA,
       "runtime_executable_sha256":sha(Path(bpy.app.binary_path)),"blender_build_hash":bpy.app.build_hash.decode(),
       "frame":1258,"scene":SCENE,"view_layer":vlayer.name,"camera":[CAMERA,c.data.type,c.data.lens],
       "native_render_controls":{"engine":r.engine,"resolution":[r.resolution_x,r.resolution_y,r.resolution_percentage],
          "pixel_aspect":[r.pixel_aspect_x,r.pixel_aspect_y],"world":s.world.name if s.world else None,
          "view":[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma],
          "compositor_enabled":bool(s.use_nodes),"film_transparent":bool(r.film_transparent),
          "evaluated_camera_matrix_world":w.tolist(),"evaluated_camera_projection":p.tolist(),
          "evaluated_lights":[[o.name,e.data.type,e.data.energy,list(e.data.color),
                              np.asarray(e.matrix_world).tolist()] for o in s.objects
                         if o.type=="LIGHT" and not (e:=o.evaluated_get(dg)).hide_render]},
       "grade":{"floor_owner":FLOOR,"actual_floor_faces_and_materials":distinct_terrain,
          "basal_vertices":len(idx),"matched_floor_vertices":len(offsets),"signed_vertical_min_max_m":[min_gap,max_gap],
          "sample_edge_endpoints_straddling_actual_floor_count":len(continuous),"nearest_sample_signed_m":offsets[near],
          "top_down_scene_rays":grade,"original_camera_front_rays":cam},
       "stem":{"height_m":height,"source_name":stem.name,"camera_first_hit_count":camera_stem_count,
          "contact_ndc":cor.tolist(),"basal_projected_ndc_bounds":[base_xy.min(axis=0).tolist(),base_xy.max(axis=0).tolist()],
          "camera_accessible_named_root_flares_not_visible_claim":named_organs},
       "nursery_donors_geometry_only":donors,
       "limit":"Evaluated local geometry first-hit and signed vertical grade, not soil biology, render pixels or mature root visibility"}
    print(TAG+json.dumps(record, sort_keys=True, allow_nan=False, ensure_ascii=False), flush=True)
    need(record["all_stage_checks_passed"], "f1258 geometry witness did not match the contact and camera gates")


if __name__ == "__main__":
    native()
