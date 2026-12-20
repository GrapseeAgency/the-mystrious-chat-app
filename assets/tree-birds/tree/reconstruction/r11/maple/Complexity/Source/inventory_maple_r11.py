"""Bounded read-only viewport depsgraph inventory of exact published Maple R11."""
import array
from collections import Counter, defaultdict
from hashlib import file_digest
import json
from pathlib import Path
import re
import sys
import time

import bpy

SHA="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
COMMIT="5593abf167cb595431aa0c5a9ca3071004fd7b8c"
SCENE="Maple | Between the Lobes"
LEDGER="Maple | Staying with the Moss · Edit ledger"
AUTHORED_SAMPLES=(("juvenile",760),("adult-summer",2897),("adult-winter",3004))
CORTEX="Cortex | fine juvenile grain; no mature fissures"
KINDS={"MESH","CURVE","CURVES","SURFACE","FONT","META","POINTCLOUD","VOLUME","GPENCIL","GREASEPENCIL"}

def req(ok,value):
    if not ok: raise RuntimeError(repr(value))

def origin(o):
    return o.original if o and o.is_evaluated else o

def bucket(owner,source,leaf,coll):
    n=owner.name
    if n in leaf or source.name in leaf or "Editable leaf organs" in coll: return "leaf organs / banks"
    if n.startswith(("Wood ","Lateral |")) or any(x=="Source woody axes" for x in coll): return "wood / laterals"
    if any(x.startswith("18 | Under the leaves") for x in coll): return "flowers / samaras collection"
    if any("Recorded compact buds"==x for x in coll): return "recorded compact buds"
    if any("Permanent leaf scars"==x for x in coll): return "permanent leaf scars"
    if any("white eye" in x.lower() or "white-eye" in x.lower() or "white eye" in n.lower() or
           "white-eye" in n.lower() for x in coll): return "white-eyes"
    return "unclassified native geometry"

def material_sig(m):
    if not m.use_nodes or m.node_tree is None:return {"node_count":0}
    g=m.node_tree
    live=[n for n in g.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output]
    stack=list(live);visited=set()
    while stack:
        n=stack.pop()
        if n in visited:continue
        visited.add(n)
        stack.extend(l.from_node for s in n.inputs for l in s.links)
    by_name={n.name:n for n in visited}
    ad=g.animation_data
    return dict(node_count=len(g.nodes),upstream_types=dict(Counter(n.type for n in visited)),
                upstream_attrs=sorted({n.attribute_name for n in visited if n.type=="ATTRIBUTE"}),
                upstream_vertex_colors=sorted({n.layer_name for n in visited if n.type=="VERTEX_COLOR"}),
                upstream_images=sorted({n.image.name for n in visited if n.type=="TEX_IMAGE" and n.image}),
                upstream_groups=sorted({n.node_tree.name for n in visited if n.type=="GROUP" and n.node_tree}),
                upstream_animated_nodes=sorted(n for n in by_name if ad and any(
                    c.data_path.startswith(by_name[n].path_from_id()) for c in
                    list(ad.drivers)+(list(getattr(ad.action,"fcurves",[])) if ad.action else []))),
                output_surfaces=sorted({l.from_node.name for n in live for l in n.inputs["Surface"].links}))

def track_stat(o):
    a=o.animation_data
    a2=o.data.shape_keys.animation_data if o.type=="MESH" and o.data.shape_keys else None
    return dict(
        modifiers=Counter(m.type for m in o.modifiers),
        geometry_nodes={m.node_group.name for m in o.modifiers if m.type=="NODES" and m.node_group},
        differing_modifier_visibility=sum(m.show_render!=m.show_viewport for m in o.modifiers),
        actions=int(a is not None and a.action is not None),
        drivers=len(a.drivers) if a else 0, nla_tracks=len(a.nla_tracks) if a else 0,
        shape_key_actions=int(a2 is not None and a2.action is not None))

def main():
    out=Path(sys.argv[sys.argv.index("--")+1]); req(not out.exists(),"never overwrite evidence")
    path=Path(bpy.data.filepath)
    with path.open("rb") as f: req(file_digest(f,"sha256").hexdigest()==SHA,"wrong archive")
    req(tuple(bpy.app.version)==(4,3,2),bpy.app.version)
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s
    view=bpy.context.view_layer
    req(view.name in s.view_layers,"not native view layer")
    group_map=defaultdict(list)
    for c in s.collection.children:
        for p in c.all_objects: group_map[p.name].append(c.name)
    leaf={x["actor"] for x in json.loads(bpy.data.texts[LEDGER].as_string())["actors"]}
    req(len(leaf)==12 and all(s.objects.get(x) for x in leaf),("leaf bank lineage drift",leaf))
    all_mats=set();stats={};state_owners=set()
    print("MAPLE_INVENTORY_BEGIN",s.name,view.name,len(s.objects),len(group_map),flush=True)
    for stage,frame in AUTHORED_SAMPLES:
        start=time.monotonic()
        s.frame_set(frame);view.update()
        dep=bpy.context.evaluated_depsgraph_get()
        req(dep.mode=="VIEWPORT" and dep.scene.name==s.name,(dep.mode,dep.scene.name))
        source_owners=set()
        scopes=defaultdict(Counter);owners=defaultdict(Counter)
        unknown_types=Counter();unknown_names=Counter(); skip=Counter()
        ids={};all_geo=set();direct_geo=set();instanced_geo=set();native_layer_materials=set()
        sample_instance=[]
        instance_prototypes=defaultdict(Counter)
        direct_visibility=Counter()
        degenerate=Counter()
        for item in dep.object_instances:
            e=item.object
            if e is None or e.type not in KINDS:continue
            src=origin(e);parent=origin(item.parent);owner=(parent if item.is_instance and parent else src)
            if not item.show_self:
                skip["show_self false"]+=1;continue
            if not item.is_instance:
                has_base=src.name in view.objects
                visible=has_base and src.visible_get(view_layer=view)
                direct_visibility["eligible original layer member candidates"]+=int(has_base)
                direct_visibility["original base visible before render/viewport flags"]+=int(visible)
                direct_visibility["evaluated hide_viewport"]+=int(e.hide_viewport)
                direct_visibility["evaluated hide_render"]+=int(e.hide_render)
                if not visible or e.hide_viewport or e.hide_render:
                    skip["direct not eligible by original layer base and evaluated hide flags"]+=1;continue
            if item.is_instance and parent and item.parent.hide_render:
                skip["instance parent hide_render"]+=1;continue
            source_owners.add(owner.name)
            coll=group_map[owner.name] or ["(no top-level collection assignment)"]
            kind=bucket(owner,src,leaf,coll)
            groups=("joined top scope: "+" + ".join(sorted(coll)),kind)
            if e.type!="MESH":
                unknown_types[e.type]+=1
                unknown_names[(kind,owner.name)]+=1
                continue
            d=e.data
            if not d or not len(d.polygons):
                skip["mesh without surface polygons"]+=1;continue
            key=d.as_pointer()
            if key not in ids:
                mat_ids=array.array("i",[0])*len(d.polygons)
                d.polygons.foreach_get("material_index",mat_ids)
                used_slots=set(mat_ids)
                ids[key]=(len(d.vertices),len(d.loops)-2*len(d.polygons),len(used_slots),used_slots)
            verts,tris,parts,used_slots=ids[key]
            req(tris>=1,(d.name,verts,tris,parts))
            all_geo.add(key);(instanced_geo if item.is_instance else direct_geo).add(key)
            mats=tuple(e.material_slots[j].material.name for j in used_slots
                       if j<len(e.material_slots) and e.material_slots[j].material)
            all_mats.update(mats);native_layer_materials.update(mats)
            if item.is_instance:
                proto=instance_prototypes[(src.name,d.name,tuple(sorted(mats)))]
                proto["occurrences"]+=1;proto["triangles"]+=tris
            if any(ax.length_squared<=1e-16 for ax in item.matrix_world.to_3x3().col):
                degenerate[kind+" | occurrences"]+=1
                degenerate[kind+" | triangles"]+=tris
            for group in groups:
                c=scopes[group]
                c["mesh_occurrences"]+=1;c["triangles_if_expanded"]+=tris;c["vertices_if_expanded"]+=verts
                c["material_partitions_if_separate_per_occurrence"]+=parts
                mode="instance" if item.is_instance else "direct"
                c[mode+"_occurrences"]+=1;c[mode+"_triangles"]+=tris
            for c in (owners[owner.name],):
                c["mesh_occurrences"]+=1;c["triangles_if_expanded"]+=tris
                c["instance_triangles" if item.is_instance else "direct_triangles"]+=tris
            if item.is_instance and len(sample_instance)<12:
                sample_instance.append([owner.name,src.name,d.name,tris])
        stage_counts=Counter()
        for k,c in scopes.items():
            if not k.startswith("joined top scope:"):stage_counts.update(c)
        def unique(which):
            return dict(mesh_ids=len(which),native_vertices=sum(ids[m][0] for m in which),
                        triangles=sum(ids[m][1] for m in which))
        staged=dict(frame=frame,classification_totals=dict(stage_counts),
            direct_eval_buffers=unique(direct_geo),instance_eval_buffers=unique(instanced_geo),
            all_eval_buffers=unique(all_geo),reused_between_direct_and_instance=unique(direct_geo&instanced_geo),
            class_summary={k:dict(v) for k,v in sorted(scopes.items()) if not k.startswith("joined top scope:")},
            top_scope_summary={k.removeprefix("joined top scope: "):dict(v) for k,v in sorted(scopes.items()) if k.startswith("joined top scope:")},
            top_30_owners=sorted(((k,dict(v)) for k,v in owners.items()),
                                 key=lambda z:z[1]["triangles_if_expanded"],reverse=True)[:30],
            leaf_bank_owners={k:dict(v) for k,v in owners.items() if k in leaf},
            nonmesh_surface_count=dict(unknown_types),
            nonmesh_top_12=[[*k,v] for k,v in unknown_names.most_common(12)],
            skip=dict(skip),samples_of_instances=sample_instance,used_material_names=sorted(native_layer_materials),
            direct_visibility_diagnostics=dict(direct_visibility),near_zero_instance_or_direct_matrix_axes=dict(degenerate),
            instance_prototypes=[dict(source=k[0],mesh=k[1],materials=k[2],**dict(v))
                                 for k,v in sorted(instance_prototypes.items(),key=lambda z:(-z[1]["triangles"],z[0]))],
            scene_object_count=len(s.objects),depsgraph_object_count=len(dep.objects),owner_count=len(source_owners),
            elapsed_s=round(time.monotonic()-start,3))
        req(staged["classification_totals"].get("instance_occurrences",0)>0 and
            staged["class_summary"].get("wood / laterals",{}).get("direct_occurrences",0)>0,
            ("known native wood and organ instances must both be observable",stage,direct_visibility))
        partial=out.with_name(out.stem+"."+stage+".json")
        req(not partial.exists(),"never overwrite per-stage evidence")
        partial.write_text(json.dumps({"schema":"maple-r11-stage-inventory/1","commit":COMMIT,
                                        "archive_sha256":SHA,"scene":s.name,"view_layer":view.name,
                                        "stage":stage,"counts":staged},indent=2,sort_keys=True)+"\n")
        stats[stage]=staged;state_owners.update(source_owners)
        print("MAPLE_INVENTORY_STAGE",stage,frame,dict(stage_counts),unique(all_geo),dict(unknown_types),
              staged["elapsed_s"],flush=True)
    bark=material_sig(bpy.data.materials[CORTEX])
    req({"bark_birth","bark_light"}<=set(bark["upstream_attrs"]),"R11 live Cortex data must reach output")
    motion=defaultdict(lambda:dict(count=0,modifiers=Counter(),geometry_nodes=Counter(),
                  differing_modifier_visibility=0,actions=0,drivers=0,nla_tracks=0,shape_key_actions=0))
    for name in state_owners:
        o=s.objects.get(name)
        if not o:continue
        cat=bucket(o,o,leaf,group_map[name]);dst=motion[cat];tr=track_stat(o)
        dst["count"]+=1
        for k,v in tr.items():
            if isinstance(v,(Counter,set)):dst[k].update(v)
            else:dst[k]+=v
    result=dict(schema="maple-r11-native-viewport-inventory/1",commit=COMMIT,archive_sha256=SHA,
         archive_bytes=path.stat().st_size,scene=s.name,view_layer=view.name,blender=bpy.app.version_string,
         authored_frame_reference_commit="85df5b96c36e0072167e2ac1609f196f45cdef91",
         authored_frame_reference_source="assets/tree-birds/tree/reconstruction/r9/maple/Source/validate_native_crown.py",
         samples=stats,owner_motion=motion,native_cortex_output_ancestry=bark,
         native_materials={name:material_sig(bpy.data.materials[name]) for name in sorted(all_mats)},
         caveats=["Exact published scene, evaluated viewport dependency graph; no render graph, camera culling, export, GPU timing or app budget.",
                  "Triangles derived by exact n-gon triangulation face count (loop count minus twice polygon count); includes all eligible mesh occurrences, not GPU draw calls.",
                  "Only mesh surfaces counted; non-mesh surfaces are separately reported, not triangulated.",
                  "Unique mesh data IDs are potential reuse under the evaluated viewport graph, not a promise of byte-identical primitive layout or GPU instancing.",
                  "Per-occurrence triangles include repeated prototype geometry; direct means a depsgraph object, not proof a Geometry Nodes tree was never realized upstream.",
                  "Direct objects require original View Layer base membership/visibility and evaluated viewport and render flags. Instances use dependency graph show_self and the evaluated parent render flag. Counts include off-camera, visually occluded, material-transparent, and degenerate parts; reported degeneracy only checks near-zero world matrix axes, not per-node microscopic geometry or alpha. Render/viewport modifier queue differences are reported on original owners.",
                  "Authored frames 760/2897/3004 are independent existing juvenile/adult summer/winter samples, not a generic animation sample or sapling origin scene."])
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("MAPLE_INVENTORY_PASS",out,flush=True)

main()
