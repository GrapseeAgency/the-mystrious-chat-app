"""Single original f683 closed-bud gate against exact f699/f726 matched native geometry."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import re,json,sys,statistics,hashlib,struct,math
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BIN="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SCENE="Ochiba • Japanese wisteria"
STEM="A · arm2.side2.shoot1"
AXIS=STEM+"__n6__raceme__9"
NODE=STEM+"__n6__leaf__9"
EARLY_STEM="A · arm2.side2"
FRAME=683
DATES=range(681,735)
BASE="7af1ba1e0fc0c3223eb2bfe4045e5d0859314b395b158e946331249e7eff91fb"
PARTIAL="17219eb1701d1b65153d131c8846c9756bf1f3939365eefb0583efdd0716c177"
FLORET=re.compile(re.escape(AXIS)+r"__fl([0-9]+)$")
LEAF=re.compile(re.escape(STEM)+r"__n([0-6])__leaf__9$")
LENS={"provenance":"Yuragi historical optical cut, never assumed current R10 optical acceptance",
      "position":[-2.2015950679779053,-1.2622123956680298,4.78386116027832],
      "quaternion":[.7299973368644714,.6833212971687317,.009062301367521286,.00968132633715868],
      "ortho_vertical":.4660564613342285,"intended_frame_size":[622,740]}

def require(yes,why):
    if not yes:raise RuntimeError(why)

def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def geometry_hash(v,f):
    h=hashlib.sha256()
    for x in v:h.update(struct.pack("<3f",*x))
    for face in f:h.update(struct.pack(f"<{len(face)+1}I",len(face),*face))
    return h.hexdigest()

def curve_for(o):
    keys=o.data.shape_keys
    if keys is None or keys.animation_data is None or keys.animation_data.action is None:
        return None
    k=keys.key_blocks.get("In bud")
    if k is None:return None
    track=keys.animation_data.action.fcurves.find(k.path_from_id("value"))
    return (k,track) if track is not None else None

def crosses(track):
    old=track.evaluate(681)
    out=[]
    for step in range(1,(734-681)*4+1):
        right=681+step*.25
        now=track.evaluate(right)
        if old>.5>=now:
            lo,hi=right-.25,right
            for j in range(18):
                m=(lo+hi)*.5
                if track.evaluate(m)>.5:lo=m
                else:hi=m
            out.append((lo+hi)*.5)
        old=now
    return out

def parents(o):
    r=[];p=o.parent
    while p is not None:
        require(len(r)<24 and p.name not in r,"parent loop or too deep")
        r.append(p.name);p=p.parent
    return r

def row(o, dg, role):
    e=o.evaluated_get(dg)
    g=e.to_mesh(preserve_all_data_layers=False)
    try:
        v=[list(e.matrix_world @ u.co) for u in g.vertices]
        f=[list(u.vertices) for u in g.polygons]
        require(v and f and all(math.isfinite(k) and abs(k)<12 for p in v for k in p),f"invalid exact mesh: {o.name}")
        mats=[]
        for m in g.materials:
            require(m is not None,f"empty assigned material: {o.name}")
            nt=m.node_tree if m.use_nodes else None
            mats.append({"name":m.name,
                         "original_linear_viewport_rgba":list(m.diffuse_color),
                         "transmission_node_count":sum(n.type=="BSDF_TRANSLUCENT" for n in nt.nodes) if nt else 0})
        return {"name":o.name,"role":role,"original_data":o.data.name,"parent_chain":parents(o),
                "xyz":v,"faces":f,"smooth":[bool(p.use_smooth) for p in g.polygons],
                "face_slot":[p.material_index for p in g.polygons],"materials":mats,
                "geometry_sha256":geometry_hash(v,f),
                "world_origin":list(e.matrix_world.translation)}
    finally:e.to_mesh_clear()

def tree(r):
    return BVHTree.FromPolygons([Vector(p) for p in r["xyz"]],r["faces"],epsilon=0.0)

def clearance(r,t,selected=None):
    coords=r["xyz"] if selected is None else [r["xyz"][i] for i in selected]
    ds=sorted(t.find_nearest(Vector(p))[3]*1000 for p in coords)
    return {"closest_mm":ds[0],"fifth_mm":ds[min(4,len(ds)-1)],"median_mm":statistics.median(ds),"within_2_5mm":sum(d<=2.5 for d in ds)}

def floret_station(r,axon,centres):
    near=sorted((axon.find_nearest(Vector(p)) for p in r["xyz"]),key=lambda h:h[3])[:5]
    require(len(near)==5,"no valid floret tissue for locating real station")
    p=sum((h[0] for h in near),Vector())/len(near)
    best=(math.inf,0);length=0
    for a,b in zip(centres,centres[1:]):
        ab=b-a;d=ab.length
        if d<=1e-7:continue
        t=max(0,min(1,(p-a).dot(ab)/(d*d)))
        result=((p-(a+ab*t)).length,length+d*t)
        if result<best:best=result
        length+=d
    return best[1]

def normalized_chords(r):
    """Topology-indexed actual evaluated tissue, invariant to rigid transform and uniform scale."""
    p=[Vector(v) for v in r["xyz"]]
    require(len(p)>=100,"missing exact floret surface evidence")
    w=[(p[i]-p[(i+s)%len(p)]).length for i in range(0,len(p),4) for s in (7,17,29,53,89,131,191)]
    norm=math.sqrt(sum(a*a for a in w)/len(w))
    require(norm>.00001,"degenerate evaluated floret at native date")
    return [v/norm for v in w],norm

def difference(a,b):
    require(a["faces"]==b["faces"] and a["face_slot"]==b["face_slot"] and a["original_data"]==b["original_data"],
            "earlier and later floret do not have the same native authoring geometry lineage")
    A,ale=normalized_chords(a);B,ble=normalized_chords(b)
    require(len(A)==len(B),"native shape comparison count changed")
    return {"normalised_intrinsic_rms_delta":math.sqrt(sum((x-y)**2 for x,y in zip(A,B))/len(A)),
            "earlier_to_later_chord_rms_ratio":ale/ble,
            "earlier_native_geometry_sha256":a["geometry_sha256"],"later_native_geometry_sha256":b["geometry_sha256"]}

def living_leaf_signals(o,dg):
    """Original data provenance only: do not treat asset display green as actual f683 pigmentation."""
    e=o.evaluated_get(dg)
    mesh=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
    try:
        colors=[]
        for layer in mesh.color_attributes:
            if len(layer.data)==0:continue
            values=[tuple(x.color) for x in layer.data]
            colors.append({"name":layer.name,"type":layer.data_type,"domain":layer.domain,"count":len(values),
                           "range_original_linear":[[min(v[i] for v in values),max(v[i] for v in values)] for i in range(4)]})
        original_nodes={}
        for slot in e.material_slots:
            m=slot.material
            if m is None or not m.use_nodes:continue
            n=m.node_tree.nodes
            original_nodes[m.name]={
                "object_color_output_linked":any(x.type=="OBJECT_INFO" and x.outputs.get("Color") and x.outputs["Color"].is_linked for x in n),
                "named_attribute_reads":[(x.name,x.attribute_name) for x in n if x.type=="ATTRIBUTE"],
                "named_vertex_color_reads":[(x.name,x.layer_name) for x in n if x.type=="VERTEX_COLOR"],
                "color_ramps_original_linear":[(x.name,[(v.position,list(v.color)) for v in x.color_ramp.elements])
                                               for x in n if x.type=="VALTORGB"]}
        return {"original_evaluated_object_rgba":list(e.color),"original_colour_attributes":colors,
                "original_shader_signals_not_yet_an_exact_native_color_render":original_nodes}
    finally:e.to_mesh_clear()

def run(out,baseline_path,partial_path):
    require(sha(baseline_path)==BASE,"wrong verified exact f726 native comparison extraction")
    baseline=json.loads(baseline_path.read_bytes())
    require(baseline["frame"]==726 and baseline["master_sha256"]==MASTER and baseline["actor"]==AXIS,
            "baseline is not the same immutable original R10 n6 raceme")
    baseline_actor={r["name"]:r for r in baseline["actors"]}
    require(sha(partial_path)==PARTIAL,"wrong exact f699 original partial stage")
    partial=json.loads(partial_path.read_bytes())
    require(partial["frame"]==699 and partial["master_sha256"]==MASTER and partial["actor"]==AXIS and
            partial["earlier_to_later_native_evidence"]["actual_native_earlier_open_counts_by_tier"]==[5,1,0],
            "f699 is not the authentic matched intermediate native witness")
    partial_actor={r["name"]:r for r in partial["actors"]}
    base_order=baseline["original_clock_evidence"]["base_to_tip_actual_actor_names"]
    require(len(base_order)==15,"published qualifying original control set differs")
    m=Path(bpy.data.filepath).resolve(strict=True)
    require(m.stat().st_size==104719949 and sha(m)==MASTER,"wrong exact R10 master")
    require(bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==BIN,"wrong signed Blender")
    require(not out.exists() and out.parent.is_dir(),"choose a new output file")
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s
    require((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1092,30,1.0),"wrong immutable timeline")
    require(any(x.frame==686 and x.name=="Raceme extension" for x in s.timeline_markers) and
            any(x.frame==681 and x.name=="Rolled silk" for x in s.timeline_markers) and
            any(x.frame==684 and x.name=="Lanterns" for x in s.timeline_markers),"wrong authored dates")
    root=s.objects[STEM];axis=s.objects[AXIS];upstream=s.objects[EARLY_STEM]
    group=sorted([o for o in s.objects if FLORET.fullmatch(o.name)],key=lambda o:int(FLORET.fullmatch(o.name)[1]))
    require(len(group)>=12 and len(group)<=60 and all(AXIS in parents(o) for o in group),"native n6 floret membership differs")
    # Phase history is read off native animation curves; only the representative .blend date is evaluated.
    clocks={}
    for o in group:
        if (c:=curve_for(o)) is not None:
            pts=crosses(c[1])
            if len(pts)==1:clocks[o.name]=(c[1],pts[0])
    require(set(clocks)==set(base_order),"earlier candidate has lost the exact baseline clock cohort")
    s.frame_set(FRAME)
    require(s.frame_current==FRAME and s.frame_subframe==0,"wrong evaluated sampling date")
    dg=bpy.context.evaluated_depsgraph_get();layer=bpy.context.view_layer
    graph={o.original.name for o in dg.objects}
    def live(o):
        e=o.evaluated_get(dg)
        return o.name in graph and not e.hide_viewport and not e.hide_render and o.visible_get(view_layer=layer)
    require(all(live(o) for o in (root,axis,upstream)),"raceme or real trunk candidate is not native live")
    ra=row(axis,dg,"native pendant axis");rb=row(root,dg,"native same-shoot woody host");rp=row(upstream,dg,"native upstream branch")
    require(len(ra["xyz"])==65,"historical source's actual 13×5 native axis ring topology differs")
    centres=[sum([Vector(v) for v in ra["xyz"][i:i+5]],Vector())/5 for i in range(0,65,5)]
    length=sum((p-q).length for p,q in zip(centres,centres[1:]))
    vertical=centres[0].z-centres[-1].z
    require(.090<=length<=.6 and .080<=vertical<=.6,
            f"no visually useful original pendant cluster at authored f683 (axis length={length:.5f}m, drop={vertical:.5f}m); hold instead of substitute date")
    bark=tree(rb);live_axis=tree(ra)
    collar=clearance(ra,bark,range(15))
    collar["actual_triangle_overlaps"]=len(live_axis.overlap(bark))
    require(collar["actual_triangle_overlaps"]>=2 or (collar["fifth_mm"]<=2.5 and collar["within_2_5mm"]>=7),
            f"original native collar/host not connected at the actual date: {collar}")
    shown=[]
    for o in group:
        if not live(o):continue
        r=row(o,dg,"native original floret")
        d=clearance(r,live_axis)
        d["actual_triangle_overlaps"]=len(tree(r).overlap(live_axis))
        r["axis_attachment_geometry"]=d
        r["seat_along_actual_axis_m"]=floret_station(r,live_axis,centres)
        if o.name in clocks:
            k=o.evaluated_get(dg).data.shape_keys or o.data.shape_keys
            r["original_closed_shape_value_evaluated"]=float(k.key_blocks["In bud"].value)
            require(abs(r["original_closed_shape_value_evaluated"]-clocks[o.name][0].evaluate(FRAME))<.001,
                    f"native shape original/evaluated control discrepancy: {o.name}")
        shown.append(r)
    require(len(shown)>=12 and sum(r["axis_attachment_geometry"]["actual_triangle_overlaps"]>0 or
                                 r["axis_attachment_geometry"]["fifth_mm"]<=2.5 for r in shown)>=math.ceil(.70*len(shown)),
            "cannot represent geometrically convincing native florets on their own axis")
    active_leaf=[o for o in s.objects if LEAF.fullmatch(o.name) and o.parent and o.parent.name.startswith("Shoulder ") and live(o)]
    active_leaf.sort(key=lambda o:int(LEAF.fullmatch(o.name)[1]),reverse=True)
    leaves=[]
    for o in active_leaf[:2]:
        r=row(o,dg,"native compound leaf on verified same shoot")
        require(any("Leaf midrib" in x["name"] for x in r["materials"]),
                f"no real compound leaf mesh material lineage: {o.name}")
        r["earlier_native_leaf_pigment_signals"]=living_leaf_signals(o,dg)
        r["same_shoot_seed_geom"]=clearance(r,bark)
        r["same_shoot_seed_geom"]["actual_triangle_overlaps"]=len(tree(r).overlap(bark))
        leaves.append(r)
    require(bool(leaves) and any(r["name"]==NODE and (r["same_shoot_seed_geom"]["actual_triangle_overlaps"]>0 or
               r["same_shoot_seed_geom"]["fifth_mm"]<=2.5) for r in leaves),
            "same exact node compound leaf and supporting birth point are not physically visible")
    was=baseline["original_clock_evidence"]["original_curve_states_by_frame"]
    require(was[str(FRAME)]==[0,0,0,0] and was["699"]==[5,1,0,6] and was["726"]==[5,5,5,15],
            "published opening controls don't witness this exact proposed comparison")
    early={r["name"]:r for r in shown}
    require(set(base_order)<=set(early),"not all 15 established floret identities are also physically evaluated in the earlier spike")
    by_actual={}
    for n in base_order:
        by_actual[n]={"evaluated_f683_closed":early[n]["original_closed_shape_value_evaluated"],
                      "evaluated_f699_closed":partial_actor[n]["original_closed_shape_value_evaluated"],
                      "evaluated_f726_closed":baseline_actor[n]["original_closed_shape_value_evaluated"],
                      "actual_intrinsic_shape_f683_to_f699":difference(early[n],partial_actor[n]),
                      "actual_intrinsic_shape_f683_to_f726":difference(early[n],baseline_actor[n])}
    group=(base_order[:5],base_order[5:10],base_order[10:])
    open_counts=[[sum(by_actual[n][f"evaluated_f{f}_closed"]<=.5 for n in g) for g in group] for f in (683,699,726)]
    require(open_counts==[[0,0,0],[5,1,0],[5,5,5]],"actual same-cluster 3-stage opening matrix differs")
    medians=[statistics.median(by_actual[n]["actual_intrinsic_shape_f683_to_f699"]["normalised_intrinsic_rms_delta"] for n in g) for g in group]
    require(medians[0]>=.085,
            f"control labels are all closed but actual proximal floret mesh difference too small ({medians})")
    pale=next(r for r in leaves if r["name"]==NODE)
    leaf_compared={str(r["frame"]):[x["geometry_sha256"] for x in r["actors"] if x["name"]==NODE] for r in (baseline,partial)}
    require(all(len(keys)==1 for keys in leaf_compared.values()),"same node leaf missing in published intermediate/full studies")
    chrono={"baseline_geometry_sha256":BASE,"partial_geometry_sha256":PARTIAL,"actual_native_frames":[683,699,726],
            "actual_native_open_counts_for_tracked_floret_tiers":open_counts,
            "actual_native_tier_median_intrinsic_mesh_delta_f683_to_f699":medians,
            "original_station_order_from_exact_f726_axis_geometry":base_order,
            "actual_same_actor_shape_comparisons":by_actual,"same_exact_original_leaf_node":NODE,
            "actual_native_leaf_geometry_sha256_f683":pale["geometry_sha256"],"matched_native_leaf_later_hashes":leaf_compared,
            "pigment_is_not_concluded_from_later_study_materials":True}
    require(sha(m)==MASTER,"original master changed")
    doc={"schema":"anuxeve.wisteria.R10.floret-watch-closed.v1",
         "master_sha256":MASTER,"scene":SCENE,"frame":FRAME,"camera_untouched":s.camera.name,
         "historical_lens_as_reference_only":LENS,"actor":AXIS,"original_native_host":STEM,"upstream":EARLY_STEM,
         "preferred_same_node_leaf":NODE,"same_node_leaf_active":any(r["name"]==NODE for r in leaves),
         "native_visible_same_shoot_leaf_ids":[r["name"] for r in leaves],"native_raxis_len_m":length,
         "native_raxis_hang_m":vertical,"axis_to_host_contact":collar,"earlier_to_later_native_evidence":chrono,
         "actors":[rp,rb,ra,*shown,*leaves]}
    raw=json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
    require(len(raw)<9000000 and sum(len(x["xyz"]) for x in doc["actors"])<70000,"bounded representative payload exceeded")
    with out.open("xb") as f:f.write(raw)
    print("EARLIEST_ORIGINAL_SPRAY_F683",len(shown),len(leaves),round(length,5),round(vertical,5),
          collar,open_counts,medians,len(raw),sha(out),flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==3,"pass exact f726 and f699 native comparison payloads and a new detached geometry output")
    run(Path(args[2]),Path(args[0]),Path(args[1]))
