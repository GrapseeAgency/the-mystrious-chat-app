"""Maple native crown acceptance: genuine active wood, dormant stubs, exact world field.

Checks the original grown scene, not substitute/copy organs. Applies the same
shared author field on all production targets in memory, and tests visible
juvenile and mature wood at the same source frame with the field off/on.
A dormant, excluded stub may expose a stale mesh left by an older frame;
it may be recorded only with both explicit hide flags, no current execution
trace, and byte-identical stored mesh/keys/actions. The same branch must
later evaluate and pass live thresholds. No .blend save.
"""
from hashlib import file_digest,sha256
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from air_between_the_boughs import MASTER, SCENE, GROUND_GUARD, delta, make_graph, require, targets

TRACE="maple_r9_native_execution_trace"
TRACE_FRAME="maple_r9_native_execution_frame"
TRACE_PHASE="maple_r9_native_execution_phase"
STUB="Wood 1e375a6a96f5213f56b651a6"
FRAMES={"juvenile":760,"spring":2846,"summer":2897,"autumn":2972,"winter":3004}

def viewport_state(obj, deps, layer, members):
    e=obj.evaluated_get(deps)
    return dict(evaluated_id=bool(e.is_evaluated), in_depsgraph=obj.name in members,
                hidden_in_viewport=bool(obj.hide_viewport or e.hide_viewport),
                hidden_in_render=bool(obj.hide_render or e.hide_render),
                not_visible_in_layer=not obj.visible_get(view_layer=layer))

def stored_digest(obj):
    """The authored raw mesh, timeline keys and source graft, not an eval cache."""
    h=sha256()
    def bytes_of(rows, key, width, dtype):
        q=np.empty(len(rows)*width,dtype)
        rows.foreach_get(key,q)
        h.update(q.tobytes())
    def metadata(x):
        h.update(json.dumps(x,ensure_ascii=False,sort_keys=True).encode())
    m=obj.data
    bytes_of(m.vertices,"co",3,np.float32)
    bytes_of(m.loops,"vertex_index",1,np.int32)
    bytes_of(m.polygons,"material_index",1,np.int32)
    metadata([m.name,len(m.vertices),len(m.loops),obj.get("source_organ_id"),obj.get("source_parent_id"),
              [(x.name,x.data_type,x.domain) for x in m.attributes]])
    for k in m.shape_keys.key_blocks if m.shape_keys else ():
        metadata([k.name,k.relative_key.name]);bytes_of(k.data,"co",3,np.float32)
    for owner in (obj,m.shape_keys):
        if owner is None or owner.animation_data is None or owner.animation_data.action is None:continue
        action=owner.animation_data.action;metadata(action.name)
        for ch in action.fcurves:
            metadata([ch.data_path,ch.array_index,
                      [(list(p.co),list(p.handle_left),list(p.handle_right),p.interpolation)
                       for p in ch.keyframe_points]])
    return h.hexdigest()

def read(obj, deps, layer, members, frame, expected_phase):
    e=obj.evaluated_get(deps)
    state=viewport_state(obj,deps,layer,members)
    p=e.to_mesh()
    require(p is not None,(obj.name,"missing native wood mesh"))
    base=np.empty((len(p.vertices),3),np.float32)
    p.vertices.foreach_get("co",base.ravel())
    edges=np.empty(len(p.loops),np.int32)
    p.loops.foreach_get("vertex_index",edges)
    matrix=np.asarray(e.matrix_world,dtype=float)
    trace=p.attributes.get(TRACE)
    if trace is not None:
        require(trace.data_type=="BOOLEAN" and trace.domain=="POINT" and len(trace.data)==len(base),
                (obj.name,"invalid native evaluation witness"))
        yes=np.empty(len(trace.data),np.bool_)
        trace.data.foreach_get("value",yes)
        require(np.all(yes),(obj.name,"partially evaluated native witness"))
    timing={}
    for k in (TRACE_FRAME,TRACE_PHASE):
        stamp=p.attributes.get(k)
        if stamp is None:continue
        require(stamp.data_type=="FLOAT" and stamp.domain=="POINT" and len(stamp.data)==len(base),
                (obj.name,"invalid native execution timestamp"))
        values=np.empty(len(stamp.data),np.float32)
        stamp.data.foreach_get("value",values)
        timing[k]=[float(values.min()),float(values.max())] if len(values) else None
    # An old evaluated mesh can still carry yesterday's execution stamp.
    # It is not a witness at the queried frame or probe phase.
    current=(trace is not None and timing.get(TRACE_FRAME)==[float(frame),float(frame)]
             and expected_phase is not None and timing.get(TRACE_PHASE)==[float(expected_phase),float(expected_phase)])
    value=dict(coords=base.astype(float)@matrix[:3,:3].T+matrix[:3,3],
               count=len(base),loops=edges,state=state,current_trace=current,
               any_trace=bool(trace is not None),trace_values=timing,stored_sha256=stored_digest(obj))
    e.to_mesh_clear()
    return value

def sample(scene,named,expected_phase=None):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    members={x.name for x in deps.objects}
    return {o.name:read(o,deps,bpy.context.view_layer,members,scene.frame_current,expected_phase) for o in named}

def branched_selection(scene):
    objs=[o for o in scene.objects if o.type=="MESH" and o.name.startswith("Wood ")]
    by_id={str(o["source_organ_id"]):o for o in objs}
    def rank(o):return -float(o.get("supported_leaf_area_proxy",0)),o.name
    scene.frame_set(FRAMES["summer"]);bpy.context.view_layer.update()
    upper=sorted((o for o in objs if o.get("source_parent_id") in by_id and
                  o.matrix_world.translation.z>2.35),key=rank)
    require(len(upper)>=12,"not enough mature upper branches")
    chosen=[]
    for x,y in ((1,1),(-1,1),(1,-1),(-1,-1)):
        chosen.extend([o for o in upper if x*o.location.x>=0 and y*o.location.y>=0][:3])
    require(len(set(chosen))>=8,"upper boughs don't span all observed tree faces")
    require(STUB in scene.objects and scene.objects[STUB] in upper,
            "the known failing later branch is no longer covered by the source")
    chosen.append(scene.objects[STUB])
    scene.frame_set(FRAMES["juvenile"]);bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get();members={x.name for x in deps.objects}
    early=[]
    for o in objs:
        if o.get("source_parent_id") not in by_id or not (.03<o.matrix_world.translation.z<2.25):
            continue
        f=viewport_state(o,deps,bpy.context.view_layer,members)
        if (f["evaluated_id"] and f["in_depsgraph"] and not f["hidden_in_viewport"] and
            not f["hidden_in_render"]):early.append(o)
    require(len(early)>=6,"not enough independently visible native juvenile branches")
    # Sample real early branches in both sides. If early tree has not reached
    # four faces, fill from the same existing foliage-support ranking.
    geoms=[]
    for sign in (-1,1):geoms.extend(sorted((o for o in early if sign*o.location.x>=0),key=rank)[:5])
    for o in sorted(early,key=rank):
        if len(set(geoms))>=10:break
        geoms.append(o)
    pairs=sorted({(by_id[str(o["source_parent_id"])],o)for o in chosen+geoms},
                 key=lambda x:(x[0].name,x[1].name))
    root=scene.objects["Wood "+scene["tree_root_id"]]
    objects=sorted({root}|{o for pair in pairs for o in pair},key=lambda o:o.name)
    return objects,pairs,root,geoms,len(upper),len(early)

def native_inactive(state):
    # Both independent animated hide flags, plus an authored-scene viewport/graph
    # exclusion. Never waive a live/renderable object because visible_get alone
    # can disagree after the active viewport is rebuilt.
    return bool(state["hidden_in_render"] and state["hidden_in_viewport"] and
                (state["not_visible_in_layer"] or not state["in_depsgraph"]))

def main(out):
    d=bpy.data
    with Path(d.filepath).open("rb") as f:
        require(file_digest(f,"sha256").hexdigest()==MASTER,"not exact published R8")
    require(not out.exists(),"refuse to overwrite an audit")
    s=d.scenes[SCENE]
    # Match author target resolution in the exact native startup context.
    installed,actors,fruit=targets(s)
    bpy.context.window.scene=s
    named,pairs,root,early,mature_count,early_count=branched_selection(s)
    baseline={}
    stored={o.name:stored_digest(o) for o in named}
    for k in ("juvenile","summer","winter"):
        s.frame_set(FRAMES[k]);baseline[k]=sample(s,named)
    installed_set=set(installed)
    # Protected lower wood may not need the modifier in the production
    # candidate. For those sampled original objects verify the exact baseline
    # no-op analytically; all unmodified upper objects remain hard failures.
    forest=make_graph()
    move=forest.nodes["Same motion; one continuous field on joined tissues"]
    final=forest.nodes["Same living tissue with separated tiers"]
    flag=forest.nodes.new("GeometryNodeStoreNamedAttribute")
    flag.name=TRACE;flag.domain="POINT";flag.data_type="BOOLEAN"
    flag.inputs["Name"].default_value=TRACE;flag.inputs["Value"].default_value=True
    forest.links.new(move.outputs["Geometry"],flag.inputs["Geometry"])
    src=flag.outputs["Geometry"]
    time=forest.nodes.new("GeometryNodeInputSceneTime")
    phase=None
    for k in (TRACE_FRAME,TRACE_PHASE):
        mark=forest.nodes.new("GeometryNodeStoreNamedAttribute")
        mark.name=k;mark.domain="POINT";mark.data_type="FLOAT";mark.inputs["Name"].default_value=k
        forest.links.new(src,mark.inputs["Geometry"])
        if k==TRACE_FRAME:forest.links.new(time.outputs["Frame"],mark.inputs["Value"])
        else:phase=mark.inputs["Value"]
        src=mark.outputs["Geometry"]
    forest.links.new(src,final.inputs["Geometry"])
    for o in installed:
        o.modifiers.new("Diagnostic only R9 real production stack","NODES").node_group=forest
    print("MAPLE FIELD GATE REAL SOURCE",len(installed),"targets;",len(named),"wood witnesses;",
          mature_count,"upper source candidates;",early_count,"independently visible juvenile candidates",flush=True)
    results={};max_pair_gap=0.
    for k,frame in FRAMES.items():
        move.inputs["Selection"].default_value=False
        phase.default_value=0.
        s.frame_set(frame)
        before=sample(s,named,0)
        move.inputs["Selection"].default_value=True
        phase.default_value=1.
        after=sample(s,named,1)
        levels={};counts={"active":0,"dormant_raw_exact":0,"protected_unmodified":0}
        for o in named:
            name=o.name;p=before[name];a=after[name];old=p["coords"];actual=a["coords"];calc=delta(old)
            require(p["stored_sha256"]==a["stored_sha256"]==stored[name],
                    (k,name,"immutable authored wood data changed"))
            flags=("hidden_in_viewport","hidden_in_render")
            require(all(p["state"][z]==a["state"][z] for z in flags),
                    (k,name,"original animated hide flags changed between reader states"))
            off=bool(not p["current_trace"] and not a["current_trace"])
            dormant=off and native_inactive(p["state"]) and native_inactive(a["state"])
            if k in baseline:
                orig=baseline[k][name]
                # An inactive reference in the old depsgraph can expose older
                # playback data; neither is a current render/execution sample.
                if dormant:
                    require(native_inactive(orig["state"]) and orig["stored_sha256"]==stored[name],
                            (k,name,"dormant original was not independently hidden/unchanged"))
                else:
                    require(orig["count"]==p["count"] and np.array_equal(orig["loops"],p["loops"]) and
                            np.allclose(orig["coords"],old,rtol=0,atol=3e-6),
                            (k,name,"disabling the probe did not reproduce live original R8 geometry"))
            if dormant:
                # Do not assert a world geometry value for an unevaluated
                # hidden object's old cache. Make the two current authored
                # visibility proofs and strict raw equality explicit instead.
                counts["dormant_raw_exact"]+=1
                levels[name]=dict(classification="dormant_raw_exact",stored_sha256=stored[name],
                                  original_native_state=a["state"],disabled_state=p["state"],
                                  trace_values_disabled=p["trace_values"],trace_values_enabled=a["trace_values"],
                                  cached_vertex_counts=[len(old),len(actual)],
                                  cached_coordinate_max_abs_m=(float(np.max(np.abs(actual-old),initial=0.))
                                                              if actual.shape==old.shape else None))
                continue
            require(p["count"]==a["count"] and np.array_equal(p["loops"],a["loops"]),
                    (k,name,"active topology changed"))
            mode="active"
            if o not in installed_set:
                require(not p["any_trace"] and not a["any_trace"] and np.array_equal(actual,old) and
                        np.all(calc==0),(k,name,"outside production scope but not in exact low guard"))
                mode="protected_unmodified"; error=0.
            else:
                require(p["current_trace"] and a["current_trace"],
                        (k,name,"active branch missing current frame/phase execution attestation",a["state"],a["trace_values"]))
                error=float(np.max(np.abs(actual-(old+calc)),initial=0.))
                require(error<9e-5,(k,name,"native displacement differs from reference",error))
                safe=old[:,2]<=GROUND_GUARD-1e-5
                require(np.allclose(actual[safe],old[safe],rtol=0,atol=3e-6),(k,name,"root/lower sample drift"))
            counts[mode]+=1
            levels[name]=dict(classification=mode,original_native_state=a["state"],vertex_count=len(old),
                              max_error_m=error,max_offset_m=float(np.linalg.norm(actual-old,axis=1).max(initial=0.)))
        near=[]
        for a,b in pairs:
            if any(levels[o.name]["classification"]=="dormant_raw_exact" for o in (a,b)):continue
            p=before[a.name]["coords"];q=before[b.name]["coords"]
            if len(p)<16 or len(q)<16:continue
            ring=q[:16]
            dd=np.linalg.norm(p[None,:,:]-ring[:,None,:],axis=-1)
            inds=np.argmin(dd,axis=-1)
            initial=dd[np.arange(16),inds]
            protect=(ring[:,2]>GROUND_GUARD)&(initial<.06)
            if not np.any(protect):continue
            final_d=np.linalg.norm(after[a.name]["coords"][inds]-after[b.name]["coords"][:16],axis=-1)
            worst=float(np.abs(final_d[protect]-initial[protect]).max())
            require(worst<.015,(k,a.name,b.name,"large movement across real branch seat",worst))
            max_pair_gap=max(max_pair_gap,worst)
            near.append(dict(parent=a.name,child=b.name,nearby_native_pairs=int(protect.sum()),delta_mm=worst*1000.))
        expected_stub="dormant_raw_exact" if k=="juvenile" else "active"
        if k in ("juvenile","summer","winter"):
            require(levels[STUB]["classification"]==expected_stub,(k,"known branch witness not classified as expected"))
        if k=="juvenile":
            early_eval=[levels[o.name] for o in set(early) if levels[o.name]["classification"] in ("active","protected_unmodified") and
                        levels[o.name]["vertex_count"]>0]
            require(len(early_eval)>=6,"juvenile gate not substantive on independently visible native wood")
        else:
            require(counts["active"]>=8,(k,"mature active witness coverage insufficient",counts))
        results[k]=dict(source_frame=frame,classification_counts=counts,samples=levels,near_joint_observations=near)
        print("MAPLE REAL GROWN SCENE FRAME",frame,counts,"near seats",len(near),"stub state",levels[STUB]["classification"],flush=True)
    require(any(x.get("max_offset_m",0.)>.10 for x in results["summer"]["samples"].values()),"actual summer fan is not opened")
    require(any(results[k]["near_joint_observations"] for k in ("summer","autumn","winter")),"no close mature branch joints measured")
    report=dict(version="R9 reconstruction",scope=__doc__,source_sha256=MASTER,wood_probes=len(named),
                integrated_target_count=len(installed),root_id=s["tree_root_id"],
                samples=results,max_near_joint_change_mm=max_pair_gap*1000.)
    with out.open("x",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2);f.write("\n")

if __name__=="__main__":
    (p,)=sys.argv[sys.argv.index("--")+1:]
    main(Path(p))
