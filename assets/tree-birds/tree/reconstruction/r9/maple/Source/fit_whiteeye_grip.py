"""Maple R9 continuation: two existing white-eyes grip changing native bark.

Opt-in authoring pass for a *new* Blender file opened from the verified R9
master; never edits the input. Fixture-validated only: an animated elliptical
mesh gave 720 whole/half-frame native contacts, -0.0593 to +0.0978 mm signed
clearance, and preserved the four sampled inherited hide-key endpoints.
Real R9 branches, new candidate bytes, and artistic appearance are unverified. No new bird, altered flight or tree assets.
Blender 4.3: --python-exit-code 17 --python fit_whiteeye_grip.py -- source.blend candidate.blend receipt.json
"""
import hashlib
import json
from math import cos, pi, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE = "858adeffb63c18721584be1f9569d7d6adbe0cea0ec96d7b89852c14d6d71406"
SCENE = "Maple | Between the Lobes"
BIRD_COLLECTION = "Maple R9 | Warbling White-eye"
SITES = (
    ("Summer, olive in the light", "Wood art9b-015233958e506790e2cb", 9, (130, 162, 158), .006868075222419136, 2874, 2922),
    ("Autumn, the copper bough", "Wood art9b-4b1b4b3089e0e819418f", 4, (60, 92, 72), .006786052927994821, 2950, 2997),
)
RADIAL = 10


def require(value, reason):
    if not value:
        raise RuntimeError(reason)


class Bark:
    def __init__(self, verts, polys, ring):
        require(len(verts) % 16 == 0 and 2 <= ring < len(verts)//16-2, "original native ring topology changed")
        self.bvh = BVHTree.FromPolygons(verts, polys)
        centers = [sum(verts[16*i:16*(i+1)], Vector())/16 for i in range(ring-2, ring+3)]
        self.centers = sorted(centers, key=lambda q: q.x)
        require(all(b.x-a.x > .0002 for a,b in zip(self.centers,self.centers[1:])),
                "live bark curves back through the foot span")

    @classmethod
    def live(cls, seat, wood, ring, dg):
        ev = wood.evaluated_get(dg)
        require(not ev.hide_render and not ev.hide_viewport, "supporting wood is hidden")
        transform = seat.evaluated_get(dg).matrix_world.inverted() @ ev.matrix_world
        mesh = ev.to_mesh()
        try:
            return cls([transform@v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons], ring)
        finally:
            ev.to_mesh_clear()

    def section(self, x, angle):
        require(self.centers[0].x < x < self.centers[-1].x, "foot goes beyond original support neighborhood")
        a,b = next((a,b) for a,b in zip(self.centers,self.centers[1:]) if a.x <= x <= b.x)
        mid = a.lerp(b, (x-a.x)/(b.x-a.x))
        ray = Vector((0., sin(angle), cos(angle)))
        hit, normal, _, dist = self.bvh.ray_cast(mid, ray, .017)
        require(hit is not None and .0028 <= dist <= .013 and ray.dot(normal) > .65,
                "no outward bark triangle at this digit station")
        return hit, normal


def sweep(points, radii, normals, triage):
    vertices = []
    for i,p in enumerate(points):
        t = (points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        first = normals[i] - t*normals[i].dot(t)
        require(first.length > .4, "degenerate plantar section")
        first.normalize()
        up = t.cross(first)
        vertices.extend(p+radii[i]*(first*cos(2*pi*j/RADIAL)+up*sin(2*pi*j/RADIAL)) for j in range(RADIAL))
    constraints = [(i*RADIAL+RADIAL//2, lo, hi) for i,(lo,hi) in triage.items()]
    return vertices,constraints


def fit(bark, sign, digit, claw):
    # Shoulder stays at the original tarsus. Forward digits fan in an
    # anisodactyl grip, while the longer fourth digit opposes toward the rear.
    x = sign*.0112
    opp = -1 if digit == 3 else 1
    dx = ((digit-1)*.0016 if digit < 3 else sign*.00065)
    angle = radians((105,115,109,118)[digit])
    if not claw:
        knots = [(a,xi,r,g) for a,xi,r,g in (
            (10,.19,.00068,.00022),(23,.36,.00058,.00007),(37,.54,.00062,-.00006),
            (51,.68,.00055,.00002),(65,.80,.00050,.00005),(79,.90,.00046,-.00005),
            (93,.96,.00039,.00003))]
        if angle > radians(96):
            knots.append((angle*180/pi,1.,.00033,.00008))
        points = [Vector((x,0.,.0011))]
        radii = [.00073]
        normals = [Vector((0.,0.,1.))]
    else:
        d = angle*180/pi
        knots = [(d,1.,.00033,.00008),(d+6,1.015,.00027,.00008),
                 (d+12,1.023,.00018,.00003),(d+20,1.027,.00009,-.00004),
                 (d+26,1.024,.000042,.00001)]
        points, radii, normals = [], [], []
    constraints = {}
    for a,xi,r,gap in knots:
        hit,normal = bark.section(x+xi*dx, opp*radians(a))
        p = hit + normal*(r+gap)
        i = len(points)
        points.append(p);radii.append(r);normals.append(normal)
        if i >= 2:
            # Plantar face must be near the support, with only shallow pad
            # compression tolerated. Toe-root blend is not treated as contact.
            constraints[i] = (-.00024, .00038)
    return sweep(points,radii,normals,constraints)


def faces_for(n):
    require(n >= 3*RADIAL and n % RADIAL == 0, "invalid toe sweep")
    faces = [tuple(reversed(range(RADIAL)))]
    for i in range(n//RADIAL-1):
        faces += [(i*RADIAL+j,i*RADIAL+(j+1)%RADIAL,
                   (i+1)*RADIAL+(j+1)%RADIAL,(i+1)*RADIAL+j) for j in range(RADIAL)]
    return faces+[tuple(range(n-RADIAL,n))]


def signed_gap(bark, p):
    v,n,_,d = bark.bvh.find_nearest(p,.005)
    require(v is not None, "contact crosses a real-surface gap")
    return -d if (p-v).dot(n)<0. else d


def resolve_study(scene, woodname, vertex_ids):
    # Published objects are namespace-prefixed, and Blender truncates long
    # labels. Use the exact archival branch and vertex-parent identity instead.
    wood = scene.objects.get(woodname)
    require(wood is not None and wood.type == "MESH", ("original wood vanished",woodname))
    c = bpy.data.collections.get(BIRD_COLLECTION)
    require(c is not None, "original published bird collection vanished")
    seats = [o for o in c.objects if o.type=="EMPTY" and o.name in scene.objects
             and o.parent==wood and o.parent_type=="VERTEX_3"
             and tuple(o.parent_vertices)==vertex_ids]
    require(len(seats)==1,(woodname, vertex_ids,"ambiguous or missing published native seat"))
    return seats[0],wood


def legacy_axis(radius, sign, digit, claw):
    """Immutable source tube centers from the archived R9 authored anatomy."""
    x=sign*.0112
    opp=-1. if digit==3 else 1.
    dx=(digit-1)*.002 if digit<3 else -.001
    base=[(x,0,.0011),(x+.55*dx,opp*radius*.63,-radius*.10),
          (x+dx,opp*radius*.96,-radius*.48),(x+1.25*dx,opp*radius*.92,-radius*1.06)]
    if claw:
        base=[base[-1],(x+1.32*dx,opp*radius*.84,-radius*1.25),
              (x+1.35*dx,opp*radius*.72,-radius*1.28)]
    return tuple(Vector(q) for q in base)


def resolve_digits(seat, radius):
    # Only the original direct child tubes are eligible. All eight poses and
    # their matching claws must individually resolve by every stored ring center;
    # collection order, Blender suffixes and material display names are irrelevant.
    old={}
    for o in seat.children:
        if o.type!="MESH" or len(o.data.vertices) not in (24,32):
            continue
        if len(o.data.polygons) != len(o.data.vertices)-6:
            continue
        coords=[v.co for v in o.data.vertices]
        old[o]=tuple(sum(coords[i:i+8],Vector())/8 for i in range(0,len(coords),8))
    result={}
    for s in (-1,1):
        for d in range(4):
            for claw in (False,True):
                expected=legacy_axis(radius,s,d,claw)
                matches=[o for o,axis in old.items() if len(expected)==len(axis)
                         and max((q-p).length for q,p in zip(expected,axis))<.000002]
                require(len(matches)==1,(seat.name,s,d,claw,"missing or ambiguous original digit axis"))
                o=matches[0]
                require(o not in result and o.animation_data and o.animation_data.action
                        and max(abs(o.matrix_basis[i][j]-(i==j)) for i in range(4) for j in range(4))<1e-6,
                        (seat.name,s,d,claw,"non-native object pose or repeated original digit"))
                result[o]=(s,d,claw,[])
    require(len(result)==16,"existing two feet must contribute exactly sixteen native digit/claw meshes")
    return result


def animate_existing(obj, seq):
    old = obj.data
    require(old.users == 1 and not old.shape_keys and len(old.materials)==1, "unexpected source foot data")
    mat = old.materials[0]
    first = seq[0][1]
    mesh = bpy.data.meshes.new(obj.name+" | certified native grip")
    mesh.from_pydata(first, [], faces_for(len(first)))
    mesh.update()
    mesh.materials.append(mat)
    for p in mesh.polygons: p.use_smooth=True
    old.use_fake_user = True   # original visible anatomy remains editable as a datablock in the new file
    obj.data = mesh
    obj.shape_key_add(name="Basis")
    for frame, verts, _ in seq[1:]:
        k = obj.shape_key_add(name=f"Native bark f{frame}")
        k.data.foreach_set("co", [v for p in verts for v in p])
        for f,v in ((frame-1,0.),(frame,1.),(frame+1,0.)):
            k.value=v;k.keyframe_insert("value",frame=f)
    for ch in mesh.shape_keys.animation_data.action.fcurves:
        for point in ch.keyframe_points: point.interpolation="LINEAR"
    return old.name


def validate_evaluated_contacts(scene, seat, wood, ring, start, stop, samples):
    tested = 0
    lo, hi = 1., -1.
    for step in range(2*(stop-start)+1):
        f = start+step//2
        scene.frame_set(f,subframe=.5*(step%2))
        dg = bpy.context.evaluated_depsgraph_get()
        bark = Bark.live(seat,wood,ring,dg)
        for obj,seq in samples.items():
            ev = obj.evaluated_get(dg)
            mesh = ev.to_mesh()
            try:
                expected = seq[f-start][1]
                if step%2: expected = [a.lerp(b,.5) for a,b in zip(expected,seq[f-start+1][1])]
                require(len(mesh.vertices)==len(expected) and max((v.co-q).length for v,q in zip(mesh.vertices,expected))<.000003,
                        (obj.name,f,"actual evaluated key pose differs from authored geometry"))
                for idx,mn,mx in seq[0][2]:
                    gap = signed_gap(bark,mesh.vertices[idx].co)
                    lower_ring = idx-RADIAL//2
                    deepest = min(signed_gap(bark,mesh.vertices[j].co) for j in range(lower_ring,lower_ring+RADIAL))
                    require(deepest >= mn,(obj.name,f,step%2,idx,"digit cross-section bites through bark",deepest))
                    require(mn <= gap <= mx,(obj.name, f, step%2,idx, "bark contact failed", gap))
                    tested += 1
                    lo=min(lo,gap);hi=max(hi,gap)
            finally:
                ev.to_mesh_clear()
    return dict(contact_points=tested,signed_bark_clearance_mm=[lo*1000,hi*1000],
                dates=2*(stop-start)+1, half_frame_samples=True)


def run(input_path, result_path, receipt_path):
    require(Path(bpy.data.filepath).resolve() == input_path.resolve(), "wrong Blender input")
    require(input_path.resolve()!=result_path.resolve() and not result_path.exists() and not receipt_path.exists(),
            "refusing overwrite or input mutation")
    with input_path.open("rb") as fp:
        require(hashlib.file_digest(fp,"sha256").hexdigest()==BASE,"not the exact verified R9 Maple master")
    scene=bpy.data.scenes[SCENE]
    bpy.context.window.scene=scene
    original=(scene.frame_current,scene.frame_subframe)
    reports=[]
    for site,woodname,ring,vertex_ids,radius,start,stop in SITES:
        seat,wood=resolve_study(scene,woodname,vertex_ids)
        tracks=resolve_digits(seat,radius)
        for f in range(start,stop+1):
            scene.frame_set(f)
            bark=Bark.live(seat,wood,ring,bpy.context.evaluated_depsgraph_get())
            for s,d,claw,seq in tracks.values():
                vertices,checks=fit(bark,s,d,claw)
                seq.append((f,vertices,checks))
        retained=[animate_existing(obj,track[3]) for obj,track in tracks.items()]
        proof=validate_evaluated_contacts(scene,seat,wood,ring,start,stop,{o:t[3] for o,t in tracks.items()})
        for f in (start-1,start,stop,stop+1):
            scene.frame_set(f)
            hidden = not start <= f <= stop
            require(all(o.hide_render==hidden and o.hide_viewport==hidden for o in tracks),
                    (site,f,"original seasonal visibility changed"))
        reports.append(dict(site=site, supporting_wood=woodname, unchanged_interval=[start,stop],
                            edited_feet_meshes=len(tracks), editable_prior_meshes=retained, **proof))
    scene.frame_set(original[0],subframe=original[1])
    receipt=dict(baseline_sha256=BASE, results=reports, no_flight=True,
                 source="Evaluated native bark triangles at every integer; actual toe points tested at whole and half dates.",
                 scope="Existing digit grasp only. No crown, leaf, seat, material, bird posture or visibility edit.")
    bpy.data.texts.new("Maple R9 | Native White-eye Grip Proof").write(json.dumps(receipt,indent=2))
    bpy.context.preferences.filepaths.save_version=0
    require("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(result_path),compress=True), "candidate save failed")
    with result_path.open("rb") as fp:
        receipt["candidate_sha256"]=hashlib.file_digest(fp,"sha256").hexdigest()
    receipt_path.write_text(json.dumps(receipt,indent=2)+"\n")


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==3,"expected input .blend, new output .blend, and new receipt .json")
    run(*(Path(a) for a in args))
