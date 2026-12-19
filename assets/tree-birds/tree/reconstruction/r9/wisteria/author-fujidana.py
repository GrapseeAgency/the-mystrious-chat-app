"""Fujidana R9 reconstruction: source-authored cedar support around exact Yasumi.

Blender 4.3.2 CLI. Pass the pinned rebuilt R8 as the input .blend;
no output is written unless FUJIDANA_SAVE names a new .blend path.
A native audit and matched visual review are required before production use.
"""
import hashlib
import json
import math
import os
from runpy import run_path
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector
import numpy as np

PARENT = "c8d0c69a80b5bd3d94cf721d0a25a82ddcd3d4b5d38ed09ac2417d9f7b8aee06"
PREFIX = "Fujidana · "
FRAMES = (94, 155, 217, 320, 420, 527, 622, 726, 810, 978, 1016)
POSTS_X = (-1.85, .39)
POSTS_Y = (.32, 1.02)
PURLINS = (-1.66, -1.25, -.83, -.41, -.04, .30)
PURLIN_SPAN_Y = (-.53, 1.17)
YOUNG_START, ARBOR_START = (94, 320)
WOOD = (*(f"A · arm{i}" for i in range(6)), "Mature twin · 0", "Mature twin · 1")

def color(value):
    return (*value, 1.0)


def timber_material(d, name, dark, light):
    material = d.materials.new(name)
    material.diffuse_color = color(tuple((a+b)/2 for a,b in zip(dark,light)))
    material.use_nodes = True
    n = material.node_tree.nodes
    l = material.node_tree.links
    p = n.get("Principled BSDF")
    p.inputs["Roughness"].default_value = .69
    p.inputs["IOR"].default_value = 1.47
    coord = n.new("ShaderNodeTexCoord")
    axis = n.new("ShaderNodeVectorMath")
    axis.operation = "MULTIPLY"
    axis.inputs[1].default_value = (6.9, 6.9, .38)
    l.new(coord.outputs["Generated"], axis.inputs[0])
    grain = n.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 8.1
    grain.inputs["Detail"].default_value = 4.0
    grain.inputs["Roughness"].default_value = .68
    l.new(axis.outputs["Vector"], grain.inputs["Vector"])
    shade = n.new("ShaderNodeValToRGB")
    shade.color_ramp.elements[0].position = .29
    shade.color_ramp.elements[0].color = color(dark)
    shade.color_ramp.elements[1].position = .77
    shade.color_ramp.elements[1].color = color(light)
    warm = shade.color_ramp.elements.new(.56)
    warm.color = color(tuple(.45*a+.55*b for a,b in zip(dark,light)))
    l.new(grain.outputs["Fac"], shade.inputs[0])
    l.new(shade.outputs["Color"], p.inputs["Base Color"])
    grooves = n.new("ShaderNodeBump")
    grooves.inputs["Strength"].default_value = .29
    grooves.inputs["Distance"].default_value = .007
    l.new(grain.outputs["Fac"], grooves.inputs["Height"])
    l.new(grooves.outputs["Normal"], p.inputs["Normal"])
    return material


def matte_material(d, name, rgb, rough=.91):
    mat = d.materials.new(name)
    mat.diffuse_color = color(rgb)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = color(rgb)
    p.inputs["Roughness"].default_value = rough
    return mat

def block(d, collection, name, a, b, half_x, half_y, material,
          bevel=.012, roll=0.0):
    # Native dimensions in metres; local Z is the grain axis.
    a, b = Vector(a), Vector(b)
    axis = b-a
    assert axis.length > .04, (name, axis.length)
    z = axis.length*.5
    coords = [(-half_x,-half_y,-z),(half_x,-half_y,-z),(half_x,half_y,-z),(-half_x,half_y,-z),
              (-half_x,-half_y,z),(half_x,-half_y,z),(half_x,half_y,z),(-half_x,half_y,z)]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh = d.meshes.new(name)
    mesh.from_pydata(coords, [], faces)
    mesh.update()
    obj = d.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = (a+b)*.5
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = axis.to_track_quat("Z","Y") @ Quaternion((0,0,1), roll)
    mesh.materials.append(material)
    m = obj.modifiers.new("Soft exposed timber edges", "BEVEL")
    m.width = bevel
    m.segments = 2
    return obj


def cord(d, collection, name, points, material, thickness):
    path = d.curves.new(name, "CURVE")
    path.dimensions = "3D"
    path.bevel_depth = thickness
    path.bevel_resolution = 2
    path.use_fill_caps = True
    spline = path.splines.new("POLY")
    spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points):
        p.co = (*co, 1.0)
    obj = d.objects.new(name, path)
    collection.objects.link(obj)
    path.materials.append(material)
    return obj


def during(obj, first, last):
    for prop in ("hide_render","hide_viewport"):
        for f,hide in ((1, True),(first,False),(last+1,True)):
            setattr(obj, prop, hide)
            obj.keyframe_insert(data_path=prop, frame=f)
    for f in obj.animation_data.action.fcurves:
        for k in f.keyframe_points:
            k.interpolation = "CONSTANT"


def follow_visibility(obj, original):
    # The support frame can exist when an arm is absent; its tied rope cannot.
    source=original.animation_data.action
    for prop in ("hide_render","hide_viewport"):
        curve=source.fcurves.find(prop)
        assert curve is not None, (original.name,"missing native visibility curve",prop)
        previous=None
        for stamp in range(1,1094):
            hide=stamp<ARBOR_START or stamp>1092 or curve.evaluate(stamp)>.5
            if previous != hide:
                setattr(obj,prop,hide)
                obj.keyframe_insert(data_path=prop,frame=stamp)
                previous=hide
    for f in obj.animation_data.action.fcurves:
        for k in f.keyframe_points:
            k.interpolation="CONSTANT"


def surface(obj, dg):
    e = obj.evaluated_get(dg)
    if e.hide_render and e.hide_viewport:
        return None
    p = np.empty(3*len(e.data.vertices), "f")
    e.data.vertices.foreach_get("co", p)
    m = np.asarray(e.matrix_world)
    return p.reshape(-1,3) @ m[:3, :3].T + m[:3,3]


def wood_envelope(scene):
    frames = {}
    # Keep only the native wood candidates from the full scene, no unlinking.
    for frame in FRAMES:
        scene.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        frames[frame] = {n: p for n in WOOD if (p := surface(bpy.data.objects[n], dg)) is not None}
    return frames


def roof_sites(frames):
    # Descending shoulder ladders run toward the young side. Each numbered
    # purlin is set just below the lowest real native surface at its actual
    # footprint across checked juvenile and mature seasons.
    records = []
    for i,x in enumerate(PURLINS):
        sw = .041
        found = []
        measured = {}
        for f in (320,420,527,622,726,810,978,1016):
            for name, p in frames[f].items():
                band = p[(np.abs(p[:,0]-x) <= sw) & (p[:,1]>=PURLIN_SPAN_Y[0]) &
                         (p[:,1]<=PURLIN_SPAN_Y[1]) & (p[:,2]>3.72)]
                if not len(band):
                    continue
                site = band[np.argmin(band[:,2])]
                found.append(float(site[2]))
                if f == 978 and name.startswith("A · arm"):
                    measured[name] = site
        top = min(found)-.019 if found else 3.99-.40*x
        assert 3.65 < top < 5.02, (x,top)
        records.append((i,x,top,sw,measured))
    assert sum(bool(r[4]) for r in records) >= 3, "insufficient measured arm/support stations"
    return records


def cobble(d,c,name,center,radius,material,seed):
    verts = [(*center[:2], center[2]+.042)]
    n=14
    for z,fac in ((.003,1.0),(-.064,.88)):
        for i in range(n):
            t=math.tau*i/n
            m=fac*(1+.07*math.sin(4*t+seed)+.03*math.cos(7*t+seed))
            verts.append((center[0]+radius*m*math.cos(t), center[1]+radius*m*.88*math.sin(t),center[2]+z))
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces += [(0,i+1,j+1),(i+1,n+i+1,n+j+1,j+1)]
    faces.append(tuple(range(2*n,n,-1)))
    mesh=d.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    ob=d.objects.new(name,mesh)
    c.objects.link(ob)
    mesh.materials.append(material)
    m=ob.modifiers.new("Worn stone lip","BEVEL");m.width=.010;m.segments=2
    return ob


def camera(d,c,name,location,target,scale):
    data=d.cameras.new(name)
    data.type="ORTHO";data.ortho_scale=scale
    o=d.objects.new(name,data);c.objects.link(o)
    o.location=location
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    data.clip_end=80
    return o


def make():
    d,s=bpy.data,bpy.context.scene
    with Path(d.filepath).open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==PARENT, "exact rebuilt R8 required"
    assert (s.frame_start,s.frame_end)==(1,1092)
    assert s.timeline_markers["Training"].frame==YOUNG_START
    assert d.collections.get(PREFIX+"editable support") is None
    # Original objects, actions, collection assignments and scene choices stay native.
    original = {ob.name:(ob.as_pointer(),ob.parent.name if ob.parent else None,
                         ob.animation_data.action.name if ob.animation_data and ob.animation_data.action else None)
                for ob in d.objects}
    start=s.frame_current
    frames=wood_envelope(s)
    roof=roof_sites(frames)
    c=d.collections.new(PREFIX+"editable support");s.collection.children.link(c)
    cedar=timber_material(d,PREFIX+"rain-dark cedar",(.069,.034,.017),(.313,.169,.079))
    fresh=timber_material(d,PREFIX+"split cedar end",(.088,.041,.021),(.37,.217,.103))
    stone=matte_material(d,PREFIX+"grey wet fieldstone",(.22,.235,.226))
    fiber=matte_material(d,PREFIX+"soft weathered palm fibre",(.211,.119,.059),.83)
    lower=lambda x: -0.39*x+min(z+.39*xc for _,xc,z,_,_ in roof)-.17
    ground=0.0
    for i,x in enumerate(POSTS_X):
        for j,y in enumerate(POSTS_Y):
            k=f"{i+1}.{j+1}"
            foot=cobble(d,c,PREFIX+"shallow fieldstone "+k,(x,y,ground),.205,stone,i*3+j)
            during(foot,ARBOR_START,1092)
            a=(x,y,ground-.04);b=(x,y,lower(x)+.012)
            post=block(d,c,PREFIX+"cedar upright "+k,a,b,.093,.085,cedar,.016)
            during(post,ARBOR_START,1092)
            for dirx,diry in ((1 if i==0 else -1,0),(0,1 if j==0 else -1)):
                shoulder=(x,y,lower(x)-.58)
                tip=(x+.47*dirx,y+.38*diry, lower(x+.47*dirx)-.035)
                brace=block(d,c,PREFIX+f"seated knee {k}.{dirx}.{diry}",shoulder,tip,
                            .044,.048,cedar,.008)
                during(brace,ARBOR_START,1092)
    for j,y in enumerate(POSTS_Y):
        a=(POSTS_X[0]-.16,y,lower(POSTS_X[0]-.16))
        b=(POSTS_X[1]+.14,y,lower(POSTS_X[1]+.14))
        header=block(d,c,PREFIX+f"long mortised header {j+1}",a,b,.086,.082,cedar)
        during(header,ARBOR_START,1092)
    for i,x in enumerate(POSTS_X):
        z=lower(x)-.055
        cross=block(d,c,PREFIX+f"upright cross head {i+1}",
                    (x,POSTS_Y[0]-.07,z),(x,POSTS_Y[1]+.07,z),.071,.067,cedar)
        during(cross,ARBOR_START,1092)

    anchors=[]
    s.frame_set(978)
    for i,x,z,sw,measured in roof:
        obj=block(d,c,PREFIX+f"upper batten {i+1}",
                  (x,PURLIN_SPAN_Y[0],z-.037), (x,PURLIN_SPAN_Y[1],z-.037),
                  .037,sw,fresh,.007)
        during(obj,ARBOR_START,1092)
        for j,y in enumerate(POSTS_Y):
            # Each intermediate riser reaches lower timber and its batten.
            a=(x,y,lower(x)+.073)
            b=(x,y,z-.074)
            if b[2]-a[2]>.043:
                riser=block(d,c,PREFIX+f"raised bearing {i+1}.{j+1}",a,b,.058,.065,cedar)
                during(riser,ARBOR_START,1092)
        viable=sorted((float(p[2]-z), name, p.tolist()) for name,p in measured.items()
                       if .018<=p[2]-z<=.16)
        if viable:
            gap,name,pos=viable[0]
            p=Vector(pos)
            # Flat webbing saddle is kept below the measured bark surface.
            # Only the skin-side loop moves with the original shoulder; timber stays fixed.
            loops=[]
            for dy,dz in ((-.018,-.021),(0,-.044),(.018,-.021),(.018,-.004),(-.018,-.004)):
                loops.append(Vector((p.x,p.y+dy,p.z+dz)))
            arm=d.objects[name]
            pivot=arm.parent
            assert pivot is not None and pivot.name.endswith("support pivot")
            bind=pivot.matrix_world.inverted()
            saddle=cord(d,c,PREFIX+f"measured fibre seat {i+1}",loops,fiber,.006)
            saddle.parent=pivot
            saddle.matrix_parent_inverse=bind
            follow_visibility(saddle,arm)
            # Tether reaches the measured native saddle and nearest batten.
            y=min(PURLIN_SPAN_Y[1]-.012,max(PURLIN_SPAN_Y[0]+.012,p.y))
            rail=Vector((x,y,z-.006))
            tether=cord(d,c,PREFIX+f"batten tether {i+1}",[rail,rail.lerp(p,.5)+Vector((0,.008,-.018)),p+Vector((0,0,-.006))],fiber,.004)
            hook=tether.modifiers.new("Living shoulder moves only bark-side point","HOOK")
            hook.object=pivot
            hook.matrix_inverse=bind
            hook.vertex_indices_set([2])
            follow_visibility(tether,arm)
            anchors.append({"arm":name,"native_shoulder":pivot.name,
                            "site_m":list(p),"batten_gap_m":gap})

    # Sparse first-training timber; it is not shown next to the rooted cutting.
    # Its y/x seat is safely outside the f94–217 surveyed leader envelope.
    stake_x,stake_y=.208,.081
    stake=block(d,c,PREFIX+"first split stake",(stake_x,stake_y,-.13),
                (stake_x-.008,stake_y+.008,2.16),.026,.025,fresh,.005)
    during(stake,YOUNG_START,ARBOR_START-1)
    s.frame_set(155)
    dg=bpy.context.evaluated_depsgraph_get()
    stem=surface(d.objects["A · stem"],dg)
    for i,z in enumerate((.48,1.04,1.68)):
        ring = stem[np.abs(stem[:,2]-z)<=.060]
        assert len(ring)>4, (z,"missing live wooden ring")
        dist=np.linalg.norm(ring[:,:2]-np.array([stake_x,stake_y]),axis=1)
        near=Vector(ring[np.argmin(dist)])
        edge=Vector((stake_x-.025,stake_y,near.z))
        knot=cord(d,c,PREFIX+f"loose young loop {i+1}",
                  [edge+Vector((0,-.027,0)),near+Vector((0,-.012,-.013)),
                   near+Vector((0,.015,-.011)),edge+Vector((0,.029,-.009)),edge+Vector((0,-.027,0))],fiber,.004)
        during(knot,YOUNG_START,ARBOR_START-1)

    # Arbor-only mode is diagnostic. It cannot save a whole master without the bird.
    arbor_only=os.environ.get("FUJIDANA_ARBOR_ONLY_AUDIT")=="1"
    if arbor_only:
        assert not os.environ.get("FUJIDANA_SAVE")
        bird=None
    else:
        bird=run_path(str(Path(__file__).with_name("native-mejiro.py")))["build"](c)
    camera(d,c,PREFIX+"matched front",(-.25,-10.5,3.12),(-.79,.11,2.43),6.52)
    camera(d,c,PREFIX+"matched opposing",(-7.45,6.20,3.21),(-.79,.11,2.43),6.52)
    camera(d,c,PREFIX+"first cutting detail",(.79,-1.33,.57),(.05,0,.22),.68)
    s.frame_set(start)
    assert len(anchors)>=2, "no trustworthy mature seats"
    for n,(identity,parent,action) in original.items():
        ob=d.objects[n]
        check=(ob.as_pointer(),ob.parent.name if ob.parent else None,
               ob.animation_data.action.name if ob.animation_data and ob.animation_data.action else None)
        assert check==(identity,parent,action), n
    receipt={"input_sha256":PARENT,"original_objects_retained":len(original),
             "support_objects_added":len(c.objects),"survey_frames":FRAMES,
             "train_stake_frames":[YOUNG_START,ARBOR_START-1],"arbor_start":ARBOR_START,
             "mature_support_seats":anchors,
             "first_preview_scale_is_distinct":True,"original_r9":False,"bird_visit":bird}
    c["Fujidana measured native support receipt"]=json.dumps(receipt,sort_keys=True)
    print("FUJIDANA_AUTHOR_CANDIDATE "+json.dumps(receipt,sort_keys=True),flush=True)
    output=os.environ.get("FUJIDANA_SAVE")
    if output:
        path=Path(output).resolve()
        assert path.suffix==".blend" and not path.exists() and path!=Path(d.filepath).resolve()
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,copy=True)


if __name__=="__main__":
    make()
