"""Continue the pinned Blender master from 48bee8e8. No screenshots or external textures.
blender -b --disable-autoexec Anuxeve-Verge.blend --python-exit-code 1 -P extend.py -- NEW_OUT_FOLDER
"""
import bpy, sys, math, random, time, hashlib, json, bmesh
import numpy as np
from pathlib import Path
from mathutils import Vector as V, noise
from math import pi,tau,sin,cos,radians,exp,sqrt,hypot
COMMIT='48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad'
PREVIOUS='ededbd5e6c6d54fc571df6bd43fa22d7f1107226abf74d86e77d729fef536960'
src=Path(bpy.data.filepath).resolve()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)==PREVIOUS,'Open the original 03-profile-ground/Anuxeve-Verge.blend first.'
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
dest.mkdir(exist_ok=True,parents=True); target=dest/'Anuxeve-Verge-Front.blend'
if target.exists():raise FileExistsError('Use a fresh output folder to preserve the earlier build')
S=bpy.context.scene;D=bpy.data;start=time.time()
S['Base commit']=COMMIT;S['Original SHA256']=PREVIOUS
S.name='Verge  |  Unbroken meadow'
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
def log(*args):print('MEADOW',round(time.time()-start,2),*args,flush=True)
terrain=D.collections['VERGE  /  Root-collar origin']
rig=next(c for c in S.collection.children if c.name.startswith('STUDIO'))
assert len([o for o in terrain.all_objects if o.type=='MESH'])==14 and S['Grass blades']==40678
front=D.collections.new('06    Forward meadow  +  buried seam')
terrain.children.link(front);front.color_tag='COLOR_04'
earth=next(m for m in D.materials if 'Humus' in m.name)
leaf=next(m for m in D.materials if 'fescue' in m.name)
forbs=next(m for m in D.materials if 'Meadow leaves' in m.name)
random.seed(381913); U=random.uniform; R=random.random; I=random.randint; pick=random.choice
# Keep the same calibrated crown, pigments, blade anatomy and leaflet fold as bank.py.
def rnd(n=1):return U(-n,n)
def n(x,y=0,z=0):return 1.5*noise.noise((x,y,z),noise_basis='PERLIN_NEW')
def cl(a):return max(0,min(1,a))
def lerp(a,b,x):return a+(b-a)*x
def fade(a,b,t):
    t=cl((t-a)/(b-a));return t*t*(3-2*t)
def rgb(hexstr):
    return np.array([int(hexstr[i:i+2],16)/255 for i in (0,2,4)])
class Mesh:
    def __init__(self):self.p=[];self.f=[];self.c=[]
    def pt(self,p,c):
        self.p.append(p);self.c.append(c);return len(self.p)-1
    def obj(self,name,material,col,smooth=True):
        if not self.p:return
        m=D.meshes.new(name);m.from_pydata(self.p,[],self.f);m.materials.append(material)
        ca=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        dat=np.ones((len(self.p),4),'f');dat[:,:3]=self.c;np.clip(dat,0.,1.,out=dat)
        ca.data.foreach_set('color_srgb',dat.ravel())
        m.polygons.foreach_set('use_smooth',np.full(len(self.f),smooth,dtype='?'))
        m.update()
        o=D.objects.new(name,m); col.objects.link(o);o['Appearance']='Pigment / point color attribute, editable in Vertex Paint.'
        log(name,len(self.p),len(self.f));self.__init__();return o
    def tube(self,pts,radii,c,k=5):
        prev=None; b=None
        for j,p in enumerate(pts):
            p=V(p);direc=(V(pts[min(j+1,len(pts)-1)])-V(pts[max(j-1,0)])).normalized()
            if b is None:b=direc.orthogonal().normalized()
            a=direc.cross(b).normalized();b=a.cross(direc).normalized()
            r=radii[j]
            row=[self.pt(tuple(p+(b*cos(i*tau/k)+a*sin(i*tau/k))*r*U(.89,1.11)),c*U(.88,1.10)) for i in range(k)]
            if prev is None:self.f.append(tuple(row[::-1]))
            else:
                self.f.extend([(prev[i-1],prev[i],row[i],row[i-1]) for i in range(k)])
            prev=row
        self.f.append(tuple(prev))
# The cut is an asymmetric solid. Top and bank share the rim vertices.
W=6.24;center=-.366*W; x0=center-W*.554; x1=center+W*.554
def rim(x):return -1.185+.074*sin(x*3.2-.8)+.080*n(x*2,1.627)+.044*n(x*5.83,.87)+.016*n(x*18.2,.72)+.007*n(x*57,1.7)
def foot(x):return .87+.104*n(x*1.32,3.54)+.035*sin(x*4.5)
def relief(x,y):
    r=hypot(x,y*1.16);main= -.145+.037*sin(x*1.69-1.7)+.024*cos(3.22*x+y*2.1)+.026*n(x*2.9,y*2.9,2.4)+.039*n(x*.93,y*.93,.32)+.012*n(x*11.5,y*11.5,.99)
    coarse=.008*n(x*29.5,y*29.5,2.33)+.005*n(x*72.5,y*72.5,2.66)
    contact=-.011-.048*r-.022*fade(.26,.71,r)+.012*n(x*3.4,y*3.4,1.03)*fade(.1,.32,r)
    mound=.039*exp(-((r-.643)**2)/.035)*(.56+.44*cos(math.atan2(y,x)*7+2*r))
    return lerp(contact,main,fade(.32,1.37,r))+mound+coarse
def hue(x,y):
    q=cl(.57+.36*n(x*2.3,y*2.3,.13)+.26*n(x*6.1,y*6.1,1.32)+rnd(.29))
    return lerp(sap,light,q)*U(.87,1.08)
sap=rgb('136834');light=rgb('84b52d');old=rgb('b99b4b'); straw=rgb('bc9f58');base=rgb('293615')
def safe(x,y):
    a=math.atan2(y,x)
    return fade(.385,.71,hypot(x,y*1.18)+.042*sin(6*a-.47)+.073*n(x*7.6,y*7.6,3))
def vigor(x,y):
    e=cl(.45+.42*n(x*1.54,y*1.54,4.42)+.36*n(x*3.58,y*3.58,.71)+.17*n(x*9,y*9,.22))
    size=.056+.108*e+.061*e**4
    return size*(1+.28*fade(.52,.98,y)+.16*fade(-.85,-1.16,y))*(.61+.39*safe(x,y))
def blade(m,x,y,z,h,w,degree,pitch,dip,drift,color,bold):
    a=degree; rot=rnd(.92);twist=rnd(1.7)
    dx,dy=cos(a)*h,sin(a)*h;p0=len(m.p)
    top=color*U(1.03,1.18)
    if R()<.126:top=lerp(top,old,U(.14,.68))
    lower=lerp(base,color,.25)
    for i,(t,b) in enumerate(((0,.72),(.31,1),(.61,.78),(.852,.365),(1,0))):
        u=t*(pitch+t*dip)
        cx=x+dx*u+drift*h*t*t;cy=y+dy*u;cz=z+h*t*(1-.42*(dip+.20*pitch)*t*t)
        col=[lower,color*.785,color,top,top][i]
        if not b:
            m.pt((cx,cy,cz),col)
            k=len(m.p)-1
            if bold:m.f.extend(((k-3,k-2,k),(k-2,k-1,k)))
            else:m.f.append((k-2,k-1,k))
        else:
            phi=a+rot+twist*t
            ux,uy=sin(phi)*w*b,cos(phi)*w*b
            m.pt((cx-ux,cy+uy,cz),col*.94)
            if bold:m.pt((cx+uy*.44,cy+ux*.44,cz+.07*w*b),col*1.12)
            k=m.pt((cx+ux,cy-uy,cz),col)
            if i:
                if bold:m.f.extend(((k-5,k-4,k-1,k-2),(k-4,k-3,k,k-1)))
                else:m.f.append((k-3,k-2,k,k-1))
def lamina(m,p,a,l,w,lift,dip,c,shape,twist):
    prev=None;sa,ca=sin(a),cos(a)
    rows=[(0,.095),(.23,.49),(.46,.81),(.69,1),(.86,.92),(.955,.65),(1,.31)] if shape==0 else [(0,.067),(.18,.38),(.37,.70),(.57,1),(.77,.83),(.94,.40),(1,.018)]
    bulge=rnd(.21)
    for j,(t,b) in enumerate(rows):
        row=[]
        for u in [-1,-.62,0,.62,1]:
            v=t+.012*sin(t*5*pi+u*7)*abs(u)
            if shape==0:v-=.071*exp(-u**2*4)*t**8
            side=w*(b*u+bulge*sin(t*pi))
            h=lift*l*t-dip*l*t*t+w*b*(abs(u)*.23+u*twist*t)+b*w*.045*sin(24*t+3*u)*u
            x=p[0]+ca*l*v-sa*side;y=p[1]+sa*l*v+ca*side;z=p[2]+h
            mult=.77+.26*sin(t*1.9)+(.19 if u==0 else .00)+(.15 if shape==0 and j==(3 if u else 2) else .00)
            row.append(m.pt((x,y,z),c*mult))
        if prev:
            for i in range(4):m.f.append((prev[i],row[i],row[i+1],prev[i+1]))
        prev=row
# A second closed sod volume intersects the first below the surface. Its back starts inside
# the old contour: there is no gap, coplanar tile, projected card or deleted cut face.
def apron(x):return -3.185+.051*n(x*2.2,.414)+.036*sin(x*2.91)
def high(x,y):
    d=rim(x)-y
    roll=fade(-.065,.99,d)
    # Continuous root bed; slope stays gentle over the first handspan.
    return (relief(x,y)-.043*(1-fade(-.154,-.023,d))+.012*exp(-((d-.027)/.077)**2)
      - .142*max(0,d)-.043*roll+.019*n(x*3,y*2.1,4.96)*roll)
def color(x,y):
    return lerp(rgb('51401f'),rgb('384416'),cl(.72+.39*n(x*2.7,y*2.7,1.72)+.23*n(x*12,y*12,3.16)))*U(.80,1.17)
mesh=Mesh();nx=382;ny=117;low=-1.071
# front-to-back grid; top and bottom are closed with a continuous wall
for j in range(ny+1):
    for i in range(nx+1):
        x=lerp(x0,x1,(i+(rnd(.24) if i not in (0,nx) else 0))/nx)
        y=lerp(apron(x),rim(x)+.158,(j+(rnd(.2) if j not in (0,ny) else 0))/ny)
        k=mesh.pt((x,y,high(x,y)),color(x,y))
        if i and j:mesh.f.append((k-nx-2,k-nx-1,k,k-1))
border=list(range(nx))+[nx+j*(nx+1) for j in range(ny)]+list(range((nx+1)*(ny+1)-1,(nx+1)*ny,-1))+[j*(nx+1) for j in range(ny,0,-1)]
last=border
for z,c in [(.055,'4f341d'),(.28,'734b2e'),(1.,'805737')]:
    row=[]
    for k in border:
        x,y,h=mesh.p[k]
        row.append(mesh.pt((x,y,lerp(h,low,z)),rgb(c)*U(.82,1.18)))
    mesh.f.extend([(last[i-1],row[i-1],row[i],last[i]) for i in range(len(row))])
    last=row
mid=mesh.pt((center,-2.12,low),rgb('795536'))
mesh.f.extend([(mid,row[i],row[i-1]) for i in range(len(row))])
bed=mesh.obj('15   /   Forward sod · closed ground',earth,front)
bm=bmesh.new();bm.from_mesh(bed.data)
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));log('New soil volume',bm.calc_volume())
bm.to_mesh(bed.data);bm.free()
# Three budgets follow perspective and grass height: lively fresh blades at the junction,
# finer foreshortened shoots at the foot and relief on the deep overscan.
layers=[('16   /   Meadow · join',.083,-.422,1290),
        ('17   /   Meadow · blades',-.422,-.978,1460),
        ('18   /   Meadow · near',-.978,-1.55,1473),
        ('19   /   Meadow · overscan',-1.55,-2.19,940)]
count=0
for label,start_y,stop_y,budget in layers:
    bill=0
    for j in range(budget):
        x=U(x0+.048,x1-.048);y=rim(x)+U(max(stop_y,apron(x)-rim(x)+.03),start_y)
        if y<apron(x)+.028:continue
        size=.092+.078*cl(.49+.33*n(x*1.54,y*1.54,4.42)+.27*n(x*3.58,y*3.58,.71)+.17*n(x*9,y*9,.22))
        size*=U(.79,1.21);width=U(.00285,.0060)
        c=hue(x,y)*np.array((1.034,1.038,.962))
        drift=.104+.312*n(x*1.7,y*1.7,.814)
        for k in range(I(7,12)):
            a=R()*tau;r=U(.001,.04);bx=x+r*cos(a);by=y+r*sin(a)
            if by<apron(bx)+.001:continue
            u=U(.54,1.29);px=(1.35-u)*U(.18,.98);dip=U(.082,.88)
            ink=straw*U(.77,1.06) if R()<.014 else c*U(.837,1.15)
            z=high(bx,by)-.013
            blade(mesh,bx,by,z,size*u+.014,width*U(.70,1.17),a,px,dip,drift,ink,r>.0335)
            bill+=1
    o=mesh.obj(label,leaf,front)
    o['Rooted blades']=bill;count+=bill
# A few taller tufts let the foreground blend with the older, wilder canopy.
bill=0
for x0t,y0t in [(-5.05,-1.51),(-4.46,-1.8),(-4.06,-2.1),(-3.18,-1.5),(-2.6,-2.06),(-1.94,-1.98),(-1.09,-1.65),(-.54,-2.01),(.44,-1.8)]:
    for j in range(I(5,14)):
        x=x0t+rnd(.137);y=y0t+rnd(.124);c=hue(x,y)
        for k in range(I(7,13)):
            a=R()*tau;r=U(.001,.036);bx=x+r*cos(a);by=y+r*sin(a)
            blade(mesh,bx,by,high(bx,by)-.014,U(.122,.233),U(.0038,.0084),a,U(.12,.48),U(.122,.753),.18,c*U(.83,1.14),True)
            bill+=1
o=mesh.obj('20   /   Tussocks · field grass',leaf,front);o['Rooted blades']=bill;count+=bill
cover=Mesh()
for cx,cy in [(-5.28,-1.49),(-4.71,-1.94),(-3.9,-1.49),(-3.35,-2.05),(-2.87,-1.62),(-2.11,-2.25),(-1.47,-1.7),(-.8,-2.12),(-.145,-1.59),(.544,-2.14)]:
    for k in range(I(10,22)):
        x,y=cx+rnd(.166),cy+rnd(.165);z=high(x,y);h=U(.080,.144)
        c=lerp(rgb('398335'),rgb('75aa2e'),R())*U(.79,1.14)
        a=(x,y,z-.019);b=(x+rnd(.043),y+rnd(.041),z+h)
        cover.tube([a,[.5*(x+b[0])-.014,.5*(y+b[1]),z+h*.47],b],[.002,.0017,.0016],c*.74,4)
        q=R()*tau;w=U(.028,.056);lift=U(.12,.66)
        for l in range(3):lamina(mesh,b,q+tau/3*l+rnd(.16),w*U(.85,1.2),w*.48,lift+rnd(.26),U(.09,.36),c,0,rnd(.57))
mesh.obj('21   /   Clover · near leaflets',forbs,front);cover.obj('22   /   Clover · near petioles',forbs,front)
S['Original blades']=S['Grass blades']; S['New blades']=count; S['Grass blades']+=count
log('Total blades', S['Grass blades'])
for o in S.objects:
    if o.type!='CAMERA':continue
    if o.name.startswith('04 '):
        o.name=o.data.name='04   /   Foreground · 1620 × 1080'
        v=V((-.19,-.78,.737)).normalized()
        o.location=V((-3.941,-1.594,-.167))+v*18;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    if o.name.startswith('05 '):
        o.name=o.data.name='05   /   Meadow · 2160 × 945'
        v=V((.211,-.62,.87)).normalized()
        o.location=V((center,-1.035,-.165))+v*18;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        o.data.ortho_scale=5.63
base=next(o for o in S.objects if o.type=='CAMERA' and '390' in o.name)
camera=base.copy();camera.data=base.data.copy()
camera.name=camera.data.name='02   /   Profile · 752 × 1482';camera['Frame W']=752;camera['Frame H']=1482
camera.data.ortho_scale=6.24*1482/752;ang=radians(16)
camera.location=V((center,0,0))+V((0,sin(ang),cos(ang)))*(camera.data.ortho_scale*.5-1.023)+V((0,-cos(ang),sin(ang)))*18
rig.objects.link(camera)
S.render.filepath='//Verge-Front.png'
read=next(t for t in D.texts if 'READ ME' in t.name)
read.clear()
read.write("""ANUXEVE   /   VERGE · FORWARD MEADOW
This is a continuation of the original 03-profile-ground scene. No linked files, image textures, scripts, or tree assets are required.
The bank, pebbles and feeder roots are still here. Collection 06 carries the new closed volume and rooted grass, obscuring the old soil face.
Toggle 06 off to inspect the earlier face. The worn soil around the collar is untouched.
Append the VERGE collection as a unit. Use the circular empty at (0, 0, 0) as a planting guide, 86.6% across the profile.
The master is in metres; width 6.24 m, pitch 16 degrees, collar 1.023 m above the bottom in camera space.
Select any mesh and use Vertex Paint on Pigment. In Edit Mode, Select Linked isolates one blade.
F12 renders the lower profile strip in Cycles. In Output Properties match the selected camera's named aspect ratio.
The four portrait cameras render transparent profiles. The three detail views show the planting collar, grass, and an oblique view.
This is an editable studio asset, not an app runtime mesh.
""")
assert sha(src)==PREVIOUS and len(D.libraries)==0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('SHA256',sha(target))
