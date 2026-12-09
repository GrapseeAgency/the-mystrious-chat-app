"""Original Anuxeve gathering lock. Offline only: Blender Cycles 4+, then Pillow.
blender -b -t 2 --python explosive-type-lock.py -- /path/to/message-effects
Produces the stationary chase and a transparent, frame-addressable top impression.
No fonts, note contents, textures, downloaded assets, or third-party meshes.
"""
import bpy, math, sys, tempfile
from mathutils import Vector
from pathlib import Path
from PIL import Image
out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 36
scene.cycles.adaptive_threshold = .055
scene.cycles.max_bounces = 4
scene.cycles.use_denoising = False
scene.world = bpy.data.worlds.new("Open studio")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (.43,.5,.58,1)
bg.inputs["Strength"].default_value = .7
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y = 144, 120
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.color_depth = "8"
scene.view_settings.view_transform = "AgX"

def surface(name, rgb, metal, rough, brushed=False):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nodes=m.node_tree.nodes; links=m.node_tree.links; p=nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    if brushed:
        tc=nodes.new("ShaderNodeTexCoord"); mul=nodes.new("ShaderNodeVectorMath");mul.operation="MULTIPLY"
        links.new(tc.outputs["Generated"],mul.inputs[0]);mul.inputs[1].default_value=(3,45,8)
        noise=nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=9
        noise.inputs["Detail"].default_value=2;links.new(mul.outputs[0],noise.inputs[0])
        bump=nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.13;bump.inputs["Distance"].default_value=.013
        links.new(noise.outputs["Fac"],bump.inputs["Height"]);links.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m
iron=surface("Blackened gunmetal",(.096,.135,.142),.75,.39,True)
bronze=surface("Old brass",(.65,.36,.12),.76,.33,True)
edge=surface("Polished brass edge",(.83,.61,.30),.85,.26)
steel=surface("Silvered impression",(.7,.71,.70),.73,.29,True)
inset=surface("Ink well",(.019,.032,.036),.52,.47)
back=[]; front=[]

def finish(o, name, mat, group, bevel=0):
    o.name=name;o.data.materials.append(mat);group.append(o)
    if bevel:
        b=o.modifiers.new("Tool-rounded edge","BEVEL");b.width=bevel;b.segments=3
        n=o.modifiers.new("True machined normals","WEIGHTED_NORMAL")
    return o

def plate(name, pos, size, mat, group, bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos); o=bpy.context.object
    o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,name,mat,group,bevel)

def disc(name,pos,r,depth,mat,group,n=56):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=depth,location=pos)
    return finish(bpy.context.object,name,mat,group,.018)

def wheel(name,pos):
    # Alternating ridges and valleys are real silhouette geometry, not a printed stripe.
    vertices=[];faces=[]; teeth=21
    for z,r in [(-.10,.29),(-.055,.34),(.065,.34),(.105,.295)]:
        for i in range(teeth*4):
            a=2*math.pi*i/(teeth*4)
            rr=r*(.91 if i%4 in (0,3) else 1.)
            vertices.append((rr*math.cos(a),rr*math.sin(a),z))
    N=teeth*4;faces.extend([tuple(reversed(range(N))),tuple(range(3*N,4*N))])
    for j in range(3):
        for i in range(N): faces.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o);o.location=pos
    return finish(o,name,bronze,front,.009)

plate("Broad beveled printer's chase",(0,-.01,.03),(2.12,1.25,.22),iron,back,.14)
plate("Machine bed",(.01,.005,.156),(1.78,.81,.085),inset,back,.07)
for y in [-.376,.376]:
    plate("Register guide",(.045,y,.224),(1.59,.048,.066),steel,back,.022)
for x in [-.882,.882]:
    for y in [-.456,.456]:
        disc("Pinned corner",(x,y,.148),.048,.033,edge,back)
plate("Polished fixed stop",(.66,.005,.275),(.17,.61,.19),bronze,back,.046)
plate("Fixed stop face",(.547,.005,.283),(.055,.56,.16),steel,back,.017)
# The slide finishes against the fixed stop. The rolling wheel has an off-centre witness mark.
slide=[]
slide.append(plate("Locking shoe",(.13,.01,.283),(.57,.62,.225),bronze,front,.065))
slide.append(plate("Pressing face",(.409,.012,.298),(.052,.555,.176),steel,front,.018))
for y in [-.18,-.104,-.028,.048,.124,.20]:
    slide.append(plate("Parallel cut",(.095,y,.406),(.375,.015,.01),inset,front,.005))
pin=(-.445,.01)
disc("Wheel hub seat",(*pin,.256),.36,.155,iron,back)
wheelpart=wheel("Knurled setting wheel",(*pin,.382))
disc("Steel pivot",(*pin,.496),.093,.035,steel,front)
mark=plate("Single indicator cut",(*pin,.489),(.134,.025,.008),inset,front,.005)
def point(obj, point):obj.rotation_euler=(Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()
def lamp(name,pos,energy,size,col):
    d=bpy.data.lights.new(name,"AREA");d.energy=energy;d.shape="DISK";d.size=size;d.color=col
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;point(o,(0,0,.15))
lamp("Long warm drafting light",(-2,-2,4),200,3.4,(1,.86,.68))
lamp("Cool window",(2,.7,3.4),220,2.9,(.72,.84,1))
lamp("Narrow brass rim",(-.7,3.2,1.6),110,1.8,(1,.94,.78))
camera=bpy.data.cameras.new("Oblique stamp camera")
o=bpy.data.objects.new("Oblique stamp camera",camera);scene.collection.objects.link(o)
o.location=(2.3,-3.55,4.5);point(o,(0,0,.185));camera.type="ORTHO";camera.ortho_scale=2.50;scene.camera=o
def render(filename):
    scene.render.filepath=str(filename)
    bpy.ops.render.render(write_still=True)
# The rest pose is a composite of the exact plates the native views will layer.
with tempfile.TemporaryDirectory(prefix="anuxeve-impression-") as tmp:
    tmp=Path(tmp)
    for o in front:o.hide_render=True
    render(tmp/"base.png")
    base=Image.open(tmp/"base.png").convert("RGBA")
    base.save(out/"explosive-lock-base.png",optimize=True)
    for o in front:o.hide_render=False
    for o in back:o.hide_render=True
    atlas=Image.new("RGBA",(144*6,120*2))
    # Twelve poses: a quick closure, short impression, and spring return; never a perpetual idle loop.
    pressure=(0,.20,.56,.89,1,1,.87,.61,.35,.16,.05,0)
    starts=[o.location.x for o in slide]
    for i,v in enumerate(pressure):
        for o,x in zip(slide,starts):o.location.x=x+.11*v
        angle=math.radians(64)*v
        wheelpart.rotation_euler.z=angle
        mark.rotation_euler.z=angle
        mark.location.x=pin[0]+.181*math.cos(angle);mark.location.y=pin[1]+.181*math.sin(angle)
        render(tmp/"face.png")
        frame=Image.open(tmp/"face.png").convert("RGBA")
        atlas.paste(frame,((i%6)*144,(i//6)*120))
        if i==0:frame.save(out/"explosive-lock-rest.png",optimize=True)
    atlas.save(out/"explosive-lock-stroke.png",optimize=True)
