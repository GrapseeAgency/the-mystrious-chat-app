"""NASA terrain and albedo projected on a physically lit Blender moon, no stock disk."""
from pathlib import Path
import bpy, math, numpy as np, sys
from mathutils import Vector
p=Path(__file__).resolve().parent
d=np.load(p/'elevation-km.npy')
assert d.shape==(720,1440) and -12<d.min()<0<d.max()<13
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=32; s.cycles.use_denoising=False; s.cycles.seed=42
s.render.threads_mode='FIXED'; s.render.threads=7
s.render.resolution_x=s.render.resolution_y=768; s.render.resolution_percentage=100
s.render.film_transparent=True; s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'
s.view_settings.view_transform='Standard'; s.view_settings.look='None'
w=bpy.data.worlds.new('No artificial atmospheric light')
w.use_nodes=True; w.node_tree.nodes['Background'].inputs['Strength'].default_value=0
s.world=w
cols,rows=512,256
verts,faces=[],[]
for j in range(rows+1):
    v=j/rows; lat=(v-.5)*math.pi
    fy=max(0,min(d.shape[0]-1,(1-v)*d.shape[0]-.5)); y=int(fy); y2=min(y+1,d.shape[0]-1)
    for i in range(cols+1):
        u=i/cols; lon=(u-.5)*2*math.pi
        fx=u*d.shape[1]-.5; x=math.floor(fx)
        yr=fy-y; xr=fx-x
        z1=d[y,x%1440]*(1-xr)+d[y,(x+1)%1440]*xr
        z2=d[y2,x%1440]*(1-xr)+d[y2,(x+1)%1440]*xr
        r=1+(z1*(1-yr)+z2*yr)/1737.4
        verts.append((r*math.cos(lat)*math.sin(lon),-r*math.cos(lat)*math.cos(lon),r*math.sin(lat)))
for j in range(rows):
    for i in range(cols):
        a=j*(cols+1)+i
        faces.append((a,a+1,a+cols+2,a+cols+1))
m=bpy.data.meshes.new('LOLA lunar radius, km / 1737.4');m.from_pydata(verts,[],faces);m.update()
u=m.uv_layers.new(name='NASA GCS Moon 0E centered')
for polygon in m.polygons:
    polygon.use_smooth=True
    for li in polygon.loop_indices:
        j,i=divmod(m.loops[li].vertex_index,cols+1)
        u.data[li].uv=(i/cols,j/rows)
moon=bpy.data.objects.new('LOLA 4 ppd · near side',m);s.collection.objects.link(moon)
mat=bpy.data.materials.new('LROC Hapke-normalized near-side color · dry lunar regolith');mat.use_nodes=True
nodes=mat.node_tree.nodes; nodes.clear()
uv=nodes.new('ShaderNodeUVMap');uv.uv_map=u.name;uv.location=(-570,0)
im=nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(p/'lroc_color_2k.jpg'));im.image.pack();im.location=(-350,0)
sh=nodes.new('ShaderNodeBsdfDiffuse');sh.inputs['Roughness'].default_value=.24;sh.location=(-40,0)
out=nodes.new('ShaderNodeOutputMaterial');out.location=(180,0)
for a,b in ((uv.outputs['UV'],im.inputs['Vector']),(im.outputs['Color'],sh.inputs['Color']),(sh.outputs[0],out.inputs['Surface'])):
    mat.node_tree.links.new(a,b)
m.materials.append(mat)
bpy.ops.object.camera_add(location=(0,-4,0)); cam=bpy.context.object; cam.name='Near side, north up, 0E/0N';cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.145;s.camera=cam
angle=math.radians(114); tilt=math.radians(15)
sunward=Vector((-math.sin(angle)*math.cos(tilt),-math.cos(angle),math.sin(angle)*math.sin(tilt)))
bpy.ops.object.light_add(type='SUN'); sun=bpy.context.object;sun.name='Sun · 114° phase, upper-left';sun.rotation_euler=(-sunward).to_track_quat('-Z','Y').to_euler();sun.data.energy=3.0;sun.data.angle=math.radians(.53)
e=p.parent/'evidence'
s.render.filepath=str(e/'moon-blender-linear-light.png')
bpy.ops.wm.save_as_mainfile(filepath=str(e/'Moon-NASA-lunar-relief.blend'))
bpy.ops.render.render(write_still=True)
