"""Read the original adult-summer object instances and authored perspective, no save or render."""
from hashlib import file_digest,sha256
from pathlib import Path
from collections import Counter
import json,sys
import numpy as np
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE=Path(__file__).resolve().parent
LOD=Path(sys.argv[sys.argv.index("--")+1])
COMMON=LOD/"leaf_lod_native_v2.py"
exec(compile(COMMON.read_text().rsplit("\nmain()",1)[0],str(COMMON),"exec"))
OUT=HERE/"authored-camera-census"
CAM="F · From the first fork"
PORTRAIT="Maple portrait · first fork to crown"
PRIMARY="ViewLayer"
REFERENCE=({"width":480,"height":361,"lens_mm":86.0,"clip_start":.009999999776482582,"clip_end":140.0,"shift":[0,0]},
           [[0.9783263206481934,-0.040427304804325104,0.2030842900276184,3.762381076812744],
            [0.2070690542459488,0.19100421667099,-0.9594997763633728,-17.959402084350586],
            [3.450899654922068e-08,0.9807563424110413,0.1952356994152069,5.833348274230957],
            [0,0,0,1]])
RENDER_RECORD_COMMIT="66a577a631251c0efa3a5a03683466bd7cc5d82f"

require(tuple(bpy.app.version)==(4,3,2),bpy.app.version)
with Path(bpy.data.filepath).open("rb") as f:require(file_digest(f,"sha256").hexdigest()==ARCHIVE,"not exact published R11")
require(not OUT.exists(),"no overwrite")
OUT.mkdir()
s=bpy.data.scenes[SCENE];ob=bpy.data.objects[LEAF];cam=s.objects[CAM]
require(PORTRAIT in s.view_layers and PRIMARY in s.view_layers and cam.type=="CAMERA", "native portrait view/camera drift")
bpy.context.window.scene=s
s.frame_set(STAGED_FRAME)
s.camera=cam
r=s.render
orig_size=[r.resolution_x,r.resolution_y,r.resolution_percentage,r.pixel_aspect_x,r.pixel_aspect_y]
r.resolution_x,r.resolution_y,r.resolution_percentage=480,361,100
require(np.allclose([r.pixel_aspect_x,r.pixel_aspect_y],[1,1],atol=1e-7),"pixel aspect mismatch")
src=LOD/"pilot-v2"/"exact-source-geometry.npz"
with np.load(src,allow_pickle=False) as f:
    xyz,tri,mi=f["xyz"].copy(),f["tri"].copy(),f["mat"].copy()
cells={};views={}
for layer_name in (PRIMARY,PORTRAIT):
    bpy.context.window.view_layer=s.view_layers[layer_name]
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    require(dep.mode=="VIEWPORT" and bpy.context.view_layer.name==layer_name,
            "sample must use the selected actual native viewport layer")
    owner=Counter();items={};buffers=set()
    for item in dep.object_instances:
        if not item.is_instance or not item.show_self or item.object is None or item.object.original!=ob:continue
        if item.parent and item.parent.hide_render:continue
        p=item.parent.original.name if item.parent else "<unowned>"
        k=(p,tuple(item.persistent_id))
        require(k not in items,("nonunique instance identity",layer_name,p,k))
        items[k]=np.asarray(item.matrix_world,dtype=np.float64)
        buffers.add(item.object.data.as_pointer())
        owner[p]+=1
    require(len(items)>0 and len(buffers)==1,(layer_name,len(items),len(buffers)))
    e=ob.evaluated_get(dep)
    require(e.data.as_pointer() in buffers,"evaluated source is not the counted prototype")
    m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dep)
    p=coords(m);tt,mm=tris(m)
    require(np.array_equal(p,xyz) and np.array_equal(tt,tri) and np.array_equal(mm,mi),
            "original evaluated per-instance shared geometry unexpectedly differs")
    c=cam.evaluated_get(dep)
    extr=c.matrix_world.normalized().inverted()
    proj=c.calc_matrix_camera(dep,x=480,y=361,scale_x=r.pixel_aspect_x,scale_y=r.pixel_aspect_y)
    extr_np=np.asarray(extr,dtype=np.float64);proj_np=np.asarray(proj,dtype=np.float64);comb=proj_np@extr_np
    cm=np.asarray(c.matrix_world,dtype=np.float64)
    photo=REFERENCE[0]
    require(c.data.type=="PERSP" and c.data.lens==photo["lens_mm"] and abs(c.data.clip_start-photo["clip_start"])<1e-8 and
            c.data.clip_end==photo["clip_end"] and [c.data.shift_x,c.data.shift_y]==photo["shift"] and
            np.max(np.abs(cm-np.asarray(REFERENCE[1])))<2e-6,
            ("does not match camera in exact published native reference",c.data.lens,cm.tolist()))
    # Check the analytic homogeneous projection independently against Blender's
    # normal viewport projection utility at measured world-space specimen points.
    maxdiff=0.
    for key in sorted(items)[::max(1,len(items)//12)]:
        m4=items[key]
        for point in (np.r_[xyz[0],1.],np.r_[xyz.mean(axis=0),1.],np.r_[xyz[-1],1.]):
            w=m4@point;up=comb@w
            expected=world_to_camera_view(s,c,Vector(w[:3]))
            observed=up[:2]/up[3]*.5+.5
            maxdiff=max(maxdiff,float(np.max(np.abs(observed-expected[:2]))))
    require(maxdiff<1e-5,("native projection witness mismatch",maxdiff))
    rows=sorted(items)
    cells[layer_name]=(rows,items)
    views[layer_name]=dict(view_layer=layer_name,occurrences=len(rows),by_owner=dict(owner),camera=c.name,
       camera_world=cm.tolist(),world_to_camera=extr_np.tolist(),project_4x4=proj_np.tolist(),
       projection_pixel_aspect=[r.pixel_aspect_x,r.pixel_aspect_y],max_native_utility_NDC_delta=maxdiff,
       keys=[[k[0],list(k[1])] for k in rows])
    print("MAPLE_AUTHORED_VIEW",layer_name,len(rows),maxdiff,flush=True)
roots,rootm=cells[PRIMARY];others,otherm=cells[PORTRAIT]
require(len(roots)==1727,(PRIMARY,len(roots)))
common=set(roots)&set(others)
shared_max=max((float(np.max(np.abs(rootm[k]-otherm[k]))) for k in common),default=None)
require(common and shared_max is not None and shared_max<1e-5,
        ("native layer comparison exposure mismatch",len(common),shared_max))
native=OUT/"exact-actor-camera.npz"
np.savez_compressed(native,xyz=xyz,tri=tri,mat=mi,
    inventory_instances=np.stack([rootm[k] for k in roots],axis=0),
    portrait_instances=np.stack([otherm[k] for k in others],axis=0))
with native.open("rb") as f: nsha=file_digest(f,"sha256").hexdigest()
with src.open("rb") as f: osha=file_digest(f,"sha256").hexdigest()
rv=views[PORTRAIT]
receipt=dict(schema="maple-r11-authored-summer-instance-projection/1",archive_sha256=ARCHIVE,
        native_master_commit="5593abf167cb595431aa0c5a9ca3071004fd7b8c",
        native_reference_render_record=RENDER_RECORD_COMMIT,frame=STAGED_FRAME,source_name=LEAF,
        old_native_render_frame_px=[480,361],old_stored_render_xy_pct_aspect=orig_size,
        assumed_composition_height_px=168.,assumed_composition_width_px=480.*168./361.,
        numeric_source_includes_transforms_sha256=nsha,detached_source_geometry_sha256=osha,
        source_unique_triangles=len(tri),source_unique_vertices=len(xyz),
        common_instance_keys=len(common),inventory_only_keys=len(set(roots)-common),
        portrait_only_keys=len(set(others)-common),common_instance_pose_max_abs_difference=shared_max,
        layers=views,
        caveat="Evaluated native viewport graph with reviewed authored Blending camera and native portrait layer. Exact world camera/frustum and occurrence geometry; not render occlusion, alpha, app camera or display qualification.")
(OUT/"native-census.json").write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
print("MAPLE_AUTHORED_CAMERA_PASS",len(roots),len(others),len(common),nsha,flush=True)
