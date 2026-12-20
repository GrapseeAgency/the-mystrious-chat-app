"""Build the distinct R10 editable Maple grip derivative; never save over R9.

Blender 4.3.2 args after --: baseline.blend pinned_r9_fit.py R10.blend author_receipt.json
The temporary evaluation scene links actual original datablocks (not duplicates).
No camera, scene, original tree/modifier/action or original toe mesh is edited.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import bpy

BASE_BLOB = "4fe8b82a1d05a73c005fd5a5c6dc105a0c36a816"


def require(condition, detail):
    if not condition:
        raise RuntimeError(repr(detail))


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load_pin(path):
    original=Path(path).read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(original)).encode("ascii")+b"\0"+original).hexdigest()
    require(blob==BASE_BLOB,"untelemetried original author source")
    spec=importlib.util.spec_from_file_location("pinned_r9_fit",path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def temporary_scene(scene, objects):
    """Link only transitive object dependencies of the evaluated donor grips."""
    out=bpy.data.scenes.new("TEMP Maple R10 no-save evaluation scope")
    out.render.fps=scene.render.fps
    out.render.fps_base=scene.render.fps_base
    out.render.frame_map_old=scene.render.frame_map_old
    out.render.frame_map_new=scene.render.frame_map_new
    out.frame_start=scene.frame_start
    out.frame_end=scene.frame_end
    deps=set()
    checked_groups=set()

    def visit_value(value,purpose):
        if isinstance(value,bpy.types.Object):
            add(value)
        elif isinstance(value,bpy.types.Collection) or isinstance(value,bpy.types.Scene):
            raise RuntimeError(f"unsupported collection or scene dependency: {purpose}: {value.name}")

    def node_deps(tree):
        if tree in checked_groups:
            return
        checked_groups.add(tree)
        for n in tree.nodes:
            if getattr(n,"node_tree",None):
                node_deps(n.node_tree)
            for socket in n.inputs:
                if not socket.is_linked and hasattr(socket,"default_value"):
                    visit_value(socket.default_value,(tree.name,n.name,socket.name))
 
    def add(obj):
        if obj in deps:
            return
        require(obj.name in scene.objects, (obj.name,"dependency not in published scene"))
        deps.add(obj)
        out.collection.objects.link(obj)
        if obj.parent:
            add(obj.parent)
        for m in obj.modifiers:
            if m.type=="LATTICE":
                require(m.object is not None,(obj.name,m.name,"missing lattice"))
                add(m.object)
            elif m.type=="NODES":
                require(m.node_group is not None,(obj.name,m.name,"missing geometry nodes"))
                node_deps(m.node_group)
                for k,value in m.items():
                    visit_value(value,(obj.name,m.name,k))
            else:
                # Do not assume an unknown modifier's collection/target closure.
                raise RuntimeError(f"unsupported modifier on {obj.name}: {m.name}/{m.type}")
        for c in obj.constraints:
            if hasattr(c,"target") and c.target:
                add(c.target)
            if hasattr(c,"targets"):
                for sub in c.targets:
                    if sub.target:
                        add(sub.target)
        for owner in (obj,obj.data,getattr(obj.data,"shape_keys",None)):
            a=getattr(owner,"animation_data",None)
            if not a:
                continue
            for channel in a.drivers:
                for variable in channel.driver.variables:
                    for target in variable.targets:
                        if target.id:
                            visit_value(target.id,(obj.name,channel.data_path,variable.name))
    for o in objects:
        add(o)
    bpy.context.window.scene=out
    return out


def author():
    require(bpy.app.version==(4,3,2),("require Blender 4.3.2",bpy.app.version_string))
    args=sys.argv[sys.argv.index("--")+1:]
    require(len(args)==4,"expected R9, pinned grip script, new R10 path, and new receipt")
    src, fit_path, out, proof = (Path(a).resolve() for a in args)
    require(src==Path(bpy.data.filepath).resolve() and out.suffix==".blend" and
            src!=out and out!=proof and src!=proof and not out.exists() and not proof.exists(),
            "different new output required")
    g=load_pin(fit_path)
    require(digest(src)==g.BASE,"exact published R9 master did not match")
    scene=bpy.data.scenes[g.SCENE]
    original_scene=bpy.context.window.scene
    native_scenes={s.name:s.frame_current_final for s in bpy.data.scenes}
    studies=[]
    linked=set()
    for spec in g.SITES:
        name,branch,ring,ids,radius,begin,end=spec
        seat,wood=g.resolve_study(scene,branch,ids)
        tracks=g.resolve_digits(seat,radius)
        studies.append((spec,seat,wood,tracks))
        linked.update([seat,wood,*tracks])
    light=temporary_scene(scene,linked)
    light_count=len(light.objects)
    require(light_count<60,("unbounded donor dependencies",light_count))
    reports=[]
    for (name,branch,ring,ids,radius,begin,end), seat,wood,tracks in studies:
        for f in range(begin,end+1):
            light.frame_set(f)
            live=g.Bark.live(seat,wood,ring,bpy.context.evaluated_depsgraph_get())
            for sign,digit,claw,samples in tracks.values():
                v,witness=g.fit(live,sign,digit,claw)
                samples.append((f,v,witness))
        retained=[g.animate_existing(obj,track[3]) for obj,track in tracks.items()]
        report=g.validate_evaluated_contacts(light,seat,wood,ring,begin,end,{o:q[3] for o,q in tracks.items()})
        for f in (begin-1,begin,end,end+1):
            light.frame_set(f)
            hidden=not begin <= f <= end
            require(all(o.hide_render==hidden and o.hide_viewport==hidden for o in tracks),
                    (name,f,"original seasonal visibility is not preserved"))
        require(report["contact_points"]==80*(2*(end-begin)+1),("missing native contacts",report))
        reports.append(dict(site=name,wood=branch,visible_interval=[begin,end],
                            original_editable_meshes=retained,**report))
        print("AUTHORED_MAPLE_R10",json.dumps(reports[-1]),flush=True)
    # Restore the original saved scene and identity before writing. Never leave
    # the evaluation scene, its collection links or a changed source time in output.
    # Switch UI context using a temporarily empty evaluated layer.  The source
    # layer's exact authored inclusion flags are restored before serialization;
    # do not request a fresh heavyweight depsgraph update after restoring them.
    # This also lets a native mesh author run with bounded cloud memory.
    excludes=[(child, bool(child.exclude)) for vl in original_scene.view_layers
              for child in vl.layer_collection.children]
    print("MAPLE_R10_RESTORE",len(excludes),len(original_scene.collection.objects),flush=True)
    for child, _ in excludes:
        child.exclude=True
    bpy.context.window.scene=original_scene
    bpy.data.scenes.remove(light)
    for child,state in excludes:
        child.exclude=state
    require(all(bool(child.exclude)==state for child,state in excludes),
            "temporary context restore changed original layer exclusions")
    print("MAPLE_R10_SOURCE_CONTEXT_RESTORED",flush=True)
    require({s.name:s.frame_current_final for s in bpy.data.scenes}==native_scenes,
            "temporary evaluation changed a stored source scene/time")
    receipt=dict(schema="maple-r10-real-native-grip-author-v1",
                 baseline_sha256=g.BASE,blend_version=bpy.app.version_string,native_dependency_objects=light_count,
                 results=reports,complete_visible_ranges=True,isolated_native_dependencies=True,
                 full_scene_evaluation_equivalence_pending=True,
                 scope="Existing Summer and Autumn white-eye digits and claws only; no flight, no app integration.")
    text=bpy.data.texts.new("Maple R10 | Native White-eye Grip Proof")
    text.write(json.dumps(receipt,indent=2)+"\n")
    bpy.context.preferences.filepaths.save_version=0
    require("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True),
            "new R10 native save failed")
    receipt["candidate_sha256"]=digest(out)
    receipt["candidate_bytes"]=out.stat().st_size
    with proof.open("x") as stream:
        stream.write(json.dumps(receipt,indent=2)+"\n")


if __name__=="__main__":
    author()
