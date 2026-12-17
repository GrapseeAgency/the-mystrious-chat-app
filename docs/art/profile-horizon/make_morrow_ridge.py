"""Morrow Ridge: original profile-sky horizon mesh and alpha renders.

Reproduction: blender -b --python make_morrow_ridge.py -- /resolved/output
No downloads, sampled terrain, third-party imagery, or generator/model.
The relief is fictional: camera-space silhouette geometry plus light, not
a portrait of a real place or a weather prediction.
"""
from pathlib import Path
from math import sin, cos, exp, pi
from mathutils import Vector, noise
import random
import sys
import bpy

ROOT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
ROOT.mkdir(parents=True, exist_ok=True)
rng = random.Random(172607)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Morrow Ridge • native profile horizon"
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = False  # Distribution build has no OIDN.
scene.render.threads_mode = "FIXED"
scene.render.threads = 4
scene.render.resolution_x = 1536
scene.render.resolution_y = 560
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.color_depth = "8"
scene.render.film_transparent = True
scene.view_settings.view_transform = "Standard"
scene.world = bpy.data.worlds.new("Cool open sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"]
sky.inputs["Color"].default_value = (0.51,0.60,0.77,1.0)
sky.inputs["Strength"].default_value = 0.28

def put(collection,obj):
    collection.objects.link(obj)
    return obj

lights = bpy.data.collections.new("Optics")
scene.collection.children.link(lights)
camera = put(lights,bpy.data.objects.new("Same orthographic front camera for both plates",bpy.data.cameras.new("Profile plate camera")))
camera.location = (0,-31,5.05)
camera.rotation_euler = (Vector((0,0,5.05))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 22.5
scene.camera = camera

sun = put(lights,bpy.data.objects.new("Crosslight exposing physical relief",bpy.data.lights.new("Crosslight",type="SUN")))
sun.rotation_euler = Vector((0.64,0.46,-0.61)).to_track_quat('-Z','Y').to_euler()
sun.data.energy = 2.15
sun.data.angle = 0.12

def earth_material(name,low,high,coarse):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    bs=nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value=.86
    tex=nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value=coarse
    tex.inputs["Detail"].default_value=3.4
    tex.inputs["Roughness"].default_value=.73
    color=nodes.new("ShaderNodeValToRGB")
    color.color_ramp.elements[0].position=.18
    color.color_ramp.elements[0].color=(low,low,low,1)
    color.color_ramp.elements[1].position=.84
    color.color_ramp.elements[1].color=(high,high,high,1)
    links.new(tex.outputs["Fac"],color.inputs[0])
    links.new(color.outputs[0],bs.inputs["Base Color"])
    bump=nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.23
    bump.inputs["Distance"].default_value=.13
    links.new(tex.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs[0],bs.inputs["Normal"])
    return mat

def height_guide(points,x):
    if x<=points[0][0]: return points[0][1]
    if x>=points[-1][0]: return points[-1][1]
    i=next(j for j in range(len(points)-1) if points[j][0]<=x<=points[j+1][0])
    a,b=points[i],points[i+1]
    prev,after=points[max(0,i-1)],points[min(i+2,len(points)-1)]
    t=(x-a[0])/(b[0]-a[0])
    t2=t*t;t3=t2*t
    a_tangent=.72*(b[1]-prev[1])/(b[0]-prev[0])*(b[0]-a[0])
    b_tangent=.72*(after[1]-a[1])/(after[0]-a[0])*(b[0]-a[0])
    return (2*t3-3*t2+1)*a[1]+(t3-2*t2+t)*a_tangent+(-2*t3+3*t2)*b[1]+(t3-t2)*b_tangent

# Deliberate unequal shoulders, long saddle, and a smaller broken spur at
# the right, rather than repeating sinusoidal hills. Fine accents modulate
# slope faces around those hand-authored macro relationships.
FAR=[(-14,3.03),(-11.8,3.18),(-10.3,3.63),(-8.72,4.25),(-7.87,4.43),(-6.6,4.1),
 (-5.42,3.89),(-4.13,3.81),(-2.65,3.48),(-1.38,3.57),(.03,3.71),(1.39,4.12),
 (2.68,4.56),(3.31,4.62),(4.28,4.31),(5.35,4.24),(6.77,3.76),(7.67,3.85),
 (8.55,4.02),(9.67,3.8),(11.04,3.6),(13.7,3.51)]
NEAR=[(-14,2.52),(-11.6,2.58),(-9.1,2.87),(-7.6,2.9),(-6.28,2.69),(-4.93,2.34),
 (-3.15,2.2),(-1.95,2.09),(-.5,2.22),(.76,2.53),(2.31,2.87),(3.81,3.02),
 (5.28,2.93),(6.77,2.73),(8.24,2.83),(9.98,2.59),(11.44,2.44),(13.7,2.38)]

# Physically plausible broken tributary lanes. Vary the shear, width and
# direction of each eroded channel rather than repeating grooves across
# the entire picture. Only their upper arcs reach the exposed slope.
FAR_CUTS=[
 (-10.3,.64,.14,.43),(-8.5,-.28,.19,.46),(-7.18,.51,.25,.60),
 (-5.74,.33,.15,.38),(-4.83,-.53,.24,.29),(-3.04,.70,.13,.49),
 (-.77,-.30,.27,.22),(.09,-.55,.14,.47),(1.27,.27,.17,.59),
 (2.91,-.19,.24,.36),(3.68,.38,.18,.56),(5.2,-.49,.31,.55),
 (6.41,.17,.12,.27),(8.13,-.63,.26,.46),(9.7,.46,.20,.35)]
NEAR_CUTS=[
 (-9.8,.42,.24,.29),(-7.75,-.26,.18,.36),(-6.45,.54,.16,.32),
 (-4.22,.65,.31,.22),(-2.1,-.49,.25,.29),(-.63,.21,.15,.47),
 (1.24,-.61,.23,.49),(2.45,.33,.24,.26),(4.62,.23,.16,.37),
 (6.04,-.55,.36,.39),(7.61,.24,.18,.31),(9.84,.41,.37,.33)]

def mountain_z(points,x,y,far):
    phase=0.63 if far else 3.31
    crest_y = .61*sin(.419*x+phase)+.24*sin(1.03*x-.43)
    dy=(y-crest_y)
    fall = max(0, abs(dy)**1.12)*(.43 if far else .39)
    grain = noise.noise(Vector((.52*x+phase,.61*y+1.9,.81+phase)))
    broad = .32*grain + .11*noise.noise(Vector((1.38*x,.91*y,4.3+phase)))
    wetness = 1-exp(-abs(dy)*.60)
    down = max(0.,-dy)
    drain = 0.0
    for mouth,shear,width,cut in (FAR_CUTS if far else NEAR_CUTS):
        run = mouth + shear*down + .18*sin(1.28*down+mouth*.81)*min(1.,down*.45)
        spread = width + .055*down
        if abs(x-run)<3.2*spread:
            strength = cut*(1-exp(-down*.7))*exp(-down*.10)
            drain -= strength*exp(-((x-run)/spread)**2)
            drain += strength*.29*exp(-((x-run-.80*spread)/(1.30*spread))**2)
    crests = .044*noise.noise(Vector((4.48*x,.97*y,phase)))+.022*noise.noise(Vector((10.7*x,2.75*y,phase)))
    return height_guide(points,x)-fall+broad*(.58+.64*wetness)+drain+crests

def terrain(name,profile,collection,far):
    nx,ny=279,74
    vertices=[]
    faces=[]
    for row in range(ny+1):
        y=-10+20*row/ny
        for col in range(nx+1):
            x=-14+28*col/nx
            vertices.append((x,y,mountain_z(profile,x,y,far)))
    for row in range(ny):
        for col in range(nx):
            i=row*(nx+1)+col
            faces.append((i,i+1,i+nx+2,i+nx+1))
    mesh=bpy.data.meshes.new(name+" relief mesh")
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    for poly in mesh.polygons: poly.use_smooth=True
    mesh.materials.append(earth_material(name+" slope material", .14 if far else .09,.37 if far else .31,4.5 if far else 7.4))
    return put(collection,bpy.data.objects.new(name,mesh))

# Sparse vegetation: genuinely modeled small tree volumes integrated with
# the near crest. Distinct taper, height, rotation and leaf volumes, not
# a row of symbols. The native rendering scale makes them edge detail.
def canopy(collection):
    verts=[];faces=[]
    material=earth_material("Scrub crown: diffuse material",.055,.21,10.0)
    def unit(x,y,z,r1,r2,height,ang,n=6):
        first=len(verts)
        for h,r in [(z,r1),(z+height*.64,r2),(z+height,r2*.10)]:
            for k in range(n):
                t=ang+2*pi*k/n
                rmod=r*(1+.17*sin(t*3+x))
                verts.append((x+cos(t)*rmod,y+sin(t)*rmod,h))
        for q in range(2):
            for k in range(n):
                p=(k+1)%n
                faces.append((first+q*n+k,first+q*n+p,first+(q+1)*n+p,first+(q+1)*n+k))
        faces.append(tuple(first+2*n+k for k in range(n)))
    groves=[(-10.5,-7.9,23),(-7.6,-5.7,22),(-3.2,-1.0,13),(.75,2.56,24),(2.65,4.98,30),(7.7,9.44,15)]
    for a,b,n in groves:
        for k in range(n):
            x=rng.uniform(a,b); y=.61*sin(.419*x+3.31)+.24*sin(1.03*x-.43)+rng.uniform(-.53,.62)
            z=mountain_z(NEAR,x,y,False)-.015
            height=rng.uniform(.10,.26)
            ang=rng.uniform(0,pi)
            unit(x,y,z,height*.08,height*.06,height*.83,ang,5)
            unit(x,y,z+height*.21,height*.165,height*.31,height*.80,ang)
            if k%6==0:
                unit(x+height*.15,y-.02,z+height*.34,height*.18,height*.24,height*.57,ang+.7)
    mesh=bpy.data.meshes.new("Grouped scrub volumes")
    mesh.from_pydata(verts,[],faces);mesh.update()
    mesh.materials.append(material)
    return put(collection,bpy.data.objects.new("Broken native scrub line",mesh))

far=bpy.data.collections.new("01 Distant weathered shoulder")
near=bpy.data.collections.new("02 Lower wooded shoulder")
scene.collection.children.link(far);scene.collection.children.link(near)
terrain("Distant asymmetric divide",FAR,far,True)
terrain("Near eroded shelf",NEAR,near,False)
canopy(near)
scene["Provenance"] = "Original fictional terrain, sculpted from hand-chosen crest anchors and rendered in Blender 4.3.2."
scene["How to export"] = "Render distant and near collections separately; run finish_morrow_ridge.py to make local-light alpha and relief plates."
for name,on,off in [("far",far,near),("near",near,far)]:
    on.hide_render=False;off.hide_render=True
    scene.render.filepath=str(ROOT/f"morrow_ridge_{name}_rgba.png")
    bpy.ops.render.render(write_still=True)
far.hide_render=False;near.hide_render=False
scene.render.filepath="//morrow_ridge_review.png"
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"MorrowRidge.blend"),compress=True)
