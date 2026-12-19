"""Local diagnostic only: probe exact R8, no native asset saved, no publication."""
from hashlib import file_digest
import json
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from air_between_the_boughs import MASTER, SCENE, GROUND_GUARD, delta, make_graph

SOURCE="Wood 1e375a6a96f5213f56b651a6"
FIELDS={
  "r9_debug_world": "Read the shared world seat",
  "r9_debug_displacement": "Evaluated crown displacement in metres",
  "r9_debug_local": "Return displacement to local space",
}
FRAMES=(760,2897,3004)

def observe(o, dg, attrs=False):
    e=o.evaluated_get(dg); m=e.to_mesh()
    a=np.empty((len(m.vertices),3),np.float32)
    m.vertices.foreach_get("co",a.ravel())
    mat=np.asarray(e.matrix_world,dtype=float)
    data=dict(local=a,world=a.astype(float)@mat[:3,:3].T+mat[:3,3],matrix=mat.tolist())
    if attrs:
        data["debug"]={}
        for k in FIELDS:
            q=m.attributes.get(k)
            if q is not None:
                v=np.empty(a.shape,np.float32)
                q.data.foreach_get("vector",v.ravel()); data["debug"][k]=v
    e.to_mesh_clear()
    return data

def debug_graph():
    g=make_graph()
    move=g.nodes["Same motion; one continuous field on joined tissues"]
    source=move.inputs["Geometry"].links[0].from_socket
    for i,(k,node) in enumerate(FIELDS.items()):
        n=g.nodes.new("GeometryNodeStoreNamedAttribute")
        n.name=k;n.domain="POINT";n.data_type="FLOAT_VECTOR";n.location=(-300,-250*i)
        g.links.new(source,n.inputs["Geometry"])
        g.links.new(g.nodes[node].outputs[0],n.inputs["Value"])
        n.inputs["Name"].default_value=k
        source=n.outputs[0]
    g.links.new(source,move.inputs["Geometry"])
    return g

def range3(a):
    return [a.min(0).tolist(),a.max(0).tolist()] if len(a) else None

def error(a,b):
    return float(np.abs(a-b).max(initial=0.)) if a.shape==b.shape else "topology mismatch"

def sample_pair(s,o):
    bpy.context.window.scene=s
    r={}
    g=debug_graph()
    m=o.modifiers.new("Diagnostic only, unsaved","NODES")
    m.node_group=g;m.show_viewport=False
    for f in FRAMES:
        # Force all three observations at a single frame and compare disabled-
        # active-disabled. Then compare a second start after winter below.
        states=[]
        for active in (False,True,False):
            m.show_viewport=active;s.frame_set(f);bpy.context.view_layer.update()
            states.append(observe(o,bpy.context.evaluated_depsgraph_get(),attrs=active))
        a,b,c=states;v=b.get("debug",{});p=a["world"];native=b["world"]
        x=delta(p)
        row=dict(frame=f,pre_matrix=a["matrix"],with_matrix=b["matrix"],
                 input_extent=range3(p),input_repeat_error_m=error(p,c["world"]),
                 output_extent=range3(native),measured_move=range3(native-p) if native.shape==p.shape else None,
                 ref_move=range3(x),native_ref_error_m=error(native,p+x),
                 vertices=[len(z["world"])for z in states], debug_channels=sorted(v))
        if v.keys()==FIELDS.keys():
            w=v["r9_debug_world"]; ref=v["r9_debug_displacement"]; lv=v["r9_debug_local"]
            A=np.array(b["matrix"])
            row.update(world_argument_error_m=error(w,p),own_field_error_m=error(ref,delta(w)),
                       debug_translation_to_rna_world_error_m=error(lv@A[:3,:3].T,ref),
                       output_from_instrumented_input_error_m=error(native,w+ref),
                       inferred_original_input_drift_m=error(native-ref,p))
        if len(p)and p.shape==native.shape:
            safe=p[:,2]<=GROUND_GUARD-1e-5
            row.update(protected_count=int(safe.sum()),protected_residual_m=error(native[safe],p[safe]))
        r[str(f)]=row
        print("R9 NATIVE FOCUSED DEBUG",s.name,o.name,json.dumps(row,sort_keys=True),flush=True)
    bpy.context.window.scene=s;m.show_viewport=False
    s.frame_set(760);bpy.context.view_layer.update()
    a=observe(o,bpy.context.evaluated_depsgraph_get())
    r["warm_760_input_extent"]=range3(a["world"])
    o.modifiers.remove(m)
    return r

def compact_clone(s,o):
    c=bpy.data.scenes.new("Diagnostic only | clone using old harness rules")
    bpy.context.window.scene=c
    copies={}
    def duplicate(ob):
        if ob in copies:return copies[ob]
        b=ob.copy();b.name="Diagnostic only | "+ob.name
        c.collection.objects.link(b);copies[ob]=b
        b.hide_viewport=False;b.hide_render=False;b.hide_set(False)
        if ob.parent:b.parent=duplicate(ob.parent)
        for orig,dup in zip(ob.modifiers,b.modifiers):
            tar=getattr(orig,"object",None)
            if tar and dup.type=="LATTICE":dup.object=duplicate(tar)
        for orig,dup in zip(ob.constraints,b.constraints):
            tar=getattr(orig,"target",None)
            if tar:dup.target=duplicate(tar)
        return b
    return c,duplicate(o)

def main(report):
    with Path(bpy.data.filepath).open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=MASTER:raise RuntimeError("wrong input asset")
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s;s.frame_set(2897);bpy.context.view_layer.update()
    o=s.objects[SOURCE]
    original=sample_pair(s,o)
    s.frame_set(2897);bpy.context.view_layer.update()
    c,clone=compact_clone(s,o)
    copied=sample_pair(c,clone)
    with report.open("x",encoding="utf-8") as f:
        json.dump({"source":SOURCE,"reference_sha":MASTER,"original":original,"old_harness_clone":copied},f,indent=2)
    print("R9 native focused diagnostic finished. No asset saved.",flush=True)

if __name__=="__main__":
    (p,)=sys.argv[sys.argv.index("--")+1:]
    main(Path(p))
