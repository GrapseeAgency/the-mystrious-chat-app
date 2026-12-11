"""Make an editable, fixed-camera Blender snapshot from an exact horizon pose.

This is an offline art adapter, not an age-calibrated botanical model or load
test. It never joins a bird, writes the original stage, or invents leaf cohorts.
"""
import hashlib
import json
import math
from pathlib import Path
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector


def world(v):
    return Vector((v[0], -v[2], v[1]))


def rotation(q):
    return Quaternion((q[3], q[0], -q[2], q[1])).normalized()


def rng(key):
    return random.Random(int(hashlib.sha256(key.encode()).hexdigest()[:16], 16))


up = Vector((0.0, 0.0, 1.0))
SIDES = 16


def axes(normal, forward):
    z = normal.normalized()
    y = forward - forward.dot(z) * z
    if y.length < 1e-8:
        reference = Vector((0.0, 1.0, 0.0))
        y = reference - reference.dot(z) * z
    y.normalize()
    return Matrix((y.cross(z).normalized(), y, z)).transposed()


def mesh_object(collection, name, vertices, polygons, materials):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], polygons)
    mesh.update()
    for material in materials:
        mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def unique_material(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = .67
    return m


def add_skin(collection, record, bark, meshes):
    key, base, length = record["id"], world(record["baseM"]), record["lengthM"]
    if length <= 1.e-9:
        return
    q = rotation(record["rotationXYZW"])
    axis = world(record["axis"])
    rings = [(r["along"],r["radiusM"]) for r in record["rings"]]
    assert rings[0][0] == 0 and rings[-1][0] == 1
    assert min(r for _, r in rings) >= 0
    points = []
    for at, radius in rings:
        center = base + axis * (length * at)
        use_parent_join = (at == 0 and record["along"] == 1 and record.get("parentId") in meshes)
        if use_parent_join:
            points.extend(p - base for p in meshes[record["parentId"]]["end"])
            continue
        for i in range(SIDES):
            theta = i * math.tau / SIDES
            points.append(center - base + q @ Vector((math.cos(theta)*radius, math.sin(theta)*radius, 0.0)))
    faces = []
    for i in range(len(rings)-1):
        for j in range(SIDES):
            a, b = i*SIDES, (i+1)*SIDES
            k = (j+1) % SIDES
            faces.append((a+j,a+k,b+k,b+j))
    faces += [tuple(reversed(range(SIDES))), tuple(range(len(points)-SIDES,len(points)))]
    obj = mesh_object(collection, f"Wood {key}", points, faces, [bark])
    obj.location = base
    obj["source_organ_id"] = key
    obj["source_parent_id"] = record.get("parentId") or ""
    obj["kind"] = "source-wood"
    obj["attachment_along"] = record["along"]
    obj["collar_radius_m"] = rings[0][1]
    obj.color[0] = max(0,min(.55,(rings[0][1]-.001)*53))
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    meshes[key] = {"end":[p+base for p in points[-SIDES:]], "quat":q}


LEAF_MESH_CACHE={}
def add_leaf(collection, record, materials, templates, source_wood):
    q = record["displayAreaQ"]
    if q <= 1e-6:
        return None
    key = record["id"]
    randomizer = rng(record.get("originLeafID",key))
    variant=randomizer.randrange(len(templates))
    A, F, kinds, _, shapes, _ = templates[variant]
    area = min(1.0, math.sqrt(q/64.0))
    cachekey=(variant,float(q),float(record["curlQ"]))
    shared=cachekey in LEAF_MESH_CACHE
    if shared:
        data=LEAF_MESH_CACHE[cachekey]
    else:
        data=bpy.data.meshes.new(f"Editable prototype {variant} area{q}")
        data.from_pydata(A.tolist(),[],F)
        for mat in materials:data.materials.append(mat)
        data.polygons.foreach_set("material_index",kinds)
        data.polygons.foreach_set("use_smooth",np.ones(len(kinds),dtype=bool))
        LEAF_MESH_CACHE[cachekey]=data
    o=bpy.data.objects.new(f"Leaf {key}",data)
    collection.objects.link(o)
    normal=world(record["basis"]["radial"]).normalized()
    center=world(record["centerlineM"])
    model_surface=world(record["baseM"])
    radius=(model_surface-center).length
    # Bring the analytic circular surface onto the matching 16-sided mesh ring.
    qsurface=source_wood["quat"].inverted() @ normal
    angle=math.atan2(qsurface.y,qsurface.x) % (math.tau/SIDES)
    fraction=math.cos(math.pi/SIDES)/math.cos(angle-math.pi/SIDES)
    anchor=center+normal*(radius*fraction*.993)
    flat=normal.copy();flat.z=0
    if flat.length<1e-6:
        flat=Vector((1,0,0))
    forward=(flat.normalized()+up*randomizer.uniform(-.06,.27)).normalized()
    shape=axes(up,forward)
    shape=shape @ Quaternion(Vector((0,1,0)),randomizer.uniform(-.26,.26)).to_matrix()
    o.rotation_mode="QUATERNION"
    o.rotation_quaternion=shape.to_quaternion()
    o.location=anchor
    chord=randomizer.uniform(.038,.066)*area
    o.scale=(chord,)*3
    pigment=record["pigmentQ"]
    curl=record["curlQ"]
    o.color=(min(1.0,pigment/100),1-area,max(0.0,min(1.0,(curl-.30*pigment)/195)),1)
    if not shared:
        o.shape_key_add(name="Basis")
        labels=("Membrane unfolds","Seasonal curl","Midrib flex","Blade edge")
        for i, coordinates in enumerate(shapes):
            keyblock=o.shape_key_add(name=labels[i],from_mix=False)
            keyblock.data.foreach_set("co",coordinates.astype("f").ravel())
            if i==0: keyblock.value=min(.92,(1-area)*.92)
            if i==1: keyblock.value=max(0,min(1.0,curl/100))
    o["source_organ_id"]=key
    o["source_parent_id"]=record["parentId"]
    o["source_node_id"]=record["nodeId"]
    o["source_socket_side"]=record["side"]
    o["source_pose_station"]=record["nodeId"]+"/"+str(record["side"])
    o["source_appearance_seed"]=record.get("originLeafID",key)
    o["source_area_q"]=q
    o["kind"]="source-leaf"
    return o


def small_surface(collection, record, mat, surface_kind, points):
    normal=world(record.get("radial") or (record.get("basis") or {}).get("radial") or record["axis"])
    if normal.length<1.e-8:
        return
    normal.normalize()
    o=mesh_object(collection,f"{surface_kind} {record['id']}",points,
                  [(0,1,2,3),(0,4,1),(1,4,2),(2,4,3),(3,4,0)],[mat])
    o.rotation_mode="QUATERNION"
    o.rotation_quaternion=axes(normal,up).to_quaternion()
    o.location=world(record["baseM"])
    o["source_organ_id"]=record["id"]
    o["source_parent_id"]=record["parentId"]
    o["kind"]=surface_kind


def configure_scene(scene):
    old=bpy.data.collections.get("Art-only full crown geometry")
    if old:
        for obj in list(old.all_objects):
            bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.collections.remove(old)
    for key in list(scene.keys()):
        del scene[key]
    scene.use_nodes=False
    for layer in scene.view_layers:
        layer.use=layer==scene.view_layers[0]
    cam=scene.camera
    cam.location=(4.55,-15.4,6.5)
    look=Vector((.18,0,1.82))
    cam.rotation_euler=(look-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=6.4
    cam.data.type="ORTHO"
    cam.data.dof.use_dof=False
    scene.render.resolution_x=900
    scene.render.resolution_y=760
    scene.render.resolution_percentage=100
    scene.render.engine="CYCLES"
    scene.cycles.samples=16
    scene.cycles.use_denoising=False
    scene.cycles.use_animated_seed=False
    scene.cycles.seed=733
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    return scene


def author(doc, source_mesh_module, target, render):
    sys.path.insert(0,str(source_mesh_module))
    from geometry_tools import leafProto
    scene=configure_scene(bpy.context.scene)
    scene["study_scope"]="Synthetic same-lineage snapshot; no maturity, clearance, load, native profile, or animal-contact claim."
    scene["source_day"]=doc["day"]
    scene["source_sha256"]=doc.get("sourceArchiveSHA256","")
    b=next(m for m in bpy.data.materials if m.name.startswith("Cortex"))
    mats=[next(m for m in bpy.data.materials if m.name.startswith(p))
          for p in ("Lamina","Petiole","Fine palmate veins")]
    bud=unique_material("Natural bud | enclosed copper scales",(.22,.077,.038))
    scar=unique_material("Leaf scar | corky ochre",(.21,.13,.068))
    def col(label):
        c=bpy.data.collections.new(label);scene.collection.children.link(c);return c
    wood_col,leaf_col,bud_col,scar_col=(col(s) for s in ("Source woody axes","Editable leaf organs","Recorded compact buds","Permanent leaf scars"))
    mapped={}
    for record in doc["wood"]:
        add_skin(wood_col,record,b,mapped)
    for record in doc["leaves"]:
        parent=mapped.get(record["parentId"])
        if record["displayAreaQ"]>1e-6:
            assert parent is not None,(record["id"],record["parentId"])
            add_leaf(leaf_col,record,mats,leafProto,parent)
    for record in doc["buds"]:
        if record.get("visible",True) and not record["woodRegistered"] and record["parentId"] in mapped:
            small_surface(bud_col,record,bud,"source-bud",
                          [(-.00055,-.001,0),(.00055,-.001,0),(.00055,.001,0),(-.00055,.001,0),(0,0,.0018)])
    for record in doc["scars"]:
        if record["parentId"] in mapped:
            small_surface(scar_col,record,scar,"source-scar",
                          [(-.00035,-.00019,-.00003),(.00035,-.00019,-.00003),(.00035,.00019,-.00003),(-.00035,.00019,-.00003),(0,0,.000035)])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    print(json.dumps({"day":doc["day"],"wood":len(wood_col.objects),"leaves":len(leaf_col.objects),
                      "buds":len(bud_col.objects),"scars":len(scar_col.objects),"quality":"unchecked art candidate"}))
    if render:
        scene.render.filepath=str(render)
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    if len(args) not in (3,4):
        raise SystemExit("Use after --: pose.json tree-source-dir output.blend [preview.png]")
    pose, prototypes, output, *render = map(Path,args)
    assert output.suffix==".blend" and str(output.resolve())!=bpy.data.filepath
    author(json.loads(pose.read_text()),prototypes.resolve(),output.resolve(),render[0].resolve() if render else None)
