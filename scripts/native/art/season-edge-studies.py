"""Four original still-life studies for the margins of native Anuxeve rooms.

blender -b -t 4 --python season-edge-studies.py -- autumn /tmp/autumn.png
Modes: autumn, sakura, birch, winter. No external models, textures or fonts.
Coordinates are in studio units; all material and vein patterns are local.
"""
import math
import random
import sys
import bpy
from mathutils import Vector
from math import sin, cos, pi, exp

args = sys.argv[sys.argv.index("--") + 1:]
if len(args) != 2 or args[0] not in ("autumn", "sakura", "birch", "winter"):
    raise SystemExit("Pass a season and an output PNG")
season, output = args
rnd = random.Random(8917)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
batches = {}

def material(name, hexcol, rough=0.7, metal=0, grain=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    srgb = [int(hexcol[i:i+2],16)/255 for i in (0,2,4)]
    rgb = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in srgb]
    p.inputs["Base Color"].default_value = (*rgb,1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if grain:
        noise=m.node_tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value, dist = grain
        bump=m.node_tree.nodes.new("ShaderNodeBump"); bump.inputs["Distance"].default_value=dist
        bump.inputs["Strength"].default_value=.22
        m.node_tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
        m.node_tree.links.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m

def surface(mat,samples,across,point):
    verts,faces=batches.setdefault(mat,([],[])); off=len(verts)
    verts.extend(point(i/samples,j/across) for i in range(samples+1) for j in range(across+1))
    for i in range(samples):
        for j in range(across):
            a=off+i*(across+1)+j; faces.append((a,a+across+1,a+across+2,a+1))

def trace(mat,points,radius):
    points=list(map(Vector,points))
    curve=bpy.data.curves.new("Incised detail","CURVE");curve.dimensions="3D";curve.resolution_u=5
    curve.bevel_depth=radius;curve.bevel_resolution=1
    spl=curve.splines.new("POLY");spl.points.add(len(points)-1)
    for i,(v,p) in enumerate(zip(points,spl.points)):
        p.co=(*v,1);p.radius=.1+.9*sin(pi*i/(len(points)-1))**.32
    obj=bpy.data.objects.new("Edge detail",curve);scene.collection.objects.link(obj);obj.data.materials.append(mat)

def oval(mat,at,axes,angle=0):
    def f(t,v):
        theta,phi=t*2*pi,v*pi
        x,y=axes[0]*cos(theta)*sin(phi),axes[1]*sin(theta)*sin(phi)
        return (at[0]+x*cos(angle)-y*sin(angle),at[1]+x*sin(angle)+y*cos(angle),at[2]+axes[2]*cos(phi))
    surface(mat,24,12,f)

def placed(x,y,ang,scale,u,v,z):
    return (x+scale*(u*cos(ang)-v*sin(ang)),y+scale*(u*sin(ang)+v*cos(ang)),scale*z)

if season=="autumn":
    # Thin sugar-maple samaras: a swollen nutlet, a one-sided vane, rays sweeping
    # towards the tip. Pairs do not repeat a synthetic balanced propeller shape.
    skin=material("Maple husk | copper", "9A4A23",.84,grain=(130,.009))
    glint=material("Maple membrane ribs","D89B50",.82)
    films=[material("Ochre wing","BE8646",.74,grain=(160,.006)),
           material("Russet wing","A55D37",.78,grain=(160,.006)),
           material("Ash blonde wing","C69A67",.82,grain=(175,.006))]
    def wing(x,y,a,scale,fiber,bend):
        def point(t,v):
            u=.06+1.58*t
            width=.52*sin(pi*(t**1.26))**.57
            lateral=.15*sin(pi*t)+width*(v-.15)+.21*t*t
            height=.12+.09*sin(pi*t)+.06*cos(pi*v)*sin(pi*t)+bend*(t*t*.15)+.015*sin(t*31+v*3)*sin(pi*t)*v
            return placed(x,y,a,scale,u,lateral,height)
        surface(fiber,52,12,point)
        oval(skin,placed(x,y,a,scale,0,.004,.13),(.145*scale,.085*scale,.083*scale),a)
        for j in range(1,11):
            end=.22+.066*j
            trace(glint,[(u,v,z+.006) for u,v,z in [point(.045+(end-.045)*n/23,(n/23)*(.15+.079*j)) for n in range(24)]],.0064*scale)
        trace(skin,[point(i/38,.05) for i in range(39)],.013*scale)
    for x,y,a,scale,j in [(-1.65,-.43,.1,1.18,0),(-.38,.53,.43,.85,1),(1.15,-.54,.88,.65,2)]:
        wing(x,y,a+.17,scale,films[j],.9)
        wing(x,y,a+1.65,scale*.96,films[(j+1)%3],-.34)
        trace(skin,[placed(x,y,a,scale,-i*.045,i*.036,.14-.008*i) for i in range(7)],.017*scale)
elif season=="sakura":
    # Detached Yoshino petals on very shallow water: a distal cleft, folded
    # margin and translucent-looking edges; two low ripples, never a busy scatter.
    petals=[material("Near-white blush","F2DADC",.55,grain=(220,.0025)),
            material("Shadow silk","E8BDC8",.54,grain=(210,.0025))]
    fine=material("Petal venation","C68B9B",.71)
    water=material("Contour of water","9DB3BE",.24,.25)
    def petal(x,y,a,sz,shade,bow):
        def q(t,v):
            base=.40*sin(pi*t)**.64
            k=2*v-1
            notched=.33*exp(-abs(k)*4)*t**3.9
            xlocal=.94*t-notched+.05*sin(pi*t)*k
            ylocal=base*k*(1-.06*t)+.14*t*t+.08*k*t*t
            z=.044+.19*abs(k)**2*sin(pi*t)+.14*t*t+.12*bow*sin(t*pi)+.03*k*sin(1.2*pi*t)
            return placed(x,y,a,sz,xlocal,ylocal,z)
        surface(petals[shade],46,20,q)
        for j in range(5):
            end=.48+.08*j
            pts=[q(.05+end*n/21,.5+(.13*(j-2))*n/21) for n in range(22)]
            trace(fine,[(a,b,c+.002) for a,b,c in pts],.0024*sz)
    for p in [(-1.33,-.25,.81,1.22,0,.2),(-.63,.38,2.67,.71,1,.6),(-.34,-.43,.13,.92,0,.4),
              (.68,.18,1.71,.67,0,.7),(1.37,.70,-.66,.49,1,.5)]:
        petal(*p)
    for x,y,rx,ry,start,end in [(-.76,.03,1.3,.79,.78,5.41),(-.76,.03,1.47,.88,2.13,4.73),(.91,.32,.60,.44,-.71,2.78)]:
        trace(water,[(x+rx*cos(start+(end-start)*n/65),y+ry*sin(start+(end-start)*n/65),.005) for n in range(66)],.012)
elif season=="birch":
    # Curling silver-birch periderm, rather than an unmodulated white stripe.
    # Lenticels follow the circumference across a living, changing bark plane.
    paper=material("Paper birch | chalk and cream","DDD9CA",.88,grain=(200,.013))
    peel=material("Turned birch paper","B69D78",.89,grain=(110,.015))
    dark=material("Lenticel and shadow","544F49",.93)
    edge=material("Unfolded paper edge","F7EBDD",.86)
    def bark(t,v):
        xx=-1.1+1.86*v+.20*sin(t*5.6)+.14*t
        yy=-1.78+3.63*t+.12*v+.094*sin(9*t+v*1.9)+.034*sin(41*t+v*7)
        zz=.06+.59*sin(v*pi)+.063*sin(t*8+3*v)+.063*sin(34*t+2*v)*(v*v)
        return (xx,yy,zz)
    surface(paper,88,33,bark)
    for i in range(100):
        t=rnd.uniform(.015,.985); start=rnd.uniform(.05,.9);length=min(1-start,rnd.uniform(.025,.20))
        pts=[]
        for j in range(15):
            n=j/14;x,y,z=bark(t+.002*sin(n*pi),start+length*n);pts.append((x,y,z+.012))
        trace(dark,pts,rnd.uniform(.006,.018))
    for t0,v0,length,height in [(.17,.02,.46,.064),(.43,.20,.69,.079),(.78,.05,.42,.063)]:
        def curl(t,v):
            arm=sin(pi*t)**.65;height_=(.1+.9*arm)*height
            x,y,z=bark(t0+.042*v*arm+.012*sin(pi*t),v0+t*length)
            return (x,y+v*(.032+.077*arm),z+.013+height_*sin(v*2.69))
        surface(peel,35,14,curl)
        trace(edge,[curl(n/40,1) for n in range(41)],.013)
elif season=="winter":
    # Leeward cornices: asymmetric cross-sections and stronger shade on one lip.
    bright=material("Northern powder","E2EBEE",.86,grain=(190,.013))
    shade=material("Lee face in shadow","AABFCF",.94,grain=(109,.014))
    # A single continuous blanket closes the gaps between the sculpted ridges;
    # the under-cropped near bank roots the scene instead of floating in space.
    def blanket(t,v):
        x=-2.6+5.25*t
        taper=(.30+.70*sin(pi*t)**.50)
        far=.57+.22*sin(t*pi*1.35+.5)-.23*t+.12*sin(t*pi*3.7)
        near=-1.94-.18*t
        y=near+(far-near)*v
        profile=.05*(1-v)+.095*sin(pi*v)*taper
        for k,(y0,z0) in enumerate([(-1.17,.26),(-.54,.21),(.08,.16)]):
            # Each lee edge has a soft windward ramp and a short steep drop.
            center=y0+.19*sin(t*4.0+k*.78)+.18*t*t
            d=y-center
            width=.48 if d<0 else .14
            envelope=(.3+.7*sin(pi*t)**.78)*(1-.23*k*t)
            profile+=z0*exp(-(d/width)**2)*envelope
        profile+=.018*sin(x*9+y*3)*sin(pi*v)**3
        return(x,y,profile)
    surface(bright,155,84,blanket)
    def lee(t,v):
        x,y,z=blanket(t,1)
        return(x,y+.015*v,z-.069*v)
    surface(shade,155,3,lee)

for mat,(vs,fs) in batches.items():
    me=bpy.data.meshes.new(mat.name);me.from_pydata(vs,[],fs);me.update()
    ob=bpy.data.objects.new(mat.name,me);scene.collection.objects.link(ob);ob.data.materials.append(mat)
    for poly in me.polygons:poly.use_smooth=True

def aim(ob,target=(0,0,0)):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def area(name,position,rgb,energy,size):
    lamp=bpy.data.lights.new(name,'AREA');lamp.energy=energy;lamp.color=rgb;lamp.size=size
    ob=bpy.data.objects.new(name,lamp);scene.collection.objects.link(ob);ob.location=position;aim(ob)
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=72;scene.cycles.use_denoising=False
scene.world=bpy.data.worlds.new("Dawn studio");scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.78,.85,1,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.27
area("Window",(-3.8,2.3,3.5),(1,.93,.86),425,2.8)
area("Cool edge",(2.7,-1.5,3),(.73,.86,1),175,3.3)
bpy.ops.object.camera_add(location=(.14,-4,7.7) if season!='birch' else (.3,-1.7,8.4))
camera=bpy.context.object;aim(camera,(-.10,.1,.08));camera.data.type='ORTHO';camera.data.ortho_scale=4.9 if season!='birch' else 4.13
scene.camera=camera
scene.render.resolution_x,scene.render.resolution_y=((480,336) if season!='birch' else (336,480))
scene.render.resolution_percentage=100;scene.render.film_transparent=True
scene.render.image_settings.color_mode="RGBA";scene.render.filepath=output
scene.view_settings.view_transform='AgX'
bpy.ops.render.render(write_still=True)
