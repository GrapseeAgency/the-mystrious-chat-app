"""Scratch-only matched native visual witness for one actual Maple lateral.

R10 measures original evaluated targets, selects one readable pair of actual
authored ages, and records one camera/light rig. R11 must reuse the exact rig
and preserve geometry and parent fields before rendering. No .blend is saved.
"""
import array
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SCENE="Maple | Between the Lobes"
R10="6f0cb704f9a9e36c4ec14cfac36fa57bee022b578bcfd5ada8077f1d9c0304c3"
R11="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
PIN_HELPER="9369a1440d7557cee7c247f83bd813a1f8c87582"
WIDTH,HEIGHT=640,440
SAMPLES=20
TARGET_ID,PARENT_ID=51,52
NAME="Maple R11 | Native matched diagnostic"


def req(c,problem):
    if not c: raise RuntimeError(repr(problem))


def sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def load_closure(path):
    data=Path(path).read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()
    req(blob==PIN_HELPER,"unverified original R10 native dependency closure")
    s=importlib.util.spec_from_file_location("witness_native_context",path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m


def point_fields(m):
    d={}
    for name in ("bark_birth","bark_light"):
        attr=m.attributes.get(name)
        if attr is not None:
            req(attr.domain=="POINT" and attr.data_type=="FLOAT",(name,"unexpected native field type"))
            values=array.array("f",[0.])*len(attr.data);attr.data.foreach_get("value",values)
            req(len(values)==len(m.vertices) and all(math.isfinite(x) for x in values),
                (name,"unexpected native lighting/birth point data"))
            d[name]={"min":min(values),"max":max(values),"sha256":hashlib.sha256(values.tobytes()).hexdigest()}
    return d


def raw_geo(m):
    h=hashlib.sha256()
    for a,k,w,t in ((m.vertices,"co",3,"f"),(m.edges,"vertices",2,"i"),(m.loops,"vertex_index",1,"i"),
                  (m.polygons,"loop_total",1,"i"),(m.polygons,"material_index",1,"i")):
        vs=array.array(t,[0])*(len(a)*w);a.foreach_get(k,vs);h.update(vs.tobytes())
    return h.hexdigest()


def snapshot(obj,dep):
    e=obj.evaluated_get(dep)
    m=e.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
    try:
        mat=[x.name if x else None for x in m.materials]
        return dict(vertices=[e.matrix_world@v.co for v in m.vertices],
                    polys=[tuple(p.vertices) for p in m.polygons],fields=point_fields(m),
                    geometry_sha256=raw_geo(m),pose=[list(row) for row in e.matrix_world],
                    visible=not e.hide_render and not e.hide_viewport and len(m.vertices)>0,
                    material=mat)
    finally:
        e.to_mesh_clear()


def open_frame(scene,t):
    scene.frame_set(int(t),subframe=t-int(t))
    return bpy.context.evaluated_depsgraph_get()


def centers(v,w):
    req(v and len(v)%w==0,("lost original ring layout",len(v),w))
    return [sum(v[i:i+w],Vector((0.,0.,0.)))/w for i in range(0,len(v),w)]


def travel(stages):
    v=sum([(q[-1]-q[0]).normalized() for q in stages],Vector((0.,0.,0.)))
    req(v.length>.5,"branch reverses its heading between the comparison dates")
    return v.normalized()


def cog(points):
    return sum(points,Vector((0.,0.,0.)))/len(points)


def orthonormal(tangent,yaw):
    side=tangent.cross(Vector((0.,0.,1.)))
    if side.length<.1:
        side=tangent.cross(Vector((0.,1.,0.)))
    side.normalize()
    up0=side.cross(tangent).normalized()
    outward=(side*math.cos(yaw)+up0*math.sin(yaw)).normalized()
    up=outward.cross(tangent).normalized()
    roll=math.radians(22.)
    h=(tangent*math.cos(roll)-up*math.sin(roll)).normalized()
    u=outward.cross(h).normalized()
    return h,u,outward


def bounded_view(stages,frames,objects,age_names):
    paths=[centers(q["target"]["vertices"],8) for q in stages]
    t=travel(paths)
    points=[p for q in stages for p in q["target"]["vertices"]]
    subject_center=cog(points)
    by_view=[]
    for angle in (-165,-135,-105,-75,-45,-15,15,45,75,105,135,165):
        h,u,out=orthonormal(t,math.radians(angle))
        bx=[(w-subject_center).dot(h) for w in points]
        by=[(w-subject_center).dot(u) for w in points]
        des=max(max(bx)-min(bx),(max(by)-min(by))*WIDTH/HEIGHT)
        if des<.004:
            continue
        scale=1.28*des
        aim=subject_center+h*(max(bx)+min(bx))*.5+u*(max(by)+min(by))*.5
        d=max(.09,2.8*scale)
        occ=[]
        for q,cent in zip(stages,paths):
            target=BVHTree.FromPolygons(q["target"]["vertices"],q["target"]["polys"])
            parent=BVHTree.FromPolygons(q["parent"]["vertices"],q["parent"]["polys"])
            visible=0
            for test in cent[1:]:
                start=test+out*d
                a,_,_,da=target.ray_cast(start,-out,d*3)
                b,_,_,db=parent.ray_cast(start,-out,d*3)
                if a is not None and (b is None or da<=db+.000001):
                    visible+=1
            occ.append(visible/(len(cent)-1))
        radii=[(p-c).length for q,path in zip(stages,paths)
               for j,c in enumerate(path[1:-1],1)
               for p in q["target"]["vertices"][8*j:8*j+8]]
        pix=2.*sum(radii)/len(radii)*WIDTH/scale
        score=min(occ)**2*pix
        by_view.append((score,{"center":list(aim),"axes":[list(h),list(u),list(out)],
                              "distance":d,"ortho_scale":scale,
                              "clear_ring_fraction":occ,"approx_typical_diameter_pixels":pix,"angle":angle}))
    req(by_view,("no focused native shape found",objects,frames))
    score,params=max(by_view,key=lambda it:it[0])
    return score,params


def compact(d):
    return {k:v for k,v in d.items() if k not in ("vertices","polys")}


def candidates(proof):
    for p in proof["sample_receipts"]:
        a=p["parent"]["authored_extension"]; 
        # Same specimen during emergence and once the original clock had another 44 frames.
        frames=(a[1]+2.,a[1]+43.5)
        yield p["lateral"],p["parent"]["parent"],frames


def choose(source,helper,proof):
    all_candidates=list(candidates(proof))
    objs={source.objects[n] for ta,pa,_ in all_candidates for n in (ta,pa)}
    prev=helper.temporary_scene(source,objs)
    report=[]
    for target,parent,times in all_candidates:
        staged=[]
        for at in times:
            dep=open_frame(prev,at)
            staged.append({r:snapshot(source.objects[n],dep) for r,n in (("target",target),("parent",parent))})
        if not all(actor["target"]["visible"] and actor["parent"]["visible"] for actor in staged):
            continue
        score,rig=bounded_view(staged,times,(target,parent),("emergence","later"))
        report.append((score,target,parent,times,rig,[{k:compact(v) for k,v in f.items()} for f in staged]))
    req(report,"all vetted actual lateral pairs were hidden")
    score,ta,pa,frames,rig,snaps=max(report,key=lambda x:x[0])
    req(min(rig["clear_ring_fraction"])>=.63 and rig["approx_typical_diameter_pixels"]>=5.,
        ("best native lateral not visually readable",ta,rig))
    manifest=dict(schema="maple-r11-matched-visible-lateral-v1",base_sha=R10,derivative_sha=R11,
                  target=ta,parent=pa,ages=list(frames),rig=rig,base_geometry_and_fields=snaps,
                  resolution=[WIDTH,HEIGHT],samples=SAMPLES,
                  diagnostic_scope="Same real native mesh/material/Lattice and stored camera/lighting across dates and versions. Isolated scratch scope; not original Profile or landscape camera.")
    return prev,manifest


def lighting_recipe(rig):
    s=rig["ortho_scale"]; aim=Vector(rig["center"])
    H,U,O=(Vector(v) for v in rig["axes"])
    # Fixed non-coloured illuminants. Same numerical rig at both dates and in both masters.
    definitions=(("soft key",(-.57,1.1,1.48),13.5,1.35),
                 ("gentle fill",(.65,-.22,.91),4.5,1.65),
                 ("edge separation",(.88,.45,-.58),5.0,.95))
    return [dict(name=name,location=list(aim+s*(h*H+u*U+o*O)),aim=list(aim),
                 watts=w*s*s,size=k*s) for name,(h,u,o),w,k in definitions]


def planned_camera_matrix(rig):
    aim=Vector(rig["center"])
    H,U,O=(Vector(v) for v in rig["axes"])
    world=Matrix((H,U,O)).transposed().to_4x4()
    world.translation=aim+rig["distance"]*O
    return world


def install_rig(scene,rig):
    aim=Vector(rig["center"])
    H,U,O=(Vector(v) for v in rig["axes"])
    data=bpy.data.cameras.new(NAME+" camera optics")
    camera=bpy.data.objects.new(NAME+" camera",data)
    scene.collection.objects.link(camera);scene.camera=camera
    camera.matrix_world=planned_camera_matrix(rig)
    data.type="ORTHO";data.ortho_scale=rig["ortho_scale"]
    data.clip_start=.0001;data.clip_end=max(5.,10*rig["distance"])
    lights=lighting_recipe(rig)
    for L in lights:
        data=bpy.data.lights.new(NAME+" "+L["name"],"AREA")
        lamp=bpy.data.objects.new(NAME+" "+L["name"],data);scene.collection.objects.link(lamp)
        place=Vector(L["location"])
        lmat=(Vector(L["aim"])-place).to_track_quat("-Z","Y").to_matrix().to_4x4()
        lmat.translation=place
        lamp.matrix_world=lmat
        data.energy=L["watts"];data.shape="DISK";data.size=L["size"];data.color=(1.,1.,1.)
    world=bpy.data.worlds.new(NAME+" neutral sky")
    world.use_nodes=True;scene.world=world
    background=world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value=(.32,.32,.32,1.)
    background.inputs["Strength"].default_value=.63
    scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=SAMPLES
    scene.cycles.seed=31;scene.cycles.use_animated_seed=False
    scene.cycles.use_denoising=False;scene.cycles.max_bounces=3;scene.cycles.diffuse_bounces=1
    scene.render.threads_mode="FIXED";scene.render.threads=2
    scene.render.resolution_x=WIDTH;scene.render.resolution_y=HEIGHT;scene.render.resolution_percentage=100
    scene.render.film_transparent=True;scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGBA";scene.render.image_settings.color_depth="8"
    scene.view_settings.view_transform="Standard";scene.view_settings.exposure=-.35;scene.view_settings.gamma=1.
    scene.render.use_compositing=True
    return lights


def compositor(scene,output,stage):
    scene.use_nodes=True
    tree=scene.node_tree
    tree.nodes.clear()
    lane=scene.view_layers[0]
    lane.use_pass_object_index=True
    source=tree.nodes.new("CompositorNodeRLayers");source.scene=scene;source.layer=lane.name
    req(source.scene==scene and source.layer==lane.name and scene.camera is not None,
        ("pass nodes do not reference the exact scratch scene/layer/camera",scene.name,lane.name))
    compare=tree.nodes.new("CompositorNodeComposite")
    tree.links.new(source.outputs["Image"],compare.inputs["Image"])
    mask=tree.nodes.new("CompositorNodeOutputFile");mask.base_path=str(output)
    mask.format.file_format="PNG";mask.format.color_mode="BW";mask.format.color_depth="8";mask.save_as_render=False
    mask.file_slots.clear()
    for label,index in (("target",TARGET_ID),("parent",PARENT_ID)):
        node=tree.nodes.new("CompositorNodeIDMask");node.index=index;node.use_antialiasing=False
        tree.links.new(source.outputs["IndexOB"],node.inputs[0])
        socket=mask.file_slots.new(stage+"-"+label+"-")
        tree.links.new(node.outputs[0],socket)


def run():
    a=sys.argv[sys.argv.index("--")+1:]
    req(len(a)==5,"Expected R10 closure helper, R11 witness provenance, base|revision, scratch directory, manifest.")
    closure,proof,mode,out,mp=a
    req(mode in ("base","revision"),"unsupported comparison side")
    source_bytes=sha(bpy.data.filepath)
    req(source_bytes==(R10 if mode=="base" else R11),"not the exact published source for this side")
    helper=load_closure(closure); proof=json.loads(Path(proof).read_text())
    out=Path(out);out.mkdir()
    mp=Path(mp)
    source=bpy.data.scenes[SCENE]
    if mode=="base":
        req(not mp.exists(),"would overwrite existing matched optics manifest")
        previous,man=choose(source,helper,proof)
    else:
        previous=None;man=json.loads(mp.read_text())
        req(man["base_sha"]==R10 and man["derivative_sha"]==R11,"mixed lineage or optics")
    tw=source.objects[man["target"]]; host=source.objects[man["parent"]]
    diag=helper.temporary_scene(source,[tw,host])
    if previous is not None: bpy.data.scenes.remove(previous)
    req(bpy.data.scenes.get(NAME) is None, "scratch render scene already exists")
    diag.name=NAME
    bpy.context.window.scene=diag
    tw.pass_index=TARGET_ID;host.pass_index=PARENT_ID
    pass_identity={"scene":diag.name,"view_layer":diag.view_layers[0].name,
                   "target_index":TARGET_ID,"parent_index":PARENT_ID}
    lights=install_rig(diag,man["rig"])
    if mode=="base":
        man["lighting"]=lights;man["pass_identity"]=pass_identity
        mp.write_text(json.dumps(man,indent=2)+"\n")
    else:
        req(man["lighting"]==lights and man["pass_identity"]==pass_identity,
            "scratch fill/key rig or render pass identity changed")
    notes=[]
    for i,when in enumerate(man["ages"]):
        stage=("emergence","later")[i]
        dep=open_frame(diag,when)
        # A newly linked camera's original datablock can have an unevaluated
        # world matrix. Validate the actual render-scene evaluated camera and
        # light transforms against the single intended rig before projecting.
        req(bpy.context.scene==diag,("context did not remain on native scratch scene",bpy.context.scene.name))
        bpy.context.view_layer.update()
        dep=bpy.context.evaluated_depsgraph_get()
        live_cam=diag.camera.evaluated_get(dep)
        expect=planned_camera_matrix(man["rig"])
        actual_camera=live_cam.matrix_world.copy()
        err=max(abs(actual_camera[j][k]-expect[j][k]) for j in range(4) for k in range(4))
        req(err<.000003,("evaluated scratch camera transform did not resolve",err,list(actual_camera.translation)))
        aim=world_to_camera_view(diag,live_cam,Vector(man["rig"]["center"]))
        req(abs(aim.x-.5)<.00002 and abs(aim.y-.5)<.00002 and aim.z>0.,
            ("the scene failed the known central projection invariant",tuple(aim)))
        for L in lights:
            real=diag.objects[NAME+" "+L["name"]].evaluated_get(dep)
            req((real.matrix_world.translation-Vector(L["location"])).length<.000003,
                ("evaluated diagnostic lamp displaced",L["name"]))
        print("MAPLE_VISUAL_RESOLVED_OPTICS",mode,stage,err,tuple(aim),flush=True)
        aa={}
        for key,n in (("target",tw),("parent",host)):
            record=snapshot(n,dep)
            prior=man["base_geometry_and_fields"][i][key]
            req(record["visible"] and record["geometry_sha256"]==prior["geometry_sha256"]
                and record["pose"]==prior["pose"] and record["material"]==prior["material"],
                (stage,n.name,"R10 geometry/transform/material differs"))
            if mode=="base" or key=="parent":
                req(record["fields"]==prior["fields"],(stage,n.name,"source/control fields changed"))
            else:
                req(record["fields"].keys()=={"bark_birth","bark_light"},
                    (stage,n.name,"published R11 lateral shader fields absent"))
            if key=="target":
                ndc=[world_to_camera_view(diag,live_cam,v) for v in record["vertices"]]
                slack=min(min(p.x,p.y,1.-p.x,1.-p.y) for p in ndc)
                req(slack>.055,(stage,"target crosses camera safe frame",slack))
            aa[key]=compact(record)
        compositor(diag,out,stage)
        out_path=out/(stage+".png")
        diag.render.filepath=str(out_path)
        req("FINISHED" in bpy.ops.render.render(write_still=True,scene=diag.name),("Cycles scratch material picture",stage))
        req(out_path.is_file() and out_path.stat().st_size>1000,("beauty output absent",stage))
        masks={}
        for label in ("target","parent"):
            ms=list(out.glob(stage+"-"+label+"-*.png"))
            req(len(ms)==1,(stage,label,"scratch object ID output missing",ms))
            masks[label]=ms[0].name
        notes.append(dict(stage=stage,frame=when,geometry_and_fields=aa,beauty=out_path.name,
                          masks=masks,beauty_sha256=sha(out_path),
                          evaluated_camera_matrix=[list(row) for row in actual_camera]))
        print("MAPLE_VISUAL_NATIVE",mode,stage,man["target"],sha(out_path),flush=True)
    (out/"native-review.json").write_text(json.dumps(dict(mode=mode,archive_sha256=source_bytes,
         camera_light_manifest_sha256=sha(mp),records=notes),indent=2)+"\n")


if __name__=="__main__":
    run()
