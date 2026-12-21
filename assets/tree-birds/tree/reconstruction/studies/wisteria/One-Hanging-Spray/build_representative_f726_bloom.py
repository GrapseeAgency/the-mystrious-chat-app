"""One detached f726 bloom beauty/contact study. Exact authored geometry; interpretive editable shaders."""
import bpy, json, sys, math, hashlib, struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BIN="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
PAYLOAD="7af1ba1e0fc0c3223eb2bfe4045e5d0859314b395b158e946331249e7eff91fb"
ROOT="A · arm2.side2.shoot1"
AXIS=ROOT+"__n6__raceme__9"
LEAF=ROOT+"__n6__leaf__9"

def req(ok,why):
    if not ok:raise RuntimeError(why)

def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def fingerprint(v,f):
    h=hashlib.sha256()
    for p in v:h.update(struct.pack("<3f",*p))
    for q in f:h.update(struct.pack(f"<{len(q)+1}I",len(q),*q))
    return h.hexdigest()

def group(s,name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c

def tissue(mat):
    name=mat["name"]
    rgb=mat["original_linear_viewport_rgba"][:3]
    m=bpy.data.materials.new("Study | "+name)
    m.diffuse_color=(*rgb,1);m.use_nodes=True
    m["authored_original_face_slot_label"]=name
    m["authored_original_linear_palette"]=rgb
    m["display_material_note"]="Re-authored shader based on exact original palette and face partition, not original animated node data."
    n=m.node_tree.nodes;l=m.node_tree.links
    bs=n["Principled BSDF"];out=n["Material Output"]
    petal=name.startswith(("10 ·","11 ·","12 ·"));leaf=name.startswith(("06 ·","07 ·"))
    bs.inputs["Roughness"].default_value=.62 if petal else (.69 if leaf else .78)
    bs.inputs["Specular IOR Level"].default_value=.23 if petal else .20
    if petal:bs.inputs["Subsurface Weight"].default_value=.045
    elif leaf:bs.inputs["Subsurface Weight"].default_value=.025
    tex=n.new("ShaderNodeTexCoord");tex.location=(-820,110)
    noise=n.new("ShaderNodeTexNoise");noise.location=(-620,120)
    noise.inputs["Scale"].default_value=345 if petal else 98
    noise.inputs["Detail"].default_value=2.25
    l.new(tex.outputs["Object"],noise.inputs["Vector"])
    r=n.new("ShaderNodeValToRGB");r.location=(-430,190)
    r.color_ramp.elements[0].position=.13;r.color_ramp.elements[1].position=.88
    low=.87 if petal else .72;high=1.1 if petal else 1.24
    r.color_ramp.elements[0].color=(*[max(.001,v*low) for v in rgb],1)
    r.color_ramp.elements[1].color=(*[min(1,v*high) for v in rgb],1)
    l.new(noise.outputs["Fac"],r.inputs[0])
    l.new(r.outputs["Color"],bs.inputs["Base Color"])
    b=n.new("ShaderNodeBump");b.location=(-210,-190);b.inputs["Strength"].default_value=.24
    b.inputs["Distance"].default_value=.00011 if petal else .0005 if leaf else .0019
    l.new(noise.outputs["Fac"],b.inputs["Height"]);l.new(b.outputs["Normal"],bs.inputs["Normal"])
    if petal or leaf:
        tr=n.new("ShaderNodeBsdfTranslucent");mix=n.new("ShaderNodeMixShader")
        tr.location=(-10,-45);mix.location=(260,80);out.location=(490,80)
        l.new(r.outputs["Color"],tr.inputs["Color"]);l.new(b.outputs["Normal"],tr.inputs["Normal"])
        mix.inputs[0].default_value=.24 if petal else .15
        l.new(bs.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs["Surface"])
    return m

def mesh(c,o,mats):
    d=bpy.data.meshes.new(o["name"]);d.from_pydata(o["xyz"],[],o["faces"]);d.update()
    p=bpy.data.objects.new(o["name"],d);c.objects.link(p)
    verts=[list(v.co) for v in d.vertices];faces=[tuple(x.vertices) for x in d.polygons]
    req(fingerprint(verts,faces)==o["geometry_sha256"],"exact frozen geometry changed "+o["name"])
    slots=o["materials"]
    for r in slots:d.materials.append(mats[r["name"]])
    req(len(d.polygons)==len(o["face_slot"])==len(o["smooth"]),"face slot list mismatch")
    for poly,slot,sm in zip(d.polygons,o["face_slot"],o["smooth"]):
        req(0<=slot<len(slots),"discarded original optical face role")
        poly.material_index=slot;poly.use_smooth=sm
    p["original_geometry_sha256"]=o["geometry_sha256"];p["native_actor_role"]=o["role"]
    p["native_material_labels"]=json.dumps([m["name"] for m in slots],ensure_ascii=False)
    return p

def ray_bvh(obs):
    verts=[];faces=[];owners=[]
    for o in obs:
        d=o.data;off=len(verts)
        d.calc_loop_triangles();verts.extend(o.matrix_world@v.co for v in d.vertices)
        for tri in d.loop_triangles:
            faces.append(tuple(off+j for j in tri.vertices));owners.append(o.name)
    return BVHTree.FromPolygons(verts,faces,all_triangles=True),owners

def read_optics(s,cam,tree,role,poi):
    bpy.context.view_layer.update()
    q,who=tree;c=cam.matrix_world.translation;r,u,back=cam.matrix_world.to_3x3().col
    d=-back;h=.5*cam.data.ortho_scale;a=s.render.resolution_x/s.render.resolution_y
    counts={name:0 for name in ("florets","axis","wood","same_node_leaf","adjacent_same_shoot_leaf")}
    flower_counts={}
    for x in range(135):
        for y in range(175):
            origin=c+d*cam.data.clip_start+r*((2*(x+.5)/135-1)*h*a)+u*((2*(y+.5)/175-1)*h)
            hit,_,i,_=q.ray_cast(origin,d,cam.data.clip_end-cam.data.clip_start)
            if hit is None:continue
            name=who[i];family=role[name]
            counts[family]+=1
            if family=="florets":flower_counts[name]=flower_counts.get(name,0)+1
    screen={}
    for k,pts in poi.items():
        v=[(r.dot(t-c)/(2*h*a)+.5,u.dot(t-c)/(2*h)+.5) for t in pts]
        screen[k]=[min(x[0] for x in v),min(x[1] for x in v),max(x[0] for x in v),max(x[1] for x in v)]
    return counts,flower_counts,screen

def lighting(c,name,pos,target,power,span,color):
    l=bpy.data.lights.new(name,"AREA");l.shape="DISK";l.size=span;l.energy=power;l.color=color
    o=bpy.data.objects.new(name,l);c.objects.link(o);o.location=pos
    o.rotation_euler=(target-o.location).to_track_quat("-Z","Y").to_euler()

def backdrop(s):
    w=s.world or bpy.data.worlds.new("Clean warm foliage daylight")
    s.world=w;w.use_nodes=True
    n=w.node_tree.nodes;n.clear();links=w.node_tree.links
    out=n.new("ShaderNodeOutputWorld");out.location=(490,70)
    key=n.new("ShaderNodeBackground");key.location=(70,-100)
    key.inputs["Color"].default_value=(.61,.71,.88,1);key.inputs["Strength"].default_value=.34
    back=n.new("ShaderNodeBackground");back.location=(80,130);back.inputs["Strength"].default_value=.62
    coord=n.new("ShaderNodeTexCoord");coord.location=(-800,70)
    noise=n.new("ShaderNodeTexNoise");noise.location=(-570,110);noise.inputs["Scale"].default_value=5.6
    noise.inputs["Detail"].default_value=1.25
    links.new(coord.outputs["Normal"],noise.inputs["Vector"])
    ramp=n.new("ShaderNodeValToRGB");ramp.location=(-340,150)
    ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(.028,.034,.016,1)
    ramp.color_ramp.elements[1].position=.79;ramp.color_ramp.elements[1].color=(.14,.174,.075,1)
    links.new(noise.outputs["Fac"],ramp.inputs[0]);links.new(ramp.outputs["Color"],back.inputs["Color"])
    lp=n.new("ShaderNodeLightPath");lp.location=(40,370)
    mix=n.new("ShaderNodeMixShader");mix.location=(300,60)
    links.new(lp.outputs["Is Camera Ray"],mix.inputs[0]);links.new(key.outputs[0],mix.inputs[1]);links.new(back.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],out.inputs["Surface"])

def make(src,base):
    req(sha(src)==PAYLOAD,"wrong immutable f726 detached source")
    req(not bpy.data.filepath and bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==BIN,"use clean signed Blender only")
    req(base.is_dir() and not any(base.iterdir()),"new clean output required")
    doc=json.loads(src.read_bytes())
    req(doc["schema"]=="anuxeve.wisteria.R10.floret-watch-representative.v1" and doc["master_sha256"]==MASTER
        and doc["frame"]==726 and doc["actor"]==AXIS and doc["same_node_leaf_active"],"wrong native provenance")
    req(doc["axis_to_host_contact"]["actual_triangle_overlaps"]==44,"wrong exact native host contact")
    rows=doc["actors"];flowers=[r for r in rows if r["role"]=="native original floret"]
    req(len(rows)==25 and len(flowers)==20 and all(r["axis_attachment_geometry"]["actual_triangle_overlaps"]>0 for r in flowers),
        "incomplete exact spray and physical attachment context")
    s=bpy.context.scene
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for c in list(bpy.data.collections):bpy.data.collections.remove(c)
    s.name="Anuxeve | Wisteria | An original hanging spray"
    s["source_r10_master"]=MASTER;s["source_exact_detached_geometry"]=PAYLOAD;s["original_native_frame"]=726
    s["scope"]="One exact original evaluated R10 spray, branch and compound leaf context. New macro photography and material interpretation; no current app/seasonal animation."
    geo=group(s,"01 · Exact original attached R10 meshes | f726 frozen")
    rig=group(s,"02 · New botanical macro camera and soft daylight")
    materials={}
    for row in rows:
        for r in row["materials"]:
            if r["name"] not in materials:materials[r["name"]]=tissue(r)
    native={o["name"]:o for o in rows}
    for row in rows:mesh(geo,row,materials)
    roles={x.name:("florets" if x["native_actor_role"]=="native original floret" else "axis" if x.name==AXIS else
                   "same_node_leaf" if x.name==LEAF else "adjacent_same_shoot_leaf" if "compound leaf" in x["native_actor_role"]
                   else "wood") for x in geo.objects}
    stage=[]
    stages={"bloom":[],"same_node_leaf":[],"axis":[]}
    for o in flowers:stages["bloom"].extend(Vector(v) for v in o["xyz"])
    stages["axis"]=[Vector(v) for v in native[AXIS]["xyz"]]
    stages["same_node_leaf"]=[Vector(v) for v in native[LEAF]["xyz"]]
    q=stages["bloom"];mid=Vector(tuple(.5*(min(v[i] for v in q)+max(v[i] for v in q)) for i in range(3)))
    # Stable artistic preview cameras. This is a new view of unchanged projected geometry.
    s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=48;s.cycles.use_denoising=False
    s.cycles.seed=726;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=2
    s.render.resolution_x=620;s.render.resolution_y=820;s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
    s.render.threads_mode="FIXED";s.render.threads=2
    s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=.35
    cD=bpy.data.cameras.new("Fixed portrait botanical cut • f726");cam=bpy.data.objects.new(cD.name,cD)
    rig.objects.link(cam);s.camera=cam;cD.type="ORTHO";cD.clip_start=.035;cD.clip_end=12
    bpy.context.view_layer.update();tv=ray_bvh(geo.objects)
    candidate=None
    for height in (.528,.550,.575,.6):
        cD.ortho_scale=height
        for i,offset in enumerate([(-.65,-1.25,.11),(-1.1,-.65,.14),(-1.25,.65,.09),(-.63,1.12,.12),
                                  (.53,-1.22,.16),(.98,-.70,.15),(1.14,.55,.11),(.57,1.21,.12)]):
            target=mid+Vector((-.015,-.023,.035))
            cam.location=target+Vector(offset)
            cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
            count,separate,screen=read_optics(s,cam,tv,roles,stages)
            crop=screen["bloom"];axis=screen["axis"]
            visible=sum(n>=5 for n in separate.values())
            pass_=min(crop[0],crop[1],1-crop[2],1-crop[3])>=.055 and min(axis[0],axis[1],1-axis[2],1-axis[3])>=.032
            pass_=pass_ and count["florets"]>=510 and count["same_node_leaf"]>=320 and count["wood"]>=130 and visible>=18
            stage.append((height,i,count,visible,[round(v,4) for v in crop],pass_))
            if not pass_:continue
            score=(visible,min(count["florets"],750)+min(count["same_node_leaf"],1000)*.6,
                   min(crop[0],crop[1],1-crop[2],1-crop[3]))
            if candidate is None or score>candidate[0]:
                candidate=(score,height,i,cam.location.copy(),cam.rotation_euler.copy(),count,separate,screen)
    print("REPRESENTATIVE_BLOOM_NATIVE_OPTICS",json.dumps(stage,ensure_ascii=False),flush=True)
    req(candidate is not None,"no optical basis for recognizable actual attached spray plus same-node leaf")
    _,cD.ortho_scale,index,cam.location,cam.rotation_euler,counts,flowers_visible,screen=candidate
    backdrop(s)
    r,u,_=cam.rotation_euler.to_matrix().col
    lightpos=mid-r*.66+u*.89+Vector((-.2,-.45,.15))
    lighting(rig,"Large warm skylight",lightpos,mid,53,.95,(1,.92,.83))
    lighting(rig,"Pale cool edge from behind",mid+r*.55+u*.43+Vector((.43,.43,.15)),mid,36,.72,(.84,.91,1))
    lighting(rig,"Very soft reflected daylight",mid-u*.35+Vector((0,-.45,0)),mid,11,.69,(1,.95,.88))
    # Focus treatment stays on the whole hanging cluster rather than fading out original attachment.
    cD.dof.use_dof=False
    fname="Wisteria-R20-One-Original-Hanging-Spray"
    blend=base/(fname+".blend");png=base/(fname+".png")
    s.render.filepath="//"+fname+".png"
    bpy.context.preferences.filepaths.save_version=0
    req(bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True,copy=True)=={"FINISHED"},"study save failed")
    s.render.filepath=str(png)
    req(bpy.ops.render.render(write_still=True)=={"FINISHED"} and png.stat().st_size>40000,"new macro render unavailable")
    req(bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)=={"FINISHED"},"saved representative study cannot reopen")
    restored=bpy.context.scene
    req(not bpy.data.libraries and all(i.source!="FILE" or i.packed_file for i in bpy.data.images),"unexpected external texture or linked asset")
    for name,a in native.items():
        o=restored.objects[name];d=o.data
        req(fingerprint([list(p.co) for p in d.vertices],[tuple(p.vertices) for p in d.polygons])==a["geometry_sha256"] and
            [p.material_index for p in d.polygons]==a["face_slot"],"saved scientific witness changed: "+name)
    report={"original_master_sha256":MASTER,"detached_original_f726_sha256":PAYLOAD,"frame":726,
            "native_same_node_leaf":LEAF,"native_wood":ROOT,"original_live_florets":20,
            "axis_host_bvh_overlaps":44,"all_original_floret_axis_bvh_overlaps":sum(x["axis_attachment_geometry"]["actual_triangle_overlaps"] for x in flowers),
            "physical_axis_length_m":doc["native_raxis_len_m"],"new_lens":index,"screen_geometry_fit":screen,
            "original_actors_reopened_exact":len(native),"new_display_shaders_from_original_palette_and_face_roles":True,
            "not_animation_app_or_an_earlier_pose":True,"exact_first_hit_counts":counts,"by_floret_first_hits":flowers_visible,
            "files":{p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in (blend,png)}}
    (base/"representative-bloom-viz.generated.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("WISTERIA_BLOOM_STUDY_F726",counts,screen,flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    req(len(args)==2,"pass exact f726 original geometry and fresh output directory")
    make(Path(args[0]),Path(args[1]))
