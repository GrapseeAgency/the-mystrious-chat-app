"""Maple R9 stored lineage gate for the GitHub-native publisher.

Open exact R8 at startup; arguments are the generated R9 file, compact known dry receipt, and a new audit path.
This checks saved editability/inheritance, not the fixed camera artistic review.
"""
from hashlib import sha256,file_digest
from pathlib import Path
import json, sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from air_between_the_boughs import MASTER, NS, SCENE, ORIGIN, R8_NOTE, require
from perched_white_eyes import BNS

def stable(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()

def observe():
    d=bpy.data; rows={}
    layers={}
    f=sha256(); m=sha256(); a=sha256(); t=sha256(); seeds=0
    for o in sorted((q for q in d.objects if not q.name.startswith(BNS)),key=lambda q:q.name):
        obj_glue=[o.type,o.parent.name if o.parent else None,
                  list(o.location),list(o.rotation_euler),list(o.rotation_quaternion),list(o.scale),
                  o.hide_render,getattr(o.data,"name",None),o.get("source_parent_id"),
                  o.get("source_organ_id"),o.get("source_first_vertex"),o.get("parent_stigma"),
                  [(p.name,p.type,getattr(getattr(p,"target",None),"name",None)) for p in o.constraints]]
        if o.get("source_first_vertex") is not None:seeds+=1
        mods=[(p.name,p.type,getattr(getattr(p,"node_group",None),"name",None))
              for p in o.modifiers if p.name!=NS]
        f.update(stable([o.name,obj_glue,mods]))
        new=[(p.name,p.type,getattr(getattr(p,"node_group",None),"name",None),i==len(o.modifiers)-1)
             for i,p in enumerate(o.modifiers) if p.name==NS]
        if new:layers[o.name]=new
    for p in sorted((q for q in d.meshes if not q.name.startswith(BNS)),key=lambda q:q.name):
        v=np.empty(len(p.vertices)*3,np.float32);p.vertices.foreach_get("co",v)
        l=np.empty(len(p.loops),np.int32);p.loops.foreach_get("vertex_index",l)
        m.update(stable([p.name,len(p.vertices),len(p.polygons),[q.name if q else None for q in p.materials]]))
        m.update(v.tobytes());m.update(l.tobytes())
        # Hash all native shape keys and every leaf bank identity/landing point.
        for q in p.shape_keys.key_blocks if p.shape_keys else ():
            d0=np.empty(len(q.data)*3,np.float32);q.data.foreach_get("co",d0)
            m.update(stable([q.name,q.relative_key.name]));m.update(d0.tobytes())
        for name in ("variant","shoot_id","landing_point_m","wr_touch","wr_slide","float_days","abscission"):
            attr=p.attributes.get(name)
            if attr is None:continue
            vec=attr.data_type=="FLOAT_VECTOR"; dtype=np.int32 if attr.data_type=="INT" else np.float32
            data=np.empty(len(attr.data)*(3 if vec else 1),dtype);attr.data.foreach_get("vector" if vec else "value",data)
            m.update(stable([name,attr.domain,attr.data_type]));m.update(data.tobytes())
    for p in sorted((q for q in d.actions if not q.name.startswith(BNS)),key=lambda q:q.name):
        a.update(stable(p.name))
        for k in p.fcurves:
            a.update(stable([k.data_path,k.array_index,k.extrapolation]))
            for q in k.keyframe_points:
                a.update(stable([list(q.co),list(q.handle_left),list(q.handle_right),q.interpolation,q.easing]))
    for s in sorted(d.scenes,key=lambda q:q.name):
        row=dict(name=s.name,camera=s.camera.name if s.camera else None,
                 frame=[s.frame_start,s.frame_end,s.frame_current],objects=sorted(o.name for o in s.objects if not o.name.startswith(BNS)),
                 markers=[(p.name,p.frame) for p in s.timeline_markers],
                 timeline=[(p.name,p.type,p.frame_final_start,p.frame_final_end,getattr(getattr(p,"scene",None),"name",None))
                           for p in s.sequence_editor.sequences_all] if s.sequence_editor else [])
        t.update(stable(row));rows[s.name]=[row["camera"],row["frame"]]
    return dict(stored_object_and_base_modifier_fingerprint=f.hexdigest(),mesh_keys_and_landings_fingerprint=m.hexdigest(),
                existing_action_fingerprint=a.hexdigest(),scene_camera_and_timeline_fingerprint=t.hexdigest(),
                old_object_count=sum(not o.name.startswith(BNS) for o in d.objects),old_meshed_seed_origins=seeds,
                scene_camera_bounds=rows,additive_layers=layers)

def verify(candidate,known_receipt,report):
    expected=json.loads(known_receipt.read_text(encoding='utf-8'))
    path=Path(bpy.data.filepath)
    with path.open("rb") as f: require(file_digest(f,"sha256").hexdigest()==MASTER,"wrong native R8 source")
    old=observe(); require(not old.pop("additive_layers"),"author layer already in input")
    require("FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(candidate.resolve()),use_scripts=False,load_ui=False),"candidate failed to reopen")
    new=observe(); layers=new.pop("additive_layers")
    require(old==new,[(k,old[k],new[k]) for k in old if old[k]!=new[k]])
    r=json.loads(bpy.data.texts[NS].as_string()); require(bpy.data.texts.get(R8_NOTE) is not None,"R8 editable source ledger missing")
    require(set(layers)==set(r["targets"]),"saved field not attached to exact author targets")
    target_sha=sha256(("\n".join(sorted(layers))+"\n").encode()).hexdigest()
    require(len(layers)==expected["integrated_target_count"] and target_sha==expected["target_name_manifest_sha256"],
            "reopened author target manifest differs from independently validated dry run")
    require(r["input_sha256"]==expected["input_sha256"] and r["root_id"]==expected["root_id"],
            "native root or exact R8 ancestry is not the validated source")
    require(all(v==[(NS,"NODES",NS,True)] for v in layers.values()),"field not appended exactly once after inherited stacks")
    require(not any(name in bpy.data.scenes[ORIGIN].objects for name in layers),"the standalone seedling scene was changed")
    g=bpy.data.node_groups[NS]; require(g.is_modifier and any(x.bl_idname=="GeometryNodeSetPosition" for x in g.nodes),"editable native graph absent")
    require(not bpy.utils.blend_paths(absolute=False,packed=False),"unexpected external unpacked assets")
    bird=json.loads(bpy.data.texts[BNS].as_string())
    coll=bpy.data.collections[BNS]
    s=bpy.data.scenes[SCENE]
    require(coll.name in s.collection.children and coll.name not in bpy.data.scenes[ORIGIN].collection.children,
            "seasonal bird study leaked into original seedling stage")
    seats=[o for o in coll.objects if o.type=="EMPTY" and o.parent_type=="VERTEX_3" and o.parent is not None]
    require(len(seats)==len(bird["subjects"])==2,"expected two real archived vertex-parented branch seats")
    original_seats={r["subject"]:r for r in expected["perch_studies"]["subjects"]}
    for q in seats:
        record=next(r for r in bird["subjects"] if r["wood"]==q.parent.name and list(q.parent_vertices)==r["vertex_parent"])
        expected_record=original_seats[record["subject"]]
        keys=("native_ring","wood","vertex_parent","source_frame_interval","renderable_parts")
        require(all(expected_record[k]==record[k] for k in keys), "reopened study does not use the exact dry-run native seat")
        require(abs(expected_record["radius_mm"]-record["radius_mm"])<.01, "native diameter differs from the validated seat")
        require(q.parent.name in layers and len(record["live_anchor_observations"])==3,
                "missing stored season/real twig witness for archived white-eye")
        require(all(x[1]<3.5 for x in record["live_anchor_observations"]),"bird support readback outside published margin")
    require(sum(o.type=="MESH" for o in coll.objects)==sum(r["renderable_parts"]for r in bird["subjects"]),
            "missing actual editable bird meshes after reopen")
    with candidate.open("rb") as f:h=file_digest(f,"sha256").hexdigest()
    data=dict(unchanged=old,editable_crown_geometry_node_count=len(g.nodes),edited_original_object_count=len(layers),
              root_id=bpy.data.scenes[SCENE]["tree_root_id"],new_scene_sha256=h,perch_studies=bird,
              target_name_manifest_sha256=target_sha,
              branch_fan_reconstruction_only=True,older_r9_recovered=False)
    with report.open("x",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
        f.write("\n")
    print("MAPLE R9 REOPEN",len(layers),"additive targets; native object/mesh/key/action/scene fingerprints exact",h)

if __name__=="__main__":
    verify(*map(Path,sys.argv[sys.argv.index("--")+1:]))
