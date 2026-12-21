"""One natural-light macro of exact selected mature f978 retained Wisteria pod context."""
from pathlib import Path
import bpy, sys,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pod_f978_shared import *

def col(scene,name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c

def tissue(raw):
    name=raw["name"]
    m=bpy.data.materials.new("f978 light study | "+name);m.use_nodes=True
    m["source_native_slot_id"]=name
    m["scope"]="New detached portrait surface. Native slot identity and available attributes retained; not source node graph parity."
    base=list(raw["original_linear_display_palette_not_final_color"][:3])
    velvet=name in ("Grain · Outer velvet","Grain · Short pile")
    grain=velvet or name in ("Grain · Papery lining","Grain · Dry rim")
    seed=name in ("Grain · Polished testa","Grain · Hilum")
    if name=="Grain · Outer velvet":base=[.22,.103,.043]
    elif name=="Grain · Short pile":base=[.388,.212,.076]
    elif name=="Grain · Papery lining":base=[.49,.343,.19]
    elif name=="Grain · Dry rim":base=[.12,.046,.014]
    m.diffuse_color=(*base,1)
    nd=m.node_tree.nodes;l=m.node_tree.links
    b=nd["Principled BSDF"];b.inputs["Roughness"].default_value=.38 if seed else .76 if grain else .73
    b.inputs["Specular IOR Level"].default_value=.27 if seed else .21
    if velvet:
        b.inputs["Sheen Weight"].default_value=.17;b.inputs["Sheen Roughness"].default_value=.56
    n=nd.new("ShaderNodeTexNoise");n.location=(-600,140)
    n.inputs["Scale"].default_value=400 if grain else 160
    n.inputs["Detail"].default_value=2.5;n.inputs["Roughness"].default_value=.67
    if grain:
        rest=nd.new("ShaderNodeAttribute");rest.attribute_name="Grain · rest";rest.location=(-875,165)
        l.new(rest.outputs["Vector"],n.inputs["Vector"])
        state=nd.new("ShaderNodeAttribute");state.attribute_name="Grain · season";state.location=(-875,-120)
        times=nd.new("ShaderNodeMath");times.operation="MULTIPLY";times.inputs[1].default_value=.15;times.location=(-590,-70)
        plus=nd.new("ShaderNodeMath");plus.operation="ADD";plus.location=(-400,110)
        l.new(state.outputs["Fac"],times.inputs[0]);l.new(times.outputs[0],plus.inputs[0]);l.new(n.outputs["Fac"],plus.inputs[1])
        factor=plus.outputs[0]
    else:
        tex=nd.new("ShaderNodeTexCoord");tex.location=(-875,100)
        direction=nd.new("ShaderNodeVectorMath");direction.operation="MULTIPLY";direction.location=(-735,50)
        direction.inputs[1].default_value=(1,1,1) if seed else (1,.24,.27)
        l.new(tex.outputs["Object"],direction.inputs[0]);l.new(direction.outputs[0],n.inputs["Vector"]);factor=n.outputs["Fac"]
    ramp=nd.new("ShaderNodeValToRGB");ramp.location=(-245,155)
    ramp.color_ramp.elements[0].position=.19;ramp.color_ramp.elements[1].position=.91
    ramp.color_ramp.elements[0].color=(*[v*(.70 if velvet else .72) for v in base],1)
    ramp.color_ramp.elements[1].color=(*[min(1,v*(1.26 if grain else 1.31)) for v in base],1)
    l.new(factor,ramp.inputs[0]);l.new(ramp.outputs[0],b.inputs["Base Color"])
    grain_bump=nd.new("ShaderNodeBump");grain_bump.location=(-220,-170)
    grain_bump.inputs["Strength"].default_value=.21 if grain else .29
    grain_bump.inputs["Distance"].default_value=.00015 if grain else .00038
    l.new(n.outputs["Fac"],grain_bump.inputs["Height"]);l.new(grain_bump.outputs[0],b.inputs["Normal"])
    return m

def create_selected_mesh(geo,r,mats,empty_slot_dummy):
    m=bpy.data.meshes.new(r["name"]);m.from_pydata(r["xyz"],[],r["faces"]);m.update()
    o=bpy.data.objects.new(r["name"],m);geo.objects.link(o)
    for i,n in enumerate(r["materials"]):
        if n is None:
            # Append to allocate the slot, then clear it; indices must not collapse.
            m.materials.append(empty_slot_dummy)
            o.material_slots[i].material=None
        else:m.materials.append(mats[n])
    for f,k,sh in zip(m.polygons,r["face_material_indices"],r["smoothing"]):
        f.material_index=k;f.use_smooth=sh
    for n,v in r["preserved_original_pod_shader_attributes"].items():
        a=m.attributes.new(name=n,type=v["type"],domain=v["domain"])
        field,raw=attr_fields(v)
        a.data.foreach_set(field,raw)
    o["source_native_mesh_role"]=r["role"];o["original_geometry_sha256"]=r["geometry_sha256"]
    o["source_eval_color_is_signal_not_optical_pigment"]=r["native_rgba_signal_not_final_color"]
    return o

def rays(scene,objs,choice,pod):
    cam=scene.camera;c=cam.matrix_world.translation;right,up,rev=cam.matrix_world.to_3x3().col
    d=-rev;target=Vector(choice["aim_xyz"]);h=cam.data.ortho_scale;w=h*(IMAGE[0]/IMAGE[1])
    v=[];f=[];names=[]
    for ob in objs:
        m=ob.data;off=len(v);v.extend(ob.matrix_world@p.co for p in m.vertices)
        for p in m.polygons:f.append(tuple(off+k for k in p.vertices));names.append(ob.name)
    q=BVHTree.FromPolygons(v,f,epsilon=0)
    edge_pts=[(.5+right.dot(Vector(a)-target)/w,.5+up.dot(Vector(a)-target)/h) for a in pod["xyz"]]
    margin=min(min(x[0] for x in edge_pts),min(x[1] for x in edge_pts),1-max(x[0] for x in edge_pts),1-max(x[1] for x in edge_pts))
    contact=Vector(choice["origin_registered_to_real_bark_contact"])
    uv=(right.dot(contact-target),up.dot(contact-target));counts={o.name:0 for o in objs};near={POD:0,HOST:0}
    for i in range(76):
        for j in range(96):
            x=(i+.5-38)/76*w;y=(j+.5-48)/96*h
            hit,_,k,_=q.ray_cast(c+right*x+up*y,d,4)
            if hit is None:continue
            name=names[k];counts[name]+=1
            if name in near and math.hypot(x-uv[0],y-uv[1])<=.014 and (hit-contact).length<=.032:near[name]+=1
    fact=(counts[POD],counts[HOST],counts[T1]+counts[T2],near[HOST],near[POD])
    require(margin>=.055 and all(a>=b for a,b in zip(fact,(118,110,70,2,2))),f"copied frozen scene failed native matched ray gates: {fact} margin={margin}")
    require(all(abs(x-y)<=1 for x,y in zip(fact,EXPECTED_COUNTS)) and abs(margin-choice["safe_actual_pod_full_margin"])<.00001,
            f"exact matched camera or selected mesh rays disagree: {fact} margin={margin}")
    return {"full_pod_margin":margin,"pod":fact[0],"host":fact[1],"upstream":fact[2],"near_host":fact[3],"near_pod":fact[4]}

def light(rig,name,position,aim,w,size,color):
    data=bpy.data.lights.new(name,"AREA");data.shape="DISK";data.size=size;data.energy=w;data.color=color
    ob=bpy.data.objects.new(name,data);rig.objects.link(ob)
    ob.location=position;ob.rotation_euler=(aim-position).to_track_quat("-Z","Y").to_euler()

def make(src,base):
    require(not bpy.data.filepath,"use clean detached Blender, never load original master")
    require(base.is_dir() and not any(base.iterdir()),"use empty output directory")
    doc=input_doc(src);choice=selected(doc);rows=doc["scope_exact_selected_meshes"]
    scene=bpy.context.scene
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for c in list(bpy.data.collections):bpy.data.collections.remove(c)
    scene.name="Anuxeve | Wisteria | Retained after local leaf fall, f978"
    scene["scope"]="Exact selected original posed meshes; new study lighting/material nodes, not original full scene. Seed visibility not asserted."
    scene["origin_native_master_sha256"]=MASTER
    scene["origin_pose"]=978;scene["source_detached_geometry_sha256"]=SIG
    geo=col(scene,"01 · Original local branches, retained pod and seed geometry")
    rig=col(scene,"02 · New portrait light and admitted fixed camera")
    dummy=bpy.data.materials.new("Temporary empty slot bridge")
    mats={}
    for r in rows:
        for known in r["native_material_signals"]:
            if known["name"] not in mats:mats[known["name"]]=tissue(known)
    objects=[create_selected_mesh(geo,r,mats,dummy) for r in rows]
    require(dummy.users==0,"null native material slot unexpectedly linked")
    bpy.data.materials.remove(dummy)
    attributes={}
    for r,o in zip(rows,objects):attributes[o.name]=mesh_checks(r,o)
    anchor=Vector(choice["aim_xyz"])
    dc=bpy.data.cameras.new("Admitted woody and pod macro f978")
    cam=bpy.data.objects.new(dc.name,dc);rig.objects.link(cam);scene.camera=cam
    cam.location=Vector(choice["proposed_camera_position_xyz"])
    cam.rotation_euler=(anchor-cam.location).to_track_quat("-Z","Y").to_euler()
    dc.type="ORTHO";dc.ortho_scale=.205;dc.clip_start=.035;dc.clip_end=12
    scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=64;scene.cycles.seed=978
    scene.cycles.use_denoising=False;scene.cycles.max_bounces=5
    scene.render.resolution_x=IMAGE[0];scene.render.resolution_y=IMAGE[1];scene.render.resolution_percentage=100
    scene.render.threads_mode="FIXED";scene.render.threads=2
    scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB"
    scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX";scene.view_settings.look="AgX - Medium High Contrast";scene.view_settings.exposure=.25
    bpy.context.view_layer.update()
    accepted_cameras_readback(scene,choice)
    synopsis=rays(scene,objects,choice,next(x for x in rows if x["name"]==POD))
    print("F978_SELECTED_STUDY_OPTICS",synopsis,flush=True)
    # New studio exposure, with restrained back-side glow for the actual velvet geometry.
    w=bpy.data.worlds.new("Retained fruit study · neutral shade");scene.world=w;w.use_nodes=True
    wn=w.node_tree.nodes;wn.clear();ln=w.node_tree.links
    finish=wn.new("ShaderNodeOutputWorld")
    main=wn.new("ShaderNodeBackground");main.inputs["Color"].default_value=(.70,.78,.90,1);main.inputs["Strength"].default_value=.29
    card=wn.new("ShaderNodeBackground");card.inputs["Color"].default_value=(.059,.069,.063,1);card.inputs["Strength"].default_value=.56
    pth=wn.new("ShaderNodeLightPath");mix=wn.new("ShaderNodeMixShader")
    ln.new(pth.outputs["Is Camera Ray"],mix.inputs[0]);ln.new(main.outputs[0],mix.inputs[1]);ln.new(card.outputs[0],mix.inputs[2])
    ln.new(mix.outputs[0],finish.inputs["Surface"])
    rr,uu,back=cam.matrix_world.to_3x3().col
    light(rig,"Cloud edge key",anchor-rr*.30+uu*.34+back*.21,anchor,26,.54,(1,.88,.74))
    light(rig,"Cool rim on real pile",anchor+rr*.32+uu*.22-back*.26,anchor,19,.42,(.79,.88,1))
    light(rig,"Subdued bounce",anchor+rr*.16-uu*.21+back*.24,anchor,6,.39,(1,.95,.85))
    stem="Wisteria-R20-Retained-After-Leaf-Fall-f978"
    model=base/(stem+".blend");image=base/(stem+".png")
    scene.render.filepath="//"+image.name;bpy.context.preferences.filepaths.save_version=0
    require(bpy.ops.wm.save_as_mainfile(filepath=str(model),compress=True,copy=True)=={"FINISHED"},"new detached editable save failed")
    scene.render.filepath=str(image)
    require(bpy.ops.render.render(write_still=True)=={"FINISHED"} and image.stat().st_size>25000,"actual native render unavailable")
    require(sha(src)==SIG,"immutable detached extract changed")
    d={"original_master":MASTER,"detached_input":SIG,"new_optics_exact_selected_geometry":synopsis,
       "preserved_attribute_snapshots":attributes,"adapted_display_shading_and_lighting_non_native_parity":True,
       "no_seed_readability_claim":True,"requires_independent_cold_reopen_and_human_preview":True,
       "files":{p.name:{"sha256":sha(p),"bytes":p.stat().st_size} for p in (model,image)}}
    (base/"construction.generated.json").write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n")
    print("F978_NEW_SELECTED_STILL_RENDERED",sha(model),sha(image),flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==2,"pass exact geometry JSON and fresh output folder")
    make(Path(args[0]),Path(args[1]))
