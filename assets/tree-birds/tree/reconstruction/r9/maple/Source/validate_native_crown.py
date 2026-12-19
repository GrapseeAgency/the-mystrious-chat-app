"""Maple native crown acceptance: genuine active wood, dormant stubs, exact world field.

Checks the original grown scene, not substitute/copy organs. Applies the same
shared author field on all production targets in memory, and tests visible
juvenile and mature wood at the same source frame with the field off/on.
A dormant stub must be independently visibility-excluded, attest no execution,
remain byte-exact, and the known failing stub must later activate. No .blend save.
"""
from hashlib import file_digest
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from air_between_the_boughs import MASTER, SCENE, GROUND_GUARD, delta, make_graph, require, targets

TRACE="maple_r9_native_execution_trace"
STUB="Wood 1e375a6a96f5213f56b651a6"
FRAMES={"juvenile":760,"spring":2846,"summer":2897,"autumn":2972,"winter":3004}

def viewport_state(obj, deps, layer, members):
    e=obj.evaluated_get(deps)
    return dict(evaluated_id=bool(e.is_evaluated), in_depsgraph=obj.name in members,
                hidden_in_viewport=bool(obj.hide_viewport or e.hide_viewport),
                hidden_in_render=bool(obj.hide_render or e.hide_render),
                not_visible_in_layer=not obj.visible_get(view_layer=layer))

def read(obj, deps, layer, members):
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
    value=dict(coords=base.astype(float)@matrix[:3,:3].T+matrix[:3,3],
               count=len(base),loops=edges,state=state,trace=trace is not None)
    e.to_mesh_clear()
    return value

def sample(scene,named):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    members={x.name for x in deps.objects}
    return {o.name:read(o,deps,bpy.context.view_layer,members) for o in named}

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
            not f["hidden_in_render"] and not f["not_visible_in_layer"]):early.append(o)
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
    # Hiding only in render does not disable a viewport GN, and is not a
    # dormant exemption. True native nonparticipation requires both.
    viewport_excluded=(state["hidden_in_viewport"] or state["not_visible_in_layer"] or
                       (not state["in_depsgraph"] and not state["evaluated_id"]))
    return bool(state["hidden_in_render"] and viewport_excluded)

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
    forest.links.new(flag.outputs["Geometry"],final.inputs["Geometry"])
    for o in installed:
        o.modifiers.new("Diagnostic only R9 real production stack","NODES").node_group=forest
    print("MAPLE FIELD GATE REAL SOURCE",len(installed),"targets;",len(named),"wood witnesses;",
          mature_count,"upper source candidates;",early_count,"independently visible juvenile candidates",flush=True)
    results={};max_pair_gap=0.
    for k,frame in FRAMES.items():
        move.inputs["Selection"].default_value=False
        s.frame_set(frame)
        before=sample(s,named)
        move.inputs["Selection"].default_value=True
        after=sample(s,named)
        levels={};counts={"active":0,"dormant_exact":0,"protected_unmodified":0}
        for o in named:
            name=o.name;p=before[name];a=after[name];old=p["coords"];actual=a["coords"];calc=delta(old)
            require(p["count"]==a["count"] and np.array_equal(p["loops"],a["loops"]),(k,name,"topology changed"))
            require(p["state"]==a["state"],(k,name,"baseline visibility changed between reader states"))
            if k in baseline:
                orig=baseline[k][name]
                require(orig["count"]==p["count"] and np.array_equal(orig["loops"],p["loops"]) and
                        np.allclose(orig["coords"],old,rtol=0,atol=3e-6),
                        (k,name,"disabling the shared probe must reproduce original R8 geometry"))
            mode="active"
            if o not in installed_set:
                require(not p["trace"] and not a["trace"] and np.array_equal(actual,old) and
                        np.all(calc==0),(k,name,"outside production scope but not in the exact base guard"))
                mode="protected_unmodified"; error=0.
            elif (not a["trace"]) or (not p["trace"]):
                require(not p["trace"] and not a["trace"] and native_inactive(a["state"]) and
                        np.array_equal(actual,old),(k,name,"missing evaluation witness on a live branch",a["state"]))
                error=0.;mode="dormant_exact"
            else:
                error=float(np.max(np.abs(actual-(old+calc)),initial=0.))
                require(error<9e-5,(k,name,"native displacement differs from reference",error))
                safe=old[:,2]<=GROUND_GUARD-1e-5
                require(np.allclose(actual[safe],old[safe],rtol=0,atol=3e-6),(k,name,"root/lower sample drift"))
            counts[mode]+=1
            levels[name]=dict(classification=mode,original_native_state=a["state"],vertex_count=len(old),
                              max_error_m=error,max_offset_m=float(np.linalg.norm(actual-old,axis=1).max(initial=0.)))
        near=[]
        for a,b in pairs:
            if any(levels[o.name]["classification"]=="dormant_exact" for o in (a,b)):continue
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
        expected_stub="dormant_exact" if k=="juvenile" else "active"
        if k in ("juvenile","summer","winter"):
            require(levels[STUB]["classification"]==expected_stub,(k,"known branch witness not classified as expected"))
        if k=="juvenile":
            early_eval=[levels[o.name] for o in set(early) if levels[o.name]["vertex_count"]>0 and
                        levels[o.name]["classification"] in ("active","protected_unmodified")]
            require(len(early_eval)>=6,"juvenile gate not substantive on independently visible native wood")
        else:
            require(counts["active"]>=8,(k,"mature active witness coverage insufficient",counts))
        results[k]=dict(source_frame=frame,classification_counts=counts,samples=levels,near_joint_observations=near)
        print("MAPLE REAL GROWN SCENE FRAME",frame,counts,"near seats",len(near),"stub state",levels[STUB]["classification"],flush=True)
    require(any(x["max_offset_m"]>.10 for x in results["summer"]["samples"].values()),"actual summer fan is not opened")
    require(any(results[k]["near_joint_observations"] for k in ("summer","autumn","winter")),"no close mature branch joints measured")
    report=dict(version="R9 reconstruction",scope=__doc__,source_sha256=MASTER,wood_probes=len(named),
                integrated_target_count=len(installed),root_id=s["tree_root_id"],
                samples=results,max_near_joint_change_mm=max_pair_gap*1000.)
    with out.open("x",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2);f.write("\n")

if __name__=="__main__":
    (p,)=sys.argv[sys.argv.index("--")+1:]
    main(Path(p))
