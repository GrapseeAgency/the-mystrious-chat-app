"""Closed f683 original Japanese Wisteria spray under the exact published f699/f726 study optics."""
from pathlib import Path
import bpy,sys,hashlib,struct,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE_BLEND="26032dcf30071d1fd2a4612a43ec2814562fe5b97667c69a73f695372f720460"
BASE_PNG="42cdf48844b1117551a9e76d76f6e9de5c8386b6b7803e482f632694f658ecf4"
BASE_PAYLOAD="7af1ba1e0fc0c3223eb2bfe4045e5d0859314b395b158e946331249e7eff91fb"
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BIN="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
EARLIER="da02b05c1af2fef4272704e3725aa60e94e38dd1aa868dd6f617f36d96f5a67b"
PARTIAL_NATIVE="17219eb1701d1b65153d131c8846c9756bf1f3939365eefb0583efdd0716c177"
PARTIAL_BLEND="749946cf8489e9e80a7c40edba8b9b12a8a4fa303211ac2e7c02bde1fa50a819"
PARTIAL_PNG="8554f07bad7bdc3f67780927504261f88b3da1dc62d2556fee0a652ef613c070"
EXACT_ACTIVE_LOOK="02c9405ac88cff68aa322f9fb446abc85cdfe0ba9b2d1e20bf52b8661a6a3917"
ROOT="A · arm2.side2.shoot1"
AXIS=ROOT+"__n6__raceme__9"
LEAF=ROOT+"__n6__leaf__9"

def require(ok,why):
    if not ok:raise RuntimeError(why)

def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def fingerprint(v,f):
    h=hashlib.sha256()
    for p in v:h.update(struct.pack("<3f",*p))
    for q in f:h.update(struct.pack(f"<{len(q)+1}I",len(q),*q))
    return h.hexdigest()

def serial(v):
    if isinstance(v,(str,bool,int,float,type(None))):return v
    try:return [serial(a) for a in v]
    except TypeError:return repr(type(v))

def nodes(t):
    if t is None:return None
    return {"nodes":[(n.name,n.bl_idname,n.operation if hasattr(n,"operation") else None,
                      [(u.identifier,serial(u.default_value)) for u in n.inputs if hasattr(u,"default_value")],
                      [(e.position,list(e.color)) for e in n.color_ramp.elements] if hasattr(n,"color_ramp") else None)
                    for n in sorted(t.nodes,key=lambda n:n.name)],
            "links":sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links)}

def transform(o):
    return [list(c) for c in o.matrix_world]

def look(s):
    c=s.camera;d=c.data;r=s.render
    used={m.name for o in s.objects if o.type=="MESH" for m in o.data.materials if m is not None}
    return {"camera":{"name":c.name,"world":transform(c),"type":d.type,"ortho":d.ortho_scale,"lens":d.lens,
                      "clip_start":d.clip_start,"clip_end":d.clip_end,"shift":(d.shift_x,d.shift_y),"dof":d.dof.use_dof},
            "lighting":[(o.name,transform(o),o.data.type,o.data.shape,o.data.size,o.data.energy,list(o.data.color))
                        for o in sorted(s.objects,key=lambda x:x.name) if o.type=="LIGHT"],
            "world":nodes(s.world.node_tree),"world_name":s.world.name,
            "display":(s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma),
            "render":(r.engine,r.resolution_x,r.resolution_y,r.resolution_percentage,r.pixel_aspect_x,r.pixel_aspect_y,
                      r.image_settings.file_format,r.image_settings.color_mode,s.cycles.samples,s.cycles.seed,s.cycles.use_denoising),
            "materials":{m.name:(m.name,list(m.diffuse_color),nodes(m.node_tree)) for m in sorted(bpy.data.materials,key=lambda m:m.name) if m.name in used}}

def bvh(objs):
    verts=[];polys=[];keys=[]
    for o in objs:
        d=o.data;off=len(verts)
        verts.extend(o.matrix_world @ v.co for v in d.vertices);d.calc_loop_triangles()
        for tri in d.loop_triangles:
            polys.append(tuple(off+i for i in tri.vertices));keys.append(o.name)
    return BVHTree.FromPolygons(verts,polys,all_triangles=True),keys

def optics(s,objs,doc,ordered):
    bpy.context.view_layer.update()
    c=s.camera;o=c.matrix_world.translation;r,u,back=c.matrix_world.to_3x3().col
    d=-back;h=c.data.ortho_scale*.5;a=s.render.resolution_x/s.render.resolution_y
    q,w=bvh(objs)
    n={i.name:0 for i in objs}
    for x in range(135):
        for y in range(175):
            p=o+d*c.data.clip_start+r*((2*(x+.5)/135-1)*h*a)+u*((2*(y+.5)/175-1)*h)
            hit,_,i,_=q.ray_cast(p,d,c.data.clip_end-c.data.clip_start)
            if hit is not None:n[w[i]]+=1
    fl=[z["name"] for z in doc["actors"] if z["role"]=="native original floret"]
    # Folded distal florets can be small, but must still show enough outlines through the identical camera.
    tier=[sum(n[name] for name in ordered[i:i+5]) for i in (0,5,10)]
    result={"floret_first_hits":sum(n[k] for k in fl),
            "first_hits_by_common_floret_tier":tier,
            "least_2_ray_distinct_florets":sum(n[k]>=2 for k in fl),
            "at_least_one_ray_distinct_buds":sum(n[k]>=1 for k in fl),
            "full_axis_in_frame_does_not_mean_every_bud_is_unoccluded":True,
            "same_node_leaf_first_hits":n[LEAF],
            "both_wood_first_hits":n[ROOT]+n["A · arm2.side2"],
            "floret_role_primary_counts":{k:n[k] for k in fl}}
    screen={}
    for key,rs in (("whole_earlier_bloom",[z for z in doc["actors"] if z["name"] in fl]),
                   ("earlier_pendant_axis",[z for z in doc["actors"] if z["name"]==AXIS])):
        pairs=[((r.dot(Vector(v)-o)/(2*h*a))+.5,(u.dot(Vector(v)-o)/(2*h))+.5) for row in rs for v in row["xyz"]]
        screen[key]=[min(p[0] for p in pairs),min(p[1] for p in pairs),max(p[0] for p in pairs),max(p[1] for p in pairs)]
    result["screen"]=screen
    b=screen["whole_earlier_bloom"];edge=min(b[0],b[1],1-b[2],1-b[3])
    axis=screen["earlier_pendant_axis"];axis_margin=min(axis[0],axis[1],1-axis[2],1-axis[3])
    require(edge>=.055 and axis_margin>=.055 and result["floret_first_hits"]>=125 and n[LEAF]>=95 and result["both_wood_first_hits"]>=125
            and result["least_2_ray_distinct_florets"]>=15 and tier[0]>=14 and tier[1]>=9 and tier[-1]>=5,
            f"actual same-camera closed buds do not remain readable: {result}")
    return result

def make(src,late_png,partial_blend,partial_png,base):
    src=Path(src);old=Path(bpy.data.filepath).resolve();late_png=Path(late_png);base=Path(base).resolve()
    partial_blend=Path(partial_blend);partial_png=Path(partial_png)
    require(sha(partial_blend)==PARTIAL_BLEND and sha(partial_png)==PARTIAL_PNG,"wrong exact published f699 witnesses")
    require(sha(old)==BASE_BLEND and sha(late_png)==BASE_PNG,"wrong published matched visual witness")
    require(sha(src)==EARLIER and bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==BIN,"wrong exact original f699 or Blender")
    require(base.is_dir() and not any(base.iterdir()),"fresh output only")
    doc=json.loads(src.read_bytes())
    require(doc["schema"]=="anuxeve.wisteria.R10.floret-watch-closed.v1" and doc["master_sha256"]==MASTER
        and doc["frame"]==683 and doc["actor"]==AXIS and doc["same_node_leaf_active"],"wrong staged original raceme")
    stage=doc["earlier_to_later_native_evidence"]
    order=stage["original_station_order_from_exact_f726_axis_geometry"]
    require(stage["baseline_geometry_sha256"]==BASE_PAYLOAD and stage["partial_geometry_sha256"]==PARTIAL_NATIVE and
        stage["actual_native_open_counts_for_tracked_floret_tiers"]==[[0,0,0],[5,1,0],[5,5,5]] and len(order)==15,
        "wrong exact native three-stage progression")
    delta=stage["actual_native_tier_median_intrinsic_mesh_delta_f683_to_f699"]
    require(delta[0]>=.085 and delta[-1]<.005,"no authenticated closed-bud/proximal-opening mesh contrast")
    s=bpy.context.scene;bpy.context.view_layer.update()
    require(s["original_native_frame"]==726 and s["source_exact_detached_geometry"]==BASE_PAYLOAD,"wrong retained later art")
    baseline_look=look(s);look_sha=hashlib.sha256(json.dumps(baseline_look,allow_nan=False,sort_keys=True).encode()).hexdigest()
    require(look_sha==EXACT_ACTIVE_LOOK,"camera or an actually-used material diverged from the independent two-file audit")
    rows={z["name"]:z for z in doc["actors"]}
    paint={r["name"]:r["earlier_native_leaf_pigment_signals"] for r in doc["actors"] if "earlier_native_leaf_pigment_signals" in r}
    require(LEAF in paint and paint[LEAF]["original_shader_signals_not_yet_an_exact_native_color_render"]
            ["06 · Chlorophyll → straw · individual timing"]["object_color_output_linked"],
            "no original same-node earlier leaf data; do not label inherited display colors as original")
    objs=[o for o in s.objects if o.type=="MESH"]
    require(set(o.name for o in objs)==set(rows) and len(rows)==25,"earlier active native cast differs from expected permit")
    for o in objs:
        r=rows[o.name]
        require(o["native_actor_role"]==r["role"],"native type lost")
        materials=list(o.data.materials); names=[m["authored_original_face_slot_label"] for m in materials]
        require(names==[a["name"] for a in r["materials"]],"actual original material role changed between snapshots")
        mesh0=o.data
        m=bpy.data.meshes.new(o.name+" | native f683")
        m.from_pydata(r["xyz"],[],r["faces"]);m.update()
        for mat in materials:m.materials.append(mat)
        for p,k,f in zip(m.polygons,r["face_slot"],r["smooth"]):p.material_index=k;p.use_smooth=f
        require(fingerprint([list(v.co) for v in m.vertices],[list(p.vertices) for p in m.polygons])==r["geometry_sha256"],
                "failed exact native earlier mesh replacement")
        o.data=m;o["original_geometry_sha256"]=r["geometry_sha256"]
        if o.name in paint:
            o["original_f683_leaf_object_color_linear"]=paint[o.name]["original_evaluated_object_rgba"]
            o["display_palette_status"]="Retained for controlled comparison, not a native f683 final leaf pigmentation claim"
        require(mesh0.users==0,"unexpected shared private copy mesh")
        bpy.data.meshes.remove(mesh0)
    s["original_native_frame"]=683;s["source_exact_detached_geometry"]=EARLIER;s["unchanged_bloom_study_camera_world_palette_sha256"]=look_sha
    s["scope"]="Native f683 original closed buds, attached host and live leaf in the unchanged f699/f726 lens and display palette. Not original leaf color, native beauty or continuous time."
    require(look(s)==baseline_look,"camera/shader/world/render changed")
    seen=optics(s,objs,doc,order)
    print("EXACT_F683_MATCHED_OPTICS",seen,flush=True)
    name="Wisteria-R20-Same-Spray-Closed-Buds-f683"
    blend=base/(name+".blend");png=base/(name+".png")
    s.render.filepath="//"+name+".png";bpy.context.preferences.filepaths.save_version=0
    require(bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True,copy=True)=={"FINISHED"},"new earlier editable save failed")
    s.render.filepath=str(png)
    require(bpy.ops.render.render(write_still=True)=={"FINISHED"} and png.stat().st_size>30000,"earlier matched rendering failed")
    require(bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)=={"FINISHED"},"earlier editable reopen failed")
    s2=bpy.context.scene;bpy.context.view_layer.update()
    require(s2["original_native_frame"]==683 and look(s2)==baseline_look,"reopened lighting/shaders/lens/display differ")
    require(not bpy.data.libraries and all(i.source!="FILE" or i.packed_file for i in bpy.data.images),"unapproved dependency")
    for n,rr in rows.items():
        p=s2.objects[n].data
        require(fingerprint([list(v.co) for v in p.vertices],[list(t.vertices) for t in p.polygons])==rr["geometry_sha256"] and
                [f.material_index for f in p.polygons]==rr["face_slot"],"reopened earlier mesh or face role differs")
    require(sha(old)==BASE_BLEND and sha(late_png)==BASE_PNG and sha(partial_blend)==PARTIAL_BLEND
            and sha(partial_png)==PARTIAL_PNG and sha(src)==EARLIER,"original published assets not immutable")
    note={"matching_baseline_editable_sha256":BASE_BLEND,"matching_unchanged_baseline_png_sha256":BASE_PNG,
          "native_detached_f683_sha256":EARLIER,"native_f726_compared_geometry_sha256":BASE_PAYLOAD,
          "matching_published_f699_blend_sha256":PARTIAL_BLEND,"matching_published_f699_png_sha256":PARTIAL_PNG,
          "identical_exact_camera_shader_light_world_display_sha256":look_sha,
          "source_master_sha256":MASTER,"original_geometry_saved_and_reopened_count":len(rows),
          "old_lens_and_materials_verified_after_reopening":True,"tracked_native_actual_open_counts_f683_f699_f726":[[0,0,0],[5,1,0],[5,5,5]],
          "native_base_middle_tip_intrinsic_mesh_delta_f683_to_f699":delta,
          "preserved_comparison_display_palette_not_original_f683_final_pigment":True,
          "original_f683_same_node_leaf_shader_colour_signals":paint[LEAF],
          "optics_on_real_earlier_frame":seen,"file_hashes":{p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in (blend,png)}}
    (base/"closed-buds-matched-viz.generated.json").write_text(json.dumps(note,ensure_ascii=False,indent=2)+"\n")
    print("CLOSED_BUDS_MATCHED_FRAME_READBACK",look_sha,len(rows),flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==5,"pass f683 geometry, f726 PNG, f699 BLEND+PNG, new output folder")
    make(*args)
