"""Retain the R9 arbor but bind bark-side ties to evaluated native triangles.

Stock Blender 4.3.2. The exact published R9 is input only. Without
FUJIDANA_SEATS_SAVE this authors and audits in memory and writes no file.
The triangle, Hook and reach gate passed a small native fixture; no full R9 has run.
"""
import hashlib
import json
import os
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri

R9="b46a87e60edb7032f768e84161f7a4c26959bd7b4a16fbe096b873d0ff2401e7"
PREFIX="Fujidana · "
BIND=978
DATES=(320,420,527,557,622,664,686,708,726,749,810,904,950,978,1016,1084)
ROOTS=("Hooked apex • 00","Hooked apex • 01","Hooked apex • 02","Hooked apex • 03",
       "Bronze primordium • 00","Bronze primordium • 02","A · stem","A · root0",
       "Fujidana · Mejiro · native perch frame")


def active(o):
    return not (o.hide_render or o.hide_viewport)


def original_fingerprint(o):
    ad=o.animation_data
    action=ad.action if ad else None
    return (o.name,o.parent.name if o.parent else None,
            o.data.name if o.data else None,
            tuple((c.data_path,c.array_index,c.extrapolation,c.mute,
                   tuple((tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)
                         for k in c.keyframe_points)) for c in action.fcurves) if action else ())


def endpoint(hook, local):
    # Curve owner local -> target delta -> world, the Hook modifier's target
    # transform. The two rail-side control points stay unmodified.
    return hook.object.matrix_world @ hook.matrix_inverse @ local


def closest_world(e,bvh,world_p,distance=1e10):
    inv=e.matrix_world.inverted()
    local,normal,poly,_=bvh.find_nearest(inv @ world_p,distance)
    assert local is not None and normal is not None
    return e.matrix_world @ local,poly


def original_site(tether, receipt):
    h=tether.modifiers.get("Living shoulder moves only bark-side point")
    assert h and h.type=="HOOK" and h.object
    assert tether.parent is None and len(tether.data.splines)==1
    p=tether.data.splines[0].points
    assert len(p)==3
    old_tip=endpoint(h,p[-1].co.xyz)
    rows=sorted((((Vector(a["site_m"])-old_tip).length,i,a) for i,a in enumerate(receipt["mature_support_seats"])))
    dist,_,row=rows[0]
    assert dist<.009 and row["native_shoulder"]==h.object.name
    return h,tuple(p[i].co.xyz.copy() for i in range(3)),row


def bind_triangle(c, arm, source_point, label, deps):
    e=arm.evaluated_get(deps)
    assert not arm.modifiers, "surface indices must be identical to original mesh topology"
    e.data.calc_loop_triangles()
    tree=BVHTree.FromObject(arm,deps)
    hit,poly=closest_world(e,tree,source_point)
    assert (hit-source_point).length<.010, (arm.name,"wrong bark neighborhood")
    tris=[t for t in e.data.loop_triangles if t.polygon_index==poly]
    assert tris, (arm.name,poly,"empty native polygon")
    world=lambda tri:[e.matrix_world @ e.data.vertices[n].co for n in tri.vertices]
    best=min(tris,key=lambda tri:(closest_point_on_tri(hit,*world(tri))-hit).length_squared)
    indices=tuple(best.vertices)
    assert len(set(indices))==3 and min(indices)>=0
    coords=world(best)
    area=(coords[1]-coords[0]).cross(coords[2]-coords[0]).length*.5
    assert area>2e-8, (arm.name,"unstable source triangle")
    anchor=bpy.data.objects.new(PREFIX+"living bark seat "+label,None)
    c.objects.link(anchor)
    anchor.empty_display_size=.014
    anchor.parent=arm
    anchor.parent_type="VERTEX_3"
    anchor.parent_vertices=indices
    anchor.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
    bind=anchor.matrix_world.copy()
    assert abs(bind.determinant())>1e-8
    anchor.matrix_parent_inverse=bind.inverted()
    anchor.matrix_basis=Matrix.Translation(source_point)
    bpy.context.view_layer.update()
    assert (anchor.matrix_world.translation-source_point).length<.0001,(arm.name,"binding failed")
    assert tuple(anchor.parent_vertices)==indices
    return anchor,indices



def route_visibility(c,tether,saddle,arm,anchor,local_points,label):
    # The arbor is installed before every original arm reaches an adult tie.
    # Visibility follows the real growing seat, not merely arm birth. The
    # point object is a fixed gauge on the permanent rail, not another prop.
    gauge=bpy.data.objects.new(PREFIX+"fixed rail tie gauge "+label,None)
    c.objects.link(gauge)
    rail=tether.matrix_world @ local_points[0]
    gauge.location=rail
    bpy.context.view_layer.update()
    rest=(rail-anchor.matrix_world.translation).length
    limit=min(.216,max(.089,rest+.059))
    for obj in (tether,saddle):
        ad=obj.animation_data
        old=ad.action
        assert old and all(f.data_path in {"hide_render","hide_viewport"} for f in old.fcurves)
        old.use_fake_user=True
        obj["Fujidana original visibility action"]=old.name
        ad.action=None
        for prop in ("hide_render","hide_viewport"):
            drv=obj.driver_add(prop).driver
            drv.type="SCRIPTED"
            v=drv.variables.new()
            v.name="wood_hidden";v.type="SINGLE_PROP"
            v.targets[0].id=arm;v.targets[0].data_path=prop
            distance=drv.variables.new()
            distance.name="seat_distance";distance.type="LOC_DIFF"
            for t,source in zip(distance.targets,(gauge,anchor)):
                t.id=source;t.transform_space="WORLD_SPACE"
            drv.expression=f"frame < 420 or wood_hidden > 0.5 or seat_distance > {limit:.8f}"
            assert drv.is_simple_expression
    return limit


def contact_samples(scene, jobs):
    results={}
    for frame in DATES:
        scene.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        for o,h,arm,points in jobs:
            if not active(o.evaluated_get(dg)):
                continue
            native=arm.evaluated_get(dg)
            assert active(native), (frame,arm.name,"tie shown without its arm")
            tree=BVHTree.FromObject(arm,dg)
            position=endpoint(h,points[-1])
            p,_=closest_world(native,tree,position)
            d=(p-position).length*1000
            # Rail end is never hooked. Check the owned control card and the
            # stable transform, separately from the living end's measurement.
            rail=o.matrix_world @ o.data.splines[0].points[0].co.xyz
            results[(o.name,frame)]=(d,tuple(rail))
    return results


def main():
    d,s=bpy.data,bpy.context.scene
    with Path(d.filepath).open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==R9,"use exact published reconstructed R9"
    assert bpy.app.version==(4,3,2)
    assert (s.frame_start,s.frame_end)==(1,1092)
    start=s.frame_current
    c=d.collections[PREFIX+"editable support"]
    receipt=json.loads(c["Fujidana measured native support receipt"])
    probe=[d.objects[n] for n in ROOTS]
    assert probe[-1].parent.name=="A · arm2.side0"
    protected=[original_fingerprint(o) for o in probe]
    s.frame_set(BIND)
    ties=sorted([o for o in c.objects if o.name.startswith(PREFIX+"batten tether ")],key=lambda o:o.name)
    assert len(ties)==len(receipt["mature_support_seats"])==4
    before_jobs=[]
    for tether in ties:
        mod,points,seat=original_site(tether,receipt)
        before_jobs.append((tether,mod,d.objects[seat["arm"]],points))
    before=contact_samples(s,before_jobs)
    s.frame_set(BIND)
    audit=[]
    for tether,mod,arm,local in before_jobs:
        label=tether.name.split()[-1]
        target=endpoint(mod,local[-1])
        saddle=d.objects[PREFIX+"measured fibre seat "+label]
        saddle_matrix=saddle.matrix_world.copy()
        dg=bpy.context.evaluated_depsgraph_get()
        anchor,tri=bind_triangle(c,arm,target,label,dg)
        mod.object=anchor
        mod.matrix_inverse=anchor.matrix_world.inverted() @ tether.matrix_world
        saddle.parent=anchor
        saddle.matrix_parent_inverse=anchor.matrix_world.inverted()
        saddle.matrix_basis=saddle_matrix
        bpy.context.view_layer.update()
        assert (endpoint(mod,local[-1])-target).length<.00015
        limit=route_visibility(c,tether,saddle,arm,anchor,local,label)
        audit.append({"tether":tether.name,"arm":arm.name,"native_triangle":tri,"reach_limit_m":limit})
    after=contact_samples(s,before_jobs)
    assert after.keys()<=before.keys() and len(after)>=36, "insufficient attached native poses"
    assert [original_fingerprint(o) for o in probe]==protected, "protected Yasumi, Mejiro or root changed"
    assert all(before[k][1]==v[1] for k,v in after.items()), "the rail end moved"
    max_old=max(before[k][0] for k in after)
    max_new=max(v[0] for v in after.values())
    assert max_new<11.5, ("contact clearance exceeds target",max_new)
    for row in audit:
        n=row["tether"]
        dates=[k for k in after if k[0]==n]
        row["dates"]=[x[1] for x in dates]
        row["old_max_mm"]=round(max(before[k][0] for k in dates),5)
        row["new_max_mm"]=round(max(after[k][0] for k in dates),5)
    result={"exact_parent_sha256":R9,"native_pose_pairs":len(after),
            "old_comparable_worst_clearance_mm":max_old,"new_worst_clearance_mm":max_new,
            "withheld_unreached_source_poses":len(before.keys()-after.keys()),
            "retained_complete_r9":True,"seats":audit}
    c["Fujidana living bark contact receipt"]=json.dumps(result,sort_keys=True)
    s.frame_set(start)
    print("FUJIDANA LIVING SEATS "+json.dumps(result,sort_keys=True),flush=True)
    out=os.environ.get("FUJIDANA_SEATS_SAVE")
    if out:
        p=Path(out).resolve()
        assert not p.exists() and p.suffix==".blend" and p!=Path(d.filepath).resolve()
        assert max_new<max_old, "do not export without an improvement over exact R9"
        bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,copy=True)


if __name__=="__main__":
    main()
