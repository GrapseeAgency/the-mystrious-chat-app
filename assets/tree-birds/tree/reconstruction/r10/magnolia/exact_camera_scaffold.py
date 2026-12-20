
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
import bpy
import numpy as np

ap=argparse.ArgumentParser()
ap.add_argument("--source",required=True,type=Path)
ap.add_argument("--prior-source",required=True,type=Path)
ap.add_argument("--output",required=True,type=Path)
ap.add_argument("--anchor",action="append",default=[])
a=ap.parse_args(sys.argv[sys.argv.index("--")+1:])
if a.output.exists():
    raise ValueError("Choose a new exact-view proof .npz")
def load(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
sys.dont_write_bytecode=True
cur=load(a.source,"magnolia_profile_r10")
r9=load(a.prior_source,"magnolia_original_staggered")
assert hashlib.sha1(b"blob 6881\0"+a.prior_source.read_bytes()).hexdigest()=="82528a8112f025d4b001f8d2cacc2a552430b46f"
p=Path(bpy.data.filepath)
assert bpy.app.version[:3]==(4,3,2) and p.stat().st_size==cur.PARENT_BYTES
with p.open("rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()==cur.PARENT_SHA
s=bpy.data.scenes[cur.PROFILE_SCENE]
bpy.context.window.scene=s
g=bpy.data.node_groups[cur.GROUP]
targets=cur.profile_targets(s,g)
ids=[o for o in targets if o.get("V67 ID")]
anchor_ids=set(a.anchor)
assert len(ids)==1016
assert s.camera.name==cur.PROFILE_CAMERA
result={}
camera_key=None
for name in ("r9","r10","staggered"):
    if name=="r10":
        cur.install(g)
    if name=="staggered":
        old = g.nodes[cur.PRIOR]
        for key,target in cur.PORTS.items():
            g.links.new(old.outputs["Result"],g.nodes[target].inputs[1])
        r9.install()
    s.frame_set(cur.MID)
    bpy.context.view_layer.update()
    d=bpy.context.evaluated_depsgraph_get()
    cam=s.camera.evaluated_get(d)
    rr=s.render
    vf=cam.calc_matrix_camera(d,x=rr.resolution_x,y=rr.resolution_y,
                              scale_x=rr.pixel_aspect_x,scale_y=rr.pixel_aspect_y)
    vp=np.asarray(vf @ cam.matrix_world.inverted(),dtype=float)
    assert camera_key is None or np.array_equal(camera_key,vp)
    camera_key=vp
    tris=[]
    wood=[]
    anchors={}
    for ob in ids:
        e=ob.evaluated_get(d)
        if e.hide_render or not len(e.data.vertices):
            continue
        vertex=cur.xyz(e.data)
        mat=np.asarray(e.matrix_world,dtype=float)
        scene_xyz=vertex @ mat[:3,:3].T + mat[:3,3]
        xyz1=scene_xyz @ vp[:,:3].T + vp[:,3]
        if np.any(xyz1[:,3]<=0.):
            raise ValueError("wood behind the camera cannot be compared in this proof")
        ndc=(xyz1[:,:3]/xyz1[:,3:]).astype(np.float32)
        e.data.calc_loop_triangles()
        ii=np.empty(3*len(e.data.loop_triangles),dtype=np.int32)
        e.data.loop_triangles.foreach_get("vertices",ii)
        tris.append(ndc[ii.reshape(-1,3),:2])
        if ob.get("support") == "trunk" and ob.get("V67 ID") in anchor_ids:
            base=scene_xyz[:16,:].mean(axis=0)
            clip=vp[:,:3]@base+vp[:,3]
            anchors[ob["V67 ID"]]=(clip[:2]/clip[3]).tolist()
        wood.append(np.c_[ndc,scene_xyz[:,2]])
    result[name]=np.concatenate(tris)
    if set(anchors)!=anchor_ids:
        raise ValueError(f"unavailable scaffold IDs in exact profile {name}: {sorted(anchor_ids-set(anchors))}")
    result[name+"_scaffolds"]=np.array([anchors[k] for k in sorted(anchor_ids)], dtype=float).reshape(-1,2)
    pts=np.concatenate(wood)
    print("GROVE CAMERA PROOF "+json.dumps({"variant":name,"native_wood_triangles":int(len(result[name])),
          "inside_ndc_xy_fraction":float(np.all(np.abs(pts[:,:2])<=1.,axis=1).mean()),
          "ndc_full_extent":[pts[:,:2].min(axis=0).tolist(),pts[:,:2].max(axis=0).tolist()],
          "visible_direct_scaffold_centres_native_px":{
              k:[(xy[0]+1.)*rr.resolution_x/2.,(1.-xy[1])*rr.resolution_y/2.] for k,xy in anchors.items()}}),flush=True)
np.savez_compressed(a.output,**result)
