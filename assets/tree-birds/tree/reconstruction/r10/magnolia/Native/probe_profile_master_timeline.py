
"""Cold Blender exact-file probe for Magnolia R10 Profile.
Run baseline and candidate separately in fresh Blender 4.3.2 processes.
This script never edits/saves a .blend. It captures editable source invariants,
representative native Profile branch/organ witnesses and two Orchard frames.
"""
import argparse,hashlib,importlib.util,json
from pathlib import Path
import sys
import bpy
import numpy as np

sys.dont_write_bytecode=True
ap=argparse.ArgumentParser()
ap.add_argument("--source",type=Path,required=True)
ap.add_argument("--mode",choices=("r9","r10"),required=True)
ap.add_argument("--expected",required=True)
ap.add_argument("--profile-only",action="store_true")
p=ap.parse_args(sys.argv[sys.argv.index("--")+1:])
src=p.source.read_bytes()
assert hashlib.sha256(src).hexdigest()=="386c2160a2125baea857804323c59f2ea9ecc4a13b168ff0222fbce27293ce8a"
spec=importlib.util.spec_from_file_location("exact_magnolia_r10_author",p.source)
author=importlib.util.module_from_spec(spec)
spec.loader.exec_module(author)
path=Path(bpy.data.filepath)
with path.open("rb") as f:
    file_hash=hashlib.file_digest(f,"sha256").hexdigest()
assert bpy.app.version[:3]==(4,3,2) and file_hash==p.expected and path.is_file()
assert (file_hash==author.PARENT_SHA)==(p.mode=="r9")
PROFILE=(1258,4199,4200,4201,4909,4911,5500,6249,6250,6251,7000,7800,8649,8650,8651,9564)
ORCHARD=(1258,9552)

def original_assets():
    """Check editable source cages, material links, original object/shape actions,
    scenes, camera/lens linkage, and original hidden branch-contact proxies.
    """
    out={}
    for scene in bpy.data.scenes:
        h=hashlib.sha256()
        def add(*a):
            for item in a:
                if isinstance(item,bytes):
                    h.update(item)
                else:
                    h.update(str(item).encode())
                h.update(b"\0")
        def key_coords(key):
            arr=np.empty(3*len(key.data),dtype="<f4")
            key.data.foreach_get("co",arr)
            return arr.tobytes()
        def actions(animated_id):
            a=animated_id.animation_data
            if not a:
                return None
            return (a.action.name if a.action else None,
                    tuple((d.data_path,d.array_index,d.driver.expression) for d in a.drivers),
                    tuple((t.name,tuple((s.name,s.action.name if s.action else None,s.frame_start,s.frame_end)
                                        for s in t.strips)) for t in a.nla_tracks))
        for o in sorted(scene.objects,key=lambda x:x.name):
            add(o.name,o.type,o.data.name if o.data else None, o.parent.name if o.parent else None,
                actions(o),list(o.keys()))
            for m in o.modifiers:
                add(m.name,m.type,m.show_viewport,m.show_render,m.node_group.name if m.type=="NODES" and m.node_group else None)
            if o.type=="MESH":
                m=o.data
                add(author.xyz(m).tobytes(),len(m.edges),len(m.polygons),len(m.loops),
                    tuple(x.name if x else None for x in m.materials))
                if m.shape_keys:
                    add(m.shape_keys.name,actions(m.shape_keys))
                    for k in m.shape_keys.key_blocks:
                        add(k.name,key_coords(k))
            elif o.type=="CAMERA":
                c=o.data
                add(c.name,c.type,c.lens,c.ortho_scale,c.shift_x,c.shift_y,actions(c))
            elif o.type=="ARMATURE":
                add(tuple((b.name,b.parent.name if b.parent else None,
                           tuple(tuple(row) for row in b.matrix_local)) for b in o.data.bones))
            if o.get("R9 Magnolia | inherited pre-overlay contact"):
                add(o.get("R9 Magnolia | inherited pre-overlay contact"))
        add(scene.camera.name if scene.camera else None,scene.frame_start,scene.frame_end,scene.render.engine,
            scene.render.resolution_x,scene.render.resolution_y,scene.render.fps,scene.render.resolution_percentage,
            [(m.name,m.frame,m.camera.name if m.camera else None) for m in scene.timeline_markers])
        out[scene.name]={"sha256":h.hexdigest(),"objects":len(scene.objects)}
    return out

def visible_axes(scene,d,group):
    axes=[o for o in author.profile_targets(scene,group) if o.get("V67 ID")]
    return {o["V67 ID"]:o for o in axes if not o.evaluated_get(d).hide_render}

def matrix_camera(scene,deps):
    c=scene.camera.evaluated_get(deps)
    s=scene.render
    mat=c.calc_matrix_camera(deps,x=s.resolution_x,y=s.resolution_y,scale_x=s.pixel_aspect_x,scale_y=s.pixel_aspect_y)
    return c.name,np.array(mat@c.matrix_world.inverted()).tolist()

def pos(o,deps):
    e=o.evaluated_get(deps)
    mat=np.asarray(e.matrix_world,dtype=float)
    xyz=author.xyz(e.data)@mat[:3,:3].T+mat[:3,3]
    return xyz,e

def snap(scene,frame,group,sample):
    scene.frame_set(frame)
    deps=bpy.context.evaluated_depsgraph_get()
    rows={}
    for k in sorted(sample):
        o=sample[k]
        xyz,e=pos(o,deps)
        if len(xyz):
            j=np.unique(np.r_[np.arange(min(16,len(xyz))),np.linspace(0,len(xyz)-1,23,dtype=int)])
            pts=xyz[j].tolist()
        else:
            pts=[]
        rows[k]={"points":pts,"flags":[bool(e.hide_render),bool(e.hide_viewport)],
                 "count":len(xyz),"topology":[len(e.data.edges),len(e.data.polygons),len(e.data.loops)]}
    vis=visible_axes(scene,deps,group)
    birds={}
    for o in scene.objects:
        if o.get("Magnolia R9 ambient avifauna part") == "rig" and o.type=="ARMATURE":
            e=o.evaluated_get(deps)
            birds[o.name]={"flags":[bool(e.hide_render),bool(e.hide_viewport)],
                           "matrix":np.asarray(e.matrix_world).tolist(),
                           "pose":{b.name:np.asarray(b.matrix).tolist() for b in e.pose.bones}}
    assert len(birds)==1
    # The camera and seasonal visibility remain exact; rigid instance roster,
    # non-translation matrices and position for a deterministic selected subset.
    banks={}
    for it in deps.object_instances:
        if it.is_instance:
            k=(it.parent.original.name,it.object.original.name,tuple(it.persistent_id))
            if k in banks:
                raise ValueError(f"ambiguous native donor: {k}")
            banks[k]=np.asarray(it.matrix_world,dtype="<f4").copy()
    ordered=sorted(banks)
    frame_bank=hashlib.sha256()
    keep=ordered[::max(1,len(ordered)//8)]
    for k in ordered:
        frame_bank.update(repr(k).encode())
        frame_bank.update(banks[k][:,:3].tobytes())
    return {"cam":matrix_camera(scene,deps),"axes":rows,"visible_roster":sorted(vis),"bird":birds,
            "donor_count":len(ordered),"donor_roster_and_rotation_sha":frame_bank.hexdigest(),
            "sample_donor_centers":{repr(k):banks[k][:3,3].tolist() for k in keep}}

def tree_slot(scene,prefix,frames):
    bpy.context.window.scene=scene
    group=bpy.data.node_groups[prefix]
    all_axes={o.get("V67 ID"):o for o in author.profile_targets(scene,group) if o.get("V67 ID")}
    assert len(all_axes)==1016
    # Static roster of three trunk-connected branches selected from the native
    # junction graph, plus the trunk, keeps full timeline comparisons cheap.
    labels=("trunk",author.LOWER_SCAFFOLD_ID)
    direct=sorted(k for k,o in all_axes.items() if o.get("support")=="trunk" and k not in labels)
    chosen=[k for k in ("trunk-0","trunk-1","trunk-2","trunk-lateSkirtRight") if k in direct]
    assert len(chosen)>=2, chosen
    wanted={k:all_axes[k] for k in (*labels,*chosen)}
    assert wanted[author.LOWER_SCAFFOLD_ID].get("support")=="trunk"
    for f in frames:
        row=snap(scene,f,group,wanted)
        print("MAGNOLIA TIMELINE "+json.dumps({"scene":scene.name,"frame":f,**row},sort_keys=True),flush=True)
    return len(wanted)

print("MAGNOLIA MASTER "+json.dumps({"path":path.name,"bytes":path.stat().st_size,"sha256":file_hash,
                                   "mode":p.mode,"source":original_assets()},sort_keys=True),flush=True)
g=bpy.data.node_groups[author.GROUP]
assert (g.nodes.get(author.LABEL) is not None)==(p.mode=="r10")
for key,target in author.PORTS.items():
    links=g.nodes[target].inputs[1].links
    assert len(links)==1
    name=links[0].from_node.name
    assert name == ("R10 | "+key+" succession" if p.mode=="r10" else author.PRIOR),name
tree_slot(bpy.data.scenes[author.PROFILE_SCENE],author.GROUP,PROFILE)
if not p.profile_only:
    tree_slot(bpy.data.scenes["01 • Magnolia | Orchard"],"R9 Magnolia | orchard | protected collar",ORCHARD)
print("MAGNOLIA COLD PROBE COMPLETE",flush=True)
