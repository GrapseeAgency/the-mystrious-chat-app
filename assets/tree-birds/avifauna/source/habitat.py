"""Blender 4.3 • shallow focus backdrop plates for the four habitat palettes.
Run blender -b -t 4 -P source/habitat.py from the avifauna directory.
The bird and its contact surface stay live in the foreground.
"""
from pathlib import Path
import random, math
import bpy
from mathutils import Vector
from math import sin,cos,pi

out=Path(__file__).resolve().parents[1]/'temp'/'plates'
out.mkdir(exist_ok=True,parents=True)
palettes={
 'wood':('345344','718345','acc46a','afa768','263f36','fff2bd'),
 'island':('103b30','1e654b','609252','9aab4d','184338','d6ead1'),
 'dry':('685633','b78540','d8bb73','919246','625536','ffe6b7'),
 'cloud':('142f35','256067','40866c','7d9c51','283c37','b7d9d1')
}

def rgb(code):
 return tuple((int(code[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)

def render(name,colors):
 random.seed(475+list(palettes).index(name))
 r=random.uniform
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene
 world=bpy.data.worlds.new('Haze')
 world.use_nodes=True
 world.node_tree.nodes['Background'].inputs[0].default_value=rgb(colors[5])
 world.node_tree.nodes['Background'].inputs[1].default_value=1.35
 scene.world=world
 mats=[]
 for i,code in enumerate(colors):
  m=bpy.data.materials.new(code)
  m.use_nodes=True
  bs=m.node_tree.nodes['Principled BSDF']
  bs.inputs['Base Color'].default_value=rgb(code)
  bs.inputs['Roughness'].default_value=.84
  if i==5:
   bs.inputs['Emission Color'].default_value=rgb(code)
   bs.inputs['Emission Strength'].default_value=4
  mats.append(m)
 vertices=[];faces=[];indices=[]
 def polygon(points,i):
  faces.append(tuple(range(len(vertices),len(vertices)+len(points))))
  indices.append(i)
  vertices.extend(points)
 def leaf(p,size):
  ang=r(0,2*pi)
  axis=Vector((cos(ang),r(-.65,.65),sin(ang)))*size
  broad=Vector((-sin(ang),r(-.9,.9),cos(ang)))*size*r(.15,.46)
  mid=p+axis*.56
  i=random.choices([0,1,2,3,5],[40,30,17,9,1])[0]
  polygon([p,mid+broad,p+axis,mid-broad],i)
 def stem(p,v,w):
  # A tapered branch with leaf clusters near its tip.
  a=Vector((v.z,0,-v.x)).normalized()*w
  polygon([p-a,p+a,p+v+a*.35,p+v-a*.35],4)
 for depth in [9,6,4,2.8,1.75]:
  for _ in range(19 if depth>2 else 6):
   x=r(-.54,.54)
   if depth<3 and abs(x)<.29:x=math.copysign(.39,x)
   origin=Vector((x*depth,depth,r(-.5,-.12)*depth))
   branch=Vector((r(-.34,.34)*depth,0,r(.35,.85)*depth))
   stem(origin,branch,r(.004,.036)*depth)
   for _ in range(9):
    start=origin+branch*r(.12,1)
    shoot=Vector((r(-.16,.16),r(-.03,.03),r(.02,.14)))*depth
    stem(start,shoot,.0018*depth)
    for _ in range(18):
     center=start+shoot*r(.4,1.25)+Vector((r(-.061,.061),r(-.02,.02),r(-.042,.042)))*depth
     leaf(center,r(.014,.079)*depth)
 mesh=bpy.data.meshes.new('Forest layers')
 mesh.from_pydata(vertices,[],faces)
 for m in mats:mesh.materials.append(m)
 for f,i in zip(mesh.polygons,indices):f.material_index=i
 scene.collection.objects.link(bpy.data.objects.new(name,mesh))
 bpy.ops.object.light_add(type='SUN',rotation=(.85,-.5,-.35))
 bpy.context.object.data.energy=2.1
 bpy.context.object.data.angle=.16
 bpy.ops.object.camera_add(rotation=(pi/2,0,0))
 camera=bpy.context.object
 scene.camera=camera
 camera.data.lens=48
 camera.data.dof.use_dof=True
 camera.data.dof.focus_distance=.72
 camera.data.dof.aperture_fstop=1.55
 scene.render.engine='CYCLES'
 scene.cycles.samples=10
 scene.cycles.max_bounces=1
 scene.cycles.use_denoising=False
 scene.render.resolution_x=960
 scene.render.resolution_y=600
 scene.render.resolution_percentage=100
 scene.view_settings.view_transform='AgX'
 scene.view_settings.look='AgX - Medium High Contrast'
 scene.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)

for name,palette in palettes.items():render(name,palette)
