"""Read-only whole living-crown measurements for Yoshino's optional portrait camera.
Only the exact published Profile master, original native view direction and the
authored living-wood/organ owners. Direct meshes are triangle-tested; true GN
instances contribute conservative transformed local-bounds envelopes.
"""
from hashlib import file_digest
import json, math
from pathlib import Path
import sys
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

SHA="8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203"
TRAIN=(22,203,611,928,1180,1382,1430,1522,1567,1623,1646,1702)
HELD=(52,350,750,1050,1294,1374,1403,1498,1545,1607,1669)
COLL=("01 Woody organs","02 | Nursery leaves","03 | Last-order spurs","04 | Flowers and leaves","06 | Sweeping lateral fans",
"07 | New umbel and leaf stations","08 | Root collar","10 | Transient nurse branches","11 | Spurs in the young crown",
"12 | First leaves on reaching boughs","13 | Shoots across two summers","14 | Where the branches were",
"Living Forks | exact branch seats and wind","Yoshino R9 | Crown renewal and habitat","Yoshino R9 | Verified mature woodland perch")
OMIT=("Falling petals","drifting petals","petal fall","| scatter","Litter")
SHA256=lambda stream:file_digest(stream,"sha256").hexdigest()

def digest(p):
    with p.open("rb") as f:return SHA256(f)

def affinity(scene,cam):
    p=np.array(world_to_camera_view(scene,cam,Vector((0.,0.,0.)))[:2])
    base=np.column_stack([np.array(world_to_camera_view(scene,cam,Vector(v))[:2])-p
        for v in ((1.,0.,0.),(0.,1.,0.),(0.,0.,1.))])
    return p,base

def kind(name):
    n=name.lower()
    if 'chaffinch' in n or 'birdasset' in n:return 'bird'
    if any(s in n for s in ('leaf','blade','petiol','foliage')):return 'leaf'
    if any(s in n for s in ('flowers','axillary cluster','clustered flowers')):return 'bloom'
    if 'buds' in n or 'resting tips' in n:return 'bud'
    return 'wood'

def mat(e):
    return np.asarray(e,dtype="f8")

def factory():
    return {'lo':np.array([np.inf,np.inf]),'hi':np.array([-np.inf,-np.inf]),'triangles':0,'direct_meshes':0,'instances':0,'used_sources':set()}

def accept(storage,lo,hi,owner,tri=0,instance=0):
    update=storage[kind(owner)]
    update['lo']=np.minimum(update['lo'],lo)
    update['hi']=np.maximum(update['hi'],hi)
    update['triangles']+=tri;update['direct_meshes']+=int(tri>0);update['instances']+=instance
    update['used_sources'].add(owner)

def source_bound(ob,cache):
    key=ob.original.as_pointer()
    if key in cache:return cache[key]
    if ob.type!="MESH":
        cache[key]=None;return None
    pts=np.asarray([tuple(v) for v in ob.bound_box],dtype="f8")
    if pts.shape!=(8,3) or not np.isfinite(pts).all() or np.ptp(pts,axis=0).max()<1e-7:
        cache[key]=None;return None
    lo,hi=pts.min(axis=0),pts.max(axis=0)
    cache[key]=(lo*.5+hi*.5,hi*.5-lo*.5)
    return cache[key]

def main(path):
    p=Path(bpy.data.filepath)
    assert digest(p)==SHA and bpy.app.version==(4,3,2)
    S=bpy.data.scenes["Fork / Portrait"];bpy.context.window.scene=S
    C=S.camera; assert C.name=="Profile | 390 × 844" and C.data.type=="ORTHO"
    assert not C.parent and not C.constraints and not C.animation_data and not C.data.animation_data
    assert tuple(S.render.pixel_aspect_x for _ in (0,))==(1.,) and S.render.pixel_aspect_y==1.
    assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(780,1688,50)
    initial=(S.frame_current,S.frame_subframe)
    marker=[(m.frame,m.name,m.camera.name if m.camera else None) for m in S.timeline_markers]
    perch=bpy.data.collections["Yoshino R9 | Verified mature woodland perch"]
    shape=perch.objects["Icosphere"]
    rig,=[o for o in perch.objects if o.type=="ARMATURE"]
    art,=[o for o in perch.objects if o.type=="MESH" and o.data.shape_keys]
    bones=sorted(b.name for b in rig.pose.bones if b.custom_shape==shape)
    assert (shape.type=="MESH" and len(shape.data.vertices)==42 and len(shape.data.polygons)==80
            and not shape.data.shape_keys and not shape.material_slots and shape!=art and bones
            and shape.parent and shape.parent.get("source_asset_sha256")=="4fa568674d48026db591533bd174a4aedf2792d30285f54015fe82fe54059f08")
    # Exact source-owned viewport rig gizmo, not a plant or the real GLB skin.
    # It is not edited here; explicit render flags are separately recorded.
    helper={"name":shape.name,"mesh_vertices":42,"mesh_faces":80,"custom_shape_for_native_bones":bones,
            "separate_retained_authentic_skin":art.name,"physical_scene_edit":False}
    owners={}
    for key in COLL:
        for o in bpy.data.collections[key].all_objects:
            if o.type=="MESH" and o != shape and o.name in S.objects and not any(w.casefold() in o.name.casefold() for w in OMIT):
                owners[o.name]=o
    assert len(owners)>=1503 and '04 • Leaf fans' in owners and '03 • Axillary clusters' in owners
    frames=[]
    for f in sorted(set(TRAIN)|set(HELD)):
        S.frame_set(f);bpy.context.view_layer.update()
        D=bpy.context.evaluated_depsgraph_get();ce=C.evaluated_get(D)
        root,A=affinity(S,ce)
        stage={k:factory() for k in ("wood","leaf","bloom","bird","bud")}
        for name,o in owners.items():
            e=o.evaluated_get(D)
            if e.hide_render or e.hide_viewport or abs(e.matrix_world.to_3x3().determinant())<1e-12:continue
            m=e.to_mesh()
            try:
                if not len(m.polygons):continue
                m.calc_loop_triangles();tn=len(m.loop_triangles)
                if not tn:continue
                coords=np.empty(3*len(m.vertices),dtype='f4'); m.vertices.foreach_get('co',coords)
                wm=mat(e.matrix_world);v=coords.reshape((-1,3)) @ wm[:3,:3].T+wm[:3,3]
                inds=np.empty(3*tn,dtype="i4");m.loop_triangles.foreach_get('vertices',inds)
                ti=inds.reshape((-1,3));tri=v[ti]
                cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
                test=np.einsum('ij,ij->i',cross,cross)>4e-12
                if not np.any(test):continue
                # Windfall on the grass is not the growing crown.
                if kind(name) in ("leaf","bloom"):test &= tri[:,:,2].max(axis=1)>.045
                if not np.any(test):continue
                pts=v[np.unique(ti[test])]
                uv=pts@A.T+root
                accept(stage,uv.min(axis=0),uv.max(axis=0),name,tri=int(test.sum()))
            finally:e.to_mesh_clear()
        cache={}
        instance_count=0
        for inst in D.object_instances:
            if not inst.is_instance or inst.parent is None:continue
            owner=inst.parent.original.name
            if owner not in owners:continue
            ob=inst.object
            bounds=source_bound(ob,cache)
            if bounds is None:continue
            M=mat(inst.matrix_world);b,c=bounds
            if np.linalg.norm(M[:3,:3],ord='fro')<1e-7:continue
            midpoint=M[:3,:3]@b+M[:3,3]
            if kind(owner) in ('leaf','bloom') and midpoint[2]+np.abs(M[2,:3])@c<=.045:continue
            radius=np.abs(A@M[:3,:3])@c
            vc=A@midpoint+root
            accept(stage,vc-radius,vc+radius,owner,instance=1);instance_count+=1
        seen=[v for v in stage.values() if v["triangles"] or v["instances"]]
        assert seen and stage["wood"]["triangles"]>0,f
        if f in (1382,1623): assert stage["bloom"]["instances"]>400,(f,stage["bloom"])
        if f in (1430,1646,1669): assert stage["leaf"]["instances"]>400,(f,stage["leaf"])
        proxy=shape.evaluated_get(D)
        proxy_aabb=np.asarray([tuple(proxy.matrix_world@Vector(v)) for v in proxy.bound_box])@A.T+root
        helper_pose={"uv_min":proxy_aabb.min(axis=0).tolist(),"uv_max":proxy_aabb.max(axis=0).tolist(),
                     "hide_viewport":proxy.hide_viewport,"hide_render":proxy.hide_render,"visible_camera":getattr(proxy,"visible_camera",None)}
        case={"frame":f,"separate_verified_rig_gizmo_pose":helper_pose,"split":"train" if f in TRAIN else "held",
              "world_origin_uv":root.tolist(),
              "uv_min":np.min([v['lo'] for v in seen],axis=0).tolist(),"uv_max":np.max([v['hi'] for v in seen],axis=0).tolist(),
              "old_camera_ortho_scale":float(ce.data.ortho_scale),
              "total_live_candidate_instances":instance_count,
              "classes":{k:{a:(value.tolist() if isinstance(value,np.ndarray) and np.isfinite(value).all() else
                    None if isinstance(value,np.ndarray) else sorted(value) if isinstance(value,set) else value)
                    for a,value in v.items()} for k,v in stage.items()}}
        frames.append(case)
        print("YOSHINO_FULL_PROFILE_NATIVE_ENVELOPE",json.dumps({k:v for k,v in case.items() if k!="classes"}),flush=True)
    S.frame_set(initial[0],subframe=initial[1])
    assert S.camera==C and marker==[(m.frame,m.name,m.camera.name if m.camera else None) for m in S.timeline_markers] and digest(p)==SHA
    assert len(frames)==23
    with path.open("x",encoding="utf-8") as f:
        json.dump({"source_sha256":SHA,"source_camera":C.name,"original_marker_count":len(marker),
                   "effective_output_px":[390,844],"lens_axis_source":"fixed original Profile",
                   "separate_object_excluded_from_fit_but_never_edited":helper,
                   "scope":"Visible evaluated direct wood/organ triangles and conservative native GN instance bounds from original living-tree owner collections, plus genuine skinned bird only when visible. Ground, explicit windfall and only the verified glTF bone custom-shape helper excluded from fit; its actual render flags recorded. Not a render, guarantee about that visible helper, or physical app result.",
                   "native_samples":frames,"source_unchanged":True,"rendered":False},f,indent=2,sort_keys=True)

if __name__=="__main__":
 (out,)=sys.argv[sys.argv.index("--")+1:]
 main(Path(out))
