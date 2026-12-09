"""Original Anuxeve cover art: asemic foil under fluted ground optical glass.
Render once at authoring time, never in either app. No font, note data, texture,
third-party mesh or network is used. Blender 4+, Cycles CPU.
blender -b -t 3 --python magic-frost-study.py -- /tmp/magic-frost.png
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

out = Path(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 320
scene.cycles.adaptive_threshold = .025
scene.cycles.sample_clamp_indirect = 3.0
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 8
scene.world = bpy.data.worlds.new("Quiet softbox")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.19, .205, .23, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = .63
def material(name, rgb, rough, metal=0, transmission=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    for key, val in (("Base Color",(*rgb,1)), ("Roughness",rough), ("Metallic",metal),
                     ("Transmission Weight",transmission), ("IOR",1.47)):
        bsdf.inputs[key].default_value = val
    return mat

base = material("Inkstone beneath the strip", (.050,.041,.038),.5,.28)
gold = material("Folded alloy nib", (.78,.42,.19),.31,.79)
silver = material("Fine milk-silver wire", (.69,.73,.75),.25,.78)
glass = material("Fluted borosilicate", (.875,.914,.917), .205, 0, .95)

def mesh(name,vertices,faces,mat):
    data=bpy.data.meshes.new(name);data.from_pydata(vertices,[],faces);data.update()
    obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);data.materials.append(mat)
    for face in data.polygons: face.use_smooth=True
    return obj

def slab(name, mat, bottom, top, widthScale=1.):
    # Ends turn inward like a worn paperknife: not a rectangular image card.
    nx,ny=135,14;vertices=[];faces=[];layer=(nx+1)*(ny+1)
    for k in range(2):
        for i in range(nx+1):
            t=i/nx;x=-3.5+7*t
            shoulder=min(1.,max(0.,min(t,1-t)/.095))
            half=(.025+.39*math.sin(shoulder*math.pi/2)**.8)*widthScale
            cy=.052*math.sin(t*2*math.pi-.35)
            for j in range(ny+1):
                v=2*j/ny-1
                ridges=.014*math.cos(2*math.pi*(x*2.2+.10*math.sin(2.8*v)))+.008*math.sin(x*13+.75*v)
                z=(top + ridges + .033*(1-v*v)) if k and mat==glass else top if k else bottom
                vertices.append((x,cy+half*v,z))
    def idx(k,i,j): return k*layer+i*(ny+1)+j
    for i in range(nx):
        for j in range(ny):
            q=(idx(1,i,j),idx(1,i+1,j),idx(1,i+1,j+1),idx(1,i,j+1))
            faces.append(q);faces.append(tuple(reversed(tuple(h-layer for h in q))))
        for j in (0,ny):
            q=(idx(0,i,j),idx(0,i+1,j),idx(1,i+1,j),idx(1,i,j));faces.append(q if j==0 else tuple(reversed(q)))
    for j in range(ny):
        for i in (0,nx):
            q=(idx(0,i,j),idx(1,i,j),idx(1,i,j+1),idx(0,i,j+1));faces.append(q if i==0 else tuple(reversed(q)))
    mesh(name,vertices,faces,mat)

def nib(name,points,mat,width):
    curve=bpy.data.curves.new(name,"CURVE");curve.dimensions="3D";curve.resolution_u=16
    curve.bevel_depth=width;curve.bevel_resolution=3;curve.fill_mode="FULL"
    spline=curve.splines.new("BEZIER");spline.bezier_points.add(len(points)-1)
    for i,(pt,xy) in enumerate(zip(spline.bezier_points,points)):
        pt.co=(xy[0],xy[1],.033)
        pt.handle_left_type=pt.handle_right_type="AUTO"
        pt.radius=.26 if i in (0,len(points)-1) else (1.12 if i%3==0 else .72)
    obj=bpy.data.objects.new(name,curve);scene.collection.objects.link(obj);obj.data.materials.append(mat)

slab("A folded dark backing",base,-.095,-.03,.98)
# A single untranslatable mark in two metals. Identical on every note, even
# for different languages or lengths; it never approximates real characters.
nib("Coloured ligament",[(-3.11,-.10),(-2.72,-.13),(-2.17,.16),(-1.82,.20),(-1.86,-.12),
    (-2.05,-.20),(-1.87,.02),(-1.63,.14),(-1.28,-.09),(-1.04,-.16),(-.68,.16),(-.34,.18),
    (-.38,-.14),(-.58,-.19),(-.36,.02),(-.07,.12),(.21,-.12),(.53,.02),(.73,.17),
    (.80,-.12),(1.20,.04),(1.42,.16),(1.55,-.09),(1.86,-.13),(2.41,.05),(2.97,.01)],gold,.030)
nib("Silver descender",[(-2.94,-.20),(-2.49,-.17),(-1.77,-.24),(-1.20,-.19),(-.81,-.23),
    (-.42,-.17),(.28,-.19),(.85,-.16),(1.50,-.23),(1.95,-.18),(2.56,-.16)],silver,.013)
slab("Cold-ground fluted glass",glass,.075,.24)
def aim(ob,target=(0,0,0)):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
def light(name,xyz,rgb,power,sx,sy):
    l=bpy.data.lights.new(name,"AREA");l.shape="RECTANGLE";l.energy=power;l.color=rgb;l.size=sx;l.size_y=sy
    ob=bpy.data.objects.new(name,l);scene.collection.objects.link(ob);ob.location=xyz;aim(ob)
light("Warm strip at front edge",(-2.4,-2.3,3.25),(1,.73,.48),185,4,.44)
light("Cold edge ribbon",(1.8,3.2,3.8),(.63,.79,1),225,5,.32)
light("Soft return over the tip",(-4,.5,3.1),(1,.91,.84),92,1.8,1)
bpy.ops.object.camera_add(location=(0,-2.7,8))
cam=bpy.context.object;aim(cam,(0,0,.03));cam.data.type="ORTHO";cam.data.ortho_scale=7.4;scene.camera=cam
scene.render.resolution_x=660;scene.render.resolution_y=108;scene.render.resolution_percentage=100
scene.render.film_transparent=True;scene.render.image_settings.color_mode="RGBA";scene.render.filepath=str(out)
scene.view_settings.view_transform="AgX";bpy.ops.render.render(write_still=True)
