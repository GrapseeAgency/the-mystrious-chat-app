"""Bake the original Winter Snow theme plate. Blender 4.x, CPU only.

blender -b -t 4 --python winter-snow.py -- /tmp/winter-snow.png
Geometry is deterministic. Both apps ship only the resulting transparent still.
"""
import math
import random
import sys

import bpy
from mathutils import Vector

V = Vector
rnd = random.Random(26819)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def xyz(a):
    return V(a)

def linear_rgb(hex_code):
    c = [int(hex_code[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c)

def mat(name, web, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*linear_rgb(web), 1)
    b.inputs["Roughness"].default_value = rough
    return m

bark = mat("Russet cracks in old wood", "6B5249", .91)
greens = [mat("Needle in shelter", "274D48", .81), mat("Blue spruce needle", "547D73", .76),
          mat("Needle in rim light", "6F8F87", .79)]
snow = mat("Untracked snow", "E5F0F2", .94)
snow_underside = mat("Overhung snow in shade", "B4CCD8", .91)
b = snow.node_tree.nodes.get("Principled BSDF")
noise = snow.node_tree.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 250
bump = snow.node_tree.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = .19
bump.inputs["Distance"].default_value = .007
snow.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
snow.node_tree.links.new(bump.outputs["Normal"], b.inputs["Normal"])

# Batch each material into one mesh rather than create thousands of objects.
batches = {}
def meshpart(material, verts, faces):
    vs, fs = batches.setdefault(material, ([], []))
    base = len(vs)
    vs.extend(tuple(v) for v in verts)
    fs.extend(tuple(base+i for i in f) for f in faces)

def tube(pts, rs, material, sides=7):
    verts, faces = [], []
    for i,(p,r) in enumerate(zip(pts, rs)):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        v=tangent.cross(xyz((0,-1,0)))
        if v.length < .001:
            v=tangent.cross(xyz((0,0,1)))
        v.normalize()
        w=tangent.cross(v).normalized()
        for j in range(sides):
            a=math.tau*j/sides
            verts.append(p+r*(v*math.cos(a)+w*math.sin(a)))
        if i:
            for j in range(sides):
                following=(j+1)%sides
                faces.append(((i-1)*sides+j,(i-1)*sides+following,i*sides+following,i*sides+j))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple((len(pts)-1)*sides+i for i in range(sides)))
    meshpart(material,verts,faces)

def point(path, t):
    t = max(0., min(t,1.))*(len(path)-1)
    k = min(int(t), len(path)-2)
    return path[k].lerp(path[k+1], t-k)

def cushion(position, axis, length, width, depth, phase):
    """Uneven snow ribbon; hangs over the bearing needles, never below the whole sprig."""
    axis=axis.normalized()
    cross=xyz((0,0,1)).cross(axis)
    if cross.length<.001:
        return
    cross.normalize()
    up=axis.cross(cross).normalized()
    p=position+up*depth*.27
    vs,fs=[],[]
    count,rings=19,9
    for j in range(rings+1):
        q=math.pi*j/rings
        for i in range(count):
            th=math.tau*i/count
            irregular=1+.115*math.sin(3*th+phase)+.065*math.sin(5*th-2*q+phase)
            along=math.sin(q)*math.cos(th); across=math.sin(q)*math.sin(th)
            h=math.cos(q)
            height=depth*(h if h>=0 else h*.38)*(1+.16*math.sin(2.7*th+q+phase))
            vs.append(p+axis*(along*length*irregular)+cross*(across*width*irregular)+
                      up*(height-.025*along*along+.008*across))
        if j:
            for i in range(count):
                n=(i+1)%count
                fs.append(((j-1)*count+i,j*count+i,j*count+n,(j-1)*count+n))
    meshpart(snow if rnd.random()>.1 else snow_underside, vs, fs)

main=[xyz(p) for p in [(2.22,.28,1.07),(1.39,.17,.76),(.53,.08,.41),(-.27,-.04,.14),
                        (-.99,-.19,-.10),(-1.74,-.22,-.29)]]
tube([xyz((3.25,.62,1.44)),main[0]],[.14,.104],bark,10)
tube(main,[.105,.084,.065,.044,.029,.014],bark,10)
sprigs=[]
def spray(start, direction, length, girth):
    d=direction.normalized()
    stations=[start+d*length*(k/5)+xyz((0,.018*math.sin(k*.72),-.18*length*(k/5)**1.8)) for k in range(6)]
    tube(stations,[girth*(1-k*.175) for k in range(6)],bark,6)
    sprigs.append((stations,length))
    return stations

for i in range(14):
    t=(i+.45)/15
    root=point(main,t)
    side=(-1)**i
    direction=xyz((-.62+rnd.uniform(-.15,.14),side*(.55+rnd.random()*.45),
                   (-.04 if side>0 else -.30)+rnd.uniform(-.26,.26)))
    length=.71+.44*math.sin(t*math.pi)+rnd.random()*.25
    bough=spray(root,direction,length,.030)
    for j in range(5):
        a=(j+1)/7
        d=direction+xyz((rnd.uniform(-.3,.03),(-1)**j*(.7+rnd.random()*.26),rnd.uniform(-.40,.18)))
        spray(point(bough,a),d,length*(.28+.20*(1-a)),.013)
    for j in range(1+(i%4!=1)+(i%3==0)):
        a=.17+j*.255+rnd.random()*.13
        p=point(bough,a)
        cushion(p+xyz((0,0,.042)),point(bough,min(1,a+.12))-p,
                .19+rnd.random()*.15,.11+rnd.random()*.10,.06+rnd.random()*.07,i+j*.6)

for path,length in sprigs:
    for k in range(max(7,int(48*length))):
        t=.06+.88*k/max(1,int(48*length))
        base=point(path,t)
        d=(point(path,min(.999,t+.022))-base).normalized()
        u=d.cross(xyz((0,0,1))).normalized()
        n=d.cross(u).normalized()
        angle=k*2.39996+rnd.uniform(-.25,.25)
        fan=u*math.cos(angle)+n*math.sin(angle)
        tip=base+(d*.54+fan*.84).normalized()*rnd.uniform(.11,.22)
        mid=base.lerp(tip,.5)+xyz((0,0,.009))
        tube([base,mid,tip],[.008,.009,.0006],rnd.choice(greens),4)

for i in range(7):
    a=.055+i*.126
    p=point(main,a)+xyz((0,0,.074-.035*a))
    cushion(p,point(main,a+.07)-point(main,a),.25+rnd.random()*.16,
            .12+rnd.random()*.05,.078+rnd.random()*.043, i*.71)

# Merge neighbouring snow pillows into a wind-carved mantle. Without a
# union, separate ellipsoids leave visible seams that no real snowbank has.
base_v,base_f=batches[snow]
other_v,other_f=batches.pop(snow_underside,([],[]))
base_n=len(base_v)
base_v.extend(other_v)
base_f.extend(tuple(base_n+i for i in face) for face in other_f)
for material,(vs,fs) in batches.items():
    mesh=bpy.data.meshes.new(material.name)
    mesh.from_pydata(vs,[],fs)
    mesh.update()
    ob=bpy.data.objects.new(material.name,mesh)
    scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    if material==snow:
        remesh=ob.modifiers.new("Continuous, wind-rounded snow", "REMESH")
        remesh.mode="VOXEL";remesh.voxel_size=.010;remesh.use_smooth_shade=True
        smooth=ob.modifiers.new("Thaw only the ridgelines","SMOOTH")
        smooth.factor=.62;smooth.iterations=3
    for poly in mesh.polygons:
        poly.use_smooth=material in (snow,snow_underside,bark)

def aim(obj,at):
    obj.rotation_euler=(xyz(at)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(-.5,-6.5,4.25))
cam=bpy.context.object
aim(cam,(-.1,0,-.07))
cam.data.type="ORTHO";cam.data.ortho_scale=4.9
scene.camera=cam
def area(name,location,color,energy,size):
    light=bpy.data.lights.new(name,'AREA');light.energy=energy;light.color=color;light.shape='DISK';light.size=size
    ob=bpy.data.objects.new(name,light);scene.collection.objects.link(ob);ob.location=location;aim(ob,(0,0,0))
area("Clouded northern light",(-2,-3,5),(.88,.94,1),460,4.4)
area("Warm edge before dusk",(3,2.6,3),(1,.90,.79),340,3)
area("Under-bough reflected sky",(0,-2,-.8),(.77,.86,1),52,3.5)
scene.world=bpy.data.worlds.new("Winter ambient");scene.world.color=(.16,.18,.20)
scene.render.engine="CYCLES";scene.cycles.samples=80;scene.cycles.use_denoising=False
scene.render.film_transparent=True
scene.render.resolution_x=720;scene.render.resolution_y=600;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA"
scene.render.filepath=sys.argv[sys.argv.index("--")+1]
bpy.ops.render.render(write_still=True)
