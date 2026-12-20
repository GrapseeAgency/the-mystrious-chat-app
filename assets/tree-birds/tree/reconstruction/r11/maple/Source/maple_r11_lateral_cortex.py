"""Maple R11 | Light at the Lateral. Exact-R10 data repair, no repaint.

Populate only the two missing fields of the existing Cortex shader on its
492 real lateral-shoot meshes. Birth comes from original authored extension
clocks, and light comes from the exact attached source ring's native signal.
No shader nodes, cameras, mesh vertices, topology, morphs, rigs, visibility,
original axes, or other geometry attributes are edited. No app code.
"""
import array
import hashlib
import importlib.util
import json
from math import isfinite
from pathlib import Path
import statistics
import sys

import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from maple_r11_ring_codec import infer_tube, encode_birth

BASE="6f0cb704f9a9e36c4ec14cfac36fa57bee022b578bcfd5ada8077f1d9c0304c3"
SCENE="Maple | Between the Lobes"
NAME="Maple R11 | Light at the Lateral"
GROUP="17 | Laterals in the light"
MAT="Cortex | fine juvenile grain; no mature fissures"
FIELDS=("bark_birth","bark_light")


def require(c,why):
    if not c: raise RuntimeError(repr(why))


def file_sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def fp(obj):
    """Actual native authored vertex/edge/face/shape data + existing action.
    Intentionally excludes only the two new point-domain attributes."""
    mesh=obj.data
    h=hashlib.sha256()
    for coll,field,kind,width in ((mesh.vertices,"co","f",3),(mesh.edges,"vertices","i",2),
                                  (mesh.loops,"vertex_index","i",1),(mesh.polygons,"loop_total","i",1)):
        vals=array.array(kind,[0])*(width*len(coll))
        coll.foreach_get(field,vals)
        h.update(vals.tobytes())
    if mesh.shape_keys:
        for k in mesh.shape_keys.key_blocks:
            v=array.array("f",[0])*(3*len(k.data))
            k.data.foreach_get("co",v);h.update(v.tobytes())
    structure=(obj.name,obj.data.name,tuple(m.name for m in obj.modifiers),
               obj.animation_data.action.name if obj.animation_data and obj.animation_data.action else "",
               tuple((a.name,a.domain,a.data_type) for a in mesh.attributes if a.name not in FIELDS))
    h.update(repr(structure).encode())
    return h.hexdigest()


def field(obj,name):
    a=obj.data.attributes.get(name)
    require(a is not None and a.domain=="POINT" and a.data_type=="FLOAT" and
            len(a.data)==len(obj.data.vertices),(obj.name,name,"field is not a native point scalar"))
    q=array.array("f",[0])*len(a.data);a.data.foreach_get("value",q)
    require(q and all(isfinite(x) for x in q),(obj.name,name,"non-finite native field"))
    return q


def shader_evidence():
    g=bpy.data.materials[MAT].node_tree
    birth=g.nodes["bark_birth"]; light=g.nodes["bark_light"]
    td=g.nodes["Time since extension"]
    wine=g.nodes["Wine on the sunny side"]
    require(birth.attribute_type=="GEOMETRY" and birth.attribute_name==FIELDS[0] and
            light.attribute_type=="GEOMETRY" and light.attribute_name==FIELDS[1],
            "attribute contract no longer matches R10")
    require(any(l.to_node==td for l in birth.outputs["Fac"].links) and
            any(l.to_node==wine for l in light.outputs["Fac"].links),
            "native age/light consumers no longer wired")
    require(td.type=="MATH" and td.operation=="SUBTRACT","age decoder is not native frame subtraction")
    routed=[]
    for i,s in enumerate(td.inputs):
        if s.is_linked:
            l=s.links[0];routed.append([i,l.from_node.name,l.from_socket.name])
    require(any(i==1 and n==birth.name for i,n,_ in routed),
            ("shader does not subtract birth from its native clock",routed))
    graph_sha=hashlib.sha256(repr((
        [(n.name,n.bl_idname,n.mute) for n in g.nodes],
        [(x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier) for x in g.links]
    )).encode()).hexdigest()
    require(td.inputs[0].is_linked and len(td.inputs[0].links)==1,"native shader calendar input is unbound")
    clk=td.inputs[0].links[0]
    data_path=clk.from_socket.path_from_id("default_value") if hasattr(clk.from_socket,"default_value") else None
    anim=g.animation_data
    drv=next((c.driver for c in (anim.drivers if anim else []) if c.data_path==data_path),None)
    act=next((c for c in (anim.action.fcurves if anim and anim.action else []) if c.data_path==data_path),None)
    clock=dict(node=clk.from_node.name,node_type=clk.from_node.bl_idname,socket=clk.from_socket.name,
               driver=drv.expression if drv else None,
               source_action=anim.action.name if act else None,
               action_probes=[(f,act.evaluate(f)) for f in (1,760,1490,2897,3004)] if act else [])
    return dict(name=MAT,nodes=len(g.nodes),links=len(g.links),graph_sha256=graph_sha,birth_consumer=td.name,
                inherited_clock=clock,
                birth_consumer_inputs=routed,light_consumer=wine.name,
                absent_geometry_attribute_default=0., age_offset_is_negative_birth=True)


def parent_profile(o):
    """Read actual native 16-sample circumferences, not a hypothetical age ramp."""
    B=field(o,FIELDS[0]); ring=16
    require(len(B)>=2*ring and len(B)%ring==0,(o.name,"original native ring count changed"))
    bands=[B[i:i+ring] for i in range(0,len(B),ring)]
    pattern=[statistics.fmean(q) for q in bands]
    require(all(max(q)-min(q)<.001 for q in bands) and
            all(b>=a-.0001 for a,b in zip(pattern,pattern[1:])),(o.name,"not a native base-to-tip age field"))
    span=pattern[-1]-pattern[0]
    require(span>0,(o.name,"original age gradient collapsed"))
    return pattern,tuple((a-pattern[0])/span for a in pattern)


def native_calibration(s,roots):
    offsets=[]; errors_start=[]; errors_tip=[]; errors_object=[]; born=[]; light=[]
    for o in roots.values():
        station,profile=parent_profile(o)
        U=field(o,FIELDS[1])
        start=o.get("spring_frame"); tip=o.get("tip_frame"); object_tip=o.get("summer_age")
        require(all(isinstance(v,(float,int)) and isfinite(v) for v in (start,tip,object_tip)) and start<tip,
                (o.name,"missing positive native origin clocks"))
        errors_start.append(abs(station[0]-(start+100.)))
        errors_tip.append(abs(station[-1]-(tip+100.)))
        errors_object.append(abs(station[-1]-(object_tip+100.)))
        p=len(profile)-1
        offsets.append(max(abs(t-i/p) for i,t in enumerate(profile)))
        born.extend((station[0],station[-1]))
        light.extend((min(U),max(U)))
    evidence=dict(native_source_count=len(roots),encoded_frame_offset=100.,
                  matched_encoded_base=sum(d<.001 for d in errors_start),
                  matched_encoded_tip=sum(d<.001 for d in errors_tip),
                  matched_encoded_object_tip=sum(d<.001 for d in errors_object),
                  max_base_error=max(errors_start),max_tip_error=max(errors_tip),
                  max_object_tip_error=max(errors_object),
                  maximum_normalized_donor_departure_from_linear_by_ring=max(offsets),
                  birth_range=[min(born),max(born)],light_range=[min(light),max(light)],
                  interpolation="Each lateral samples the actual normalized parent profile at its mesh rings.")
    print("MAPLE_R11_ORIGINAL_FIELD_CALIBRATION",json.dumps(evidence),flush=True)
    require(max(max(errors_start),max(errors_tip),max(errors_object))<.001,
            ("existing +100 base/tip clock not reproduced across original donors",evidence))
    return evidence

def r10_helper(path):
    b=Path(path).read_bytes()
    require(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==
            "9369a1440d7557cee7c247f83bd813a1f8c87582","unverified exact R10 dependency closure script")
    s=importlib.util.spec_from_file_location("retain_native_closure",path)
    mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod)
    return mod


def matrix_hash(o,scene,frames,strict,expect=None):
    stats=[]
    for frame in frames:
        scene.frame_set(int(frame),subframe=frame-int(frame))
        deps=bpy.context.evaluated_depsgraph_get()
        e=o.evaluated_get(deps);m=e.to_mesh(preserve_all_data_layers=True,depsgraph=deps)
        try:
            h=hashlib.sha256()
            xyz=array.array("f",[0])*(3*len(m.vertices))
            m.vertices.foreach_get("co",xyz)
            h.update(xyz.tobytes())
            edges=array.array("i",[0])*(2*len(m.edges))
            m.edges.foreach_get("vertices",edges)
            h.update(edges.tobytes())
            h.update(repr((bool(e.hide_render),bool(e.hide_viewport),tuple(tuple(r) for r in e.matrix_world))).encode())
            req_visible=not e.hide_render and not e.hide_viewport and len(m.vertices)>0
            require(req_visible,(o.name,frame,"not a genuine visible live lateral witness"))
            actual={}
            for name in FIELDS:
                a=m.attributes.get(name)
                if a is not None:
                    require(a.domain=="POINT" and a.data_type=="FLOAT",(o.name,name,"evaluated field changed domain"))
                    vals=array.array("f",[0])*len(a.data);a.data.foreach_get("value",vals)
                    require(vals,(o.name,frame,name,"field could not cross original modifiers"))
                    actual[name]=list(vals)
            if strict:
                require(set(actual)==set(FIELDS) and all(len(q)==len(expect[k]) and
                        max(abs(v-w) for v,w in zip(q,expect[k]))<.0005 for k,q in actual.items()),
                        (o.name,frame,"per-point shader field changed or was lost under native modifiers",
                         {k:(len(v),min(v),max(v)) for k,v in actual.items()}))
            else:
                require(not actual,(o.name,frame,"fields already supplied by the native geometry stack",actual))
            shader_inputs=({name:[min(actual[name]),max(actual[name])] for name in FIELDS}
                            if strict else {name:[0.,0.] for name in FIELDS})
            stats.append(dict(frame=frame,vertices=len(m.vertices),evaluated_visible=req_visible,
                              evaluated_sha=h.hexdigest(),fields=shader_inputs,
                              true_lateral_age_frame_offset=[-shader_inputs["bark_birth"][1],-shader_inputs["bark_birth"][0]]))
        finally:
            e.to_mesh_clear()
    return stats


def fields_from_parents(s,objects,roots,calibration,candidate=False):
    ledger=[]
    for o in objects:
        require(o.type=="MESH" and o.name.startswith("Lateral | ") and o.data.users==1 and
                len(o.material_slots)==1 and o.material_slots[0].material.name==MAT and
                (all(o.data.attributes.get(k) for k in FIELDS) if candidate else
                 not any(o.data.attributes.get(k) for k in FIELDS)),
                (o.name,"wrong/shared/already patched lateral"))
        require(tuple(m.type for m in o.modifiers)==("LATTICE","NODES") and
                o.modifiers[-1].node_group.name=="Maple R9 | Air Between the Boughs",
                (o.name,"native lateral modifier route changed"))
        parent=roots.get(o.get("source_parent_id"))
        require(parent is not None and parent!=o,(o.name,"unresolved actual original wood parent",o.get("source_parent_id")))
        light=field(parent,FIELDS[1])
        i=o.get("attachment_ring")
        u=o.get("attachment_along")
        a=o.get("extension_start")
        b=o.get("extension_end")
        require(isinstance(i,int) and not isinstance(i,bool) and 0<=i<len(light)//16 and
                isinstance(u,(int,float)) and 0<=u<=1 and
                isinstance(a,(int,float)) and isinstance(b,(int,float)) and isfinite(a) and isfinite(b) and a<=b<=s.frame_end,
                (o.name,"invalid native lateral attachment/growth clocks",i,u,a,b,len(light)))
        ring=light[16*i:16*(i+1)]
        luminance=statistics.fmean(ring)
        age=o.get("summer_age")
        require(isinstance(age,(int,float)) and isfinite(age) and a<age<=s.frame_end,
                (o.name,"missing original positive lateral tip clock",age,a,b))
        _,profile=parent_profile(parent)
        native_edges=[tuple(p.vertices) for p in o.data.edges]
        try:
            tube=infer_tube(len(o.data.vertices),native_edges)
        except ValueError as e:
            faces=[tuple(p.vertices) for p in o.data.polygons[:8]]
            raise RuntimeError((o.name,len(o.data.vertices),len(native_edges),faces,str(e))) from e
        values=encode_birth(tube,profile,float(a),float(age),calibration["encoded_frame_offset"])
        require(len(values)==len(o.data.vertices) and 0<=luminance<=1 and all(isfinite(v) and v>=0 for v in values),
                (o.name,"invalid computed native point chronology/light",luminance))
        ledger.append((o,{"bark_birth":values,"bark_light":[luminance]*len(values)},
                       dict(parent=parent.name,attachment_ring=i,attachment_along=u,
                            authored_extension=[a,b],existing_cortex_object_clock=float(age),
                            extent_end_to_cortex_clock_delta=float(age)-float(b),
                            parent_light_range=[min(ring),max(ring)],radial_vertices=tube.width,
                            native_rings=tube.rings,cap_stations=tube.end_centres)))
    return ledger


def original_donor_digest(roots):
    h=hashlib.sha256()
    for k,o in sorted(roots.items()):
        h.update(k.encode())
        for name in FIELDS:
            h.update(field(o,name).tobytes())
    return h.hexdigest()


def restore_scene(previous,iso,all_times):
    held=[(c,bool(c.exclude)) for vl in previous.view_layers for c in vl.layer_collection.children]
    for c,_ in held:c.exclude=True
    bpy.context.window.scene=previous
    bpy.data.scenes.remove(iso)
    for c,state in held:c.exclude=state
    require(all(c.exclude==state for c,state in held) and
            {s.name:s.frame_current_final for s in bpy.data.scenes}==all_times,
            "original timeline or view layers changed")


def main():
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args) in (2,3),"Expected pinned R10 closure author, new receipt [new master].")
    helper,rec=args[:2]
    path=Path(rec).resolve()
    out=Path(args[2]).resolve() if len(args)==3 else None
    src=Path(bpy.data.filepath).resolve()
    require(path!=src and out!=src and path!=out and not path.exists() and not (out and out.exists()),"refusing overwrite")
    require(file_sha(src)==BASE,"not exact published Maple R10")
    s=bpy.data.scenes[SCENE]
    group=bpy.data.collections[GROUP]
    roots={o["source_organ_id"]:o for o in s.objects if o.type=="MESH" and o.name.startswith("Wood ")
           and isinstance(o.get("source_organ_id"),str)}
    calibration=native_calibration(s,roots)
    graph=shader_evidence()
    donor_sig=original_donor_digest(roots)
    pending=sorted((o for o in group.objects if o.name.startswith("Lateral | ")),key=lambda o:o.name)
    require(len(pending)==492,"wrong lateral source cohort count")
    ledger=fields_from_parents(s,pending,roots,calibration)
    print("MAPLE_R11_EXACT_PARENTS_TUBE_SIGNATURES",len({d["parent"] for _,_,d in ledger}),
          sorted({(d["radial_vertices"],d["native_rings"],d["cap_stations"]) for _,_,d in ledger}),flush=True)
    # Use same source branch and evaluation date before/after each edit.
    catalog=sorted(ledger,key=lambda p:(min(p[1]["bark_birth"]),p[0].name))
    witnesses=[catalog[q] for q in (0,98,196,294,392,491)]
    previous=bpy.context.window.scene
    clocks={v.name:v.frame_current_final for v in bpy.data.scenes}
    dep=r10_helper(helper).temporary_scene(s,[o for o,_,_ in witnesses])
    native_before={}
    for o,q,c in witnesses:
        end=c["authored_extension"][1]
        fs=[end+2,end+43.5]
        native_before[o]=matrix_hash(o,dep,fs,False)
    old_raw={o:fp(o) for o,_,_ in ledger}
    for o,vals,c in ledger:
        for key,x in vals.items():
            a=o.data.attributes.new(key,"FLOAT","POINT")
            native=array.array("f",x)
            a.data.foreach_set("value",native)
        o.data.update()
    require(all(fp(o)==old for o,old in old_raw.items()),"original bark geometry/actions or other data changed")
    experiments=[]
    for o,q,c in witnesses:
        end=c["authored_extension"][1]
        actual=matrix_hash(o,dep,[end+2,end+43.5],True,q)
        require([v["evaluated_sha"] for v in actual]==[v["evaluated_sha"] for v in native_before[o]],
                (o.name,"native wood shape, pose or visibility changed"))
        experiments.append(dict(lateral=o.name,values={k:[min(v),max(v)] for k,v in q.items()},
                                parent=c,before=native_before[o],after=actual))
    restore_scene(previous,dep,clocks)
    require(original_donor_digest(roots)==donor_sig,"original source-axis birth/light data changed")
    result=dict(schema="maple-r11-native-lateral-cortex-v1",source_sha256=BASE,material=graph,
                exact_laterals_repaired=len(ledger),new_point_fields=2*len(ledger),
                individual_point_values=sum(sum(len(v) for v in q.values()) for _,q,_ in ledger),
                original_wood_unchanged=len(roots),original_donor_fields_sha256=donor_sig,
                geometry_action_and_other_fields_exact=True,
                original_shader_unchanged= shader_evidence()==graph, native_calibration=calibration,
                bark_birth_interval=[min(min(q["bark_birth"]) for _,q,_ in ledger),max(max(q["bark_birth"]) for _,q,_ in ledger)],
                inherited_sunlight_range=[min(min(q["bark_light"]) for _,q,_ in ledger),max(max(q["bark_light"]) for _,q,_ in ledger)],
                independent_visible_modifier_stack_samples=len(experiments)*2, sample_receipts=experiments,
                scope="Two native Cortex data attributes on authored Maple laterals only. No rendered visual acceptance or app integration.")
    require(result["original_shader_unchanged"],"original native shader changed")
    print("MAPLE_R11_REAL_LATERALS_WITNESSED",result["exact_laterals_repaired"],len(experiments)*2,flush=True)
    if out:
        require(out.suffix==".blend" and bpy.data.texts.get(NAME) is None,"wrong or previous output")
        bpy.data.texts.new(NAME).write(json.dumps(result,indent=2)+"\n")
        bpy.context.preferences.filepaths.save_version=0
        require("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True),"new R11 save failed")
        result.update(candidate_bytes=out.stat().st_size,candidate_sha256=file_sha(out))
    with path.open("x") as f: f.write(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    main()
