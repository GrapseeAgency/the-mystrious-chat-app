"""One earlier edit in the same two Wisteria views. No saved Blender edits.

Reuses the exact prior all-55 fit receipt for unchanged shots. Recomputes all
original checked ray dates plus every newly assigned frame (737..740), on
the exact same signed R10 native master and unchanged fixed camera poses.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT=Path(sys.argv[sys.argv.index("--")+1]).resolve(strict=True)
SOURCE_SHA="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
PRIOR_SHA="86e7be390620f20c48e87b5daa044ee6887f67235badc1a417ad996730ba2d47"
CUT=737
DEPTH=2.2
MARGIN=.087
FRAMES=range(708,763)
SWAP=(737,738,739,740)
SCENE="Ochiba • Japanese wisteria"
BIRD="Fujidana · Mejiro · "
BRANCH="A · arm2.side0"
W,H=768,432


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def exact_points(o,dg):
    ob=o.evaluated_get(dg)
    assert not ob.hide_render and not ob.hide_viewport,o.name
    mesh=ob.to_mesh()
    try:
        ws=[ob.matrix_world@v.co for v in mesh.vertices]
        assert ws and all(math.isfinite(a) for p in ws for a in p),o.name
        return ws
    finally:
        ob.to_mesh_clear()


def box(p):
    return tuple((min(v[i] for v in p),max(v[i] for v in p)) for i in range(len(p[0])))


def corners(p):
    x,y,z=box(p)
    return [Vector((a,b,c)) for a in x for b in y for c in z]


def sample(q,n):
    return [q[len(q)*i//n] for i in range(n)] if len(q)>n else q


def camera(s,tag,fixed):
    d=bpy.data.cameras.new("R11 no-save cut test unchanged "+tag)
    d.type="ORTHO";d.clip_start=.008;d.clip_end=150
    c=bpy.data.objects.new(d.name,d)
    s.collection.objects.link(c)
    c.location=fixed["location"];c.rotation_euler=fixed["euler"]
    d.ortho_scale=fixed["ortho_width_m"]
    s.camera=c
    bpy.context.view_layer.update()
    return c


def cast(s,dg,points,fixed,names):
    axis=Vector(fixed["axis"]);aim=Vector(fixed["aim"])
    hits=0
    blocked={}
    for p in points:
        depth=DEPTH+(aim-p).dot(axis)
        found,_,_,_,o,_=s.ray_cast(dg,p+axis*depth,-axis,distance=depth+.003)
        if found and o.original.name in names:
            hits+=1
        elif found:
            n=o.original.name
            blocked[n]=blocked.get(n,0)+1
    return [hits,len(points)],blocked


def camera_bounds(s,c,verts,outer,mount):
    inner=box([tuple(world_to_camera_view(s,c,p)) for p in verts])
    ext=box([tuple(world_to_camera_view(s,c,p)) for p in outer])
    assert inner[2][0]>c.data.clip_start and inner[2][1]<c.data.clip_end
    edge=min(ext[0][0],1-ext[0][1],ext[1][0],1-ext[1][1])
    center=world_to_camera_view(s,c,mount)
    return {"shot":"B","edge_margin":edge,"bird_bbox_uv_bottom_origin":inner[:2],
            "root_xy_top_origin":[center.x,1-center.y],
            "390px_bird_box":[390*(inner[0][1]-inner[0][0]),390*H/W*(inner[1][1]-inner[1][0])]}


def forframe(s,root,parts,f,live):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    part=root.evaluated_get(dg)
    assert (not part.hide_render and not part.hide_viewport)==live,(f,"root visibility changed")
    flags=[o.evaluated_get(dg) for o in parts]
    assert all(o.hide_render==o.hide_viewport==(not live) for o in flags),(f,"bird part visibility changed")
    return dg,part.matrix_world.translation.copy()


def shot(f):
    return "A" if f<CUT else "B"


source=Path(bpy.data.filepath).resolve(strict=True)
prior_path=ROOT/"Wisteria-R11-Two-Fixed-Shots.geometry.json"
assert bpy.app.version==(4,3,2) and sha(source)==SOURCE_SHA and source.stat().st_size==104719949
assert sha(prior_path)==PRIOR_SHA
prior=json.loads(prior_path.read_bytes())
assert prior["source_sha256"]==SOURCE_SHA
assert prior["cut_at_native_frame"]==741 and prior["native_fps"]==30
assert tuple(f for f in FRAMES if f<CUT and prior["per_frame"][str(f)]["shot"]=="B")==()
assert tuple(f for f in FRAMES if f>=CUT and prior["per_frame"][str(f)]["shot"]=="A")==SWAP
unchanged=dict(prior["geometry_gate"])
assert all(ok for name,ok in unchanged.items() if name!="all_selected_bird_surface_at_least_7_of_24")
assert not unchanged["all_selected_bird_surface_at_least_7_of_24"]
assert {int(f) for f,q in prior["ray_checks"].items() if q["bird"][0]<7}=={739}

s=bpy.data.scenes[SCENE]
bpy.context.window.scene=s
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=W,H,100
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
s.render.use_border=s.render.use_crop_to_border=False
assert s.render.fps/s.render.fps_base==30
root=s.objects[BIRD+"native perch frame"];branch=s.objects[BRANCH]
assert root.parent==branch
parts=sorted((o for o in root.children_recursive if o.type in {"MESH","CURVE"}),key=lambda o:o.name)
assert len(parts)==8
names={o.name for o in parts}
ready=prior["fixed_cameras"]
cams={tag:camera(s,tag,sp) for tag,sp in ready.items()}
for f in (707,763):
    forframe(s,root,parts,f,False)

# Preserve exact previously tested twig samples at f726 and f741; the edited
# opening of lower shot gets one additional matching branch witness.
twigs={}
for f in (720,726,737,741,748):
    dg,seat=forframe(s,root,parts,f,True)
    vs=sorted((p for p in exact_points(branch,dg) if (p-seat).length<.16),key=lambda p:(p-seat).length)
    assert len(vs)>=12
    twigs[f]=vs

rays={}
frame_proof=dict(prior["per_frame"])
old_wide_at_739=None
wide_body_at_751=None
for f in sorted(set(int(i) for i in prior["ray_checks"])|set(SWAP)):
    dg,mount=forframe(s,root,parts,f,True)
    chunks={o.name:exact_points(o,dg) for o in parts}
    bird=sample([p for group in chunks.values() for p in group],24)
    body=sample([p for name,group in chunks.items() if any(x in name for x in ("breast to crown","beak","orbital"))
                 for p in group],12)
    assert len(bird)==24 and len(body)==12
    active=shot(f)
    br,body_occluders=cast(s,dg,body,ready[active],names)
    sr,bird_occluders=cast(s,dg,bird,ready[active],names)
    row={"shot":active,"body":br,"bird":sr,
         "nonbird_body_occluders":body_occluders,"nonbird_surface_occluders":bird_occluders}
    if f in (726,737,741):
        merged=(720,726) if f==726 else (737,) if f==737 else (741,748)
        local=[p for i in merged for p in twigs[i] if (p-mount).length<.07]
        assert len(local)>=12,(f,len(local))
        row["twig"],_=cast(s,dg,sample(local,12),ready[active],{BRANCH})
    if f==739:
        old_wide_at_739=cast(s,dg,bird,ready["A"],names)
        assert old_wide_at_739[0]==prior["ray_checks"]["739"]["bird"],old_wide_at_739
    if f==751:
        wide_body_at_751=cast(s,dg,body,ready["A"],names)[0]
    if f in SWAP:
        frame_proof[str(f)]=camera_bounds(s,cams["B"],[p for v in chunks.values() for p in v],
                                          [p for v in chunks.values() for p in corners(v)],mount)
    rays[f]=row
    print("WISTERIA R11 EARLIER CUT ray",f,row,flush=True)
assert sha(source)==SOURCE_SHA and sha(prior_path)==PRIOR_SHA
assert sorted(int(f) for f in frame_proof)==list(FRAMES)
assert all(v["shot"]==shot(int(f)) for f,v in frame_proof.items())
minimum=min(r["edge_margin"] for r in frame_proof.values())
gates={"continuous_native_frame_coverage":True,"scene_visibility_guard":True,"fixed_cameras":True,
       "both_frame_fit":minimum>=MARGIN,
       "all_selected_body_rays_at_least_3_of_12":min(q["body"][0] for q in rays.values())>=3,
       "all_selected_bird_surface_at_least_7_of_24":min(q["bird"][0] for q in rays.values())>=7,
       "perch_twig_visible_both":min(rays[f]["twig"][0] for f in (726,737,741))>=3,
       "takeoff_improves_without_removing_occluders":rays[751]["body"][0]>=wide_body_at_751[0]+2}
receipt={"source_sha256":SOURCE_SHA,"source_bytes":source.stat().st_size,"source_commit":prior["source_commit"],
         "initial_two_view_receipt_sha256":PRIOR_SHA,"prior_cut_native_frame":741,
         "tested_earlier_cut_at_native_frame":CUT,"cut_while_planted":720<=CUT<749,
         "cut_time_from_visible_start_seconds":(CUT-708)/30,
         "fixed_cameras":ready,"native_fps":30,"native_frame_counts":{"A":CUT-708,"B":763-CUT},
         "dimensions_px":[W,H],"unchanged_projected_frames_carried_forward":len(FRAMES)-len(SWAP),
         "new_lower_native_frames":SWAP,"minimum_conservative_margin":minimum,
         "wide_at_f739_original_obstruction":{"surface":old_wide_at_739[0],"occluders":old_wide_at_739[1]},
         "wide_vs_lower_at_f751":{"wide_body":wide_body_at_751,"lower_body":rays[751]["body"]},
         "ray_checks":rays,"per_frame":frame_proof,
         "geometry_gate":gates,"passed_full_existing_geometry_gates":all(gates.values()),
         "scope":"An earlier fixed-view edit during the original perch. No geometry, camera transforms, keyed timing or blockers changed; no stills or clip in this check."}
out=ROOT/"Wisteria-R11-Two-Fixed-Shots.early-cut.geometry.json"
with out.open("x",encoding="utf-8") as f:
    json.dump(receipt,f,ensure_ascii=False,indent=2,allow_nan=False)
    f.write("\n")
print("WISTERIA R11 EARLIER CUT",gates,flush=True)
