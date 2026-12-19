"""Read-only full save/reopen verification for reconstructed Fujidana R9.

blender -b --disable-autoexec Wisteria-R8-Yasumi-Rebuilt.blend -t 1 \
  --python-exit-code 17 --python verify-fujidana.py -- new-native-master.blend
"""
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np

R8="c8d0c69a80b5bd3d94cf721d0a25a82ddcd3d4b5d38ed09ac2417d9f7b8aee06"
ASSET="Fujidana · "
BIRD=ASSET+"Mejiro · "
DATES=(1,29,94,129,137,143,151,153,155,157,159,169,171,173,175,176,
       217,253,254,320,420,527,622,708,720,726,749,762,810,978,1016)
PROTECTED=("A · stem",*(f"A · root{n}" for n in range(3)),
           *(f"A · arm{n}" for n in range(6)),"Collar • growing apex",
           *(f"Hooked apex • {n:02}" for n in range(4)),
           "Bronze primordium • 00","Bronze primordium • 02",
           "Twining stem · 00","Mature twin · 0","Mature twin · 1")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def structure(names):
    objects=bpy.data.objects
    scene=bpy.context.scene
    inventory={name:(objects[name].type,
                    objects[name].parent.name if objects[name].parent else None,
                    objects[name].data.name if objects[name].data else None,
                    tuple(sorted(c.name for c in objects[name].users_collection)),
                    objects[name].animation_data.action.name if objects[name].animation_data and
                    objects[name].animation_data.action else None) for name in names}
    clock=[(n.name,n.frame) for n in scene.timeline_markers]
    assert (scene.frame_start,scene.frame_end)==(1,1092)
    original_camera=scene.camera.name
    return inventory,clock,original_camera


def action_keys(ob):
    if not ob.animation_data or not ob.animation_data.action:
        return None
    return tuple((c.data_path,c.array_index,c.mute,c.extrapolation,
                  tuple((tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)
                        for k in c.keyframe_points))
                 for c in ob.animation_data.action.fcurves)


def motion():
    s=bpy.context.scene
    sampled={}
    for f in DATES:
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        pose=[]
        for n in PROTECTED:
            e=bpy.data.objects[n].evaluated_get(dg)
            flags=(e.hide_render,e.hide_viewport)
            if all(flags):
                pose.append(flags)
                continue
            a=np.empty(len(e.data.vertices)*3,dtype="f")
            e.data.vertices.foreach_get("co",a)
            m=tuple(tuple(row) for row in e.matrix_world)
            pose.append((flags,m,len(a),hashlib.sha256(a.tobytes()).hexdigest()))
        sampled[f]=tuple(pose)
    return sampled


def visible(o):
    return not (o.hide_render or o.hide_viewport)


def bird_proof(c):
    scene=bpy.context.scene
    root=bpy.data.objects[BIRD+"native perch frame"]
    assert root in c.objects[:]
    branch=root.parent
    assert branch and branch.name.startswith("A · arm") and not branch.modifiers and not branch.constraints
    landed=[]
    for f in (1,94,155,708,720,726,749,762,978):
        scene.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        native=root.evaluated_get(dg)
        assert visible(native)==(708<=f<=762),(f,"bird visit visibility")
        if f not in (720,726,749):
            continue
        assert visible(branch.evaluated_get(dg)), (f,branch.name)
        inv=branch.evaluated_get(dg).matrix_world.inverted()
        tree=BVHTree.FromObject(branch,dg)
        w=branch.evaluated_get(dg).matrix_world
        landed.append(inv @ native.matrix_world.translation)
        for side in ("-1","+1"):
            toes=bpy.data.objects[BIRD+"natural grip "+side].evaluated_get(dg)
            assert visible(toes), (f,side)
            assert len(toes.data.splines)==5, (f,side)
            for spline in list(toes.data.splines)[1:]:
                for k in spline.points:
                    probe=toes.matrix_world @ k.co.xyz
                    hit,normal,_,_=tree.find_nearest(inv @ probe,.008)
                    assert hit is not None and normal is not None,(f,side,"toe off native twig")
                    dist=(probe-(w @ hit)).length
                    assert .00016<=dist<=.00120, (f,side,"toe surface clearance",dist)
    assert max((p-landed[0]).length for p in landed)<.0002,"bird slides on planted feet"
    return branch.name


def timber_proof(c, seats):
    s=bpy.context.scene
    support=[o for o in c.objects if o.type=="MESH" and
             any(tag in o.name for tag in ("cedar upright","long mortised header","upper batten"))]
    assert len(support)==12,"expected four uprights, two headers and six battens"
    anchors=[bpy.data.objects[a["arm"]] for a in seats]
    # Solid member overlap is a fail; placed straps may touch and the fieldstone
    # is deliberately embedded into the foot plane.
    for f in (420,726,978):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        for obj in support:
            assert visible(obj), (f,obj.name)
            if "cedar upright" in obj.name:
                bb=np.array([tuple(obj.matrix_world @ Vector(x)) for x in obj.bound_box])
                i,j=obj.name.rsplit(" ",1)[-1].split(".")
                foot=bpy.data.objects[ASSET+f"shallow fieldstone {i}.{j}"]
                base=np.array([tuple(foot.matrix_world @ Vector(x)) for x in foot.bound_box])
                assert base[:,2].min() < bb[:,2].min() < 0 < base[:,2].max(), (f,obj.name,"not seated in the foot")
                header=bpy.data.objects[ASSET+f"long mortised header {j}"]
                zmin,zmax=min(p[2] for p in header.bound_box),max(p[2] for p in header.bound_box)
                a,b=(header.matrix_world @ Vector((0,0,z)) for z in (zmin,zmax))
                k=(obj.location.x-a.x)/(b.x-a.x)
                junction=a.z+(b.z-a.z)*k
                assert 0<k<1 and abs(bb[:,2].max()-junction)<.026, (f,obj.name,"floating header joint")
        native=[]
        for name in PROTECTED:
            e=bpy.data.objects[name].evaluated_get(dg)
            if not visible(e):
                continue
            xyz=np.empty(len(e.data.vertices)*3,"f")
            e.data.vertices.foreach_get("co",xyz)
            m=np.asarray(e.matrix_world)
            native.append(xyz.reshape(-1,3)@m[:3,:3].T+m[:3,3])
        pts=np.concatenate(native)
        for obj in support:
            m=np.asarray(obj.matrix_world.inverted())
            local=pts@m[:3,:3].T+m[:3,3]
            bb=np.asarray(obj.bound_box)
            buried=((local>bb.min(0)+.008)&(local<bb.max(0)-.008)).all(axis=1)
            assert not buried.any(), (f,obj.name,"native wood inside solid support",int(buried.sum()))
    s.frame_set(978)
    dg=bpy.context.evaluated_depsgraph_get()
    for anchor,seat in zip(anchors,seats):
        assert visible(anchor),anchor.name
        target=np.asarray(seat["site_m"])
        e=anchor.evaluated_get(dg); xyz=np.empty(len(e.data.vertices)*3,"f")
        e.data.vertices.foreach_get("co",xyz)
        m=np.asarray(e.matrix_world);world=xyz.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        assert np.min(np.linalg.norm(world-target,axis=1))<.001,(anchor.name,"stale bark-side seat")


def main():
    assert bpy.app.version==(4,3,2)
    given=sys.argv[sys.argv.index("--")+1:]
    assert len(given)==1
    before=Path(bpy.data.filepath).resolve(strict=True)
    after=Path(given[0]).resolve(strict=True)
    assert before!=after and after.suffix==".blend" and sha(before)==R8
    names=tuple(o.name for o in bpy.data.objects)
    assert len(names)>1000,"source is not the whole native scene"
    shape=structure(names)
    action={n:action_keys(bpy.data.objects[n]) for n in PROTECTED}
    poses=motion()
    bpy.ops.wm.open_mainfile(filepath=str(after),load_ui=False,use_scripts=False)
    assert Path(bpy.data.filepath).resolve()==after
    assert all(name in bpy.data.objects for name in names)
    assert structure(names)==shape,"original graph, collection assignment, or camera changed"
    assert action=={n:action_keys(bpy.data.objects[n]) for n in PROTECTED}, "original wood, hook or bud action changed"
    assert motion()==poses,"retained root, stem, branches, Yasumi hooks, or bud geometry changed"
    c=bpy.data.collections[ASSET+"editable support"]
    assert all(o.name.startswith(ASSET) for o in c.objects)
    trace=json.loads(c["Fujidana measured native support receipt"])
    assert trace["input_sha256"]==R8 and len(trace["mature_support_seats"])>=2
    assert {o.name for o in c.objects if "cedar upright" in o.name}=={ASSET+f"cedar upright {i}.{j}" for i in (1,2) for j in (1,2)}
    assert len([o for o in c.objects if "shallow fieldstone" in o.name])==4
    for f in (1,94,155,319,320,420,978):
        bpy.context.scene.frame_set(f)
        assert visible(bpy.data.objects[ASSET+"first split stake"])==(94<=f<320)
        assert visible(bpy.data.objects[ASSET+"cedar upright 1.1"])==(f>=320)
    timber_proof(c,trace["mature_support_seats"])
    site=bird_proof(c)
    assert trace["bird_visit"]["native_twig"]==site
    receipt={"parent_sha256":R8,"master_sha256":sha(after),"master_bytes":after.stat().st_size,
             "native_dates":DATES,"protected_count":len(PROTECTED),"native_bird_twig":site,
             "native_support_seats":len(trace["mature_support_seats"]),"original_r9":False}
    print("WISTERIA R9 FULL NATIVE "+json.dumps(receipt,sort_keys=True),flush=True)


if __name__=="__main__":
    main()
