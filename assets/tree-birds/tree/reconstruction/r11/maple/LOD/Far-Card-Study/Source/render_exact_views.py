"""Fresh Blender Cycles references, one exact detached summer leaf, fixed neutral light."""
from hashlib import file_digest,sha256
import json,math,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parent
R=ROOT/"exact-reference"
SIZE=256
SAMPLES=18
VIEW=((0,0),(15,0),(15,90),(15,180),(15,270),(30,0),(30,90),(30,180),(30,270),(50,0),(65,90),(80,0),(115,180))
ref=json.loads((R/"extraction.json").read_text())
assert tuple(bpy.app.version)==(4,3,2)
with (R/"reference.blend").open("rb") as f:
    assert file_digest(f,"sha256").hexdigest()==ref["library_sha256"]
# Empty factory scene, create only the actual detached mesh and immutable neutral rig.
scene=bpy.context.scene
for z in list(scene.objects):bpy.data.objects.remove(z,do_unlink=True)
with bpy.data.libraries.load(str(R/"reference.blend"),link=False) as (a,b):
    assert a.objects==[ref["object_name"]],a.objects
    b.objects=[ref["object_name"]]
obj=b.objects[0]
assert obj and obj.type=="MESH" and len(obj.modifiers)==0
scene.collection.objects.link(obj)
scene.frame_set(ref["summer_frame"]);bpy.context.view_layer.update()
mesh=obj.data
p=np.empty((len(mesh.vertices),3),np.float32);mesh.vertices.foreach_get("co",p.ravel())
assert sha256(p.tobytes()).hexdigest()==ref["positions_sha256"]
mesh.calc_loop_triangles()
t=np.empty((len(mesh.loop_triangles),3),np.int32);mesh.loop_triangles.foreach_get("vertices",t.ravel())
mi=np.empty(len(t),np.int32);mesh.loop_triangles.foreach_get("material_index",mi)
assert sha256(t.tobytes()).hexdigest()==ref["triangles_sha256"] and sha256(mi.tobytes()).hexdigest()==ref["topology_material_index_sha256"]
assert len(t)==7006 and np.allclose(np.asarray(obj.matrix_world),np.eye(4))
x=p.astype(np.float64);center=x.mean(axis=0);u=x-center
_,axes=np.linalg.eigh(np.cov(u.T))
H=axes[:,2];U=axes[:,1];N=np.cross(H,U)
if N[2]<0:U=-U;N=-N
M=float(np.ptp(u@H))
view_span=1.80*M
assert M>0 and np.linalg.norm(N)>.999
scene.render.engine="CYCLES"
scene.cycles.device="CPU";scene.cycles.samples=SAMPLES;scene.cycles.use_denoising=False
scene.cycles.use_animated_seed=False;scene.cycles.seed=17;scene.cycles.max_bounces=4
scene.render.use_persistent_data=False
scene.render.threads_mode="FIXED";scene.render.threads=4
scene.render.resolution_x=SIZE;scene.render.resolution_y=SIZE;scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA";scene.render.image_settings.color_depth="8"
scene.view_settings.view_transform="Standard"
scene.view_settings.look="None";scene.view_settings.exposure=0.;scene.view_settings.gamma=1.
scene.display_settings.display_device="sRGB"
world=bpy.data.worlds.new("Neutral measured leaf ambient");world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(.78,.83,.86,1.)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=.45
scene.world=world
aim=Vector(center)
lighting=[]
def light(name,loc,energy,size):
    data=bpy.data.lights.new(name,"AREA");data.energy=energy;data.shape="DISK";data.size=size
    z=bpy.data.objects.new(name,data);scene.collection.objects.link(z)
    z.location=Vector(center+loc*M);z.rotation_euler=(aim-z.location).to_track_quat('-Z','Y').to_euler()
    lighting.append(dict(name=name,world_location=list(z.location),energy=energy,size=size))
light("Fixed soft key",N*2.4+U*.9-H*.6,115.*M*M,.85*M)
light("Fixed soft fill",N*-1.2+H*.55+U*.2,37.*M*M,1.1*M)
data=bpy.data.cameras.new("Measured ortho leaf");data.type="ORTHO";data.ortho_scale=view_span
data.clip_start=.001;data.clip_end=100.;cam=bpy.data.objects.new("Measured ortho leaf",data)
scene.collection.objects.link(cam);scene.camera=cam
out=ROOT/"native-views";out.mkdir(exist_ok=False)
rows=[]
for i,(tilt,az) in enumerate(VIEW):
    th=math.radians(tilt);azr=math.radians(az)
    look=N*math.cos(th)+(H*math.cos(azr)+U*math.sin(azr))*math.sin(th)
    # Project the baseline in-plane up onto this camera plane so front sheet
    # and its reprojected card use the exact same image orientation.
    up=U-look*np.dot(U,look)
    assert np.linalg.norm(up)>1e-4
    up/=np.linalg.norm(up);right=np.cross(up,look);right/=np.linalg.norm(right)
    from mathutils import Matrix
    rot=Matrix((right,up,look)).transposed().to_4x4()
    rot.translation=Vector(center+look*M*3)
    cam.matrix_world=rot;bpy.context.view_layer.update()
    ev=cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
    ex=np.asarray(ev.matrix_world.to_3x3(),dtype=np.float64)
    assert np.max(np.abs(ex-np.column_stack((right,up,look))))<1e-6
    basename=f"v{i:02d}-tilt{tilt:03d}-az{az:03d}.png"
    target=out/basename
    scene.render.filepath=str(target)
    bpy.ops.render.render(write_still=True)
    assert target.is_file()
    with target.open("rb") as f: dig=file_digest(f,"sha256").hexdigest()
    rows.append(dict(index=i,tilt_deg=tilt,azimuth_deg=az,relative_basis=
                   dict(right=right.tolist(),up=up.tolist(),toward_camera=look.tolist()),
                   basename=basename,sha256=dig,bytes=target.stat().st_size))
    print("MAPLE_FAR_VIEW",basename,dig,flush=True)
proof=dict(schema="maple-r11-far-native-reference/1",master_archive_sha256=ref["master_archive_sha256"],
           exact_reference_library_sha256=ref["library_sha256"],summer_frame=ref["summer_frame"],
           morph=ref["actual_morphology"],passes="Native Blender Cycles transparent sRGB PNG, fixed isolated world; not canopy/phone renderer",
           asset_triangles=len(t),source_major_chord=M,ortho_span=view_span,width_height=[SIZE,SIZE],cycles_samples=SAMPLES,
           front_plane=dict(H=H.tolist(),U=U.tolist(),N=N.tolist(),world_aim=center.tolist()),lighting=lighting,views=rows)
(out/"views.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print("MAPLE_FAR_REFERENCES_PASS",len(rows),flush=True)
