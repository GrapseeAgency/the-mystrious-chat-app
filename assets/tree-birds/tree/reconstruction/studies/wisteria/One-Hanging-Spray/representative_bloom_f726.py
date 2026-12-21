"""Read-only one-pose R10 gate: same native Wisteria n6 raceme, original branch and exact leaf lineage."""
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
FRAME=726
DATES=range(681,735)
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

def station_summary(base_to_tip, crossings):
    cut=len(base_to_tip)//3
    ranking={}
    for f in DATES:
        states=[curve.evaluate(f)<=.5 for _,curve in base_to_tip]
        ranking[f]=[sum(states[:cut]),sum(states[cut:-cut]),sum(states[-cut:]),sum(states)]
    t=[crossings[o.name] for o,_ in base_to_tip]
    lo=statistics.median(t[:cut]);hi=statistics.median(t[-cut:])
    require(hi-lo>=1.5,"no demonstrated base→tip opening median in existing curves")
    all_bud=[f for f,n in ranking.items() if n[-1]==0]
    mid=[f for f,n in ranking.items() if n[0]>=max(2,cut//2) and n[2]<=cut//3 and n[-1]>=cut//2]
    full=[f for f,n in ranking.items() if n[-1]>=math.ceil(.85*len(t)) and n[2]>=math.ceil(.60*cut)]
    hints={"bud_latest_control_date":max(all_bud,default=None),
           "base_open_tip_closed_control_dates":[min(mid),max(mid)] if mid else [],
           "wide_open_control_dates":[min(full),max(full)] if full else []}
    return {"base_group_median_crossing":lo,"tip_group_median_crossing":hi,"delta_frames":hi-lo,
            "adjacent_inversions":sum(y<x-1e-5 for x,y in zip(t,t[1:])),"original_curve_states_by_frame":ranking,
            "hypotheses_not_yet_native_visible":hints,"base_to_tip_actual_actor_names":[o.name for o,_ in base_to_tip]}

def run(out):
    m=Path(bpy.data.filepath).resolve(strict=True)
    require(m.stat().st_size==104719949 and sha(m)==MASTER,"wrong exact R10 master")
    require(bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==BIN,"wrong signed Blender")
    require(not out.exists() and out.parent.is_dir(),"choose a new output file")
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s
    require((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1092,30,1.0),"wrong immutable timeline")
    require(any(x.frame==686 and x.name=="Raceme extension" for x in s.timeline_markers) and
            any(x.frame==FRAME and x.name=="Bloom" for x in s.timeline_markers),"wrong authored dates")
    root=s.objects[STEM];axis=s.objects[AXIS];upstream=s.objects[EARLY_STEM]
    group=sorted([o for o in s.objects if FLORET.fullmatch(o.name)],key=lambda o:int(FLORET.fullmatch(o.name)[1]))
    require(len(group)>=12 and len(group)<=60 and all(AXIS in parents(o) for o in group),"native n6 floret membership differs")
    # Phase history is read off native animation curves; only the representative .blend date is evaluated.
    clocks={}
    for o in group:
        if (c:=curve_for(o)) is not None:
            pts=crosses(c[1])
            if len(pts)==1:clocks[o.name]=(c[1],pts[0])
    require(len(clocks)>=12,"not enough native In-bud clock controls; withhold sequence")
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
    require(.12<=length<=.6 and .07<=vertical<=.6,"no physically recognizable original pendant profile at f726")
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
        r["same_shoot_seed_geom"]=clearance(r,bark)
        r["same_shoot_seed_geom"]["actual_triangle_overlaps"]=len(tree(r).overlap(bark))
        leaves.append(r)
    # No fake foliage: if this cluster has none at this date, retain the negative result.
    by_real_seat={r["name"]:r["seat_along_actual_axis_m"] for r in shown}
    ordered=sorted(((o,clocks[o.name][0]) for o in group if o.name in clocks and o.name in by_real_seat),
                   key=lambda t:(by_real_seat[t[0].name],t[0].name))
    require(len(ordered)>=12 and by_real_seat[ordered[-1][0].name]-by_real_seat[ordered[0][0].name]>=.08,
            "not enough physically ordered original floret stations")
    chrono=station_summary(ordered,{n:a[1] for n,a in clocks.items()})
    require(sha(m)==MASTER,"original master changed")
    doc={"schema":"anuxeve.wisteria.R10.floret-watch-representative.v1",
         "master_sha256":MASTER,"scene":SCENE,"frame":FRAME,"camera_untouched":s.camera.name,
         "historical_lens_as_reference_only":LENS,"actor":AXIS,"original_native_host":STEM,"upstream":EARLY_STEM,
         "preferred_same_node_leaf":NODE,"same_node_leaf_active":any(r["name"]==NODE for r in leaves),
         "native_visible_same_shoot_leaf_ids":[r["name"] for r in leaves],"native_raxis_len_m":length,
         "native_raxis_hang_m":vertical,"axis_to_host_contact":collar,"original_clock_evidence":chrono,
         "actors":[rp,rb,ra,*shown,*leaves]}
    raw=json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
    require(len(raw)<9000000 and sum(len(x["xyz"]) for x in doc["actors"])<70000,"bounded representative payload exceeded")
    with out.open("xb") as f:f.write(raw)
    print("REPRESENTATIVE_SPRAY_F726",len(shown),len(leaves),round(length,5),round(vertical,5),
          collar,chrono["delta_frames"],chrono["hypotheses_not_yet_native_visible"],len(raw),sha(out),flush=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==1,"pass a new detached geometry output")
    run(Path(args[0]))
