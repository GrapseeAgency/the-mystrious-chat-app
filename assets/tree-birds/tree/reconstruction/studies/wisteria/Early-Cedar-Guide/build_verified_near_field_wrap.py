"""Author one geometrically verified loose training strap in detached exact Wisteria f420 arbor geometry."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from extract_early_arbor_f420 import (FRAME, SCENE, ORIGINAL_HASH, BLENDER_HASH, STEM, require, sha, geometry_hash)
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import json, math

UP=Vector((0,0,1)); DOWN=-UP

def group(scene,name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c

def mesh(c,name,verts,faces):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces);m.update()
    o=bpy.data.objects.new(name,m);c.objects.link(o);return o

def vec(v):
    return [v.x,v.y,v.z]

def appearance(name,lo,hi,grain,rough,freq,fine,bump):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*lo,1);m.use_nodes=True
    n=m.node_tree.nodes;links=m.node_tree.links
    bs=n["Principled BSDF"];bs.inputs["Roughness"].default_value=rough
    bs.inputs["Specular IOR Level"].default_value=.24
    coord=n.new("ShaderNodeTexCoord");coord.location=(-850,150)
    stretch=n.new("ShaderNodeVectorMath");stretch.operation="MULTIPLY";stretch.inputs[1].default_value=grain;stretch.location=(-670,150)
    links.new(coord.outputs["Object"],stretch.inputs[0])
    broad=n.new("ShaderNodeTexNoise");broad.inputs["Scale"].default_value=freq;broad.inputs["Detail"].default_value=2.4
    broad.location=(-475,160);links.new(stretch.outputs["Vector"],broad.inputs["Vector"])
    palette=n.new("ShaderNodeValToRGB");palette.location=(-265,210)
    palette.color_ramp.elements[0].position=.17;palette.color_ramp.elements[0].color=(*lo,1)
    palette.color_ramp.elements[1].position=.86;palette.color_ramp.elements[1].color=(*hi,1)
    links.new(broad.outputs["Fac"],palette.inputs["Fac"]);links.new(palette.outputs["Color"],bs.inputs["Base Color"])
    tight=n.new("ShaderNodeTexNoise");tight.inputs["Scale"].default_value=fine;tight.inputs["Detail"].default_value=1.7
    tight.location=(-475,-110);links.new(stretch.outputs["Vector"],tight.inputs["Vector"])
    b=n.new("ShaderNodeBump");b.inputs["Strength"].default_value=.30;b.inputs["Distance"].default_value=bump;b.location=(-170,-105)
    links.new(tight.outputs["Fac"],b.inputs["Height"]);links.new(b.outputs["Normal"],bs.inputs["Normal"])
    return m

def ray_bvh(ob):
    return BVHTree.FromPolygons([ob.matrix_world@p.co for p in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])

def softlight(c,name,target,offset,energy,size,color):
    data=bpy.data.lights.new(name,"AREA");data.energy=energy;data.shape="DISK";data.size=size;data.color=color
    ob=bpy.data.objects.new(name,data);c.objects.link(ob)
    ob.location=target+Vector(offset)
    ob.rotation_euler=(target-ob.location).to_track_quat("-Z","Y").to_euler()

def complete_optical_bvh(objects):
    """Direct BVH of every editable frozen triangle, retaining the original first-hit names."""
    verts=[];faces=[];owners=[]
    for ob in objects:
        require(ob.type=="MESH" and not ob.modifiers,"optical check would miss evaluated surface detail")
        off=len(verts)
        verts.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        ob.data.calc_loop_triangles()
        for t in ob.data.loop_triangles:
            faces.append(tuple(off+i for i in t.vertices));owners.append(ob.name)
    return BVHTree.FromPolygons(verts,faces,all_triangles=True),owners

def render_score(s,cam,use,optical):
    bpy.context.view_layer.update()
    t,names=optical
    c=cam.matrix_world.translation;r,u,p=cam.matrix_world.to_3x3().col;d=-p
    aspect=s.render.resolution_x/s.render.resolution_y;k=.5*cam.data.ortho_scale
    counts={item:0 for item in use}
    for y in range(176):
        for x in range(142):
            origin=c+d*cam.data.clip_start+r*(k*aspect*(2*(x+.5)/142-1))+u*(k*(2*(y+.5)/176-1))
            p,_,i,_=t.ray_cast(origin,d,cam.data.clip_end-cam.data.clip_start)
            if p is not None and names[i] in counts:counts[names[i]]+=1
    return counts

def make(src,expected,route_path,expected_route,output):
    require(sha(route_path)==expected_route,"wrong independently checked loose wrap mesh")
    route=json.loads(route_path.read_bytes())
    require(route["schema"]=="anuxeve.wisteria.f420.soft-training-wrap.v1" and route["exact_f420_payload"]==expected
            and route["width_mm"]==9.0 and route["inside_separating_edge_wood_clearance_mm"]>=4.50
            and route["inside_separating_edge_cedar_clearance_mm"]>=.50,"wrong fitted loose wrap")
    require(src.is_file() and src.stat().st_size<=26000000 and sha(src)==expected,"wrong authenticated extraction")
    require(not bpy.data.filepath and bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==BLENDER_HASH,
            "use authenticated clean Blender, never the original master")
    require(output.is_dir() and not any(output.iterdir()),"fresh empty output only")
    doc=json.loads(src.read_bytes())
    require(doc["schema"]=="anuxeve.wisteria-arbor.f420.v1" and
            doc["origin"]=={"master_sha256":ORIGINAL_HASH,"scene":SCENE,"frame":FRAME},"wrong exact authoring frame")
    require(doc["diagnostic"]["number_of_complete_candidate_patches"]==0,"not a rigid bearing study")
    s=bpy.context.scene
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    for co in list(bpy.data.collections):bpy.data.collections.remove(co)
    s.name="Anuxeve | Wisteria | Cedar training, f420"
    s["source_frame"]=FRAME;s["source_master_sha256"]=ORIGINAL_HASH;s["source_payload_sha256"]=expected
    s["conservation"]="Exact frozen original geometry separated from a removable slack webbing trial, materials and new cameras; no animation or app change."
    native=group(s,"01 · Original evaluated cedar and vine (frozen f420)")
    authored=group(s,"02 · New removable soft wrap")
    rig=group(s,"03 · Inspection camera and daylight")
    shades={
       "live wood":appearance("Study bark · warm grey with olive undertone",(.049,.039,.021),(.218,.182,.089),(1,1,.32),19,.78,117,.003),
       "native leaf":appearance("Study leaf · tender spring green",(.038,.099,.018),(.185,.345,.055),(1,1,1),60,.58,300,.001),
       "cedar":appearance("Study cedar · weathered honey and umber",(.060,.034,.017),(.286,.183,.085),(.36,.28,.08),25,.8,174,.0042),
       "stone":appearance("Study footing · aged grey river stone",(.044,.043,.037),(.165,.155,.134),(1,1,1),16,.89,131,.004),
       "native cord":appearance("Study original ties · woven grey brown",(.106,.071,.038),(.276,.208,.104),(1,1,1),70,.91,260,.0012),
       "new cedar":appearance("New removable cedar saddle · fresh split",(.095,.059,.027),(.364,.252,.119),(.22,.75,1),53,.73,204,.0011),
       "fiber":appearance("New removable liner · muted flax",(.178,.101,.040),(.348,.242,.110),(1,1,1),95,.92,310,.0005),
    }
    assets={}
    for r in doc["native_actors"]:
        n=r["name"];o=mesh(native,n,r["xyz"],r["faces"])
        h=geometry_hash([vec(p.co) for p in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
        require(h==r["geometry_sha256"] and len(o.data.polygons)==len(r["smooth"]) and
                r["role"] in ("live wood","native leaf","cedar","stone","native cord"),"original copy mismatch")
        o["source_geometry_sha256"]=h;o["source_native_role"]=r["role"];o["source_data_name"]=r["source_data"]
        for polygon,sm in zip(o.data.polygons,r["smooth"]):polygon.use_smooth=sm
        o.data.materials.append(shades[r["role"]])
        assets[n]=r["geometry_sha256"]
    require(len(native.objects)==len(assets) and STEM in native.objects,"no native stem or duplicate copy")
    bpy.context.view_layer.update()
    chosen={"wood":route["wood"],"batten":route["rail"]}
    require(assets[chosen["wood"]]==route["wood_geometry_sha256"] and assets[chosen["batten"]]==route["rail_geometry_sha256"],"wrong native route owners")
    wrap=route["mesh"]
    require(wrap["geometry_sha256"]=="6c54a5f71b1b3f8397163261d1986b46dfb020b197f764dccdfecd71b5ce86ce","unexpected wrap topology")
    body=mesh(authored,"New removable 9mm soft wrap",wrap["xyz"],wrap["faces"])
    body.data.materials.append(shades["fiber"])
    actual=geometry_hash([vec(v.co) for v in body.data.vertices],[tuple(f.vertices) for f in body.data.polygons])
    require(actual==wrap["geometry_sha256"],"loose wrap editable mesh mismatch")
    body["route_sha256"]=expected_route
    body["native_wood"]=chosen["wood"];body["native_rail"]=chosen["batten"]
    body["scope"]="Temporary loose webbing around actual preserved arm and rail, not a cinch or load claim."
    bpy.context.view_layer.update()
    strap=ray_bvh(body)
    native_overlap={}
    for name in (chosen["wood"],chosen["batten"],*route["additional_native_neighbor_candidates"]):
        require(name in native.objects,"missing native collision witness")
        intersections=strap.overlap(ray_bvh(native.objects[name]))
        native_overlap[name]=len(intersections)
    require(not any(native_overlap.values()),f"native strap fit intersects original material: {native_overlap}")
    require(len(native_overlap)>=4,"collision validation must include nearby detached foliage")
    strap_pos=Vector((sum(v.co.x for v in body.data.vertices)/len(body.data.vertices),
                      route["y_centre_m"],sum(v.co.z for v in body.data.vertices)/len(body.data.vertices)))
    s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=34;s.cycles.use_denoising=False
    s.cycles.max_bounces=4;s.cycles.seed=16420
    s.render.resolution_x=570;s.render.resolution_y=720;s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
    s.render.threads_mode="FIXED";s.render.threads=2
    s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=.2
    w=s.world or bpy.data.worlds.new("Soft daylight")
    s.world=w;w.use_nodes=True
    w.node_tree.nodes["Background"].inputs["Color"].default_value=(.69,.78,.906,1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value=.37
    pos=strap_pos
    camera_data=bpy.data.cameras.new("Soft wrap detail • f420")
    camera=bpy.data.objects.new(camera_data.name,camera_data);rig.objects.link(camera);s.camera=camera
    camera_data.type="ORTHO";camera_data.clip_start=.05;camera_data.clip_end=22
    # New camera, finite objective search: retain actual plant, rail and small fitted contact.
    aims=[(1.9,-2.7,1.45),(-1.9,-2.7,1.45),(1.9,2.7,1.45),(-1.9,2.7,1.45),
          (1.9,-2.7,-1.0),(-1.9,-2.7,-1.0),(1.9,2.7,-1.0),(-1.9,2.7,-1.0)]
    choice=None;items=(body.name,chosen["batten"],chosen["wood"])
    optical=complete_optical_bvh([*native.objects,*authored.objects])
    lens_scout=[]
    for k in (.49,.42,.34):
        camera_data.ortho_scale=k
        for i,offset in enumerate(aims):
            target=pos+Vector((-.023,.008,.012));camera.location=pos+Vector(offset)*.25
            camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
            bpy.context.view_layer.update()
            p=world_to_camera_view(s,camera,pos)
            if not (.22<p.x<.78 and .22<p.y<.78):continue
            counts=render_score(s,camera,items,optical)
            lens_scout.append((k,i,[counts[n] for n in items]))
            if counts[body.name]<8 or counts[chosen["wood"]]<270 or counts[chosen["batten"]]<327:
                continue
            score=(min(counts[body.name],76),min(counts[chosen["wood"]],3000)+min(counts[chosen["batten"]],2800))
            if choice is None or score>choice[0]:
                choice=(score,k,i,camera.location.copy(),camera.rotation_euler.copy(),counts)
    print("NEAR_FIELD_COUNTS_WRAP_ARM_RAIL",lens_scout,flush=True)
    require(choice is not None,"no objective near-field detail composition: not a visual deliverable")
    _,camera_data.ortho_scale,angle,camera.location,camera.rotation_euler,counts=choice
    softlight(rig,"Afternoon veil",pos,(-2.0,-2.4,2.1),142,2.4,(1,.87,.72))
    softlight(rig,"Blue sky bounce",pos,(1.4,2.4,2.8),123,2.2,(.78,.89,1))
    softlight(rig,"Cedar quarter bounce",pos,(1.3,.32,-1.45),22,1.7,(1,.89,.71))
    fname="Wisteria-R20-Cedar-Training-Soft-Wrap"
    blend=output/(fname+".blend");png=output/(fname+".png")
    s.render.filepath="//"+fname+".png"
    bpy.context.preferences.filepaths.save_version=0
    require(bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True,copy=True)=={"FINISHED"},"editable save failed")
    s.render.filepath=str(png)
    require(bpy.ops.render.render(write_still=True)=={"FINISHED"} and png.stat().st_size>20000,"image render failed")
    require(bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)=={"FINISHED"},"saved file cannot reopen")
    saved=bpy.context.scene
    require(not bpy.data.libraries and all(im.source!="FILE" or im.packed_file is not None for im in bpy.data.images),"unexpected external resources")
    for name,want in assets.items():
        o=saved.objects[name]
        require(geometry_hash([vec(p.co) for p in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])==want,"saved native mesh mismatch")
    new=saved.objects.get("New removable 9mm soft wrap")
    require(new is not None and geometry_hash([vec(v.co) for v in new.data.vertices],
             [tuple(f.vertices) for f in new.data.polygons])==route["mesh"]["geometry_sha256"],"saved wrap mismatch")
    details={"source_master_sha256":ORIGINAL_HASH,"source_frame":FRAME,"source_payload_sha256":expected,
             "source_independent_route_sha256":expected_route,"new_soft_wrap_is_static_detached_study":True,
             "native_geometry_out_of_scope_changes":False,"no_time_or_app_claim":True,
             "saved_native_mesh_reopen_exact":assets,"detached_target":chosen,"camera_index":angle,
             "native_triangle_overlap_counts":native_overlap,"detached_first_hit_counts":counts,
             "geometry_gap_m":route["section_gap_m"],
             "files":{p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in (blend,png)}}
    (output/"cedar-training-soft-wrap.generated.json").write_text(json.dumps(details,ensure_ascii=False,indent=2)+"\n")
    print("CEDAR_TRAINING_LOOSE_GUIDE",chosen["batten"],chosen["wood"],angle,counts,flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==5,"pass authenticated extraction and SHA256, exact wrap path and SHA256, empty output folder")
    make(Path(args[0]),args[1],Path(args[2]),args[3],Path(args[4]))
