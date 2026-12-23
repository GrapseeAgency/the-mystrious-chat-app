"""V2 single-pass, read-only original f726 whole-bloom admission for an approved native caller.

This is an importable stage seam, not a launcher. It imports mathutils only from
the caller's signed runtime; it never opens, frame-sets, saves or renders a file.
"""
from collections import Counter, defaultdict
import hashlib
import json
import math
import time
import re
from pathlib import Path

FRAME=726
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
RUNTIME="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
ROLES="0f7a05862b88af46395c4e084a92d63fa458dd12c0fc5e9d3728320398c69734"
CAMERA="9896c15a8944417960339a138213a0b5401a41f4b1ccea52f5eaaa6f9bc42ef9"
HIDE="2a8b93907d07ad742efef99db9f8404a7ba6b558d7836a58444a6f0fbd72570c"
SCENE="Ochiba • Japanese wisteria"
SWEEP="Sweep · hide this for transparent film"
LOGICAL=224*2**20
NOVEL_DECODED=128*2**20
PACKED=42*2**20
ROWS_MAX=12000
VERTICES_MAX=3600000
TRIANGLES_MAX=6500000
RASTER=(768,1366)
ROLE_FIRST_HIT_GRID=(92,112)
SHOULDERS={f"Shoulder {i} · support pivot":i for i in range(6)}

class Hold(RuntimeError):
    pass

def need(ok,message):
    if not ok:raise Hold(message)

def digest(path, limit):
    path=Path(path);st=path.stat()
    need(path.is_file() and not path.is_symlink() and 0<st.st_size<=limit,"unexpected immutable source file")
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def typed_mesh_bytes(vertices,corners,faces,uv_layers):
    """Exact payload cost of six prior component-bank arrays and listed UVs."""
    need(all(type(v) is int for v in (vertices,corners,faces,uv_layers)),"invalid evaluated dimensions")
    need(0<vertices<=VERTICES_MAX and 0<faces and 3*faces<=corners and 0<=uv_layers<=16,"unsupported mesh dimensions")
    triangles=corners-2*faces
    return 12*vertices+16*corners+16*triangles+4*faces+8*corners*uv_layers,triangles

def close_matrix(m):
    flat=[float(k) for r in m for k in r]
    need(len(flat)==16 and all(math.isfinite(x) for x in flat),"nonfinite native matrix")
    return flat

def ancestry(orig):
    chain=[];p=orig.parent
    while p:
        name=p.name_full
        need(name not in chain and len(chain)<32 and p.library is None and p.override_library is None,"invalid original ancestor")
        chain.append(name);p=p.parent
    return chain

ROSTER_SCHEMA="wisteria.r10.f726-sdna-roster.v2"
HIDE_SCHEMA="wisteria.r10.f726-sdna-hide.v2"
DECODED_MASTER="dec8e3fa03ba8aa1b2b6093822dba2b9c6556f2f2532708e8d69c2ab08793b51"
CAMERA_NAME="20 · Wisteria | full specimen"
MARKERS=["Bloom","Noda canopy"]
AXIS_COUNTS=(37,34,37,40,14,17)
CONTROLLERS={f"Yuragi · raceme load {i:02}" for i in range(1,31)}
MOD_TYPES={"NodesModifierData":"NODES","SubsurfModifierData":"SUBSURF"}
STORED_ON={"hide_camera":False,"hide_render":False,"hide_viewport":False}

def unique_fields(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,"duplicate JSON field: "+key)
        result[key]=value
    return result

def reject_constant(token):
    raise Hold("nonfinite source JSON: "+token)

def read_pinned(path,hexdigest,length):
    p=Path(path)
    need(p.is_file() and not p.is_symlink() and p.stat().st_size==length,
         "unexpected exact source sidecar length: "+p.name)
    with p.open("rb") as fp:raw=fp.read(length+1)
    need(len(raw)==length and hashlib.sha256(raw).hexdigest()==hexdigest,
         "source sidecar digest mismatch: "+p.name)
    return json.loads(raw,object_pairs_hook=unique_fields,parse_constant=reject_constant)

def unique_rows(rows,key,count,title):
    need(isinstance(rows,list) and len(rows)==count,"wrong "+title+" row count")
    out={}
    for r in rows:
        n=r[key]
        need(isinstance(n,str) and bool(n) and n not in out,"duplicate or undefined "+title+" identity")
        out[n]=r
    return out

def routes(path,parents):
    need(isinstance(path,list) and 1<len(path)<16 and path[0]=="Scene Collection"
         and isinstance(parents,list) and len(parents)<32
         and all(isinstance(n,str) and n for n in path+parents)
         and len(set(path))==len(path) and len(set(parents))==len(parents),
         "invalid original collection or parent route")

def saved_hide(h):
    keys=h["hold_keys"];flags=h["curve_flags"]
    need(type(h["restrictflag"]) is int and h["restrictflag"]==0 and h["stored_result"]==STORED_ON,
         "source Object is not saved enabled")
    if not keys:
        need(h["visibility_action"] is None and flags=={},"unbound saved Object hide state")
        return
    need(isinstance(h["visibility_action"],str) and h["visibility_action"] and len(keys)<=64
         and set(flags)=={"hide_render","hide_viewport"}
         and all(type(i) is int and not i&((1<<4)|(1<<10)) for i in flags.values()),"unbound saved hide action")
    last=-math.inf;enabled=None
    for x,y in keys:
        need(type(x) in (int,float) and math.isfinite(x) and x>last and type(y) is int and y in (0,1),
             "saved hide key is not sorted boolean data")
        if enabled is None or x<=FRAME:enabled=y
        last=x
    need(enabled==0,"saved f726 Object hide hold did not resolve to enabled")

def compact_stack(m):
    kind,name,mode=m["type"],m["name"],m["mode"]
    need(isinstance(name,str) and name and type(mode) is int and mode in (6,7) and kind in MOD_TYPES,
         "unbound saved modifier identity")
    if kind=="NodesModifierData":
        group,n=m["node_group"],m["saved_node_count"]
        need(isinstance(group,str) and group and type(n) is int and 1<=n<=512,
             "unbound original GN modifier group")
        return (kind,group,n,None,None)
    need(m["levels"]==1 and m["render_levels"] in (1,2,3),"wrong saved Subsurf levels")
    return (kind,None,None,m["levels"],m["render_levels"])

def load_sidecars(roles,camera,hide):
    a=read_pinned(roles,ROLES,4808907);c=read_pinned(camera,CAMERA,1457);h=read_pinned(hide,HIDE,350086)
    need((a["schema"],c["schema"],h["schema"])==(ROSTER_SCHEMA,"wisteria.f726-fixed-original-camera-witness.v1",HIDE_SCHEMA)
         and all(j["frame"]==FRAME and j["master_sha256"]==MASTER and j["scene"]==SCENE
                 and j["original_camera"]==CAMERA_NAME and j["original_markers"]==MARKERS for j in (a,c,h))
         and all(j["decoded_master_sha256"]==DECODED_MASTER for j in (a,h)),
         "wrong f726 v2 source identity")
    need(tuple(c["stored_raster"])==RASTER and c["stored_pixel_aspect"]==[1.,1.],"wrong original flowering aperture")
    bloom=unique_rows(a["floral_rows"],"original_owner",6485,"floral")
    support=unique_rows(a["original_supports"],"name",35,"physical support")
    drivers=unique_rows(h["rows"],"owner",1118,"driver closure")
    need(not bloom.keys()&support.keys() and drivers.keys()<=bloom.keys()
         and h["resolved_driver_candidate_counts"]=={"object_stored_enabled":1118},"wrong exact authored owner join")
    table=a["exact_saved_modifier_stack_table"]
    need(isinstance(table,list) and len(table)==9,"wrong original modifier stack table")
    stack_keys=[tuple(compact_stack(m) for m in seq) for seq in table]
    roles_count=Counter(); axis_count=Counter(); floret_mesh=set(); child_count=Counter(); modifier_count=Counter()
    for n,r in bloom.items():
        roles_count[r["role"]]+=1
        parent=r["parent_chain"]
        routes(r["exact_direct_scene_collection"],parent); saved_hide(r["hide"])
        sh=[SHOULDERS[q] for q in parent if q in SHOULDERS]
        need(len(sh)==1 and sh[0]==r["shoulder"] and isinstance(r["geometry"],str) and r["geometry"],
             "unbound original floral geometry/shoulder")
        i=r["saved_geometry_modifier_stack"]
        need(type(i) is int and i in range(len(table)),"invalid original modifier stack reference")
        for entry in stack_keys[i]:modifier_count[(r["role"],*entry)]+=1
        if r["role"]=="floret":
            axis=bloom.get(parent[0])
            need(axis is not None and axis["role"]=="raceme_axis" and axis["parent_chain"]==parent[1:]
                 and axis["shoulder"]==r["shoulder"] and r["geometry"]=="Corolla • "+n and r["geometry"] not in floret_mesh,
                 "wrong exact floret geometry or raceme parent")
            floret_mesh.add(r["geometry"]);child_count[parent[0]]+=1
        else:
            need(r["role"]=="raceme_axis" and parent[0] in SHOULDERS,"unbound original raceme shoulder")
            axis_count[sh[0]]+=1
    need(roles_count=={"floret":6306,"raceme_axis":179} and len(child_count)==179 and len(floret_mesh)==6306
         and tuple(axis_count[i] for i in range(6))==tuple(a["axis_counts_by_shoulder"])==AXIS_COUNTS,
         "wrong original floral population/shoulder ownership")
    supplied_mods={}
    for row in a["actual_saved_floral_modifier_counts"]:
        key=tuple(row[k] for k in ("role","kind","group","nodes","levels","render_levels"))
        need(key not in supplied_mods,"ambiguous original modifier census");supplied_mods[key]=row["count"]
    need(dict(modifier_count)==supplied_mods,"original modifier stack census drift")
    need(Counter(r["role"] for r in support.values())=={"cedar":32,"braid":3},"missing original cedar or braid identity")
    for r in support.values():
        routes(r["path"],r["parents"]); saved_hide(r["hide"])
        need(len(r["geometry_id"])==2 and r["geometry_id"][0]=="Mesh" and bool(r["geometry_id"][1]),"unbound support mesh")
    inputs=set()
    for n,r in drivers.items():
        expr=r["saved_expression"]
        need(bloom[n]["role"]=="floret" and r["authored_hide_state"]=="object_stored_enabled"
             and r["sole_saved_driver_target"]=="delta_location[0]" and r["nla_present"] is False
             and r["controller"] in CONTROLLERS and r["controller_channel"]=="location[0]"
             and r["saved_translation_fmodifier_types"]==[1]
             and re.fullmatch(r"bend\s*\*\s*[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?",expr,re.I)
             and math.isfinite(float(expr.split("*")[-1])),"saved visibility/translation join drift")
        inputs.add(r["controller"])
    need(inputs==CONTROLLERS,"incomplete original load driver controller census")
    return bloom,support,c,drivers,table

def original_visibility_binding(orig,reference,driver,objects):
    ad=orig.animation_data
    hide=reference["hide"]
    if hide["visibility_action"] is not None:
        need(ad is not None and ad.action is not None and ad.action.name_full==hide["visibility_action"]
             and ad.action.library is None and ad.action.override_library is None,
             "original Object visibility action changed")
    if ad:
        need(not ad.nla_tracks,"original Object gained an NLA track")
    ds=list(ad.drivers) if ad else []
    if driver is None:
        need(not ds,"unexpected driver on selected original Object")
        return
    need(len(ds)==1 and ds[0].data_path=="delta_location" and ds[0].array_index==0
         and [m.type for m in ds[0].modifiers]==["GENERATOR"],"original translation-only FCurve changed")
    d=ds[0].driver
    need(d.type=="SCRIPTED" and d.expression==driver["saved_expression"] and len(d.variables)==1,
         "original translation driver expression changed")
    v=d.variables[0]
    need(v.name=="bend" and v.type=="SINGLE_PROP" and len(v.targets)==1,"original load input kind changed")
    t=v.targets[0]; controller=objects.get(driver["controller"])
    need(controller is not None and t.id==controller and controller.type=="EMPTY"
         and controller.library is None and controller.override_library is None
         and t.data_path=="location[0]","original load input ID changed")

def original_modifier_binding(orig,expected):
    need(len(orig.modifiers)==len(expected),"ordered original floral modifier count changed")
    for x,m in zip(orig.modifiers,expected):
        need(x.name==m["name"] and x.type==MOD_TYPES[m["type"]]
             and x.show_viewport==bool(m["mode"]&1) and x.show_render==bool(m["mode"]&2)
             and x.show_in_editmode==bool(m["mode"]&4),"ordered original floral modifier flags changed")
        if x.type=="NODES":
            nt=x.node_group
            need(nt is not None and nt.name_full==m["node_group"] and nt.library is None and nt.override_library is None
                 and len(nt.nodes)==m["saved_node_count"],"original floral GN node group identity changed")
        else:
            need(x.levels==m["levels"] and x.render_levels==m["render_levels"],"original floral Subsurf levels changed")

def _path_is_bound(scene,layer,names,orig):
    col=scene.collection; ln=layer.layer_collection
    need(names and col.name==names[0] and ln.collection==col,"original direct scene collection changed")
    for name in names[1:]:
        col=col.children.get(name);ln=ln.children.get(name)
        need(col is not None and ln is not None and ln.collection==col and not ln.exclude and not ln.hide_viewport
             and not col.hide_viewport and not col.hide_render,"original layer collection not active")
    need(col.objects.get(orig.name)==orig,"original Object is not a direct collection member")

def admit(*,bp,scene,layer,dg,bound_rows,master,roles,camera,hide,deadline_monotonic,phase=None):
    """Consume all canonical evaluated geometry from the same signed depsgraph.

    bound_rows yields (token, row, original, world_matrix, evaluated_mesh,
    evaluated_mesh_pointer_or_None), following f832 exact_geometry_rows' tuple
    convention. This admission function closes that stream even on a Hold.
    The approved caller must authenticate any native Curve/Mesh self-component
    or genuinely instanced owner/carrier/PID before yielding it, with original
    scope closure and no per-stage geometry trimming; returned iterator
    StopIteration.value must be the native self-component provenance pair.
    Unknown source geometry is not admitted given the scope contract below.
    No array bytes are packed here and a budget pass is not compression proof.
    """
    from mathutils import Vector
    def check_time():
        need(time.monotonic()<deadline_monotonic,"f726 preflight deadline; no archive admitted")
    check_time()
    need(deadline_monotonic-time.monotonic()<=170 and bp.app.version==(4,3,2),"unapproved signed-runtime/preflight window")
    need(Path(bp.data.filepath).resolve()==Path(master).resolve() and Path(master).stat().st_size==104719949
         and digest(master,104719949)==MASTER and digest(bp.app.binary_path,300*2**20)==RUNTIME,"not the approved original signed source")
    need(scene.name==SCENE and scene.frame_current==FRAME and scene.frame_subframe==0.0 and dg.mode=="VIEWPORT"
         and scene.camera is not None and layer.name=="ViewLayer","not original exact f726 context")
    floral,support,c,drivers,table=load_sidecars(roles,camera,hide)
    rr=scene.render;cam=scene.camera
    need(cam.name_full==c["original_camera"] and cam.type=="CAMERA" and cam.parent is None and cam.animation_data is None
         and cam.data.animation_data is None and not cam.constraints and not cam.modifiers and not any(m.camera for m in scene.timeline_markers),
         "camera changed or separately staged")
    co=c["stored_camera"]
    need(cam.data.type=="ORTHO" and cam.data.ortho_scale==co["cam_ortho_scale"]
         and cam.data.clip_start==co["clip_start"] and cam.data.clip_end==co["clip_end"]
         and (cam.data.shift_x,cam.data.shift_y)==tuple(co["shift_xy"])
         and sorted(m.name for m in scene.timeline_markers if m.frame==FRAME)==MARKERS,
         "original f726 camera properties or phase markers changed")
    need((rr.resolution_x,rr.resolution_y)==RASTER and (rr.pixel_aspect_x,rr.pixel_aspect_y)==(1.,1.),
         "original raster/optics mismatch")
    ce=cam.evaluated_get(dg);P=ce.calc_matrix_camera(dg,x=RASTER[0],y=RASTER[1],scale_x=1.,scale_y=1.)
    need(close_matrix(ce.matrix_world)==c["matching_evaluated_f832_world_reference"]
         and close_matrix(P)==c["matching_evaluated_f832_projection_reference"],"original camera evaluation is not bit-exact")
    V=P@ce.matrix_world.inverted(); inv=V.inverted()
    rows={}; bankcounts={}; names={}
    box=[1.,1.,-1.,-1.]; total_bytes=0;total_tri=0;total_v=0;uvmax=0; closure=None
    try:
        while True:
            try: token,row,orig,world,g,ptr=next(bound_rows)
            except StopIteration as done:
                closure=done.value;break
            check_time(); name=orig.name_full
            need(orig.library is None and orig.override_library is None and token not in rows and len(rows)<ROWS_MAX,
                 "noncanonical or excessive evaluated owners")
            need(row["original_owner"]==name and row["matrix_world"]==close_matrix(world),"archive owner/placement mismatch")
            parents=ancestry(orig); cat=row["category"]; sh=next((SHOULDERS[p] for p in parents if p in SHOULDERS),None)
            if name in floral:
                r=floral[name]
                need(row["instance_carrier"] is None and row["persistent_id"] is None,"unexpected evaluated floral instance")
                _path_is_bound(scene,layer,r["exact_direct_scene_collection"],orig)
                need(orig.type=="MESH" and orig.data.name_full==r["geometry"] and parents==r["parent_chain"],"evaluated floral source owner changed")
                need(sh==r['shoulder'],"native floral shoulder identity changed")
                original_modifier_binding(orig,table[r['saved_geometry_modifier_stack']])
                original_visibility_binding(orig,r,drivers.get(name),scene.objects)
                cat=r["role"]
            elif name in support:
                r=support[name]
                _path_is_bound(scene,layer,r["path"],orig)
                need(orig.type=="MESH" and orig.data.name_full==r["geometry_id"][1] and parents==r["parents"],"original cedar/braid owner changed")
                original_visibility_binding(orig,r,None,scene.objects)
                cat=r["role"]
            else:
                need(cat in {"leaf","wood","old_exact","other_source_shoulder","cedar_tether","fieldstone_support",
                            "nebari_root","nebari_healed_cut","shoot","bird","seasonal_organ","extension_terminal_leaf","stem_axil",
                            "return_cane","return_cane_pinna","aerial_runner","training_cut_mark","young_training_lateral",
                            "extension_leader","extension_tip_spur","extension_tip_midrib","extension_callus",
                            "runner_axillary_bud","callused_spur","shed_petal","spent_corolla"} and orig.name in scene.objects,
                     "source role not authenticated by exact-stage caller: "+name)
            nv,nc,nf,nu=len(g.vertices),len(g.loops),len(g.polygons),len(g.uv_layers)
            geom=(nv,nc,nf,nu)
            bank=("mesh",ptr) if ptr is not None else ("one canonical owner",token)
            if bank in bankcounts:
                need(bankcounts[bank]==geom,"changed evaluated carrier resolution")
            else:
                size,nt=typed_mesh_bytes(*geom)
                bankcounts[bank]=geom;total_bytes+=size;total_v+=nv;total_tri+=nt;uvmax=max(uvmax,nu)
                need(total_bytes<=LOGICAL and total_tri<=TRIANGLES_MAX and total_v<=VERTICES_MAX,
                     f"f726 native typed-array lower bound cannot fit the existing cap after {len(rows)+1} rows ({total_bytes} bytes before metadata)")
            materials=row["effective_slots"]
            need(materials and all(0<=p.material_index<len(materials) and materials[p.material_index]["original"] is not None
                                   for p in g.polygons),"unresolved original shade slots: "+name)
            clip=V@world
            for q in g.vertices:
                v=clip@Vector((q.co.x,q.co.y,q.co.z,1.))
                need(v.w>0 and -v.w<v.z<v.w,"native surface outside original camera depth")
                x,y=.5+.5*v.x/v.w,.5+.5*v.y/v.w
                box=[min(box[0],x),min(box[1],y),max(box[2],x),max(box[3],y)]
            old=names.get(name)
            if old is not None:need(old==(cat,sh),"ambiguous role on first hit")
            names[name]=(cat,sh)
            rows[token]=(name,cat,sh,geom)
            if phase and len(rows)%256==0:phase("f726_roster",rows=len(rows),logical_lower_bound=total_bytes)
    finally:
        bound_rows.close()
    need(isinstance(closure,tuple) and len(closure)==2 and all(isinstance(x,dict) for x in closure),
         "canonical stage traversal did not return hardware closure")
    canonical,component=closure
    need(canonical.keys()==component.keys() and len(canonical)<=8,"unmatched legacy curve representation")
    for n in canonical:
        a,b=canonical[n],component[n]
        for k in ("geometry_sha256","world_matrix_f32_sha256"):
            need(isinstance(a.get(k),str) and len(a[k])==64 and a[k]==b.get(k),"curve self-component needs exact byte equality")
    need(set(support)<=names.keys() and set(names)&set(floral),"missing original bloom support or floral evaluation")
    need(sum(cat=="raceme_axis" for cat,sh in names.values())>=12,"too few genuine evaluated raceme axes")
    W,H=RASTER;margins=[box[0]*W,box[1]*H,(1-box[2])*W,(1-box[3])*H]
    need(min(margins)>=12,"no complete original f726 camera margin: "+str(margins))
    hits=Counter();flowers=Counter();leaves=Counter();raceme_owners=set()
    nx,ny=ROLE_FIRST_HIT_GRID
    for j in range(ny):
        check_time()
        for i in range(nx):
            x=2*(i+.5)/nx-1;y=2*(j+.5)/ny-1
            a=inv@Vector((x,y,-1.,1.));b=inv@Vector((x,y,1.,1.))
            a=a.xyz/a.w;b=b.xyz/b.w;v=b-a
            ok,_,_,_,ob,_=scene.ray_cast(dg,a,v.normalized(),distance=v.length)
            if not ok:continue
            name=ob.original.name_full; hits[name]+=1; k,sh=names.get(name,(None,None))
            if k=="floret":
                flowers[sh]+=1;raceme_owners.add(floral[name]["parent_chain"][0])
            elif k=="leaf":leaves[sh]+=1
    cord={q for q in support if names[q][0]=="braid"}
    uprights={q for q in support if q.startswith("Fujidana · cedar upright ")}
    need(hits[SWEEP]>=12 and len(cord)==3 and all(hits[n]>0 for n in cord) and sum(hits[n] for n in cord)>=20
         and sum(hits[n]>0 for n in uprights)>=2 and all(hits[f"Fujidana · long mortised header {i}"]>0 for i in (1,2)),
         "whole original cedar/braid/studio first-hit hold")
    need(sum(leaves[i]>0 for i in range(6))==6 and sum(flowers[i]>0 for i in range(6))>=4
         and sum(flowers[i] for i in range(6))>=24 and len(raceme_owners)>=8,"whole original leaves and distributed bloom first-hit hold")
    check_time()
    result=dict(frame=FRAME,authored_camera=cam.name_full,raster=RASTER,margin_px_lb_rt=margins,rows=len(rows),
                typed_payload_lower_bound_bytes=total_bytes,bank_count=len(bankcounts),legacy_curve_pairs=len(canonical),triangle_count=total_tri,uv_max=uvmax,
                flowers_by_original_shoulder=dict(flowers),leaves_by_original_shoulder=dict(leaves),
                native_first_hit_raceme_count=len(raceme_owners),scope="Original native admission only. Actual packed bytes/material archive still unverified.",
                no_master_save_or_render=True)
    if phase:phase("f726_exact_native_v2_admitted",**result)
    return result
