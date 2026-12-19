"""R9 native hidden-cache diagnostic; no editable save and no repository write."""
from hashlib import sha256,file_digest
from pathlib import Path
import json,sys

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from air_between_the_boughs import MASTER,SCENE,delta,make_graph,targets

DORMANT="Wood 1e375a6a96f5213f56b651a6"
PROBE_FRAME="maple_native_debug_current_frame"
PROBE_PHASE="maple_native_debug_current_phase"

def arr(rows,key,n,dtype):
    x=np.empty(len(rows)*n,dtype)
    rows.foreach_get(key,x)
    return x.reshape((-1,n)) if n>1 else x

def fingerprint(o):
    m=o.data;h=sha256()
    def text(x):h.update(json.dumps(x,ensure_ascii=False,sort_keys=True).encode())
    h.update(arr(m.vertices,"co",3,np.float32).tobytes())
    h.update(arr(m.loops,"vertex_index",1,np.int32).tobytes())
    h.update(arr(m.polygons,"material_index",1,np.int32).tobytes())
    text([m.name,len(m.vertices),len(m.loops),o.get("source_organ_id"),o.get("source_parent_id"),
          [(x.name,x.data_type,x.domain) for x in m.attributes]])
    for k in m.shape_keys.key_blocks if m.shape_keys else ():
        text([k.name,k.relative_key.name]);h.update(arr(k.data,"co",3,np.float32).tobytes())
    for owner in (o,m.shape_keys):
        if owner is None or owner.animation_data is None or owner.animation_data.action is None:continue
        action=owner.animation_data.action;text(action.name)
        for c in action.fcurves:
            text([c.data_path,c.array_index,[(list(k.co),k.interpolation) for k in c.keyframe_points]])
    return h.hexdigest()

def sample(s,o):
    layer=bpy.context.view_layer
    layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    e=o.evaluated_get(dg)
    m=e.to_mesh()
    mat=np.asarray(e.matrix_world,dtype=float)
    v=arr(m.vertices,"co",3,np.float32)
    loop=arr(m.loops,"vertex_index",1,np.int32)
    native_attrs={}
    for k in (PROBE_FRAME,PROBE_PHASE):
        a=m.attributes.get(k)
        if a is not None:
            x=arr(a.data,"value",1,np.float32)
            native_attrs[k]=[float(x.min()),float(x.max())] if len(x) else []
    info=dict(frame=s.frame_current,raw_native_sha256=fingerprint(o),
              current_visibility=dict(real_hidden_viewport=bool(o.hide_viewport or e.hide_viewport),
                                      real_hidden_render=bool(o.hide_render or e.hide_render),
                                      layer_visible=o.visible_get(view_layer=layer),
                                      in_graph=o.name in {x.name for x in dg.objects},
                                      returned_evaluated_id=e.is_evaluated),
              marker_data=native_attrs,native_vertex_count=len(v),native_loop_count=len(loop),
              evaluated_loop_sha256=sha256(loop.tobytes()).hexdigest(),
              evaluated_local_sha256=sha256(v.tobytes()).hexdigest(),matrix=mat.tolist())
    e.to_mesh_clear()
    world=v.astype(float)@mat[:3,:3].T+mat[:3,3]
    return info,v,world

def magnitude(a,b):
    if a.shape!=b.shape:return None
    return float(np.max(np.abs(a-b),initial=0.))

def compare(a,b):
    info,p,w=a;info2,q,v=b
    return dict(raw_native_same=info["raw_native_sha256"]==info2["raw_native_sha256"],
                vertex_counts=[info["native_vertex_count"],info2["native_vertex_count"]],
                loop_counts=[info["native_loop_count"],info2["native_loop_count"]],
                loop_sha_same=info["evaluated_loop_sha256"]==info2["evaluated_loop_sha256"],
                local_equal=bool(np.array_equal(p,q)),local_abs_m=magnitude(p,q),world_abs_m=magnitude(w,v),
                world_matrix_abs=magnitude(np.array(info["matrix"]),np.array(info2["matrix"])),
                analytic_residual_m=magnitude(v,w+delta(w)),
                visibility_same=info["current_visibility"]==info2["current_visibility"])

def mechanics():
    g=make_graph()
    move=g.nodes["Same motion; one continuous field on joined tissues"]
    final=g.nodes["Same living tissue with separated tiers"]
    time=g.nodes.new("GeometryNodeInputSceneTime")
    source=move.outputs["Geometry"]
    marker={}
    for name in (PROBE_FRAME,PROBE_PHASE):
        n=g.nodes.new("GeometryNodeStoreNamedAttribute")
        n.domain="POINT";n.data_type="FLOAT"
        n.inputs["Name"].default_value=name
        g.links.new(source,n.inputs["Geometry"])
        source=n.outputs["Geometry"]
        marker[name]=n
    g.links.new(time.outputs["Frame"],marker[PROBE_FRAME].inputs["Value"])
    g.links.new(source,final.inputs["Geometry"])
    return g,move,marker[PROBE_PHASE].inputs["Value"]

def main(output):
    s=bpy.data.scenes[SCENE]
    with Path(bpy.data.filepath).open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=MASTER:raise RuntimeError("wrong exact published R8")
    if output.exists():raise RuntimeError("refuse overwrite")
    chosen,_,_=targets(s)
    bpy.context.window.scene=s
    o=s.objects[DORMANT]
    root=s.objects["Wood "+s["tree_root_id"]]
    records={}
    def f(label,frame):
        s.frame_set(frame)
        records[label]=sample(s,o)
        print("MAPLE HIDDEN EXACT INPUT",label,json.dumps(records[label][0],sort_keys=True),flush=True)
    f("original_summer_first",2897)
    f("original_juvenile_after_summer",760)
    f("original_summer_repeat",2897)
    f("original_winter_first",3004)
    f("original_juvenile_after_winter",760)
    # Match the old gate's final two scene stages before attaching all
    # production objects. The old gate does not recalculate at installation.
    s.frame_set(2897);s.frame_set(3004)
    g,move,phase=mechanics()
    for q in chosen:q.modifiers.new("Diagnostic invisible reset probe","NODES").node_group=g
    move.inputs["Selection"].default_value=False;phase.default_value=0
    f("off_juvenile_after_install_in_winter",760)
    f("off_summer",2897)
    f("off_juvenile_after_summer",760)
    f("off_winter",3004)
    f("off_juvenile_after_winter",760)
    move.inputs["Selection"].default_value=True;phase.default_value=1
    f("on_juvenile_same_frame",760)
    visible_control=sample(s,root)[0]
    f("on_mature_summer",2897)
    f("on_juvenile_warm_cache_after_summer",760)
    keys=[("original_juvenile_after_summer","original_juvenile_after_winter"),
          ("original_juvenile_after_summer","off_juvenile_after_install_in_winter"),
          ("original_juvenile_after_summer","off_juvenile_after_summer"),
          ("original_juvenile_after_winter","off_juvenile_after_winter"),
          ("off_juvenile_after_winter","on_juvenile_same_frame"),
          ("off_summer","on_mature_summer"),
          ("original_juvenile_after_summer","on_juvenile_warm_cache_after_summer")]
    comparisons={}
    for a,b in keys:
        p=compare(records[a],records[b]); comparisons[a+" -> "+b]=p
        print("MAPLE HIDDEN RESET COMPARISON",a,b,json.dumps(p,sort_keys=True),flush=True)
    with output.open("x",encoding="utf-8") as file:
        json.dump(dict(records={k:v[0] for k,v in records.items()},comparisons=comparisons,
                       active_juvenile_root_control=visible_control,target_count=len(chosen),
                       change_created_no_editable_master=True),file,ensure_ascii=False,indent=2)
        file.write("\n")

if __name__=="__main__":
    (p,)=sys.argv[sys.argv.index("--")+1:]
    main(Path(p))
