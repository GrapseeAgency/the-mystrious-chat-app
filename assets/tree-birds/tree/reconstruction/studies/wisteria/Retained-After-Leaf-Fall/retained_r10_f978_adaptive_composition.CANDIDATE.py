"""Single read-only exact f978 retained Wisteria pod, preserving its original shoot context.

R12 established native extent/identity and local leaf absence. This gate adds actual
proximal mesh overlap, original dry-tissue attributes, a tiny detached extract and
selected-mesh framing feasibility. No native camera mutation, save or render.
"""
from pathlib import Path
import bpy,hashlib,json,math,re,struct,sys,statistics
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BIN="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SCENE="Ochiba • Japanese wisteria"; DATE=978
HOST="A · arm0.side0.shoot0"; POD=HOST+"__n2__pod__9"; AXIS=HOST+"__n2__raceme__9"
UPSTREAM="A · arm0.side0"; ARM="A · arm0"
SEEDS=tuple("Grain · 02 / "+str(i) for i in (1,2,3))
LEAF=re.compile(re.escape(HOST)+r"__n[0-6]__leaf__9$")
POD_COORDS="64474adf47ff6e78626a367c55717eba4fa7234bec85bed1dd459b300cb54f96"
SHOOT_COORDS="74d6f4a059c3393dd011a111f3911050f1d5de43fcab3e7ac3afcb5778c93813"
SEED_COORDS=("a55ef7e635fa7e8f6444fdb037bd8b187be3cf3006f5030c1fb7611353e0b2ac",
             "fcc7efb223a54be052939b9e37f331f1afaf3738de63418bd77714a8bd5c9b9f",
             "8357de616418d77010baa68778cb9bf951d05e341a90cb50c04b4e869d1525bc")
REFERENCE="assets/tree-birds/tree/reconstruction/r12/wisteria/Audit/Wisteria-R12-Native-Fruit-Spur.receipt.json"

def req(ok,txt):
    if not ok:raise RuntimeError(txt)

def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def vertex_hash(v):
    return hashlib.sha256(b"".join(struct.pack("<3f",*p) for p in v)).hexdigest()

def mesh_hash(v,f):
    h=hashlib.sha256()
    for p in v:h.update(struct.pack("<3f",*p))
    for q in f:h.update(struct.pack(f"<{1+len(q)}I",len(q),*q))
    return h.hexdigest()

def signal(m):
    n=m.node_tree.nodes if m.use_nodes else []
    return {"name":m.name,"original_linear_display_palette_not_final_color":list(m.diffuse_color),
            "attribute_reads":[x.attribute_name for x in n if x.type=="ATTRIBUTE"],
            "original_node_ramps":[(x.name,[(z.position,list(z.color)) for z in x.color_ramp.elements])
                            for x in n if hasattr(x,"color_ramp")]}

def row(o,dg,role,rich=False):
    e=o.evaluated_get(dg)
    d=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg) if rich else e.to_mesh()
    try:
        w=[list(e.matrix_world @ p.co) for p in d.vertices];local=[list(p.co) for p in d.vertices]
        f=[list(q.vertices) for q in d.polygons]
        req(w and f and all(math.isfinite(x) and abs(x)<12 for p in w for x in p),"no genuine evaluated original "+o.name)
        slots=[m.name if m else None for m in d.materials]; roles=[q.material_index for q in d.polygons]
        req(all((not slots and i==0) or (0<=i<len(slots) and slots[i] is not None) for i in roles), "ambiguous native slots "+o.name)
        attr={}
        for q in d.attributes if rich else ():
            if q.name not in {"Grain · rest","Grain · season"}:continue
            req(len(q.data)<40000,"native attribute budget")
            if q.data_type in {"FLOAT_COLOR","BYTE_COLOR"}:vals=[list(v.color) for v in q.data]
            elif q.data_type=="FLOAT_VECTOR":vals=[list(v.vector) for v in q.data]
            elif q.data_type in {"FLOAT","INT","BOOLEAN"}:vals=[v.value for v in q.data]
            else:raise RuntimeError("unexpected original attribute type "+q.data_type)
            attr[q.name]={"domain":q.domain,"type":q.data_type,"values":vals}
        return {"name":o.name,"role":role,"source_data":o.data.name,"parent":o.parent.name if o.parent else None,
                "xyz":w,"faces":f,"geometry_sha256":mesh_hash(w,f),"vertex_world_sha256":vertex_hash(w),
                "vertex_local_sha256":vertex_hash(local),"face_material_indices":roles,
                "smoothing":[bool(q.use_smooth) for q in d.polygons],"materials":slots,
                "native_rgba_signal_not_final_color":list(e.color),
                "preserved_original_pod_shader_attributes":attr,"native_material_signals":[signal(m) for m in d.materials if m]}
    finally:e.to_mesh_clear()

def bvh(r):
    return BVHTree.FromPolygons([Vector(v) for v in r["xyz"]],r["faces"],epsilon=0)

def axis_profile(r):
    v=[Vector(a) for a in r["xyz"]];center=sum(v,Vector())/len(v)
    p=[a-center for a in v];a=max(p,key=lambda q:q.length).normalized()
    for i in range(14):
        t=sum((r*r.dot(a) for r in p),Vector())
        if t.length<1e-8:break
        a=t.normalized()
    if a.z>0:a=-a
    u=[r.dot(a) for r in p]
    return a,(max(u)-min(u)),center

def scout(rows,pod,mid,prox):
    """Adaptive retained-pod portrait composition; selected original mesh optics only."""
    # Identify the actual top seam against its original host from already verified overlaps.
    xyz=[Vector(p) for p in pod["xyz"]]
    c_local=sorted({i for hit in prox for i in pod["faces"][hit["pod_face"]]})
    req(len(c_local)>=3,"no usable original near-bark coordinates for lens registration")
    contact=sum((xyz[i] for i in c_local),Vector())/len(c_local)
    # Estimate the flat pod's broad horizontal axis from actual shell panels, not pile geometry.
    core_names={"Grain · Outer velvet","Grain · Papery lining"}
    core_idx={i for j,f in enumerate(pod["faces"]) if
              pod["materials"][pod["face_material_indices"][j]] in core_names for i in f}
    req(len(core_idx)>100,"missing real native shell panel for broadside frame")
    center=sum((xyz[i] for i in sorted(core_idx)),Vector())/len(core_idx)
    vx=sum((xyz[i].x-center.x)**2 for i in sorted(core_idx))
    vy=sum((xyz[i].y-center.y)**2 for i in sorted(core_idx))
    xy=sum((xyz[i].x-center.x)*(xyz[i].y-center.y) for i in sorted(core_idx))
    req(vx+vy>.0001,"no resolvable native broadside orientation")
    u=.5*math.atan2(2*xy,vx-vy)
    base_azimuth=u+math.pi*.5
    v=[];p=[];owners=[]
    for row in rows:
        off=len(v);v.extend(Vector(q) for q in row["xyz"])
        p.extend(tuple(off+i for i in f) for f in row["faces"]);owners.extend([row["name"]]*len(row["faces"]))
    b=BVHTree.FromPolygons(v,p,epsilon=0)
    local=[Vector(q) for row in rows if row["name"] in {HOST,UPSTREAM,ARM}
           for q in row["xyz"] if (Vector(q)-contact).length<=.115]
    req(len(local)>=10,"not enough actual near-pod woody points to guide a new lens")
    results=[]
    def span(pts,right,up):
        screen=[(right.dot(k-contact),up.dot(k-contact)) for k in pts]
        return [min(s[0] for s in screen),min(s[1] for s in screen),max(s[0] for s in screen),max(s[1] for s in screen)]
    mismatch_tally={"not_enough_resolution_for_measured_geometry":0}
    for side in (0,1):
        for yaw in (-18,0,18):
            theta=base_azimuth+side*math.pi+math.radians(yaw)
            for elevation in (-11,9):
                alpha=math.radians(elevation)
                hdir=Vector((math.cos(theta)*math.cos(alpha),math.sin(theta)*math.cos(alpha),math.sin(alpha)))
                d=-hdir
                right=d.cross(Vector((0,0,1))).normalized()
                up=right.cross(d).normalized()
                ext=span(xyz,right,up);twig=span(local,right,up)
                x0,y0,x1,y1=ext
                for framing_mode in ("geometric_join","extra_wood_context"):
                    # Pod stays full length. Allocate wood-side room by moving the camera aim,
                    # not the plant, using only original local woody vertices.
                    with_wood=.38 if framing_mode=="geometric_join" else .63
                    context_lo_x=x0+with_wood*(min(x0,twig[0])-x0)
                    context_lo_y=y0+with_wood*(min(y0,twig[1])-y0)
                    context_hi_x=x1+with_wood*(max(x1,twig[2])-x1)
                    context_hi_y=y1+with_wood*(max(y1,twig[3])-y1)
                    aimx=.5*(context_lo_x+context_hi_x);aimy=.5*(context_lo_y+context_hi_y)
                    aspect=560/690
                    h=max(.205,
                          2*max(aimy-y0,y1-aimy)/.88,
                          2*max(aimx-x0,x1-aimx)/(.88*aspect),
                          (context_hi_y-context_lo_y)/.955,
                          (context_hi_x-context_lo_x)/(.955*aspect))
                    aim=contact+right*aimx+up*aimy
                    detail={"mode":framing_mode,"side":side,"yaw_from_real_broadside_deg":yaw,"view_elevation_deg":elevation,
                            "prospective_window_height_m":h,"aim_xyz":list(aim),"falloff_direction_source":"real native shell panel covariance",
                            "origin_registered_to_real_bark_contact":list(contact)}
                    if h>.30:
                        mismatch_tally["not_enough_resolution_for_measured_geometry"]+=1
                        results.append({**detail,"qualified":False,"withheld_without_rays":"height exceeds .30 m useful detail window"})
                        continue
                    w=h*aspect
                    camera=aim+hdir*.78
                    pod_norm=[((right.dot(q-aim)/w)+.5,(up.dot(q-aim)/h)+.5) for q in xyz]
                    margin=min(min(a[0] for a in pod_norm),min(a[1] for a in pod_norm),
                               1-max(a[0] for a in pod_norm),1-max(a[1] for a in pod_norm))
                    contact_uv=(right.dot(contact-aim),up.dot(contact-aim))
                    hits={q["name"]:0 for q in rows};seat={POD:0,HOST:0}
                    for i in range(76):
                        for j in range(96):
                            x=(i+.5-38)/76*w
                            y=(j+.5-48)/96*h
                            hit,_,face,_=b.ray_cast(camera+right*x+up*y,d,4)
                            if hit is None:continue
                            n=owners[face];hits[n]+=1
                            # Additional safety: some directional view of both real surfaces close to the proven joint.
                            if n in seat and math.hypot(x-contact_uv[0],y-contact_uv[1])<=.014 and (hit-contact).length<=.032:
                                seat[n]+=1
                    checks={
                        "full_pod_edge_margin":{"value":margin,"minimum":.055},
                        "pod_first_hits":{"value":hits[POD],"minimum":118},
                        "host_first_hits":{"value":hits[HOST],"minimum":110},
                        "upstream_and_arm_first_hits":{"value":hits[UPSTREAM]+hits[ARM],"minimum":70},
                        "localised_bark_side_of_connection_first_hits":{"value":seat[HOST],"minimum":2},
                        "localised_pod_side_of_connection_first_hits":{"value":seat[POD],"minimum":2},
                    }
                    for k in checks.values():k["pass"]=k["value"]>=k["minimum"]
                    # Original four simultaneous thresholds are preserved literally. The two connection guards tighten them.
                    qualified=margin>=.055 and hits[POD]>=118 and hits[HOST]>=110 and hits[UPSTREAM]+hits[ARM]>=70
                    qualified=qualified and seat[HOST]>=2 and seat[POD]>=2
                    results.append({**detail,"proposed_camera_position_xyz":list(camera),"safe_actual_pod_full_margin":margin,
                                    "bounded_geometry_first_hit_checks":checks,"qualified":qualified})
    req(len(results)==24,"bounded alternate camera family unexpectedly changed")
    print("F978_ADAPTIVE_COMPOSITION_DIAGNOSTICS",json.dumps({
        "chosen_hypothesis":"native broadside plus verified contact-aware portrait framing",
        "number_of_original_proximal_polygon_index_pairs":len(prox),"plan_bounds":mismatch_tally,
        "diagnostic_not_a_render_or_full_canopy":True,"scouts":results,
    },ensure_ascii=False,separators=(",",":")),flush=True)
    return results

def main(out):
    source=Path(bpy.data.filepath).resolve(strict=True)
    req(source.stat().st_size==104719949 and sha(source)==MASTER and bpy.app.version==(4,3,2)
        and sha(bpy.app.binary_path)==BIN,"wrong exact Wisteria R10 or signed Blender")
    req(not out.exists() and out.parent.is_dir(),"fresh output only")
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s
    req((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1092,30,1.0),"native authored clock differs")
    cameras=sorted((o.name,o.data.name) for o in s.objects if o.type=="CAMERA")
    req(len(cameras)==76,"native camera universe differs")
    orig=s.objects[POD]
    req(orig.data.name=="arm0.side0.shoot0__n2__pod__9.001" and orig.parent.name=="Shoulder 0 · support pivot"
        and orig["Grain · floral axis"]==AXIS and orig["Grain · variation id"]==2
        and orig["Grain · open"]==975 and orig["Grain · transfer"]==993,"different original pod lineage")
    s.frame_set(DATE)
    req(s.frame_current==DATE and s.frame_subframe==0 and s.camera.name=="20 · Wisteria | full specimen","different date/binding")
    dg=bpy.context.evaluated_depsgraph_get();layer=bpy.context.view_layer
    graph={o.original.name for o in dg.objects}
    def light(o):
        e=o.evaluated_get(dg)
        return o.name in graph and not e.hide_render and not e.hide_viewport and o.visible_get(view_layer=layer)
    leaves=sorted((a for a in s.objects if LEAF.fullmatch(a.name)),key=lambda x:x.name)
    req(len(leaves)==7 and not any(light(a) for a in leaves),"actual selected shoot is not locally leafless")
    req(not light(s.objects[AXIS]) and not light(s.objects["Grain · spent shell 02"]),"wrong flowering or already transferred phase")
    rows=[]
    for n in (HOST,UPSTREAM,ARM,POD,*SEEDS):
        a=s.objects[n]
        req(light(a) and a.type in {"CURVE","MESH"},"required exact native actor absent: "+n)
        rows.append(row(a,dg,"native seed" if n in SEEDS else "native retained pod" if n==POD else "native branch",rich=n==POD))
    pool={r["name"]:r for r in rows}; pod=pool[POD];host=pool[HOST]
    req(len(pod["xyz"])==7272 and len(pod["faces"])==6297 and pod["vertex_world_sha256"]==POD_COORDS
        and host["vertex_world_sha256"]==SHOOT_COORDS,"native f978 world coordinates disagree with independent R12 publication")
    seed_digests={n:{"expected":k,"actual":pool[n]["vertex_local_sha256"]} for n,k in zip(SEEDS,SEED_COORDS)}
    req(all(x["expected"]==x["actual"] for x in seed_digests.values()),
        "original seed geometry identity differs: "+json.dumps(seed_digests,ensure_ascii=False,sort_keys=True))
    req({"Grain · Outer velvet","Grain · Papery lining","Grain · Dry rim","Grain · Short pile"}<=set(pod["materials"]),
        "native dry pod anatomy face partitions differ")
    tp,th=bvh(pod),bvh(host)
    near=sorted(th.find_nearest(Vector(p))[3]*1000 for p in pod["xyz"])
    axis,length,mid=axis_profile(pod);top=max(q[2] for q in pod["xyz"])
    req(.15345<=length<=.15378 and axis.z<-.88 and near[0]<.055 and near[4]<.18,"not the real original hanging dry-pod pose")
    pairs=tp.overlap(th);prox=[]
    for i,j in pairs:
        heights=[pod["xyz"][k][2] for k in pod["faces"][i]]
        if min(heights)<top-.034:continue
        prox.append({"pod_face":i,"host_face":j,"pod_original_slot":pod["materials"][pod["face_material_indices"][i]],
                     "mm_below_highest_actual_pod_mesh":1000*(top-statistics.mean(heights))})
    req(len(prox)>=2,
        f"hard proximal overlap not established; keep older proximity evidence only (all={len(pairs)} proximal={len(prox)})")
    cams=scout(rows,pod,mid,prox)
    req(any(q["qualified"] for q in cams),"no selected-scope readable original pod and woody context under bounded framing")
    req(sha(source)==MASTER and cameras==sorted((o.name,o.data.name) for o in s.objects if o.type=="CAMERA"),"immutable root changed")
    d={"schema":"anuxeve.wisteria.r20.retained-pod.exact-f978.v1","original_master":MASTER,"original_frame":DATE,
       "original_scene":SCENE,"independent_native_r12_reference_path":REFERENCE,
       "native_season_claim":"one local leafless trained shoot, not whole canopy or actual weather",
       "source_pod":POD,"source_host":HOST,"same_native_flower_axis_inactive":AXIS,
       "exact_absent_local_leaves":[a.name for a in leaves],"exact_original_pod_major_extent_m":length,"pod_axis_down_world":list(axis),
       "bark_vertex_clearance_first_fifth_mm":near[0:5:4],"total_actual_pod_host_surface_pairs":len(pairs),
       "real_proximal_pod_contact_pairs":prox,"native_seed_geometry_retained_without_seed_visibility_claim":True,
       "readonly_no_camera_edit_no_save_no_render":True,"scope_exact_selected_meshes":rows,
       "scouted_detached_view_not_full_scene_or_beauty":cams}
    raw=json.dumps(d,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
    req(len(raw)<12000000 and sum(len(r["xyz"]) for r in rows)<35000,"scope budget exceeded")
    with out.open("xb") as f:f.write(raw)
    print("R20_WISTERIA_EXACT_RETAINED_POD_F978",len(rows),length,len(prox),sum(p["qualified"] for p in cams),len(raw),sha(out),flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    req(len(args)==1,"pass fresh detached output JSON")
    main(Path(args[0]))
