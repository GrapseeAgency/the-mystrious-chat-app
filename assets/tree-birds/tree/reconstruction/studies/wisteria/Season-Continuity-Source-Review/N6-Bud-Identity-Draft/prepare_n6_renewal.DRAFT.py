"""Opt-in native source draft: two scratch states, no rendering, saving or original edits."""
import hashlib, importlib.util, json, math, sys
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BIN="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
LEDGER="357fedb6e2f9aade7a2b87b6bf1f277cabe7f7fb485d5b1df094e3e8e8dfca9a"
FRAME=1016
SCENE="Ochiba • Japanese wisteria"
SHOULDER="Shoulder 0 · support pivot"
HOST="A · arm0.side0.shoot0"; AXIL="Axil · arm0.side0.shoot0/n6"
WHIP="Whip · arm0.side0.shoot0"; LEAF="Renewal · arm0.side0.shoot0 · 00"
OLD=HOST+"__n6__leaf__9"
IDENTITIES=((HOST,SHOULDER,"arm0.side0.shoot0.001",288),
            (AXIL,SHOULDER,AXIL,39),(WHIP,SHOULDER,WHIP,237),
            (LEAF,WHIP,"arm5.side1__n2__leaf__9.002",1102))
def req(ok,text):
    if not ok: raise ValueError(text)
def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def helper(name,digest):
    p=Path(__file__).resolve().with_name(name+".py")
    req(p.is_file() and not p.is_symlink() and sha(p)==digest,"bad adjacent helper: "+name)
    spec=importlib.util.spec_from_file_location("n6_"+name,p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m

def pinned_ledger(B):
    p=Path(__file__).resolve().with_name("saved-original-renewal-ledger.json")
    req(p.is_file() and not p.is_symlink() and sha(p)==LEDGER,"missing exact independently measured source ledger")
    a=json.loads(p.read_text(encoding="utf-8"))
    req(a["source_master_sha256"]==MASTER and a["native_late_calendar"]["Renewal"]==FRAME,
        "ledger source/date mismatch")
    rows=a["selected_objects"]
    req(.690<=a["common_parent_whip_to_axil_origin_distance_mm"]["6"]<=.695,
        "source n6/whip candidate provenance")
    for name,parent,mesh,verts in IDENTITIES:
        r=rows[name]
        req((r["parent"],r["mesh"],r["raw_vertices"])==(parent,mesh,verts)
            and B.declared_on_at(r,FRAME),"ledger identity or authored live state mismatch: "+name)
    req(not B.declared_on_at(rows[OLD],FRAME),"ledger shows old n6 leaf is enabled")

def prepare():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    B=helper("bud_shape","cd82eb08ffd46ac6990e477d6e1dc7bfacb3f87dd656d2aa5c961fdfbec8c787")
    X=helper("scratch_transaction","63e7770b07b4bd25f2702784e20f7a25d0fa9196113d81e2d21ade00812f38b0")
    pinned_ledger(B)
    master=Path(bpy.data.filepath)
    req(bpy.app.background and bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==BIN
        and master.is_file() and master.stat().st_size==104719949 and sha(master)==MASTER,
        "exact unchanged original R10 and signed native executable required")
    req("--disable-autoexec" in sys.argv[:sys.argv.index("--")],"native code execution must be disabled")
    for name in ("frame_change_pre","frame_change_post","depsgraph_update_pre","depsgraph_update_post"):
        req(not getattr(bpy.app.handlers,name),"refuse to evaluate callback: "+name)
    s=bpy.data.scenes[SCENE]; win=bpy.context.window
    req(win is not None and (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1092,30,1.),
        "original scene/context")
    req(any(m.frame==FRAME and m.name=="Renewal" for m in s.timeline_markers),"original native renewal marker absent")
    old=s.objects.get(OLD)
    req(old is not None and old.parent is not None and old.parent.name==SHOULDER,"previous released cohort ID changed")
    actors={}
    for name,parent,data,verts in IDENTITIES:
        o=s.objects.get(name)
        req(o is not None and o.type=="MESH" and o.parent is not None and o.parent.name==parent
            and o.data.name==data and len(o.data.vertices)==verts,"original identity or ancestry changed: "+name)
        actors[name]=o
    oldscene=win.scene; oldlayer=win.view_layer; frame=(s.frame_current,s.frame_subframe)
    camera=s.camera; originals=tuple(sorted(o.name for o in s.objects))
    def restore():
        X.attempt_all((lambda:setattr(win,"scene",s),lambda:s.frame_set(frame[0],subframe=frame[1]),
                       lambda:setattr(win,"scene",oldscene),lambda:setattr(win,"view_layer",oldlayer)))
        req(win.scene==oldscene and win.view_layer==oldlayer and (s.frame_current,s.frame_subframe)==frame,"context restoration")
    def active(o,dg):
        e=o.evaluated_get(dg)
        return (not e.hide_viewport and not e.hide_render and o.visible_get(view_layer=bpy.context.view_layer)
                and any(x.original==o for x in dg.objects))
    def geometry(o,dg):
        e=o.evaluated_get(dg); matrix=e.matrix_world.copy(); m=e.to_mesh()
        req(m is not None,"no original evaluated geometry: "+o.name)
        try:
            req(0<len(m.vertices)<30000 and 0<len(m.polygons)<30000,"native scope cap")
            vv=[v.co.copy() for v in m.vertices]; world=[matrix@v for v in vv]
            req(all(math.isfinite(c) for v in world for c in v),"invalid evaluated coordinates")
            ff=[tuple(f.vertices) for f in m.polygons]
            mats=[m.materials[f.material_index].name if f.material_index<len(m.materials)
                  and m.materials[f.material_index] else None for f in m.polygons]
            return {"local":vv,"world":world,"faces":ff,"roles":mats,"matrix":matrix,
                    "bvh":BVHTree.FromPolygons(world,ff)}
        finally:e.to_mesh_clear()
    def contact(a,b):
        return sorted(set(a["bvh"].overlap(b["bvh"])))
    def mean(groups):
        points=[v for row in groups for v in row]
        req(bool(points),"empty seats have no location")
        return sum(points,Vector())/len(points)
    def points(g,ids):
        return ([g["world"][j] for j in g["faces"][i]] for i in sorted(set(ids)))
    with X.ScratchTransaction(restore) as tx:
        win.scene=s; s.frame_set(FRAME,subframe=0.)
        dg=bpy.context.evaluated_depsgraph_get()
        req(all(active(o,dg) for o in actors.values()) and not active(old,dg)
            and old.evaluated_get(dg).hide_viewport and old.evaluated_get(dg).hide_render,
            "native f1016 parent/leaf scope missing, or previous leaf cohort not hidden")
        owner,axil,whip,leaf=[geometry(actors[n],dg) for n,_,_,_ in IDENTITIES]
        pivot=axil["matrix"].translation
        child=leaf["matrix"].translation
        # Exact finite surface pairs; limit to proximal contact zones, not touching tips.
        aa=[(a,b) for a,b in contact(owner,axil)
            if max((v-pivot).length for v in next(points(axil,[b])))<=.020]
        ww=[(a,b) for a,b in contact(axil,whip)
            if max((v-pivot).length for v in next(points(axil,[a])))<=.020
            and max((v-pivot).length for v in next(points(whip,[b])))<=.025]
        ll=[(a,b) for a,b in contact(whip,leaf)
            if leaf["roles"][b]=="07 · Leaf midrib"
            and max(leaf["local"][j].length for j in leaf["faces"][b])<=.020]
        counts=B.triplet_gate(len(aa),len(ww),len(ll))
        # Use the measured contact-to-petiole axis, not user-entered or saved rest-world positions.
        a0=mean(points(axil,[a for a,_ in ww]))
        a1=mean(points(leaf,[b for _,b in ll]))
        req(.005<=(a1-a0).length<=.25 and (a1-child).length<=.025,
            "cannot bind measured shoot direction and real leaf root")
        direction=(a1-a0).normalized()
        seed,normal,_,gap=axil["bvh"].find_nearest(a0+direction*.006)
        req(seed is not None and gap<=.010 and (seed-a0).length<=.014,"no local free-facing measured axil surface")
        normal=normal.normalized()
        req(normal.dot(direction)>.05,"ambiguous outward bud direction")
        z=(direction+normal*.60).normalized()
        # Surface normal provides a signed local tangent-plane test, not mesh watertightness.
        # Independently check the intended free side with an inward native axil ray.
        hit,hn,_,_=axil["bvh"].ray_cast(seed+z*.016,-z,.020)
        req(hit is not None and hn.length>.999,"unresolved native axil air-side witness")
        B.outward_limits((-z*.0014).dot(normal),(z*.011).dot(normal),
                         (hit-seed).length,hn.normalized().dot(normal))
        basis=Vector((0.,0.,1.)) if abs(z.z)<.85 else Vector((1.,0.,0.))
        x=z.cross(basis).normalized(); y=z.cross(x).normalized()
        local,faces=B.silhouette()
        world=[seed+x*u+y*v+z*w for u,v,w in local]
        bud={"world":world,"faces":faces,"bvh":BVHTree.FromPolygons(world,faces)}
        crossings=contact(bud,axil)
        req(len(crossings)>=2 and all(max(local[i][2] for i in faces[a])<=.003 for a,_ in crossings),
            "authored bud fails proximal-only seat")
        req(not contact(bud,owner) and not contact(bud,whip),
            "authored bud penetrates real wood outside its axil")
        # Stop if f1016 f978's old pod unexpectedly enters the authored bud envelope.
        pod=s.objects.get(HOST+"__n2__pod__9")
        req(pod is not None,"original fruit context missing")
        if active(pod,dg):
            req(not contact(bud,geometry(pod,dg)),"authored bud penetrates original retained fruit")
        # No scratch IDs are created before every native gate above.
        scene_names=[label+" | n6 renewal study" for label,*_ in B.ROLES]
        object_names=[tuple([f"n6-study.{i}.wood.{k}" for k in range(3)]+[f"n6-study.{i}."+role])
                      for i,(_,role,_,_) in enumerate(B.ROLES,1)]
        flat=tuple(n for nn in object_names for n in nn)
        original_banks={k:{x.name:x.as_pointer() for x in getattr(bpy.data,k)}
                        for k in ("objects","meshes","scenes")}
        B.unique_ids(scene_names,original_banks["scenes"])
        for k in ("objects","meshes"): B.unique_ids(flat,original_banks[k])
        names=[]
        def role_obj(scene,label,g,color):
            m=bpy.data.meshes.new(label);tx.defer(lambda m=m:bpy.data.meshes.remove(m,do_unlink=True))
            m.from_pydata(g["world"],[],g["faces"]);m.update()
            req(len(m.vertices)==len(g["world"]) and len(m.polygons)==len(g["faces"])
                and all(v.co==pt for v,pt in zip(m.vertices,g["world"])), "scratch geometry copy changed")
            o=bpy.data.objects.new(label,m);tx.defer(lambda o=o:bpy.data.objects.remove(o,do_unlink=True))
            scene.collection.objects.link(o);o.color=color
            req(o.name==label and m.name==label and o.data==m and m.users==1 and not o.parent
                and o.animation_data is None and len(o.users_collection)==1
                and o.users_collection[0]==scene.collection and not o.data.materials,
                "scratch object/mesh inventory or ownership mismatch")
            return o
        for i,((label,role,closed,expanded),name) in enumerate(zip(B.ROLES,scene_names),1):
            scene=bpy.data.scenes.new(name);tx.defer(lambda scene=scene:bpy.data.scenes.remove(scene,do_unlink=True))
            req(scene.name==name,"native scene label was suffixed or remapped")
            scene["source_witness"]=FRAME;scene["study_order"]=i
            scene["scope"]="Separate staged study, not a native bud or animation"
            planned=object_names[i-1]
            for ref,(n,g) in zip(planned,((HOST,owner),(AXIL,axil),(WHIP,whip))):
                ob=role_obj(scene,ref,g,(.27,.17,.10,1.))
                ob["native_reference_name"]=n
            o=role_obj(scene,planned[3],bud if closed else leaf,(.35,.24,.09,1.) if closed else (.43,.55,.22,1.))
            o["independent_cohort_id"]=role;o["source_as_geometry"]=bool(expanded)
            req(set(ob.name for ob in scene.objects)==set(planned),"unexpected scratch per-scene inventory")
            names.append(scene.name)
        for bank,plan in (("objects",flat),("meshes",flat),("scenes",tuple(scene_names))):
            before=original_banks[bank]
            after={x.name:x.as_pointer() for x in getattr(bpy.data,bank)}
            req(set(after)==set(before)|set(plan) and all(after.get(k)==v for k,v in before.items()),
                "original/scratch datablock inventory diverged: "+bank)
        req(sha(master)==MASTER and s.camera==camera and tuple(sorted(o.name for o in s.objects))==originals,
            "original master bytes, camera or Object ownership changed")
    return {"f1016_native_seat_polygon_pairs":counts,"new_bud_axil_pairs":len(crossings),
            "static_ledger_sha256":LEDGER,"two_temporary_stages":names,
            "scope":"native owner references + designed bud; no lighting, renderer, animation, native-bud claim or save"}

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args!=["--prepare-in-memory-n6-renewal-study"]:raise SystemExit("No action; explicit n6 draft opt-in required.")
    print(json.dumps(prepare(),indent=2,ensure_ascii=False,allow_nan=False))
