"""Create one detachable Wisteria nursery soil study from exact frozen native f217 geometry."""
import bpy
import hashlib
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from extract_nursery_f217 import (MASTER, BIN, SCENE, FRAME, STEM, STAKE, ROOTS, TIES, sha, need, geometry_hash)

def collection(scene, name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

def mesh(c,name,vertices,faces):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    ob = bpy.data.objects.new(name,data)
    c.objects.link(ob)
    return ob

def surface(name, low, high, scale, fine_scale, detail, roughness=.76, vector=(1,1,1), c0=.28, c1=.73):
    material=bpy.data.materials.new(name)
    material.diffuse_color=(*low,1)
    material.use_nodes=True
    nt=material.node_tree
    ns=nt.nodes; ls=nt.links
    bs=ns.get("Principled BSDF")
    bs.inputs["Roughness"].default_value=roughness
    bs.inputs["Specular IOR Level"].default_value=.22
    coord=ns.new("ShaderNodeTexCoord");coord.location=(-920,100)
    vec=ns.new("ShaderNodeVectorMath");vec.operation="MULTIPLY";vec.inputs[1].default_value=vector;vec.location=(-740,100)
    ls.new(coord.outputs["Object"],vec.inputs[0])
    n=ns.new("ShaderNodeTexNoise");n.location=(-530,110);n.inputs["Scale"].default_value=scale
    n.inputs["Detail"].default_value=3.6;n.inputs["Roughness"].default_value=.72
    ls.new(vec.outputs["Vector"],n.inputs["Vector"])
    palette=ns.new("ShaderNodeValToRGB");palette.location=(-300,200)
    palette.color_ramp.elements[0].position=c0
    palette.color_ramp.elements[0].color=(*low,1)
    palette.color_ramp.elements[1].position=c1
    palette.color_ramp.elements[1].color=(*high,1)
    ls.new(n.outputs["Fac"],palette.inputs["Fac"])
    ls.new(palette.outputs["Color"],bs.inputs["Base Color"])
    grain=ns.new("ShaderNodeTexNoise");grain.location=(-530,-180)
    grain.inputs["Scale"].default_value=fine_scale; grain.inputs["Detail"].default_value=2.2
    ls.new(vec.outputs["Vector"],grain.inputs["Vector"])
    bump=ns.new("ShaderNodeBump");bump.location=(-180,-160)
    bump.inputs["Distance"].default_value=detail;bump.inputs["Strength"].default_value=.32
    ls.new(grain.outputs["Fac"],bump.inputs["Height"])
    ls.new(bump.outputs["Normal"],bs.inputs["Normal"])
    return material

def h(x,y):
    return (-.001 + .007*math.sin(x*9.4+y*6.7)*math.cos(y*9.1-x*3.4)
            +.0041*math.sin(18.7*x + 12.9*y+.76)
            +.0023*math.sin(x*55.4-y*31.9+.23)*math.sin(y*32.7+x*27.1+1.3))

def midpoint(points):
    need(bool(points), 'no vertices in exact placement window')
    return [sorted(p[i] for p in points)[len(points)//2] for i in range(3)]

def softlight(c, name, loc, target, power, size, color):
    data=bpy.data.lights.new(name,"AREA");data.energy=power;data.shape="DISK";data.size=size;data.color=color
    ob=bpy.data.objects.new(name,data);c.objects.link(ob);ob.location=loc
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()

def project_grid(s, cam, role_set):
    """Real scene first-hit count; not an image sampler or shade guarantee."""
    dg=bpy.context.evaluated_depsgraph_get()
    c=cam.matrix_world.translation
    r, u, minus_d = cam.matrix_world.to_3x3().col
    d=-minus_d
    aspect=s.render.resolution_x/s.render.resolution_y
    half=.5*cam.data.ortho_scale
    witness={name:0 for name in role_set}
    for i in range(120):
        for j in range(140):
            origin=c+r*((2*(i+.5)/120-1)*half*aspect)+u*((2*(j+.5)/140-1)*half)
            ok,_,_,_,ob,_=s.ray_cast(dg,origin,d,distance=30)
            if ok and ob.original.name in witness:
                witness[ob.original.name]+=1
    return witness

def support_contact(ob, soil_tree):
    """Classify both edge endpoints against the actual triangulated terrain, then verify crossings."""
    pts=[v.co.copy() for v in ob.data.vertices]
    def z(p):
        hit,_,_,_=soil_tree.ray_cast(Vector((p.x,p.y,3)),Vector((0,0,-1)),6.0)
        return None if hit is None else p.z-hit.z
    heights=[z(p) for p in pts]
    valid=[v for v in heights if v is not None]
    need(valid, f"terrain misses {ob.name}")
    hits=0
    for e in ob.data.edges:
        i,j=e.vertices;a,b=heights[i],heights[j]
        if a is not None and b is not None and a*b < 0:
            v=pts[j]-pts[i]
            hit,_,_,dist=soil_tree.ray_cast(pts[i],v.normalized(),v.length+.000001)
            if hit is not None and dist<=v.length+.000001:
                hits+=1
    return {"below":sum(a<0 for a in valid),"above":sum(a>0 for a in valid),
            "signed_min_max_mm":[round(min(valid)*1000,4),round(max(valid)*1000,4)],
            "confirmed_mesh_edges_crossing_surface":hits}

def render_materials():
    return {
        "stem":surface("Interpretive bark · young gray olive, longitudinal",(.064,.046,.024),(.22,.18,.103),15,100,.0038,
                       roughness=.73, vector=(1,1,.15)),
        "root":surface("Interpretive root coat · reddish earthy brown",(.046,.029,.017),(.164,.114,.064),17,115,.004,
                       roughness=.82,vector=(1,.78,.77)),
        "stake":surface("Interpretive split cedar · weathered vertical grain",(.09,.058,.031),(.38,.275,.146),18,115,.004,
                        roughness=.79,vector=(1,1,.08)),
        "tie":surface("Interpretive loose plant fiber · unbleached",(.25,.136,.056),(.55,.35,.147),26,180,.0011,
                      roughness=.89),
        "soil":surface("New loam · moist umber to lighter aggregate",(.024,.014,.008),(.133,.087,.049),7.5,105,.013,.86,
                       c0=.17,c1=.80),
        "grit":surface("New weathered aggregate · dark and unsorted",(.038,.024,.012),(.195,.144,.095),48,150,.004,.88,
                       c0=.23,c1=.74),
    }

def make(input_path, expected, base):
    need(input_path.is_file() and input_path.stat().st_size <= 20000000 and sha(input_path)==expected,"extraction bytes changed")
    need(bpy.app.version==(4,3,2) and sha(Path(bpy.app.binary_path))==BIN and not bpy.data.filepath,
         "build in a clean authenticated Blender factory session")
    need(base.is_dir() and not any(base.iterdir()), "use an empty output directory")
    data=json.loads(input_path.read_bytes())
    need(data["schema"]=="anuxeve.wisteria-nursery.native-f217.v1" and
         data["origin"]=={"master_sha256":MASTER,"scene":SCENE,"frame":FRAME}, "wrong native frame")
    need(len(data["actors"])==8-len(data["absent_native_roots"]), "bad actor manifest")
    need(set(data["absent_native_roots"]) <= set(ROOTS), "bad absent root manifest")
    demand={STEM,STAKE,*TIES,*ROOTS}-set(data["absent_native_roots"])
    need({o["name"] for o in data["actors"]} == demand,"actor scope changed")
    s=bpy.context.scene
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    for c in list(bpy.data.collections):bpy.data.collections.remove(c)
    s.name="Anuxeve | Wisteria | Nursery Collar Study"
    s["provenance"]="Detached frozen native f217 nursery actors. New authored loam, material interpretation, camera and lighting. Not original media or full plant."
    s["source_frame"]=FRAME;s["source_master_sha256"]=MASTER;s["extracted_payload_sha256"]=expected
    native=collection(s,"01 · Frozen native geometry f217 (lookdev materials)")
    ground=collection(s,"02 · New editable loam and mineral crumbs")
    rig=collection(s,"03 · Detail camera and soft natural lighting")
    m=render_materials()
    audits={}
    for o in data["actors"]:
        name=o["name"]
        need(geometry_hash(o["xyz"],o["faces"])==o["geometry_sha256"],"source geometry fingerprint changed")
        ob=mesh(native,name,o["xyz"],o["faces"])
        new_hash=geometry_hash([list(v.co) for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons])
        need(new_hash==o["geometry_sha256"],"mesh readback differs from authenticated extraction")
        role="stem" if name==STEM else "stake" if name==STAKE else "tie" if name in TIES else "root"
        ob.data.materials.append(m[role])
        need(len(o["smooth"])==len(ob.data.polygons),"source smoothing mismatch")
        for f,v in zip(ob.data.polygons,o["smooth"]):f.use_smooth=v
        ob["source_geometry_sha256"]=new_hash;ob["source_data"]=o["source_data"]
        ob["source_material_names_only"]=json.dumps(o["native_materials"],ensure_ascii=False)
        ob["pinned_native_frame"]=FRAME
        audits[name]={"geometry_sha256":new_hash,"vertices":len(ob.data.vertices),"faces":len(ob.data.polygons),"role":role}
    collar=midpoint([v.co for v in s.objects[STEM].data.vertices if -.055<v.co.z<.08])
    foot=midpoint([v.co for v in s.objects[STAKE].data.vertices if abs(v.co.z)<.22] or
                  [v.co for v in s.objects[STAKE].data.vertices if v.co.z<.7])
    x0,y0=(collar[0]+foot[0])*.5,(collar[1]+foot[1])*.5
    n=122
    g=[]
    for j in range(n+1):
        for i in range(n+1):
            x=(2*i/n-1)*2.40;y=(2*j/n-1)*2.40
            g.append((x0+x,y0+y,h(x,y)))
    f=[]
    for j in range(n):
        for i in range(n):
            a=j*(n+1)+i;b=a+1;c=a+n+1;d=c+1
            f.extend(((a,b,d),(a,d,c)) if (i+j)%2 else ((a,b,c),(b,d,c)))
    surface_ob=mesh(ground,"New authored loam • nursery grade",g,f)
    surface_ob.data.materials.append(m["soil"])
    for poly in surface_ob.data.polygons:poly.use_smooth=True
    terrain=BVHTree.FromPolygons([v.co for v in surface_ob.data.vertices],f,all_triangles=True)
    joins={name:support_contact(s.objects[name],terrain) for name in (STEM,STAKE,*ROOTS) if name in demand}
    for name in (STEM,STAKE):
        need(joins[name]["confirmed_mesh_edges_crossing_surface"]>=4,f"unsupported grade against {name}: {joins}")
    need(any(joins[n]["confirmed_mesh_edges_crossing_surface"]>=2 for n in joins if n in ROOTS),
         f"no verified root meets authored loam: {joins}")
    # Hand-sized area near the grower’s foot; a deterministic sparse scattering of tiny stones and clods.
    rng=random.Random(57350217)
    vv=[];ff=[]
    for j in range(320):
        x=rng.uniform(-.72,.72);y=rng.uniform(-.7,.5)
        px=x+x0;py=y+y0
        if math.hypot(px-collar[0],py-collar[1])<.055 or math.hypot(px-foot[0],py-foot[1])<.040:
            continue
        loc,_,_,_=terrain.ray_cast(Vector((px,py,3)),Vector((0,0,-1)),6.0)
        if loc is None:continue
        z=loc.z;rad=.002+rng.random()**3*.021;ang=rng.uniform(0,2*math.pi)
        start=len(vv)
        vv += [(px,py,z-rad*.26),(px+rad*.14,py-rad*.19,z+(rad*.34+rng.random()*rad*.26))]
        for i in range(6):
            th=ang+(i+rng.uniform(-.14,.14))*math.pi/3
            a=rad*rng.uniform(.66,1.17)
            vv.append((px+a*math.cos(th),py+a*math.sin(th)*.81,z+rng.uniform(-.13,.11)*rad))
        for i in range(6):
            k=start+2+i;l=start+2+(i+1)%6
            ff.extend(((start+1,k,l),(start,l,k)))
    stones=mesh(ground,"New sparse mineral crumbs • irregular scale",vv,ff)
    stones.data.materials.append(m["grit"])
    for p in stones.data.polygons:p.use_smooth=True
    # Close single portrait showing the contact and lowest surviving native tie, not the whole juvenile vine.
    tie0=midpoint([v.co for v in s.objects[TIES[0]].data.vertices])
    target=Vector((x0-.024,y0,max(.27,tie0[2]*.69)))
    camera_data=bpy.data.cameras.new("Nursery detail • independently framed")
    camera=bpy.data.objects.new(camera_data.name,camera_data);rig.objects.link(camera)
    camera.location=target+Vector((.45,-2.5,.98))
    camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
    camera_data.type="ORTHO";camera_data.ortho_scale=.78
    camera_data.clip_start=.05;camera_data.clip_end=35
    s.camera=camera
    w=s.world or bpy.data.worlds.new("Cloud-bright natural exterior")
    s.world=w;w.use_nodes=True
    w.node_tree.nodes["Background"].inputs["Color"].default_value=(.63,.74,.87,1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value=.35
    softlight(rig,"Diffuse afternoon sun",target+Vector((-2.8,1.1,3.1)),target,230,3.2,(1,.86,.7))
    softlight(rig,"Sky opening",target+Vector((-.8,-2.7,2.2)),target,88,2.8,(.77,.86,1))
    softlight(rig,"Quiet side bounce",target+Vector((1.25,.6,1.2)),target,27,1.7,(1,.91,.76))
    s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=36;s.cycles.use_denoising=False
    s.cycles.max_bounces=4;s.cycles.seed=573;s.render.threads_mode="FIXED";s.render.threads=2
    s.render.resolution_x=560;s.render.resolution_y=680;s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
    s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast"
    s.view_settings.exposure=.18
    # Resolution, scale and exact dirt/contact witnesses must be fixed before producing artist media.
    bpy.context.view_layer.update()
    counts=project_grid(s,camera,{STEM,STAKE,TIES[0],*ROOTS,surface_ob.name,stones.name})
    need(counts[STEM]>=95 and counts[STAKE]>=120 and counts[TIES[0]]>=3 and counts[surface_ob.name]>=1500,
         f"detached detail fails readable foreground: {counts}")
    for n in (STEM,STAKE,TIES[0]):
        ob=s.objects[n]
        for v in ([Vector((*collar[:2],.06))] if n==STEM else [Vector(tie0)] if n==TIES[0] else [Vector((*foot[:2],.06))]):
            p=world_to_camera_view(s,camera,v)
            need(.06<p.x<.94 and .06<p.y<.94 and p.z>.05,f"cropped detail witness: {n} {p}")
    blend=base/"Wisteria-R20-Nursery-Collar-Study.blend"
    image=base/"Wisteria-R20-Nursery-Collar-Study.png"
    s.render.filepath="//Wisteria-R20-Nursery-Collar-Study.png"
    bpy.context.preferences.filepaths.save_version=0
    need(bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True,copy=True)=={"FINISHED"},"could not save editable study")
    s.render.filepath=str(image)
    need(bpy.ops.render.render(write_still=True)=={"FINISHED"} and image.stat().st_size>20000,"render unavailable")
    need(bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)=={"FINISHED"},"saved study cannot reopen")
    restored=bpy.context.scene
    need(restored["source_master_sha256"]==MASTER and restored["source_frame"]==FRAME and not bpy.data.libraries,
         "reopened study has unexpected provenance or external libraries")
    need(all(im.source!="FILE" or im.packed_file is not None for im in bpy.data.images),"unexpected external texture")
    for name, audit in audits.items():
        obj=restored.objects[name]
        need(obj["source_geometry_sha256"]==audit["geometry_sha256"] and
             geometry_hash([list(v.co) for v in obj.data.vertices],[list(p.vertices) for p in obj.data.polygons])==audit["geometry_sha256"],
             f"saved study native geometry readback failed: {name}")
    need(restored.objects.get("New authored loam • nursery grade") is not None,"saved study lost editable ground")
    report={"source_master_sha256":MASTER,"native_frame":FRAME,"exact_native_extraction_sha256":expected,
            "no_master_or_app_write":True,"native_geometry_only_materials_reinterpreted":True,
            "geometry_native_in_study":audits,"new_soil_crossings":joins,
            "single_detached_detail_first_hit_counts":counts,"native_original_bound_camera":data["native_scene_camera"],
            "study_camera_is_new":True,"saved_file_reopen_geometry_match":True,"denoise":False,"cycles_cpu_samples":36,"dimensions":[560,680],"files":{p.name:{"sha256":sha(p),"bytes":p.stat().st_size} for p in [blend,image]}}
    (base/"nursery-contact.generated.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("DETACHED_NURSERY_CONTACT",json.dumps(joins,ensure_ascii=False),counts,flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    need(len(args)==3,"pass extraction file, exact extraction SHA256, and a new output directory")
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    make(Path(args[0]),args[1],Path(args[2]))
