"""Opt-in background research draft; produces two temporary in-memory study scenes, never saves."""
from pathlib import Path
import hashlib, importlib.util, json, math, sys

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
RUNTIME="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SCENE="Ochiba • Japanese wisteria"
HOST="A · arm0.side0.shoot0"
MIDRIB="07 · Leaf midrib"
PIVOTS=((3,899.4559326171875),(6,937.2216186523438))
STEP=.001  # Source f32 key times; sample outside float32 rounding on both sides.
T=.10  # Seconds of motion; no landing/soil model.
MAX_VERT=30000

def req(ok,msg):
    if not ok: raise ValueError(msg)

def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def release_math():
    p=Path(__file__).resolve().with_name("release_math.py")
    req(p.is_file() and not p.is_symlink(),"trusted adjacent pure helper required")
    req(sha(p)=="63e7770b07b4bd25f2702784e20f7a25d0fa9196113d81e2d21ade00812f38b0","pure helper pin mismatch")
    spec=importlib.util.spec_from_file_location("wisteria_draft_release_math",p)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

def authored_pivot(leaf,frame):
    a=leaf.animation_data
    req(a and a.action and not a.drivers and not a.nla_tracks,"exact undriven leaf action required")
    for prop in ("hide_render","hide_viewport"):
        matches=[f for f in a.action.fcurves if f.data_path==prop and f.array_index==0]
        req(len(matches)==1,"ambiguous authored leaf hide action")
        curve=matches[0]
        keys=[(float(k.co.x),float(k.co.y),k.interpolation) for k in curve.keyframe_points]
        i=[j for j,x in enumerate(keys) if abs(x[0]-frame)<.00001]
        req(not curve.mute and not curve.driver and not curve.modifiers and len(i)==1 and i[0]>0
            and keys[i[0]][1:]==(1.,"CONSTANT") and keys[i[0]-1][1:]==(0.,"CONSTANT")
            and abs(curve.evaluate(frame-STEP))<1e-5 and abs(curve.evaluate(frame+STEP)-1)<1e-5,
            "exact constant source release pivot missing")

def prepare():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    M=release_math()
    src=Path(bpy.data.filepath).resolve()
    req(src.is_file() and src.stat().st_size==104719949 and sha(src)==MASTER
        and bpy.app.background and bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==RUNTIME,
        "exact immutable R10 and signed Blender 4.3.2 in background are mandatory")
    s=bpy.data.scenes[SCENE]
    win=bpy.context.window
    req(win is not None and (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,1092,30,1.),
        "missing original scene owner/calendar")
    holder=s.objects.get(HOST)
    req(holder and holder.type=="MESH" and holder.data.name==HOST[4:]+".001","missing exact wood identity")
    leaves=[]
    for nid,pivot in M.ordered_pivots(PIVOTS):
        name=f"{HOST}__n{nid}__leaf__9"; leaf=s.objects.get(name)
        req(leaf and leaf.type=="MESH" and leaf.data.name==name[4:]+".001" and leaf.parent
            and leaf.parent.name.startswith("Shoulder "),"exact original leaf/shoulder lineage unavailable")
        authored_pivot(leaf,pivot)
        stage=f"Fujidana release study | n{nid}"
        req(bpy.data.scenes.get(stage) is None,"refusing to overwrite an existing study")
        leaves.append((nid,pivot,leaf,stage))
    req("--disable-autoexec" in sys.argv[:sys.argv.index("--")], "native child must disable autoexec")
    for name in ("frame_change_pre","frame_change_post","depsgraph_update_pre","depsgraph_update_post"):
        req(not getattr(bpy.app.handlers,name),"refuse source evaluation with installed "+name+" handlers")
    old_scene=win.scene; old_layer=win.view_layer
    sf=(s.frame_current,s.frame_subframe); camera=s.camera
    original_materials={m.as_pointer():m.users for m in bpy.data.materials}
    original_actions={m.as_pointer():m.users for m in bpy.data.actions}
    def restore():
        M.attempt_all((lambda:setattr(win,"scene",s),lambda:s.frame_set(sf[0],subframe=sf[1]),
                       lambda:setattr(win,"scene",old_scene),lambda:setattr(win,"view_layer",old_layer)))
        req(win.scene==old_scene and win.view_layer==old_layer and (s.frame_current,s.frame_subframe)==sf,
            "original frame/scene/view-layer restoration failed")
    material_by_source={}
    original_ids=tuple(sorted(q.name for q in s.objects))
    def evaluation(t):
        n=math.floor(t);s.frame_set(n,subframe=t-n)
        return bpy.context.evaluated_depsgraph_get()
    def active(o,dg):
        e=o.evaluated_get(dg)
        return (not e.hide_viewport and not e.hide_render and o.visible_get(view_layer=bpy.context.view_layer)
                and any(x.original==o for x in dg.objects))
    def geometry(e):
        m=e.to_mesh()
        req(m is not None,"cannot read native evaluated mesh")
        try:
            req(0<len(m.vertices)<=MAX_VERT and 0<len(m.polygons)<=MAX_VERT, "native mesh exceeds scratch scope")
            pts=[v.co.copy() for v in m.vertices]
            faces=[tuple(f.vertices) for f in m.polygons]
            pi=[f.material_index for f in m.polygons]
            names=[x.name if x else None for x in m.materials]
            req(0<len(pts)<=MAX_VERT and 0<len(faces)<=MAX_VERT and
                all(len(f)>=3 for f in faces) and all(math.isfinite(k) for v in pts for k in v),
                "bounded evaluated exact leaf/wood mesh unavailable")
            return pts,faces,pi,names
        finally:e.to_mesh_clear()
    def sample(t,leaf,store=False):
        dg=evaluation(t)
        req(active(leaf,dg) and active(holder,dg),"exact leaf and woody owner are not both alive before release")
        l=leaf.evaluated_get(dg); w=holder.evaluated_get(dg)
        lm=l.matrix_world.copy(); wm=w.matrix_world.copy()
        lv,lf,li,ln=geometry(l); hv,hf,hi,hn=geometry(w)
        req(ln.count(MIDRIB)==1,"exact native midrib face role unavailable")
        role=ln.index(MIDRIB)
        prox=[i for i,f in enumerate(lf) if li[i]==role and max(lv[j].length for j in f)<=.020]
        req(prox,"no authenticated near-origin petiole faces")
        # Pull midrib polygon faces only; count distinct leaf/owner pairs, not input triangles.
        lw=[lm@v for v in lv]; hw=[wm@v for v in hv]
        overlap=sorted(set(BVHTree.FromPolygons(lw,[lf[i] for i in prox]).overlap(BVHTree.FromPolygons(hw,hf))))
        req(len(overlap)>=2,"proximal native midrib to exact owner polygon gate")
        ids={j for i,_ in overlap for j in lf[prox[i]]}
        radius=max(lv[j].length for j in ids)
        anchor=sum((wm.inverted()@lw[j] for j in ids),Vector())/len(ids)
        mesh_pair=None
        if store:
            # Request exact existing geometry and data layers, not a generated leaf/template.
            copies=[]
            for e,g in ((l,(lv,lf,li,ln)),(w,(hv,hf,hi,hn))):
                m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
                req(m is not None,"native mesh copy failed")
                txn.defer(lambda m=m:bpy.data.meshes.remove(m,do_unlink=True))
                pts,fs,ps,ms=g
                req(len(m.vertices)==len(pts) and len(m.polygons)==len(fs)
                    and all(v.co==p for v,p in zip(m.vertices,pts))
                    and all(tuple(f.vertices)==p and f.material_index==i for f,p,i in zip(m.polygons,fs,ps))
                    and [x.name if x else None for x in m.materials]==ms,"native mesh/mid-rib/wood roles changed on copy")
                # Preserve face role indices, not pointers to mutable source shader graphs.
                # Read only source colors; never edit its nodes, groups, images or material users directly.
                for i,original in enumerate(tuple(m.materials)):
                    if original is None: continue
                    ptr=original.as_pointer()
                    if ptr not in material_by_source:
                        sh=bpy.data.materials.new("Release role | "+original.name)
                        txn.defer(lambda sh=sh:bpy.data.materials.remove(sh,do_unlink=True))
                        sh.diffuse_color=tuple(original.diffuse_color)
                        sh["original_role"]=original.name
                        material_by_source[ptr]=sh
                    m.materials[i]=material_by_source[ptr]
                req([x.get("original_role") if x else None for x in m.materials]==ms and
                    [f.material_index for f in m.polygons]==ps and
                    all(x is None or x.as_pointer() not in original_materials for x in m.materials),
                    "scratch face roles still alias source material IDs")
                copies.append(m)
            mesh_pair=tuple(copies)
        return {"mat":lm,"owner":wm,"pts":lv,"faces":lf,"indices":li,"slots":ln,"count":len(overlap),
                "anchor":tuple(anchor),"proximal_radius":radius,"parts":mesh_pair,
                "leaf_color":tuple(l.color),"wood_color":tuple(w.color)}
    def create(study,name,mesh,mat,color):
        o=bpy.data.objects.new(name,mesh)
        txn.defer(lambda o=o:bpy.data.objects.remove(o,do_unlink=True))
        study.collection.objects.link(o)
        o.matrix_world=mat;o.color=color
        return o
    def kinds(o,values):
        action=bpy.data.actions.new("Release motion | "+o.name)
        txn.defer(lambda action=action:bpy.data.actions.remove(action,do_unlink=True))
        o.animation_data_create().action=action
        for path in ("hide_render","hide_viewport"):
            for f,v in values:
                setattr(o,path,v);req(o.keyframe_insert(data_path=path,frame=f),"visibility channel did not key")
        req(o.animation_data.action==action and action.as_pointer() not in original_actions,
            "scratch keys did not bind to isolated action")
        for c in action.fcurves:
            if c.data_path.startswith("hide_"):
                for k in c.keyframe_points:k.interpolation="CONSTANT"
    report=[]
    with M.ScratchTransaction(restore) as txn:
        for ordinal,(nid,t,leaf,label) in enumerate(leaves,1):
            win.scene=s
            early=sample(t-.5,leaf)
            last=sample(t-STEP,leaf,True)
            req(early["faces"]==last["faces"] and early["indices"]==last["indices"] and early["slots"]==last["slots"]
                and len(early["pts"])==len(last["pts"]),"cannot trace same leaf topology and material roles at pivot")
            M.require_contact(early["count"],last["count"],early["anchor"],last["anchor"],
                              early["proximal_radius"],last["proximal_radius"])
            dg=evaluation(t+STEP)
            actual=leaf.evaluated_get(dg)
            req(active(holder,dg) and not active(leaf,dg) and actual.hide_viewport and actual.hide_render,
                "exact source release does not hide both native channels")
            mat=last["mat"]; origin=tuple(mat.translation)
            v=M.initial_velocity(tuple(early["mat"].translation),origin,(.5-STEP)/30.)
            # Hold the actual starting orientation/scale across release (no invented angular velocity).
            # Use physically grounded short gravity only; no landing pose/attached-time simulation.
            study=bpy.data.scenes.new(label)
            txn.defer(lambda study=study:bpy.data.scenes.remove(study,do_unlink=True))
            study.frame_start=1;study.frame_end=6;study.render.fps=30;study.render.fps_base=1.
            study["study_scope"]="Exact frozen pre-cut leaf/owner geometry; short derivative gravity after cut. No season or shader parity."
            study["source_release_frame"]=t;study["study_play_order"]=ordinal
            for marker,f in (("Seated witness",1),("Exact role handoff",3),("End of short flight",6)):
                study.timeline_markers.new(marker,frame=f)
            bark=create(study,HOST+" | reference frozen at cut",last["parts"][1],last["owner"],last["wood_color"])
            a=create(study,leaf.name+" | last attached pose",last["parts"][0],mat,last["leaf_color"])
            b=create(study,leaf.name+" | detached role",last["parts"][0],mat,last["leaf_color"])
            b.rotation_mode="QUATERNION";b.matrix_world=mat
            for ob,keys in ((a,((1,False),(3,True))),(b,((1,True),(3,False)))):
                kinds(ob,keys)
            start=3.; end=start+30*T
            for f,value in ((start,origin),(end,M.motion(origin,v,T)[0])):
                b.location=value;req(b.keyframe_insert(data_path="location",frame=f),"detached translation did not key")
            ac=b.animation_data.action
            controls=M.point_controls(origin,v,30,T)
            for i,ctrl in enumerate(controls):
                c=ac.fcurves.find("location",index=i)
                req(c is not None and len(c.keyframe_points)==2,"missing detached continuity controls")
                l,r=c.keyframe_points
                for k in (l,r):
                    k.interpolation="BEZIER";k.handle_left_type="FREE";k.handle_right_type="FREE"
                l.handle_right=(start+ctrl[1][0],ctrl[1][1]);r.handle_left=(start+ctrl[2][0],ctrl[2][1]);c.update()
                for j in range(11):
                    req(abs(c.evaluate(start+3*j/10)-M.motion(origin,v,T*j/10)[0][i])<=2e-6,"Blender curve does not follow analytic trajectory")
            def study_eval(t):
                n=math.floor(t)
                study.frame_set(n,subframe=t-n)
                return bpy.context.evaluated_depsgraph_get()
            def real_roles(t):
                dg=study_eval(t)
                expected=M.visible_roles(t-3)
                for ob,wanted in zip((a,b),expected):
                    ev=ob.evaluated_get(dg)
                    req((not ev.hide_viewport,not ev.hide_render)==(wanted,wanted),
                        "actual evaluated role visibility failed at "+str(t))
                    for prop in ("hide_render","hide_viewport"):
                        c=ob.animation_data.action.fcurves.find(prop)
                        req(c is not None and (c.evaluate(t)<.5)==wanted,
                            "authored role track does not agree with evaluated boundary")
                return dg
            win.scene=study
            pre=real_roles(3-STEP)
            anchored=a.evaluated_get(pre).matrix_world.copy()
            release=real_roles(3)
            q=b.evaluated_get(release).matrix_world.copy()
            err=max(((base@p)-(reference@p)).length
                    for base,reference in ((anchored,mat),(q,mat),(q,anchored)) for p in last["pts"])
            angle=anchored.to_quaternion().rotation_difference(q.to_quaternion()).angle
            req(err<=.00025 and min(angle,abs(2*math.pi-angle))<=math.radians(.5),
                "actual evaluated attached→detached first pose jumps")
            for t_frame in (1,3+STEP,4.5,6):
                dg=real_roles(t_frame)
                if t_frame>=3:
                    pos=tuple(b.evaluated_get(dg).matrix_world.translation)
                    expected=M.motion(origin,v,(t_frame-3)/30.)[0]
                    req(M.distance(pos,expected)<=.00025,"evaluated translation differs from intended derivative")
            study.frame_set(1)
            report.append({"play_order":ordinal,"local_frames":[1,3,6],"node":nid,"source_cut":t,
                           "source_leaf":leaf.name,"owner":holder.name,"native_proximal_polygon_pairs":[early["count"],last["count"]],
                           "initial_velocity_m_s":v,"matrix_transition_surface_error_m":err,"in_memory_study":study.name})
        req(s.camera==camera and tuple(sorted(q.name for q in s.objects))==original_ids and sha(src)==MASTER,
            "original boundaries changed")
        for bank,original in ((bpy.data.materials,original_materials),(bpy.data.actions,original_actions)):
            req({x.as_pointer():x.users for x in bank if x.as_pointer() in original}==original,
                "scratch derivative leaked mutable source ID uses")
    return report

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args!=["--prepare-in-memory-autumn-study"]:raise SystemExit("No action; exact explicit draft opt-in is required.")
    print(json.dumps(prepare(),ensure_ascii=False,allow_nan=False,indent=2))
